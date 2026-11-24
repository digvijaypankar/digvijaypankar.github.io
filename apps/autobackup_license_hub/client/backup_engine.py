"""
AutoBackup Copier - Multi-Folder Delta Backup Engine
Automated 24-Hour Delta Synchronization, Locked-File Retries & SHA-256 Verification
Author: Digvijay Satappa Pankar
"""

import os
import time
import shutil
import hashlib
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from datetime import datetime

# Setup Rotating File Logger
LOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, "autobackup.log")

backup_logger = logging.getLogger("AutoBackupEngine")
backup_logger.setLevel(logging.INFO)
if not backup_logger.handlers:
    handler = RotatingFileHandler(LOG_FILE, maxBytes=5 * 1024 * 1024, backupCount=5, encoding="utf-8")
    formatter = logging.Formatter("[%(asctime)s] [%(levelname)s] %(message)s", datefmt="%Y-%m-%d %H:%M:%S")
    handler.setFormatter(formatter)
    backup_logger.addHandler(handler)

def compute_sha256(filepath: str, block_size: int = 65536) -> str:
    """Computes SHA-256 digest of a file for cryptographic integrity check."""
    hasher = hashlib.sha256()
    with open(filepath, 'rb') as f:
        for block in iter(lambda: f.read(block_size), b''):
            hasher.update(block)
    return hasher.hexdigest()

class DeltaBackupEngine:
    def __init__(self, config: dict, log_callback=None, progress_callback=None):
        self.config = config
        self.log_callback = log_callback or (lambda msg: None)
        self.progress_callback = progress_callback or (lambda cur, tot, pair_name: None)
        self.is_running = False

    def emit_log(self, message: str, level: str = "info"):
        if level == "warning":
            backup_logger.warning(message)
        elif level == "error":
            backup_logger.error(message)
        else:
            backup_logger.info(message)
        self.log_callback(message)

    def should_skip_dir(self, dir_name: str) -> bool:
        excluded_dirs = self.config.get("excluded_directories", [".git", "node_modules", "temp", "tmp", "$RECYCLE.BIN"])
        return dir_name.lower() in [d.lower() for d in excluded_dirs]

    def should_skip_file(self, filename: str) -> bool:
        ext = os.path.splitext(filename)[1].lower()
        inc = self.config.get("included_extensions", [])
        exc = self.config.get("excluded_extensions", [])

        if exc and ext in [e.lower() for e in exc]:
            return True
        if inc and ext not in [e.lower() for e in inc]:
            return True
        return False

    def safe_copy_file(self, src_path: str, dst_path: str, max_retries: int = 3, retry_delay: float = 2.0, verify_sha256: bool = False) -> bool:
        """
        Copies file preserving metadata with retry logic for temporarily locked files.
        Optionally verifies SHA-256 integrity after copy.
        """
        os.makedirs(os.path.dirname(dst_path), exist_ok=True)

        for attempt in range(1, max_retries + 1):
            try:
                shutil.copy2(src_path, dst_path)

                # Optional SHA-256 Integrity Verification
                if verify_sha256:
                    src_hash = compute_sha256(src_path)
                    dst_hash = compute_sha256(dst_path)
                    if src_hash != dst_hash:
                        raise OSError(f"SHA-256 mismatch ({src_hash[:8]} vs {dst_hash[:8]})")

                return True
            except (PermissionError, OSError) as e:
                if attempt < max_retries:
                    time.sleep(retry_delay)
                else:
                    self.emit_log(f"[LOCKED/SKIP] {os.path.basename(src_path)}: {str(e)}", level="warning")
                    return False
            except Exception as e:
                self.emit_log(f"[ERROR] Copy failed for {os.path.basename(src_path)}: {str(e)}", level="error")
                return False
        return False

    def is_file_modified(self, src_stat, dst_path: str) -> bool:
        """
        Compares modification timestamp and file size.
        """
        if not os.path.exists(dst_path):
            return True

        try:
            dst_stat = os.stat(dst_path)
            # Size difference indicates alteration
            if src_stat.st_size != dst_stat.st_size:
                return True
            # Modification time comparison (1.0s tolerance for FAT/NTFS variance)
            if (src_stat.st_mtime - dst_stat.st_mtime) > 1.0:
                return True
            return False
        except Exception:
            return True

    def sync_single_pair(self, pair_name: str, source_dir: str, dest_dir: str) -> dict:
        """
        Executes delta backup on a single source-to-destination directory pair.
        """
        stats = {
            "name": pair_name,
            "source": source_dir,
            "destination": dest_dir,
            "total_scanned": 0,
            "copied_count": 0,
            "skipped_count": 0,
            "failed_count": 0,
            "bytes_transferred": 0,
            "mb_transferred": 0.0
        }

        if not os.path.exists(source_dir):
            self.emit_log(f"[WARN] Source directory missing: {source_dir}", level="warning")
            return stats

        os.makedirs(dest_dir, exist_ok=True)
        max_retries = self.config.get("retry_attempts_on_locked", 3)
        retry_delay = float(self.config.get("retry_delay_seconds", 2))
        verify_sha = self.config.get("verify_sha256", False)

        files_to_sync = []
        for root, dirs, files in os.walk(source_dir):
            if not self.is_running:
                break
            dirs[:] = [d for d in dirs if not self.should_skip_dir(d)]

            for file in files:
                if self.should_skip_file(file):
                    continue
                src_path = os.path.join(root, file)
                rel_path = os.path.relpath(src_path, source_dir)
                dst_path = os.path.join(dest_dir, rel_path)
                files_to_sync.append((src_path, dst_path))

        stats["total_scanned"] = len(files_to_sync)

        for i, (src_path, dst_path) in enumerate(files_to_sync):
            if not self.is_running:
                break

            self.progress_callback(i + 1, stats["total_scanned"], pair_name)

            try:
                src_stat = os.stat(src_path)
                if self.is_file_modified(src_stat, dst_path):
                    if self.safe_copy_file(src_path, dst_path, max_retries, retry_delay, verify_sha):
                        stats["copied_count"] += 1
                        stats["bytes_transferred"] += src_stat.st_size
                    else:
                        stats["failed_count"] += 1
                else:
                    stats["skipped_count"] += 1
            except Exception as e:
                self.emit_log(f"[SCAN ERROR] {src_path}: {str(e)}", level="error")
                stats["failed_count"] += 1

        stats["mb_transferred"] = round(stats["bytes_transferred"] / (1024 * 1024), 2)
        return stats

    def execute_all_pairs(self) -> dict:
        """
        Executes backup across all configured source-destination folder pairs.
        """
        self.is_running = True
        overall_start = time.time()
        folder_pairs = self.config.get("folder_pairs", [])

        summary = {
            "timestamp": datetime.now().isoformat(),
            "pairs_executed": 0,
            "total_copied": 0,
            "total_skipped": 0,
            "total_failed": 0,
            "total_mb": 0.0,
            "duration_seconds": 0.0
        }

        self.emit_log(f"=== Starting Multi-Folder Delta Backup Run ({len(folder_pairs)} pairs) ===")

        for pair in folder_pairs:
            if not self.is_running:
                self.emit_log("Backup run aborted by user.", level="warning")
                break
            if not pair.get("enabled", True):
                continue

            p_name = pair.get("name", "Backup Pair")
            src = pair.get("source", "")
            dst = pair.get("destination", "")

            self.emit_log(f"Syncing [{p_name}]: '{src}' → '{dst}'")
            res = self.sync_single_pair(p_name, src, dst)

            summary["pairs_executed"] += 1
            summary["total_copied"] += res["copied_count"]
            summary["total_skipped"] += res["skipped_count"]
            summary["total_failed"] += res["failed_count"]
            summary["total_mb"] += res["mb_transferred"]

            self.emit_log(
                f"[{p_name}] Finished: Copied {res['copied_count']} files ({res['mb_transferred']} MB), "
                f"Skipped {res['skipped_count']}, Failed {res['failed_count']}."
            )

        summary["duration_seconds"] = round(time.time() - overall_start, 2)
        summary["total_mb"] = round(summary["total_mb"], 2)

        self.emit_log(
            f"=== Backup Finished in {summary['duration_seconds']}s! "
            f"Total Copied: {summary['total_copied']} files ({summary['total_mb']} MB), "
            f"Unchanged: {summary['total_skipped']}, Failed: {summary['total_failed']} ==="
        )

        self.is_running = False
        return summary

    def cancel(self):
        self.is_running = False
