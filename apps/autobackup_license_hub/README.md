# AutoBackup Copier & Central License Hub

**Author:** Digvijay Satappa Pankar  
**Role:** Full-Stack Software Developer, Compserv Consultants Private Limited  
**Location:** Kolhapur, Maharashtra, India  
**GitHub:** [https://github.com/digvijaypankar](https://github.com/digvijaypankar)  
**Repository:** [https://github.com/digvijaypankar/AutoBackup-Copier](https://github.com/digvijaypankar/AutoBackup-Copier)  

---

## 🚀 Overview

**AutoBackup Copier & Central License Hub** is an enterprise-grade solution combining an automated multi-folder delta backup client (`AutoBackupCopier.exe`) with a cloud-hosted Flask/SQLite licensing portal and automated UPI payment reconciliation engine.

### Key Capabilities

1. **Multi-Folder Delta Backup Engine (`client/backup_engine.py`)**:
   - Automated 24-hour delta sync (or custom scheduled interval).
   - Synchronizes multiple source-destination folder pairs configured in `config.json`.
   - Compares modification timestamps (`st_mtime`) and file sizes (`st_size`) so only altered files are copied.
   - Robust locked/in-use file handling with automatic retry backoff without breaking the transfer queue.
   - Optional SHA-256 integrity verification.
   - Granular directory and file extension filtering (supporting SQL `.dmp`/`.bak`, documents, archives).
   - Atomic copying preserving file modification timestamps and attributes (`shutil.copy2`).
   - Rotating local logs (`autobackup.log`) via `RotatingFileHandler`.

2. **Hardware-Locked HMAC-SHA256 Licensing (`client/license_client.py`)**:
   - Deterministic Machine HWID calculated from Motherboard UUID, CPU Processor ID, and System Volume Serial Number.
   - Tamper-proof HMAC-SHA256 cryptographic signature validation.
   - Seat/PC quantity enforcement.
   - Real-time remote killswitch check during heartbeat telemetry pings.
   - **72-Hour Encrypted Offline Grace Period**: Caches an obfuscated cryptographic token locally to permit uninterrupted backups if client internet is temporarily down.

3. **Central License Hub Web Portal (`server/app.py`)**:
   - Production Flask + SQLite web portal deployable on **PythonAnywhere**.
   - Issue custom enterprise license keys with seat limits and expiration dates.
   - Instant 1-click **Killswitch Toggle** to revoke access for compromised or unpaid licenses.
   - Live telemetry feed displaying client IP, hostname, OS, and heartbeat status.
   - **Automated UPI Payment Reconciler (`/api/upi-verify`)**: Automatically parses bank transaction SMS alerts (HDFC, SBI, ICICI, Axis, PhonePe, Paytm, Google Pay) to extract 12-digit UTR/RRN numbers, amounts, and sender identifiers for automated payment verification and license auto-extension.

---

## 📁 Project Architecture

```
apps/autobackup_license_hub/
├── client/
│   ├── main.py              # CustomTkinter desktop GUI with multi-folder pair management
│   ├── backup_engine.py     # Multi-folder delta backup engine with retry & SHA-256
│   ├── license_client.py    # Deterministic HWID & 72-hr encrypted grace token
│   ├── config.json          # Schedule & multi-pair configuration
│   ├── requirements.txt     # Client dependencies
│   └── build_exe.bat        # PyInstaller build batch script
├── server/
│   ├── app.py               # Flask REST API & admin dashboard
│   ├── models.py            # SQLite database schema (Licenses, Activations, Payments)
│   ├── sms_parser.py        # Automated UPI bank SMS parser
│   ├── wsgi.py              # WSGI entry point for PythonAnywhere
│   ├── requirements.txt     # Server dependencies
│   └── templates/
│       ├── base.html        # Glassmorphic layout
│       ├── dashboard.html   # Telemetry & stats dashboard
│       ├── licenses.html    # Key generator & killswitch controls
│       └── payments.html    # UPI SMS payment reconciler
└── README.md
```

---

## ☁️ PythonAnywhere Deployment Guide

To deploy the Central License Hub on PythonAnywhere:

1. **Sign Up / Log In**:
   Create an account at [https://www.pythonanywhere.com](https://www.pythonanywhere.com) (e.g., username `digvijaypankar`).

2. **Upload Server Files**:
   Open a Bash console in PythonAnywhere and create your project directory:
   ```bash
   mkdir -p ~/autobackup_hub
   cd ~/autobackup_hub
   # Upload server/app.py, models.py, sms_parser.py, wsgi.py, and templates/
   ```

3. **Create Virtual Environment & Install Dependencies**:
   ```bash
   mkvirtualenv --python=/usr/bin/python3.10 hub-env
   pip install flask requests
   python models.py  # Initializes SQLite licenses.db
   ```

4. **Configure Web Tab on PythonAnywhere**:
   - Go to the **Web** tab in the PythonAnywhere dashboard.
   - Click **Add a new web app**, choose **Manual configuration**, and select **Python 3.10**.
   - Under **Virtualenv**, set path: `/home/digvijaypankar/.virtualenvs/hub-env`.
   - Under **Code**, click on the **WSGI configuration file** link and set:
     ```python
     import sys
     import os

     path = '/home/digvijaypankar/autobackup_hub'
     if path not in sys.path:
         sys.path.append(path)

     from app import app as application
     ```
   - Click **Save** and then click the green **Reload <username>.pythonanywhere.com** button.

5. **Client Configuration**:
   Update `client/config.json` with your live URL:
   ```json
   "server_url": "https://digvijaypankar.pythonanywhere.com"
   ```

---

## 📦 PyInstaller Standalone `.EXE` Build Command

To compile `AutoBackupCopier.exe` into a single standalone executable:

```bash
cd apps/autobackup_license_hub/client
pyinstaller --noconfirm --onefile --windowed --name "AutoBackupCopier" --add-data "config.json;." --hidden-import "requests" --hidden-import "customtkinter" main.py
```

Output: `dist\AutoBackupCopier.exe`.
