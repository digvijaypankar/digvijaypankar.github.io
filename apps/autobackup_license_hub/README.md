# AutoBackup Copier & Central License Hub

**Author:** Digvijay Satappa Pankar  
**Role:** Software Developer, Compserv Consultants Private Limited  
**Location:** Kolhapur, Maharashtra, India  
**GitHub:** [https://github.com/digvijay7474](https://github.com/digvijay7474)

---

## 🚀 Overview

**AutoBackup Copier & Central License Hub** is an enterprise-grade solution combining an automated 24-hour delta backup client (`AutoBackupCopier.exe`) with a cloud-hosted Flask/SQLite license management and automated UPI payment reconciliation portal.

### Key Capabilities

1. **Delta Backup Engine (`client/backup_engine.py`)**:
   - Automated 24-hour delta sync (or custom hourly interval).
   - Timestamp and file-size delta comparison (`st_mtime` & `st_size`) so only altered files are copied.
   - Robust locked/in-use file handling with automatic retry backoff without breaking the transfer queue.
   - Granular directory and file extension filtering (`.git`, `node_modules`, `.tmp`, etc.).
   - Atomic copying preserving file modification timestamps and attributes (`shutil.copy2`).

2. **Hardware-Locked HMAC-SHA256 Licensing (`client/license_client.py`)**:
   - Unique Machine HWID calculated from BIOS UUID, Motherboard Serial Number, and primary MAC address.
   - Tamper-proof HMAC-SHA256 cryptographic signature validation.
   - Seat/PC quantity enforcement.
   - Real-time remote killswitch check during heartbeat telemetry pings.
   - 7-day offline grace period with locally cached, cryptographically signed tokens.

3. **Central License Hub Web Portal (`server/app.py`)**:
   - Production Flask + SQLite web portal deployable on **PythonAnywhere**.
   - Issue custom enterprise license keys with seat limits and expiration dates.
   - Instant 1-click **Killswitch Toggle** to revoke access to compromised or unpaid licenses.
   - Live telemetry feed displaying client IP, hostname, OS, and heartbeat status.
   - **Automated UPI Bank SMS Parser**: Automatically parses bank transaction SMS alerts (HDFC, SBI, ICICI, Axis, PhonePe, Paytm, Google Pay) to extract 12-digit UTR/RRN numbers, amounts, and sender identifiers for automated payment verification.

---

## 📁 Project Architecture

```
apps/autobackup_license_hub/
├── client/
│   ├── main.py              # CustomTkinter client GUI
│   ├── backup_engine.py     # Delta backup engine with retry on locked files
│   ├── license_client.py    # HWID generation & HMAC-SHA256 verification
│   ├── config.json          # Client configuration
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
   Create a free account at [https://www.pythonanywhere.com](https://www.pythonanywhere.com) (e.g., username `digvijay7474`).

2. **Upload Server Files**:
   Open a Bash console in PythonAnywhere and clone your repository or upload the `server/` directory:
   ```bash
   mkdir -p ~/autobackup_hub
   cd ~/autobackup_hub
   # Upload models.py, app.py, sms_parser.py, wsgi.py, and templates/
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
   - Under **Virtualenv**, set the path: `/home/digvijay7474/.virtualenvs/hub-env`.
   - Under **Code**, click on the **WSGI configuration file** link and replace its contents with:
     ```python
     import sys
     import os

     path = '/home/digvijay7474/autobackup_hub'
     if path not in sys.path:
         sys.path.append(path)

     from app import app as application
     ```
   - Click **Save** and then click the green **Reload <username>.pythonanywhere.com** button.

5. **Client Configuration**:
   Update `client/config.json` with your live URL:
   ```json
   "server_url": "https://digvijay7474.pythonanywhere.com"
   ```

---

## 📦 PyInstaller Standalone `.EXE` Build Command

To compile `AutoBackupCopier.exe` into a single standalone executable:

```bash
cd apps/autobackup_license_hub/client
pyinstaller --noconfirm --onefile --windowed --name "AutoBackupCopier" --add-data "config.json;." --hidden-import "requests" --hidden-import "customtkinter" main.py
```

Output: `dist\AutoBackupCopier.exe`.
