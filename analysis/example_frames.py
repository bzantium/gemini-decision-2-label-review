"""The post's example strip: four evenly spaced frames of one Human-1M segment, 225 px high.

    uv run python analysis/example_frames.py     # docs/figures/example-shirt.jpg

Needs the clip cut by `bench/h1m.py clips` (.cache/clips/h1m/17742690-e195-s51.mp4) and ffmpeg.
The frames are NVIDIA PhysicalAI-Human-1M-100K (CC BY 4.0), shown with attribution.
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEG = "17742690-e195-s51"  # the post's shirt segment, a true label scored 0.069 in E1
N, H = 4, 225


def main(seg=SEG):
    clip = os.path.join(ROOT, ".cache", "clips", "h1m", f"{seg}.mp4")
    if not os.path.exists(clip):
        sys.exit(f"missing {clip}: run `uv run python bench/h1m.py clips` first")
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", clip],
                               capture_output=True, text=True, check=True).stdout)
    out = os.path.join(ROOT, "docs", "figures", "example-shirt.jpg")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", clip, "-vf",
                    f"fps={N / max(dur, 0.1):.4f},scale=-2:{H},tile={N}x1", "-frames:v", "1", "-q:v", "3", out],
                   check=True)
    print(out)


if __name__ == "__main__":
    main(*sys.argv[1:])
