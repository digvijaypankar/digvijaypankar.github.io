"""
AutoBackup Copier - Delta Backup Engine
High-Performance Delta Synchronization with Locked-File Handling
Author: Digvijay Satappa Pankar
"""

import os
import shutil
import time
from pathlib import Path
from datetime import datetime

class DeltaBackupEngine:
    def __init__(self, config: dict, log_callback=None, progress_callback=None):
        self.config = config
        self.log_callback = log_callback or (lambda msg: None)
        self.progress_callback = progress_callback or (lambda cur, tot: None)
        self.is_running = False

    def should_skip_dir(self, dir_name: str) -> bool:
        excluded_dirs = self.config.get("excluded_directories", [".git", "node_modules", "temp", "tmp"])
        return dir_name.lower() in [d.lower() for d in excluded_dirs]

    def should_skip_file(self, filename: str) -> bool:
        ext = os.path.splitext(filename)[1].lower()
        inc = self.config.get("included_extensions", [])
        exc = self.config.get("excluded_extensions", [])

        if inc and ext not in [e.lower() for e in inc]:
            return True
        if exc and ext in [e.lower() for e in exc]:
            return True
        return False

    def safe_copy_file(self, src_path: str, dst_path: str, max_retries: int = 3, retry_delay: float = 2.0) -> bool:
        """
        Copies file preserving metadata with retry logic for locked or busy files.
        """
        os.makedirs(os.path.dirname(dst_path), exist_ok=True)

        for attempt in range(1, max_retries + 1):
            try:
                shutil.copy2(src_path, dst_path)
                return True
            except (PermissionError, OSError) as e:
                if attempt < max_retries:
                    time.sleep(retry_delay)
                else:
                    self.log_callback(f"[LOCKED/SKIP] {os.path.basename(src_path)}: {str(e)}")
                    return False
            except Exception as e:
                self.log_callback(f"[ERROR] Copy failed for {os.path.basename(src_path)}: {str(e)}")
                return False
        return False

    def is_file_modified(self, src_stat, dst_path: str) -> bool:
        """
        Checks if destination file is missing, has different size,
        or source has a newer modification timestamp.
        """
        if not os.path.exists(dst_path):
            return True

        try:
            dst_stat = os.stat(dst_path)
            # Size difference indicates change
            if src_stat.st_size != dst_stat.st_size:
                return True
            # Modification time comparison (1 second resolution tolerance for FAT/NTFS variances)
            if (src_stat.st_mtime - dst_stat.st_mtime) > 1.0:
                return True
            return False
        except Exception:
            return True

    def execute_backup(self, source_dir: str, dest_dir: str) -> dict:
        """
        Executes a full delta backup run.
        """
        self.is_running = True
        stats = {
            "start_time": datetime.now().isoformat(),
            "total_scanned": 0,
            "copied_count": 0,
            "skipped_count": 0,
            "failed_count": 0,
            "bytes_transferred": 0,
            "mb_transferred": 0.0,
            "duration_seconds": 0.0
        }

        start_clock = time.time()
        self.log_callback(f"Starting Delta Backup: '{source_dir}' -> '{dest_dir}'")

        if not os.path.exists(source_dir):
            self.log_callback(f"[FATAL] Source directory does not exist: {source_dir}")
            self.is_running = False
            return stats

        os.makedirs(dest_dir, exist_ok=True)
        max_retries = self.config.get("retry_attempts_on_locked", 3)
        retry_delay = float(self.config.get("retry_delay_seconds", 2))

        # First pass: collect files to copy
        files_to_process = []
        for root, dirs, files in os.walk(source_dir):
            if not self.is_running:
                break

            # Filter directories in-place
            dirs[:] = [d for d in dirs if not self.should_skip_dir(d)]

            for file in files:
                if self.should_skip_file(file):
                    continue
                src_path = os.path.join(root, file)
                rel_path = os.path.relpath(src_path, source_dir)
                dst_path = os.path.join(dest_dir, rel_path)
                files_to_process.append((src_path, dst_path))

        total_files = len(files_to_process)
        stats["total_scanned"] = total_files

        for i, (src_path, dst_path) in enumerate(files_to_process):
            if not self.is_running:
                self.log_callback("Backup aborted by user.")
                break

            self.progress_callback(i + 1, total_files)

            try:
                src_stat = os.stat(src_path)
                if self.is_file_modified(src_stat, dst_path):
                    if self.safe_copy_file(src_path, dst_path, max_retries, retry_delay):
                        stats["copied_count"] += 1
                        stats["bytes_transferred"] += src_stat.st_size
                    else:
                        stats["failed_count"] += 1
                else:
                    stats["skipped_count"] += 1
            except Exception as e:
                self.log_callback(f"[SCAN ERROR] {src_path}: {str(e)}")
                stats["failed_count"] += 1

        stats["duration_seconds"] = round(time.time() - start_clock, 2)
        stats["mb_transferred"] = round(stats["bytes_transferred"] / (1024 * 1024), 2)

        self.log_callback(
            f"Backup Finished in {stats['duration_seconds']}s! Copied: {stats['copied_count']} files "
            f"({stats['mb_transferred']} MB), Skipped (Unchanged): {stats['skipped_count']}, "
            f"Errors: {stats['failed_count']}."
        )

        self.is_running = False
        return stats

    def cancel(self):
        self.is_running = False
