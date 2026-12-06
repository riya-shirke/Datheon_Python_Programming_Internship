# organizer.py - Automated File Organizer & Cleanup Utility
# Sorts files in a folder into category subfolders based on file extension.

import os
import shutil
from pathlib import Path

# Step 1: Folder to organize (change this path if needed)
folder = Path("D:/test-file")

# Step 2: Extension mapping dictionary
extension_map = {
    ".pdf": "Documents", ".docx": "Documents", ".txt": "Documents",
    ".jpg": "Images", ".jpeg": "Images", ".png": "Images",
    ".mp4": "Videos", ".mkv": "Videos",
    ".zip": "Archives", ".rar": "Archives",
    ".py": "Code", ".java": "Code", ".cpp": "Code",
}

moved_count = 0
error_count = 0

# Step 3: Go through every file using os.scandir()
for entry in os.scandir(folder):
    # Skip folders and this script itself
    if not entry.is_file() or entry.name == "organizer.py":
        continue

    # Find the file extension and its category
    extension = Path(entry.name).suffix.lower()
    category = extension_map.get(extension, "Others")

    # Create the category folder if it doesn't exist
    destination_folder = folder / category
    destination_folder.mkdir(exist_ok=True)

    destination = destination_folder / entry.name

    # Handle naming collision: rename file if same name already exists
    count = 1
    while destination.exists():
        name = Path(entry.name).stem
        destination = destination_folder / f"{name}_{count}{extension}"
        count += 1

    # Step 4: Move the file using try-except
    try:
        shutil.move(entry.path, destination)
        print(f"Moved: {entry.name} -> {category}")
        moved_count += 1
    except PermissionError:
        print(f"Permission denied: {entry.name}")
        error_count += 1
    except FileExistsError:
        print(f"File already exists: {entry.name}")
        error_count += 1

# Step 5: Print execution summary
print("-" * 30)
print("EXECUTION SUMMARY")
print(f"Total files relocated: {moved_count}")
print(f"Errors: {error_count}")
print("-" * 30)