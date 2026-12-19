#!/usr/bin/env python3
"""Records `bash mara/tools/test_all.sh` in a terminal and renders it to an MP4 (a screen recording of the sandbox test).

    python3 mara/tools/record_test_run.py [out.mp4]

Runs the test under `script` (util-linux) to capture the real output with its real timing, then draws each frame
of the terminal with Pillow and encodes with ffmpeg. This records the sandbox test, not the game running in Unreal.
"""
import os
import re
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FPS = 10
COLS, ROWS = 118, 40   # drawn width; the test runs with COLUMNS=110
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_SIZE = 16
BG, FG, DIM, GOOD, BAD, HEAD = (18, 18, 20), (220, 220, 215), (140, 140, 140), (110, 210, 120), (240, 90, 80), (120, 180, 255)
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\][^\x07]*\x07")


def record(tmp):
    log, timing = os.path.join(tmp, "out.log"), os.path.join(tmp, "timing.tm")
    cmd = "echo '$ bash mara/tools/test_all.sh'; bash mara/tools/test_all.sh"
    subprocess.run(["script", "-q", "--log-out", log, "--log-timing", timing, "-c", cmd], cwd=ROOT,
                   env={**os.environ, "COLUMNS": "110", "TERM": "dumb"}, check=False)
    data = open(log, "rb").read()
    # script's log starts with a "Script started" header line; timing chunks index into the bytes after it.
    body_start = data.index(b"\n") + 1
    chunks, t, pos = [], 0.0, body_start
    for line in open(timing):
        parts = line.split()
        if len(parts) == 2:  # classic format: delay bytes
            delay, n = float(parts[0]), int(parts[1])
        elif len(parts) >= 3 and parts[0] == "O":  # advanced format: O delay bytes
            delay, n = float(parts[1]), int(parts[2])
        else:
            continue
        t += delay
        chunks.append((t, data[pos:pos + n].decode("utf-8", "replace")))
        pos += n
    return chunks


def colour(line):
    if "ALL CHECKS PASSED" in line or line.strip() in ("ok",) or "0 mismatches" in line or " passed" in line \
            or line.strip().startswith("compiles:"):
        return GOOD
    if "FAIL" in line or "ERROR" in line or "mismatch" in line and "0 mismatches" not in line:
        return BAD
    if line.startswith("=="):
        return HEAD
    if line.startswith("$"):
        return HEAD
    return FG


def render(chunks, out, title):
    font = ImageFont.truetype(FONT_PATH, FONT_SIZE)
    cw = int(font.getlength("M"))
    ch = FONT_SIZE + 4
    w, h = (COLS * cw + 24) // 2 * 2, ((ROWS + 2) * ch + 24) // 2 * 2
    end_t = (chunks[-1][0] if chunks else 0) + 3.0  # hold the last frame
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", out],
                          stdin=subprocess.PIPE)
    lines, col, i = [""], 0, 0   # a tiny terminal: \r returns to column 0 (overwrites, doesn't erase), \n adds a line
    frame = 0
    while frame / FPS <= end_t:
        now = frame / FPS
        while i < len(chunks) and chunks[i][0] <= now:
            for c in ANSI.sub("", chunks[i][1]):
                if c == "\n":
                    lines.append("")
                    col = 0
                elif c == "\r":
                    col = 0
                elif c >= " ":
                    line = lines[-1].ljust(col)
                    lines[-1] = line[:col] + c + line[col + 1:]
                    col += 1
            i += 1
        img = Image.new("RGB", (w, h), BG)
        d = ImageDraw.Draw(img)
        d.text((12, 8), f"{title}   t = {now:5.1f} s", font=font, fill=DIM)
        d.line((12, 8 + ch, w - 12, 8 + ch), fill=DIM)
        for r, line in enumerate(lines[-ROWS:]):
            d.text((12, 12 + (r + 1) * ch), line[:COLS], font=font, fill=colour(line))
        ff.stdin.write(img.tobytes())
        frame += 1
    ff.stdin.close()
    ff.wait()
    return end_t


def main():
    out = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "docs/mara-reboot/media/test_run.mp4"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    with tempfile.TemporaryDirectory() as tmp:
        chunks = record(tmp)
        text = "".join(c for _, c in chunks)
        open(os.path.splitext(out)[0] + ".log", "w").write(ANSI.sub("", text).replace("\r", ""))
        secs = render(chunks, out, f"MARA sandbox test (not the game) - commit {commit}")
    print(f"wrote {out} ({secs:.0f} s); result: {'ALL CHECKS PASSED' if 'ALL CHECKS PASSED' in text else 'FAILED'}")


if __name__ == "__main__":
    main()
