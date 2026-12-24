# ASCII Engine

The shared ASCII renderer and the scenes built on it: a character grid, the
glyph raster, the glow compositor, and the terminal / PNG / MP4 drivers.

[Open the gallery](index.html) · [Engine documentation](engine/README.md)

Each scene's README shows how to play the animation in a terminal, export a PNG
frame at a chosen time, and render an MP4.

<table>
  <tr>
    <td align="center">
      <a href="01-newyear-tree/"><img src="01-newyear-tree/gallery.webp" width="144" height="144" alt="A green ASCII New Year tree with twinkling lights under a golden star"></a><br>
      <a href="01-newyear-tree/"><strong>01 · New Year Tree</strong></a><br>
      <a href="01-newyear-tree/">Code</a>
    </td>
  </tr>
</table>

## Run a scene

From the repository root:

```sh
cd 01-newyear-tree
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 render.py                      # play in the terminal
python3 render.py --png tree.png --time 3
python3 render.py --mp4 tree.mp4
```

Python 3.9+ with NumPy, OpenCV and Pillow. MP4 export needs FFmpeg with libx264
on your PATH.

## Create a scene

A scene is a `sample(n)` function returning the character grid for frame `n`.
See [engine/README.md](engine/README.md) for the contract and the helpers, and
[01-newyear-tree](01-newyear-tree/) for a complete skeleton.