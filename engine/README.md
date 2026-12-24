# Engine

The shared core every reel is built on: a character grid, the glyph raster,
the glow compositing and the terminal / PNG / MP4 drivers. A scene supplies
the grid and the colours; the engine turns them into pictures.

| File | What it does |
| --- | --- |
| [study.py](study.py) | The grid (`W`, `H`, `X`, `Y`), the glyph atlas (`ink`), blur and glow helpers (`blur`, `box`), the ASCII ramp (`shark_fill`) and the compositor (`cut`). |
| [glyph_atlas.py](glyph_atlas.py) | Renders every printable ASCII character as a fixed-size coverage mask. |
| [player.py](player.py) | Plays a scene in the terminal and exports PNG frames and MP4 movies. |
| [frame.py](frame.py) | The `Reel` layout: scene plate, status line, handle and the source listing panel. |
| [codepanel.py](codepanel.py) | Syntax colours for the source listing panel. |
| [channel.py](channel.py) | The channel handle stamped into the frame. |

## The contract

A scene is two callables:

```python
sample(n) -> light, glyph, tint     # the character grid of frame n
frame(n)  -> uint8 array            # the finished picture of frame n
```

`n` is the frame number; time in seconds is `n / fps`.

- `light` — float array `(rows, cols)`, roughly 0 to 1. Brightness of each cell.
- `glyph` — uint8 array `(rows, cols)`, the ASCII code drawn in each cell.
  `study.shark_fill(light)` maps brightness to the standard density ramp.
- `tint` — one colour for the whole grid (`np.array([r, g, b])`, 0 to 1) or a
  full `(rows, cols, 3)` colour field. Colour lives here, brightness in `light`.

The grid size is free. `study` presets the common `W, H = 135, 108` with an
8 × 12 px glyph atlas; any grid composites to `cols × 8` by `rows × 12`
pixels at 8 × 12 px per glyph. A 135 × 160 grid fills the 1080 × 1920 plate
of a vertical reel.

## Create a scene

A complete skeleton lives in [01-newyear-tree](../01-newyear-tree/). To build
your own:

1. Make a folder next to the other releases: `13-your-scene/` with
   `render.py`, `README.md` and `requirements.txt`.
2. Put the engine on the import path:

   ```python
   import sys
   from pathlib import Path

   sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'engine'))
   import player
   import study
   ```

3. Write `sample(n)`: build `light`, `glyph` and `tint` for that instant.
   Keep it deterministic (`np.random.default_rng(seed)` with a fixed seed) so
   the same command always renders the same frames.
4. Hand the scene to `player.main`:

   ```python
   if __name__ == '__main__':
       player.main(sample, fps=30, count=600, description=__doc__)
   ```

5. Render:

   ```sh
   python3 render.py                      # play in the terminal
   python3 render.py --png frame.png --time 7.47
   python3 render.py --mp4 reel.mp4
   ```

Without a custom `frame`, `player` composes each frame with `study.cut` and
scales it to `size` (720 × 1280 by default). Pass your own `frame(n)` to lay
out panels, HUD elements or several views; the reel releases in
[ascii-lab-public](https://github.com/sapozhkov/ascii-lab-public) show a full example.

## Building the grid

- `study.X`, `study.Y` — cell coordinates of the default grid, shape `(H, W)`,
  half-cell centres. `study.grid(cols, rows)` builds the same for any size.
- `study.blur(light, sigma)` — gaussian glow (wider in x than y).
- `study.box(u, v, w, h, x=X, y=Y)` — a soft elliptical spot centred on column
  `u`, row `v`. Accumulate spots for lights, snow, glows.
- `study.noise(cols, rows, seed)` — a deterministic per-cell random field for
  texture and sparkle; `study.dice` is the default grid's field.
- `study.shark_fill(strength)` — map brightness 0..1 to the ASCII density ramp.
- `study.cut(light, glyph, tint, halo)` — composite the grid into a PIL image
  with glow at 8 × 12 px per cell; `halo` scales the bloom.
- `study.white` — the neutral tint; `study.dice` — a fixed noise field.
- `player.main(sample, frame=None, *, fps=30, count=600, size=(720, 1280),
  halo=0.6, description=None)` — command line with `--terminal`, `--png`,
  `--mp4`, `--time`, `--duration`.
- `player.terminal`, `player.movie`, `player.default_frame` — the same
  drivers, callable separately.
- `study.frame.decorate(image, status, filename, listing)` — stamp the reel
  frame (status line, handle, source listing) onto a scene plate.

## Dependencies

```sh
python3 -m pip install -r requirements.txt
```

MP4 export needs FFmpeg with libx264 on your PATH. The fonts are picked from
Menlo on macOS, DejaVu Sans Mono otherwise; override `frame.FONT_MONO` before
`study` is imported if you need another monospaced face.