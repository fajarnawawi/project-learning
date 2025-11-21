# Project 2: File Cleaner

## Overview
An automated file organizer that watches a folder and instantly moves files to categorized subfolders based on their extensions.

## What You'll Learn
- **OS Operations**: Working with files and directories using `os` and `shutil`
- **Event Handling**: Detecting file system changes with `watchdog`
- **Automation**: Building background processes that run continuously
- **Path Manipulation**: Using `pathlib` for cross-platform file paths

## The Hard Part
**Challenge**: Preventing infinite loops (the script detects its own file moves as "new files").

**Solution**:
1. We maintain a `processed_files` set to track already-handled files
2. We exclude the destination folder from monitoring
3. We add a small delay to ensure files are fully written before moving

## Setup

```bash
cd phase1-local-python/02-file-cleaner
pip install -r requirements.txt
```

### Configuration
Edit these lines in `file_cleaner.py`:
```python
WATCH_FOLDER = os.path.expanduser("~/Downloads")  # Your target folder
ORGANIZED_FOLDER = os.path.expanduser("~/Downloads/Organized")  # Destination
```

## Usage

### One-Time Cleanup
```bash
python file_cleaner.py
# Choose option 1
```

This organizes all existing files once.

### Continuous Monitoring
```bash
python file_cleaner.py
# Choose option 2
```

The script runs in the background, watching for new files. Press `Ctrl+C` to stop.

## How It Works

### File Type Categories
```python
"Images": [".jpg", ".png", ".gif", ...]
"Documents": [".pdf", ".doc", ".txt", ...]
"Videos": [".mp4", ".avi", ...]
# ... and more
```

Files are moved to `Organized/<Category>/filename.ext`

### Event Handler Flow
```
1. New file detected in Downloads/
2. Check: Is it already in Organized/? → Skip
3. Check: Already processed? → Skip
4. Determine category by extension
5. Create category folder if needed
6. Move file → Organized/<Category>/
```

### Handling Duplicates
If `report.pdf` already exists, the new file becomes `report_1.pdf`, `report_2.pdf`, etc.

## Challenges to Try

1. **Date-Based Organization**: Create folders like `2025-11-21/Images/`
2. **File Size Filtering**: Only move files larger than 1MB
3. **Undo Function**: Keep a log of moves and add a "restore" option
4. **Email Notifications**: Send an email summary of organized files daily
5. **Smart Categories**: Use file content (not just extension) to categorize

## Common Pitfalls

1. **Permission Errors**: Ensure the script has read/write access to the folder
2. **Watchdog Not Installed**: Run `pip install watchdog` first
3. **Files In Use**: Can't move files that are open in another program
4. **Case Sensitivity**: `.JPG` vs `.jpg` - we use `.lower()` to handle this

## Testing

Create test files:
```bash
touch ~/Downloads/test.jpg
touch ~/Downloads/report.pdf
touch ~/Downloads/song.mp3
```

Run the script and verify they move to:
- `Organized/Images/test.jpg`
- `Organized/Documents/report.pdf`
- `Organized/Audio/song.mp3`

## Safety Tips

1. **Test First**: Try on a test folder before using on important files
2. **Backup**: Keep backups of important files
3. **Review Mappings**: Ensure `FILE_TYPES` includes all extensions you use

## Next Steps

- Add a GUI to select folders
- Create a system service that runs on startup
- Add rules-based organization (e.g., "Move files with 'invoice' in name to Finance/")
