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
ICE = np.array([.58, .82, 1.])
PINK = np.array([1., .68, .82])
BROWN = np.array([.32, .18, .12])
COLORS = [GOLD, CYAN, MAGENTA, RED, WHITE, ICE, PINK]

# --- static geometry -----------------------------------------------------
rng = np.random.default_rng(2025)
TIERS = [(12, 56, 21.), (38, 94, 35.), (70, 128, 51.), (108, 148, 64.)]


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

# Layered branch lines and dense clusters create the shallow, twiggy surface
# that distinguishes real spruce foliage from a flat green cone.
branches = np.zeros((H, W), dtype=bool)
needle_dark = np.zeros((H, W), dtype=bool)
needle_mid = np.zeros((H, W), dtype=bool)
needle_light = np.zeros((H, W), dtype=bool)
for top, bottom, wide in TIERS:
    for branch_y in np.arange(top + 4, bottom - 1, 5.5):
        local = (branch_y-top) / (bottom-top)
        branch_width = wide * (0.42 + 0.58*local)**1.15
        left_tip = CX - branch_width
        right_tip = CX + branch_width
        sag = 1.5*np.exp(-((X-CX)/(max(branch_width*.55, 1)))**2)
        curved = np.abs(Y-(branch_y+sag)) <= (0.65 + 0.25*(1-local))
        branches |= tree & curved & (np.abs(X-CX) <= branch_width)
        branches |= tree & (np.abs(Y-(branch_y+2.2*np.abs(X-CX)/max(branch_width, 1))) <= .42) & \
                    (np.abs(X-CX) >= branch_width*.22)

for y in range(H):
    local_y = np.clip((y-12)/136, 0, 1)
    row_phase = y*.72
    needle_dark[y] = (tree[y] &
                      (np.sin(X[y]*1.32 + row_phase)*np.sin(X[y]*.41-y*.31) < -.78))
    needle_mid[y] = (tree[y] &
                     (np.cos(X[y]*.83 + row_phase*1.7) > .82))
    needle_light[y] = (tree[y] &
                       (np.sin(X[y]*2.11-y*.47) > .94) &
                       (rng.random(W) > .38 + .25*local_y))

# Distant, lower-contrast landscape gives the tree a place in a winter scene.
ridge = 124 + 7*np.sin(X/16.) + 3*np.sin(X/5.4 + 1.)
distant_snow = Y >= ridge

moon_x, moon_y = 24., 24.
moon = ((X-moon_x)/9.)**2 + ((Y-moon_y)/9.)**2 <= 1
moon_craters = (((X-21.)/2.1)**2 + ((Y-21.)/2.1)**2 <= 1) | \
               (((X-27.)/1.7)**2 + ((Y-27.)/1.7)**2 <= 1)

stars = rng.random((H, W))
star_points = (stars > .992) & (Y < 118)
shooting_x = (106 + 22*np.sin(np.arange(H)/11.))[:, None]
shooting = np.abs(X - shooting_x) <= 1.1 + 0.15*np.abs(Y-35)
shooting &= (Y < 58) & (Y > 26)


def forest_pine(cx, base, height, radius):
    top = base-height
    dx = np.abs(X-cx)
    body = (Y >= top) & (Y <= base)
    taper = 1-(Y-top)/height
    return body & (dx <= radius*taper + 1.)


PINES = [
    forest_pine(12, 128, 67, 19),
    forest_pine(29, 132, 44, 13),
    forest_pine(118, 132, 58, 16),
    forest_pine(132, 128, 76, 20),
    forest_pine(101, 126, 34, 10),
]

cabin = (
    (X >= 108) & (X <= 128) & (Y >= 112) & (Y <= 130)
) | (
    (Y >= 107) & (Y <= 112) & (np.abs(X-118) <= 15)
)
chimney = (X >= 122) & (X <= 125) & (Y >= 98) & (Y <= 108)
cabin_window = (X >= 114) & (X <= 119) & (Y >= 116) & (Y <= 122)


def garland():
    out = []
    for i in range(66):
        u = (i + .5) / 66
        y = 30 + u * 104 + rng.uniform(-1.6, 1.6)
        out.append({'x': CX + rng.uniform(.60, .98)*halfwidth(y)*np.sin(u*5.2*np.pi),
                    'y': y, 'color': COLORS[i % len(COLORS)],
                    'phase': rng.uniform(0, 2*np.pi),
                    'rate': rng.uniform(.35, 1.05), 'power': .82 + .55*rng.random()})
    return out


def ornaments():
    out = []
    for i in range(48):
        y = rng.uniform(30, 132)
        out.append({'x': CX + rng.uniform(-.72, .72)*halfwidth(y), 'y': y,
                    'color': COLORS[(2*i + 1) % len(COLORS)],
                    'phase': rng.uniform(0, 2*np.pi)})
    return out


def snowfall():
    return [{'x': rng.uniform(0, W), 'y': rng.uniform(0, H + 30),
             'speed': rng.uniform(3., 8.5), 'sway': rng.uniform(.4, 2.2),
             'rate': rng.uniform(.15, .5), 'phase': rng.uniform(0, 2*np.pi),
             'radius': rng.uniform(.45, .8), 'power': rng.uniform(.35, .95)}
            for _ in range(280)]

GIFTS = [
    {'x': 43, 'y': 145, 'w': 11, 'h': 9, 'color': np.array([.86, .20, .22]), 'ribbon': GOLD},
    {'x': 55, 'y': 148, 'w': 12, 'h': 12, 'color': np.array([.22, .48, .78]), 'ribbon': WHITE},
    {'x': 78, 'y': 147, 'w': 14, 'h': 10, 'color': np.array([.76, .38, .66]), 'ribbon': CYAN},
    {'x': 91, 'y': 150, 'w': 9, 'h': 7, 'color': np.array([.88, .66, .25]), 'ribbon': RED},
]

LIGHTS, ORNAMENTS, FLAKES = garland(), ornaments(), snowfall()
VIGNETTE = 1 - .22*(((X-CX)/72)**2 + ((Y-80)/98)**2)


def blob(field, x, y, radius, power):
    """Add a soft spot of ``power`` centred on (x, y), clipped to the grid."""
    u, v = round(x), round(y)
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

    # Moonlit winter clearing: a soft moon, stars, ridges, cabin and distant pines.
    moon_glow = np.exp(-.5*(((X-moon_x)/17.)**2 + ((Y-moon_y)/17.)**2))
    light += .28*moon_glow
    tint = np.where(moon[..., None], np.array([1., .92, .70]), tint)
    tint = np.where(moon_craters[..., None], np.array([.58, .66, .78]), tint)

    twinkle = .55 + .45*np.sin(2*np.pi*.18*t + stars*31.)
    light += np.where(star_points, .38*twinkle, 0)
    tint = np.where(star_points[..., None], FROST, tint)

    shooting_now = np.where(shooting & ((Y > 26) & (Y < 58)), np.clip(np.sin(np.pi*(t/5. - np.floor(t/5.))), 0, 1), 0)
    light += .7*shooting_now
    tint = np.where((shooting_now > .05)[..., None], WHITE, tint)

    light += np.where(distant_snow, .035, 0)
    tint = np.where(distant_snow[..., None], np.array([.24, .34, .54]), tint)
    for pine in PINES:
        snowcap = pine & (study.noise(W, H, 1200) > .48)
        light += np.where(pine, .045, 0)
        tint = np.where(pine[..., None], np.array([.10, .22, .23]), tint)
        tint = np.where(snowcap[..., None], FROST*.72 + WHITE*.28, tint)

    cabin_light = np.where(cabin_window, .48 + .10*np.sin(2*np.pi*.8*t), 0)
    light += cabin_light
    tint = np.where(cabin[..., None], np.array([.20, .14, .13]), tint)
    tint = np.where(chimney[..., None], BARK, tint)
    tint = np.where(cabin_window[..., None], GOLD, tint)

    # Foliage: needle grain, starlight falling from the top, frost on the tips.
    shade = .28 + .14*grain + .10*(1 - (Y-20)/136) + .07*(1 - np.abs(X-CX)/64)
    shade += np.where(branches, .10, 0)
    shade -= np.where(needle_dark, .10, 0)
    shade += np.where(needle_light, .08, 0)
    light += np.where(tree, shade, 0)
    light += np.where(frost, .14, 0)
    foliage_tint = GREEN*(.82 + .34*grain[..., None])
    foliage_tint = np.where(branches[..., None], foliage_tint*.72, foliage_tint)
    foliage_tint = np.where(needle_dark[..., None], np.array([.08, .38, .17]), foliage_tint)
    foliage_tint = np.where(needle_mid[..., None], np.array([.28, .68, .30]), foliage_tint)
    foliage_tint = np.where(needle_light[..., None], np.array([.52, .78, .42]), foliage_tint)
    tint = np.where(tree[..., None], foliage_tint, tint)
    tint = np.where((tree & (speck > .82))[..., None], FROST, tint)

    light += np.where(trunk, .18, 0)
    tint = np.where(trunk[..., None], BARK, tint)
    light += np.where(ground, (.06 + .14*np.exp(-((X-CX)/40)**2 - ((Y-150)/20)**2))*(0.8 + 0.4*np.clip(grain, -1., 2.)), 0)
    tint = np.where(ground[..., None], np.array([.50, .60, .82]), tint)

    # A warm lantern and old sled frame the central tree.
    lantern_x, lantern_y = 19., 119.
    lantern = study.box(lantern_x, lantern_y, 2.8, 3.8, X, Y)
    lantern_pulse = .55 + .12*np.sin(2*np.pi*.7*t + .8)
    blob(light, lantern_x, lantern_y, 7., .30*lantern_pulse)
    light += .7*lantern
    tint = np.where((lantern > .16)[..., None], GOLD, tint)

    sled_runners = ((Y >= 143) & (Y <= 145) & (X >= 101) & (X <= 128)) | \
                   ((Y >= 136) & (Y <= 150) & (np.abs(X-(114+12*np.sin((Y-136)/5.))) <= 1.2))
    sled_curve = ((X-126)**2/(7**2) + (Y-141)**2/(5**2) <= 1)
    sled = sled_runners | sled_curve
    light += np.where(sled, .12, 0)
    tint = np.where(sled[..., None], BARK, tint)

    # Piled presents add a detailed, readable foreground with coloured ribbons.
    for gift in GIFTS:
        boxmask = (np.abs(X-gift['x']) <= gift['w']/2) & (np.abs(Y-gift['y']) <= gift['h']/2)
        ribbon_x = np.abs(X-(gift['x']-.22)) <= .65
        ribbon_y = np.abs(Y-(gift['y']-.35)) <= .55
        bow = ((X-(gift['x']-2.5))**2/5 + (Y-(gift['y']+gift['h']/2-1))**2/3 <= 1) | \
              ((X-(gift['x']+2.5))**2/5 + (Y-(gift['y']+gift['h']/2-1))**2/3 <= 1)
        light += np.where(boxmask, .13, 0)
        tint = np.where(boxmask[..., None], gift['color'], tint)
        tint = np.where((boxmask & (ribbon_x | ribbon_y))[..., None], gift['ribbon'], tint)
        tint = np.where((boxmask & bow)[..., None], gift['ribbon'], tint)

    snow = np.zeros((H, W))
    for flake in FLAKES:
        x = (flake['x'] + flake['sway']*np.sin(2*np.pi*flake['rate']*t + flake['phase']) + .8*t) % W
        y = (flake['y'] + flake['speed']*t) % (H + 42) - 21
        blob(snow, x, y, flake['radius'], flake['power'])
    light += .9*snow
    tint = np.where((snow > .05)[..., None], FROST*.7 + WHITE*.3, tint)

    glyph = study.shark_fill(light)
    for lamp in LIGHTS:
        glow = .5 + .5*np.sin(2*np.pi*lamp['rate']*t + lamp['phase'])
        burst = max(0., np.sin(2*np.pi*.31*t + 1.7*lamp['phase']))**10
        bright = lamp['power']*(.18 + 1.35*glow**2.4 + 1.2*burst)
        blob(light, lamp['x'], lamp['y'], 1.15, bright)
        blob(light, lamp['x'], lamp['y'], 3.2, .16*bright)
        lampmask = study.box(lamp['x'], lamp['y'], 1.7, 1.7, X, Y) > .12
        tint = np.where(lampmask[..., None],
                        lamp['color'], tint)
        glyph = np.where(lampmask & (burst > .08), ord('+'), glyph)

    for ball in ORNAMENTS:
        shine = .30 + .09*np.sin(2*np.pi*t/3.4 + ball['phase'])
        blob(light, ball['x'], ball['y'], 2.1, shine)
        blob(light, ball['x'] - .7, ball['y'] - .9, .55, .45)
        ballmask = study.box(ball['x'], ball['y'], 2.2, 2.2, X, Y) > .10
        tint = np.where(ballmask[..., None],
                        ball['color'], tint)

    burst = star(t)
    light += burst
    tint = np.where((burst > .05)[..., None], GOLD, tint)

    glyph = study.shark_fill(light)
    glyph = np.where(tree & needle_dark, ord(','), glyph)
    glyph = np.where(tree & needle_mid, ord('x'), glyph)
    glyph = np.where(tree & needle_light, ord('*'), glyph)
    glyph = np.where(tree & branches, ord('H'), glyph)
    glyph = np.where(tree & (speck > .94), ord('v'), glyph)
    glyph = np.where(trunk, ord('|'), glyph)
    glyph = np.where(snow > .25, ord('*'), glyph)
    glyph = np.where(star_points & (twinkle > .75), ord('.'), glyph)
    glyph = np.where(cabin_window, ord('#'), glyph)
    glyph = np.where(sled, ord('='), glyph)
    glyph = np.where(lantern > .16, ord('o'), glyph)
    for lamp in LIGHTS:
        glow = .5 + .5*np.sin(2*np.pi*lamp['rate']*t + lamp['phase'])
        burst = max(0., np.sin(2*np.pi*.31*t + 1.7*lamp['phase']))**10
        lampmask = study.box(lamp['x'], lamp['y'], 1.7, 1.7, X, Y) > .12
        glyph = np.where(lampmask, ord('@') if glow > .58 else ord('o'), glyph)
    for ball in ORNAMENTS:
        ballmask = study.box(ball['x'], ball['y'], 2.2, 2.2, X, Y) > .10
        glyph = np.where(ballmask, ord('O'), glyph)
    for gift in GIFTS:
        giftmask = (np.abs(X-gift['x']) <= gift['w']/2) & (np.abs(Y-gift['y']) <= gift['h']/2)
        glyph = np.where(giftmask, ord('#'), glyph)
    glyph = np.where(burst > .5, ord('@'), glyph)
    return light, glyph, tint


if __name__ == '__main__':
    player.main(sample, fps=FPS, count=COUNT, description=__doc__)