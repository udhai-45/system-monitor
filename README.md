# System Health Monitor

A beginner Python project that checks the health of a computer and reports each
result as **OK**, **WARN** or **FAIL**. It uses only the Python standard library,
so there is nothing to install.

## Features

- Disk space check (free percentage on a chosen drive)
- Folder size check (total size of each watched folder)
- Large file check (finds the biggest file in each watched folder)
- Thresholds and folders are set in `config.json`, with no code changes needed
- Coloured output: green for OK, yellow for WARN, red for FAIL
- Saves every run to `history.json` (keeps only the last 50 runs)
- `--summary` option shows how many times each check has failed

## Project structure

```
System-Monitor/
├── checks.py      # Check base class + DiskSpaceCheck, FolderSizeCheck, LargeFileCheck
├── config.py      # loads settings from config.json
├── config.json    # thresholds and folders to watch
├── main.py        # builds the checks, runs them, prints results, saves history
└── monitor.py     # Week 1 version: a simple one-off health report
```

## How to run

Run the monitor:

```
python main.py
```

Show how many times each check has failed:

```
python main.py --summary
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
  "folders": ["C:/Users/udhay/Downloads"]
}
```

| Setting | Meaning |
|---|---|
| `disk_path` | Drive to check for free space |
| `min_free_percent` | FAIL if free space drops below this |
| `max_folder_mb` | FAIL if a watched folder is bigger than this |
| `max_file_mb` | WARN if a file is bigger than this |
| `folders` | List of folders to watch |

## How it works

Every check is a class that inherits from `Check` and has a `run()` method.
Each `run()` returns a dictionary in the same shape:

```python
{"name": "Disk Space", "status": "WARN", "detail": "26.4% free on C:/"}
```

Because every check has the same shape, `main.py` loops over them without caring
which check it is. To add a new check, write one new class in `checks.py` and add
one line in `build_checks()`. The main loop never changes.

## Sample output

**Week 2: monitoring tool**

![Week 2 output](week2.png)

**Week 1: health report**

![Week 1 output](week1.png)

## Concepts practised

- `os`, `shutil`, `datetime`, `json` from the standard library
- Folder walking with `os.walk`
- Base classes, subclasses and method overriding
- Reading settings from a JSON config file
- Organising code into modules
- Thresholds that turn raw numbers into a status
- Saving and trimming a history file