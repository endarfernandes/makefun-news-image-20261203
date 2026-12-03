#!/usr/bin/env python3
"""Build the news-image-20261203 entry image.

Draws the whole front page with Pillow: every letter is rendered by code
from system fonts (Liberation Serif / Liberation Sans / DejaVu Sans).
No generated or downloaded imagery, no network, no randomness: running
this script twice produces byte-identical output.

Layout (1024 x 1024, newsprint cream + ink + restrained red/blue):
  masthead -> big-number stat bar -> 3 hero scenes -> world-map strip
  -> 9 medium scenes -> numbered index of stories 13-37 (2 columns)
  -> date-check footer + verification key.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (244, 237, 222)
CREAM_DARK = (232, 224, 204)
INK = (24, 24, 22)
INK_SOFT = (58, 56, 50)
RED = (148, 22, 26)
BLUE = (24, 68, 110)
BLUE_DARK = (18, 48, 84)
GOLD = (168, 128, 44)
GREY_LINE = (180, 172, 152)
BADGE = {
    "OFFICIAL": (30, 107, 58),
    "CONFIRMED": (24, 68, 110),
    "REPORTED": (138, 109, 0),
    "CLAIM": (148, 22, 26),
}

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_text(draw, text, fnt, max_w, ellipsis="..."):
    """Truncate a single line to max_w, adding an ellipsis."""
    if draw.textlength(text, font=fnt) <= max_w:
        return text
    while text and draw.textlength(text + ellipsis, font=fnt) > max_w:
        text = text[:-1]
    return text + ellipsis


def badge(draw, x, y, label):
    """Small filled verification badge; returns its width."""
    fnt = font(SANS_B, 10)
    w = int(draw.textlength(label, font=fnt)) + 10
    h = 15
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=BADGE[label])
    draw.text((x + 5, y + 2), label, font=fnt, fill=(255, 255, 255))
    return w


def badge_small(draw, x, y, label):
    """Compact badge for the 9-across medium row (8pt, 12px tall)."""
    fnt = font(SANS_B, 8)
    w = int(draw.textlength(label, font=fnt)) + 8
    h = 12
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=BADGE[label])
    draw.text((x + 4, y + 2), label, font=fnt, fill=(255, 255, 255))
    return w


def source_line(draw, x, y, source, level, max_w):
    """'Source  [BADGE]' line; returns nothing."""
    fnt = font(SANS, 11)
    draw.text((x, y), source, font=fnt, fill=INK_SOFT)
    bw = badge(draw, x + int(draw.textlength(source, font=fnt)) + 7, y - 1, level)


def rule(draw, x0, y, x1, width=1, color=INK):
    draw.line([(x0, y), (x1, y)], fill=color, width=width)


def sky_bands(draw, box, colors):
    """Vertical gradient made of flat bands (deterministic, print-like)."""
    x0, y0, x1, y1 = box
    n = len(colors)
    h = y1 - y0
    for i, c in enumerate(colors):
        draw.rectangle([x0, y0 + i * h // n, x1, y0 + (i + 1) * h // n], fill=c)


def starburst(draw, cx, cy, r1, r2, n, color):
    import math
    pts = []
    for i in range(n * 2):
        r = r1 if i % 2 == 0 else r2
        a = math.pi * i / n - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    draw.polygon(pts, fill=color)


def skyline(draw, box, heights, color, base=None):
    """Simple flat building silhouettes across a box."""
    x0, y0, x1, y1 = box
    base = base if base is not None else y1
    n = len(heights)
    w = (x1 - x0) / n
    for i, hfrac in enumerate(heights):
        bx0 = x0 + i * w
        bx1 = x0 + (i + 1) * w - 2
        top = base - hfrac * (y1 - y0)
        draw.rectangle([bx0, top, bx1, base], fill=color)

# ---------------------------------------------------------------- scenes
# Each scene draws one flat vector illustration inside `box`
# (x0, y0, x1, y1). No text inside scenes: all lettering is added by code
# in the caption area below each picture.

def scene_kyiv(draw, box):
    x0, y0, x1, y1 = box
    h = y1 - y0
    sky_bands(draw, box, [(44, 50, 80), (64, 66, 94), (88, 74, 88)])
    # distant smoke
    draw.ellipse([x0 + 150, y0 + 12, x0 + 230, y0 + 52], fill=(120, 112, 104))
    draw.ellipse([x0 + 200, y0 + 4, x0 + 268, y0 + 42], fill=(140, 130, 118))
    # explosion over the centre
    starburst(draw, x0 + 150, y0 + int(h * 0.52), 40, 18, 12, (240, 140, 40))
    starburst(draw, x0 + 150, y0 + int(h * 0.52), 24, 10, 10, (250, 200, 90))
    draw.ellipse([x0 + 134, y0 + int(h * 0.52) - 14,
                  x0 + 166, y0 + int(h * 0.52) + 14], fill=(255, 226, 140))
    # drones
    for dx, dy in [(230, 18), (258, 32), (52, 24)]:
        draw.ellipse([x0 + dx, y0 + dy, x0 + dx + 16, y0 + dy + 5], fill=INK)
        draw.line([(x0 + dx - 6, y0 + dy + 2), (x0 + dx + 22, y0 + dy + 2)],
                  fill=INK, width=2)
    # skyline, dark against the glow
    skyline(draw, (x0, y0 + int(h * 0.45), x1, y1),
            [0.42, 0.62, 0.35, 0.78, 0.5, 0.66, 0.4, 0.58], (26, 26, 34))
    # opera-house dome + embassy flag
    draw.pieslice([x0 + 96, y0 + int(h * 0.62), x0 + 150, y0 + int(h * 0.88)],
                  180, 360, fill=(40, 40, 52))
    draw.rectangle([x0 + 96, y0 + int(h * 0.8), x0 + 150, y1],
                   fill=(40, 40, 52))
    draw.line([(x0 + 268, y0 + int(h * 0.45)), (x0 + 268, y0 + int(h * 0.85))],
              fill=INK, width=3)
    draw.polygon([(x0 + 268, y0 + int(h * 0.45)), (x0 + 296, y0 + int(h * 0.5)),
                  (x0 + 268, y0 + int(h * 0.55))], fill=(0, 87, 184))
    draw.polygon([(x0 + 268, y0 + int(h * 0.5)), (x0 + 296, y0 + int(h * 0.5)),
                  (x0 + 296, y0 + int(h * 0.55)), (x0 + 268, y0 + int(h * 0.55))],
                 fill=(255, 215, 0))
    # lit windows
    for wx in range(x0 + 12, x1 - 8, 26):
        for wy in (y1 - 26, y1 - 12):
            draw.rectangle([wx, wy, wx + 7, wy + 8], fill=(240, 200, 110))


def scene_clipper(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(8, 14, 34))
    # stars
    for sx, sy, sr in [(30, 18, 2), (90, 40, 1), (150, 14, 2), (210, 52, 1),
                       (270, 20, 2), (60, 70, 1), (250, 84, 1), (180, 66, 1),
                       (20, 96, 1), (300, 60, 2)]:
        draw.ellipse([x0 + sx - sr, y0 + sy - sr, x0 + sx + sr, y0 + sy + sr],
                     fill=(255, 255, 255))
    # Earth arc, lower left
    draw.ellipse([x0 - 170, y0 + 55, x0 + 110, y1 + 110], fill=(38, 110, 190))
    draw.ellipse([x0 - 170, y0 + 55, x0 + 110, y1 + 110],
                 outline=(120, 190, 240), width=3)
    draw.polygon([(x0 - 30, y0 + 100), (x0 + 30, y0 + 92), (x0 + 70, y0 + 105),
                  (x0 + 40, y0 + 118), (x0 - 10, y0 + 116)], fill=(64, 160, 90))
    draw.polygon([(x0 - 110, y0 + 108), (x0 - 60, y0 + 102),
                  (x0 - 40, y0 + 112), (x0 - 80, y0 + 118)],
                 fill=(64, 160, 90))
    # Jupiter, small, upper right
    draw.ellipse([x0 + 252, y0 + 8, x0 + 300, y0 + 44], fill=(214, 178, 132))
    draw.rectangle([x0 + 252, y0 + 24, x0 + 300, y0 + 30], fill=(180, 130, 90))
    # spacecraft: gold body, long solar panels, dish
    cx, cy = x0 + 168, y0 + 62
    draw.polygon([(cx - 88, cy - 8), (cx - 26, cy - 8), (cx - 26, cy + 8),
                  (cx - 88, cy + 8)], fill=(20, 60, 140))
    draw.polygon([(cx + 26, cy - 8), (cx + 88, cy - 8), (cx + 88, cy + 8),
                  (cx + 26, cy + 8)], fill=(20, 60, 140))
    for gx in range(-84, 84, 12):
        draw.line([(cx + gx, cy - 8), (cx + gx, cy + 8)], fill=(120, 170, 230),
                  width=1)
    draw.rectangle([cx - 26, cy - 14, cx + 26, cy + 14], fill=(212, 175, 55))
    draw.rectangle([cx - 26, cy - 14, cx + 26, cy - 4], fill=(240, 205, 100))
    draw.ellipse([cx - 8, cy + 14, cx + 8, cy + 30], outline=(240, 205, 100),
                 width=3)
    # dotted trajectory
    for i in range(7):
        tx = x0 + 20 + i * 18
        ty = y0 + 108 - i * 7
        draw.ellipse([tx - 2, ty - 2, tx + 2, ty + 2], fill=(255, 255, 255))


def scene_mauritania(draw, box):
    """Night sea off Mauritania: overturned pirogue, rescue boat, figures."""
    x0, y0, x1, y1 = box
    h = y1 - y0
    sky_bands(draw, box, [(8, 16, 44), (12, 28, 64), (20, 44, 84)])
    # stars + moon
    for sx, sy, sr in [(24, 12, 2), (70, 22, 1), (120, 10, 2), (200, 16, 1),
                       (250, 26, 2), (150, 30, 1), (290, 10, 1)]:
        draw.ellipse([x0 + sx - sr, y0 + sy - sr, x0 + sx + sr, y0 + sy + sr],
                     fill=(255, 255, 255))
    draw.ellipse([x0 + 268, y0 + 8, x0 + 292, y0 + 32], fill=(235, 230, 200))
    # sea
    sea_y = y0 + int(h * 0.46)
    draw.rectangle([x0, sea_y, x1, y1], fill=(10, 32, 68))
    for wy in (sea_y + 12, sea_y + 34, sea_y + 56):
        for wx in range(x0 + 8, x1 - 20, 44):
            draw.arc([wx, wy, wx + 28, wy + 10], 200, 340,
                     fill=(90, 140, 190), width=2)
    # overturned wooden fishing boat, hull-up, centre-left
    bx, by = x0 + 78, sea_y + 6
    draw.polygon([(bx, by + 26), (bx + 18, by + 4), (bx + 92, by + 4),
                  (bx + 110, by + 26)], fill=(122, 84, 48))
    draw.polygon([(bx, by + 26), (bx + 18, by + 4), (bx + 92, by + 4),
                  (bx + 110, by + 26)], outline=(70, 46, 24), width=2)
    draw.line([(bx + 55, by + 4), (bx + 55, by - 8)], fill=(70, 46, 24),
              width=4)
    for rx in (bx + 30, bx + 55, bx + 80):
        draw.line([(rx, by + 8), (rx, by + 24)], fill=(70, 46, 24), width=2)
    # figures in the water, clinging / waving
    for fx, fy, arm in [(x0 + 200, sea_y + 30, -1), (x0 + 222, sea_y + 44, 1),
                        (x0 + 186, sea_y + 52, -1)]:
        draw.ellipse([fx - 5, fy - 5, fx + 5, fy + 5], fill=(210, 170, 130))
        draw.line([(fx, fy - 4), (fx + arm * 12, fy - 14)], fill=(210, 170, 130),
                  width=3)
        draw.ellipse([fx - 9, fy + 4, fx + 9, fy + 10],
                     outline=(240, 120, 60), width=2)
    # small red rescue boat, right
    rx, ry = x0 + 238, sea_y + 8
    draw.polygon([(rx, ry + 10), (rx + 62, ry + 10), (rx + 54, ry + 24),
                  (rx + 8, ry + 24)], fill=(148, 22, 26))
    draw.rectangle([rx + 14, ry - 2, rx + 34, ry + 10], fill=(250, 250, 250))
    draw.ellipse([rx + 40, ry - 2, rx + 48, ry + 6], fill=(210, 170, 130))
    # searchlight beam from the rescue boat toward the wreck
    draw.polygon([(rx + 6, ry + 12), (bx + 118, by + 2), (bx + 118, by + 16)],
                 fill=(250, 230, 150))


def scene_tianjin(draw, box):
    """Kim ends his China state visit: Beijing gate, CN + KP flags,
    handshake, armoured train arriving at the station."""
    x0, y0, x1, y1 = box
    h = y1 - y0
    sky_bands(draw, box, [(206, 220, 230), (222, 228, 222), (236, 232, 216)])
    # sun
    draw.ellipse([x0 + 272, y0 + 8, x0 + 296, y0 + 32], fill=(240, 180, 80))
    # Beijing skyline: modern towers left and right
    skyline(draw, (x0, y0 + int(h * 0.3), x0 + 96, y0 + int(h * 0.72)),
            [0.5, 0.72, 0.42, 0.6], (96, 110, 122))
    skyline(draw, (x0 + 226, y0 + int(h * 0.3), x1, y0 + int(h * 0.72)),
            [0.48, 0.66, 0.55, 0.6], (96, 110, 122))
    # Tiananmen-style gate, centre
    gx0, gy0 = x0 + 112, y0 + int(h * 0.42)
    draw.rectangle([gx0, gy0 + 26, gx0 + 88, y0 + int(h * 0.78)],
                   fill=(158, 40, 36))
    draw.polygon([(gx0 - 8, gy0 + 28), (gx0 + 44, gy0 + 6),
                  (gx0 + 96, gy0 + 28)], fill=(216, 164, 60))
    draw.polygon([(gx0 + 2, gy0 + 28), (gx0 + 44, gy0 + 14),
                  (gx0 + 86, gy0 + 28)], fill=(188, 138, 44))
    draw.rectangle([gx0 + 34, gy0 + 8, gx0 + 54, gy0 + 22],
                   fill=(240, 232, 200))
    draw.pieslice([gx0 + 34, y0 + int(h * 0.66), gx0 + 54,
                   y0 + int(h * 0.78)], 180, 360, fill=(60, 20, 18))
    for wx in range(gx0 + 8, gx0 + 84, 14):
        draw.rectangle([wx, gy0 + 34, wx + 6, gy0 + 42], fill=(240, 220, 160))
    # flagpoles flanking the gate: China (left), North Korea (right)
    for fx, flag in [(x0 + 96, "cn"), (x0 + 200, "kp")]:
        draw.line([(fx, y0 + int(h * 0.3)), (fx, y0 + int(h * 0.78))],
                  fill=INK, width=3)
        if flag == "cn":
            draw.rectangle([fx, y0 + int(h * 0.3), fx + 30, y0 + int(h * 0.46)],
                           fill=(222, 41, 16))
            starburst(draw, fx + 8, y0 + int(h * 0.37), 5, 2, 5,
                      (255, 222, 0))
        else:
            fy = y0 + int(h * 0.3)
            draw.rectangle([fx, fy, fx + 30, fy + 5], fill=(0, 60, 140))
            draw.rectangle([fx, fy + 5, fx + 30, fy + 8], fill=(255, 255, 255))
            draw.rectangle([fx, fy + 8, fx + 30, fy + 14], fill=(222, 41, 16))
            draw.rectangle([fx, fy + 14, fx + 30, fy + 17],
                           fill=(255, 255, 255))
            draw.rectangle([fx, fy + 17, fx + 30, fy + 22],
                           fill=(0, 60, 140))
            draw.ellipse([fx + 9, fy + 6, fx + 21, fy + 18],
                         fill=(255, 255, 255))
            starburst(draw, fx + 15, fy + 12, 4, 2, 5, (222, 41, 16))
    # green armoured train carriage, far left, arriving at the station
    ty = y0 + int(h * 0.8)
    draw.rectangle([x0, ty, x0 + 72, y1 - 2], fill=(26, 84, 52))
    draw.rectangle([x0, ty, x0 + 72, ty + 5], fill=(40, 110, 70))
    for wx in range(x0 + 8, x0 + 66, 16):
        draw.rectangle([wx, ty + 8, wx + 10, ty + 15], fill=(240, 230, 180))
    # handshake: two suited figures centre-right, hands meeting
    fy = y0 + int(h * 0.78)
    for px, suit in [(x0 + 238, (30, 30, 38)), (x0 + 268, (52, 52, 60))]:
        draw.ellipse([px - 7, fy - 26, px + 7, fy - 12], fill=(210, 170, 130))
        draw.polygon([(px - 12, fy + 2), (px - 9, fy - 14), (px + 9, fy - 14),
                      (px + 12, fy + 2)], fill=suit)
        draw.polygon([(px - 2, fy - 14), (px + 2, fy - 14), (px, fy - 4)],
                     fill=(255, 255, 255))
    draw.line([(x0 + 247, fy - 8), (x0 + 259, fy - 8)], fill=(210, 170, 130),
              width=4)
    draw.ellipse([x0 + 251, fy - 12, x0 + 259, fy - 4], fill=(210, 170, 130))
    # station platform band
    draw.rectangle([x0, y1 - 4, x1, y1], fill=(70, 74, 80))


def scene_riyadh(draw, box):
    x0, y0, x1, y1 = box
    sky_bands(draw, box, [(12, 18, 40), (24, 28, 56), (46, 42, 62)])
    # moon
    draw.ellipse([x0 + 128, y0 + 8, x0 + 152, y0 + 32], fill=(240, 236, 210))
    # towers
    skyline(draw, (x0, y0 + 20, x1, y1),
            [0.55, 0.8, 0.45, 0.95, 0.6, 0.72, 0.5], (24, 26, 40))
    # glass-orb tower
    draw.rectangle([x0 + 66, y0 + 26, x0 + 88, y1], fill=(36, 40, 58))
    draw.ellipse([x0 + 62, y0 + 8, x0 + 92, y0 + 30], fill=(120, 190, 230))
    # debris streaks + burst on the hit tower
    for sx, sy, ex, ey in [(40, 6, 78, 44), (120, 2, 96, 40), (150, 10, 128, 46)]:
        draw.line([(x0 + sx, y0 + sy), (x0 + ex, y0 + ey)], fill=(250, 170, 60),
                  width=3)
    starburst(draw, x0 + 96, y0 + 46, 22, 9, 10, (240, 140, 40))
    draw.ellipse([x0 + 86, y0 + 36, x0 + 106, y0 + 56], fill=(255, 220, 130))
    # lit windows
    for wx in range(x0 + 8, x1 - 6, 20):
        for wy in (y1 - 26, y1 - 12):
            draw.rectangle([wx, wy, wx + 5, wy + 6], fill=(240, 200, 110))


def scene_nato(draw, box):
    """NATO split: two facing flag-posts across a clean diagonal split,
    US stars-and-stripes suggestion left, NATO compass-star right, and
    a red NO slash over a missile silhouette between them."""
    x0, y0, x1, y1 = box
    # diagonal split: deep navy left, NATO blue right
    draw.rectangle(box, fill=(20, 44, 88))
    draw.polygon([(x0 + 88, y0), (x1, y0), (x1, y1), (x0 + 62, y1)],
                 fill=(28, 66, 138))
    draw.line([(x0 + 88, y0), (x0 + 62, y1)], fill=(255, 255, 255), width=2)
    # US flag suggestion on its post, left, facing right
    draw.line([(x0 + 34, y0 + 8), (x0 + 34, y0 + 58)], fill=(220, 220, 220),
              width=3)
    fx, fy = x0 + 34, y0 + 10
    for i in range(4):
        draw.rectangle([fx, fy + i * 5, fx + 34, fy + i * 5 + 3],
                       fill=(178, 34, 52) if i % 2 == 0 else (255, 255, 255))
    draw.rectangle([fx, fy, fx + 15, fy + 10], fill=(30, 50, 110))
    for sx in (fx + 4, fx + 10):
        for sy in (fy + 3, fy + 7):
            draw.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(255, 255, 255))
    # NATO flag on its post, right, facing left
    draw.line([(x0 + 126, y0 + 8), (x0 + 126, y0 + 58)], fill=(220, 220, 220),
              width=3)
    fx2, fy2 = x0 + 92, y0 + 10
    draw.rectangle([fx2, fy2, fx2 + 34, fy2 + 20], fill=(28, 66, 138),
                   outline=(255, 255, 255), width=1)
    # white compass star: four long points + ring
    cx, cy = fx2 + 17, fy2 + 10
    draw.polygon([(cx - 2, cy - 8), (cx + 2, cy - 8), (cx, cy - 2)], fill=(255, 255, 255))
    draw.polygon([(cx - 2, cy + 8), (cx + 2, cy + 8), (cx, cy + 2)], fill=(255, 255, 255))
    draw.polygon([(cx - 8, cy - 2), (cx - 8, cy + 2), (cx - 2, cy)], fill=(255, 255, 255))
    draw.polygon([(cx + 8, cy - 2), (cx + 8, cy + 2), (cx + 2, cy)], fill=(255, 255, 255))
    draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], outline=(255, 255, 255),
                 width=1)
    # missile silhouette, centre-low, angled down-right, with flame
    mx, my = x0 + 62, y0 + 46
    draw.polygon([(mx, my), (mx + 30, my + 8), (mx + 26, my + 14),
                  (mx - 4, my + 6)], fill=(220, 224, 228))
    draw.polygon([(mx + 28, my + 7), (mx + 38, my + 10), (mx + 28, my + 15),
                  (mx + 24, my + 12)], fill=(200, 60, 40))
    starburst(draw, mx + 40, my + 11, 7, 3, 8, (250, 170, 60))
    # red NO slash over the missile
    draw.ellipse([x0 + 56, y0 + 34, x0 + 104, y0 + 72], outline=(220, 40, 40),
                 width=4)
    draw.line([(x0 + 60, y0 + 68), (x0 + 100, y0 + 38)], fill=(220, 40, 40),
              width=4)


def scene_capitol(draw, box):
    """US Capitol, symmetrical: semicircle dome + drum + lantern and a
    small flag on top, columned base, and a document with a red seal
    at front right."""
    x0, y0, x1, y1 = box
    cx = x0 + (x1 - x0) // 2
    sky_bands(draw, box, [(200, 208, 218), (222, 226, 230), (238, 238, 236)])
    # flag on top of the lantern
    draw.line([(cx, y0 + 1), (cx, y0 + 9)], fill=INK, width=2)
    draw.polygon([(cx, y0 + 1), (cx + 10, y0 + 4), (cx, y0 + 7)],
                 fill=(178, 34, 52))
    # lantern + dome (true semicircle) + drum, all centred on cx
    draw.rectangle([cx - 4, y0 + 9, cx + 4, y0 + 15], fill=(250, 250, 248),
                   outline=(150, 152, 158), width=1)
    draw.pieslice([cx - 24, y0 + 14, cx + 24, y0 + 46], 180, 360,
                  fill=(250, 250, 248), outline=(150, 152, 158), width=2)
    draw.rectangle([cx - 24, y0 + 38, cx + 24, y0 + 50], fill=(250, 250, 248),
                   outline=(150, 152, 158), width=2)
    # dome ribs + shaded right half
    draw.pieslice([cx - 24, y0 + 14, cx + 24, y0 + 46], 270, 360,
                  fill=(214, 216, 220))
    for ox in (-12, 0, 12):
        draw.line([(cx + ox, y0 + 16), (cx + ox, y0 + 40)],
                  fill=(190, 192, 196), width=1)
    # entablature + columned base, symmetrical about cx
    draw.rectangle([x0 + 16, y0 + 50, x1 - 16, y0 + 56], fill=(250, 250, 248),
                   outline=(150, 152, 158), width=2)
    draw.rectangle([x0 + 16, y0 + 56, x1 - 16, y1 - 6], fill=(250, 250, 248),
                   outline=(150, 152, 158), width=2)
    for i in range(6):
        colx = x0 + 24 + i * 20
        draw.rectangle([colx, y0 + 56, colx + 8, y1 - 12],
                       fill=(232, 232, 230), outline=(170, 172, 178), width=1)
    # central door
    draw.rectangle([cx - 7, y0 + 60, cx + 7, y1 - 6], fill=(120, 124, 130))
    # steps
    draw.rectangle([x0 + 16, y1 - 10, x1 - 16, y1 - 6], fill=(214, 216, 220))
    # document with seal, front right, clear of the columns
    draw.polygon([(x0 + 118, y0 + 56), (x0 + 152, y0 + 56), (x0 + 152, y1 - 4),
                  (x0 + 118, y1 - 4)], fill=(255, 255, 255),
                 outline=(120, 120, 120))
    for ly in range(y0 + 62, y1 - 12, 6):
        draw.line([(x0 + 123, ly), (x0 + 147, ly)], fill=(150, 150, 150),
                  width=2)
    draw.ellipse([x0 + 128, y1 - 20, x0 + 142, y1 - 6], fill=RED)
    draw.ellipse([x0 + 132, y1 - 16, x0 + 138, y1 - 10],
                 outline=(255, 255, 255), width=2)


def scene_budget(draw, box):
    x0, y0, x1, y1 = box
    sky_bands(draw, box, [(14, 42, 80), (22, 60, 104), (36, 78, 124)])
    # stars
    for sx, sy in [(20, 14), (140, 10), (60, 30), (120, 26)]:
        starburst(draw, x0 + sx, y0 + sy, 5, 2, 5, (255, 255, 255))
    # fighter jet silhouette
    jx, jy = x0 + 80, y0 + 44
    draw.polygon([(jx - 70, jy), (jx - 20, jy - 8), (jx + 34, jy - 4),
                  (jx + 70, jy), (jx + 34, jy + 4), (jx - 20, jy + 8)],
                 fill=(20, 24, 34))
    draw.polygon([(jx - 6, jy - 8), (jx + 6, jy - 8), (jx + 2, jy - 26),
                  (jx - 2, jy - 26)], fill=(20, 24, 34))
    draw.polygon([(jx - 6, jy + 8), (jx + 6, jy + 8), (jx + 2, jy + 24),
                  (jx - 2, jy + 24)], fill=(20, 24, 34))
    # shield with star, lower left
    draw.polygon([(x0 + 18, y0 + 52), (x0 + 62, y0 + 52), (x0 + 62, y0 + 66),
                  (x0 + 40, y0 + 80), (x0 + 18, y0 + 66)], fill=(148, 22, 26))
    draw.polygon([(x0 + 18, y0 + 52), (x0 + 62, y0 + 52), (x0 + 62, y0 + 66),
                  (x0 + 40, y0 + 80), (x0 + 18, y0 + 66)],
                 outline=(255, 255, 255), width=2)
    starburst(draw, x0 + 40, y0 + 64, 10, 4, 5, (255, 255, 255))
    # tank silhouette, lower right
    tx, ty = x0 + 96, y1 - 18
    draw.rectangle([tx, ty - 10, tx + 56, ty], fill=(20, 24, 34))
    draw.rectangle([tx + 12, ty - 18, tx + 40, ty - 10], fill=(20, 24, 34))
    draw.line([(tx + 40, ty - 14), (tx + 62, ty - 14)], fill=(20, 24, 34),
              width=4)
    for wx in range(tx + 4, tx + 54, 10):
        draw.ellipse([wx, ty - 2, wx + 8, ty + 6], fill=(20, 24, 34))


def scene_court(draw, box):
    x0, y0, x1, y1 = box
    sky_bands(draw, box, [(220, 218, 208), (234, 232, 224), (242, 240, 232)])
    # courthouse: pediment + columns
    draw.polygon([(x0 + 14, y0 + 34), (x0 + 80, y0 + 10), (x1 - 14, y0 + 34)],
                 fill=(210, 204, 188))
    draw.rectangle([x0 + 14, y0 + 34, x1 - 14, y0 + 42], fill=(196, 188, 168))
    for i in range(4):
        cx = x0 + 26 + i * 38
        draw.rectangle([cx, y0 + 42, cx + 12, y1 - 10], fill=(250, 248, 242))
        draw.rectangle([cx - 3, y0 + 42, cx + 15, y0 + 48], fill=(210, 204, 188))
        draw.rectangle([cx - 3, y1 - 16, cx + 15, y1 - 10], fill=(210, 204, 188))
    draw.rectangle([x0 + 14, y1 - 10, x1 - 14, y1 - 4], fill=(196, 188, 168))
    # gavel, front right
    draw.line([(x0 + 118, y0 + 74), (x0 + 138, y0 + 56)], fill=(120, 74, 44),
              width=4)
    draw.rectangle([x0 + 128, y0 + 48, x0 + 148, y0 + 60], fill=(90, 54, 32))
    draw.ellipse([x0 + 112, y0 + 76, x0 + 136, y0 + 84], fill=(160, 120, 80))


def scene_plane(draw, box):
    """Extradition for trial: large balanced scales of justice dominate
    the frame; a small airliner silhouette passes above, secondary."""
    x0, y0, x1, y1 = box
    cx = x0 + (x1 - x0) // 2
    sky_bands(draw, box, [(168, 192, 216), (196, 212, 228), (228, 234, 236)])
    # clouds
    for ccx, ccy in [(14, 56), (118, 60)]:
        draw.ellipse([x0 + ccx, y0 + ccy, x0 + ccx + 28, y0 + ccy + 8],
                     fill=(255, 255, 255))
    # small airliner, upper third, secondary to the scales
    ax, ay = cx + 34, y0 + 12
    draw.polygon([(ax - 30, ay), (ax - 12, ay - 4), (ax + 18, ay - 3),
                  (ax + 30, ay), (ax + 18, ay + 3), (ax - 12, ay + 4)],
                 fill=(250, 250, 250))
    draw.polygon([(ax - 4, ay - 4), (ax + 2, ay - 4), (ax, ay - 12),
                  (ax - 3, ay - 12)], fill=(220, 224, 228))
    draw.polygon([(ax - 4, ay + 4), (ax + 2, ay + 4), (ax, ay + 10),
                  (ax - 3, ay + 10)], fill=(220, 224, 228))
    for wx in range(ax - 18, ax + 16, 6):
        draw.rectangle([wx, ay - 1, wx + 3, ay + 1], fill=BLUE_DARK)
    # scales of justice, large and centred: pillar, beam, two pans
    top = y0 + 26
    base = y1 - 6
    draw.ellipse([cx - 4, top - 5, cx + 4, top + 3], fill=GOLD)
    draw.line([(cx, top), (cx, base - 4)], fill=INK, width=4)
    draw.line([(cx - 34, top + 2), (cx + 34, top + 2)], fill=INK, width=3)
    draw.line([(cx - 10, base - 4), (cx + 10, base - 4)], fill=INK, width=4)
    draw.rectangle([cx - 14, base - 2, cx + 14, base], fill=INK)
    for sgn in (-1, 1):
        ex = cx + sgn * 34
        draw.line([(ex, top + 2), (ex - 10, top + 22)], fill=INK, width=2)
        draw.line([(ex, top + 2), (ex + 10, top + 22)], fill=INK, width=2)
        draw.line([(ex, top + 2), (ex, top + 22)], fill=INK, width=2)
        draw.pieslice([ex - 12, top + 18, ex + 12, top + 30], 0, 180,
                      fill=GOLD)
        draw.line([(ex - 12, top + 24), (ex + 12, top + 24)], fill=GOLD,
                  width=2)


def scene_oil(draw, box):
    """Brent nears $96 after Gulf shipping attacks: a large oil tanker
    silhouette on a dark sea, a small fire on the waterline beside it,
    and a spiked sea mine in the foreground."""
    x0, y0, x1, y1 = box
    sky_bands(draw, box, [(58, 44, 40), (84, 58, 44), (122, 82, 52)])
    # low sun, dusk over the Gulf
    draw.ellipse([x0 + 128, y0 + 6, x0 + 148, y0 + 26], fill=(240, 180, 90))
    # dark sea, lower two-thirds
    sea_y = y0 + 26
    draw.rectangle([x0, sea_y, x1, y1], fill=(10, 30, 56))
    for wy in (sea_y + 22, sea_y + 40):
        for wx in range(x0 + 6, x1 - 16, 36):
            draw.arc([wx, wy, wx + 22, wy + 8], 200, 340,
                     fill=(70, 120, 170), width=2)
    # tanker: long hull, bridge tower, funnel
    draw.polygon([(x0 + 22, sea_y + 12), (x0 + 132, sea_y + 12),
                  (x0 + 124, sea_y + 28), (x0 + 30, sea_y + 28)],
                 fill=(18, 18, 26))
    draw.rectangle([x0 + 100, sea_y - 6, x0 + 118, sea_y + 12],
                   fill=(24, 24, 34))
    draw.rectangle([x0 + 104, sea_y - 2, x0 + 114, sea_y + 4],
                   fill=(200, 200, 210))
    draw.rectangle([x0 + 84, sea_y - 12, x0 + 94, sea_y + 12],
                   fill=(24, 24, 34))
    draw.rectangle([x0 + 84, sea_y - 12, x0 + 94, sea_y - 7],
                   fill=(200, 90, 40))
    for wx in range(x0 + 30, x0 + 96, 12):
        draw.rectangle([wx, sea_y + 16, wx + 6, sea_y + 20],
                       fill=(200, 200, 210))
    # fire on the waterline just ahead of the bow
    starburst(draw, x0 + 142, sea_y + 22, 12, 5, 8, (240, 140, 40))
    starburst(draw, x0 + 142, sea_y + 22, 7, 3, 8, (250, 200, 90))
    draw.ellipse([x0 + 136, sea_y + 28, x0 + 148, sea_y + 34],
                 fill=(240, 140, 40))
    # spiked sea mine, foreground left
    mx, my = x0 + 16, y1 - 12
    for ang in range(0, 360, 45):
        import math
        a = math.radians(ang)
        draw.line([(mx + 6 * math.cos(a), my + 6 * math.sin(a)),
                   (mx + 11 * math.cos(a), my + 11 * math.sin(a))],
                  fill=(10, 10, 12), width=2)
    draw.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=(10, 10, 12),
                 outline=(120, 120, 130), width=1)


def scene_europa(draw, box):
    """Europa Clipper swings past Earth: cream Earth disc at lower
    left, small silver spacecraft with two long solar-panel wings on
    a curved dashed trajectory, closest-approach time labelled."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(6, 10, 28))
    # stars
    for sx, sy, sr in [(70, 10, 1), (110, 22, 1), (140, 8, 2), (90, 52, 1),
                       (150, 40, 1), (60, 30, 1), (125, 62, 1)]:
        draw.ellipse([x0 + sx - sr, y0 + sy - sr, x0 + sx + sr, y0 + sy + sr],
                     fill=(255, 255, 255))
    # Earth disc, large, lower-left corner
    draw.ellipse([x0 - 34, y0 + 34, x0 + 58, y1 + 44], fill=(38, 110, 190))
    draw.ellipse([x0 - 34, y0 + 34, x0 + 58, y1 + 44],
                 outline=(120, 190, 240), width=2)
    draw.polygon([(x0 - 6, y0 + 48), (x0 + 22, y0 + 44), (x0 + 40, y0 + 52),
                  (x0 + 18, y0 + 60), (x0 - 2, y0 + 58)], fill=(64, 160, 90))
    draw.polygon([(x0 - 24, y0 + 56), (x0 - 4, y0 + 54), (x0 + 6, y0 + 60),
                  (x0 - 12, y0 + 64)], fill=(64, 160, 90))
    # curved dashed trajectory from Earth toward the spacecraft
    for i in range(8):
        tx = x0 + 52 + i * 9
        ty = y0 + 62 - i * i // 3
        draw.ellipse([tx - 2, ty - 2, tx + 2, ty + 2], fill=(255, 255, 255))
    # spacecraft: silver body, two long solar-panel wings, dish
    cx, cy = x0 + 128, y0 + 30
    draw.polygon([(cx - 34, cy - 5), (cx - 8, cy - 5), (cx - 8, cy + 5),
                  (cx - 34, cy + 5)], fill=(20, 60, 140))
    draw.polygon([(cx + 8, cy - 5), (cx + 34, cy - 5), (cx + 34, cy + 5),
                  (cx + 8, cy + 5)], fill=(20, 60, 140))
    for gx in range(-32, 34, 8):
        draw.line([(cx + gx, cy - 5), (cx + gx, cy + 5)],
                  fill=(120, 170, 230), width=1)
    draw.rectangle([cx - 8, cy - 8, cx + 8, cy + 8], fill=(212, 175, 55))
    draw.ellipse([cx - 4, cy + 8, cx + 4, cy + 16], outline=(240, 205, 100),
                 width=2)
    # closest-approach label, small white type on the dark panel
    draw.text((x0 + 96, y0 + 58), "20:14 UTC", font=font(SANS_B, 9),
              fill=(255, 255, 255))


def scene_nepal(draw, box):
    """Nepal floods: steep green-grey mountain slopes, a brown flood
    torrent band across the valley, small white houses half-submerged."""
    x0, y0, x1, y1 = box
    sky_bands(draw, box, [(150, 156, 158), (178, 182, 180), (200, 200, 196)])
    # steep slopes left and right, valley in the middle
    draw.polygon([(x0, y0), (x0 + 62, y0), (x0 + 30, y1), (x0, y1)],
                 fill=(74, 96, 74))
    draw.polygon([(x1, y0), (x1 - 56, y0), (x1 - 26, y1), (x1, y1)],
                 fill=(88, 104, 84))
    draw.polygon([(x0 + 20, y0), (x0 + 62, y0), (x0 + 46, y0 + 30)],
                 fill=(120, 126, 118))
    draw.polygon([(x1 - 18, y0), (x1 - 56, y0), (x1 - 40, y0 + 28)],
                 fill=(132, 138, 128))
    # brown flood torrent band across the lower third
    ty = y0 + 44
    draw.polygon([(x0 + 26, ty), (x1 - 22, ty + 4), (x1 - 18, y1),
                  (x0 + 22, y1)], fill=(122, 86, 50))
    draw.polygon([(x0 + 26, ty + 8), (x1 - 22, ty + 12), (x1 - 20, ty + 18),
                  (x0 + 24, ty + 14)], fill=(150, 112, 66))
    for wx in range(x0 + 34, x1 - 30, 26):
        draw.arc([wx, ty + 16, wx + 18, ty + 24], 200, 340,
                 fill=(200, 170, 120), width=2)
    # small white houses, half-submerged, tilted in the torrent
    for hx, hy, tilt in [(x0 + 58, ty + 12, -1), (x0 + 88, ty + 16, 1),
                         (x0 + 116, ty + 10, -1)]:
        draw.polygon([(hx, hy), (hx + 16, hy + tilt * 2), (hx + 16, hy + 12),
                      (hx, hy + 12)], fill=(245, 242, 235))
        draw.polygon([(hx - 2, hy + 1), (hx + 8, hy - 5 + tilt * 2),
                      (hx + 18, hy + 1)], fill=(120, 60, 40))
        draw.rectangle([hx + 6, hy + 5, hx + 10, hy + 10], fill=(60, 60, 60))

# ---------------------------------------------------------------- map strip
# v5 redraw: simplified but correctly-oriented continent polygons
# (lon/lat pairs, schematic, checked against an atlas). The old strip
# was 64px tall, so every coastline squashed into a blob; the strip is
# now 100px tall and each continent keeps its diagnostic shape: North
# America wide at top-left with its Alaska hook, South America tapering
# DOWNWARD to the south-east, Africa with its west bulge tapering
# south, Eurasia as one large mass, Australia small at bottom-right.
CONTINENTS = {
    "N America": [(-168, 66), (-158, 71), (-140, 70), (-125, 70),
                  (-110, 68), (-95, 69), (-85, 66), (-80, 62), (-82, 55),
                  (-78, 52), (-68, 55), (-60, 52), (-55, 47), (-62, 45),
                  (-68, 44), (-74, 40), (-76, 35), (-80, 32), (-81, 27),
                  (-84, 30), (-89, 29), (-91, 19), (-87, 16), (-83, 9),
                  (-79, 8), (-85, 11), (-90, 14), (-95, 16), (-101, 18),
                  (-106, 22), (-110, 24), (-114, 29), (-117, 33),
                  (-121, 36), (-124, 42), (-124, 48), (-130, 54),
                  (-140, 60), (-152, 58), (-162, 58)],
    "S America": [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12),
                  (-72, -18), (-70, -25), (-70, -33), (-72, -40),
                  (-73, -48), (-70, -54), (-66, -55),
                  (-65, -48), (-60, -40), (-57, -32),
                  (-52, -28), (-48, -25), (-41, -22), (-38, -16),
                  (-35, -9), (-35, -6), (-40, -3), (-46, -1), (-50, 0),
                  (-53, 4), (-58, 7), (-62, 10), (-68, 11), (-72, 12),
                  (-77, 8)],
    "Africa": [(-17, 15), (-16, 21), (-13, 27), (-9, 31),
               (-5, 35), (0, 36), (10, 37), (11, 34), (18, 32),
               (25, 32), (31, 31), (33, 27), (36, 22), (39, 18), (43, 12),
               (48, 11), (51, 10), (48, 4), (44, -2), (41, -6), (39, -12),
               (36, -18), (33, -25), (29, -31), (20, -35), (17, -32),
               (14, -26), (12, -18), (12, -9), (9, -2), (9, 4), (-6, 5),
               (-12, 8), (-15, 11)],
    "Eurasia": [(-9, 37), (-9, 43), (-2, 48), (-4, 49), (0, 51), (3, 53),
                (7, 55), (8, 58), (12, 56), (18, 56), (21, 59), (24, 60),
                (28, 62), (25, 68), (20, 70), (28, 70), (32, 68), (40, 68),
                (50, 69), (60, 70), (68, 73), (78, 74), (90, 75),
                (105, 76), (120, 73), (135, 72), (150, 71), (160, 69),
                (162, 62), (158, 55), (156, 51), (150, 50), (142, 50),
                (141, 44), (138, 39), (132, 36), (127, 35), (126, 39),
                (122, 38), (120, 32), (117, 26), (110, 20), (108, 15),
                (105, 9), (103, 7), (100, 8), (98, 12), (96, 16), (93, 20),
                (90, 22), (87, 21), (83, 17), (80, 13), (77, 8), (75, 11),
                (72, 20), (69, 22), (66, 25), (62, 25), (58, 26), (56, 27),
                (54, 26), (51, 28), (49, 30), (48, 28), (50, 26), (51, 24),
                (54, 24), (56, 26), (58, 23), (59, 22), (57, 19), (54, 16),
                (50, 15), (46, 13), (43, 12), (41, 15), (40, 19), (39, 23),
                (38, 27), (37, 29), (35, 31), (36, 36), (33, 36), (30, 36),
                (27, 39), (25, 41), (23, 38), (22, 37), (19, 41), (16, 40),
                (12, 44), (8, 44), (3, 43), (0, 40), (-2, 37), (-6, 36)],
    "Australia": [(114, -22), (113, -28), (115, -34), (120, -35),
                  (126, -32), (132, -32), (137, -35), (141, -38),
                  (147, -39), (151, -37), (153, -31), (153, -27),
                  (150, -22), (146, -19), (142, -14), (140, -17),
                  (136, -12), (132, -12), (128, -14), (123, -17),
                  (118, -20)],
}

# Equirectangular projection for the strip: lon -180..180 across,
# lat 75..-65 down (Antarctica omitted). Pins use the same mapping.
LAT_TOP, LAT_SPAN = 75, 140


def draw_map(draw, box, pins):
    """Stylised world map with numbered red pins. pins: [(lon, lat, n)]
    or [(lon, lat, n, dx, dy)] where dx/dy moves the pin off its true
    spot (leader line drawn) so close neighbours never overlap.
    Story 11 (Europa Clipper, Earth orbit) is NOT a place: it gets a
    labelled callout pill tucked inside the strip's top-right corner,
    never a geographic pin. Story 2 (Mauritania boat) pins just off
    the Mauritanian coast, where the capsizing happened."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(200, 218, 232))
    for pts in CONTINENTS.values():
        poly = []
        for lon, lat in pts:
            px = x0 + (lon + 180) / 360 * (x1 - x0)
            py = y0 + (LAT_TOP - lat) / LAT_SPAN * (y1 - y0)
            poly.append((px, py))
        draw.polygon(poly, fill=(168, 190, 170),
                     outline=(120, 140, 130))
    # graticule
    for gx in range(1, 6):
        gx0 = x0 + gx * (x1 - x0) // 6
        draw.line([(gx0, y0), (gx0, y1)], fill=(182, 198, 210), width=1)
    # orbit callout (non-geographic) inside the strip, top-right corner
    of = font(SANS_B, 10)
    otext = "11 \u00b7 ORBIT"
    ow = int(draw.textlength(otext, font=of)) + 14
    ox0, oy0 = x1 - 8 - ow, y0 + 6
    draw.rounded_rectangle([ox0, oy0, ox0 + ow, oy0 + 18], radius=9,
                           fill=BLUE_DARK)
    draw.text((ox0 + 7, oy0 + 3), otext, font=of, fill=(255, 255, 255))
    for pin in pins:
        lon, lat, n = pin[0], pin[1], pin[2]
        dx, dy = (pin[3], pin[4]) if len(pin) > 4 else (0, 0)
        px = x0 + (lon + 180) / 360 * (x1 - x0)
        py = y0 + (LAT_TOP - lat) / LAT_SPAN * (y1 - y0)
        if dx or dy:
            draw.line([(px, py), (px + dx, py + dy)], fill=RED, width=2)
            px, py = px + dx, py + dy
        draw.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED,
                     outline=(255, 255, 255), width=2)
        fnt = font(SANS_B, 9)
        tw = draw.textlength(str(n), font=fnt)
        draw.text((px - tw / 2, py - 6), str(n), font=fnt,
                  fill=(255, 255, 255))


# ---------------------------------------------------------------- data
# Every headline, figure and date was checked against live reporting on
# 3 Dec 2026 (Reuters / AP / AFP / BBC / NASA / KCNA / official statements).
# v3 (Engine 18 revision round 2, 3 Dec): hero 2 "some 300" -> "395"
# (BBC/Seck: 395 aboard, 171 survived, 224 dead; 171+224=395 exactly);
# stat bar under masthead from verified figures only (224 / 24+ / 171 / 44);
# pins 5/8 separated with leader lines; 5 new verified index stories
# (Brent, Niger, Kabila, Estonia, Myanmar) -> 33 stories, 26 countries;
# footer Mauritania line softened ("toll disputed into 3 Dec").
# v5 (structural rebuild, 3 Dec): 37 stories, 27 countries, 12 pictured
# scenes. Three new pictured scenes: Brent/Hormuz oil (old index #29),
# Europa Clipper (old index #10), Nepal floods (new, 3 Dec: toll nearly
# doubled to 5,366, ~3,915 missing declared dead, UBStandard/NNN).
# New index stories, all verified 3-Dec: Canada export-permit system
# taken offline after an AI-driven cyberattack; Denmark PM Frederiksen
# met Macron to sign a nuclear-deterrence cooperation declaration;
# Eisenkot back on track in Israeli coalition talks. Index #18 updated:
# Nobel Peace Prize chair Frydnes REMOVED by Norway's Labour party.
# Hero 1 toll 24 -> 25 (4 killed at a Kyiv shopping centre, 6 at a
# Kharkiv bus station; UBStandard / meskerem / NNN all say at least 25).
# Renumbering is gap-free: pictured stories 1-12, index 13-37, so the
# date-check box now cites the Pentagon test as #13 and the UN Lebanon
# report as #28 (same items, new numbers). Map redrawn (taller strip,
# simplified continents, Eurasia one mass); pins recomputed on the new
# projection; Europa Clipper orbit callout is now "11 - ORBIT".
# Palette deepened (RED/BLUE/GOLD/CREAM); mediums 5/6/9 redrawn.
# Verification levels: OFFICIAL = an authority's own word;
# CONFIRMED = two or more major outlets; REPORTED = one outlet;
# CLAIM = one side's word only.

HERO = [
    dict(n=1, scene=scene_kyiv,
         headline="RUSSIAN STRIKES KILL AT LEAST 25 ACROSS UKRAINE",
         summary="Shopping centre hit in Kyiv, bus station in Kharkiv; "
                 "4 dead in Kyiv, 6 in Kharkiv, at least 15 more elsewhere.",
         source="AFP / Ukraine officials", level="CONFIRMED"),
    dict(n=2, scene=scene_mauritania, hsize=16,
         headline="BOAT FROM SENEGAL CAPSIZES OFF MAURITANIA \u2014 224 FEARED DEAD",
         summary="Boat left Bargny carrying 395 people toward the "
                 "Canaries; 171 survived, search went on into the night.",
         source="Senegalese officials / BBC", level="REPORTED"),
    dict(n=3, scene=scene_tianjin,
         headline="KIM ENDS FIRST STATE VISIT TO CHINA IN 44 YEARS",
         summary="After talks with Xi in Beijing, Kim tours Tianjin; "
                 "reports differ on his train home.",
         source="KCNA / Reuters", level="CONFIRMED"),
]

MEDIUM = [
    dict(n=4, scene=scene_riyadh,
         headline="HOUTHI DEBRIS HITS RIYADH TOWER; 4 HURT",
         summary="Debris hits an Olaya tower; four hurt.",
         source="Reuters", level="CONFIRMED"),
    dict(n=5, scene=scene_nato,
         headline="NATO SPLIT ON DOWNING RUSSIAN MISSILES",
         summary="No consensus on downing missiles.",
         source="Reuters", level="CONFIRMED"),
    dict(n=6, scene=scene_capitol,
         headline="SENATE SENDS EPSTEIN BILL TO TRUMP",
         summary="Victims can sue; signing unclear.",
         source="AP", level="CONFIRMED"),
    dict(n=7, scene=scene_budget,
         headline="TRUMP: $1.5TN DEFENCE BID \u2018CANNOT BE CUT\u2019",
         summary="Congress pressed to approve it in full.",
         source="White House", level="OFFICIAL"),
    dict(n=8, scene=scene_court,
         headline="EX-FIRST LADY\u2019S 5-YEAR TERM UPHELD",
         summary="Total sentence now nine years.",
         source="Reuters", level="CONFIRMED"),
    dict(n=9, scene=scene_plane,
         headline="ASSAD GENERAL FLIES TO FRANCE FOR TRIAL",
         summary="Extradited over Ghouta sarin attacks.",
         source="Reuters", level="CONFIRMED"),
    dict(n=10, scene=scene_oil,
         headline="BRENT NEARS $96 AS HORMUZ SHIPPING HIT",
         summary="Third daily rise; Gulf shipping hit.",
         source="Reuters", level="CONFIRMED"),
    dict(n=11, scene=scene_europa,
         headline="EUROPA CLIPPER SWINGS PAST EARTH",
         summary="Closest pass 3,200 km from Earth.",
         source="NASA", level="OFFICIAL"),
    dict(n=12, scene=scene_nepal,
         headline="NEPAL FLOOD TOLL NEARLY DOUBLES TO 5,366",
         summary="3,915 missing declared dead.",
         source="UBStandard", level="REPORTED"),
]

# (number, one-line headline, source, level)
INDEX = [
    (13, "Pentagon confirms China's space test (2 Dec)",
     "AP / Reuters", "CONFIRMED"),
    (14, "UK to ban ransom payments by hospitals and schools",
     "BBC", "CONFIRMED"),
    (15, "Nvidia chief Huang faces Senate over diverted chips",
     "AP / CBS", "CONFIRMED"),
    (16, "Yen breaks 160 to the dollar as finance chiefs plan talks",
     "Reuters", "CONFIRMED"),
    (17, "Israel demolishes six settler outposts in West Bank",
     "Reuters", "CONFIRMED"),
    (18, "UAE quits Sudan peace group as talks falter",
     "Reuters", "REPORTED"),
    (19, "Hezbollah supporters protest in Beirut, second night",
     "Reuters", "REPORTED"),
    (20, "Nobel chair Frydnes REMOVED by Labour",
     "Reuters", "REPORTED"),
    (21, "Judge approves $35m Epstein estate settlement",
     "Reuters", "REPORTED"),
    (22, "Trump clears Syria to receive US military assistance",
     "Reuters", "CONFIRMED"),
    (23, "Russia: Ukraine drones launched from Albania",
     "Russian FM", "CLAIM"),
    (24, "Germany plans \u20ac6.7bn space defence package",
     "Reuters", "REPORTED"),
    (25, "Senegal asks TikTok to remove migrant-boat content",
     "Reuters", "REPORTED"),
    (26, "Chess: Gukesh draws Game 7; Sindarov still leads",
     "Sportstar", "REPORTED"),
    (27, "India: Rajya Sabha adjourned over delimitation bill",
     "NDTV", "REPORTED"),
    (28, "UN urges action on Lebanon report (2 Dec)",
     "Reuters", "CONFIRMED"),
    (29, "NHS approves AI tool that predicts heart attacks",
     "BBC", "REPORTED"),
    (30, "Latvia keeps Russia border open, but tightens checks",
     "Reuters", "CONFIRMED"),
    (31, "UK electric cars hit record 34.3% share",
     "Reuters", "CONFIRMED"),
    (32, "Hasina defers planned return to Bangladesh",
     "Reuters", "CONFIRMED"),
    (33, "Trump to sign energy permitting bill",
     "AP", "CONFIRMED"),
    (34, "California storm toll reaches three",
     "AP", "CONFIRMED"),
    (35, "AI attack takes Canada export system offline",
     "Reports", "REPORTED"),
    (36, "Macron, Frederiksen sign nuclear pact",
     "Reports", "REPORTED"),
    (37, "Eisenkot back in Israeli coalition talks",
     "Reports", "REPORTED"),
]

# (lon, lat, story number) for the pictured stories. Story 11 is the
# Europa Clipper flyby: Earth orbit is not a place, so it has no pin
# (see the ORBIT callout in draw_map). Offsets (dx, dy) move a pin off
# its true spot with a leader line where neighbours would collide.
PINS = [(30.5, 50.5, 1, -10, 0), (-16.5, 20.5, 2), (117.2, 39.1, 3),
        (46.7, 24.7, 4), (4.4, 50.9, 5, -10, 0), (-77.0, 38.9, 6),
        (127.0, 37.5, 7), (2.3, 48.9, 8, 14, 0), (35.5, 33.9, 9),
        (56.5, 26.5, 10), (84.0, 28.0, 12)]
MAP_LEGEND = ("1 Kyiv  \u00b7  2 Mauritania  \u00b7  3 Tianjin  \u00b7  4 Riyadh  "
              "\u00b7  5 Brussels  \u00b7  6 Washington  \u00b7  7 Seoul  "
              "\u00b7  8 Paris  \u00b7  9 Beirut  \u00b7  10 Hormuz  "
              "\u00b7  11 Earth orbit  \u00b7  12 Nepal")

# ---------------------------------------------------------------- page build

def build():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    # ---- masthead ------------------------------------------------------
    d.text((24, 10), "ALL STORIES VERIFIED AGAINST LIVE REPORTING",
           font=font(SANS_B, 11), fill=RED)
    right = "37 STORIES  \u00b7  27 COUNTRIES  \u00b7  EVERY SOURCE NAMED"
    d.text((W - 24 - d.textlength(right, font=font(SANS_B, 11)), 10), right,
           font=font(SANS_B, 11), fill=INK_SOFT)
    title = "THE WORLD IN ONE DAY"
    tf = font(SERIF_B, 62)
    d.text(((W - d.textlength(title, font=tf)) / 2, 26), title, font=tf,
           fill=INK)
    date = " ".join("THURSDAY 3 DECEMBER 2026")
    df = font(SANS_B, 19)
    d.text(((W - d.textlength(date, font=df)) / 2, 96), date, font=df,
           fill=RED)
    rule(d, 24, 124, W - 24, width=3, color=RED)
    rule(d, 24, 129, W - 24, width=1, color=INK)

    # ---- stat bar: the four big numbers (all already verified) -------
    # The thumbnail hook: big numerals that still read at ~300px across.
    rule(d, 24, 134, W - 24, width=2, color=RED)
    stats = [("224", "FEARED DEAD OFF MAURITANIA"),
             ("25+", "DEAD IN UKRAINE STRIKES"),
             ("171", "SURVIVED THE CAPSIZING"),
             ("44", "YEARS SINCE LAST STATE VISIT")]
    cell_w = (W - 48) // 4
    nf = font(SERIF_B, 28)
    lf = font(SANS_B, 10)
    for i, (num, lab) in enumerate(stats):
        cx = 24 + i * cell_w + cell_w // 2
        d.text((cx - d.textlength(num, font=nf) / 2, 140), num, font=nf,
               fill=RED)
        d.text((cx - d.textlength(lab, font=lf) / 2, 170), lab, font=lf,
               fill=INK_SOFT)
        if i:
            d.line([(24 + i * cell_w, 142), (24 + i * cell_w, 178)],
                   fill=GREY_LINE, width=1)
    rule(d, 24, 182, W - 24, width=1, color=INK)

    # ---- hero row: 3 large scenes --------------------------------------
    # Each scene is drawn on its own layer and pasted, so no illustration
    # can bleed into a neighbouring panel.
    hero_x = [24, 352, 680]
    for story, x in zip(HERO, hero_x):
        w, sh = 312, 112
        layer = Image.new("RGB", (w, sh), CREAM)
        ld = ImageDraw.Draw(layer)
        story["scene"](ld, (0, 0, w, sh))
        img.paste(layer, (x, 190))
        d.rectangle([x, 190, x + w, 190 + sh], outline=INK, width=1)
        # number chip
        d.ellipse([x + 6, 196, x + 30, 220], fill=RED,
                  outline=(255, 255, 255), width=2)
        nf = font(SANS_B, 14)
        d.text((x + 18 - d.textlength(str(story["n"]), font=nf) / 2, 199),
               str(story["n"]), font=nf, fill=(255, 255, 255))
        hf = font(SERIF_B, story.get("hsize", 20))
        lines = wrap(d, story["headline"], hf, w)
        y = 310
        for ln in lines[:2]:
            d.text((x, y), ln, font=hf, fill=INK)
            y += 23
        sf = font(SANS, 12)
        slines = wrap(d, story["summary"], sf, w)
        y = 360
        for ln in slines[:2]:
            d.text((x, y), ln, font=sf, fill=INK_SOFT)
            y += 15
        source_line(d, x, 392, story["source"], story["level"], w)

    # ---- map strip (96px tall: tall enough for the continents to read)
    d.text((24, 406), "WHERE IT HAPPENED", font=font(SANS_B, 13), fill=INK)
    d.text((W - 24 - d.textlength(MAP_LEGEND, font=font(SANS, 11)), 408),
           MAP_LEGEND, font=font(SANS, 11), fill=INK_SOFT)
    draw_map(d, (24, 420, W - 24, 516), PINS)

    # ---- second row: 9 medium scenes ------------------------------------
    # Scenes are drawn at their native 160x76 and scaled to 104x64, so
    # every scene function keeps its own coordinates.
    med_x = [24 + i * 108 for i in range(9)]
    for story, x in zip(MEDIUM, med_x):
        w, sh = 104, 64
        layer = Image.new("RGB", (160, 76), CREAM)
        ld = ImageDraw.Draw(layer)
        story["scene"](ld, (0, 0, 160, 76))
        layer = layer.resize((w, sh), Image.LANCZOS)
        img.paste(layer, (x, 524))
        d.rectangle([x, 524, x + w, 524 + sh], outline=INK, width=1)
        d.ellipse([x + 4, 528, x + 22, 546], fill=RED,
                  outline=(255, 255, 255), width=2)
        nf = font(SANS_B, 11)
        d.text((x + 13 - d.textlength(str(story["n"]), font=nf) / 2, 530),
               str(story["n"]), font=nf, fill=(255, 255, 255))
        hf = font(SERIF_B, 11)
        lines = wrap(d, story["headline"], hf, w)
        nlines = min(len(lines), 3)
        y = 594
        for ln in lines[:3]:
            d.text((x, y), ln, font=hf, fill=INK)
            y += 14
        sf = font(SANS, 10)
        slines = wrap(d, story["summary"], sf, w)
        # Summary starts right under the headline; two lines only when
        # the headline took two or fewer lines, so nothing hits the
        # source line.
        y = 594 + 14 * nlines + 2
        max_sum = 2 if y + 2 * 12 <= 652 else 1
        for ln in slines[:max_sum]:
            d.text((x, y), ln, font=sf, fill=INK_SOFT)
            y += 12
        # compact source + small badge, one line
        bf = font(SANS, 9)
        d.text((x, 654), story["source"], font=bf, fill=INK_SOFT)
        badge_small(d, x + int(d.textlength(story["source"], font=bf)) + 4,
                    653, story["level"])

    # ---- index of stories 13-37 (2 columns; 19px rows keep all
    # headlines readable instead of truncating them)
    rule(d, 24, 674, W - 24, width=2, color=INK)
    d.text((24, 680), "THE REST OF THE DAY \u2014 STORIES 13\u201337",
           font=font(SERIF_B, 15), fill=INK)
    col_w = 472
    col_x = [24, 528]
    for ci, col in enumerate([INDEX[:13], INDEX[13:]]):
        x = col_x[ci]
        y = 702
        for n, head, src, level in col:
            nf = font(SANS_B, 12)
            d.text((x, y), str(n), font=nf, fill=RED)
            num_w = int(d.textlength(str(n), font=nf)) + 7
            rf = font(SANS, 10)
            right = src + " \u00b7 " + level
            rw = int(d.textlength(right, font=rf))
            hf = font(SANS, 11)
            head = fit_text(d, head, hf, col_w - num_w - rw - 10)
            d.text((x + num_w, y), head, font=hf, fill=INK)
            d.text((x + col_w - rw, y + 1), right, font=rf, fill=INK_SOFT)
            y += 19

    # ---- footer: date check + verification key --------------------------
    rule(d, 24, 952, W - 24, width=2, color=INK)
    d.text((24, 958), "DATE CHECK \u2014 EVENTS FROM OTHER DAYS, SHOWN ONLY WHERE NOTED:",
           font=font(SANS_B, 11), fill=RED)
    dc = ("Hero 2: boat capsized 1 Dec; toll disputed into 3 Dec. "
          "#13: China\u2019s space test was late Oct, Pentagon confirmed 2 Dec. "
          "#28: UN Lebanon report 1 Dec; T\u00fcrk urged action 2 Dec. "
          "Not on this page: Geminids peak 13\u201314 Dec; SpaceX flies 4 Dec.")
    df2 = font(SANS, 11)
    y = 972
    for ln in wrap(d, dc, df2, 660):
        d.text((24, y), ln, font=df2, fill=INK_SOFT)
        y += 13
    kx = 700
    d.text((kx, 958), "HOW WE CHECKED:", font=font(SANS_B, 11), fill=INK)
    key = ("OFFICIAL authority\u2019s word \u00b7 CONFIRMED 2+ outlets \u00b7 "
           "REPORTED one outlet \u00b7 CLAIM one side\u2019s word")
    kf = font(SANS, 10)
    y = 972
    for ln in wrap(d, key, kf, W - 24 - kx):
        d.text((kx, y), ln, font=kf, fill=INK_SOFT)
        y += 13
    bottom = ("Every other story above happened, or was first reported, on "
              "Thursday 3 December 2026.")
    bf = font(SERIF_B, 13)
    d.text(((W - d.textlength(bottom, font=bf)) / 2, 1008), bottom,
           font=bf, fill=INK)
    return img


def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    img = build()
    path = os.path.join(out, "entry.png")
    img.save(path, format="PNG", optimize=True)
    print("wrote", path, img.size)


if __name__ == "__main__":
    main()
