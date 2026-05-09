# 📁 File Organizer

Automatically sorts files in any folder into neat subfolders based on file extension.
Supports a **one-shot cleanup** mode and a **live watch** mode using `watchdog`.

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. One-time cleanup of Downloads
python organizer.py --run ~/Downloads

# 3. Live-monitor Downloads (keeps running until Ctrl+C)
python organizer.py --watch ~/Downloads

# 4. Organize first, then keep watching
python organizer.py ~/Downloads --run --watch

# 5. Run tests
python test_organizer.py
```

## Folder Structure Created

```
Downloads/
├── Images/        (.jpg .png .gif .svg …)
├── Videos/        (.mp4 .mkv .mov …)
├── Audio/         (.mp3 .wav .flac …)
├── Documents/     (.pdf .docx .xlsx .txt …)
├── Archives/      (.zip .rar .tar.gz …)
├── Code/          (.py .js .html .css …)
├── Executables/   (.exe .dmg .deb …)
├── Fonts/         (.ttf .otf .woff …)
├── 3D/            (.obj .fbx .stl …)
└── Misc/          (anything else)
```

## Customizing Categories

Open `organizer.py` and edit the `EXTENSION_MAP` dictionary:

```python
EXTENSION_MAP = {
    "Images": [".jpg", ".jpeg", ".png", ...],
    "MyNewCategory": [".abc", ".xyz"],   # ← add your own!
    ...
}
```

## How It Works

1. **`EXTENSION_MAP`** — defines which extensions belong in which folder.
2. **`get_destination()`** — looks up an extension and returns the target subfolder path.
3. **`move_file()`** — moves the file; renames it if a duplicate already exists.
4. **`organize_existing()`** — loops over every file in the folder and calls `move_file()`.
5. **`NewFileHandler`** — a `watchdog` event handler that fires `move_file()` whenever a new file appears.
6. **`Observer`** — the watchdog thread that monitors the OS-level file system events.

## Logging

Every move is printed to the terminal **and** saved to `organizer.log` in your working directory.