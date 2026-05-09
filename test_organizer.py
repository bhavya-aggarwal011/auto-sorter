"""
test_organizer.py — Creates dummy test files and verifies the organizer works.
Run: python test_organizer.py
"""

import os
import time
import shutil
import logging
from pathlib import Path
from organizer import organize_existing, EXT_TO_FOLDER, EXTENSION_MAP

log = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s", datefmt="%H:%M:%S")

# ── Test cases: (filename, expected_folder) ──────────────────────────────────
TEST_FILES = [
    ("photo.jpg",          "Images"),
    ("clip.mp4",           "Videos"),
    ("song.mp3",           "Audio"),
    ("report.pdf",         "Documents"),
    ("backup.zip",         "Archives"),
    ("script.py",          "Code"),
    ("installer.exe",      "Executables"),
    ("model.obj",          "3D"),
    ("font.ttf",           "Fonts"),
    ("random.xyz",         "Misc"),     # unknown extension → Misc
    ("duplicate.jpg",      "Images"),   # same name as photo.jpg → renamed
]


def run_tests():
    test_dir = Path.home() / "AppData" / "Local" / "Temp" / "organizer_test"

    # Clean slate
    if test_dir.exists():
        shutil.rmtree(test_dir)
    test_dir.mkdir(parents=True)

    # Create dummy files (zero-byte is fine for testing)
    for fname, _ in TEST_FILES:
        (test_dir / fname).touch()

    log.info(f"Created {len(TEST_FILES)} test files in {test_dir}")
    log.info("─" * 50)

    # Run the organizer
    organize_existing(test_dir)

    log.info("─" * 50)

    # Verify results
    passed = failed = 0
    for fname, expected_folder in TEST_FILES:
        dest = test_dir / expected_folder
        # File might have been renamed (duplicate) — check prefix
        stem   = Path(fname).stem
        suffix = Path(fname).suffix
        matches = list(dest.glob(f"{stem}*{suffix}")) if dest.exists() else []
        if matches:
            log.info(f"  ✓  {fname:30s} → {expected_folder}/")
            passed += 1
        else:
            log.error(f"  ✗  {fname:30s} → expected {expected_folder}/ but not found!")
            failed += 1

    log.info("─" * 50)
    log.info(f"Results: {passed} passed, {failed} failed")

    # Cleanup
    shutil.rmtree(test_dir)
    return failed == 0


if __name__ == "__main__":
    ok = run_tests()
    exit(0 if ok else 1)