"""
Boost & RAM Free Software - Main GUI Application
Single-Instance Mutex, Windows Startup, Live CustomTkinter Dashboard & System Tray
Author: Digvijay Satappa Pankar
"""

import os
import sys
import json
import time
import shutil
import threading
import datetime
import winreg
from pathlib import Path

# Win32 Single-Instance Mutex & Window Activation
try:
    import win32event
    import win32api
    import win32gui
    import win32con
    WIN32_AVAILABLE = True
except ImportError:
    WIN32_AVAILABLE = False

# GUI Framework: CustomTkinter with Tkinter fallback
try:
    import customtkinter as ctk
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("blue")
    CTK_AVAILABLE = True
except ImportError:
    CTK_AVAILABLE = False
    import tkinter as ctk
    from tkinter import ttk

import psutil
from PIL import Image, ImageDraw

# Import local engines
from memory_cleaner import optimize_memory, is_admin
from disk_cleaner import scan_all, deep_clean

# System Tray support
try:
    import pystray
    from pystray import MenuItem as item
    PYSTRAY_AVAILABLE = True
except ImportError:
    PYSTRAY_AVAILABLE = False

WINDOW_TITLE = "Boost & RAM Free Software - Digvijay Pankar"
MUTEX_NAME = "Global\\BoostRAMOptimizer_Mutex_DigvijayPankar"
CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")

def enforce_single_instance():
    """
    Ensures only a single instance of the application runs.
    If already running, activates and brings the existing window to the foreground.
    """
    if not WIN32_AVAILABLE:
        return None

    try:
        mutex = win32event.CreateMutex(None, False, MUTEX_NAME)
        last_error = win32api.GetLastError()
        ERROR_ALREADY_EXISTS = 183

        if last_error == ERROR_ALREADY_EXISTS:
            # Find and bring existing window forward
            hwnd = win32gui.FindWindow(None, WINDOW_TITLE)
            if hwnd:
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
                win32gui.SetForegroundWindow(hwnd)
            sys.exit(0)
        return mutex
    except Exception:
        return None

def load_config() -> dict:
    default_config = {
        "auto_boost_enabled": True,
        "ram_threshold_percent": 75,
        "cooldown_seconds": 60,
        "poll_interval_seconds": 3,
        "run_on_startup": False,
        "minimize_to_tray_on_close": True,
        "deep_cleanup": {
            "clean_user_temp": True,
            "clean_windows_temp": True,
            "clean_prefetch": True,
            "clean_thumbnails": True,
            "clean_crash_dumps": True,
            "clean_windows_update": False
        },
        "process_whitelist": [
            "System", "Registry", "smss.exe", "csrss.exe", "wininit.exe",
            "services.exe", "lsass.exe", "svchost.exe", "sqlservr.exe"
        ]
    }
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                loaded = json.load(f)
                default_config.update(loaded)
        except Exception:
            pass
    return default_config

def save_config(config: dict):
    try:
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2)
    except Exception:
        pass

def set_windows_startup(enable: bool):
    """Adds or removes the application from HKCU Windows Run registry."""
    key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
    app_name = "BoostRAMOptimizer"
    if getattr(sys, 'frozen', False):
        exe_path = f'"{sys.executable}"'
    else:
        exe_path = f'"{sys.executable}" "{os.path.abspath(__file__)}"'

    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE)
        if enable:
            winreg.SetValueEx(key, app_name, 0, winreg.REG_SZ, exe_path)
        else:
            try:
                winreg.DeleteValue(key, app_name)
            except FileNotFoundError:
                pass
        winreg.CloseKey(key)
    except Exception:
        pass


class BoostApp(ctk.CTk if CTK_AVAILABLE else ctk.Tk):
    def __init__(self, mutex_handle=None):
        super().__init__()
        self.mutex_handle = mutex_handle

        self.config_data = load_config()
        self.title(WINDOW_TITLE)
        self.geometry("860x700")
        self.minsize(800, 640)

        # State Variables
        self.auto_boost_var = ctk.BooleanVar(value=self.config_data.get("auto_boost_enabled", True))
        self.threshold_var = ctk.IntVar(value=self.config_data.get("ram_threshold_percent", 75))
        self.startup_var = ctk.BooleanVar(value=self.config_data.get("run_on_startup", False))
        self.cooldown_var = ctk.IntVar(value=self.config_data.get("cooldown_seconds", 60))
        self.last_boost_time = 0.0
        self.is_boosting = False
        self.is_cleaning = False
        self.tray_icon = None
        self.tray_thread = None

        self.setup_ui()
        self.start_monitoring_thread()

        if PYSTRAY_AVAILABLE:
            self.setup_tray_icon()

        # Handle Window Close
        self.protocol("WM_DELETE_WINDOW", self.on_window_close)

    def log(self, message: str):
        """Append message with timestamp to activity log."""
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        self.log_textbox.configure(state="normal")
        self.log_textbox.insert("end", log_entry)
        self.log_textbox.see("end")
        self.log_textbox.configure(state="disabled")

    def setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(4, weight=1)

        # 1. Header Banner
        header_frame = ctk.CTkFrame(self, corner_radius=12, fg_color="#111827")
        header_frame.grid(row=0, column=0, padx=16, pady=(16, 8), sticky="ew")

        title_lbl = ctk.CTkLabel(
            header_frame,
            text="Boost & RAM Free Software",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#38bdf8"
        )
        title_lbl.pack(side="left", padx=16, pady=12)

        admin_status = "Admin Mode (Standby Purge Active)" if is_admin() else "Standard User (Working Set Trim Active)"
        admin_color = "#34d399" if is_admin() else "#fbbf24"
        self.admin_lbl = ctk.CTkLabel(
            header_frame,
            text=f"● {admin_status}",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=admin_color
        )
        self.admin_lbl.pack(side="right", padx=16, pady=12)

        # 2. Main Dashboard Cards Grid
        cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        cards_frame.grid(row=1, column=0, padx=16, pady=6, sticky="ew")
        cards_frame.grid_columnconfigure((0, 1), weight=1)

        # Card Left: RAM Status & Smart Boost
        ram_card = ctk.CTkFrame(cards_frame, corner_radius=12, fg_color="#1e293b")
        ram_card.grid(row=0, column=0, padx=(0, 8), pady=0, sticky="nsew")

        ram_title = ctk.CTkLabel(
            ram_card,
            text="RAM Optimizer (Smart Boost)",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color="#f8fafc"
        )
        ram_title.pack(anchor="w", padx=16, pady=(12, 4))

        self.ram_detail_lbl = ctk.CTkLabel(
            ram_card,
            text="Used: -- GB / Total: -- GB (--%)",
            font=ctk.CTkFont(size=13),
            text_color="#94a3b8"
        )
        self.ram_detail_lbl.pack(anchor="w", padx=16, pady=2)

        self.ram_progress = ctk.CTkProgressBar(ram_card, orientation="horizontal", height=14)
        self.ram_progress.pack(fill="x", padx=16, pady=8)
        self.ram_progress.set(0.0)

        self.boost_btn = ctk.CTkButton(
            ram_card,
            text="⚡ Boost Now",
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#0284c7",
            hover_color="#0369a1",
            height=36,
            command=self.manual_boost
        )
        self.boost_btn.pack(fill="x", padx=16, pady=(8, 14))

        # Card Right: Disk C: Storage & Deep Cleanup
        disk_card = ctk.CTkFrame(cards_frame, corner_radius=12, fg_color="#1e293b")
        disk_card.grid(row=0, column=1, padx=(8, 0), pady=0, sticky="nsew")

        disk_title = ctk.CTkLabel(
            disk_card,
            text="Local Disk (C:) Deep Cleanup",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color="#f8fafc"
        )
        disk_title.pack(anchor="w", padx=16, pady=(12, 4))

        self.disk_detail_lbl = ctk.CTkLabel(
            disk_card,
            text="C: Free: -- GB | Reclaimable: Scanning...",
            font=ctk.CTkFont(size=13),
            text_color="#94a3b8"
        )
        self.disk_detail_lbl.pack(anchor="w", padx=16, pady=2)

        self.disk_progress = ctk.CTkProgressBar(disk_card, orientation="horizontal", height=14, progress_color="#10b981")
        self.disk_progress.pack(fill="x", padx=16, pady=8)
        self.disk_progress.set(0.0)

        self.clean_btn = ctk.CTkButton(
            disk_card,
            text="🧹 Scan & Clean Disk",
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#059669",
            hover_color="#047857",
            height=36,
            command=self.manual_deep_clean
        )
        self.clean_btn.pack(fill="x", padx=16, pady=(8, 14))

        # 3. Before / After Optimization Banner
        self.stats_banner = ctk.CTkFrame(self, corner_radius=10, fg_color="#0f172a", border_width=1, border_color="#334155")
        self.stats_banner.grid(row=2, column=0, padx=16, pady=6, sticky="ew")

        self.stats_lbl = ctk.CTkLabel(
            self.stats_banner,
            text="Status: Ready for optimization. Auto-boost will trigger automatically when RAM exceeds threshold.",
            font=ctk.CTkFont(size=12),
            text_color="#94a3b8"
        )
        self.stats_lbl.pack(padx=14, pady=8)

        # 4. Settings & Automation Bar
        settings_frame = ctk.CTkFrame(self, corner_radius=12, fg_color="#111827")
        settings_frame.grid(row=3, column=0, padx=16, pady=6, sticky="ew")

        # Auto Boost Switch
        self.auto_switch = ctk.CTkSwitch(
            settings_frame,
            text="Auto-Boost",
            variable=self.auto_boost_var,
            command=self.on_settings_change,
            font=ctk.CTkFont(size=13, weight="bold"),
            progress_color="#0284c7"
        )
        self.auto_switch.pack(side="left", padx=16, pady=10)

        # Threshold Slider & Label
        self.slider_label = ctk.CTkLabel(
            settings_frame,
            text=f"Trigger at >{self.threshold_var.get()}% RAM",
            font=ctk.CTkFont(size=12),
            text_color="#cbd5e1"
        )
        self.slider_label.pack(side="left", padx=(8, 4), pady=10)

        self.threshold_slider = ctk.CTkSlider(
            settings_frame,
            from_=50,
            to=95,
            number_of_steps=9,
            variable=self.threshold_var,
            command=self.on_slider_change,
            width=120
        )
        self.threshold_slider.pack(side="left", padx=(0, 14), pady=10)

        # Windows Startup Switch
        self.startup_switch = ctk.CTkSwitch(
            settings_frame,
            text="Start with Windows",
            variable=self.startup_var,
            command=self.on_startup_change,
            font=ctk.CTkFont(size=12)
        )
        self.startup_switch.pack(side="right", padx=16, pady=10)

        # 5. Activity Logs Frame
        log_frame = ctk.CTkFrame(self, corner_radius=12, fg_color="#0b1120")
        log_frame.grid(row=4, column=0, padx=16, pady=(6, 16), sticky="nsew")
        log_frame.grid_columnconfigure(0, weight=1)
        log_frame.grid_rowconfigure(1, weight=1)

        log_header = ctk.CTkLabel(
            log_frame,
            text="Live Activity & Optimization Telemetry",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#7dd3fc"
        )
        log_header.grid(row=0, column=0, padx=12, pady=(10, 4), sticky="w")

        self.log_textbox = ctk.CTkTextbox(
            log_frame,
            font=ctk.CTkFont(family="Consolas", size=12),
            text_color="#e2e8f0",
            fg_color="#030712"
        )
        self.log_textbox.grid(row=1, column=0, padx=12, pady=(0, 12), sticky="nsew")
        self.log_textbox.configure(state="disabled")

        self.log("Engine initialized. Single-instance mutex locked.")
        self.log(f"Operating Mode: {admin_status}")
        self.update_disk_summary()

    def update_ram_ui(self, vm):
        used_gb = (vm.total - vm.available) / (1024**3)
        total_gb = vm.total / (1024**3)
        percent = vm.percent

        self.ram_detail_lbl.configure(text=f"Used: {used_gb:.2f} GB / Total: {total_gb:.2f} GB ({percent:.1f}%)")
        self.ram_progress.set(percent / 100.0)

        if percent > 85:
            self.ram_progress.configure(progress_color="#ef4444")
        elif percent > 70:
            self.ram_progress.configure(progress_color="#f59e0b")
        else:
            self.ram_progress.configure(progress_color="#38bdf8")

        # Update Tray Tooltip dynamically
        if self.tray_icon and PYSTRAY_AVAILABLE:
            try:
                self.tray_icon.title = f"Boost & RAM Free: {percent:.1f}% RAM ({used_gb:.1f}/{total_gb:.1f} GB)"
            except Exception:
                pass

    def update_disk_summary(self):
        def worker():
            try:
                c_usage = shutil.disk_usage("C:\\")
                free_gb = c_usage.free / (1024**3)
                total_gb = c_usage.total / (1024**3)
                used_pct = ((c_usage.total - c_usage.free) / c_usage.total) * 100

                scan = scan_all()
                reclaimable_mb = scan.get("total_mb", 0)

                def update():
                    self.disk_detail_lbl.configure(
                        text=f"Free: {free_gb:.1f} GB of {total_gb:.1f} GB | Reclaimable: ~{reclaimable_mb:.0f} MB"
                    )
                    self.disk_progress.set(used_pct / 100.0)
                self.after(0, update)
            except Exception:
                pass
        threading.Thread(target=worker, daemon=True).start()

    def on_slider_change(self, val):
        val_int = int(val)
        self.slider_label.configure(text=f"Trigger at >{val_int}% RAM")
        self.on_settings_change()

    def on_settings_change(self):
        self.config_data["auto_boost_enabled"] = self.auto_boost_var.get()
        self.config_data["ram_threshold_percent"] = int(self.threshold_var.get())
        save_config(self.config_data)

    def on_startup_change(self):
        enabled = self.startup_var.get()
        self.config_data["run_on_startup"] = enabled
        save_config(self.config_data)
        set_windows_startup(enabled)
        state_str = "enabled" if enabled else "disabled"
        self.log(f"Windows startup {state_str}.")

    def manual_boost(self):
        if self.is_boosting:
            return
        threading.Thread(target=self.run_boost_pipeline, args=("Manual Boost",), daemon=True).start()

    def run_boost_pipeline(self, trigger_source: str):
        self.is_boosting = True
        self.boost_btn.configure(state="disabled", text="Trimming...")
        self.log(f"{trigger_source} initiated...")

        try:
            res = optimize_memory(self.config_data.get("process_whitelist"))
            self.last_boost_time = time.time()
            banner_msg = (
                f"✓ Last Boost: Freed {res['freed_mb']} MB (Trimmed {res['trimmed_processes']} processes). "
                f"RAM: {res['percent_before']}% → {res['percent_after']}%."
            )
            self.after(0, lambda: self.stats_lbl.configure(text=banner_msg, text_color="#34d399"))
            self.log(banner_msg)
            if res['standby_purged']:
                self.log("Standby RAM cache purged successfully via NTDLL.")
        except Exception as e:
            self.log(f"Boost error: {str(e)}")
        finally:
            self.is_boosting = False
            self.after(0, lambda: self.boost_btn.configure(state="normal", text="⚡ Boost Now"))

    def manual_deep_clean(self):
        if self.is_cleaning:
            return
        self.is_cleaning = True
        self.clean_btn.configure(state="disabled", text="Cleaning...")
        self.log("Starting Deep Disk Cleanup...")

        def worker():
            try:
                res = deep_clean(self.config_data.get("deep_cleanup"))
                clean_msg = (
                    f"✓ Disk Cleaned: Freed {res['total_freed_mb']} MB across {res['total_deleted_files']} files. "
                    f"({res['total_skipped_files']} in-use files safely skipped)."
                )
                self.log(clean_msg)
                self.after(0, lambda: self.stats_lbl.configure(text=clean_msg, text_color="#38bdf8"))
                self.update_disk_summary()
            except Exception as e:
                self.log(f"Cleanup error: {str(e)}")
            finally:
                self.is_cleaning = False
                self.after(0, lambda: self.clean_btn.configure(state="normal", text="🧹 Scan & Clean Disk"))

        threading.Thread(target=worker, daemon=True).start()

    # ----------------------------------------------------
    # Background Daemon: RAM Polling & Auto-Boost Loop
    # ----------------------------------------------------
    def start_monitoring_thread(self):
        def monitor_loop():
            poll_interval = self.config_data.get("poll_interval_seconds", 3)
            cooldown = self.config_data.get("cooldown_seconds", 60)

            while True:
                try:
                    vm = psutil.virtual_memory()
                    self.after(0, self.update_ram_ui, vm)

                    # Check Auto-Boost Condition
                    if self.auto_boost_var.get() and not self.is_boosting:
                        threshold = self.threshold_var.get()
                        now = time.time()
                        if vm.percent >= threshold:
                            if (now - self.last_boost_time) >= cooldown:
                                self.log(f"Auto-Boost triggered: RAM usage {vm.percent:.1f}% >= threshold {threshold}%.")
                                self.run_boost_pipeline("Auto-Boost Daemon")
                except Exception:
                    pass

                time.sleep(poll_interval)

        t = threading.Thread(target=monitor_loop, daemon=True)
        t.start()

    # ----------------------------------------------------
    # System Tray Integration
    # ----------------------------------------------------
    def create_tray_image(self):
        image = Image.new('RGBA', (64, 64), color=(0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        draw.ellipse([4, 4, 60, 60], fill="#0284c7", outline="#38bdf8", width=3)
        draw.text((18, 20), "RAM", fill="#ffffff")
        return image

    def setup_tray_icon(self):
        icon_img = self.create_tray_image()
        menu = (
            item('Open Dashboard', self.show_window, default=True),
            item('Boost Now', lambda: self.run_boost_pipeline("Tray Boost")),
            item('Deep Cleanup', self.manual_deep_clean),
            item('Toggle Auto-Boost', self.toggle_auto_boost_from_tray),
            item('Exit', self.quit_app)
        )
        self.tray_icon = pystray.Icon("BoostRAMOptimizer", icon_img, "Boost & RAM Free Software", menu)
        self.tray_thread = threading.Thread(target=self.tray_icon.run, daemon=True)
        self.tray_thread.start()

    def toggle_auto_boost_from_tray(self):
        cur = self.auto_boost_var.get()
        self.auto_boost_var.set(not cur)
        self.on_settings_change()
        self.log(f"Auto-Boost toggled to {not cur} via tray.")

    def show_window(self):
        self.after(0, self.deiconify)
        self.after(0, self.lift)

    def on_window_close(self):
        if self.config_data.get("minimize_to_tray_on_close", True) and PYSTRAY_AVAILABLE:
            self.withdraw()
            self.log("Minimized to System Tray.")
        else:
            self.quit_app()

    def quit_app(self):
        if self.tray_icon:
            self.tray_icon.stop()
        self.destroy()
        sys.exit(0)


if __name__ == "__main__":
    mutex = enforce_single_instance()
    app = BoostApp(mutex_handle=mutex)
    app.mainloop()
