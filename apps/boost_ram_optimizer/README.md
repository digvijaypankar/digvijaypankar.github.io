# Boost & RAM Free Software

**Author:** Digvijay Satappa Pankar  
**Role:** Full-Stack Software Developer, Compserv Consultants Private Limited  
**Location:** Kolhapur, Maharashtra, India  
**GitHub:** [https://github.com/digvijaypankar](https://github.com/digvijaypankar)  
**Repository:** [https://github.com/digvijaypankar/Boost-RAM-Optimizer](https://github.com/digvijaypankar/Boost-RAM-Optimizer)  

---

## 🚀 Overview

**Boost & RAM Free Software** is a high-performance Windows PC optimizer modeled after Microsoft PC Manager's "Smart Boost" and "Deep Cleanup". It operates completely independently **without any third-party kernel drivers**, relying strictly on native Windows API calls via `ctypes` and `pywin32`.

### Key Features
1. **Single-Instance Enforcement & Win32 Activation**:
   - Creates a named Windows mutex (`win32event.CreateMutex`) on startup.
   - If an instance is already running, brings the existing window to the foreground (`win32gui.SetForegroundWindow`) and terminates the duplicate process immediately.

2. **RAM Optimizer (Smart Boost Engine)**:
   - **Working Set Trimming**: Iterates running processes (`psutil`), opens process handles with `PROCESS_QUERY_INFORMATION | PROCESS_SET_QUOTA`, and invokes `psapi.EmptyWorkingSet` (with fallback to `kernel32.SetProcessWorkingSetSize(-1, -1)`) to reclaim idle memory pages.
   - **Standby List & Cache Purge (Admin Mode)**: When run elevated as Administrator, enables `SeProfileSingleProcessPrivilege` and `SeIncreaseQuotaPrivilege` via `advapi32.AdjustTokenPrivileges`, and calls `ntdll.NtSetSystemInformation` with `SystemMemoryListInformation = 80` (`MemoryPurgeStandbyList = 4`) to flush standby cached RAM.
   - **User-Space Graceful Fallback**: Safely falls back to user-space working-set trimming if run without Administrator privileges.
   - **Process Whitelist**: Configurable exclusion list in `config.json` protecting database engines (e.g. `sqlservr.exe`) and OS critical processes (`csrss.exe`, `lsass.exe`, `dwm.exe`).
   - **Auto-Boost Daemon**: Background thread polls `psutil.virtual_memory().percent` every 3 seconds and automatically triggers cleanup above 75% (configurable from 50% to 95%) with a **60-second anti-thrashing cooldown**.

3. **Deep Disk Cleanup**:
   - Scans and deletes temporary files in `%TEMP%`, `C:\Windows\Temp`, `C:\Windows\Prefetch` (Admin mode), Windows Explorer thumbnail cache (`thumbcache_*.db`), crash dumps (`%LocalAppData%\CrashDumps`), and optional Windows Update download cache.
   - Safely skips locked or in-use files (`PermissionError`/`OSError`) without crashing.
   - Accurately reports reclaimable size beforehand and exact MB freed after cleanup.

4. **Modern Dark GUI & System Tray**:
   - Dark theme built using `customtkinter`.
   - Real-time RAM meter (Used GB / Total GB and %) and Local Disk (C:) storage gauge.
   - Live activity and optimization log box.
   - Optional Windows startup toggle (`HKCU\Software\Microsoft\Windows\CurrentVersion\Run`).
   - System tray daemon (`pystray`) with dynamic tooltip showing current RAM usage % and quick actions: *Boost Now*, *Deep Clean*, *Toggle Auto-Boost*, *Open Dashboard*, and *Exit*.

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
pyinstaller --noconfirm --onefile --windowed --uac-admin --name "BoostRAMOptimizer" --add-data "config.json;." --hidden-import "psutil" --hidden-import "pystray" --hidden-import "PIL" --hidden-import "customtkinter" --hidden-import "win32event" --hidden-import "win32api" --hidden-import "win32gui" main.py
```

Or double-click `build_exe.bat` to compile automatically. The resulting single executable is output to:
`dist\BoostRAMOptimizer.exe`.
