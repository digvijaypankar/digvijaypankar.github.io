"""
Boost & RAM Free Software - Memory Cleaner Engine
Native Windows Working Set Trimming & Standby Cache Purge via ctypes
Author: Digvijay Satappa Pankar
"""

import os
import sys
import ctypes
from ctypes import wintypes
import psutil

# Windows Process Access Rights
PROCESS_QUERY_INFORMATION = 0x0400
PROCESS_SET_QUOTA = 0x0100
PROCESS_ALL_ACCESS = 0x1F0FFF

TOKEN_ADJUST_PRIVILEGES = 0x0020
TOKEN_QUERY = 0x0008
SE_PRIVILEGE_ENABLED = 0x00000002

# NtSetSystemInformation Constants
SystemMemoryListInformation = 80
MemoryPurgeStandbyList = 4
MemoryEmptyWorkingSets = 2

# Structure definitions for privileges
class LUID(ctypes.Structure):
    _fields_ = [
        ("LowPart", wintypes.DWORD),
        ("HighPart", wintypes.LONG),
    ]

class LUID_AND_ATTRIBUTES(ctypes.Structure):
    _fields_ = [
        ("Luid", LUID),
        ("Attributes", wintypes.DWORD),
    ]

class TOKEN_PRIVILEGES(ctypes.Structure):
    _fields_ = [
        ("PrivilegeCount", wintypes.DWORD),
        ("Privileges", LUID_AND_ATTRIBUTES * 2),
    ]

def is_admin() -> bool:
    """Check if current process has elevated Administrator privileges."""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except Exception:
        return False

def enable_privileges() -> bool:
    """
    Enable SeProfileSingleProcessPrivilege and SeIncreaseQuotaPrivilege
    required for NtSetSystemInformation standby list purge.
    """
    if not is_admin():
        return False

    try:
        advapi32 = ctypes.windll.advapi32
        kernel32 = ctypes.windll.kernel32

        GetCurrentProcess = kernel32.GetCurrentProcess
        OpenProcessToken = advapi32.OpenProcessToken
        LookupPrivilegeValueW = advapi32.LookupPrivilegeValueW
        AdjustTokenPrivileges = advapi32.AdjustTokenPrivileges

        hToken = wintypes.HANDLE()
        if not OpenProcessToken(GetCurrentProcess(), TOKEN_ADJUST_PRIVILEGES | TOKEN_QUERY, ctypes.byref(hToken)):
            return False

        privileges_to_enable = ["SeProfileSingleProcessPrivilege", "SeIncreaseQuotaPrivilege"]
        tp = TOKEN_PRIVILEGES()
        tp.PrivilegeCount = len(privileges_to_enable)

        for i, priv_name in enumerate(privileges_to_enable):
            luid = LUID()
            if LookupPrivilegeValueW(None, priv_name, ctypes.byref(luid)):
                tp.Privileges[i].Luid = luid
                tp.Privileges[i].Attributes = SE_PRIVILEGE_ENABLED

        AdjustTokenPrivileges(hToken, False, ctypes.byref(tp), 0, None, None)
        kernel32.CloseHandle(hToken)
        return True
    except Exception:
        return False

def purge_standby_list() -> bool:
    """
    Purge Standby RAM cache using NTDLL NtSetSystemInformation.
    Requires Administrator privileges.
    """
    if not is_admin():
        return False

    try:
        enable_privileges()
        ntdll = ctypes.windll.ntdll
        command = wintypes.DWORD(MemoryPurgeStandbyList)
        status = ntdll.NtSetSystemInformation(
            SystemMemoryListInformation,
            ctypes.byref(command),
            ctypes.sizeof(command)
        )
        return status == 0
    except Exception:
        return False

def trim_working_sets(whitelist: list = None) -> tuple:
    """
    Iterate all running user/system processes and call EmptyWorkingSet
    to reclaim inactive memory pages.
    Returns: (trimmed_count, failed_count)
    """
    if whitelist is None:
        whitelist = [
            "system", "registry", "smss.exe", "csrss.exe",
            "wininit.exe", "services.exe", "lsass.exe", "svchost.exe",
            "sqlservr.exe"
        ]
    lower_whitelist = [p.lower() for p in whitelist]

    trimmed_count = 0
    failed_count = 0

    kernel32 = ctypes.windll.kernel32
    psapi = ctypes.windll.psapi

    for proc in psutil.process_iter(['pid', 'name']):
        try:
            pname = (proc.info['name'] or '').lower()
            pid = proc.info['pid']

            # Skip PID 0, 4 and whitelisted critical system processes
            if pid <= 4 or pname in lower_whitelist:
                continue

            hProcess = kernel32.OpenProcess(
                PROCESS_QUERY_INFORMATION | PROCESS_SET_QUOTA,
                False,
                pid
            )
            if hProcess:
                success = False
                # Try psapi.EmptyWorkingSet
                try:
                    if psapi.EmptyWorkingSet(hProcess):
                        success = True
                except Exception:
                    pass

                # Fallback to SetProcessWorkingSetSize(-1, -1)
                if not success:
                    try:
                        if kernel32.SetProcessWorkingSetSize(hProcess, -1, -1):
                            success = True
                    except Exception:
                        pass

                kernel32.CloseHandle(hProcess)

                if success:
                    trimmed_count += 1
                else:
                    failed_count += 1
            else:
                failed_count += 1
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            failed_count += 1
        except Exception:
            failed_count += 1

    return trimmed_count, failed_count

def optimize_memory(whitelist: list = None) -> dict:
    """
    Master optimization routine:
    1. Records RAM before
    2. Performs Working Set Trimming
    3. Purges Standby List cache if running as Admin
    4. Records RAM after and returns complete statistics
    """
    vm_before = psutil.virtual_memory()
    used_before_mb = (vm_before.total - vm_before.available) / (1024 * 1024)
    percent_before = vm_before.percent

    # Step 1: Trim working sets
    trimmed, skipped = trim_working_sets(whitelist)

    # Step 2: Standby purge (Admin mode)
    admin_mode = is_admin()
    standby_purged = False
    if admin_mode:
        standby_purged = purge_standby_list()

    # Step 3: Record RAM after
    vm_after = psutil.virtual_memory()
    used_after_mb = (vm_after.total - vm_after.available) / (1024 * 1024)
    percent_after = vm_after.percent

    freed_mb = max(0.0, used_before_mb - used_after_mb)

    return {
        "admin_mode": admin_mode,
        "trimmed_processes": trimmed,
        "skipped_processes": skipped,
        "standby_purged": standby_purged,
        "used_before_mb": round(used_before_mb, 1),
        "used_after_mb": round(used_after_mb, 1),
        "freed_mb": round(freed_mb, 1),
        "percent_before": percent_before,
        "percent_after": percent_after,
        "total_ram_gb": round(vm_after.total / (1024**3), 2),
        "available_ram_gb": round(vm_after.available / (1024**3), 2)
    }

if __name__ == "__main__":
    print(f"Memory Cleaner Engine | Admin: {is_admin()}")
    res = optimize_memory()
    print(f"Optimization complete! Freed: {res['freed_mb']} MB (Before: {res['percent_before']}% -> After: {res['percent_after']}%)")
