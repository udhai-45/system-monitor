# System Health Monitor

A beginner Python project that checks the health of a computer **and websites**,
and reports each result as **OK**, **WARN** or **FAIL**. The system checks use only
the standard library. Website checks use the `requests` library.

## Features

- Disk space check (free percentage on a chosen drive)
- Folder size check (total size of each watched folder)
- Large file check (finds the biggest file in each watched folder)
- Website check: status code, response time and a clear reason when a site fails
- Handles timeouts, connection errors and other network problems without crashing
- Thresholds, folders and sites are set in `config.json`, with no code changes needed
- Coloured output: green for OK, yellow for WARN, red for FAIL
- Saves every run to `history.json` (keeps only the last 50 runs)
- Saves every website result to `uptime.csv`
- `--summary` shows how many times each check has failed
- `--report` shows uptime percentage and average response time per site

## Project structure

```
System-Monitor/
├── checks.py          # Check base class + all check classes
├── config.py          # loads settings from config.json
├── config.json        # thresholds, folders and sites to watch
├── main.py            # builds the checks, runs them, saves history and uptime
├── monitor.py         # Week 1 version: a simple one-off health report
└── requirements.txt   # third-party libraries (requests)
```

## Setup

```
pip install -r requirements.txt
```

## How to run

Run all checks (system and websites):

```
python main.py
```

Show how many times each check has failed:

```
python main.py --summary
```

Show uptime percentage and average response time for each site:

```
python main.py --report
```

Run the original Week 1 report:

```
python monitor.py
```

## Configuration

Edit `config.json` to change the settings:

```json
{
  "disk_path": "C:/",
  "min_free_percent": 20,
  "max_folder_mb": 500,
  "max_file_mb": 200,
  "folders": ["C:/Users/udhay/Downloads"],
  "timeout_seconds": 5,
  "slow_ms": 1500,
  "sites": [
    "https://example.com",
    "https://www.python.org",
    "https://this-site-does-not-exist-12345.com"
  ]
}
```

| Setting | Meaning |
|---|---|
| `disk_path` | Drive to check for free space |
| `min_free_percent` | FAIL if free space drops below this |
| `max_folder_mb` | FAIL if a watched folder is bigger than this |
| `max_file_mb` | WARN if a file is bigger than this |
| `folders` | List of folders to watch |
| `timeout_seconds` | Give up on a website after this many seconds |
| `slow_ms` | WARN if a website responds slower than this |
| `sites` | List of website URLs to check |

A site can also be written as `{"url": "https://www.python.org", "expected_text": "Python"}`.
The check then fails if the page loads but does not contain that word.

## How website checks work

| Result | When |
|---|---|
| OK | The site answers with a 2xx status code within the slow limit |
| WARN | The site works but responds slower than `slow_ms` |
| FAIL | Timeout, connection error, a non-2xx status code (like 404) or missing expected text |

Every website request uses a timeout, so the program never hangs. Each failure
shows a readable reason, and the program keeps running.

## How it works

Every check is a class that inherits from `Check` and has a `run()` method.
Each `run()` returns a dictionary with the same keys:

```python
{"name": "Disk Space", "status": "WARN", "detail": "26.4% free on C:/"}
```

Because every check has the same shape, `main.py` loops over them without caring
which check it is. To add a new check, write one new class in `checks.py` and add
one line in `build_checks()`. The main loop never changes.

## Sample output

**Week 3: website monitoring**

![Week 3 output](week3.png)

**Week 2: monitoring tool**

![Week 2 output](week2.png)

**Week 1: health report**

![Week 1 output](week1.png)

## Concepts practised

- `os`, `shutil`, `datetime`, `json`, `csv`, `time` from the standard library
- Folder walking with `os.walk`
- Base classes, subclasses and method overriding
- Reading settings from a JSON config file
- Organising code into modules
- Thresholds that turn raw numbers into a status
- HTTP GET requests with `requests`, status codes and response times
- Catching `Timeout`, `ConnectionError` and `RequestException` separately
- Saving results to CSV and reading them back to build a report