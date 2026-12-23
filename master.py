"""Mix voice and music: clean the voice, duck the music under it, and master to -14 LUFS.

Usage: python master.py voice.wav music.wav out.wav
"""
import json
import re
import subprocess
import sys

VOICE = ("highpass=f=75,equalizer=f=300:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1:g=2.2,"
         "acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=3dB,aresample=48000,aformat=channel_layouts=stereo")
TARGET = -14.0


def ffmpeg(*args):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-y", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(r.stderr[-1500:])
    return r.stderr


def loudness(path):
    log = ffmpeg("-i", path, "-af", "loudnorm=print_format=json", "-f", "null", "-")
    return float(json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", log).group(0))["input_i"])


def main(voice, music, out):
    ffmpeg("-i", voice, "-i", music, "-filter_complex",
           f"[0]{VOICE},asplit=2[v][key];[1]aresample=48000,aformat=channel_layouts=stereo[m];"
           "[m][key]sidechaincompress=threshold=0.015:ratio=6:attack=40:release=450[bed];"
           "[v][bed]amix=inputs=2:normalize=0:duration=first[mix]",
           "-map", "[mix]", "-c:a", "pcm_f32le", "premix.wav")
    gain = TARGET - loudness("premix.wav")
    ffmpeg("-i", "premix.wav", "-af", f"volume={gain:.2f}dB,alimiter=limit=0.7:attack=2:release=60:level=disabled",
           "-c:a", "pcm_s24le", out)
    print(f"{out}: {loudness(out):.1f} LUFS")


if __name__ == "__main__":
    main(*sys.argv[1:4])
