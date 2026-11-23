"""
AutoBackup Copier - Main Client GUI
Desktop Delta Backup Automation with Hardware-Locked Licensing
Author: Digvijay Satappa Pankar
"""

import os
import sys
import json
import time
import threading
from datetime import datetime
from tkinter import filedialog, messagebox

try:
    import customtkinter as ctk
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("blue")
    CTK_AVAILABLE = True
except ImportError:
    CTK_AVAILABLE = False
    import tkinter as ctk

from backup_engine import DeltaBackupEngine
from license_client import LicenseManager, get_machine_hwid

CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")

def load_config() -> dict:
    default_config = {
        "backup_settings": {
            "source_directory": "C:\\BackupSource",
            "destination_directory": "D:\\Backups\\AutoCopier",
            "backup_interval_hours": 24,
            "auto_backup_enabled": True,
            "retry_attempts_on_locked": 3,
            "retry_delay_seconds": 2,
            "included_extensions": [],
            "excluded_extensions": [".tmp", ".bak", ".log"],
            "excluded_directories": [".git", "node_modules", "temp", "tmp"]
        },
        "licensing": {
            "server_url": "https://digvijay7474.pythonanywhere.com",
            "license_key": "DEMO-ENTP-2026-ABCD-EFGH",
            "client_seed": "CP_SEC_SEED_2026_DELTA_BACKUP_KEY",
            "offline_grace_days": 7
        }
    }
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                loaded = json.load(f)
                default_config.update(loaded)
        except Exception:
            pass
    return default_config

def save_config(cfg: dict):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
    except Exception:
        pass


class AutoBackupApp(ctk.CTk if CTK_AVAILABLE else ctk.Tk):
    def __init__(self):
        super().__init__()

        self.config_data = load_config()
        self.title("AutoBackup Copier & License Client - Digvijay Pankar")
        self.geometry("860x700")
        self.minsize(800, 640)

        # Licensing Engine
        lic_cfg = self.config_data.get("licensing", {})
        self.license_manager = LicenseManager(
            server_url=lic_cfg.get("server_url", "https://digvijay7474.pythonanywhere.com"),
            license_key=lic_cfg.get("license_key", ""),
            client_seed=lic_cfg.get("client_seed", "CP_SEC_SEED_2026_DELTA_BACKUP_KEY"),
            offline_grace_days=lic_cfg.get("offline_grace_days", 7)
        )

        # Backup Engine
        self.backup_engine = DeltaBackupEngine(
            config=self.config_data.get("backup_settings", {}),
            log_callback=self.log,
            progress_callback=self.update_progress
        )

        self.last_backup_time = None
        self.setup_ui()
        self.start_license_verification()
        self.start_scheduler_loop()

    def log(self, msg: str):
        def _append():
            ts = datetime.now().strftime("%H:%M:%S")
            self.log_textbox.configure(state="normal")
            self.log_textbox.insert("end", f"[{ts}] {msg}\n")
            self.log_textbox.see("end")
            self.log_textbox.configure(state="disabled")
        self.after(0, _append)

    def update_progress(self, current: int, total: int):
        def _prog():
            pct = (current / total) if total > 0 else 0
            self.progress_bar.set(pct)
            self.progress_lbl.configure(text=f"Processed: {current} / {total} files ({int(pct*100)}%)")
        self.after(0, _prog)

    def setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(4, weight=1)

        # 1. Header Frame
        header = ctk.CTkFrame(self, corner_radius=12, fg_color="#111827")
        header.grid(row=0, column=0, padx=16, pady=(16, 8), sticky="ew")

        title_lbl = ctk.CTkLabel(
            header,
            text="AutoBackup Copier (24-Hr Delta Engine)",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#38bdf8"
        )
        title_lbl.pack(side="left", padx=16, pady=12)

        self.license_badge = ctk.CTkLabel(
            header,
            text="Checking License...",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#fbbf24"
        )
        self.license_badge.pack(side="right", padx=16, pady=12)

        # 2. License Status Bar & HWID Box
        lic_box = ctk.CTkFrame(self, corner_radius=10, fg_color="#1e293b")
        lic_box.grid(row=1, column=0, padx=16, pady=6, sticky="ew")

        hwid_text = f"HWID: {self.license_manager.hwid}"
        hwid_lbl = ctk.CTkLabel(lic_box, text=hwid_text, font=ctk.CTkFont(family="Consolas", size=11), text_color="#94a3b8")
        hwid_lbl.pack(side="left", padx=14, pady=8)

        self.key_entry = ctk.CTkEntry(
            lic_box,
            placeholder_text="Enter License Key",
            font=ctk.CTkFont(family="Consolas", size=11),
            width=220
        )
        self.key_entry.insert(0, self.config_data.get("licensing", {}).get("license_key", ""))
        self.key_entry.pack(side="left", padx=8, pady=8)

        verify_btn = ctk.CTkButton(
            lic_box,
            text="Verify / Activate",
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color="#0284c7",
            width=120,
            command=self.manual_verify_license
        )
        verify_btn.pack(side="left", padx=4, pady=8)

        # 3. Directory Configuration Card
        dir_frame = ctk.CTkFrame(self, corner_radius=12, fg_color="#1e293b")
        dir_frame.grid(row=2, column=0, padx=16, pady=6, sticky="ew")
        dir_frame.grid_columnconfigure(1, weight=1)

        b_cfg = self.config_data.get("backup_settings", {})

        # Source
        ctk.CTkLabel(dir_frame, text="Source Folder:", font=ctk.CTkFont(size=13, weight="bold")).grid(row=0, column=0, padx=16, pady=10, sticky="w")
        self.src_entry = ctk.CTkEntry(dir_frame, font=ctk.CTkFont(size=12))
        self.src_entry.insert(0, b_cfg.get("source_directory", "C:\\BackupSource"))
        self.src_entry.grid(row=0, column=1, padx=8, pady=10, sticky="ew")
        ctk.CTkButton(dir_frame, text="Browse", width=80, command=self.browse_src).grid(row=0, column=2, padx=16, pady=10)

        # Destination
        ctk.CTkLabel(dir_frame, text="Destination Folder:", font=ctk.CTkFont(size=13, weight="bold")).grid(row=1, column=0, padx=16, pady=10, sticky="w")
        self.dst_entry = ctk.CTkEntry(dir_frame, font=ctk.CTkFont(size=12))
        self.dst_entry.insert(0, b_cfg.get("destination_directory", "D:\\Backups\\AutoCopier"))
        self.dst_entry.grid(row=1, column=1, padx=8, pady=10, sticky="ew")
        ctk.CTkButton(dir_frame, text="Browse", width=80, command=self.browse_dst).grid(row=1, column=2, padx=16, pady=10)

        # 4. Actions & Progress Bar
        action_frame = ctk.CTkFrame(self, corner_radius=12, fg_color="#111827")
        action_frame.grid(row=3, column=0, padx=16, pady=6, sticky="ew")

        self.backup_btn = ctk.CTkButton(
            action_frame,
            text="▶ Run Delta Backup Now",
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#10b981",
            hover_color="#059669",
            height=38,
            command=self.start_manual_backup
        )
        self.backup_btn.pack(side="left", padx=16, pady=10)

        self.progress_lbl = ctk.CTkLabel(action_frame, text="Ready", font=ctk.CTkFont(size=12), text_color="#94a3b8")
        self.progress_lbl.pack(side="left", padx=12, pady=10)

        self.progress_bar = ctk.CTkProgressBar(action_frame, orientation="horizontal", height=12, progress_color="#38bdf8")
        self.progress_bar.pack(side="right", fill="x", expand=True, padx=16, pady=10)
        self.progress_bar.set(0.0)

        # 5. Activity Log Box
        log_frame = ctk.CTkFrame(self, corner_radius=12, fg_color="#0b1120")
        log_frame.grid(row=4, column=0, padx=16, pady=(6, 16), sticky="nsew")
        log_frame.grid_columnconfigure(0, weight=1)
        log_frame.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(log_frame, text="Backup & Licensing Activity Log", font=ctk.CTkFont(size=13, weight="bold"), text_color="#7dd3fc").grid(row=0, column=0, padx=12, pady=(10, 4), sticky="w")

        self.log_textbox = ctk.CTkTextbox(log_frame, font=ctk.CTkFont(family="Consolas", size=12), fg_color="#030712", text_color="#e2e8f0")
        self.log_textbox.grid(row=1, column=0, padx=12, pady=(0, 12), sticky="nsew")
        self.log_textbox.configure(state="disabled")

    def browse_src(self):
        f = filedialog.askdirectory(title="Select Source Folder")
        if f:
            self.src_entry.delete(0, "end")
            self.src_entry.insert(0, f)
            self.config_data["backup_settings"]["source_directory"] = f
            save_config(self.config_data)

    def browse_dst(self):
        f = filedialog.askdirectory(title="Select Destination Folder")
        if f:
            self.dst_entry.delete(0, "end")
            self.dst_entry.insert(0, f)
            self.config_data["backup_settings"]["destination_directory"] = f
            save_config(self.config_data)

    def manual_verify_license(self):
        new_key = self.key_entry.get().strip()
        self.config_data["licensing"]["license_key"] = new_key
        self.license_manager.license_key = new_key
        save_config(self.config_data)
        self.start_license_verification()

    def start_license_verification(self):
        def worker():
            valid, msg = self.license_manager.verify_license()
            self.log(f"License Check: {msg}")
            def update_ui():
                if valid:
                    self.license_badge.configure(text="● Active License", text_color="#34d399")
                    self.backup_btn.configure(state="normal")
                else:
                    self.license_badge.configure(text="● Unlicensed / Killswitch", text_color="#ef4444")
                    self.backup_btn.configure(state="disabled")
            self.after(0, update_ui)
        threading.Thread(target=worker, daemon=True).start()

    def start_manual_backup(self):
        if not self.license_manager.is_licensed:
            messagebox.showwarning("Unlicensed", "Valid hardware-locked license required to run delta backups.")
            return

        src = self.src_entry.get().strip()
        dst = self.dst_entry.get().strip()

        self.backup_btn.configure(state="disabled", text="Backing up...")

        def worker():
            try:
                self.backup_engine.execute_backup(src, dst)
                self.last_backup_time = time.time()
            finally:
                self.after(0, lambda: self.backup_btn.configure(state="normal", text="▶ Run Delta Backup Now"))

        threading.Thread(target=worker, daemon=True).start()

    def start_scheduler_loop(self):
        def scheduler():
            while True:
                time.sleep(30)
                # Check 24-hr schedule
                interval_hours = self.config_data.get("backup_settings", {}).get("backup_interval_hours", 24)
                interval_sec = interval_hours * 3600
                if self.config_data.get("backup_settings", {}).get("auto_backup_enabled", True):
                    if self.last_backup_time is None or (time.time() - self.last_backup_time) >= interval_sec:
                        if self.license_manager.is_licensed and not self.backup_engine.is_running:
                            self.log(f"Scheduled 24-Hour Delta Backup Triggered.")
                            src = self.src_entry.get().strip()
                            dst = self.dst_entry.get().strip()
                            self.backup_engine.execute_backup(src, dst)
                            self.last_backup_time = time.time()
        threading.Thread(target=scheduler, daemon=True).start()

if __name__ == "__main__":
    app = AutoBackupApp()
    app.mainloop()
