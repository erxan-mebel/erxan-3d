"""Reel 08: olive branch -> colour palette -> ERXAN MEBEL kitchen in the same colours.

Run from the repo root: python3 Монтаж/work/reel_08/build.py
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, "scripts")
from audio_fx import music, sfx  # noqa: E402

TOTAL = 13.0
TMP = Path("Монтаж/work/tmp_reel_08")
OUT = Path("Монтаж/Готовые/reel_08_зәйтүн_түсті_кухня.mp4")

TMP.mkdir(parents=True, exist_ok=True)
video = TMP / "video.mp4"
subprocess.run(["node", "Монтаж/work/reel_08/render.js", str(video), str(TOTAL), "30", "1"], check=True)
music(TOTAL, TMP / "music.wav")
events = ([(1.15 + i * 0.16, "pop") for i in range(5)] + [(3.0, "whoosh"), (5.6, "whoosh"), (7.9, "whoosh")]
          + [(9.4 + j * 0.1, "pop") for j in range(5)] + [(11.2, "whoosh")])
sfx(events, TOTAL, TMP / "sfx.wav")
fc = "[1:a]volume=0.75[m];[2:a]volume=0.55[f];[m][f]amix=inputs=2:normalize=0,alimiter=limit=0.9[a]"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(TMP / "music.wav"), "-i", str(TMP / "sfx.wav"),
                "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-t", str(TOTAL), "-c:v", "copy",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(OUT)], check=True)
print(OUT)
