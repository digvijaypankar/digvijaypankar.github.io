"""
Sticker Printing Software - Data Loader Engine
Dual MS SQL Server (pyodbc) and Excel (pandas / openpyxl) Data Ingestion
Author: Digvijay Satappa Pankar
"""

import os
from typing import List, Dict, Tuple

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False

try:
    import openpyxl
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False

try:
    import pyodbc
    PYODBC_AVAILABLE = True
except ImportError:
    PYODBC_AVAILABLE = False

COLUMN_SYNONYMS = {
    "item_code": ["item code", "itemcode", "code", "part no", "part_no", "sku", "item_no"],
    "item_name": ["item name", "itemname", "name", "description", "product", "title"],
    "invoice_no": ["invoice no", "invoiceno", "invoice", "inv no", "inv_no", "bill no", "bill_no"],
    "quantity": ["quantity", "qty", "count", "units", "pack qty", "pcs"],
    "total_boxes": ["total boxes", "boxes", "box count", "total_box", "box_no"],
    "barcode": ["barcode", "barcode value", "code128", "barcode_no"]
}

def normalize_column_name(header: str) -> str:
    cleaned = str(header).strip().lower().replace("_", " ")
    for standard_key, synonyms in COLUMN_SYNONYMS.items():
        if cleaned in synonyms or any(s in cleaned for s in synonyms):
            return standard_key
    return cleaned

def load_from_excel(filepath: str, mapping: dict = None) -> Tuple[List[Dict], str]:
    """
    Loads sticker records from an Excel workbook (.xlsx or .xls) using pandas or openpyxl.
    """
    if not os.path.exists(filepath):
        return [], f"File not found: {filepath}"

    records = []

    # Method 1: pandas (if available)
    if PANDAS_AVAILABLE:
        try:
            df = pd.read_excel(filepath, engine="openpyxl")
            if df.empty:
                return [], "Excel sheet contains no records."

            col_map = {col: normalize_column_name(col) for col in df.columns}
            df = df.rename(columns=col_map)

            for idx, row in df.iterrows():
                item_code = str(row.get("item_code", f"ITEM-{idx+1}")).strip()
                item_name = str(row.get("item_name", "Enterprise Component")).strip()
                invoice_no = str(row.get("invoice_no", "INV-2026-001")).strip()
                qty = str(row.get("quantity", "1")).strip()
                total_boxes = str(row.get("total_boxes", "1")).strip()
                barcode_val = str(row.get("barcode", item_code)).strip()

                if barcode_val in ["nan", "None", ""]:
                    barcode_val = item_code

                records.append({
                    "item_code": item_code,
                    "item_name": item_name,
                    "invoice_no": invoice_no,
                    "quantity": qty,
                    "total_boxes": total_boxes,
                    "box_number": "1",
                    "barcode": barcode_val,
                    "print_copies": 1
                })
            return records, f"Loaded {len(records)} records from Excel (pandas)."
        except Exception as e:
            pass

    # Method 2: openpyxl fallback
    if OPENPYXL_AVAILABLE:
        try:
            wb = openpyxl.load_workbook(filepath, data_only=True)
            sheet = wb.active
            rows = list(sheet.iter_rows(values_only=True))

            if not rows or len(rows) < 2:
                return [], "Worksheet is empty or missing data rows."

            headers = [normalize_column_name(h) if h else f"col_{i}" for i, h in enumerate(rows[0])]

            for r_idx, row in enumerate(rows[1:], start=2):
                if not any(row):
                    continue
                row_dict = {}
                for col_idx, val in enumerate(row):
                    if col_idx < len(headers):
                        key = headers[col_idx]
                        row_dict[key] = str(val).strip() if val is not None else ""

                item_code = row_dict.get("item_code", f"ITEM-{r_idx}")
                item_name = row_dict.get("item_name", "Industrial Hardware Component")
                invoice_no = row_dict.get("invoice_no", "INV-2026-001")
                qty = row_dict.get("quantity", "1")
                total_boxes = row_dict.get("total_boxes", "1")
                barcode_val = row_dict.get("barcode") or item_code

                records.append({
                    "item_code": item_code,
                    "item_name": item_name,
                    "invoice_no": invoice_no,
                    "quantity": qty,
                    "total_boxes": total_boxes,
                    "box_number": "1",
                    "barcode": barcode_val,
                    "print_copies": 1
                })
            return records, f"Loaded {len(records)} records from Excel (openpyxl)."
        except Exception as e:
            return [], f"Excel Read Error: {str(e)}"

    return [], "Neither pandas nor openpyxl is installed."

def load_from_sql_server(config: dict, invoice_no: str = None) -> Tuple[List[Dict], str]:
    """
    Loads sticker records from MS SQL Server (2008 R2 / 2017) using pyodbc.
    Executes configurable stored procedures like: EXEC Sel_GetBoxStickerData @InvoiceNo=?
    """
    if not PYODBC_AVAILABLE:
        return [], "pyodbc library is not installed."

    sql_cfg = config.get("sql_server", {})
    server = sql_cfg.get("server", "localhost\\SQLEXPRESS")
    database = sql_cfg.get("database", "ERP_InventoryDB")
    use_win_auth = sql_cfg.get("use_windows_auth", True)
    query_sp = sql_cfg.get("query_or_sp", "SET NOCOUNT ON; EXEC Sel_GetBoxStickerData @InvoiceNo=?")
    inv_param = invoice_no or sql_cfg.get("sample_invoice_no", "INV-2026-9401")

    # Try common ODBC drivers
    drivers = [
        "ODBC Driver 17 for SQL Server",
        "ODBC Driver 18 for SQL Server",
        "SQL Server Native Client 11.0",
        "SQL Server Native Client 10.0",
        "SQL Server"
    ]
    installed_drivers = [d for d in pyodbc.drivers()]
    chosen_driver = "SQL Server"
    for d in drivers:
        if d in installed_drivers:
            chosen_driver = d
            break

    if use_win_auth:
        conn_str = f"DRIVER={{{chosen_driver}}};SERVER={server};DATABASE={database};Trusted_Connection=yes;"
    else:
        user = sql_cfg.get("username", "sa")
        pwd = sql_cfg.get("password", "")
        conn_str = f"DRIVER={{{chosen_driver}}};SERVER={server};DATABASE={database};UID={user};PWD={pwd};"

    try:
        conn = pyodbc.connect(conn_str, timeout=6)
        cursor = conn.cursor()

        if "?" in query_sp:
            cursor.execute(query_sp, (inv_param,))
        else:
            cursor.execute(query_sp)

        if not cursor.description:
            conn.close()
            return [], "Stored procedure returned no recordsets."

        columns = [normalize_column_name(col[0]) for col in cursor.description]
        records = []

        for row in cursor.fetchall():
            row_dict = {}
            for i, val in enumerate(row):
                key = columns[i]
                row_dict[key] = str(val).strip() if val is not None else ""

            item_code = row_dict.get("item_code", "SQL-ITEM")
            item_name = row_dict.get("item_name", "Foundry Component")
            inv = row_dict.get("invoice_no", inv_param)
            qty = row_dict.get("quantity", "1")
            total_b = row_dict.get("total_boxes", "1")
            b_val = row_dict.get("barcode") or item_code

            records.append({
                "item_code": item_code,
                "item_name": item_name,
                "invoice_no": inv,
                "quantity": qty,
                "total_boxes": total_b,
                "box_number": "1",
                "barcode": b_val,
                "print_copies": 1
            })

        conn.close()
        return records, f"Loaded {len(records)} records from SQL Server stored procedure."
    except Exception as e:
        return [], f"MS SQL Connection/Query Error: {str(e)}"

def create_sample_excel(filepath: str):
    """Generates standard company box sticker demonstration dataset."""
    headers = ["Item Code", "Item Name", "Invoice No", "Quantity", "Total Boxes", "Barcode"]
    sample_data = [
        ["MTR-500W-24V", "24V Brushless DC Motor 500W High Torque", "INV-2026-9401", "10", "2", "MTR500W24V"],
        ["RLY-4CH-OPTO", "4-Channel Optocoupler Relay Board 5V", "INV-2026-9402", "50", "5", "RLY4CHOPTO"],
        ["MC-ATMEGA328P", "Microcontroller IC ATmega328P-PU DIP-28", "INV-2026-9403", "100", "1", "ATMEGA328P"],
        ["SENS-PROX-NPN", "Inductive Proximity Sensor M12 NPN NO", "INV-2026-9404", "25", "3", "SENSPROXNPN"],
        ["PSU-24V-10A", "Industrial DIN-Rail Power Supply 24V 10A", "INV-2026-9405", "8", "4", "PSU24V10A"],
        ["CAB-DB9-RS232", "Shielded Serial Communication Cable 2M", "INV-2026-9406", "40", "2", "CABDB9RS232"]
    ]

    if PANDAS_AVAILABLE:
        df = pd.DataFrame(sample_data, columns=headers)
        df.to_excel(filepath, index=False, engine="openpyxl")
    elif OPENPYXL_AVAILABLE:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "StickerLabels"
        ws.append(headers)
        for r in sample_data:
            ws.append(r)
        wb.save(filepath)

if __name__ == "__main__":
    sample_file = os.path.join(os.path.dirname(__file__), "sample_stickers.xlsx")
    create_sample_excel(sample_file)
    recs, msg = load_from_excel(sample_file)
    print(f"Sample test: {msg} (Records count: {len(recs)})")
