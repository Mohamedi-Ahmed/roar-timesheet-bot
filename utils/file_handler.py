from pathlib import Path
from datetime import datetime
import shutil
import os

def find_latest_files(download_path, extension='.xlsx', count=2):
    files = sorted(
        Path(download_path).glob(f"*{extension}"),
        key=lambda f: f.stat().st_mtime,
        reverse=True
    )
    return files[:count]

def move_files_to_data(files, target_folder):
    os.makedirs(target_folder, exist_ok=True)
    moved_paths = []
    for f in files:
        new_name = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{f.name}"
        destination = Path(target_folder) / new_name
        shutil.move(str(f), str(destination))
        moved_paths.append(destination)
    return moved_paths
