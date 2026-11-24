"""
Date Changer Utility - Main GUI Application
Precision File/Folder Timestamp Modifier & Guarded Windows System Clock Manager
Author: Digvijay Satappa Pankar
"""

import os
import sys
import json
import threading
from datetime import datetime, timedelta
from tkinter import filedialog, messagebox, ttk

try:
    import customtkinter as ctk
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("blue")
    CTK_AVAILABLE = True
except ImportError:
    CTK_AVAILABLE = False
    import tkinter as ctk

from timestamp_manager import (
    get_file_timestamps,
    set_file_timestamps,
    set_windows_system_clock
)

CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")

class DateChangerApp(ctk.CTk if CTK_AVAILABLE else ctk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Date Changer Utility - Digvijay Pankar")
        self.geometry("960x740")
        self.minsize(880, 660)

        self.file_items = []
        self.include_subfolders = ctk.BooleanVar(value=True)
        self.mod_created_var = ctk.BooleanVar(value=True)
        self.mod_modified_var = ctk.BooleanVar(value=True)
        self.mod_accessed_var = ctk.BooleanVar(value=False)
        self.selected_preset = ctk.StringVar(value="Set to Now (Current Date & Time)")

        self.setup_ui()
        self.start_clock_ticker()

    def log(self, msg: str):
        ts = datetime.now().strftime("%H:%M:%S")
        self.log_textbox.configure(state="normal")
        self.log_textbox.insert("end", f"[{ts}] {msg}\n")
        self.log_textbox.see("end")
        self.log_textbox.configure(state="disabled")

    def setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Header Frame
        header = ctk.CTkFrame(self, corner_radius=12, fg_color="#111827")
        header.grid(row=0, column=0, padx=16, pady=(16, 8), sticky="ew")

        ctk.CTkLabel(
            header,
            text="Date Changer Utility (Win32 Timestamp Precision)",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#38bdf8"
        ).pack(side="left", padx=16, pady=12)

        self.clock_lbl = ctk.CTkLabel(
            header,
            text="System Clock: --:--:--",
            font=ctk.CTkFont(family="Consolas", size=12, weight="bold"),
            text_color="#34d399"
        )
        self.clock_lbl.pack(side="right", padx=16, pady=12)

        # Tabview
        self.tabview = ctk.CTkTabview(self, corner_radius=12)
        self.tabview.grid(row=1, column=0, padx=16, pady=(0, 16), sticky="nsew")

        self.tab_files = self.tabview.add("File & Folder Timestamps")
        self.tab_system = self.tabview.add("⚠️ Guarded System Clock")

        self.build_files_tab()
        self.build_system_tab()

    # ----------------------------------------------------
    # TAB 1: File & Folder Timestamps
    # ----------------------------------------------------
    def build_files_tab(self):
        tab = self.tab_files
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(1, weight=1)

        # Controls Bar
        ctrl_frame = ctk.CTkFrame(tab, fg_color="#1e293b", corner_radius=10)
        ctrl_frame.grid(row=0, column=0, padx=8, pady=8, sticky="ew")

        ctk.CTkButton(ctrl_frame, text="📄 Add Files", width=100, command=self.add_files).pack(side="left", padx=8, pady=8)
        ctk.CTkButton(ctrl_frame, text="📁 Add Folder", width=100, command=self.add_folder).pack(side="left", padx=4, pady=8)
        ctk.CTkCheckBox(ctrl_frame, text="Include Subfolders Recursively", variable=self.include_subfolders).pack(side="left", padx=10, pady=8)
        ctk.CTkButton(ctrl_frame, text="Clear List", fg_color="#ef4444", hover_color="#dc2626", width=80, command=self.clear_items).pack(side="right", padx=8, pady=8)

        # Table Grid (Treeview)
        table_frame = ctk.CTkFrame(tab, fg_color="#0b1120", corner_radius=10)
        table_frame.grid(row=1, column=0, padx=8, pady=4, sticky="nsew")
        table_frame.grid_columnconfigure(0, weight=1)
        table_frame.grid_rowconfigure(0, weight=1)

        columns = ("Name", "Type", "Created", "Modified", "Accessed", "Path")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=8)

        self.tree.heading("Name", text="Item Name", command=lambda: self.sort_tree("Name", False))
        self.tree.heading("Type", text="Type", command=lambda: self.sort_tree("Type", False))
        self.tree.heading("Created", text="Created Time", command=lambda: self.sort_tree("Created", False))
        self.tree.heading("Modified", text="Modified Time", command=lambda: self.sort_tree("Modified", False))
        self.tree.heading("Accessed", text="Accessed Time", command=lambda: self.sort_tree("Accessed", False))
        self.tree.heading("Path", text="Full Path")

        self.tree.column("Name", width=170)
        self.tree.column("Type", width=70)
        self.tree.column("Created", width=145)
        self.tree.column("Modified", width=145)
        self.tree.column("Accessed", width=145)
        self.tree.column("Path", width=180)

        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=0, column=1, sticky="ns")

        # Bottom Options & Date Editor Panel
        editor_frame = ctk.CTkFrame(tab, fg_color="#111827", corner_radius=10)
        editor_frame.grid(row=2, column=0, padx=8, pady=8, sticky="ew")

        # Checkboxes for target fields
        chk_box = ctk.CTkFrame(editor_frame, fg_color="transparent")
        chk_box.pack(fill="x", padx=12, pady=(10, 4))
        ctk.CTkLabel(chk_box, text="Update Target Fields:", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=(0, 10))
        ctk.CTkCheckBox(chk_box, text="Created Date", variable=self.mod_created_var).pack(side="left", padx=8)
        ctk.CTkCheckBox(chk_box, text="Modified Date", variable=self.mod_modified_var).pack(side="left", padx=8)
        ctk.CTkCheckBox(chk_box, text="Accessed Date", variable=self.mod_accessed_var).pack(side="left", padx=8)

        # Preset & Custom Date Inputs
        date_input_box = ctk.CTkFrame(editor_frame, fg_color="transparent")
        date_input_box.pack(fill="x", padx=12, pady=6)

        ctk.CTkLabel(date_input_box, text="Preset:").pack(side="left", padx=(0, 6))
        self.preset_combo = ctk.CTkComboBox(
            date_input_box,
            values=[
                "Set to Now (Current Date & Time)",
                "Match Modified to Created",
                "Match Created to Modified",
                "Offset +1 Day",
                "Offset -1 Day",
                "Custom Date & Time"
            ],
            variable=self.selected_preset,
            command=self.on_preset_change,
            width=250
        )
        self.preset_combo.pack(side="left", padx=6)

        # Custom Date Inputs
        self.custom_date_entry = ctk.CTkEntry(date_input_box, placeholder_text="YYYY-MM-DD", width=110)
        self.custom_date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.custom_date_entry.pack(side="left", padx=6)

        self.custom_time_entry = ctk.CTkEntry(date_input_box, placeholder_text="HH:MM:SS", width=90)
        self.custom_time_entry.insert(0, datetime.now().strftime("%H:%M:%S"))
        self.custom_time_entry.pack(side="left", padx=6)

        self.apply_btn = ctk.CTkButton(
            date_input_box,
            text="⚡ Apply Timestamps",
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#0284c7",
            hover_color="#0369a1",
            command=self.apply_timestamp_changes
        )
        self.apply_btn.pack(side="right", padx=6)

        # Log box inside files tab
        self.log_textbox = ctk.CTkTextbox(tab, height=90, font=ctk.CTkFont(family="Consolas", size=11), fg_color="#030712", text_color="#cbd5e1")
        self.log_textbox.grid(row=3, column=0, padx=8, pady=(0, 6), sticky="ew")
        self.log_textbox.configure(state="disabled")

    def sort_tree(self, col, reverse):
        l = [(self.tree.set(k, col), k) for k in self.tree.get_children("")]
        l.sort(reverse=reverse)
        for index, (val, k) in enumerate(l):
            self.tree.move(k, "", index)
        self.tree.heading(col, command=lambda: self.sort_tree(col, not reverse))

    def on_preset_change(self, choice):
        if "Set to Now" in choice:
            now = datetime.now()
            self.custom_date_entry.delete(0, "end")
            self.custom_date_entry.insert(0, now.strftime("%Y-%m-%d"))
            self.custom_time_entry.delete(0, "end")
            self.custom_time_entry.insert(0, now.strftime("%H:%M:%S"))

    def add_files(self):
        files = filedialog.askopenfilenames(title="Select Files to Modify")
        if files:
            for f in files:
                f_abs = os.path.abspath(f)
                if f_abs not in self.file_items:
                    self.file_items.append(f_abs)
            self.refresh_table()

    def add_folder(self):
        folder = filedialog.askdirectory(title="Select Folder")
        if folder:
            f_abs = os.path.abspath(folder)
            if self.include_subfolders.get():
                for root, dirs, files in os.walk(f_abs):
                    for d in dirs:
                        p = os.path.join(root, d)
                        if p not in self.file_items:
                            self.file_items.append(p)
                    for f in files:
                        p = os.path.join(root, f)
                        if p not in self.file_items:
                            self.file_items.append(p)
            else:
                for item in os.listdir(f_abs):
                    p = os.path.join(f_abs, item)
                    if p not in self.file_items:
                        self.file_items.append(p)
            self.refresh_table()

    def clear_items(self):
        self.file_items.clear()
        self.refresh_table()

    def refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        for p in self.file_items:
            info = get_file_timestamps(p)
            item_name = os.path.basename(p) or p
            itype = "Folder" if info["is_dir"] else "File"
            self.tree.insert("", "end", values=(
                item_name,
                itype,
                info.get("created_str", ""),
                info.get("modified_str", ""),
                info.get("accessed_str", ""),
                p
            ))

    def apply_timestamp_changes(self):
        if not self.file_items:
            messagebox.showinfo("Empty List", "Please add files or folders first.")
            return

        preset = self.selected_preset.get()
        date_str = self.custom_date_entry.get().strip()
        time_str = self.custom_time_entry.get().strip()

        try:
            custom_dt = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M:%S")
        except ValueError:
            messagebox.showerror("Invalid Date", "Please enter valid date in YYYY-MM-DD and time in HH:MM:SS format.")
            return

        mod_created = self.mod_created_var.get()
        mod_modified = self.mod_modified_var.get()
        mod_accessed = self.mod_accessed_var.get()

        if not (mod_created or mod_modified or mod_accessed):
            messagebox.showwarning("No Target", "Select at least one timestamp field to update (Created, Modified, or Accessed).")
            return

        self.log(f"Applying '{preset}' to {len(self.file_items)} items...")
        success_count = 0
        fail_count = 0

        for path in self.file_items:
            cur = get_file_timestamps(path)
            target_created = None
            target_modified = None
            target_accessed = None

            if "Set to Now" in preset:
                now = datetime.now()
                if mod_created: target_created = now
                if mod_modified: target_modified = now
                if mod_accessed: target_accessed = now
            elif "Match Modified to Created" in preset:
                if mod_modified: target_modified = cur.get("created")
            elif "Match Created to Modified" in preset:
                if mod_created: target_created = cur.get("modified")
            elif "Offset +1 Day" in preset:
                if mod_created and cur.get("created"): target_created = cur.get("created") + timedelta(days=1)
                if mod_modified and cur.get("modified"): target_modified = cur.get("modified") + timedelta(days=1)
                if mod_accessed and cur.get("accessed"): target_accessed = cur.get("accessed") + timedelta(days=1)
            elif "Offset -1 Day" in preset:
                if mod_created and cur.get("created"): target_created = cur.get("created") - timedelta(days=1)
                if mod_modified and cur.get("modified"): target_modified = cur.get("modified") - timedelta(days=1)
                if mod_accessed and cur.get("accessed"): target_accessed = cur.get("accessed") - timedelta(days=1)
            else: # Custom
                if mod_created: target_created = custom_dt
                if mod_modified: target_modified = custom_dt
                if mod_accessed: target_accessed = custom_dt

            ok = set_file_timestamps(path, target_created, target_modified, target_accessed)
            if ok:
                success_count += 1
            else:
                fail_count += 1
                self.log(f"[PERMISSION ERROR] Could not modify {os.path.basename(path)}")

        self.log(f"Completed! Successfully updated: {success_count}, Failed/Skipped: {fail_count}.")
        self.refresh_table()

    # ----------------------------------------------------
    # TAB 2: Guarded System Clock Modification
    # ----------------------------------------------------
    def build_system_tab(self):
        tab = self.tab_system
        tab.grid_columnconfigure(0, weight=1)

        # Danger Banner
        banner = ctk.CTkFrame(tab, fg_color="rgba(244, 63, 94, 0.15)", border_width=1, border_color="#f43f5e", corner_radius=12)
        banner.grid(row=0, column=0, padx=16, pady=16, sticky="ew")

        ctk.CTkLabel(
            banner,
            text="⚠️ SYSTEM CLOCK GUARD - ELEVATED OPERATING SYSTEM SETTING",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#fb7185"
        ).pack(padx=16, pady=(12, 4), anchor="w")

        ctk.CTkLabel(
            banner,
            text="Modifying the Windows operating system date and time impacts SSL/TLS security certificates,\n"
                 "Kerberos tokens, software licensing engines, and system-wide scheduled tasks.\n"
                 "This feature requires Administrator elevation and strict manual confirmation.",
            font=ctk.CTkFont(size=12),
            text_color="#fecdd3",
            justify="left"
        ).pack(padx=16, pady=(0, 12), anchor="w")

        # Clock Setting Form
        form_frame = ctk.CTkFrame(tab, fg_color="#111827", corner_radius=12)
        form_frame.grid(row=1, column=0, padx=16, pady=8, sticky="ew")

        ctk.CTkLabel(form_frame, text="Target System Date & Time:", font=ctk.CTkFont(size=13, weight="bold")).pack(padx=16, pady=(12, 6), anchor="w")

        input_row = ctk.CTkFrame(form_frame, fg_color="transparent")
        input_row.pack(fill="x", padx=16, pady=4)

        ctk.CTkLabel(input_row, text="Date (YYYY-MM-DD):").pack(side="left", padx=(0, 6))
        self.sys_date_entry = ctk.CTkEntry(input_row, width=130)
        self.sys_date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.sys_date_entry.pack(side="left", padx=6)

        ctk.CTkLabel(input_row, text="Time (HH:MM:SS):").pack(side="left", padx=(12, 6))
        self.sys_time_entry = ctk.CTkEntry(input_row, width=110)
        self.sys_time_entry.insert(0, datetime.now().strftime("%H:%M:%S"))
        self.sys_time_entry.pack(side="left", padx=6)

        self.sys_confirm_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            form_frame,
            text="I explicitly acknowledge and accept the operational risks of adjusting the OS system clock.",
            variable=self.sys_confirm_var,
            text_color="#f87171"
        ).pack(padx=16, pady=12, anchor="w")

        ctk.CTkButton(
            form_frame,
            text="Adjust Windows System Clock",
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#e11d48",
            hover_color="#be123c",
            height=36,
            command=self.apply_system_clock_change
        ).pack(padx=16, pady=(0, 16), anchor="w")

    def apply_system_clock_change(self):
        if not self.sys_confirm_var.get():
            messagebox.showerror("Confirmation Required", "Please check the confirmation box acknowledging system risks.")
            return

        date_str = self.sys_date_entry.get().strip()
        time_str = self.sys_time_entry.get().strip()

        try:
            target_dt = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M:%S")
        except ValueError:
            messagebox.showerror("Format Error", "Please provide valid date (YYYY-MM-DD) and time (HH:MM:SS).")
            return

        confirm = messagebox.askyesno(
            "Final Confirmation",
            f"Are you sure you want to adjust the Windows OS System Clock to:\n\n{target_dt.strftime('%A, %B %d, %Y %I:%M:%S %p')}?\n\nThis requires Administrator elevation."
        )
        if not confirm:
            return

        ok, msg = set_windows_system_clock(target_dt)
        if ok:
            messagebox.showinfo("Success", msg)
            self.log(f"System Clock updated: {msg}")
        else:
            messagebox.showerror("Error", msg)
            self.log(f"System Clock failed: {msg}")

    def start_clock_ticker(self):
        def ticker():
            while True:
                now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                def update():
                    self.clock_lbl.configure(text=f"System Clock: {now_str}")
                self.after(0, update)
                threading.Event().wait(1.0)
        t = threading.Thread(target=ticker, daemon=True)
        t.start()

if __name__ == "__main__":
    app = DateChangerApp()
    app.mainloop()
