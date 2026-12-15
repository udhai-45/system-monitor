import os
import shutil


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


if __name__ == "__main__":
    folder = "C:\\Users\\udhay\\Downloads"
    print(DiskSpaceCheck("C:\\", 20).run())
    print(FolderSizeCheck(folder, 500).run())
    print(FolderSizeCheck(folder, 1).run())
    print(LargeFileCheck(folder, 200).run())