"""Render the full video and put it where GitHub Pages serves it (docs/)."""
import shutil
import subprocess
import sys
from pathlib import Path

root = Path(__file__).parent
subprocess.run([sys.executable, "-m", "manim", "-r", "1920,1080", "--fps", "30",
                "--disable_caching", "kerf.py", "Kerf"], cwd=root, check=True)
video = root / "media" / "videos" / "kerf" / "1080p30" / "Kerf.mp4"
shutil.copy2(video, root / "docs" / "kerf.mp4")
print("Done: open docs/video.html")
