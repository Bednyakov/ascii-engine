"""Play a scene in the terminal, or export it as a PNG frame or an MP4 movie.

A scene is two callables:

    sample(n) -> light, glyph, tint   the character grid of frame n
    frame(n)  -> uint8 array          the finished picture of frame n

``light`` and ``glyph`` are grids of shape (rows, cols): cell brightness and
the ASCII code drawn in that cell. ``tint`` is either one colour for the whole
grid or a (rows, cols, 3) colour field. Hand both to main() and the module
turns into a renderer command line: --terminal plays the grid, --png writes one
frame, --mp4 writes the movie.
"""
import argparse
import shutil
import subprocess
import sys
import time
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

import study


def terminal(sample, indices, fps):
    """Play the character grid with truecolor escapes, fitted to the window."""
    cols, rows = shutil.get_terminal_size((90, 44))
    light, glyph, _ = sample(indices.start)
    height, width = light.shape
    scale = min(1., (cols-1)/width, (rows-1)/height)
    w, h = max(1, int(width*scale)), max(1, int(height*scale))
    xs = np.linspace(0, width-1, w).round().astype(int)
    ys = np.linspace(0, height-1, h).round().astype(int)
    out = sys.stdout
    out.write('\033[?1049h\033[?25l\033[40m')
    try:
        start = None
        for n in indices:
            light, glyph, tint = sample(n)
            colors = np.clip(light[..., None]*tint*360, 0, 255).astype(np.uint8)
            pixels = colors[ys[:, None], xs] // 16 * 16
            chars = glyph[ys[:, None], xs]
            parts = ['\033[H']
            old = None
            for row, rgb in zip(chars, pixels):
                for ch, color in zip(row, rgb):
                    tone = tuple(color)
                    if max(tone) < 16:
                        parts.append(' ')
                        continue
                    if tone != old:
                        parts.append('\033[38;2;%d;%d;%dm' % tone)
                        old = tone
                    parts.append(chr(ch))
                parts.append('\r\n')
            if start is None:
                start = time.monotonic()
            time.sleep(max(0., start+(n-indices.start)/fps-time.monotonic()))
            out.write(''.join(parts))
            out.flush()
        time.sleep(1/fps)
    finally:
        out.write('\033[0m\033[?25h\033[?1049l')
        out.flush()


def movie(frame, indices, path, fps, size):
    """Write the frames to an MP4 through FFmpeg."""
    width, height = size
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
           '-s', f'{width}x{height}', '-r', str(fps), '-i', '-', '-c:v', 'libx264',
           '-crf', '17', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(path)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        with proc.stdin:
            for n in indices:
                proc.stdin.write(frame(n).tobytes())
        if proc.wait():
            raise RuntimeError('FFmpeg could not finish the movie')


def default_frame(sample, size, halo):
    """Compose the ASCII grid into a picture of ``size`` pixels."""

    def frame(n):
        light, glyph, tint = sample(n)
        image = study.cut(light, glyph, tint, halo)
        return cv2.resize(np.asarray(image), size, interpolation=cv2.INTER_LANCZOS4)

    return frame


def main(sample, frame=None, *, fps=30, count=600, size=(720, 1280), halo=0.6, description=None):
    parser = argparse.ArgumentParser(description=description)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--terminal', action='store_true', help='Play in the terminal (default)')
    mode.add_argument('--png', type=Path)
    mode.add_argument('--mp4', type=Path)
    parser.add_argument('--time', type=float, default=0., help='Start in seconds')
    parser.add_argument('--duration', type=float, default=count/fps, help='Playback or export length in seconds')
    args = parser.parse_args()
    total = count/fps
    if not 0 <= args.time < total or not 0 < args.duration <= total:
        parser.error(f'Use a start in [0,{total:g}) and a duration in (0,{total:g}].')
    if frame is None:
        frame = default_frame(sample, size, halo)
    first = min(count-1, round(args.time*fps))
    indices = range(first, min(count, first+max(1, round(args.duration*fps))))
    if args.png:
        Image.fromarray(frame(first)).save(args.png)
    elif args.mp4:
        movie(frame, indices, args.mp4, fps, size)
    else:
        terminal(sample, indices, fps)