"""Shared ASCII raster, glyphs and glow for a scene."""
from pathlib import Path

import sys

import cv2
import numpy as np
from PIL import Image, ImageFont

HERE = Path(__file__).resolve().parent
from glyph_atlas import glyph_atlas
from frame import Reel, FONT_MONO
SHARK_RAMP = np.frombuffer(b" .:;i!l|/txcoahkO8B%#@", dtype=np.uint8)

def shark_fill(strength):
    """Map normalized surface light to ASCII with the release shark's curve."""
    position = .12 + .88 * np.clip(strength, 0, 1) ** .82
    return SHARK_RAMP[np.rint(position * (len(SHARK_RAMP) - 1)).astype(int)]

frame = Reel()
W, H = 135, 108
Y, X = np.mgrid[:H, :W] + .5

def grid(cols, rows):
    """Cell centres for a character grid of ``cols`` columns by ``rows`` rows."""
    yy, xx = np.mgrid[:rows, :cols] + .5
    return xx, yy

def noise(cols, rows, seed=72):
    """A deterministic per-cell random field for texture and sparkle."""
    return np.random.default_rng(seed).random((rows, cols))
ink = glyph_atlas(ImageFont.truetype(str(FONT_MONO),13,index=int(FONT_MONO.suffix == '.ttc')),8,12)
rng = np.random.default_rng(72)
dice = rng.random((H,W))
white = np.array([.96,.99,1.0])

def blur(light,sigma):
    return cv2.GaussianBlur(light, (0,0), sigma, sigmaY=sigma/1.5)

def box(u,v,w,h,x=X,y=Y):
    return np.exp(-.5*(((x-u)/w)**2+((y-v)/h)**2))

def cut(light, glyph, tint=white, halo=.6):
    rows, cols = glyph.shape
    strokes = ink[glyph-32]**.78
    tone = strokes * light[:,:,None,None]
    plane = tone.transpose(0,2,1,3).reshape(rows*12, cols*8)
    glow = cv2.GaussianBlur(plane,(0,0),5)
    plane = np.minimum(1,plane+.62*glow+halo*cv2.GaussianBlur(plane,(0,0),14))
    if tint.ndim==3:
        tint = cv2.resize(tint,(cols*8,rows*12))
    return Image.fromarray(np.clip(plane[:,:,None]*255*tint,0,255).astype('uint8'))
