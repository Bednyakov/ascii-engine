# 01 · New Year Tree

A skeleton scene for the shared engine: an ASCII New Year tree with twinkling
garland lights, glowing ornaments, drifting snow and a star that breathes.

![A green ASCII New Year tree with twinkling lights under a golden star](preview.webp)

| File | What it does |
| --- | --- |
| [render.py](render.py) | The scene: tree geometry, garland twinkle, snowfall and the star. |
| [../engine/](../engine/) | The shared ASCII raster, glow compositor and terminal / PNG / MP4 drivers. |
| [requirements.txt](requirements.txt) | Pin the Python dependencies. |

## Run the renderer

From this folder:

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

MP4 export requires FFmpeg with libx264 on your PATH. The renderer uses Menlo
on macOS and DejaVu Sans Mono elsewhere.

### Play in the terminal

```sh
python3 render.py
```

### Export a PNG frame

```sh
python3 render.py --png tree.png --time 3
```

### Render an MP4

```sh
python3 render.py --mp4 tree.mp4
```

Both exports appear in `01-newyear-tree/` at 720 × 1280. The silent movie runs
for 20 seconds at 30 fps; a full render takes a few minutes on one CPU.

## How the scene is built

The grid is 135 × 160 characters, which composites to 1080 × 1920 px and scales
to the 720 × 1280 export. `sample(n)` in [render.py](render.py) builds three
fields for every frame:

- `light` — cell brightness. The tree silhouette comes from four stacked tiers
  ([render.py](render.py) `halfwidth`), the garland from 32 point lights whose
  brightness follows a slow sine plus a rare burst, and the snow from 220
  drifting gaussian flakes.
- `glyph` — the ASCII code per cell. `study.shark_fill` maps brightness to the
  density ramp; snowflakes and the star override it with `*` and `@`.
- `tint` — the colour per cell: night blue, foliage green, bark, frost, and
  each light source blended over its own footprint.

Everything is deterministic (`np.random.default_rng(2025)` and
`study.noise(...)`), so the same command always renders the same frames.

## Where to go next

[../engine/README.md](../engine/README.md) documents the contract and the
helpers available to a scene. The reel releases in
[ascii-lab-public](https://github.com/sapozhkov/ascii-lab-public) show custom
`frame(n)` layouts, 3D rasterisation and mixed sources.