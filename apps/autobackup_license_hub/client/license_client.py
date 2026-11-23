"""
AutoBackup Copier - Hardware-Locked License Client
HWID Generation, HMAC-SHA256 Validation, Remote Killswitch & Telemetry
Author: Digvijay Satappa Pankar
"""

import os
import sys
import json
import time
import uuid
import hmac
import hashlib
import platform
import subprocess
import requests
from datetime import datetime, timedelta

CACHE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "license_cache.json")

def get_machine_hwid() -> str:
    """
    Generates a unique, persistent hardware fingerprint (HWID)
    combining BIOS UUID, Motherboard Serial Number, and MAC address.
    """
    raw_components = []

    # 1. BIOS UUID via PowerShell / wmic
    try:
        cmd = 'powershell -NoProfile -Command "(Get-CimInstance -ClassName Win32_ComputerSystemProduct).UUID"'
        out = subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.DEVNULL).strip()
        if out and len(out) > 8:
            raw_components.append(out)
    except Exception:
        pass

    # 2. Motherboard Serial via PowerShell
    try:
        cmd = 'powershell -NoProfile -Command "(Get-CimInstance -ClassName Win32_BaseBoard).SerialNumber"'
        out = subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.DEVNULL).strip()
        if out:
            raw_components.append(out)
    except Exception:
        pass

    # 3. Primary MAC Address
    try:
        mac = ':'.join(['{:02x}'.format((uuid.getnode() >> ele) & 0xff) for ele in range(0, 8*6, 8)][::-1])
        raw_components.append(mac)
    except Exception:
        pass

    # 4. OS Node Name fallback
    raw_components.append(platform.node())

    combined_string = "|".join(raw_components)
    hwid = hashlib.sha256(combined_string.encode('utf-8')).hexdigest()[:32].upper()
    return f"HWID-{hwid[:8]}-{hwid[8:16]}-{hwid[16:24]}-{hwid[24:32]}"

def compute_hmac(key: str, message: str) -> str:
    """Generates an HMAC-SHA256 signature for data tampering detection."""
    return hmac.new(key.encode('utf-8'), message.encode('utf-8'), hashlib.sha256).hexdigest()

class LicenseManager:
    def __init__(self, server_url: str, license_key: str, client_seed: str, offline_grace_days: int = 7):
        self.server_url = server_url.rstrip("/")
        self.license_key = license_key.strip()
        self.client_seed = client_seed
        self.offline_grace_days = offline_grace_days
        self.hwid = get_machine_hwid()
        self.is_licensed = False
        self.license_info = {}
        self.killswitch_active = False

    def get_cached_license(self) -> dict:
        if os.path.exists(CACHE_FILE):
            try:
                with open(CACHE_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return {}

    def save_cached_license(self, data: dict):
        try:
            with open(CACHE_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass

    def verify_license(self) -> tuple:
        """
        Attempts online verification with the Central License Hub.
        Falls back to local cryptographic offline cache if server is unreachable.
        Returns: (is_valid: bool, status_message: str)
        """
        # Step 1: Attempt Online Verification
        try:
            url = f"{self.server_url}/api/license/heartbeat"
            payload = {
                "hwid": self.hwid,
                "license_key": self.license_key,
                "hostname": platform.node(),
                "os": platform.platform(),
                "timestamp": datetime.utcnow().isoformat()
            }
            resp = requests.post(url, json=payload, timeout=6)
            if resp.status_code == 200:
                data = resp.json()
                if data.get("status") == "success" and data.get("is_valid"):
                    # Check killswitch
                    if data.get("killswitch_active", False):
                        self.is_licensed = False
                        self.killswitch_active = True
                        return False, "License revoked by remote administrator killswitch."

                    self.is_licensed = True
                    self.killswitch_active = False
                    self.license_info = data.get("license", {})

                    # Cache signed token locally
                    cache_payload = {
                        "hwid": self.hwid,
                        "license_key": self.license_key,
                        "customer_name": self.license_info.get("customer_name", "Enterprise User"),
                        "expires_at": self.license_info.get("expires_at", "2099-12-31"),
                        "last_verified": datetime.utcnow().isoformat(),
                        "seats": self.license_info.get("seats", 1)
                    }
                    token_str = f"{cache_payload['hwid']}|{cache_payload['license_key']}|{cache_payload['expires_at']}"
                    cache_payload["hmac"] = compute_hmac(self.client_seed, token_str)
                    self.save_cached_license(cache_payload)

                    return True, f"Online Active - Licensed to {cache_payload['customer_name']} (Seats: {cache_payload['seats']})"
                else:
                    self.is_licensed = False
                    msg = data.get("message", "License is invalid or expired.")
                    return False, f"License Rejected: {msg}"
        except Exception:
            pass # Network down or server offline, fall back to offline cache

        # Step 2: Offline Cryptographic Token Validation
        cached = self.get_cached_license()
        if cached and cached.get("hwid") == self.hwid and cached.get("license_key") == self.license_key:
            token_str = f"{cached.get('hwid')}|{cached.get('license_key')}|{cached.get('expires_at')}"
            expected_hmac = compute_hmac(self.client_seed, token_str)

            if cached.get("hmac") == expected_hmac:
                # Check expiration
                try:
                    exp_date = datetime.fromisoformat(cached.get("expires_at"))
                    if datetime.utcnow() > exp_date:
                        self.is_licensed = False
                        return False, "License expired."
                except Exception:
                    pass

                # Check offline grace window
                try:
                    last_v = datetime.fromisoformat(cached.get("last_verified"))
                    if datetime.utcnow() - last_v > timedelta(days=self.offline_grace_days):
                        self.is_licensed = False
                        return False, f"Offline grace period ({self.offline_grace_days} days) exceeded. Connect to internet to re-verify."
                except Exception:
                    pass

                self.is_licensed = True
                self.license_info = cached
                return True, f"Offline Mode (Grace Active) - Licensed to {cached.get('customer_name', 'Verified User')}"

        self.is_licensed = False
        return False, "Unlicensed. Please activate a valid key."

if __name__ == "__main__":
    hwid = get_machine_hwid()
    print(f"Machine HWID: {hwid}")
    lm = LicenseManager("https://digvijay7474.pythonanywhere.com", "DEMO-ENTP-2026-ABCD-EFGH", "CP_SEC_SEED_2026_DELTA_BACKUP_KEY")
    valid, msg = lm.verify_license()
    print(f"License Status: {valid} | Message: {msg}")
