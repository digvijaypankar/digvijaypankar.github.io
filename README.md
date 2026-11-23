# Digvijay Satappa Pankar - Developer Portfolio & Windows Systems Engineering Suite

**Author:** Digvijay Satappa Pankar  
**Current Role:** Software Developer at [Compserv Consultants Private Limited](https://www.compservtech.com/) (Since Jan 2024)  
**Location:** Kolhapur, Maharashtra, India  
**Email:** [digvijaypankar73@gmail.com](mailto:digvijaypankar73@gmail.com) | **Phone:** +91 9922193414  
**GitHub:** [https://github.com/digvijay7474](https://github.com/digvijay7474)  

---

## 🌟 Executive Summary

This repository houses the complete source code for **Digvijay Satappa Pankar's Personal Developer Portfolio Website** (ready for instant deployment to GitHub Pages) alongside **four production-grade, modular Python Windows desktop utilities and systems software**.

Every utility has been engineered with native Windows system APIs (`ctypes`, `psapi`, `advapi32`, `kernel32`, `win32print`), cryptographic HMAC-SHA256 licensing algorithms, and PyInstaller `.exe` compilation toolchains.

---

## 📂 Repository Directory Layout

```
portfolio/
├── index.html                       # Production-ready Portfolio Website (GitHub Pages)
├── styles.css                       # Modern Dark-Theme Glassmorphism CSS Design System
├── script.js                        # Filter engine, live search, spec modals & clipboard
├── assets/
│   ├── images/
│   │   └── profile.svg              # Vector Developer Avatar & Tech Monogram
│   └── resume.html                  # Print-ready & Downloadable HTML Curriculum Vitae
├── apps/
│   ├── boost_ram_optimizer/         # APP 1: Windows RAM Optimizer & Deep Cleanup
│   │   ├── main.py                  # CustomTkinter GUI & pystray system tray daemon
│   │   ├── memory_cleaner.py        # psapi.EmptyWorkingSet & ntdll standby list purge
│   │   ├── disk_cleaner.py          # %TEMP%, Prefetch, and thumbnail cache cleaner
│   │   ├── config.json              # Auto-boost thresholds & whitelist
│   │   ├── requirements.txt         # Dependencies
│   │   ├── build_exe.bat            # UAC-admin PyInstaller build script
│   │   └── README.md                # Technical specs
│   ├── autobackup_license_hub/      # APP 2: AutoBackup Copier & Central License Hub
│   │   ├── client/                  # Client Desktop Application
│   │   │   ├── main.py              # CustomTkinter desktop GUI
│   │   │   ├── backup_engine.py     # 24-hr delta backup engine with retry on locked files
│   │   │   ├── license_client.py    # HWID generator & HMAC-SHA256 validator
│   │   │   ├── config.json          # Schedule & licensing config
│   │   │   ├── requirements.txt     # Client dependencies
│   │   │   └── build_exe.bat        # PyInstaller build script
│   │   ├── server/                  # Central License Hub (Flask + SQLite)
│   │   │   ├── app.py               # REST API & Admin Web Portal
│   │   │   ├── models.py            # SQLite database schema
│   │   │   ├── sms_parser.py        # Automated UPI bank SMS regex parser
│   │   │   ├── wsgi.py              # WSGI entry point for PythonAnywhere
│   │   │   ├── requirements.txt     # Server dependencies
│   │   │   └── templates/           # Admin Dashboard & Killswitch templates
│   │   └── README.md                # PythonAnywhere deployment guide
│   ├── date_changer/                # APP 3: Date Changer Utility
│   │   ├── main.py                  # CustomTkinter GUI & NTFS table
│   │   ├── timestamp_manager.py     # kernel32.SetFileTime & guarded SetLocalTime
│   │   ├── config.json              # Presets & settings
│   │   ├── requirements.txt         # Dependencies
│   │   ├── build_exe.bat            # PyInstaller build script
│   │   └── README.md                # Technical specs
│   └── sticker_printer/             # APP 4: Sticker Printing Software
│       ├── main.py                  # CustomTkinter GUI & live WYSIWYG preview
│       ├── data_loader.py           # MS SQL (pyodbc) & Excel (openpyxl) loader
│       ├── label_generator.py       # Code128 barcode & Pillow layout engine
│       ├── printer_service.py       # win32print Windows printer spooler
│       ├── sample_stickers.xlsx     # Generated sample logistics data
│       ├── config.json              # Label layout dimensions & SQL config
│       ├── requirements.txt         # Dependencies
│       ├── build_exe.bat            # PyInstaller build script
│       └── README.md                # Technical specs
└── README.md                        # Master repository documentation
```

---

## 🌐 PART 1: Deploying the Portfolio Website to GitHub Pages

The portfolio website in the root directory (`index.html`, `styles.css`, `script.js`, `assets/`) is completely static with **zero server runtime requirements**.

### 3-Step GitHub Pages Deployment:
1. **Push Repository to GitHub**:
   ```bash
   git init
   git add .
   git commit -m "feat: Initial commit of Digvijay Pankar Portfolio & Windows Desktop Apps"
   git branch -M main
   git remote add origin https://github.com/digvijay7474/digvijay7474.github.io.git
   git push -u origin main
   ```
2. **Enable GitHub Pages**:
   - Go to your repository on GitHub: `https://github.com/digvijay7474/digvijay7474.github.io`
   - Navigate to **Settings** > **Pages** (under Code and automation).
   - Under **Build and deployment** > **Source**, select **Deploy from a branch**.
   - Under **Branch**, choose `main` and root folder `/ (root)`, then click **Save**.
3. **Live Portfolio URL**:
   Your site will be live within 60 seconds at:  
   👉 **`https://digvijay7474.github.io/`**

---

## 🖥️ PART 2: Standalone Windows `.EXE` Build Instructions

Each application in the `apps/` folder includes a standalone `build_exe.bat` file and dedicated `requirements.txt`.

### App 1: Boost & RAM Free Software (`apps/boost_ram_optimizer/`)
- **Key Win32 APIs**: `psapi.EmptyWorkingSet`, `kernel32.SetProcessWorkingSetSize`, `ntdll.NtSetSystemInformation` (`MemoryPurgeStandbyList = 4`), `advapi32.AdjustTokenPrivileges`.
- **PyInstaller Command**:
  ```bash
  cd apps/boost_ram_optimizer
  pyinstaller --noconfirm --onedir --windowed --uac-admin --name "BoostRAMOptimizer" --add-data "config.json;." --hidden-import "psutil" --hidden-import "pystray" --hidden-import "PIL" --hidden-import "customtkinter" main.py
  ```
- **Output Executable**: `dist\BoostRAMOptimizer\BoostRAMOptimizer.exe`

### App 2: AutoBackup Copier (`apps/autobackup_license_hub/client/`)
- **Key Features**: 24-hr delta comparison, locked-file retry backoff, hardware-locked HMAC-SHA256 licensing, telemetry heartbeat.
- **PyInstaller Command**:
  ```bash
  cd apps/autobackup_license_hub/client
  pyinstaller --noconfirm --onefile --windowed --name "AutoBackupCopier" --add-data "config.json;." --hidden-import "requests" --hidden-import "customtkinter" main.py
  ```
- **Output Executable**: `dist\AutoBackupCopier.exe`

### App 3: Date Changer Utility (`apps/date_changer/`)
- **Key Win32 APIs**: `kernel32.CreateFileW` (`FILE_WRITE_ATTRIBUTES`, `FILE_FLAG_BACKUP_SEMANTICS`), `kernel32.SetFileTime`, `kernel32.SetLocalTime`.
- **PyInstaller Command**:
  ```bash
  cd apps/date_changer
  pyinstaller --noconfirm --onefile --windowed --name "DateChangerUtility" --add-data "config.json;." --hidden-import "customtkinter" main.py
  ```
- **Output Executable**: `dist\DateChangerUtility.exe`

### App 4: Sticker Printing Software (`apps/sticker_printer/`)
- **Key Features**: Dual MS SQL / Excel loader, Code128 barcode rendering with Pillow, `win32print` spooling.
- **PyInstaller Command**:
  ```bash
  cd apps/sticker_printer
  pyinstaller --noconfirm --onefile --windowed --name "StickerPrinter" --add-data "config.json;." --add-data "sample_stickers.xlsx;." --hidden-import "openpyxl" --hidden-import "barcode" --hidden-import "PIL" --hidden-import "pyodbc" --hidden-import "customtkinter" main.py
  ```
- **Output Executable**: `dist\StickerPrinter.exe`

---

## ☁️ Central License Hub - PythonAnywhere Deployment
The license portal (`apps/autobackup_license_hub/server/`) runs on PythonAnywhere:
1. In the PythonAnywhere dashboard, create a Python 3.10 virtual environment and install `flask requests`.
2. Map the WSGI configuration file to `apps/autobackup_license_hub/server/wsgi.py`.
3. Reload the web app to manage licenses, trigger instant remote killswitches, and reconcile incoming UPI bank SMS alerts.

---

## 📬 Contact & Inquiries
- **Digvijay Satappa Pankar**
- **Email:** [digvijaypankar73@gmail.com](mailto:digvijaypankar73@gmail.com)
- **Phone:** +91 9922193414
- **Current Position:** Software Developer at Compserv Consultants Pvt. Ltd. (Since Jan 2024)
