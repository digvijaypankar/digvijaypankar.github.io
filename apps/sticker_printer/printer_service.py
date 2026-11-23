"""
Sticker Printing Software - Windows Printer Service
Printer Enumeration & Raw / GDI Print Spooling via win32print / win32ui
Author: Digvijay Satappa Pankar
"""

import os
import subprocess
from typing import List, Tuple
from PIL import Image

try:
    import win32print
    import win32ui
    from PIL import ImageWin
    WIN32_PRINT_AVAILABLE = True
except ImportError:
    WIN32_PRINT_AVAILABLE = False

def list_printers() -> List[str]:
    """
    Returns a list of all local and network printers installed on this Windows PC.
    """
    printers = []

    # Method 1: win32print
    if WIN32_PRINT_AVAILABLE:
        try:
            flags = win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS
            installed = win32print.EnumPrinters(flags)
            for p in installed:
                p_name = p[2]
                if p_name not in printers:
                    printers.append(p_name)
            if printers:
                return printers
        except Exception:
            pass

    # Method 2: PowerShell Get-Printer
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

    return ["Default Windows Printer (PDF / Spooler)"]

def get_default_printer() -> str:
    """Returns the default printer name configured in Windows."""
    if WIN32_PRINT_AVAILABLE:
        try:
            return win32print.GetDefaultPrinter()
        except Exception:
            pass

    printers = list_printers()
    return printers[0] if printers else "Default Windows Printer"

def print_label_image(image: Image.Image, printer_name: str, copies: int = 1) -> Tuple[bool, str]:
    """
    Spools the PIL label image directly to the selected Windows printer.
    """
    if copies < 1:
        copies = 1

    temp_path = os.path.join(os.environ.get("TEMP", "."), "print_sticker_temp.bmp")
    try:
        # Convert to RGB BMP for Windows GDI compatibility
        image.convert("RGB").save(temp_path, "BMP")
    except Exception as e:
        return False, f"Could not save temp print buffer: {str(e)}"

    if WIN32_PRINT_AVAILABLE:
        try:
            hDC = win32ui.CreateDC()
            hDC.CreatePrinterDC(printer_name)

            printable_area = (hDC.GetDeviceCaps(8), hDC.GetDeviceCaps(10)) # HORZRES, VERTRES
            printer_size = (hDC.GetDeviceCaps(110), hDC.GetDeviceCaps(111)) # PHYSICALWIDTH, PHYSICALHEIGHT

            bmp = Image.open(temp_path)

            for _ in range(copies):
                hDC.StartDoc("Company Box Sticker Print")
                hDC.StartPage()

                dib = ImageWin.Dib(bmp)
                # Scale and center on printable canvas
                target_w = min(printable_area[0], int(image.width * 2))
                target_h = min(printable_area[1], int(image.height * 2))
                dib.draw(hDC.GetHandleOutput(), (0, 0, target_w, target_h))

                hDC.EndPage()
                hDC.EndDoc()

            hDC.DeleteDC()
            return True, f"Sent {copies} copy/copies to '{printer_name}'."
        except Exception as e:
            # Fallback to ShellExecute print
            try:
                import win32api
                for _ in range(copies):
                    win32api.ShellExecute(0, "printto", temp_path, f'"{printer_name}"', ".", 0)
                return True, f"Spolled {copies} copy/copies via Windows Shell to '{printer_name}'."
            except Exception as shell_err:
                return False, f"Printing error: {str(e)} | Shell error: {str(shell_err)}"

    # If win32print not installed, export to PDF/PNG as fallback
    try:
        pdf_path = os.path.join(os.environ.get("USERPROFILE", "."), "Desktop", "Printed_Sticker.pdf")
        image.convert("RGB").save(pdf_path, "PDF")
        return True, f"Print simulation: Saved {copies} copy/copies to PDF: {pdf_path}"
    except Exception as e:
        return False, f"Print driver failed: {str(e)}"

if __name__ == "__main__":
    printers = list_printers()
    print("Available Printers:", printers)
    print("Default Printer:", get_default_printer())
