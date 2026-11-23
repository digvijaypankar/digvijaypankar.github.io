"""
Date Changer Utility - Timestamp Manager Engine
Native Windows FileTime Modification (Created, Modified, Accessed) & Guarded System Clock
Author: Digvijay Satappa Pankar
"""

import os
import sys
import ctypes
from ctypes import wintypes
from datetime import datetime, timezone
from pathlib import Path

# Windows API Constants
GENERIC_READ = 0x80000000
GENERIC_WRITE = 0x40000000
FILE_WRITE_ATTRIBUTES = 0x0100
FILE_SHARE_READ = 0x00000001
FILE_SHARE_WRITE = 0x00000002
FILE_SHARE_DELETE = 0x00000004
OPEN_EXISTING = 3
FILE_FLAG_BACKUP_SEMANTICS = 0x02000000  # Crucial: allows opening directories as well as files

class FILETIME(ctypes.Structure):
    _fields_ = [
        ("dwLowDateTime", wintypes.DWORD),
        ("dwHighDateTime", wintypes.DWORD)
    ]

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

def datetime_to_filetime(dt: datetime) -> FILETIME:
    """
    Converts a Python datetime object to a Windows FILETIME structure.
    FILETIME counts 100-nanosecond intervals since January 1, 1601 UTC.
    """
    # Convert to UTC timestamp
    if dt.tzinfo is None:
        # Local time to UTC
        ts = dt.timestamp()
    else:
        ts = dt.astimezone(timezone.utc).timestamp()

    # Intervals between 1601-01-01 and 1970-01-01 is 11644473600 seconds
    intervals = int((ts + 11644473600.0) * 10000000)
    low = intervals & 0xFFFFFFFF
    high = (intervals >> 32) & 0xFFFFFFFF
    return FILETIME(low, high)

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
    using Windows kernel32.SetFileTime.
    """
    if not os.path.exists(path):
        return False

    kernel32 = ctypes.windll.kernel32

    # Open handle with FILE_WRITE_ATTRIBUTES and FILE_FLAG_BACKUP_SEMANTICS
    hFile = kernel32.CreateFileW(
        path,
        FILE_WRITE_ATTRIBUTES,
        FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE,
        None,
        OPEN_EXISTING,
        FILE_FLAG_BACKUP_SEMANTICS,
        None
    )

    if hFile == -1 or hFile == wintypes.HANDLE(-1).value:
        # Fallback to os.utime if kernel32 handle fails (only updates accessed & modified)
        try:
            cur = get_file_timestamps(path)
            new_atime = accessed_dt.timestamp() if accessed_dt else cur["accessed"].timestamp()
            new_mtime = modified_dt.timestamp() if modified_dt else cur["modified"].timestamp()
            os.utime(path, (new_atime, new_mtime))
            return True
        except Exception:
            return False

    try:
        lpCreation = ctypes.byref(datetime_to_filetime(created_dt)) if created_dt else None
        lpAccess = ctypes.byref(datetime_to_filetime(accessed_dt)) if accessed_dt else None
        lpWrite = ctypes.byref(datetime_to_filetime(modified_dt)) if modified_dt else None

        success = kernel32.SetFileTime(hFile, lpCreation, lpAccess, lpWrite)
        kernel32.CloseHandle(hFile)
        return bool(success)
    except Exception:
        kernel32.CloseHandle(hFile)
        return False

def set_windows_system_clock(target_dt: datetime) -> tuple:
    """
    GUARDED FUNCTION:
    Modifies the operating system local date and time.
    Requires Administrator privileges.
    Returns: (success: bool, message: str)
    """
    try:
        is_admin = ctypes.windll.shell32.IsUserAnAdmin() != 0
        if not is_admin:
            return False, "Administrator privileges required to change Windows system time."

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
            return True, f"System time successfully adjusted to {target_dt.strftime('%Y-%m-%d %H:%M:%S')}."
        else:
            err = ctypes.GetLastError()
            return False, f"Failed to set system time (Windows Error Code: {err})."
    except Exception as e:
        return False, f"Exception modifying system time: {str(e)}"
