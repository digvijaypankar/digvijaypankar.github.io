"""
Date Changer Utility - Win32 Timestamp Manager Engine
Accurate Modification of Created, Modified, and Accessed Timestamps using pywin32
Includes Temporary Read-Only Attribute Bypass & Guarded System Clock Adjustment
Author: Digvijay Satappa Pankar
"""

import os
import sys
import ctypes
from ctypes import wintypes
from datetime import datetime, timezone
from pathlib import Path

# Native pywin32 API
try:
    import win32file
    import win32con
    import pywintypes
    PYWIN32_AVAILABLE = True
except ImportError:
    PYWIN32_AVAILABLE = False

class SYSTEMTIME(ctypes.Structure):
    _fields_ = [
        ("wYear", wintypes.WORD),
        ("wMonth", wintypes.WORD),
        ("wDayOfWeek", wintypes.WORD),
        ("wDay", wintypes.WORD),
        ("wHour", wintypes.WORD),
        ("wMinute", wintypes.WORD),
        ("wSecond", wintypes.WORD),
        ("wMilliseconds", wintypes.WORD),
    ]

def datetime_to_pywintime(dt: datetime):
    """Converts a Python datetime to a pywintypes.Time object."""
    if dt is None:
        return None
    # Ensure datetime is timestamp-capable
    ts = dt.timestamp()
    return pywintypes.Time(int(ts))

def get_file_timestamps(path: str) -> dict:
    """
    Retrieves formatted Created, Modified, and Accessed timestamps for a path.
    """
    try:
        stat = os.stat(path)
        ctime = datetime.fromtimestamp(stat.st_ctime)
        mtime = datetime.fromtimestamp(stat.st_mtime)
        atime = datetime.fromtimestamp(stat.st_atime)
        return {
            "created": ctime,
            "modified": mtime,
            "accessed": atime,
            "created_str": ctime.strftime("%Y-%m-%d %H:%M:%S"),
            "modified_str": mtime.strftime("%Y-%m-%d %H:%M:%S"),
            "accessed_str": atime.strftime("%Y-%m-%d %H:%M:%S"),
            "is_dir": os.path.isdir(path),
            "size_bytes": stat.st_size if not os.path.isdir(path) else 0
        }
    except Exception as e:
        return {
            "error": str(e),
            "created_str": "Error",
            "modified_str": "Error",
            "accessed_str": "Error",
            "is_dir": False
        }

def set_file_timestamps(path: str, created_dt: datetime = None, modified_dt: datetime = None, accessed_dt: datetime = None) -> bool:
    """
    Modifies Created, Modified, and Accessed timestamps for a file or directory
    using win32file.CreateFile and win32file.SetFileTime.
    Temporarily bypasses and restores the read-only file attribute if set.
    """
    if not os.path.exists(path):
        return False

    orig_attrs = None
    cleared_readonly = False

    # Check and temporarily remove read-only attribute if present
    if PYWIN32_AVAILABLE:
        try:
            orig_attrs = win32file.GetFileAttributesW(path)
            if orig_attrs & win32con.FILE_ATTRIBUTE_READONLY:
                win32file.SetFileAttributesW(path, orig_attrs & ~win32con.FILE_ATTRIBUTE_READONLY)
                cleared_readonly = True
        except Exception:
            pass

    success = False

    if PYWIN32_AVAILABLE:
        try:
            # Open handle with FILE_WRITE_ATTRIBUTES and FILE_FLAG_BACKUP_SEMANTICS (works on directories)
            handle = win32file.CreateFile(
                path,
                win32con.FILE_WRITE_ATTRIBUTES,
                win32con.FILE_SHARE_READ | win32con.FILE_SHARE_WRITE | win32con.FILE_SHARE_DELETE,
                None,
                win32con.OPEN_EXISTING,
                win32con.FILE_FLAG_BACKUP_SEMANTICS,
                None
            )

            c_time = datetime_to_pywintime(created_dt)
            a_time = datetime_to_pywintime(accessed_dt)
            m_time = datetime_to_pywintime(modified_dt)

            win32file.SetFileTime(handle, c_time, a_time, m_time)
            handle.Close()
            success = True
        except Exception:
            success = False

    # Fallback to os.utime if pywin32 failed or not present
    if not success:
        try:
            cur = get_file_timestamps(path)
            new_atime = accessed_dt.timestamp() if accessed_dt else cur["accessed"].timestamp()
            new_mtime = modified_dt.timestamp() if modified_dt else cur["modified"].timestamp()
            os.utime(path, (new_atime, new_mtime))
            success = True
        except Exception:
            success = False

    # Restore original read-only attribute if cleared
    if cleared_readonly and orig_attrs is not None and PYWIN32_AVAILABLE:
        try:
            win32file.SetFileAttributesW(path, orig_attrs)
        except Exception:
            pass

    return success

def set_windows_system_clock(target_dt: datetime) -> tuple:
    """
    GUARDED FUNCTION:
    Modifies the operating system local date and time via kernel32.SetLocalTime.
    Requires Administrator privileges.
    Returns: (success: bool, message: str)
    """
    try:
        is_admin = ctypes.windll.shell32.IsUserAnAdmin() != 0
        if not is_admin:
            return False, "Administrator elevation required to modify Windows system time."

        st = SYSTEMTIME()
        st.wYear = target_dt.year
        st.wMonth = target_dt.month
        st.wDay = target_dt.day
        st.wHour = target_dt.hour
        st.wMinute = target_dt.minute
        st.wSecond = target_dt.second
        st.wMilliseconds = 0
        st.wDayOfWeek = (target_dt.weekday() + 1) % 7

        success = ctypes.windll.kernel32.SetLocalTime(ctypes.byref(st))
        if success:
            return True, f"System clock successfully set to: {target_dt.strftime('%Y-%m-%d %H:%M:%S')}."
        else:
            err = ctypes.GetLastError()
            return False, f"Failed to adjust system clock (Windows Error Code: {err})."
    except Exception as e:
        return False, f"Exception modifying system clock: {str(e)}"
