import os
import shutil
import time

import requests


class Check:
    def __init__(self, name):
        self.name = name

    def run(self):
        return {"name": self.name, "status": "OK", "detail": "Not implemented"}


class DiskSpaceCheck(Check):
    def __init__(self, path, min_free_percent):
        super().__init__("Disk Space")
        self.path = path
        self.min_free_percent = min_free_percent

    def run(self):
        total, used, free = shutil.disk_usage(self.path)
        free_percent = free / total * 100

        if free_percent < self.min_free_percent:
            status = "FAIL"
        elif free_percent < self.min_free_percent + 10:
            status = "WARN"
        else:
            status = "OK"

        return {
            "name": self.name,
            "status": status,
            "detail": f"{free_percent:.1f}% free on {self.path}",
        }


class FolderSizeCheck(Check):
    def __init__(self, path, max_folder_mb):
        super().__init__("Folder Size")
        self.path = path
        self.max_folder_mb = max_folder_mb

    def run(self):
        total_bytes = 0
        for root, dirs, files in os.walk(self.path):
            for name in files:
                try:
                    total_bytes += os.path.getsize(os.path.join(root, name))
                except OSError:
                    continue

        size_mb = total_bytes / (1024 * 1024)

        if size_mb > self.max_folder_mb:
            status = "FAIL"
        elif size_mb > self.max_folder_mb * 0.8:
            status = "WARN"
        else:
            status = "OK"

        return {
            "name": self.name,
            "status": status,
            "detail": f"{size_mb:.1f} MB in {self.path}",
        }


class LargeFileCheck(Check):
    def __init__(self, path, max_file_mb):
        super().__init__("Large File")
        self.path = path
        self.max_file_mb = max_file_mb

    def run(self):
        biggest_size = 0
        biggest_path = ""
        for root, dirs, files in os.walk(self.path):
            for name in files:
                full_path = os.path.join(root, name)
                try:
                    size = os.path.getsize(full_path)
                except OSError:
                    continue
                if size > biggest_size:
                    biggest_size = size
                    biggest_path = full_path

        size_mb = biggest_size / (1024 * 1024)

        if size_mb > self.max_file_mb:
            status = "WARN"
        else:
            status = "OK"

        return {
            "name": self.name,
            "status": status,
            "detail": f"Biggest: {size_mb:.1f} MB - {biggest_path}",
        }


class WebsiteCheck(Check):
    def __init__(self, url, timeout=5, slow_ms=1500, expected_text=None):
        super().__init__(f"Website [{url}]")
        self.url = url
        self.timeout = timeout
        self.slow_ms = slow_ms
        self.expected_text = expected_text  # stretch goal: word the page must contain

    def _result(self, status, detail, status_code=None, response_ms=None):
        return {
            "name": self.name,
            "status": status,
            "detail": detail,
            "url": self.url,
            "status_code": status_code,
            "response_ms": response_ms,
        }

    def run(self):
        start = time.perf_counter()
        try:
            response = requests.get(self.url, timeout=self.timeout)
        except requests.exceptions.Timeout:
            return self._result("FAIL", f"Timed out after {self.timeout} seconds")
        except requests.exceptions.ConnectionError:
            return self._result("FAIL", "Could not connect (no internet, or the site/domain does not exist)")
        except requests.exceptions.RequestException as e:
            return self._result("FAIL", f"Request failed: {type(e).__name__}")

        ms = round((time.perf_counter() - start) * 1000)
        code = response.status_code

        if not 200 <= code < 300:
            return self._result("FAIL", f"HTTP {code} {response.reason} in {ms} ms", code, ms)

        if self.expected_text and self.expected_text.lower() not in response.text.lower():
            return self._result("FAIL", f"HTTP {code} but expected text '{self.expected_text}' not found", code, ms)

        if ms > self.slow_ms:
            return self._result("WARN", f"HTTP {code} but slow: {ms} ms (limit {self.slow_ms} ms)", code, ms)

        return self._result("OK", f"HTTP {code} in {ms} ms", code, ms)