# System Health Monitor

A beginner Python script that prints a quick health report of your computer
and saves a summary to a log file. It uses only the standard library.

## Features
- Disk usage (total, used, free)
- Folder size and the 5 largest files
- Count of files by extension
- Appends a one-line summary to `health_log.txt` on every run
- Friendly message if the folder doesn't exist

## How to run
```
python monitor.py
```
Enter a folder path, or press Enter to scan the current folder.

## Concepts practised
`os`, `shutil`, `datetime`, `os.walk`, functions, file handling, try/except

## Sample output
![alt text](<Screenshot 2026-12-06 122822.png>)