"""
Boost & RAM Free Software - Deep Disk Cleanup Engine
Safely scans and purges Windows temp files, prefetch, thumbnails, and crash dumps.
Author: Digvijay Satappa Pankar
"""

import os
import shutil
import glob
from pathlib import Path

def get_cleanup_targets(include_windows_update: bool = False) -> dict:
    """Returns a dictionary of target category names and their resolved paths."""
    targets = {}

    # User Temp
    user_temp = os.environ.get('TEMP') or os.environ.get('TMP')
    if user_temp and os.path.exists(user_temp):
        targets['User Temp (%TEMP%)'] = user_temp

    # Windows Temp
    win_temp = os.path.join(os.environ.get('SystemRoot', 'C:\\Windows'), 'Temp')
    if os.path.exists(win_temp):
        targets['Windows Temp'] = win_temp

    # Prefetch
    prefetch = os.path.join(os.environ.get('SystemRoot', 'C:\\Windows'), 'Prefetch')
    if os.path.exists(prefetch):
        targets['Windows Prefetch'] = prefetch

    # Crash Dumps
    local_app_data = os.environ.get('LOCALAPPDATA', '')
    if local_app_data:
        crash_dumps = os.path.join(local_app_data, 'CrashDumps')
        if os.path.exists(crash_dumps):
            targets['Crash Dumps'] = crash_dumps

        # Explorer Thumbnail Cache
        explorer_cache = os.path.join(local_app_data, 'Microsoft', 'Windows', 'Explorer')
        if os.path.exists(explorer_cache):
            targets['Thumbnail Cache'] = explorer_cache

    # Windows Update Download Cache (Optional)
    if include_windows_update:
        wu_cache = os.path.join(os.environ.get('SystemRoot', 'C:\\Windows'), 'SoftwareDistribution', 'Download')
        if os.path.exists(wu_cache):
            targets['Windows Update Cache'] = wu_cache

    return targets

def scan_target(path: str, is_thumbnail: bool = False) -> tuple:
    """
    Scans a folder and returns (total_size_bytes, file_count).
    """
    total_bytes = 0
    count = 0

    try:
        if is_thumbnail:
            # For thumbnails, target thumbcache_*.db or iconcache_*.db
            pattern = os.path.join(path, "thumbcache_*.db")
            for f in glob.glob(pattern):
                try:
                    total_bytes += os.path.getsize(f)
                    count += 1
                except (PermissionError, OSError):
                    pass
            return total_bytes, count

        for root, dirs, files in os.walk(path):
            for file in files:
                try:
                    fp = os.path.join(root, file)
                    total_bytes += os.path.getsize(fp)
                    count += 1
                except (PermissionError, OSError):
                    pass
    except Exception:
        pass

    return total_bytes, count

def scan_all(include_windows_update: bool = False) -> dict:
    """
    Scans all cleanup targets without deleting anything.
    Returns categorized size summary.
    """
    targets = get_cleanup_targets(include_windows_update)
    report = {}
    total_size = 0
    total_files = 0

    for name, path in targets.items():
        is_thumb = "Thumbnail" in name
        bytes_size, files_count = scan_target(path, is_thumb)
        report[name] = {
            "path": path,
            "bytes": bytes_size,
            "size_mb": round(bytes_size / (1024 * 1024), 2),
            "files": files_count
        }
        total_size += bytes_size
        total_files += files_count

    return {
        "categories": report,
        "total_bytes": total_size,
        "total_mb": round(total_size / (1024 * 1024), 2),
        "total_files": total_files
    }

def clean_target(path: str, is_thumbnail: bool = False) -> tuple:
    """
    Deletes files in path, safely catching PermissionError / OSError.
    Returns: (freed_bytes, deleted_count, skipped_count)
    """
    freed_bytes = 0
    deleted_count = 0
    skipped_count = 0

    try:
        if is_thumbnail:
            pattern = os.path.join(path, "thumbcache_*.db")
            for f in glob.glob(pattern):
                try:
                    sz = os.path.getsize(f)
                    os.remove(f)
                    freed_bytes += sz
                    deleted_count += 1
                except (PermissionError, OSError):
                    skipped_count += 1
            return freed_bytes, deleted_count, skipped_count

        # Normal directory cleanup
        for item in os.listdir(path):
            item_path = os.path.join(path, item)
            try:
                if os.path.isfile(item_path) or os.path.islink(item_path):
                    sz = os.path.getsize(item_path)
                    os.remove(item_path)
                    freed_bytes += sz
                    deleted_count += 1
                elif os.path.isdir(item_path):
                    # For directories, compute size then rmtree
                    dir_size = 0
                    for r, d, files in os.walk(item_path):
                        for f in files:
                            try:
                                dir_size += os.path.getsize(os.path.join(r, f))
                            except (PermissionError, OSError):
                                pass
                    shutil.rmtree(item_path, ignore_errors=True)
                    if not os.path.exists(item_path):
                        freed_bytes += dir_size
                        deleted_count += 1
                    else:
                        skipped_count += 1
            except (PermissionError, OSError):
                skipped_count += 1
            except Exception:
                skipped_count += 1
    except Exception:
        pass

    return freed_bytes, deleted_count, skipped_count

def deep_clean(config: dict = None) -> dict:
    """
    Performs full deep disk cleanup based on configuration flags.
    """
    include_wu = False
    if config and isinstance(config, dict):
        include_wu = config.get("clean_windows_update", False)

    targets = get_cleanup_targets(include_windows_update=include_wu)
    total_freed_bytes = 0
    total_deleted = 0
    total_skipped = 0
    category_results = {}

    for name, path in targets.items():
        is_thumb = "Thumbnail" in name
        freed, deleted, skipped = clean_target(path, is_thumb)
        total_freed_bytes += freed
        total_deleted += deleted
        total_skipped += skipped
        category_results[name] = {
            "path": path,
            "freed_mb": round(freed / (1024 * 1024), 2),
            "deleted_files": deleted,
            "skipped_files": skipped
        }

    c_usage = shutil.disk_usage("C:\\")

    return {
        "categories": category_results,
        "total_freed_mb": round(total_freed_bytes / (1024 * 1024), 2),
        "total_deleted_files": total_deleted,
        "total_skipped_files": total_skipped,
        "c_total_gb": round(c_usage.total / (1024**3), 2),
        "c_free_gb": round(c_usage.free / (1024**3), 2),
        "c_used_percent": round(((c_usage.total - c_usage.free) / c_usage.total) * 100, 1)
    }

if __name__ == "__main__":
    print("Testing Deep Cleanup Engine...")
    scan_res = scan_all()
    print(f"Scan complete: Found {scan_res['total_files']} files ({scan_res['total_mb']} MB reclaimable)")
