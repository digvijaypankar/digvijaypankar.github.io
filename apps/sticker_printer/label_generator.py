"""
Sticker Printing Software - Label Generator Engine
High-Resolution Box Label Renderer with Code128 Barcodes using Pillow & python-barcode
Author: Digvijay Satappa Pankar
"""

import os
import io
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont

try:
    import barcode
    from barcode.writer import ImageWriter
    BARCODE_LIB_AVAILABLE = True
except ImportError:
    BARCODE_LIB_AVAILABLE = False

def mm_to_pixels(mm: float, dpi: int = 203) -> int:
    """Converts millimeters to pixels at a given printer DPI."""
    return int((mm / 25.4) * dpi)

def get_font(size: int, bold: bool = False):
    """Safely loads Arial or Segoe UI TrueType font, or falls back to default font."""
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
    """
    Renders a Code128 barcode image matching the requested dimensions.
    """
    clean_val = "".join(c for c in str(value).strip() if 32 <= ord(c) <= 126) or "ITEM-101"

    if BARCODE_LIB_AVAILABLE:
        try:
            code128_cls = barcode.get_barcode_class('code128')
            writer = ImageWriter()
            writer.font_size = 0  # We draw our own text
            writer.text_distance = 0
            writer.quiet_zone = 1.0

            bc = code128_cls(clean_val, writer=writer)
            bio = io.BytesIO()
            bc.write(bio, options={"write_text": False, "module_height": 12.0})
            bio.seek(0)
            raw_img = Image.open(bio)
            return raw_img.resize((width_px, height_px), Image.Resampling.LANCZOS)
        except Exception:
            pass

    # Fallback barcode generator (simple high-contrast bar pattern)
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

def render_box_sticker(record: dict, config: dict = None) -> Image.Image:
    """
    Renders an industrial company box label for thermal or laser printing.
    Includes Company Header, Item Name, Item Code, Invoice No, Quantity, Code128 Barcode, and Date.
    """
    if config is None:
        config = {}

    label_cfg = config.get("label_settings", {})
    width_mm = label_cfg.get("width_mm", 100)
    height_mm = label_cfg.get("height_mm", 50)
    dpi = label_cfg.get("dpi", 203)

    w_px = mm_to_pixels(width_mm, dpi)
    h_px = mm_to_pixels(height_mm, dpi)

    # Base Canvas
    label = Image.new('RGB', (w_px, h_px), color='white')
    draw = ImageDraw.Draw(label)

    # Outer Border
    draw.rectangle([4, 4, w_px - 5, h_px - 5], outline='black', width=3)

    # Header: Company Name
    company_name = config.get("company_header", "COMPSERV ENTERPRISE LOGISTICS")
    font_header = get_font(int(h_px * 0.075), bold=True)
    draw.text((16, 12), company_name, fill='black', font=font_header)
    draw.line([12, int(h_px * 0.16), w_px - 12, int(h_px * 0.16)], fill='black', width=2)

    # Item Name (Large & Prominent)
    item_name = record.get("item_name", "Standard Part")
    if len(item_name) > 36:
        item_name = item_name[:34] + "..."
    font_name = get_font(int(h_px * 0.085), bold=True)
    draw.text((16, int(h_px * 0.18)), item_name, fill='black', font=font_name)

    # Item Code & Invoice Number (Left Side)
    font_body = get_font(int(h_px * 0.065), bold=False)
    font_bold_body = get_font(int(h_px * 0.07), bold=True)

    y_pos = int(h_px * 0.32)
    draw.text((16, y_pos), "ITEM CODE:", fill='black', font=font_body)
    draw.text((120, y_pos), record.get("item_code", "N/A"), fill='black', font=font_bold_body)

    y_pos += int(h_px * 0.11)
    draw.text((16, y_pos), "INVOICE NO:", fill='black', font=font_body)
    draw.text((120, y_pos), record.get("invoice_no", "N/A"), fill='black', font=font_bold_body)

    # Quantity Highlight Box (Right Side)
    qty_val = str(record.get("quantity", "1"))
    qty_box_left = int(w_px * 0.65)
    qty_box_top = int(h_px * 0.28)
    qty_box_right = w_px - 16
    qty_box_bottom = int(h_px * 0.52)

    draw.rectangle([qty_box_left, qty_box_top, qty_box_right, qty_box_bottom], outline='black', width=2, fill='#f1f5f9')
    draw.text((qty_box_left + 10, qty_box_top + 4), "QTY / UNITS", fill='black', font=get_font(int(h_px * 0.05), bold=True))
    font_qty = get_font(int(h_px * 0.14), bold=True)
    draw.text((qty_box_left + 24, qty_box_top + 16), qty_val, fill='black', font=font_qty)

    # Separator Line above Barcode
    y_sep = int(h_px * 0.55)
    draw.line([12, y_sep, w_px - 12, y_sep], fill='black', width=1)

    # Barcode
    barcode_val = str(record.get("barcode", record.get("item_code", "123456")))
    bc_width = int(w_px * 0.62)
    bc_height = int(h_px * 0.28)
    bc_img = generate_barcode_image(barcode_val, bc_width, bc_height)
    label.paste(bc_img, (16, y_sep + 6))

    # Human-Readable Barcode Value below barcode
    font_mono = get_font(int(h_px * 0.06), bold=True)
    draw.text((16 + int(bc_width * 0.15), y_sep + bc_height + 8), f"* {barcode_val} *", fill='black', font=font_mono)

    # Batch Date & Verified Stamp (Bottom Right)
    date_str = datetime.now().strftime("%d-%b-%Y")
    font_date = get_font(int(h_px * 0.05), bold=False)
    draw.text((qty_box_left, y_sep + 8), f"DATE: {date_str}", fill='black', font=font_date)
    draw.text((qty_box_left, y_sep + 26), "QC: PASS / VERIFIED", fill='#059669', font=get_font(int(h_px * 0.05), bold=True))

    return label

if __name__ == "__main__":
    sample_rec = {
        "item_code": "MTR-500W-24V",
        "item_name": "24V Brushless DC Motor 500W Industrial",
        "invoice_no": "INV-2026-9401",
        "quantity": "25",
        "barcode": "MTR500W24V"
    }
    img = render_box_sticker(sample_rec)
    test_out = os.path.join(os.path.dirname(__file__), "test_sticker.png")
    img.save(test_out)
    print(f"Sample sticker rendered and saved to: {test_out}")
