import os
import shutil
from collections import Counter
from datetime import datetime

LOG_FILE = "health_log.txt"
GB = 1024 ** 3


def disk_usage(path):
    """Return (total, used, free) disk space in GB for the drive holding `path`."""
    total, used, free = shutil.disk_usage(path)
    return total / GB, used / GB, free / GB


def human_size(num_bytes):
    """Turn a number of bytes into a readable string, e.g. 5242880 -> '5.0 MB'."""
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def folder_size(path):
    """Add up the size in bytes of every file inside `path` (including subfolders)."""
    total = 0
    for root, _dirs, files in os.walk(path):
        for name in files:
            try:
                total += os.path.getsize(os.path.join(root, name))
            except (PermissionError, FileNotFoundError, OSError):
                continue  # skip files we cannot read
    return total


def largest_files(path, n=5):
    """Return the `n` biggest files as a list of (size, filepath), largest first."""
    sizes = []
    for root, _dirs, files in os.walk(path):
        for name in files:
            full_path = os.path.join(root, name)
            try:
                sizes.append((os.path.getsize(full_path), full_path))
            except (PermissionError, FileNotFoundError, OSError):
                continue
    sizes.sort(reverse=True)
    return sizes[:n]


def count_by_extension(path):
    """Stretch goal: count files by extension, e.g. {'.jpg': 40, '.pdf': 12}."""
    counts = Counter()
    for _root, _dirs, files in os.walk(path):
        for name in files:
            ext = os.path.splitext(name)[1].lower() or "(no extension)"
            counts[ext] += 1
    return counts


def write_log(timestamp, free_percent, size_bytes, path):
    """Append exactly one summary line to the log file (mode 'a' keeps old lines)."""
    line = (
        f"{timestamp:%Y-%m-%d %H:%M:%S} | free disk: {free_percent:.1f}% | "
        f"folder size: {human_size(size_bytes)} | {path}\n"
    )
    with open(LOG_FILE, "a", encoding="utf-8") as log:
        log.write(line)


def main():
    answer = input("Folder to scan (press Enter for the current folder): ").strip()
    path = answer if answer else os.getcwd()
    path = os.path.abspath(os.path.expanduser(path))

    if not os.path.isdir(path):
        print(f"Sorry, '{path}' is not a folder that exists. Please check the path and try again.")
        return

    now = datetime.now()
    total, used, free = disk_usage(path)
    free_percent = free / total * 100
    size = folder_size(path)

    print("\n" + "=" * 50)
    print("  SYSTEM HEALTH REPORT")
    print(f"  {now:%A, %d %B %Y  %H:%M:%S}")
    print("=" * 50)

    print("\nDisk space")
    print(f"  Total : {total:.1f} GB")
    print(f"  Used  : {used:.1f} GB")
    print(f"  Free  : {free:.1f} GB ({free_percent:.1f}%)")

    print(f"\nFolder scanned: {path}")
    print(f"  Total size: {human_size(size)}")

    print("\nTop 5 largest files")
    top = largest_files(path, 5)
    if top:
        for rank, (file_size, file_path) in enumerate(top, start=1):
            print(f"  {rank}. {human_size(file_size):>10}  {file_path}")
    else:
        print("  (no files found)")

    print("\nFiles by extension (top 5)")
    counts = count_by_extension(path)
    if counts:
        for ext, count in counts.most_common(5):
            print(f"  {ext:<15} {count}")
    else:
        print("  (no files found)")

    write_log(now, free_percent, size, path)
    print(f"\nSummary added to {LOG_FILE}")


if __name__ == "__main__":
    main()