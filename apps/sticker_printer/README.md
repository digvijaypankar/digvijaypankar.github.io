# Sticker Printing Software

**Author:** Digvijay Satappa Pankar  
**Role:** Full-Stack Software Developer, Compserv Consultants Private Limited  
**Location:** Kolhapur, Maharashtra, India  
**GitHub:** [https://github.com/digvijaypankar](https://github.com/digvijaypankar)  
**Repository:** [https://github.com/digvijaypankar/Sticker-Printing-Software](https://github.com/digvijaypankar/Sticker-Printing-Software)  
**Releases:** [https://github.com/digvijaypankar/Sticker-Printing-Software/releases/latest](https://github.com/digvijaypankar/Sticker-Printing-Software/releases/latest)

---

## 🚀 Overview

**Sticker Printing Software** is an industrial box label generator and barcode spooler engineered for manufacturing plants, assembly warehouses, and logistics dispatch hubs. It ingests inventory and dispatch line items from either **MS SQL Server stored procedures** (e.g. `EXEC Sel_GetBoxStickerData @InvoiceNo=?`) or **Excel workbooks** (`.xlsx` / `.xls`) and spools standardized shipping box labels directly to thermal or standard Windows printers via Win32 GDI.

### Key Capabilities

1. **Dual Ingestion Engine**:
   - **MS SQL Server**: Connects via `pyodbc` (with Windows Authentication or SQL Server Authentication) to execute stored procedures like `SET NOCOUNT ON; EXEC Sel_GetBoxStickerData @InvoiceNo=?`.
   - **Excel Workbooks**: Loads `.xlsx`/`.xls` files using `pandas` or `openpyxl` with intelligent synonym mapping for column headers (Item Code, Item Name, Invoice No, Quantity, Total Boxes, Barcode).
   - Generates a sample dataset (`sample_stickers.xlsx`) automatically on launch if no file is selected.

2. **Industrial Box Label Generation**:
   - Renders crisp Code128 barcodes using `python-barcode` and `Pillow`.
   - Dynamic label features:
     - Company Header (`COMPSERV ENTERPRISE LOGISTICS`)
     - Item Name with automated 2-line text wrapping for long part descriptions
     - Item Code & Invoice Number
     - Quantity highlight box with dynamic box count (`Box 1 of 5`)
     - Code128 Barcode with human-readable text
     - Current dispatch date & QC verification stamp
   - Configurable label dimensions in millimeters (default: 100mm x 50mm) and printer DPI (203 DPI / 300 DPI).

3. **Live UI Preview & Windows Spooling**:
   - Real-time WYSIWYG sticker rendering in the GUI on every row selection.
   - Real-time search/filter across item codes, names, invoice numbers, and barcodes.
   - Automatically detects all installed local and network Windows printers via `win32print`.
   - Single label or batch print execution directly to the Windows print spooler via `win32print` / `win32ui`.
   - Option to export labels to high-resolution PNG or PDF files.

---

## 📁 Project Structure

```
apps/sticker_printer/
├── main.py                 # CustomTkinter GUI with WYSIWYG preview, filtering & spooler controls
├── data_loader.py          # MS SQL (pyodbc) and Excel (pandas / openpyxl) ingestion engine
├── label_printer.py        # Code128 barcode rendering, Pillow layout engine & Win32 GDI spooler
├── sample_stickers.xlsx    # Sample demonstration inventory data
├── config.json             # Label layout & SQL connection parameters
├── requirements.txt        # Python package dependencies
├── build_exe.bat           # Automated one-click PyInstaller build batch script
└── README.md
```

---

## ⚙️ Configuration (`config.json`)

```json
{
  "app_name": "Sticker Printing Software",
  "version": "2.0.0",
  "company_header": "COMPSERV ENTERPRISE LOGISTICS",
  "label_settings": {
    "width_mm": 100,
    "height_mm": 50,
    "dpi": 203,
    "barcode_type": "code128",
    "show_company_header": true,
    "show_batch_date": true,
    "show_box_count": true
  },
  "sql_server": {
    "server": "localhost\\SQLEXPRESS",
    "database": "ERP_InventoryDB",
    "use_windows_auth": true,
    "username": "sa",
    "password": "",
    "query_or_sp": "SET NOCOUNT ON; EXEC Sel_GetBoxStickerData @InvoiceNo=?",
    "sample_invoice_no": "INV-2026-9401"
  }
}
```

---

## 📦 PyInstaller Standalone `.EXE` Build Command

```bash
cd apps/sticker_printer
pyinstaller --noconfirm --onefile --windowed --name "StickerPrinter" --add-data "config.json;." --add-data "sample_stickers.xlsx;." --hidden-import "openpyxl" --hidden-import "pandas" --hidden-import "barcode" --hidden-import "PIL" --hidden-import "pyodbc" --hidden-import "win32print" --hidden-import "win32ui" --hidden-import "customtkinter" main.py
```

Output executable: `dist\StickerPrinter.exe`.
