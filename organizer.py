"""
File Organizer - Automatically sorts files into folders by extension.
Usage:
  python organizer.py --watch ~/Downloads        # live monitor mode
  python organizer.py --run   ~/Downloads        # one-time cleanup
"""

import os
import shutil
import time
import argparse
import logging
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# ─── CATEGORY MAP ────────────────────────────────────────────────────────────
# Edit this dict to add/change categories and their extensions.
EXTENSION_MAP = {
    "Images":     [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".tiff", ".ico"],
    "Videos":     [".mp4", ".mkv", ".mov", ".avi", ".wmv", ".flv", ".webm", ".m4v"],
    "Audio":      [".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma", ".m4a"],
    "Documents":  [".pdf", ".doc", ".docx", ".txt", ".odt", ".rtf", ".md", ".csv", ".xls", ".xlsx", ".ppt", ".pptx"],
    "Archives":   [".zip", ".tar", ".gz", ".rar", ".7z", ".bz2", ".xz"],
    "Code":       [".py", ".js", ".ts", ".html", ".css", ".java", ".cpp", ".c", ".cs", ".go", ".rb", ".php", ".rs", ".sh"],
    "Executables":[".exe", ".msi", ".dmg", ".pkg", ".deb", ".rpm", ".appimage"],
    "Fonts":      [".ttf", ".otf", ".woff", ".woff2"],
    "3D":         [".obj", ".fbx", ".stl", ".blend", ".dae"],
}

# Build a fast reverse-lookup: ".jpg" → "Images"
EXT_TO_FOLDER = {
    ext: folder
    for folder, exts in EXTENSION_MAP.items()
    for ext in exts
}

# ─── LOGGING ─────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.StreamHandler(),                         # print to terminal
        logging.FileHandler("organizer.log", mode="a"), # append to log file
    ],
)
log = logging.getLogger(__name__)


# ─── CORE LOGIC ──────────────────────────────────────────────────────────────
def get_destination(file_path: Path, watch_dir: Path) -> Path:
    """Return the target folder Path for a given file."""
    ext = file_path.suffix.lower()
    folder_name = EXT_TO_FOLDER.get(ext, "Misc")  # unknown → Misc
    return watch_dir / folder_name


def move_file(file_path: Path, watch_dir: Path) -> None:
    """Move a single file to the correct subfolder."""
    if not file_path.is_file():
        return                          # skip dirs, symlinks, etc.
    if file_path.parent != watch_dir:
        return                          # already inside a subfolder — skip

    dest_dir = get_destination(file_path, watch_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)

    dest_file = dest_dir / file_path.name

    # If a file with the same name already exists, append a counter
    counter = 1
    while dest_file.exists():
        stem   = file_path.stem
        suffix = file_path.suffix
        dest_file = dest_dir / f"{stem}_{counter}{suffix}"
        counter += 1

    shutil.move(str(file_path), str(dest_file))
    log.info(f"MOVED  {file_path.name}  →  {dest_dir.name}/")


def organize_existing(watch_dir: Path) -> None:
    """One-shot: organize every file currently in the directory."""
    files = [p for p in watch_dir.iterdir() if p.is_file()]
    if not files:
        log.info("No files to organize — folder is already clean!")
        return
    log.info(f"Organizing {len(files)} file(s) in {watch_dir} …")
    for f in files:
        move_file(f, watch_dir)
    log.info("Done ✓")


# ─── WATCHDOG HANDLER ────────────────────────────────────────────────────────
class NewFileHandler(FileSystemEventHandler):
    """Fires whenever a file is created or moved INTO the watched folder."""

    def __init__(self, watch_dir: Path):
        super().__init__()
        self.watch_dir = watch_dir

    def on_created(self, event):
        if not event.is_directory:
            # Small delay so the file finishes writing before we move it
            time.sleep(1)
            move_file(Path(event.src_path), self.watch_dir)

    def on_moved(self, event):
        """Handles files moved/renamed INTO the folder from elsewhere."""
        if not event.is_directory:
            time.sleep(0.5)
            move_file(Path(event.dest_path), self.watch_dir)


# ─── ENTRY POINT ─────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(
        description="Automatic file organizer",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python organizer.py --run   ~/Downloads          # one-time sort
  python organizer.py --watch ~/Downloads          # live monitor
  python organizer.py --watch /tmp/test --run      # sort first, then watch
        """,
    )
    parser.add_argument("folder", help="Folder to organize / watch")
    parser.add_argument("--run",   action="store_true", help="Organize existing files immediately")
    parser.add_argument("--watch", action="store_true", help="Keep watching for new files")
    args = parser.parse_args()

    watch_dir = Path(args.folder).expanduser().resolve()
    if not watch_dir.is_dir():
        log.error(f"'{watch_dir}' is not a valid directory.")
        return

    log.info(f"Target folder: {watch_dir}")

    if args.run:
        organize_existing(watch_dir)

    if args.watch:
        log.info("Watching for new files … (press Ctrl+C to stop)")
        handler  = NewFileHandler(watch_dir)
        observer = Observer()
        observer.schedule(handler, str(watch_dir), recursive=False)
        observer.start()
        try:
            while True:
                time.sleep(2)
        except KeyboardInterrupt:
            log.info("Stopping watcher …")
            observer.stop()
        observer.join()
        log.info("Watcher stopped. Goodbye!")

    if not args.run and not args.watch:
        # Default behaviour: just do a one-shot run
        organize_existing(watch_dir)


if __name__ == "__main__":
    main()