# Digvijay Satappa Pankar - Developer Portfolio & Windows Systems Engineering Suite

**Author:** Digvijay Satappa Pankar  
**Current Role:** Full-Stack Software Developer at [Compserv Consultants Private Limited](https://www.compservtech.com/) (Since Jan 2024)  
**Location:** Kolhapur, Maharashtra, India  
**Email:** [digvijaypankar73@gmail.com](mailto:digvijaypankar73@gmail.com) | **Phone:** [+91 9922193414](tel:+919922193414)  
**GitHub Profile:** [https://github.com/digvijaypankar](https://github.com/digvijaypankar)  
**Live Portfolio Website:** [https://digvijaypankar.github.io](https://digvijaypankar.github.io)  

---

## 🌟 Executive Summary

This repository contains the complete production-ready source code for **Digvijay Satappa Pankar's Personal Developer Portfolio Website** (deployable on GitHub Pages with zero server dependencies) together with **four modular, enterprise-grade Python Windows desktop utilities and systems applications**.

Each application is built with native Win32 system APIs (`ctypes`, `psapi`, `advapi32`, `kernel32`, `win32print`, `win32file`), cryptographic HMAC-SHA256 licensing with offline grace tokens, SQL Server T-SQL stored procedures, and automated PyInstaller `.exe` compilation toolchains.

---

## 📂 Repository Directory Layout

```
portfolio/
├── index.html                       # Responsive Portfolio Website (GitHub Pages deployable)
├── styles.css                       # Dark/Light theme system with glassmorphism & responsive CSS
├── app.js                           # Search, category filters, spec modal, clipboard & theme switcher
├── script.js                        # Compatibility wrapper loading app.js
├── assets/
│   ├── Digvijay_Pankar_Resume.pdf   # Complete printable PDF Curriculum Vitae
│   ├── resume.html                  # Responsive HTML Resume with direct PDF download
│   └── images/
│       └── profile.svg              # Vector Developer Avatar & Tech Badges (.NET, Python, SQL)
├── apps/
│   ├── boost_ram_optimizer/         # APP 1: Windows RAM Optimizer & Deep Cleanup
│   │   ├── main.py                  # Single-instance mutex, CustomTkinter GUI & pystray system tray daemon
│   │   ├── memory_cleaner.py        # psapi.EmptyWorkingSet & ntdll NtSetSystemInformation standby purge
│   │   ├── disk_cleaner.py          # %TEMP%, Prefetch, crash dumps, and thumbnail cache cleaner
│   │   ├── config.json              # Auto-boost thresholds (>75%), 60s cooldown & process whitelist
│   │   ├── requirements.txt         # Dependencies (psutil, customtkinter, pystray, pillow, pywin32)
│   │   ├── build_exe.bat            # UAC-admin PyInstaller build script (--uac-admin --onefile)
│   │   └── README.md                # Technical architecture & Win32 API specifications
│   ├── autobackup_license_hub/      # APP 2: AutoBackup Copier & Central License Hub
│   │   ├── client/                  # Client Desktop Backup Utility
│   │   │   ├── main.py              # CustomTkinter GUI with multi-folder table & 24-hr scheduler
│   │   │   ├── backup_engine.py     # Multi-folder delta backup with locked-file retry & SHA-256 validation
│   │   │   ├── license_client.py    # HWID generator, HMAC-SHA256 validator & 72-hr encrypted grace cache
│   │   │   ├── config.json          # Folder pairs, grace token & server endpoint configuration
│   │   │   ├── requirements.txt     # Client dependencies
│   │   │   └── build_exe.bat        # PyInstaller build batch script
│   │   ├── server/                  # Central License Hub (Flask + SQLite)
│   │   │   ├── app.py               # REST API, UPI verification & Admin Web Portal
│   │   │   ├── models.py            # SQLite database schema (Machines, Licenses, Audit Logs)
│   │   │   ├── sms_parser.py        # Automated UPI bank SMS regex parser (HDFC, SBI, ICICI, Axis)
│   │   │   ├── wsgi.py              # WSGI entry point for PythonAnywhere hosting
│   │   │   ├── requirements.txt     # Server dependencies (Flask, requests)
│   │   │   └── templates/           # Admin Dashboard, Machine Registry & Killswitch UI
│   │   └── README.md                # PythonAnywhere deployment & telemetry guide
│   ├── date_changer/                # APP 3: Date Changer Utility
│   │   ├── main.py                  # CustomTkinter GUI, sortable treeview & batch presets
│   │   ├── timestamp_manager.py     # Win32 win32file.SetFileTime with read-only bypass & clock adjuster
│   │   ├── config.json              # Date presets, safety guardrails & options
│   │   ├── requirements.txt         # Dependencies (pywin32, customtkinter)
│   │   ├── build_exe.bat            # PyInstaller build script
│   │   └── README.md                # Technical specs
│   └── sticker_printer/             # APP 4: Sticker Printing Software
│       ├── main.py                  # CustomTkinter GUI, search filter, box count & printer spooler
│       ├── data_loader.py           # MS SQL (pyodbc) SP execution & Excel (pandas / openpyxl) loader
│       ├── label_printer.py         # Code128 barcode rendering, Pillow layout & Win32 GDI print spooler
│       ├── sample_stickers.xlsx     # Generated sample logistics data
│       ├── config.json              # Label layout dimensions (100mm x 50mm, 203 DPI) & SQL config
│       ├── requirements.txt         # Dependencies (pandas, openpyxl, Pillow, python-barcode, pyodbc, pywin32)
│       ├── build_exe.bat            # PyInstaller build batch script
│       └── README.md                # Technical specs
└── README.md                        # Master repository documentation
```

---

## 🌐 PART 1: Deploying the Portfolio Website to GitHub Pages

The portfolio website in the root directory (`index.html`, `styles.css`, `app.js`, `assets/`) is completely static with **zero server runtime requirements**.

### 3-Step GitHub Pages Deployment:
1. **Push Repository to GitHub**:
   ```bash
   git init
   git add .
   git commit -m "feat: complete production portfolio and modular windows desktop apps"
   git branch -M main
   git remote add origin https://github.com/digvijaypankar/digvijaypankar.github.io.git
   git push -u origin main
   ```
2. **Enable GitHub Pages**:
   - Go to your repository on GitHub: `https://github.com/digvijaypankar/digvijaypankar.github.io`
   - Navigate to **Settings** > **Pages** (under Code and automation).
   - Under **Build and deployment** > **Source**, select **Deploy from a branch**.
   - Under **Branch**, choose `main` and root folder `/ (root)`, then click **Save**.
3. **Live Portfolio URL**:
   Your site will be live within 60 seconds at:  
   👉 **`https://digvijaypankar.github.io/`**

---

## 🖥️ PART 2: Standalone Windows `.EXE` Build Instructions

Each application in the `apps/` folder includes a standalone `build_exe.bat` file and dedicated `requirements.txt`.

### App 1: Boost & RAM Free Software (`apps/boost_ram_optimizer/`)
- **Key Win32 APIs**: Single-instance mutex (`win32event.CreateMutex`), startup registry toggle, `psapi.EmptyWorkingSet`, `kernel32.SetProcessWorkingSetSize(-1, -1)`, `ntdll.NtSetSystemInformation` (`MemoryPurgeStandbyList = 4`), `advapi32.AdjustTokenPrivileges` (`SeProfileSingleProcessPrivilege`).
- **PyInstaller Command**:
  ```bash
  cd apps/boost_ram_optimizer
  pyinstaller --noconfirm --onefile --windowed --uac-admin --name "BoostRAMOptimizer" --add-data "config.json;." --hidden-import "psutil" --hidden-import "pystray" --hidden-import "PIL" --hidden-import "customtkinter" --hidden-import "win32event" --hidden-import "win32api" --hidden-import "win32gui" --hidden-import "win32con" main.py
  ```
- **Output Executable**: `dist\BoostRAMOptimizer.exe`

### App 2: AutoBackup Copier (`apps/autobackup_license_hub/client/`)
- **Key Features**: Multi-folder pairs, 24-hr delta comparison, locked-file retry backoff, SHA-256 byte verification, rotating logs (`backup.log`), deterministic HWID generation, HMAC-SHA256 licensing with encrypted 72-hour offline grace cache, remote killswitch telemetry.
- **PyInstaller Command**:
  ```bash
  cd apps/autobackup_license_hub/client
  pyinstaller --noconfirm --onefile --windowed --name "AutoBackupCopier" --add-data "config.json;." --hidden-import "requests" --hidden-import "customtkinter" main.py
  ```
- **Output Executable**: `dist\AutoBackupCopier.exe`

### App 3: Date Changer Utility (`apps/date_changer/`)
- **Key Win32 APIs**: `win32file.CreateFile` (`GENERIC_READ | GENERIC_WRITE`, `FILE_FLAG_BACKUP_SEMANTICS`), read-only attribute unmasking and restoration, `win32file.SetFileTime`, `win32api.SetLocalTime` with safety bounds.
- **PyInstaller Command**:
  ```bash
  cd apps/date_changer
  pyinstaller --noconfirm --onefile --windowed --name "DateChangerUtility" --add-data "config.json;." --hidden-import "customtkinter" --hidden-import "win32file" --hidden-import "win32api" --hidden-import "win32con" main.py
  ```
- **Output Executable**: `dist\DateChangerUtility.exe`

### App 4: Sticker Printing Software (`apps/sticker_printer/`)
- **Key Features**: Dual MS SQL (`EXEC Sel_GetBoxStickerData @InvoiceNo=?`) and Excel (`pandas` / `openpyxl`) ingestion, Code128 barcode generation, auto-wrapped part descriptions, box count highlight (`Box 1 of 5`), `win32print` / `win32ui` direct GDI spooling.
- **PyInstaller Command**:
  ```bash
  cd apps/sticker_printer
  pyinstaller --noconfirm --onefile --windowed --name "StickerPrinter" --add-data "config.json;." --add-data "sample_stickers.xlsx;." --hidden-import "openpyxl" --hidden-import "pandas" --hidden-import "barcode" --hidden-import "PIL" --hidden-import "pyodbc" --hidden-import "win32print" --hidden-import "win32ui" --hidden-import "customtkinter" main.py
  ```
- **Output Executable**: `dist\StickerPrinter.exe`

---

## ☁️ Central License Hub - PythonAnywhere Deployment
The license portal (`apps/autobackup_license_hub/server/`) runs on PythonAnywhere:
1. In the PythonAnywhere dashboard, create a Python 3.10 virtual environment and run `pip install -r requirements.txt`.
2. Configure the WSGI file to load `apps/autobackup_license_hub/server/wsgi.py`.
3. Open the web dashboard to manage customer machines, issue HMAC-SHA256 licenses, activate immediate remote killswitches, and reconcile incoming UPI payment alerts.

---

## 📬 Contact & Inquiries
- **Digvijay Satappa Pankar**
- **Email:** [digvijaypankar73@gmail.com](mailto:digvijaypankar73@gmail.com)
- **Phone:** [+91 9922193414](tel:+919922193414)
- **Current Position:** Software Developer at Compserv Consultants Pvt. Ltd. (Since Jan 2024)
- **GitHub:** [https://github.com/digvijaypankar](https://github.com/digvijaypankar)
