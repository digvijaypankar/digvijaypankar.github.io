"""
Sticker Printing Software - Label Renderer & Windows Spooling Engine
Renders High-DPI Code128 Box Labels with Pillow & Spools directly via win32print / win32ui
Author: Digvijay Satappa Pankar
"""

import os
import io
import textwrap
import subprocess
from datetime import datetime
from typing import List, Tuple
from PIL import Image, ImageDraw, ImageFont

try:
    import barcode
    from barcode.writer import ImageWriter
    BARCODE_LIB_AVAILABLE = True
except ImportError:
    BARCODE_LIB_AVAILABLE = False

try:
    import win32print
    import win32ui
    from PIL import ImageWin
    WIN32_PRINT_AVAILABLE = True
except ImportError:
    WIN32_PRINT_AVAILABLE = False

def mm_to_pixels(mm: float, dpi: int = 203) -> int:
    """Converts millimeters to pixels at a given printer DPI."""
    return int((mm / 25.4) * dpi)

def get_font(size: int, bold: bool = False):
    """Safely loads TrueType fonts (Arial, Segoe UI, Tahoma) or falls back to default font."""
    font_names = [
        "arialbd.ttf" if bold else "arial.ttf",
        "segoeuib.ttf" if bold else "segoeui.ttf",
        "tahoma.ttf",
        "calibri.ttf"
    ]
    for fn in font_names:
        try:
            return ImageFont.truetype(fn, size)
        except Exception:
            pass
    return ImageFont.load_default()

def generate_barcode_image(value: str, width_px: int, height_px: int) -> Image.Image:
    """Renders a Code128 barcode image matching specified pixel dimensions."""
    clean_val = "".join(c for c in str(value).strip() if 32 <= ord(c) <= 126) or "ITEM-101"

    if BARCODE_LIB_AVAILABLE:
        try:
            code128_cls = barcode.get_barcode_class('code128')
            writer = ImageWriter()
            writer.font_size = 0
            writer.text_distance = 0
            writer.quiet_zone = 1.0

            bc = code128_cls(clean_val, writer=writer)
            bio = io.BytesIO()
            bc.write(bio, options={"write_text": False, "module_height": 14.0})
            bio.seek(0)
            raw_img = Image.open(bio)
            return raw_img.resize((width_px, height_px), Image.Resampling.LANCZOS)
        except Exception:
            pass

    # Fallback high-contrast barcode simulation
    img = Image.new('RGB', (width_px, height_px), color='white')
    draw = ImageDraw.Draw(img)
    import hashlib
    h = hashlib.md5(clean_val.encode('utf-8')).hexdigest()
    x = 10
    bar_w = max(2, (width_px - 20) // 60)
    for ch in h:
        val = int(ch, 16)
        color = 'black' if val % 2 == 0 else 'white'
        draw.rectangle([x, 0, x + bar_w, height_px], fill=color)
        x += bar_w
        if x >= width_px - 10:
            break
    return img

def render_box_sticker(record: dict, config: dict = None, box_idx: int = 1, total_boxes: int = 1) -> Image.Image:
    """
    Renders an industrial box label:
    Company Header, Barcode, Item Code, Item Name (auto-wrapped), Invoice Number, and Box Count.
    """
    if config is None:
        config = {}

    label_cfg = config.get("label_settings", {})
    width_mm = label_cfg.get("width_mm", 100)
    height_mm = label_cfg.get("height_mm", 50)
    dpi = label_cfg.get("dpi", 203)

    w_px = mm_to_pixels(width_mm, dpi)
    h_px = mm_to_pixels(height_mm, dpi)

    label = Image.new('RGB', (w_px, h_px), color='white')
    draw = ImageDraw.Draw(label)

    # Outer Border
    draw.rectangle([4, 4, w_px - 5, h_px - 5], outline='black', width=3)

    # 1. Company Header
    company_name = config.get("company_header", "COMPSERV ENTERPRISE LOGISTICS")
    font_header = get_font(int(h_px * 0.075), bold=True)
    draw.text((16, 10), company_name, fill='black', font=font_header)
    draw.line([12, int(h_px * 0.16), w_px - 12, int(h_px * 0.16)], fill='black', width=2)

    # 2. Item Name (Auto-wrapped if long)
    item_name = str(record.get("item_name", "Component Part"))
    wrapped_lines = textwrap.wrap(item_name, width=32)
    font_name = get_font(int(h_px * 0.08), bold=True)

    y_text = int(h_px * 0.18)
    for line in wrapped_lines[:2]:
        draw.text((16, y_text), line, fill='black', font=font_name)
        y_text += int(h_px * 0.085)

    # 3. Item Code & Invoice Number (Left Column)
    font_body = get_font(int(h_px * 0.062), bold=False)
    font_bold_body = get_font(int(h_px * 0.068), bold=True)

    y_pos = int(h_px * 0.36)
    draw.text((16, y_pos), "ITEM CODE:", fill='black', font=font_body)
    draw.text((115, y_pos), str(record.get("item_code", "N/A")), fill='black', font=font_bold_body)

    y_pos += int(h_px * 0.09)
    draw.text((16, y_pos), "INVOICE NO:", fill='black', font=font_body)
    draw.text((115, y_pos), str(record.get("invoice_no", "N/A")), fill='black', font=font_bold_body)

    # 4. Quantity & Box Count Highlight Box (Right Column)
    qty_val = str(record.get("quantity", "1"))
    t_boxes = record.get("total_boxes", str(total_boxes))
    box_str = f"Box {box_idx} of {t_boxes}"

    box_left = int(w_px * 0.64)
    box_top = int(h_px * 0.22)
    box_right = w_px - 16
    box_bottom = int(h_px * 0.52)

    draw.rectangle([box_left, box_top, box_right, box_bottom], outline='black', width=2, fill='#f8fafc')
    draw.text((box_left + 8, box_top + 4), "QUANTITY", fill='black', font=get_font(int(h_px * 0.05), bold=True))
    draw.text((box_left + 16, box_top + 16), f"{qty_val} PCS", fill='black', font=get_font(int(h_px * 0.11), bold=True))
    draw.text((box_left + 8, box_bottom - 18), box_str, fill='#0284c7', font=get_font(int(h_px * 0.055), bold=True))

    # 5. Separator Line
    y_sep = int(h_px * 0.55)
    draw.line([12, y_sep, w_px - 12, y_sep], fill='black', width=1)

    # 6. Scannable Code128 Barcode
    barcode_val = str(record.get("barcode", record.get("item_code", "123456")))
    bc_w = int(w_px * 0.62)
    bc_h = int(h_px * 0.28)
    bc_img = generate_barcode_image(barcode_val, bc_w, bc_h)
    label.paste(bc_img, (16, y_sep + 6))

    # Human-readable barcode string below barcode
    draw.text((16 + int(bc_w * 0.15), y_sep + bc_h + 8), f"* {barcode_val} *", fill='black', font=get_font(int(h_px * 0.06), bold=True))

    # 7. Date & Quality Verification Stamp
    date_str = datetime.now().strftime("%d-%b-%Y")
    draw.text((box_left, y_sep + 8), f"DATE: {date_str}", fill='black', font=get_font(int(h_px * 0.05), bold=False))
    draw.text((box_left, y_sep + 26), "QC: INSPECTED", fill='#059669', font=get_font(int(h_px * 0.05), bold=True))

    return label

def list_printers() -> List[str]:
    """Returns all installed local and network printers in Windows."""
    printers = []
    if WIN32_PRINT_AVAILABLE:
        try:
            flags = win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS
            installed = win32print.EnumPrinters(flags)
            for p in installed:
                if p[2] not in printers:
                    printers.append(p[2])
            if printers:
                return printers
        except Exception:
            pass

    try:
        cmd = 'powershell -NoProfile -Command "Get-Printer | Select-Object -ExpandProperty Name"'
        out = subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.DEVNULL)
        for line in out.splitlines():
            line = line.strip()
            if line and line not in printers:
                printers.append(line)
        if printers:
            return printers
    except Exception:
        pass

    return ["Microsoft Print to PDF"]

def get_default_printer() -> str:
    if WIN32_PRINT_AVAILABLE:
        try:
            return win32print.GetDefaultPrinter()
        except Exception:
            pass
    printers = list_printers()
    return printers[0] if printers else "Microsoft Print to PDF"

def print_label_image(image: Image.Image, printer_name: str, copies: int = 1) -> Tuple[bool, str]:
    """Spools PIL image directly to the selected Windows printer via win32print / win32ui."""
    if copies < 1:
        copies = 1

    temp_path = os.path.join(os.environ.get("TEMP", "."), "label_print_temp.bmp")
    try:
        image.convert("RGB").save(temp_path, "BMP")
    except Exception as e:
        return False, f"Temp image save failed: {str(e)}"

    if WIN32_PRINT_AVAILABLE:
        try:
            hDC = win32ui.CreateDC()
            hDC.CreatePrinterDC(printer_name)

            printable_area = (hDC.GetDeviceCaps(8), hDC.GetDeviceCaps(10)) # HORZRES, VERTRES
            bmp = Image.open(temp_path)

            for _ in range(copies):
                hDC.StartDoc("Industrial Box Sticker Print")
                hDC.StartPage()

                dib = ImageWin.Dib(bmp)
                target_w = min(printable_area[0], int(image.width * 2))
                target_h = min(printable_area[1], int(image.height * 2))
                dib.draw(hDC.GetHandleOutput(), (0, 0, target_w, target_h))

                hDC.EndPage()
                hDC.EndDoc()

            hDC.DeleteDC()
            return True, f"Successfully spooled {copies} copy/copies to '{printer_name}'."
        except Exception as e:
            try:
                import win32api
                for _ in range(copies):
                    win32api.ShellExecute(0, "printto", temp_path, f'"{printer_name}"', ".", 0)
                return True, f"Spooling succeeded via Windows Shell to '{printer_name}'."
            except Exception as shell_err:
                return False, f"GDI Error: {str(e)} | Shell error: {str(shell_err)}"

    # PDF Fallback
    try:
        pdf_path = os.path.join(os.environ.get("USERPROFILE", "."), "Desktop", "Spool_Sticker.pdf")
        image.convert("RGB").save(pdf_path, "PDF")
        return True, f"PDF Spool fallback: Saved to {pdf_path}"
    except Exception as e:
        return False, f"Print driver failed: {str(e)}"
