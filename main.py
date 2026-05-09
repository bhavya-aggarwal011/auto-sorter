from pathlib import Path
from organizer import organize_existing, NewFileHandler

from watchdog.observers import Observer
import time

# ── Change this to the folder you want to organize ──
# After (clean and generic)
WATCH_FOLDER = Path.home() / "Downloads" 
# Or use a test folder on your Desktop:


def main():
    print(f"📁 Target folder: {WATCH_FOLDER}")

    # First: clean up whatever is already there
    print("🧹 Running one-time cleanup...")
    organize_existing(WATCH_FOLDER)

    # Then: keep watching for new files
    print("👁️  Now watching for new files... (Press Ctrl+C to stop)")
    handler  = NewFileHandler(WATCH_FOLDER)
    observer = Observer()
    observer.schedule(handler, str(WATCH_FOLDER), recursive=False)
    observer.start()

    try:
        while True:
            time.sleep(2)
    except KeyboardInterrupt:
        print("\n⛔ Stopping watcher...")
        observer.stop()
    observer.join()
    print("✅ Done!")

if __name__ == "__main__":
    main()