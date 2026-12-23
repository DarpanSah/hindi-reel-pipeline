"""Render with several workers at once, join the parts, and add the audio if there is any.

Usage: python render_all.py <total_frames> <out.mp4> [audio.wav] [workers=3]
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main(total, final, audio=None, workers=3):
    total, workers = int(total), int(workers)
    out = os.path.join(HERE, "out")
    os.makedirs(out, exist_ok=True)
    step = -(-total // workers)
    jobs = []
    for start in range(0, total, step):
        part = os.path.join(out, f"part{len(jobs)}.mp4")
        cmd = ["node", os.path.join(HERE, "render.js"), str(start), str(min(total, start + step)), part]
        jobs.append((part, subprocess.Popen(cmd)))
    if any([p.wait() for _, p in jobs]):
        sys.exit("a render worker failed")
    listing = os.path.join(out, "parts.txt")
    with open(listing, "w", encoding="utf-8") as f:
        f.writelines(f"file '{os.path.basename(part)}'\n" for part, _ in jobs)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", listing]
    cmd += ["-i", audio, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k"] if audio else []
    subprocess.run(cmd + ["-c:v", "copy", "-movflags", "+faststart", final], check=True)
    print("done:", final)


if __name__ == "__main__":
    main(*sys.argv[1:5])
