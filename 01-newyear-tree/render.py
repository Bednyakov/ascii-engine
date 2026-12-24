"""New Year tree. Twinkling garland, drifting snow and a star that breathes."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'engine'))
import player
import study

FPS, COUNT = 30, 600
W, H = 135, 160
X, Y = study.grid(W, H)
CX = 67.5

NIGHT = np.array([.12, .18, .38])
GREEN = np.array([.22, .62, .30])
BARK = np.array([.42, .27, .16])
FROST = np.array([.62, .72, .95])
GOLD = np.array([1., .78, .34])
CYAN = np.array([.42, .78, 1.])
MAGENTA = np.array([1., .42, .72])
RED = np.array([1., .32, .28])
WHITE = np.array([1., .95, .86])
COLORS = [GOLD, CYAN, MAGENTA, RED, WHITE]

# --- static geometry -----------------------------------------------------
rng = np.random.default_rng(2025)
TIERS = [(18, 52, 15.), (42, 88, 26.), (74, 122, 38.), (106, 142, 50.)]


def halfwidth(row):
    span = 0.
    for top, bottom, wide in TIERS:
        if top <= row <= bottom:
            span = max(span, wide * ((row - top + 1) / (bottom - top + 1))**1.35)
    return span


jag = 1 + .045*np.sin(np.arange(H)*2.3) + .03*np.sin(np.arange(H)*5.7 + 1.2)
width = np.array([halfwidth(y)*jag[y] for y in range(H)])
width = np.maximum.reduce([np.roll(width, k) for k in range(-3, 4)])[:, None]
tree = (np.abs(X - CX) <= width) & (width > 0)
grain = study.blur(rng.random((H, W)), 1.1)
grain = (grain - grain.mean()) / grain.std()
speck = study.noise(W, H, 2025)
frost = tree & (speck > .88)
trunk = (Y >= 136) & (Y <= 152) & (np.abs(X - CX) <= 3.4)
ground = Y >= 149 + 1.8*np.sin(X/7.3) + 1.2*np.sin(X/3.1 + 2.)


def garland():
    out = []
    for i in range(32):
        u = (i + .5) / 32
        y = 30 + u * 104 + rng.uniform(-1.6, 1.6)
        out.append(dict(x=CX + rng.uniform(.55, .95)*halfwidth(y)*np.sin(u*5.2*np.pi),
                        y=y, color=COLORS[i % len(COLORS)], phase=rng.uniform(0, 2*np.pi),
                        rate=rng.uniform(.35, 1.05), power=.75 + .5*rng.random()))
    return out


def ornaments():
    out = []
    for i in range(14):
        y = rng.uniform(30, 132)
        out.append(dict(x=CX + rng.uniform(-.72, .72)*halfwidth(y), y=y,
                        color=COLORS[(2*i + 1) % len(COLORS)], phase=rng.uniform(0, 2*np.pi)))
    return out


def snowfall():
    return [dict(x=rng.uniform(0, W), y=rng.uniform(0, H + 30),
                 speed=rng.uniform(3., 8.5), sway=rng.uniform(.4, 2.2),
                 rate=rng.uniform(.15, .5), phase=rng.uniform(0, 2*np.pi),
                 radius=rng.uniform(.45, .8), power=rng.uniform(.35, .95))
            for _ in range(220)]


LIGHTS, ORNAMENTS, FLAKES = garland(), ornaments(), snowfall()
VIGNETTE = 1 - .22*(((X-CX)/72)**2 + ((Y-80)/98)**2)


def blob(field, x, y, radius, power):
    """Add a soft spot of ``power`` centred on (x, y), clipped to the grid."""
    u, v = int(round(x)), int(round(y))
    reach = int(np.ceil(radius)) + 1
    x0, x1 = max(0, u-reach), min(W, u+reach+1)
    y0, y1 = max(0, v-reach), min(H, v+reach+1)
    if x0 >= x1 or y0 >= y1:
        return
    xx = X[y0:y1, x0:x1] - x
    yy = Y[y0:y1, x0:x1] - y
    field[y0:y1, x0:x1] += power*np.exp(-.5*((xx/radius)**2 + (yy/radius)**2))


def star(t):
    dx, dy = X - CX, Y - 12
    pulse = 1 + .16*np.sin(2*np.pi*t/2.6)
    core = 1.25*np.exp(-((dx/1.9)**2 + (dy/2.2)**2))
    rays = .50*np.exp(-(dx/.55)**2 - (dy/9.)**2) + .42*np.exp(-(dy/.55)**2 - (dx/8.)**2)
    u, v = (dx + dy)/1.4142, (dx - dy)/1.4142
    rays += .26*np.exp(-(u/.6)**2 - (v/11.)**2) + .26*np.exp(-(v/.6)**2 - (u/11.)**2)
    return (core + rays)*pulse


def sample(n):
    t = n/FPS
    light = (.05 + .03*(1 - Y/H))*VIGNETTE
    tint = np.broadcast_to(NIGHT, (H, W, 3)).copy()

    # Foliage: needle grain, starlight falling from the top, frost on the tips.
    shade = .22 + .12*grain + .08*(1 - (Y-20)/130) + .05*(1 - np.abs(X-CX)/42)
    light += np.where(tree, shade, 0)
    light += np.where(frost, .14, 0)
    tint = np.where(tree[..., None], GREEN*(.86 + .28*grain[..., None]), tint)
    tint = np.where((tree & (speck > .82))[..., None], FROST, tint)

    light += np.where(trunk, .18, 0)
    tint = np.where(trunk[..., None], BARK, tint)
    light += np.where(ground, (.06 + .14*np.exp(-((X-CX)/40)**2 - ((Y-150)/20)**2))*(0.8 + 0.4*np.clip(grain, -1., 2.)), 0)
    tint = np.where(ground[..., None], np.array([.50, .60, .82]), tint)

    snow = np.zeros((H, W))
    for flake in FLAKES:
        x = (flake['x'] + flake['sway']*np.sin(2*np.pi*flake['rate']*t + flake['phase']) + .8*t) % W
        y = (flake['y'] + flake['speed']*t) % (H + 42) - 21
        blob(snow, x, y, flake['radius'], flake['power'])
    light += .9*snow
    tint = np.where((snow > .05)[..., None], FROST*.7 + WHITE*.3, tint)

    for lamp in LIGHTS:
        glow = .5 + .5*np.sin(2*np.pi*lamp['rate']*t + lamp['phase'])
        burst = max(0., np.sin(2*np.pi*.31*t + 1.7*lamp['phase']))**10
        bright = lamp['power']*(.18 + 1.35*glow**2.4 + 1.2*burst)
        blob(light, lamp['x'], lamp['y'], 1.15, bright)
        blob(light, lamp['x'], lamp['y'], 3.2, .16*bright)
        tint = np.where((study.box(lamp['x'], lamp['y'], 1.7, 1.7, X, Y) > .12)[..., None],
                        lamp['color'], tint)

    for ball in ORNAMENTS:
        shine = .30 + .09*np.sin(2*np.pi*t/3.4 + ball['phase'])
        blob(light, ball['x'], ball['y'], 2.1, shine)
        blob(light, ball['x'] - .7, ball['y'] - .9, .55, .45)
        tint = np.where((study.box(ball['x'], ball['y'], 2.2, 2.2, X, Y) > .10)[..., None],
                        ball['color'], tint)

    burst = star(t)
    light += burst
    tint = np.where((burst > .05)[..., None], GOLD, tint)

    glyph = study.shark_fill(light)
    glyph = np.where(snow > .25, ord('*'), glyph)
    glyph = np.where(burst > .5, ord('@'), glyph)
    return light, glyph, tint


if __name__ == '__main__':
    player.main(sample, fps=FPS, count=COUNT, description=__doc__)