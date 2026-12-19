import csv
import json
import os
import sys
from datetime import datetime

from checks import DiskSpaceCheck, FolderSizeCheck, LargeFileCheck, WebsiteCheck
from config import load_config

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
HISTORY_FILE = os.path.join(BASE_DIR, "history.json")
UPTIME_FILE = os.path.join(BASE_DIR, "uptime.csv")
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

    timeout = config.get("timeout_seconds", 5)
    slow_ms = config.get("slow_ms", 1500)
    for site in config.get("sites", []):
        if isinstance(site, dict):  # optional: {"url": "...", "expected_text": "..."}
            checks.append(WebsiteCheck(site["url"], timeout, slow_ms, site.get("expected_text")))
        else:
            checks.append(WebsiteCheck(site, timeout, slow_ms))

    return checks


def print_result(result):
    color = COLORS.get(result["status"], "")
    print(f"{color}[{result['status']:<4}]{RESET} {result['name']}: {result['detail']}")


# ---------- history.json (last 50 runs) ----------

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
    history = history[-MAX_HISTORY:]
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


# ---------- uptime.csv ----------

def save_uptime(results):
    """Append one row per website result to uptime.csv."""
    rows = [r for r in results if "url" in r]
    if not rows:
        return

    new_file = not os.path.exists(UPTIME_FILE)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(UPTIME_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if new_file:
            writer.writerow(["time", "url", "status_code", "response_ms", "status"])
        for r in rows:
            writer.writerow([
                now,
                r["url"],
                r["status_code"] if r["status_code"] is not None else "",
                r["response_ms"] if r["response_ms"] is not None else "",
                r["status"],
            ])


def print_report():
    """Uptime % and average response time per site, read from uptime.csv."""
    if not os.path.exists(UPTIME_FILE):
        print("No uptime.csv yet. Run the monitor first.")
        return

    stats = {}
    with open(UPTIME_FILE, "r", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            site = stats.setdefault(row["url"], {"total": 0, "up": 0, "times": []})
            site["total"] += 1
            if row["status"] != "FAIL":  # OK and WARN both mean the site responded properly
                site["up"] += 1
            if row["response_ms"]:
                site["times"].append(float(row["response_ms"]))

    print("\nUptime report\n")
    print(f"{'Site':<48} {'Checks':>6} {'Uptime':>8} {'Avg ms':>8}")
    print("-" * 73)
    for url, s in stats.items():
        uptime = s["up"] / s["total"] * 100
        avg = f"{sum(s['times']) / len(s['times']):.0f}" if s["times"] else "-"
        color = COLORS["OK"] if uptime == 100 else COLORS["FAIL"] if uptime < 50 else COLORS["WARN"]
        print(f"{url:<48} {s['total']:>6} {color}{uptime:>7.1f}%{RESET} {avg:>8}")


def main():
    os.system("")  # makes ANSI colours work in the Windows terminal

    if "--summary" in sys.argv:
        print_summary()
        return
    if "--report" in sys.argv:
        print_report()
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
    save_uptime(results)


if __name__ == "__main__":
    main()