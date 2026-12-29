"""Rebuild the resume PDF whenever docs/resume.md is saved.

Run from the project folder with .venv active:  python tools/watch_resume.py
Press Ctrl+C to stop.
"""

import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "docs" / "resume.md"
BUILD = [sys.executable, str(ROOT / "tools" / "resume_pdf.py")]


def read_source():
    """Return when resume.md was saved and its text, or None during a save."""
    try:
        return (SOURCE.stat().st_mtime_ns, SOURCE.read_bytes())
    except OSError:
        return None


def main():
    lock = socket.socket()  # Only one watcher can hold this port
    try:
        lock.bind(("127.0.0.1", 8765))
    except OSError:
        sys.exit("The resume watcher is already running.")
    checked = seen = read_source()
    print("Watching docs/resume.md. Press Ctrl+C to stop.", flush=True)
    while True:
        time.sleep(1)
        now = read_source()
        # Wait until the file stays the same for a second, so a half-saved
        # file is never used. Every save counts, even if the text is the same.
        if now and now == seen and now != checked:
            checked = now
            if now[1]:  # Not empty
                print(f"{time.strftime('%H:%M:%S')} resume.md saved. Building the PDF...", flush=True)
                if subprocess.run(BUILD, cwd=ROOT).returncode != 0:
                    print("The PDF was not updated. Fix the problem above, then save resume.md again.", flush=True)
        seen = now


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Stopped.")
