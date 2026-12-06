Automated File Organizer & Cleanup Utility
Overview

organizer.py is a Python automation script that tidies a cluttered folder (such as Downloads). It checks each file's extension, creates category subfolders and moves the files into them.

Features
Sorts files into Documents, Images, Videos, Archives, Code and Others
Creates category folders automatically if they don't exist
Handles naming collisions by renaming duplicates (notes.pdf becomes notes_1.pdf) so nothing is overwritten
Handles PermissionError and FileExistsError using try-except, so one bad file doesn't stop the script
Prints each move and a final execution summary showing total files relocated and errors
Requirements
Python 3
Libraries used: os, shutil, pathlib (all built in, nothing to install)
How to Run
Save organizer.py on your computer.
Open organizer.py and set the folder to organize (line 10):
python
folder = Path.home() / "Downloads"

To test on a different folder, use folder = Path("C:/test_folder").

Open Command Prompt in the script's folder and run:
python organizer.py