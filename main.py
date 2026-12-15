import json
import os
import sys
from datetime import datetime

from checks import DiskSpaceCheck, FolderSizeCheck, LargeFileCheck
from config import load_config

HISTORY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "history.json")
MAX_HISTORY = 50

COLORS = {
    "OK": "\033[92m",    # green
    "WARN": "\033[93m",  # yellow
    "FAIL": "\033[91m",  # red
}
RESET = "\033[0m"


def build_checks(config):
    """Create the list of check objects from the settings in config.json."""
    checks = [DiskSpaceCheck(config["disk_path"], config["min_free_percent"])]

    for folder in config["folders"]:
        label = os.path.basename(os.path.normpath(folder)) or folder

        size_check = FolderSizeCheck(folder, config["max_folder_mb"])
        size_check.name = f"Folder Size [{label}]"
        checks.append(size_check)

        file_check = LargeFileCheck(folder, config["max_file_mb"])
        file_check.name = f"Large File [{label}]"
        checks.append(file_check)

    return checks


def print_result(result):
    color = COLORS.get(result["status"], "")
    print(f"{color}[{result['status']:<4}]{RESET} {result['name']}: {result['detail']}")


def load_history():
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_history(results):
    history = load_history()
    history.append({"time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "results": results})
    history = history[-MAX_HISTORY:]  # keep only the last 50 runs
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)


def print_summary():
    history = load_history()
    if not history:
        print("No history yet. Run the monitor first.")
        return

    fail_counts = {}
    for run in history:
        for result in run["results"]:
            fail_counts.setdefault(result["name"], 0)
            if result["status"] == "FAIL":
                fail_counts[result["name"]] += 1

    print(f"Summary of the last {len(history)} run(s):\n")
    for name, count in fail_counts.items():
        color = COLORS["FAIL"] if count else COLORS["OK"]
        print(f"  {color}{name}: failed {count} time(s){RESET}")


def main():
    os.system("")  # makes ANSI colours work in the Windows terminal

    if "--summary" in sys.argv:
        print_summary()
        return

    config = load_config()
    checks = build_checks(config)

    print(f"\nSystem Health Check - {datetime.now():%Y-%m-%d %H:%M:%S}\n")

    results = []
    for check in checks:
        result = check.run()
        print_result(result)
        results.append(result)

    save_history(results)


if __name__ == "__main__":
    main()