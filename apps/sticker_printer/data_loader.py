"""
Sticker Printing Software - Data Loader Engine
Dual MS SQL Server (pyodbc) and Excel (openpyxl) Data Ingestion
Author: Digvijay Satappa Pankar
"""

import os
import openpyxl
from typing import List, Dict, Tuple

try:
    import pyodbc
    PYODBC_AVAILABLE = True
except ImportError:
    PYODBC_AVAILABLE = False

# Standard column mappings for flexible Excel ingestion
COLUMN_SYNONYMS = {
    "item_code": ["item code", "itemcode", "code", "part no", "part_no", "sku", "item_no"],
    "item_name": ["item name", "itemname", "name", "description", "product", "title"],
    "invoice_no": ["invoice no", "invoiceno", "invoice", "inv no", "inv_no", "bill no", "bill_no"],
    "quantity": ["quantity", "qty", "count", "units", "pack qty", "pcs"],
    "barcode": ["barcode", "barcode value", "code128", "barcode_no"]
}

def normalize_column_name(header: str) -> str:
    cleaned = str(header).strip().lower().replace("_", " ")
    for standard_key, synonyms in COLUMN_SYNONYMS.items():
        if cleaned in synonyms or any(s in cleaned for s in synonyms):
            return standard_key
    return cleaned

def load_from_excel(filepath: str) -> Tuple[List[Dict], str]:
    """
    Loads sticker records from an Excel workbook (.xlsx or .xls).
    Returns: (records_list, message)
    """
    if not os.path.exists(filepath):
        return [], f"File not found: {filepath}"

    try:
        wb = openpyxl.load_workbook(filepath, data_only=True)
        sheet = wb.active
        rows = list(sheet.iter_rows(values_only=True))

        if not rows or len(rows) < 2:
            return [], "Worksheet is empty or missing data rows."

        # Map header row
        headers = [normalize_column_name(h) if h else f"col_{i}" for i, h in enumerate(rows[0])]

        records = []
        for r_idx, row in enumerate(rows[1:], start=2):
            if not any(row):
                continue

            row_dict = {}
            for col_idx, val in enumerate(row):
                if col_idx < len(headers):
                    key = headers[col_idx]
                    row_dict[key] = str(val).strip() if val is not None else ""

            # Ensure required fields have sensible defaults
            item_code = row_dict.get("item_code", f"ITEM-{r_idx}")
            item_name = row_dict.get("item_name", "Industrial Hardware Component")
            invoice_no = row_dict.get("invoice_no", "INV-2026-001")
            qty = row_dict.get("quantity", "1")
            barcode = row_dict.get("barcode") or item_code

            records.append({
                "item_code": item_code,
                "item_name": item_name,
                "invoice_no": invoice_no,
                "quantity": qty,
                "barcode": barcode
            })

        return records, f"Successfully loaded {len(records)} sticker records from Excel."
    except Exception as e:
        return [], f"Excel Error: {str(e)}"

def load_from_sql_server(config: dict) -> Tuple[List[Dict], str]:
    """
    Loads sticker records from MS SQL Server using pyodbc.
    Supports Windows Integrated Authentication and SQL Server Auth.
    """
    if not PYODBC_AVAILABLE:
        return [], "pyodbc library is not installed."

    server = config.get("server", "localhost")
    database = config.get("database", "ERP_InventoryDB")
    use_win_auth = config.get("use_windows_auth", True)
    query = config.get("query_or_sp", "EXEC sp_GetPendingDispatchLabels")

    if use_win_auth:
        conn_str = f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={server};DATABASE={database};Trusted_Connection=yes;"
    else:
        user = config.get("username", "sa")
        pwd = config.get("password", "")
        conn_str = f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={server};DATABASE={database};UID={user};PWD={pwd};"

    try:
        conn = pyodbc.connect(conn_str, timeout=5)
        cursor = conn.cursor()
        cursor.execute(query)

        columns = [normalize_column_name(col[0]) for col in cursor.description]
        records = []

        for row in cursor.fetchall():
            row_dict = {}
            for i, val in enumerate(row):
                key = columns[i]
                row_dict[key] = str(val).strip() if val is not None else ""

            item_code = row_dict.get("item_code", "SQL-ITEM")
            item_name = row_dict.get("item_name", "ERP Standard Part")
            invoice_no = row_dict.get("invoice_no", "INV-SQL")
            qty = row_dict.get("quantity", "1")
            barcode = row_dict.get("barcode") or item_code

            records.append({
                "item_code": item_code,
                "item_name": item_name,
                "invoice_no": invoice_no,
                "quantity": qty,
                "barcode": barcode
            })

        conn.close()
        return records, f"Loaded {len(records)} records from SQL Server database '{database}'."
    except Exception as e:
        return [], f"SQL Server Connection Error: {str(e)}"

def create_sample_excel(filepath: str):
    """Generates a sample Excel spreadsheet with standard company box sticker data."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "StickerLabels"

    headers = ["Item Code", "Item Name", "Invoice No", "Quantity", "Barcode"]
    ws.append(headers)

    sample_items = [
        ("MTR-500W-24V", "24V Brushless DC Motor 500W Industrial", "INV-2026-9401", 10, "MTR500W24V"),
        ("RLY-4CH-OPTO", "4-Channel Optocoupler Relay Module 5V", "INV-2026-9402", 50, "RLY4CHOPTO"),
        ("MC-ATMEGA328P", "Microcontroller IC ATmega328P-PU DIP-28", "INV-2026-9403", 100, "ATMEGA328P"),
        ("SENS-PROX-NPN", "Inductive Proximity Sensor M12 NPN NO", "INV-2026-9404", 25, "SENSPROXNPN"),
        ("PSU-24V-10A", "Industrial DIN-Rail Power Supply 24V 10A", "INV-2026-9405", 8, "PSU24V10A"),
        ("CAB-DB9-RS232", "Shielded Serial Communication Cable 2M", "INV-2026-9406", 40, "CABDB9RS232")
    ]

    for item in sample_items:
        ws.append(list(item))

    wb.save(filepath)

if __name__ == "__main__":
    sample_file = os.path.join(os.path.dirname(__file__), "sample_stickers.xlsx")
    if not os.path.exists(sample_file):
        create_sample_excel(sample_file)
        print(f"Sample Excel created at: {sample_file}")

    records, msg = load_from_excel(sample_file)
    print(msg)
    print(f"First record: {records[0] if records else 'None'}")
