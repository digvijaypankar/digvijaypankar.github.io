# Sticker Printing Software

**Author:** Digvijay Satappa Pankar  
**Role:** Software Developer, Compserv Consultants Private Limited  
**Location:** Kolhapur, Maharashtra, India  
**GitHub:** [https://github.com/digvijay7474](https://github.com/digvijay7474)

---

## 🚀 Overview

**Sticker Printing Software** is an industrial box label generator and barcode spooler engineered for manufacturing plants, assembly warehouses, and logistics dispatch hubs. It ingests inventory and dispatch line items from either **MS SQL Server stored procedures** or **Excel workbooks** and prints standardized shipping box labels to thermal or standard Windows printers.

### Key Capabilities

1. **Dual Ingestion Engine**:
   - **MS SQL Server**: Connects via `pyodbc` with Windows Authentication or SQL Server Authentication to run dynamic stored procedures (e.g. `sp_GetPendingDispatchLabels`).
   - **Excel Workbooks**: Loads `.xlsx`/`.xls` files using `openpyxl` with intelligent synonym mapping for column headers (Item Code, Item Name, Invoice No, Quantity, Barcode).
   - Generates a sample dataset (`sample_stickers.xlsx`) automatically on launch if no file is selected.

2. **Industrial Box Label Generation**:
   - Renders crisp Code128 barcodes using `python-barcode` and `Pillow`.
   - Layout components:
     - Company Header (`COMPSERV ENTERPRISE LOGISTICS`)
     - Item Name (prominent bold display)
     - Item Code & Invoice Number
     - Quantity highlight box
     - Code128 Barcode with human-readable text
     - Batch timestamp & QC verification stamp
   - Configurable label dimensions in millimeters (default: 100mm x 50mm) and printer DPI (203 DPI / 300 DPI).

3. **Live UI Preview & Windows Spooling**:
   - Real-time WYSIWYG sticker rendering in the GUI on every row selection.
   - Automatically detects all installed local and network Windows printers.
   - Single label or batch print execution directly to the Windows print spooler via `win32print` / `win32ui`.
   - Option to export labels to high-resolution PNG or PDF files.

---

## 📁 Project Structure

```
apps/sticker_printer/
├── main.py                 # CustomTkinter GUI with WYSIWYG preview & printer controls
├── data_loader.py          # MS SQL (pyodbc) and Excel (openpyxl) ingestion engine
├── label_generator.py      # Code128 barcode rendering and Pillow layout engine
├── printer_service.py      # Windows printer enumeration & GDI spooling
├── sample_stickers.xlsx    # Sample demonstration inventory data
├── config.json             # Label layout & SQL connection parameters
├── requirements.txt        # Dependencies
├── build_exe.bat           # PyInstaller build batch script
└── README.md
```

---

## 📦 PyInstaller Standalone `.EXE` Build Command

```bash
cd apps/sticker_printer
pyinstaller --noconfirm --onefile --windowed --name "StickerPrinter" --add-data "config.json;." --add-data "sample_stickers.xlsx;." --hidden-import "openpyxl" --hidden-import "barcode" --hidden-import "PIL" --hidden-import "pyodbc" --hidden-import "customtkinter" main.py
```

Output: `dist\StickerPrinter.exe`.
