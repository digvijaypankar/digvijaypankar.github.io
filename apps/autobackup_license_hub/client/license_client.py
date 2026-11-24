"""
AutoBackup Copier - Hardware-Locked License Client
Deterministic HWID, HMAC-SHA256 Validation, 72-Hour Encrypted Offline Grace & Remote Killswitch
Author: Digvijay Satappa Pankar
"""

import os
import sys
import json
import time
import base64
import hmac
import hashlib
import platform
import subprocess
import requests
from datetime import datetime, timedelta

CACHE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "license_grace.token")

def get_machine_hwid() -> str:
    """
    Generates a deterministic hardware fingerprint (HWID) combining:
    1. Motherboard UUID
    2. Processor / CPU ID
    3. Windows System Volume Serial Number
    """
    components = []

    # 1. Motherboard UUID via PowerShell / CIM
    try:
        cmd = 'powershell -NoProfile -Command "(Get-CimInstance -ClassName Win32_ComputerSystemProduct).UUID"'
        out = subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.DEVNULL).strip()
        if out and len(out) > 6:
            components.append(out)
    except Exception:
        pass

    # 2. CPU Processor ID via PowerShell
    try:
        cmd = 'powershell -NoProfile -Command "(Get-CimInstance -ClassName Win32_Processor).ProcessorId"'
        out = subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.DEVNULL).strip()
        if out:
            components.append(out)
    except Exception:
        pass

    # 3. System Volume Serial Number
    try:
        cmd = 'powershell -NoProfile -Command "(Get-Volume -DriveLetter C).SerialNumber"'
        out = subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.DEVNULL).strip()
        if out:
            components.append(out)
    except Exception:
        pass

    # Fallback to Machine Node Name if hardware WMI unavailable
    if not components:
        components.append(platform.node())

    raw_fingerprint = "|".join(components)
    hwid_hash = hashlib.sha256(raw_fingerprint.encode('utf-8')).hexdigest().upper()
    return f"HWID-{hwid_hash[:8]}-{hwid_hash[8:16]}-{hwid_hash[16:24]}-{hwid_hash[24:32]}"

def compute_hmac(seed: str, payload_str: str) -> str:
    """Generates an HMAC-SHA256 signature for data tampering detection."""
    return hmac.new(seed.encode('utf-8'), payload_str.encode('utf-8'), hashlib.sha256).hexdigest()

def simple_encrypt_token(raw_json: str, seed: str) -> str:
    """Obfuscates the offline grace token on disk with seed-based XOR & base64."""
    key = hashlib.sha256(seed.encode('utf-8')).digest()
    raw_bytes = raw_json.encode('utf-8')
    xored = bytes(b ^ key[i % len(key)] for i, b in enumerate(raw_bytes))
    return base64.b64encode(xored).decode('utf-8')

def simple_decrypt_token(cipher_b64: str, seed: str) -> str:
    """De-obfuscates the offline grace token from disk."""
    key = hashlib.sha256(seed.encode('utf-8')).digest()
    raw_bytes = base64.b64decode(cipher_b64.encode('utf-8'))
    xored = bytes(b ^ key[i % len(key)] for i, b in enumerate(raw_bytes))
    return xored.decode('utf-8')

class LicenseManager:
    def __init__(self, server_url: str, license_key: str, client_seed: str, offline_grace_hours: int = 72):
        self.server_url = server_url.rstrip("/")
        self.license_key = license_key.strip()
        self.client_seed = client_seed
        self.offline_grace_hours = offline_grace_hours
        self.hwid = get_machine_hwid()
        self.is_licensed = False
        self.license_info = {}
        self.killswitch_active = False

    def load_grace_token(self) -> dict:
        if os.path.exists(CACHE_FILE):
            try:
                with open(CACHE_FILE, "r", encoding="utf-8") as f:
                    cipher_text = f.read().strip()
                raw_json = simple_decrypt_token(cipher_text, self.client_seed)
                return json.loads(raw_json)
            except Exception:
                pass
        return {}

    def save_grace_token(self, token_data: dict):
        try:
            raw_json = json.dumps(token_data, indent=2)
            cipher_text = simple_encrypt_token(raw_json, self.client_seed)
            with open(CACHE_FILE, "w", encoding="utf-8") as f:
                f.write(cipher_text)
        except Exception:
            pass

    def verify_license(self) -> tuple:
        """
        1. Attempts online verification with Central License Hub.
        2. Checks remote killswitch status and seat allocation.
        3. If online server is unreachable, falls back to 72-hour encrypted local grace token.
        Returns: (is_valid: bool, status_message: str)
        """
        # Step 1: Online Heartbeat Verification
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
                    if data.get("killswitch_active", False):
                        self.is_licensed = False
                        self.killswitch_active = True
                        return False, "License revoked remotely by administrator killswitch."

                    self.is_licensed = True
                    self.killswitch_active = False
                    self.license_info = data.get("license", {})

                    # Cache signed grace token locally
                    grace_token = {
                        "hwid": self.hwid,
                        "license_key": self.license_key,
                        "customer_name": self.license_info.get("customer_name", "Enterprise User"),
                        "expires_at": self.license_info.get("expires_at", "2099-12-31"),
                        "last_online_sync": datetime.utcnow().isoformat(),
                        "seats": self.license_info.get("seats", 1)
                    }
                    token_str = f"{grace_token['hwid']}|{grace_token['license_key']}|{grace_token['expires_at']}"
                    grace_token["signature"] = compute_hmac(self.client_seed, token_str)
                    self.save_grace_token(grace_token)

                    return True, f"Online Active - Licensed to {grace_token['customer_name']} (Seats: {grace_token['seats']})"
                else:
                    self.is_licensed = False
                    msg = data.get("message", "License is invalid or seat limit reached.")
                    return False, f"License Rejected: {msg}"
        except Exception:
            pass # Network offline or server unreachable; check grace token

        # Step 2: Encrypted Offline 72-Hour Grace Token Validation
        cached = self.load_grace_token()
        if cached and cached.get("hwid") == self.hwid and cached.get("license_key") == self.license_key:
            token_str = f"{cached.get('hwid')}|{cached.get('license_key')}|{cached.get('expires_at')}"
            expected_sig = compute_hmac(self.client_seed, token_str)

            if cached.get("signature") == expected_sig:
                # Check absolute expiration date
                try:
                    exp_date = datetime.fromisoformat(cached.get("expires_at").replace("Z", ""))
                    if datetime.utcnow() > exp_date:
                        self.is_licensed = False
                        return False, "License expired."
                except Exception:
                    pass

                # Check 72-hour offline grace window
                try:
                    last_sync = datetime.fromisoformat(cached.get("last_online_sync"))
                    elapsed_hours = (datetime.utcnow() - last_sync).total_seconds() / 3600.0
                    remaining_hours = max(0.0, self.offline_grace_hours - elapsed_hours)

                    if elapsed_hours > self.offline_grace_hours:
                        self.is_licensed = False
                        return False, f"Offline grace limit ({self.offline_grace_hours}h) exceeded. Internet connection required to re-verify."
                except Exception:
                    remaining_hours = 0.0

                self.is_licensed = True
                self.license_info = cached
                return True, f"Offline Grace Active ({remaining_hours:.1f}h remaining) - Licensed to {cached.get('customer_name')}"

        self.is_licensed = False
        return False, "Unlicensed: Connect to internet or activate valid key."

if __name__ == "__main__":
    hwid = get_machine_hwid()
    print(f"Machine HWID: {hwid}")
    lm = LicenseManager("https://digvijaypankar.pythonanywhere.com", "ENTP-9401-2026-ABCD-EFGH", "CP_SEC_SEED_2026_DELTA_BACKUP_KEY")
    valid, msg = lm.verify_license()
    print(f"Status: {valid} | Details: {msg}")
