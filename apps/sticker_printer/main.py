"""
Sticker Printing Software - Main GUI Application
Enterprise Box Label Generator & Windows Barcode Spooler
Author: Digvijay Satappa Pankar
"""

import os
import sys
import json
import threading
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk

try:
    import customtkinter as ctk
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("blue")
    CTK_AVAILABLE = True
except ImportError:
    CTK_AVAILABLE = False
    import tkinter as ctk

from data_loader import load_from_excel, load_from_sql_server, create_sample_excel
from label_generator import render_box_sticker
from printer_service import list_printers, get_default_printer, print_label_image

CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
SAMPLE_EXCEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_stickers.xlsx")

def load_config() -> dict:
    default_cfg = {
        "company_header": "COMPSERV ENTERPRISE LOGISTICS",
        "label_settings": {
            "width_mm": 100,
            "height_mm": 50,
            "dpi": 203,
            "barcode_type": "code128"
        },
        "sql_server": {
            "server": "localhost\\SQLEXPRESS",
            "database": "ERP_InventoryDB",
            "use_windows_auth": True,
            "username": "sa",
            "password": "",
            "query_or_sp": "EXEC sp_GetPendingDispatchLabels"
        }
    }
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                loaded = json.load(f)
                default_cfg.update(loaded)
        except Exception:
            pass
    return default_cfg

def save_config(cfg: dict):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
    except Exception:
        pass


class StickerPrinterApp(ctk.CTk if CTK_AVAILABLE else ctk.Tk):
    def __init__(self):
        super().__init__()

        self.config_data = load_config()
        self.title("Sticker Printing Software - Digvijay Pankar")
        self.geometry("980x740")
        self.minsize(920, 680)

        self.records = []
        self.current_preview_image = None
        self.tk_preview_img = None
        self.installed_printers = list_printers()
        self.selected_printer = ctk.StringVar(value=get_default_printer())
        self.copies_var = ctk.StringVar(value="1")
        self.source_mode = ctk.StringVar(value="Excel")

        self.setup_ui()

        # Load initial sample data
        if not os.path.exists(SAMPLE_EXCEL):
            create_sample_excel(SAMPLE_EXCEL)
        self.load_excel_records(SAMPLE_EXCEL)

    def log(self, msg: str):
        self.log_textbox.configure(state="normal")
        self.log_textbox.insert("end", f"{msg}\n")
        self.log_textbox.see("end")
        self.log_textbox.configure(state="disabled")

    def setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # 1. Header Frame
        header = ctk.CTkFrame(self, corner_radius=12, fg_color="#111827")
        header.grid(row=0, column=0, padx=16, pady=(16, 8), sticky="ew")

        ctk.CTkLabel(
            header,
            text="Sticker Printing Software (Code128 Box Labels)",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#38bdf8"
        ).pack(side="left", padx=16, pady=12)

        ctk.CTkLabel(
            header,
            text=f"Printer: {self.selected_printer.get()[:28]}",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#34d399"
        ).pack(side="right", padx=16, pady=12)

        # 2. Data Source Selector & Top Toolbar
        source_frame = ctk.CTkFrame(self, corner_radius=12, fg_color="#1e293b")
        source_frame.grid(row=1, column=0, padx=16, pady=6, sticky="ew")

        ctk.CTkLabel(source_frame, text="Data Ingestion Source:", font=ctk.CTkFont(size=13, weight="bold")).pack(side="left", padx=16, pady=10)

        ctk.CTkRadioButton(source_frame, text="Excel File (.xlsx / .xls)", variable=self.source_mode, value="Excel", command=self.on_source_switch).pack(side="left", padx=8, pady=10)
        ctk.CTkRadioButton(source_frame, text="MS SQL Server (Stored Proc)", variable=self.source_mode, value="SQL", command=self.on_source_switch).pack(side="left", padx=8, pady=10)

        self.load_src_btn = ctk.CTkButton(
            source_frame,
            text="📂 Browse Excel File",
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#0284c7",
            command=self.handle_source_load
        )
        self.load_src_btn.pack(side="right", padx=16, pady=10)

        # 3. Main Split View: Left (Data Grid) + Right (Sticker Preview & Print Controls)
        main_split = ctk.CTkFrame(self, fg_color="transparent")
        main_split.grid(row=2, column=0, padx=16, pady=6, sticky="nsew")
        main_split.grid_columnconfigure(0, weight=6)
        main_split.grid_columnconfigure(1, weight=4)
        main_split.grid_rowconfigure(0, weight=1)

        # Left Column: Data Grid
        grid_card = ctk.CTkFrame(main_split, corner_radius=12, fg_color="#111827")
        grid_card.grid(row=0, column=0, padx=(0, 8), pady=0, sticky="nsew")
        grid_card.grid_columnconfigure(0, weight=1)
        grid_card.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(grid_card, text="Item Label Records (Click row to preview):", font=ctk.CTkFont(size=13, weight="bold"), text_color="#7dd3fc").grid(row=0, column=0, padx=14, pady=10, sticky="w")

        # Treeview
        columns = ("Code", "ItemName", "Invoice", "Qty", "Barcode")
        self.tree = ttk.Treeview(grid_card, columns=columns, show="headings", height=10)
        self.tree.heading("Code", text="Item Code")
        self.tree.heading("ItemName", text="Item Name")
        self.tree.heading("Invoice", text="Invoice No")
        self.tree.heading("Qty", text="Qty")
        self.tree.heading("Barcode", text="Barcode")

        self.tree.column("Code", width=100)
        self.tree.column("ItemName", width=180)
        self.tree.column("Invoice", width=90)
        self.tree.column("Qty", width=50)
        self.tree.column("Barcode", width=100)

        self.tree.grid(row=1, column=0, padx=12, pady=(0, 12), sticky="nsew")
        self.tree.bind("<<TreeviewSelect>>", self.on_record_select)

        # Right Column: Visual Preview & Print Controls
        preview_card = ctk.CTkFrame(main_split, corner_radius=12, fg_color="#1e293b")
        preview_card.grid(row=0, column=1, padx=(8, 0), pady=0, sticky="nsew")

        ctk.CTkLabel(preview_card, text="Live Box Sticker Preview", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=16, pady=(12, 6))

        # Canvas for preview image
        self.preview_canvas = ctk.CTkCanvas(preview_card, width=340, height=170, bg="#ffffff", highlightthickness=1, highlightbackground="#38bdf8")
        self.preview_canvas.pack(padx=16, pady=8)

        # Print Options Frame
        opt_frame = ctk.CTkFrame(preview_card, fg_color="transparent")
        opt_frame.pack(fill="x", padx=16, pady=4)

        ctk.CTkLabel(opt_frame, text="Target Printer:").pack(anchor="w", pady=(2, 2))
        self.printer_combo = ctk.CTkComboBox(opt_frame, values=self.installed_printers, variable=self.selected_printer, width=320)
        self.printer_combo.pack(anchor="w", pady=(0, 6))

        copy_row = ctk.CTkFrame(opt_frame, fg_color="transparent")
        copy_row.pack(fill="x", pady=4)
        ctk.CTkLabel(copy_row, text="Copies:").pack(side="left", padx=(0, 8))
        self.copy_entry = ctk.CTkEntry(copy_row, width=60, textvariable=self.copies_var)
        self.copy_entry.pack(side="left")

        # Action Buttons
        self.print_sel_btn = ctk.CTkButton(
            preview_card,
            text="🖨️ Print Selected Sticker",
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#0284c7",
            hover_color="#0369a1",
            height=36,
            command=self.print_selected
        )
        self.print_sel_btn.pack(fill="x", padx=16, pady=(8, 4))

        self.print_all_btn = ctk.CTkButton(
            preview_card,
            text="📑 Print All Records (Batch)",
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#10b981",
            hover_color="#059669",
            height=36,
            command=self.print_all_batch
        )
        self.print_all_btn.pack(fill="x", padx=16, pady=4)

        self.save_png_btn = ctk.CTkButton(
            preview_card,
            text="💾 Save Sticker as Image (.PNG)",
            font=ctk.CTkFont(size=12),
            fg_color="transparent",
            border_width=1,
            border_color="rgba(255,255,255,0.2)",
            command=self.save_preview_as_image
        )
        self.save_png_btn.pack(fill="x", padx=16, pady=(4, 12))

        # 4. Activity Log Box
        log_frame = ctk.CTkFrame(self, corner_radius=12, fg_color="#0b1120")
        log_frame.grid(row=3, column=0, padx=16, pady=(6, 16), sticky="ew")

        self.log_textbox = ctk.CTkTextbox(log_frame, height=80, font=ctk.CTkFont(family="Consolas", size=11), fg_color="#030712", text_color="#e2e8f0")
        self.log_textbox.pack(fill="both", expand=True, padx=10, pady=8)
        self.log_textbox.configure(state="disabled")

    def on_source_switch(self):
        mode = self.source_mode.get()
        if mode == "Excel":
            self.load_src_btn.configure(text="📂 Browse Excel File")
        else:
            self.load_src_btn.configure(text="⚡ Execute SQL Stored Proc")

    def handle_source_load(self):
        mode = self.source_mode.get()
        if mode == "Excel":
            f = filedialog.askopenfilename(title="Select Excel File", filetypes=[("Excel Files", "*.xlsx *.xls")])
            if f:
                self.load_excel_records(f)
        else:
            self.load_sql_records()

    def load_excel_records(self, filepath: str):
        records, msg = load_from_excel(filepath)
        self.log(msg)
        if records:
            self.records = records
            self.populate_table()
            self.show_preview_record(self.records[0])

    def load_sql_records(self):
        sql_cfg = self.config_data.get("sql_server", {})
        self.log(f"Connecting to SQL Server: {sql_cfg.get('server')} [{sql_cfg.get('database')}]...")

        def worker():
            records, msg = load_from_sql_server(sql_cfg)
            self.log(msg)
            if records:
                self.records = records
                self.after(0, self.populate_table)
                self.after(0, lambda: self.show_preview_record(self.records[0]))
        threading.Thread(target=worker, daemon=True).start()

    def populate_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for r in self.records:
            self.tree.insert("", "end", values=(
                r.get("item_code", ""),
                r.get("item_name", ""),
                r.get("invoice_no", ""),
                r.get("quantity", ""),
                r.get("barcode", "")
            ))
        # Select first row
        children = self.tree.get_children()
        if children:
            self.tree.selection_set(children[0])

    def on_record_select(self, event):
        selected_items = self.tree.selection()
        if not selected_items:
            return
        item_vals = self.tree.item(selected_items[0], "values")
        rec = {
            "item_code": item_vals[0],
            "item_name": item_vals[1],
            "invoice_no": item_vals[2],
            "quantity": item_vals[3],
            "barcode": item_vals[4]
        }
        self.show_preview_record(rec)

    def show_preview_record(self, record: dict):
        try:
            img = render_box_sticker(record, self.config_data)
            self.current_preview_image = img

            # Scale to fit canvas (340x170)
            scaled = img.resize((340, 170), Image.Resampling.LANCZOS)
            self.tk_preview_img = ImageTk.PhotoImage(scaled)
            self.preview_canvas.delete("all")
            self.preview_canvas.create_image(0, 0, anchor="nw", image=self.tk_preview_img)
        except Exception as e:
            self.log(f"Preview render error: {str(e)}")

    def print_selected(self):
        if not self.current_preview_image:
            messagebox.showwarning("No Record", "Select a record first.")
            return

        try:
            copies = int(self.copies_var.get())
        except ValueError:
            copies = 1

        printer = self.selected_printer.get()
        self.log(f"Printing {copies} copy/copies to '{printer}'...")

        def worker():
            ok, msg = print_label_image(self.current_preview_image, printer, copies)
            self.log(msg)
            if ok:
                self.after(0, lambda: messagebox.showinfo("Printed", msg))
            else:
                self.after(0, lambda: messagebox.showerror("Print Failed", msg))
        threading.Thread(target=worker, daemon=True).start()

    def print_all_batch(self):
        if not self.records:
            messagebox.showwarning("Empty", "No records to print.")
            return

        printer = self.selected_printer.get()
        confirm = messagebox.askyesno("Confirm Batch Print", f"Print all {len(self.records)} box labels to '{printer}'?")
        if not confirm:
            return

        self.print_all_btn.configure(state="disabled", text="Printing Batch...")

        def worker():
            printed_count = 0
            for r in self.records:
                lbl_img = render_box_sticker(r, self.config_data)
                ok, msg = print_label_image(lbl_img, printer, 1)
                if ok:
                    printed_count += 1
            self.log(f"Batch completed: Successfully spooled {printed_count} of {len(self.records)} labels.")
            self.after(0, lambda: self.print_all_btn.configure(state="normal", text="📑 Print All Records (Batch)"))
        threading.Thread(target=worker, daemon=True).start()

    def save_preview_as_image(self):
        if not self.current_preview_image:
            return
        f = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG Image", "*.png"), ("PDF Document", "*.pdf")])
        if f:
            try:
                self.current_preview_image.save(f)
                self.log(f"Saved sticker label to: {f}")
                messagebox.showinfo("Saved", f"Label successfully exported to:\n{f}")
            except Exception as e:
                messagebox.showerror("Error", str(e))

if __name__ == "__main__":
    app = StickerPrinterApp()
    app.mainloop()
