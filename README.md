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

## Development

Requires Python 3.12, [uv](https://docs.astral.sh/uv/) and GNU Make. From the
repository root, install the locked dependencies and development tools:

```sh
make install
```

The main Make targets are:

```sh
make run      # play the New Year tree in the terminal
make lint     # check Python files with Ruff
make format   # format Python files with Ruff
```

MP4 export needs FFmpeg with libx264 on your PATH.

## Run a scene

From the repository root, run or export the scene with `uv`:

```sh
uv run --locked python 01-newyear-tree/render.py
uv run --locked python 01-newyear-tree/render.py --png tree.png --time 3
uv run --locked python 01-newyear-tree/render.py --mp4 tree.mp4
```

## Create a scene

A scene is a `sample(n)` function returning the character grid for frame `n`.
See [engine/README.md](engine/README.md) for the contract and the helpers, and
[01-newyear-tree](01-newyear-tree/) for a complete skeleton.