"""
AutoBackup Copier - Main Client GUI
Multi-Folder Delta Backup Automation with Hardware-Locked Licensing
Author: Digvijay Satappa Pankar
"""

import os
import sys
import json
import time
import threading
from datetime import datetime
from tkinter import filedialog, messagebox, ttk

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
            "folder_pairs": [
                {
                    "name": "ERP Financial Documents",
                    "source": "C:\\ERP_Data\\Documents",
                    "destination": "D:\\Backups\\ERP_Docs",
                    "enabled": True
                },
                {
                    "name": "MS SQL Database Dumps",
                    "source": "C:\\SQL_Backups",
                    "destination": "D:\\Backups\\SQL_Dumps",
                    "enabled": True
                }
            ],
            "backup_interval_hours": 24,
            "auto_backup_enabled": True,
            "verify_sha256": False,
            "retry_attempts_on_locked": 3,
            "retry_delay_seconds": 2,
            "included_extensions": [".bak", ".dmp", ".sql", ".pdf", ".xlsx", ".docx", ".zip"],
            "excluded_extensions": [".tmp", ".crdownload"],
            "excluded_directories": [".git", "node_modules", "temp", "tmp"]
        },
        "licensing": {
            "server_url": "https://digvijaypankar.pythonanywhere.com",
            "license_key": "ENTP-9401-2026-ABCD-EFGH",
            "client_seed": "CP_SEC_SEED_2026_DELTA_BACKUP_KEY",
            "offline_grace_hours": 72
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
        self.geometry("900x740")
        self.minsize(840, 660)

        # Licensing Engine
        lic_cfg = self.config_data.get("licensing", {})
        self.license_manager = LicenseManager(
            server_url=lic_cfg.get("server_url", "https://digvijaypankar.pythonanywhere.com"),
            license_key=lic_cfg.get("license_key", ""),
            client_seed=lic_cfg.get("client_seed", "CP_SEC_SEED_2026_DELTA_BACKUP_KEY"),
            offline_grace_hours=lic_cfg.get("offline_grace_hours", 72)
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

    def update_progress(self, current: int, total: int, pair_name: str):
        def _prog():
            pct = (current / total) if total > 0 else 0
            self.progress_bar.set(pct)
            self.progress_lbl.configure(text=f"[{pair_name}] {current}/{total} files ({int(pct*100)}%)")
        self.after(0, _prog)

    def setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(4, weight=1)

        # 1. Header Frame
        header = ctk.CTkFrame(self, corner_radius=12, fg_color="#111827")
        header.grid(row=0, column=0, padx=16, pady=(16, 8), sticky="ew")

        title_lbl = ctk.CTkLabel(
            header,
            text="AutoBackup Copier (Multi-Folder Delta Engine)",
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
            width=240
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

        # 3. Multi-Folder Backup Pairs List Frame
        pairs_card = ctk.CTkFrame(self, corner_radius=12, fg_color="#1e293b")
        pairs_card.grid(row=2, column=0, padx=16, pady=6, sticky="ew")

        top_pairs = ctk.CTkFrame(pairs_card, fg_color="transparent")
        top_pairs.pack(fill="x", padx=14, pady=(10, 4))

        ctk.CTkLabel(top_pairs, text="Configured Backup Pairs:", font=ctk.CTkFont(size=13, weight="bold")).pack(side="left")

        ctk.CTkButton(
            top_pairs,
            text="+ Add Folder Pair",
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color="#059669",
            width=130,
            command=self.add_new_folder_pair
        ).pack(side="right")

        # Treeview for folder pairs
        pair_table_frame = ctk.CTkFrame(pairs_card, fg_color="#0b1120")
        pair_table_frame.pack(fill="x", padx=14, pady=(4, 12))

        columns = ("Name", "Source", "Destination", "Status")
        self.pair_tree = ttk.Treeview(pair_table_frame, columns=columns, show="headings", height=4)
        self.pair_tree.heading("Name", text="Pair Name")
        self.pair_tree.heading("Source", text="Source Path")
        self.pair_tree.heading("Destination", text="Backup Destination")
        self.pair_tree.heading("Status", text="Status")

        self.pair_tree.column("Name", width=160)
        self.pair_tree.column("Source", width=260)
        self.pair_tree.column("Destination", width=260)
        self.pair_tree.column("Status", width=80)
        self.pair_tree.pack(fill="x", padx=2, pady=2)

        self.refresh_pairs_table()

        # 4. Action & Progress Bar
        action_frame = ctk.CTkFrame(self, corner_radius=12, fg_color="#111827")
        action_frame.grid(row=3, column=0, padx=16, pady=6, sticky="ew")

        self.backup_btn = ctk.CTkButton(
            action_frame,
            text="▶ Run Multi-Folder Delta Backup",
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

    def refresh_pairs_table(self):
        for row in self.pair_tree.get_children():
            self.pair_tree.delete(row)
        for pair in self.config_data.get("backup_settings", {}).get("folder_pairs", []):
            st = "Active" if pair.get("enabled", True) else "Disabled"
            self.pair_tree.insert("", "end", values=(
                pair.get("name", "Pair"),
                pair.get("source", ""),
                pair.get("destination", ""),
                st
            ))

    def add_new_folder_pair(self):
        src = filedialog.askdirectory(title="Select Source Folder to Backup")
        if not src:
            return
        dst = filedialog.askdirectory(title="Select Destination Backup Folder")
        if not dst:
            return

        pair_name = os.path.basename(src) or "Custom Backup"
        new_pair = {
            "name": pair_name,
            "source": os.path.abspath(src),
            "destination": os.path.abspath(dst),
            "enabled": True
        }
        self.config_data["backup_settings"]["folder_pairs"].append(new_pair)
        save_config(self.config_data)
        self.refresh_pairs_table()
        self.log(f"Added backup pair: [{pair_name}] '{src}' → '{dst}'")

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

        self.backup_btn.configure(state="disabled", text="Backing up...")

        def worker():
            try:
                self.backup_engine.execute_all_pairs()
                self.last_backup_time = time.time()
            finally:
                self.after(0, lambda: self.backup_btn.configure(state="normal", text="▶ Run Multi-Folder Delta Backup"))

        threading.Thread(target=worker, daemon=True).start()

    def start_scheduler_loop(self):
        def scheduler():
            while True:
                time.sleep(30)
                interval_hours = self.config_data.get("backup_settings", {}).get("backup_interval_hours", 24)
                interval_sec = interval_hours * 3600
                if self.config_data.get("backup_settings", {}).get("auto_backup_enabled", True):
                    if self.last_backup_time is None or (time.time() - self.last_backup_time) >= interval_sec:
                        if self.license_manager.is_licensed and not self.backup_engine.is_running:
                            self.log("Scheduled 24-Hour Delta Backup Cycle Triggered.")
                            self.backup_engine.execute_all_pairs()
                            self.last_backup_time = time.time()
        threading.Thread(target=scheduler, daemon=True).start()

if __name__ == "__main__":
    app = AutoBackupApp()
    app.mainloop()
