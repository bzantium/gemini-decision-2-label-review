"""E0 corruption audit sheets: for the first 20 main segments, a frame strip of the clip with the
true label and the four corrupted labels under it. The agent judges each corruption from the strip
(valid = the corrupted label is wrong for the clip; invalid = it is still true; unclear) and writes
data/h1m/e0_audit.jsonl. Sheets go to .cache/e0/ (frames are not redistributed).

    python bench/e0_sheets.py [N]
"""
import sys
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import h1m  # noqa: E402

N = int(sys.argv[1]) if len(sys.argv) > 1 else 20
out = h1m.ROOT / ".cache/e0"
out.mkdir(parents=True, exist_ok=True)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
except OSError:
    font = ImageFont.load_default()
for k, s in enumerate(h1m.load("main")[:N]):
    im = Image.open(h1m.strip(s, n=8, cols=4, h=300))
    lines = [f"{k:02d} {s['seg_id']} ({s['duration']:.1f} s)"]
    for v in h1m.VARIANTS:
        lines += textwrap.wrap(f"{v.upper():7s} {s['variants'][v]}", 100)
    H = im.height + 26 * len(lines) + 10
    sheet = Image.new("RGB", (im.width, H), "white")
    sheet.paste(im, (0, 0))
    d = ImageDraw.Draw(sheet)
    for i, l in enumerate(lines):
        d.text((8, im.height + 5 + 26 * i), l, fill="black", font=font)
    sheet.save(out / f"{k:02d}.jpg", quality=85)
print("sheets in", out)
