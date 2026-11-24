# Date Changer Utility

**Author:** Digvijay Satappa Pankar  
**Role:** Full-Stack Software Developer, Compserv Consultants Private Limited  
**Location:** Kolhapur, Maharashtra, India  
**GitHub:** [https://github.com/digvijaypankar](https://github.com/digvijaypankar)  
**Repository:** [https://github.com/digvijaypankar/Date-Changer-Utility](https://github.com/digvijaypankar/Date-Changer-Utility)  

---

## 🚀 Overview

**Date Changer Utility** is a precision Windows desktop tool built with Python and native Win32 APIs (`pywin32` / `win32file`). It enables granular inspection, sortable before-and-after preview, and bulk modification of file and directory timestamps (**Created**, **Modified**, and **Accessed**) without third-party drivers or altering file contents.

### Key Capabilities

1. **Native Win32 FileTime Modification**:
   - Uses `win32file.CreateFile` with `FILE_WRITE_ATTRIBUTES` and `FILE_FLAG_BACKUP_SEMANTICS` (enabling operations on directories as well as files).
   - Converts Python datetimes to `pywintypes.Time` structures and commits via `win32file.SetFileTime`.
   - **Temporary Read-Only Attribute Bypass**: Automatically clears `FILE_ATTRIBUTE_READONLY` before applying timestamps and restores original attributes immediately after.

2. **Versatile Presets & Selection**:
   - Update **Created**, **Modified**, or **Accessed** timestamps individually or simultaneously.
   - Presets:
     - *Set to Now (Current Date & Time)*
     - *Match Modified to Created*
     - *Match Created to Modified*
     - *Offset +/- 1 Day*
     - *Custom Date & Time Picker*

3. **Sortable Treeview & Recursive Traversal**:
   - Pick individual/multiple files or entire folders with recursive subfolder inclusion.
   - Column sorting by clicking column headers (Name, Type, Created, Modified, Accessed).
   - Exception handling for locked files without halting the batch queue.

4. **Guarded System Clock Adjustment**:
   - Dedicated tab for adjusting the Windows operating system hardware/software clock via `kernel32.SetLocalTime`.
   - Requires explicit checkbox confirmation and double-confirmation dialog to protect SSL certificates and task schedulers.

---

## 📁 Project Structure

```
apps/date_changer/
├── main.py                 # CustomTkinter GUI with sortable Treeview
├── timestamp_manager.py    # Win32 SetFileTime, read-only bypass & SetLocalTime
├── config.json             # Presets & settings
├── requirements.txt        # Dependencies
├── build_exe.bat           # PyInstaller build batch script
└── README.md
```

---

## 📦 PyInstaller Standalone `.EXE` Build Command

```bash
cd apps/date_changer
pyinstaller --noconfirm --onefile --windowed --name "DateChangerUtility" --add-data "config.json;." --hidden-import "win32file" --hidden-import "win32con" --hidden-import "pywintypes" --hidden-import "customtkinter" main.py
```

Output: `dist\DateChangerUtility.exe`.
