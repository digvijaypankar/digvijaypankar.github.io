# Date Changer Utility

**Author:** Digvijay Satappa Pankar  
**Role:** Software Developer, Compserv Consultants Private Limited  
**Location:** Kolhapur, Maharashtra, India  
**GitHub:** [https://github.com/digvijay7474](https://github.com/digvijay7474)

---

## 🚀 Overview

**Date Changer Utility** is a precision Windows desktop tool built with Python and native Win32 APIs via `ctypes`. It allows granular inspection and bulk modification of file and directory timestamps (**Created**, **Modified**, and **Accessed**) without third-party drivers or unstable file locks.

### Key Capabilities

1. **Native Windows NTFS Timestamp Modification**:
   - Uses `kernel32.CreateFileW` with `FILE_WRITE_ATTRIBUTES` and `FILE_FLAG_BACKUP_SEMANTICS` (enabling operations on directories as well as files).
   - Converts Python datetimes to 64-bit Windows `FILETIME` structures (100-nanosecond intervals since Jan 1, 1601 UTC).
   - Invokes `kernel32.SetFileTime` with graceful fallback to `os.utime`.

2. **Versatile Presets & Selection**:
   - Update **Created**, **Modified**, or **Accessed** timestamps individually or simultaneously.
   - Quick presets:
     - *Touch Now (Current Date & Time)*
     - *Match Modified to Created*
     - *Match Created to Modified*
     - *Offset +/- 1 Day*
     - *Custom Date & Time Picker*

3. **Batch & Recursive Directory Traversal**:
   - Pick individual/multiple files or entire folders with recursive subfolder inclusion.
   - Before/after inspection grid (Treeview).
   - Catches read-only and permission locks (`PermissionError`/`OSError`) without halting the batch queue.

4. **Guarded System Clock Adjustment**:
   - Isolated tab for adjusting the Windows operating system hardware/software clock via `kernel32.SetLocalTime`.
   - Requires explicit checkbox confirmation and double-confirmation dialog to protect SSL certificates and task schedulers.

---

## 📁 Project Structure

```
apps/date_changer/
├── main.py                 # CustomTkinter GUI & Treeview grid
├── timestamp_manager.py    # Native Win32 SetFileTime & SetLocalTime ctypes engine
├── config.json             # Configuration & presets
├── requirements.txt        # Dependencies
├── build_exe.bat           # PyInstaller build batch script
└── README.md
```

---

## 📦 PyInstaller Standalone `.EXE` Build Command

```bash
cd apps/date_changer
pyinstaller --noconfirm --onefile --windowed --name "DateChangerUtility" --add-data "config.json;." --hidden-import "customtkinter" main.py
```

Output: `dist\DateChangerUtility.exe`.
