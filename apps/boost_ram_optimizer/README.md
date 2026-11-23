# Boost & RAM Free Software

**Author:** Digvijay Satappa Pankar  
**Role:** Software Developer, Compserv Consultants Private Limited  
**Location:** Kolhapur, Maharashtra, India  
**GitHub:** [https://github.com/digvijay7474](https://github.com/digvijay7474)

---

## 🚀 Overview

**Boost & RAM Free Software** is a high-performance Windows PC optimizer inspired by Microsoft PC Manager's "Smart Boost" and "Deep Cleanup". It operates completely independently **without any unsafe third-party kernel drivers**, relying strictly on native Windows API calls via `ctypes`.

### Key Features
1. **RAM Optimizer (Smart Boost Engine)**:
   - **Working Set Trimming**: Iterates running processes (`psutil`), opens process handles with `PROCESS_QUERY_INFORMATION | PROCESS_SET_QUOTA`, and invokes `psapi.EmptyWorkingSet` (with fallback to `kernel32.SetProcessWorkingSetSize(-1, -1)`) to reclaim idle memory pages.
   - **Standby List & Cache Purge (Admin Mode)**: When run elevated as Administrator, enables `SeProfileSingleProcessPrivilege` and `SeIncreaseQuotaPrivilege` via `advapi32.AdjustTokenPrivileges`, and calls `ntdll.NtSetSystemInformation` with `SystemMemoryListInformation = 80` (`MemoryPurgeStandbyList = 4`) to flush standby cached RAM.
   - **User-Space Graceful Fallback**: Safely falls back to user-space working-set trimming if run without Administrator privileges.
   - **Auto-Boost at >75% RAM**: Background daemon thread polls `psutil.virtual_memory().percent` every 3 seconds and automatically triggers cleanup above 75% (configurable from 50% to 95%) with a **60-second anti-thrashing cooldown**.

2. **Deep Disk Cleanup**:
   - Scans and deletes temporary files in `%TEMP%`, `C:\Windows\Temp`, `C:\Windows\Prefetch` (Admin mode), Windows Explorer thumbnail cache (`thumbcache_*.db`), crash dumps (`%LocalAppData%\CrashDumps`), and Windows Update download cache.
   - Safely skips locked or in-use files (`PermissionError`/`OSError`) without crashing.
   - Accurately reports reclaimable size beforehand and exact MB freed after cleanup.

3. **Modern Dark GUI & System Tray**:
   - Dark theme built using `customtkinter`.
   - Real-time RAM meter (Used GB / Total GB and %).
   - Real-time `Local Disk (C:)` storage gauge and temp size scanner.
   - Live activity and optimization log box.
   - Optional Windows startup toggle (`HKCU\Software\Microsoft\Windows\CurrentVersion\Run`).
   - System tray daemon (`pystray`) with quick actions: *Boost Now*, *Deep Clean*, *Toggle Auto-Boost*, *Open Dashboard*, and *Exit*.

---

## 📁 Project Structure

```
apps/boost_ram_optimizer/
├── main.py              # Main GUI application & system tray daemon
├── memory_cleaner.py    # Windows ctypes memory trimming & standby purge
├── disk_cleaner.py      # Deep disk cleanup engine
├── config.json          # Application configuration & process whitelist
├── requirements.txt     # Python dependencies
├── build_exe.bat        # PyInstaller build batch script
└── README.md            # Technical documentation
```

---

## 🛠️ Installation & Running from Source

```bash
cd apps/boost_ram_optimizer
pip install -r requirements.txt
python main.py
```

---

## 📦 PyInstaller Standalone `.EXE` Build Command

To compile into a standalone Windows `.exe` with Administrator (UAC) elevation embedded in the manifest:

```bash
pyinstaller --noconfirm --onedir --windowed --uac-admin --name "BoostRAMOptimizer" --add-data "config.json;." --hidden-import "psutil" --hidden-import "pystray" --hidden-import "PIL" --hidden-import "customtkinter" main.py
```

Or double-click `build_exe.bat` to compile automatically. The resulting executable is output to:
`dist\BoostRAMOptimizer\BoostRAMOptimizer.exe`.
