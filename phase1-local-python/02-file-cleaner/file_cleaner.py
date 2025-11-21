#!/usr/bin/env python3
"""
File Cleaner - Automatically organizes files by extension
Demonstrates: File system operations, event watching, automation
"""

import os
import shutil
import time
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# Configuration
WATCH_FOLDER = os.path.expanduser("~/Downloads")  # Change to your folder
ORGANIZED_FOLDER = os.path.expanduser("~/Downloads/Organized")

# File type mappings
FILE_TYPES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp"],
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt"],
    "Spreadsheets": [".xlsx", ".xls", ".csv"],
    "Videos": [".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv"],
    "Audio": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a"],
    "Archives": [".zip", ".rar", ".7z", ".tar", ".gz"],
    "Code": [".py", ".js", ".html", ".css", ".java", ".cpp", ".c", ".go"],
    "Executables": [".exe", ".msi", ".dmg", ".app"],
}


class FileOrganizerHandler(FileSystemEventHandler):
    """Handle file system events."""

    def __init__(self):
        self.processed_files = set()  # Prevent infinite loops

    def on_created(self, event):
        """Called when a file is created."""
        if event.is_directory:
            return

        file_path = event.src_path

        # Prevent processing files in the organized folder
        if ORGANIZED_FOLDER in file_path:
            return

        # Prevent re-processing the same file
        if file_path in self.processed_files:
            return

        # Small delay to ensure file is fully written
        time.sleep(0.5)

        if os.path.exists(file_path):
            self.organize_file(file_path)

    def organize_file(self, file_path: str) -> None:
        """Move file to appropriate category folder."""
        try:
            # Add to processed set to prevent loops
            self.processed_files.add(file_path)

            file_name = os.path.basename(file_path)
            file_ext = Path(file_path).suffix.lower()

            # Find category for this file type
            category = self.get_category(file_ext)

            # Create category folder if it doesn't exist
            dest_folder = os.path.join(ORGANIZED_FOLDER, category)
            os.makedirs(dest_folder, exist_ok=True)

            # Handle duplicate filenames
            dest_path = os.path.join(dest_folder, file_name)
            dest_path = self.get_unique_path(dest_path)

            # Move the file
            shutil.move(file_path, dest_path)
            print(f"✓ Moved: {file_name} → {category}/")

        except Exception as e:
            print(f"✗ Error organizing {file_path}: {e}")

    def get_category(self, file_ext: str) -> str:
        """Determine category based on file extension."""
        for category, extensions in FILE_TYPES.items():
            if file_ext in extensions:
                return category
        return "Others"

    def get_unique_path(self, path: str) -> str:
        """Generate unique filename if file already exists."""
        if not os.path.exists(path):
            return path

        base_dir = os.path.dirname(path)
        file_name = os.path.basename(path)
        name, ext = os.path.splitext(file_name)

        counter = 1
        while True:
            new_name = f"{name}_{counter}{ext}"
            new_path = os.path.join(base_dir, new_name)
            if not os.path.exists(new_path):
                return new_path
            counter += 1


def organize_existing_files():
    """Organize all existing files in the watch folder."""
    print(f"Organizing existing files in {WATCH_FOLDER}...")

    handler = FileOrganizerHandler()

    for file_name in os.listdir(WATCH_FOLDER):
        file_path = os.path.join(WATCH_FOLDER, file_name)

        # Skip directories and already organized files
        if os.path.isdir(file_path):
            continue
        if ORGANIZED_FOLDER in file_path:
            continue

        handler.organize_file(file_path)

    print("✓ Existing files organized!")


def watch_folder():
    """Start watching the folder for new files."""
    print(f"\nWatching folder: {WATCH_FOLDER}")
    print("Press Ctrl+C to stop...\n")

    event_handler = FileOrganizerHandler()
    observer = Observer()
    observer.schedule(event_handler, WATCH_FOLDER, recursive=False)
    observer.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        print("\n✓ Stopped watching.")

    observer.join()


def main():
    """Main menu."""
    print("="*60)
    print("FILE CLEANER - Automatic File Organizer")
    print("="*60)
    print(f"Watch Folder: {WATCH_FOLDER}")
    print(f"Organized Folder: {ORGANIZED_FOLDER}")
    print("="*60)
    print("\n1. Organize Existing Files (one-time)")
    print("2. Start Watching Folder (continuous)")
    print("3. Exit")

    choice = input("\nChoose an option (1-3): ").strip()

    if choice == '1':
        organize_existing_files()
    elif choice == '2':
        organize_existing_files()  # First organize existing files
        watch_folder()  # Then start watching
    elif choice == '3':
        print("Goodbye!")
    else:
        print("✗ Invalid choice.")


if __name__ == "__main__":
    # Ensure folders exist
    os.makedirs(WATCH_FOLDER, exist_ok=True)
    os.makedirs(ORGANIZED_FOLDER, exist_ok=True)

    main()
