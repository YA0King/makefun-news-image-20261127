#!/usr/bin/env python3
"""Draw the 11-27 news broadsheet: one page, one day, 37 stories.

Layout, 1024x1024 on cream paper with a Didone masthead:
  masthead + one-line news summary, a six-number strip with the
  figures centred, a dark UTC timeline bar, three hero stories
  with tall vector scenes, ten cards each with a readable
  illustration, and an ALSO list with the world map beside it
  (pins 1-13) plus a DATE CHECK footer.

Run it as:  python3 render_v4.py [stories.json] [out.png]
(v4: NZ coalition lead hero, Black Friday + Bill 21 heroes)
It is fully deterministic -- the same stories file and the same
land-110m.geojson always produce the same PNG bytes. There is no
network access, no wall-clock read, and no unseeded randomness;
every seeded generator is created from a fixed integer.
"""
import json
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
GEO = os.path.join(HERE, "land-110m.geojson")
W, H = 1024, 1024

# ---- palette (sampled from the winning pages) ----
PAPER = (246, 241, 231)
PAPER2 = (251, 248, 240)
INK = (18, 18, 18)
RED = (168, 30, 30)
GRAY = (96, 96, 94)
RULE = (70, 70, 70)
LIGHT_RULE = (190, 182, 165)
MAP_SEA = (214, 228, 238)
MAP_LAND = (233, 224, 196)
MAP_LINE = (178, 168, 138)
WHITE = (255, 255, 255)
GOLD = (255, 200, 60)

REGION_COLORS = {
    "EUROPE": (31, 78, 156),
    "MIDDLE EAST": (176, 42, 42),
    "ASIA": (122, 79, 163),
    "AFRICA": (194, 94, 0),
    "AMERICAS": (46, 125, 50),
    "OCEANIA": (14, 122, 107),
    "GLOBAL": (90, 90, 90),
}

# ---- fonts ----
NOTO = "/usr/share/fonts/truetype/noto"
LIB = "/usr/share/fonts/truetype/liberation"
F_DISP_BLK = os.path.join(NOTO, "NotoSerifDisplay-Black.ttf")
F_DISP_B = os.path.join(NOTO, "NotoSerifDisplay-Bold.ttf")
F_DISP_I = os.path.join(NOTO, "NotoSerifDisplay-Italic.ttf")
F_SERIF = os.path.join(NOTO, "NotoSerif-Regular.ttf")
F_SERIF_B = os.path.join(NOTO, "NotoSerif-Bold.ttf")
F_SANS_B = os.path.join(LIB, "LiberationSans-Bold.ttf")
F_SANS = os.path.join(LIB, "LiberationSans-Regular.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(canvas, text, face, max_w):
    """Greedy word wrap measured in pixels; returns the line list."""
    pieces = text.split()
    out_lines = []
    current = ""
    for piece in pieces:
        candidate = (current + " " + piece).strip()
        if canvas.textlength(candidate, font=face) <= max_w:
            current = candidate
        else:
            if current:
                out_lines.append(current)
            current = piece
    if current:
        out_lines.append(current)
    return out_lines


def draw_lines(canvas, lines, x, y, face, fill, leading):
    """Draw each line in turn, advancing y by the line height."""
    cursor = y
    for line in lines:
        canvas.text((x, cursor), line, font=face, fill=fill)
        cursor += leading
    return cursor


def trunc_lines(lines, max_lines, max_w, canvas, face):
    """Cap the line list at max_lines, adding an ellipsis to the last
    line when anything was cut away."""
    if len(lines) <= max_lines:
        return lines
    kept = lines[:max_lines]
    tail = kept[-1]
    while tail and canvas.textlength(tail + " …", font=face) > max_w:
        tail = tail.rsplit(" ", 1)[0] if " " in tail else tail[:-1]
    kept[-1] = (tail + " …").strip()
    return kept


def status_badge(story):
    """Confidence badge, derived honestly from the outlet list:
    two or more named outlets -> CONFIRMED, a single outlet ->
    REPORTED."""
    outlets = [part for part in story["source"].split("·")
               if part.strip()]
    if len(outlets) >= 2:
        return "CONFIRMED", (14, 122, 107)
    return "REPORTED", (194, 94, 0)


def parse_hhmm(stamp):
    """Turn an 'HH:MM' stamp into minutes after midnight, else None."""
    try:
        hours, minutes = stamp.split(":")
        return int(hours) * 60 + int(minutes)
    except Exception:
        return None


def parse_day(date_str):
    """Turn 'Thursday 26 November 2026' into (weekday abbr, day number)."""
    import datetime
    try:
        parsed = datetime.datetime.strptime(date_str, "%A %d %B %Y")
        return parsed.strftime("%a").upper(), parsed.timetuple().tm_yday
    except Exception:
        return "WED", 329


# ---------------------------------------------------------------- scenes
def night_sky(canvas, x, y, w, h, seed, glow_y=None):
    """Vertical night gradient with seeded stars; an optional warm
    glow sits on the horizon, clipped to the scene rectangle."""
    stops = [(13, 27, 51), (18, 38, 68), (26, 52, 88), (40, 68, 104)]
    for row in range(h):
        frac = row / max(h - 1, 1)
        seg = int(frac * 3)
        lo = stops[min(seg, 2)]
        hi = stops[min(seg + 1, 3)]
        blend = frac * 3 - seg
        shade = tuple(int(lo[k] + (hi[k] - lo[k]) * blend)
                      for k in range(3))
        canvas.line([(x, y + row), (x + w, y + row)], fill=shade)
    if glow_y is not None:
        # The raw ellipse would spill past the scene onto headlines
        # below, so it is painted through a mask cut to the scene.
        mask = Image.new("L", (w, h), 0)
        mask_draw = ImageDraw.Draw(mask)
        mask_draw.ellipse([w // 2 - 78, (glow_y - y) - 26,
                           w // 2 + 78, (glow_y - y) + 26], fill=255)
        glow = Image.new("RGB", (w, h), (176, 84, 30))
        canvas._image.paste(glow, (x, y), mask)
    rng = random.Random(seed)
    for _ in range(26):
        star_x = x + rng.randint(3, w - 3)
        star_y = y + rng.randint(3, max(4, h - 6))
        rad = rng.choice([1, 1, 2])
        canvas.ellipse([star_x, star_y, star_x + rad, star_y + rad],
                       fill=(255, 255, 255))

def draw_scene_riyadh(canvas, x, y, w, h):
    """Night view: a tower struck halfway up, fire burst, and a
    dark skyline silhouette along the bottom."""
    night_sky(canvas, x, y, w, h, seed=7, glow_y=y + h - 20)
    rng = random.Random(11)
    block_x = x + 4
    while block_x < x + w - 18:
        block_w = rng.randint(16, 30)
        block_h = rng.randint(20, 46)
        canvas.rectangle([block_x, y + h - 18 - block_h,
                          block_x + block_w, y + h - 18],
                         fill=(10, 22, 44))
        win_y = y + h - 16 - block_h + 4
        while win_y < y + h - 20:
            if rng.random() < 0.5:
                canvas.point([(block_x + 4, win_y),
                              (block_x + block_w - 5, win_y)],
                             fill=(255, 210, 110))
            win_y += 9
        block_x += block_w + 4
    tower_x = x + w // 2
    top_y, bot_y = y + 10, y + h - 18
    canvas.polygon([(tower_x - 12, top_y), (tower_x + 12, top_y),
                    (tower_x + 22, bot_y), (tower_x - 22, bot_y)],
                   fill=(216, 221, 228))
    for floor in range(7):
        stripe_y = top_y + 8 + floor * 11
        canvas.line([(tower_x - 14, stripe_y),
                     (tower_x + 14, stripe_y + 5)],
                    fill=(140, 148, 158), width=2)
    win_y = top_y + 20
    while win_y < bot_y - 6:
        canvas.point([(tower_x - 6, win_y), (tower_x + 6, win_y)],
                     fill=(255, 220, 120))
        win_y += 10
    burst_x, burst_y = tower_x + 20, top_y + 52
    for rad, colour in ((16, (255, 120, 20)), (11, (255, 176, 32)),
                        (6, (255, 230, 120))):
        canvas.ellipse([burst_x - rad, burst_y - rad,
                        burst_x + rad, burst_y + rad], fill=colour)
    for deg in range(0, 360, 30):
        ang = math.radians(deg)
        canvas.line([(burst_x, burst_y),
                     (burst_x + 22 * math.cos(ang),
                      burst_y + 22 * math.sin(ang))],
                    fill=(255, 176, 32), width=2)
    for off_x, off_y in ((-52, -14), (-38, -22), (-24, -10)):
        px, py = tower_x + off_x, top_y + 30 + off_y
        canvas.ellipse([px - 2, py, px + 2, py], fill=(255, 255, 255))
    canvas.rectangle([x, y + h - 18, x + w, y + h], fill=(16, 32, 60))


def draw_scene_solomons(canvas, x, y, w, h, polys):
    """Pacific mini-map: south-east Australia plus the Solomons,
    with a dashed route and a 'NO FOREIGN BASES' callout box."""
    layer = Image.new("RGB", (w, h), (206, 224, 234))
    layer_draw = ImageDraw.Draw(layer)
    west, east, south, north = 140.0, 166.0, -40.0, -4.0

    def project(lon, lat):
        px = (lon - west) / (east - west) * w
        py = (north - lat) / (north - south) * h
        return px, py

    for ring in polys:
        outline = [project(lon, lat) for lon, lat in ring]
        if len(outline) >= 3:
            layer_draw.polygon(outline, fill=(232, 222, 192),
                               outline=(170, 160, 130))
    canvas._image.paste(layer, (x, y))
    canberra = project(149.13, -35.28)
    honiara = project(159.97, -9.65)
    start = (x + canberra[0], y + canberra[1])
    end = (x + honiara[0], y + honiara[1])
    segments = 24
    for i in range(0, segments, 2):
        t0, t1 = i / segments, (i + 1) / segments
        layer_draw_line = (
            (start[0] + (end[0] - start[0]) * t0,
             start[1] + (end[1] - start[1]) * t0),
            (start[0] + (end[0] - start[0]) * t1,
             start[1] + (end[1] - start[1]) * t1))
        canvas.line([layer_draw_line[0], layer_draw_line[1]],
                    fill=(176, 42, 42), width=2)
    for lon, lat, label, off_x, off_y in (
            (149.13, -35.28, "CANBERRA", 10, -4),
            (159.97, -9.65, "HONIARA", -58, -4)):
        px, py = x + project(lon, lat)[0], y + project(lon, lat)[1]
        canvas.ellipse([px - 5, py - 5, px + 5, py + 5], fill=RED,
                       outline=WHITE, width=2)
        canvas.text((px + off_x, py + off_y), label,
                    font=font(F_SANS_B, 9), fill=INK)
    box_x, box_y = x + w - 138, y + h - 30
    canvas.rectangle([box_x, box_y, box_x + 130, box_y + 22], fill=WHITE,
                     outline=RED, width=2)
    canvas.text((box_x + 7, box_y + 5), "NO FOREIGN BASES",
                font=font(F_SANS_B, 10), fill=RED)


def draw_scene_shenzhou(canvas, x, y, w, h):
    """Night launch: a rocket climbing off the pad, flame below it
    and smoke puffs drifting to either side. No time badge is drawn
    here -- the 00:18 UTC stamp belonged to the 2026-11-25 launch
    and would be wrong on this page."""
    night_sky(canvas, x, y, w, h, seed=23, glow_y=y + h - 16)
    mid_x = x + w // 2
    canvas.rectangle([x, y + h - 14, x + w, y + h], fill=(24, 28, 34))
    canvas.rectangle([mid_x - 34, y + int(h * 0.26), mid_x - 28,
                      y + h - 14], fill=(90, 96, 104))
    canvas.rectangle([mid_x + 28, y + int(h * 0.38), mid_x + 34,
                      y + h - 14], fill=(90, 96, 104))
    for puff_x, puff_frac, puff_r in ((-26, 0.84, 13), (26, 0.88, 15),
                                      (0, 0.92, 17)):
        puff_y = y + int(h * puff_frac)
        canvas.ellipse([mid_x + puff_x - puff_r, puff_y - puff_r,
                        mid_x + puff_x + puff_r, puff_y + puff_r],
                       fill=(190, 195, 200))
    nose_y = y + int(h * 0.24)
    base_y = y + int(h * 0.72)
    canvas.polygon([(mid_x - 9, base_y), (mid_x + 9, base_y),
                    (mid_x, y + h - 2)], fill=(255, 140, 20))
    canvas.polygon([(mid_x - 5, base_y), (mid_x + 5, base_y),
                    (mid_x, y + h - 12)], fill=(255, 220, 60))
    canvas.rectangle([mid_x - 11, nose_y, mid_x + 11, base_y],
                     fill=(235, 238, 242))
    canvas.polygon([(mid_x - 11, nose_y), (mid_x + 11, nose_y),
                    (mid_x, y + 10)], fill=(200, 40, 40))
    canvas.polygon([(mid_x - 11, base_y - 14), (mid_x - 25, base_y + 2),
                    (mid_x - 11, base_y)], fill=(200, 40, 40))
    canvas.polygon([(mid_x + 11, base_y - 14), (mid_x + 25, base_y + 2),
                    (mid_x + 11, base_y)], fill=(200, 40, 40))
    canvas.ellipse([mid_x - 5, nose_y + 12, mid_x + 5, nose_y + 22],
                   fill=(120, 190, 230), outline=(60, 60, 60))


def draw_scene_refinery(canvas, x, y, w, h):
    """Sunset refinery: orange sky, low sun, dark distillation
    towers, storage tanks and a flare flame. Used for the Jazan
    hero and the Bangkok card (same motif, different story)."""
    stops = [(58, 26, 10), (140, 58, 12), (214, 110, 22),
             (250, 176, 66)]
    for row in range(h):
        frac = row / max(h - 1, 1)
        seg = int(frac * 3)
        lo = stops[min(seg, 2)]
        hi = stops[min(seg + 1, 3)]
        blend = frac * 3 - seg
        shade = tuple(int(lo[k] + (hi[k] - lo[k]) * blend)
                      for k in range(3))
        canvas.line([(x, y + row), (x + w, y + row)], fill=shade)
    sun_x = x + int(w * 0.56)
    sun_y = y + int(h * 0.46)
    sun_r = max(12, int(h * 0.22))
    canvas.ellipse([sun_x - sun_r, sun_y - sun_r,
                    sun_x + sun_r, sun_y + sun_r],
                   fill=(255, 214, 110))
    canvas.rectangle([x, y + h - 10, x + w, y + h], fill=(24, 16, 12))
    for frac_x, frac_w, frac_h, shade in (
            (0.10, 0.10, 0.62, (48, 34, 22)),
            (0.26, 0.13, 0.80, (58, 42, 26)),
            (0.46, 0.09, 0.55, (48, 34, 22))):
        bx = x + int(w * frac_x)
        bw = int(w * frac_w)
        th = int(h * frac_h)
        canvas.polygon([(bx, y + h - 10 - th),
                        (bx + bw, y + h - 10 - th),
                        (bx + bw + 4, y + h - 10),
                        (bx - 4, y + h - 10)], fill=shade)
        for ring in range(3):
            ry = y + h - 10 - th + 8 + ring * max(4, th // 3)
            canvas.line([(bx, ry), (bx + bw, ry)],
                        fill=(140, 100, 70), width=1)
        for win in range(3):
            wy = y + h - 10 - th + 14 + win * max(6, th // 4)
            canvas.point([(bx + 3, wy), (bx + bw - 4, wy)],
                         fill=(255, 210, 110))
    for frac_x in (0.62, 0.80):
        tx = x + int(w * frac_x)
        tw = int(w * 0.14)
        th = int(h * 0.30)
        canvas.rectangle([tx, y + h - 10 - th, tx + tw, y + h - 10],
                         fill=(40, 28, 18))
        canvas.ellipse([tx, y + h - 10 - th - 6,
                        tx + tw, y + h - 10 - th + 6],
                       fill=(52, 36, 22))
    flame_x = x + int(w * 0.26) + int(w * 0.13) // 2
    flame_y = y + h - 10 - int(h * 0.80)
    for rad, colour in ((12, (255, 120, 20)), (8, (255, 176, 32)),
                        (4, (255, 230, 120))):
        canvas.ellipse([flame_x - rad, flame_y - rad,
                        flame_x + rad, flame_y + rad], fill=colour)
    rng = random.Random(5)
    for i in range(3):
        px = flame_x + 16 + i * 12
        py = flame_y - 6 - i * 6
        pr = 6 + i * 2
        if py - pr < y + 2:
            py = y + 2 + pr
        canvas.ellipse([px - pr, py - pr, px + pr, py + pr],
                       fill=(120, 110, 105))
        if rng.random() < 0.5:
            canvas.ellipse([px - pr // 2, py - pr // 2,
                            px + pr // 2, py + pr // 2],
                           fill=(140, 130, 122))


def draw_scene_rate_chart(canvas, x, y, w, h):
    """Rate chart: pale grid, ascending steel-blue bars, a bold red
    rising line and a big 3.25% label. Used for the Seoul hero."""
    canvas.rectangle([x, y, x + w, y + h], fill=(251, 248, 240))
    for i in range(1, 5):
        gy = y + h * i / 5
        canvas.line([(x + 8, gy), (x + w - 8, gy)],
                    fill=(228, 222, 208), width=1)
    bars = 7
    bw = (w - 24) / bars
    for i in range(bars):
        bh = h * (0.18 + 0.09 * i)
        bx = x + 12 + i * bw
        shade = (168, 30, 30) if i == bars - 1 else (31, 78, 156)
        canvas.rectangle([bx + 2, y + h - 10 - bh,
                          bx + bw - 2, y + h - 10], fill=shade)
    points = [(x + 12 + i * bw + bw / 2,
               y + h - 10 - h * (0.22 + 0.09 * i))
              for i in range(bars)]
    for start, end in zip(points, points[1:]):
        canvas.line([start, end], fill=RED, width=3)
    for px, py in points:
        canvas.ellipse([px - 3, py - 3, px + 3, py + 3],
                       fill=RED, outline=WHITE, width=1)
    last_x, last_y = points[-1]
    canvas.polygon([(last_x - 8, last_y + 2), (last_x + 6, last_y - 8),
                    (last_x + 6, last_y + 8)], fill=RED)
    f_big = font(F_SANS_B, 30)
    canvas.text((x + 12, y + 6), "3.25%", font=f_big, fill=RED)
    f_small = font(F_SANS_B, 10)
    canvas.text((x + 12, y + 40), "BASE RATE · 5–2 VOTE",
                font=f_small, fill=INK)


def draw_scene_port(canvas, x, y, w, h):
    """Dusk container port: a blue-to-amber sky, a gantry crane over
    stacked containers and a cargo ship at the quay. The tariffs hero."""
    stops = [(24, 38, 66), (52, 74, 108), (140, 96, 62), (232, 150, 70)]
    for row in range(h):
        frac = row / max(h - 1, 1)
        seg = int(frac * 3)
        lo = stops[min(seg, 2)]
        hi = stops[min(seg + 1, 3)]
        blend = frac * 3 - seg
        shade = tuple(int(lo[k] + (hi[k] - lo[k]) * blend)
                      for k in range(3))
        canvas.line([(x, y + row), (x + w, y + row)], fill=shade)
    # low sun over the water
    sun_x, sun_y = x + int(w * 0.74), y + int(h * 0.52)
    sun_r = max(9, int(h * 0.13))
    canvas.ellipse([sun_x - sun_r, sun_y - sun_r,
                    sun_x + sun_r, sun_y + sun_r], fill=(255, 214, 110))
    # gantry crane, dark against the sky
    leg_l = x + int(w * 0.36)
    leg_r = x + int(w * 0.60)
    canvas.rectangle([leg_l, y + 8, leg_l + 6, y + h - 10],
                     fill=(28, 32, 40))
    canvas.rectangle([leg_r, y + 8, leg_r + 6, y + h - 10],
                     fill=(28, 32, 40))
    canvas.rectangle([leg_l - 8, y + 8, leg_r + 14, y + 16],
                     fill=(28, 32, 40))
    canvas.rectangle([leg_r - 4, y + 10, x + int(w * 0.90), y + 14],
                     fill=(28, 32, 40))
    # cable and a container being lowered between the legs
    hook_x = x + int(w * 0.52)
    canvas.line([(hook_x, y + 16), (hook_x, y + int(h * 0.50))],
                fill=(28, 32, 40), width=2)
    canvas.rectangle([hook_x - 16, y + int(h * 0.50),
                      hook_x + 16, y + int(h * 0.50) + 12],
                     fill=(176, 42, 42), outline=(120, 20, 20))
    # container stacks on the quay (left)
    cols = [(176, 42, 42), (31, 78, 156), (194, 94, 0), (46, 125, 50)]
    for col_i, (fx, levels) in enumerate(((0.03, 3), (0.16, 2))):
        cx = x + int(w * fx)
        cw = int(w * 0.11)
        for lvl in range(levels):
            cy = y + h - 10 - (lvl + 1) * 13
            canvas.rectangle([cx, cy, cx + cw, cy + 12],
                             fill=cols[(col_i + lvl) % 4],
                             outline=(20, 20, 20))
    # cargo ship at the quay (right)
    hull_y = y + h - 34
    canvas.rectangle([x + int(w * 0.54), hull_y,
                      x + int(w * 0.97), y + h - 10],
                     fill=(20, 30, 44))
    for i, col in enumerate((cols[1], cols[2], cols[0])):
        cx = x + int(w * (0.57 + i * 0.12))
        canvas.rectangle([cx, hull_y - 12, cx + int(w * 0.10), hull_y - 1],
                         fill=col, outline=(20, 20, 20))
    canvas.rectangle([x + int(w * 0.93), hull_y - 26,
                      x + int(w * 0.97), hull_y - 1],
                     fill=(230, 230, 220))
    # quay strip
    canvas.rectangle([x, y + h - 10, x + w, y + h], fill=(24, 32, 46))


# ---------------------------------------------------------------- mini scenes
def _mini_fire(canvas, x, y, w, h, seed, rng):
    """Fireball rising off the bottom edge, clipped to the strip."""
    night_sky(canvas, x, y, w, h, seed=seed + 1, glow_y=y + h - 6)
    centre = w // 2
    for radius, colour in ((h // 2, (255, 120, 20)),
                           (h // 3, (255, 176, 32)),
                           (h // 5, (255, 230, 120))):
        # A raw ellipse would bleed onto the card headline below,
        # so each dome is painted through its own mask.
        mask = Image.new("L", (w, h), 0)
        mask_draw = ImageDraw.Draw(mask)
        mask_draw.ellipse([centre - radius, h - 4 - radius,
                           centre + radius, h - 4 + radius], fill=255)
        disc = Image.new("RGB", (w, h), colour)
        canvas._image.paste(disc, (x, y), mask)
    canvas.rectangle([x, y + h - 5, x + w, y + h], fill=(16, 32, 60))


def _mini_sea(canvas, x, y, w, h, seed, rng):
    """Ship hull and mast on a flat sea with three wave lines,
    a fire burst above the bow and a spiked mine in the water."""
    canvas.rectangle([x, y, x + w, y + h], fill=(206, 224, 234))
    for i in range(3):
        wave_y = y + h * (0.35 + i * 0.22)
        canvas.line([(x, wave_y), (x + w, wave_y)],
                    fill=(90, 140, 180), width=2)
    mid = x + w // 2
    canvas.polygon([(mid - w * 0.28, y + h * 0.62),
                    (mid + w * 0.28, y + h * 0.62),
                    (mid + w * 0.2, y + h * 0.85),
                    (mid - w * 0.2, y + h * 0.85)], fill=(40, 60, 90))
    canvas.rectangle([mid - 4, y + h * 0.2, mid + 14, y + h * 0.62],
                     fill=(40, 60, 90))
    burst_x, burst_y = mid + int(w * 0.30), y + int(h * 0.26)
    for radius, colour in ((8, (255, 120, 20)), (5, (255, 176, 32)),
                           (3, (255, 230, 120))):
        canvas.ellipse([burst_x - radius, burst_y - radius,
                        burst_x + radius, burst_y + radius],
                       fill=colour)
    mine_x, mine_y = x + int(w * 0.16), y + int(h * 0.58)
    canvas.ellipse([mine_x - 5, mine_y - 5, mine_x + 5, mine_y + 5],
                   fill=(20, 20, 20))
    for deg in range(0, 360, 45):
        ang = math.radians(deg)
        canvas.line([(mine_x, mine_y),
                     (mine_x + 8 * math.cos(ang),
                      mine_y + 8 * math.sin(ang))],
                    fill=(20, 20, 20), width=1)


def _mini_rocket(canvas, x, y, w, h, seed, rng):
    """Small rocket with a flame, against the night sky."""
    night_sky(canvas, x, y, w, h, seed=seed + 2, glow_y=y + h - 4)
    mid = x + w // 2
    canvas.polygon([(mid - 4, y + h * 0.55), (mid + 4, y + h * 0.55),
                    (mid, y + h - 2)], fill=(255, 140, 20))
    canvas.rectangle([mid - 5, y + h * 0.18, mid + 5, y + h * 0.55],
                     fill=(235, 238, 242))
    canvas.polygon([(mid - 5, y + h * 0.18), (mid + 5, y + h * 0.18),
                    (mid, y + 2)], fill=(200, 40, 40))
    canvas.rectangle([x, y + h - 4, x + w, y + h], fill=(24, 28, 34))


def _mini_court(canvas, x, y, w, h, seed, rng):
    """Courtroom: three columns under a beam, on a plinth."""
    canvas.rectangle([x, y, x + w, y + h], fill=(233, 224, 196))
    for i in range(3):
        col_x = x + w * (0.22 + i * 0.28)
        canvas.rectangle([col_x - 3, y + h * 0.25, col_x + 3,
                          y + h * 0.85], fill=(120, 100, 70))
    canvas.rectangle([x + w * 0.08, y + h * 0.15, x + w * 0.92,
                      y + h * 0.25], fill=(90, 75, 50))
    canvas.rectangle([x + w * 0.08, y + h * 0.85, x + w * 0.92,
                      y + h * 0.95], fill=(90, 75, 50))


def _mini_deal(canvas, x, y, w, h, seed, rng):
    """Signed document: a page with three lines and a red seal,
    under an arc of small gold stars (a summit deal)."""
    canvas.rectangle([x, y, x + w, y + h], fill=(214, 228, 238))
    for i in range(5):
        ang = math.pi * (0.15 + 0.7 * i / 4)
        star_x = x + w * 0.5 + (w * 0.38) * math.cos(ang)
        star_y = y + h * 0.14 - (h * 0.06) * math.sin(ang)
        canvas.ellipse([star_x - 2, star_y - 2, star_x + 2,
                        star_y + 2], fill=(255, 200, 60))
    canvas.rectangle([x + w * 0.3, y + h * 0.2, x + w * 0.7,
                      y + h * 0.8], fill=WHITE, outline=(31, 78, 156),
                     width=2)
    for i in range(3):
        line_y = y + h * (0.32 + i * 0.16)
        canvas.line([(x + w * 0.36, line_y), (x + w * 0.64, line_y)],
                    fill=(31, 78, 156), width=2)
    canvas.ellipse([x + w * 0.58, y + h * 0.6, x + w * 0.68,
                    y + h * 0.72], fill=RED)


def _mini_chart(canvas, x, y, w, h, seed, rng):
    """Rising red line chart over ascending bars, with an arrowhead
    at the top end."""
    canvas.rectangle([x, y, x + w, y + h], fill=(251, 248, 240))
    for i in range(5):
        bar_x = x + 10 + i * (w - 20) / 5
        bar_h = h * (0.20 + 0.12 * i)
        canvas.rectangle([bar_x, y + h - 6 - bar_h,
                          bar_x + (w - 20) / 5 - 4, y + h - 6],
                         fill=(180, 200, 220))
    canvas.line([(x + 4, y + h - 6), (x + w - 4, y + h - 6)], fill=INK,
                width=2)
    canvas.line([(x + 4, y + h - 6), (x + 4, y + 4)], fill=INK, width=2)
    points = [(x + 6 + i * (w - 12) / 4, y + h * (0.86 - 0.14 * i))
              for i in range(5)]
    for start, end in zip(points, points[1:]):
        canvas.line([start, end], fill=RED, width=3)
    last_x, last_y = points[-1]
    canvas.polygon([(last_x - 7, last_y + 3), (last_x + 5, last_y - 6),
                    (last_x + 5, last_y + 8)], fill=RED)


def _mini_flag(canvas, x, y, w, h, seed, rng):
    """Flag on a pole above a row of small dots (a crowd)."""
    canvas.rectangle([x, y, x + w, y + h], fill=(233, 224, 196))
    canvas.line([(x + w * 0.2, y + 3), (x + w * 0.2, y + h - 3)],
                fill=INK, width=2)
    canvas.polygon([(x + w * 0.2, y + 3), (x + w * 0.75, y + h * 0.25),
                    (x + w * 0.2, y + h * 0.5)], fill=RED)
    for i in range(6):
        dot_x = x + w * (0.15 + 0.13 * i)
        canvas.ellipse([dot_x - 3, y + h - 9, dot_x + 3, y + h - 3],
                       fill=(40, 60, 90))


def _mini_burst(canvas, x, y, w, h, seed, rng):
    """Starburst: rays out of a bright centre on the night sky."""
    night_sky(canvas, x, y, w, h, seed=seed + 3)
    mid_x, mid_y = x + w // 2, y + h // 2
    for deg in range(0, 360, 30):
        ang = math.radians(deg)
        canvas.line([(mid_x, mid_y),
                     (mid_x + h * 0.45 * math.cos(ang),
                      mid_y + h * 0.45 * math.sin(ang))],
                    fill=(255, 176, 32), width=2)
    canvas.ellipse([mid_x - 6, mid_y - 6, mid_x + 6, mid_y + 6],
                   fill=(255, 230, 120))


def _mini_forest(canvas, x, y, w, h, seed, rng):
    """Five pine triangles of staggered heights on brown ground."""
    canvas.rectangle([x, y, x + w, y + h], fill=(206, 224, 200))
    for i in range(5):
        tree_x = x + w * (0.12 + i * 0.19)
        tree_h = h * (0.4 + 0.12 * ((i * 7) % 3))
        canvas.polygon([(tree_x, y + h - tree_h),
                        (tree_x - 7, y + h - 8),
                        (tree_x + 7, y + h - 8)], fill=(46, 125, 50))
    canvas.rectangle([x, y + h - 8, x + w, y + h], fill=(90, 75, 50))


def _mini_train(canvas, x, y, w, h, seed, rng):
    """Front of a train above a rail line."""
    canvas.rectangle([x, y, x + w, y + h], fill=(214, 228, 238))
    mid = x + w // 2
    canvas.rounded_rectangle([mid - w * 0.2, y + h * 0.15,
                              mid + w * 0.2, y + h * 0.9], radius=4,
                             fill=(31, 78, 156))
    canvas.rectangle([mid - w * 0.13, y + h * 0.25, mid + w * 0.13,
                      y + h * 0.45], fill=WHITE)
    canvas.line([(x + 4, y + h - 4), (x + w - 4, y + h - 4)], fill=INK,
                width=2)


def _mini_city(canvas, x, y, w, h, seed, rng):
    """Night skyline: seeded blocks of random width and height."""
    night_sky(canvas, x, y, w, h, seed=seed + 4, glow_y=y + h - 4)
    block_x = x + 3
    while block_x < x + w - 10:
        block_w = rng.randint(8, 16)
        block_h = rng.randint(int(h * 0.3), int(h * 0.7))
        canvas.rectangle([block_x, y + h - 4 - block_h,
                          block_x + block_w, y + h - 4],
                         fill=(10, 22, 44))
        block_x += block_w + 3
    canvas.rectangle([x, y + h - 4, x + w, y + h], fill=(16, 32, 60))


def _mini_drone(canvas, x, y, w, h, seed, rng):
    """Drone strike at night: a quadcopter silhouette above an
    explosion burst over a rooftop."""
    night_sky(canvas, x, y, w, h, seed=seed + 5, glow_y=y + h - 6)
    mid = x + w // 2
    canvas.rectangle([x + int(w * 0.15), y + h - 30,
                      x + int(w * 0.85), y + h - 14],
                     fill=(10, 22, 44))
    canvas.rectangle([x, y + h - 14, x + w, y + h], fill=(16, 32, 60))
    burst_x, burst_y = mid, y + int(h * 0.32)
    for rad, colour in ((16, (255, 120, 20)), (11, (255, 176, 32)),
                        (6, (255, 230, 120))):
        canvas.ellipse([burst_x - rad, burst_y - rad,
                        burst_x + rad, burst_y + rad], fill=colour)
    for deg in range(0, 360, 45):
        ang = math.radians(deg)
        canvas.line([(burst_x, burst_y),
                     (burst_x + 20 * math.cos(ang),
                      burst_y + 20 * math.sin(ang))],
                    fill=(255, 176, 32), width=2)
    drone_x, drone_y = mid, y + int(h * 0.15)
    canvas.rectangle([drone_x - 8, drone_y - 3, drone_x + 8,
                      drone_y + 3], fill=(220, 225, 230))
    canvas.line([(drone_x - 14, drone_y), (drone_x + 14, drone_y)],
                fill=(220, 225, 230), width=2)
    for rotor_x in (drone_x - 14, drone_x + 14):
        canvas.ellipse([rotor_x - 6, drone_y - 5, rotor_x + 6,
                        drone_y + 1], fill=(180, 185, 190))
    canvas.ellipse([drone_x - 2, drone_y - 2, drone_x + 2,
                    drone_y + 2], fill=(255, 60, 60))


def _mini_blast(canvas, x, y, w, h, seed, rng):
    """Missile blast over a shopping centre: dusk sky, a wide
    building with lit windows, and a big explosion above it."""
    canvas.rectangle([x, y, x + w, y + int(h * 0.55)],
                     fill=(25, 35, 65))
    canvas.rectangle([x, y + int(h * 0.55), x + w, y + int(h * 0.70)],
                     fill=(200, 110, 40))
    canvas.rectangle([x, y + int(h * 0.70), x + w, y + h],
                     fill=(24, 28, 34))
    build_x = x + int(w * 0.18)
    build_w = int(w * 0.64)
    build_top = y + int(h * 0.48)
    canvas.rectangle([build_x, build_top, build_x + build_w,
                      y + h - 6], fill=(10, 22, 44))
    for win_x in range(build_x + 8, build_x + build_w - 8, 16):
        for win_y in (build_top + 8, build_top + 20):
            canvas.rectangle([win_x, win_y, win_x + 7, win_y + 6],
                             fill=(255, 210, 110))
    burst_x, burst_y = x + w // 2, y + int(h * 0.26)
    for rad, colour in ((18, (255, 120, 20)), (12, (255, 176, 32)),
                        (7, (255, 230, 120))):
        canvas.ellipse([burst_x - rad, burst_y - rad,
                        burst_x + rad, burst_y + rad], fill=colour)
    for deg in range(0, 360, 30):
        ang = math.radians(deg)
        canvas.line([(burst_x, burst_y),
                     (burst_x + 24 * math.cos(ang),
                      burst_y + 24 * math.sin(ang))],
                    fill=(255, 176, 32), width=2)
    for off_x, off_y, rad in ((-26, -8, 7), (24, -12, 8),
                              (-14, -16, 6)):
        px, py = burst_x + off_x, burst_y + off_y
        canvas.ellipse([px - rad, py - rad, px + rad, py + rad],
                       fill=(120, 110, 105))


def _mini_refinery(canvas, x, y, w, h, seed, rng):
    """Refinery at sunset (the hero painter, reused at card size)."""
    draw_scene_refinery(canvas, x, y, w, h)


def _mini_ballot(canvas, x, y, w, h, seed, rng):
    """Delayed election: a ballot box with a paper slip, and a
    calendar page reading NOV 2028."""
    canvas.rectangle([x, y, x + w, y + h], fill=(233, 224, 196))
    box_x, box_y = x + int(w * 0.16), y + int(h * 0.32)
    box_w, box_h = int(w * 0.34), int(h * 0.52)
    canvas.polygon([(box_x + box_w // 2 - 6, box_y - 8),
                    (box_x + box_w // 2 + 6, box_y - 8),
                    (box_x + box_w // 2 + 10, box_y - 26),
                    (box_x + box_w // 2 - 2, box_y - 26)],
                   fill=WHITE, outline=(31, 78, 156))
    canvas.rectangle([box_x - 6, box_y - 8, box_x + box_w + 6, box_y],
                     fill=(24, 60, 120))
    canvas.rectangle([box_x, box_y, box_x + box_w, box_y + box_h],
                     fill=(31, 78, 156))
    canvas.line([(box_x + box_w // 2 - 8, box_y - 4),
                 (box_x + box_w // 2 + 8, box_y - 4)],
                fill=WHITE, width=2)
    cal_x, cal_y = x + int(w * 0.60), y + int(h * 0.18)
    cal_w, cal_h = int(w * 0.30), int(h * 0.62)
    canvas.rectangle([cal_x, cal_y, cal_x + cal_w, cal_y + cal_h],
                     fill=WHITE, outline=INK, width=2)
    canvas.rectangle([cal_x, cal_y, cal_x + cal_w, cal_y + 14],
                     fill=RED)
    canvas.text((cal_x + 4, cal_y + 2), "NOV",
                font=font(F_SANS_B, 10), fill=WHITE)
    canvas.text((cal_x + 4, cal_y + 18), "2028",
                font=font(F_SANS_B, 16), fill=INK)


def _mini_flags(canvas, x, y, w, h, seed, rng):
    """Two allied flags on poles: light blue (Fiji) and dark blue
    with stars (Australia)."""
    canvas.rectangle([x, y, x + w, y + h], fill=(214, 228, 238))
    canvas.rectangle([x, y + h - 8, x + w, y + h], fill=(120, 140, 110))
    flag_x = x + int(w * 0.16)
    canvas.line([(flag_x, y + 8), (flag_x, y + h - 8)], fill=INK,
                width=2)
    canvas.rectangle([flag_x, y + 8, flag_x + int(w * 0.26),
                      y + int(h * 0.42)], fill=(120, 190, 230))
    canvas.rectangle([flag_x, y + 8, flag_x + int(w * 0.10),
                      y + int(h * 0.24)], fill=(31, 78, 156))
    aus_x = x + int(w * 0.58)
    canvas.line([(aus_x, y + 8), (aus_x, y + h - 8)], fill=INK,
                width=2)
    canvas.rectangle([aus_x, y + 8, aus_x + int(w * 0.26),
                      y + int(h * 0.42)], fill=(20, 40, 90))
    for frac_x, frac_y in ((0.06, 0.10), (0.16, 0.28), (0.20, 0.12)):
        star_x = aus_x + int(w * frac_x)
        star_y = y + int(h * frac_y)
        canvas.ellipse([star_x - 1, star_y - 1, star_x + 1,
                        star_y + 1], fill=WHITE)


def _mini_storm(canvas, x, y, w, h, seed, rng):
    """Nor'easter: storm clouds, driving rain, a lightning bolt,
    and a leaning power pole with a sagging wire."""
    canvas.rectangle([x, y, x + w, y + h], fill=(52, 64, 84))
    for frac_x, frac_y, rad in ((0.25, 0.22, 16), (0.55, 0.16, 20),
                                (0.80, 0.26, 14)):
        cloud_x, cloud_y = x + int(w * frac_x), y + int(h * frac_y)
        canvas.ellipse([cloud_x - rad, cloud_y - rad // 2,
                        cloud_x + rad, cloud_y + rad // 2],
                       fill=(30, 38, 54))
    for i in range(14):
        rain_x = x + 8 + i * 13
        rain_y = y + int(h * 0.35) + (i % 3) * 8
        canvas.line([(rain_x, rain_y), (rain_x - 4, rain_y + 12)],
                    fill=(170, 200, 230), width=2)
    canvas.polygon([(x + int(w * 0.62), y + int(h * 0.30)),
                    (x + int(w * 0.56), y + int(h * 0.52)),
                    (x + int(w * 0.62), y + int(h * 0.52)),
                    (x + int(w * 0.56), y + int(h * 0.74)),
                    (x + int(w * 0.68), y + int(h * 0.44)),
                    (x + int(w * 0.62), y + int(h * 0.44))],
                   fill=(255, 220, 60))
    canvas.line([(x + int(w * 0.12), y + h - 6),
                 (x + int(w * 0.16), y + int(h * 0.45))],
                fill=(20, 20, 20), width=3)
    canvas.line([(x + int(w * 0.08), y + int(h * 0.50)),
                 (x + int(w * 0.24), y + int(h * 0.50))],
                fill=(20, 20, 20), width=2)
    canvas.line([(x + int(w * 0.16), y + int(h * 0.48)),
                 (x + int(w * 0.62), y + int(h * 0.72))],
                fill=(20, 20, 20), width=1)
    canvas.rectangle([x, y + h - 6, x + w, y + h], fill=(24, 28, 34))


def _mini_missile(canvas, x, y, w, h, seed, rng):
    """Missile at a launch facility: a rocket on the pad with a
    domed building and floodlit ground."""
    night_sky(canvas, x, y, w, h, seed=seed + 6, glow_y=y + h - 6)
    mid = x + w // 2
    canvas.rectangle([x + int(w * 0.08), y + h - 34,
                      x + int(w * 0.30), y + h - 16],
                     fill=(10, 22, 44))
    canvas.ellipse([x + int(w * 0.13), y + h - 44,
                    x + int(w * 0.25), y + h - 30],
                   fill=(10, 22, 44))
    canvas.rectangle([x, y + h - 16, x + w, y + h], fill=(24, 28, 34))
    canvas.polygon([(mid - 4, y + int(h * 0.52)),
                    (mid + 4, y + int(h * 0.52)),
                    (mid, y + h - 2)], fill=(255, 140, 20))
    canvas.rectangle([mid - 5, y + int(h * 0.14), mid + 5,
                      y + int(h * 0.52)], fill=(235, 238, 242))
    canvas.polygon([(mid - 5, y + int(h * 0.14)),
                    (mid + 5, y + int(h * 0.14)),
                    (mid, y + 2)], fill=(200, 40, 40))


def _mini_balloon(canvas, x, y, w, h, seed, rng):
    """Thanksgiving parade: two big balloons drifting over a city
    street, ropes down to the handlers below."""
    canvas.rectangle([x, y, x + w, y + h], fill=(206, 224, 234))
    for frac_x, frac_y, rad in ((0.18, 0.14, 12), (0.72, 0.10, 14)):
        cx, cy = x + int(w * frac_x), y + int(h * frac_y)
        canvas.ellipse([cx - rad, cy - rad // 2, cx + rad, cy + rad // 2],
                       fill=(240, 244, 248))
    # big red balloon with a white belly stripe
    bx, by = x + int(w * 0.34), y + int(h * 0.30)
    canvas.ellipse([bx - 26, by - 18, bx + 26, by + 18],
                   fill=(200, 40, 40), outline=(140, 20, 20))
    canvas.ellipse([bx - 10, by - 18, bx + 10, by + 18],
                   fill=(255, 255, 255))
    # smaller blue balloon
    sx, sy = x + int(w * 0.74), y + int(h * 0.24)
    canvas.ellipse([sx - 16, sy - 12, sx + 16, sy + 12],
                   fill=(31, 78, 156), outline=(20, 50, 110))
    # ropes down to the street
    for rx in (bx - 14, bx + 14):
        canvas.line([(rx, by + 16), (rx - 4, y + h - 10)],
                    fill=(60, 60, 60), width=1)
    for rx in (sx - 8, sx + 8):
        canvas.line([(rx, sy + 10), (rx + 2, y + h - 10)],
                    fill=(60, 60, 60), width=1)
    # buildings on both sides of the street
    for fx, bw, bh in ((0.00, 0.13, 24), (0.87, 0.13, 30)):
        bx0 = x + int(w * fx)
        canvas.rectangle([bx0, y + h - 12 - bh, bx0 + int(w * bw),
                          y + h - 10], fill=(24, 34, 52))
    # street strip and handlers
    canvas.rectangle([x, y + h - 10, x + w, y + h], fill=(40, 52, 70))
    for i in range(7):
        dot_x = x + int(w * (0.18 + i * 0.10))
        canvas.ellipse([dot_x - 2, y + h - 9, dot_x + 2, y + h - 5],
                       fill=(255, 220, 120))


_MINI_SCENES = {"fire": _mini_fire, "sea": _mini_sea,
                "rocket": _mini_rocket, "court": _mini_court,
                "deal": _mini_deal, "chart": _mini_chart,
                "flag": _mini_flag, "burst": _mini_burst,
                "forest": _mini_forest, "train": _mini_train,
                "city": _mini_city, "drone": _mini_drone,
                "blast": _mini_blast, "refinery": _mini_refinery,
                "ballot": _mini_ballot, "flags": _mini_flags,
                "storm": _mini_storm, "missile": _mini_missile,
                "balloon": _mini_balloon}


# Card illustrations, pinned per story so each card's picture
# matches its story (the art field alone would repeat motifs).
CARD_SCENE = {4: "chart", 5: "flag", 6: "deal", 7: "chart",
              8: "deal", 9: "drone", 10: "court", 11: "flags",
              12: "burst", 13: "flag"}


def mini_scene(canvas, x, y, w, h, kind, seed):
    """Small flat vector scene for card strips and THE DAY IN EIGHT.
    The kind picks the motif from the table above; an unknown kind
    falls back to the night skyline. Everything is seeded, so the
    result is deterministic. The scene is painted on a temporary
    layer and pasted, so no glow or dome can bleed past the scene
    rectangle onto the headlines below (the v2 bleed bug)."""
    rng = random.Random(seed)
    painter = _MINI_SCENES.get(kind, _mini_city)
    layer = Image.new("RGB", (w, h), PAPER)
    layer_draw = ImageDraw.Draw(layer)
    painter(layer_draw, 0, 0, w, h, seed, rng)
    canvas._image.paste(layer, (x, y))


_KNOWN_ART = ("tower", "fire", "sea", "rocket", "court", "deal",
              "chart", "flag", "burst", "forest", "train", "city",
              "balloon")
_KEYWORD_SCENES = (("fire", "fire"), ("burn", "fire"),
                   ("blast", "burst"), ("strike", "burst"),
                   ("ship", "sea"), ("port", "sea"),
                   ("launch", "rocket"), ("space", "rocket"),
                   ("court", "court"), ("trial", "court"),
                   ("deal", "deal"), ("pact", "deal"),
                   ("sign", "deal"), ("stock", "chart"),
                   ("market", "chart"), ("forest", "forest"),
                   ("wildfire", "forest"), ("train", "train"),
                   ("metro", "train"), ("flag", "flag"),
                   ("protest", "flag"))


def scene_for(story):
    """Choose a mini-scene kind from a story's art field, or from
    keywords in its headline/body/text when no art is set."""
    art = (story.get("art") or "").lower()
    if art in _KNOWN_ART:
        return art
    haystack = ((story.get("headline") or "") + " " +
                (story.get("body") or "") + " " +
                (story.get("text") or "")).lower()
    for keyword, kind in _KEYWORD_SCENES:
        if keyword in haystack:
            return kind
    return "city"


# ---------------------------------------------------------------- icons
def icon_ship(canvas, x, y, size, colour):
    """Little ship: hull plus two stacked cabins."""
    canvas.polygon([(x, y + size * 0.55), (x + size, y + size * 0.55),
                    (x + size * 0.85, y + size * 0.85),
                    (x + size * 0.15, y + size * 0.85)], fill=colour)
    canvas.rectangle([x + size * 0.2, y + size * 0.15,
                      x + size * 0.45, y + size * 0.55], fill=colour)
    canvas.rectangle([x + size * 0.55, y + size * 0.3,
                      x + size * 0.8, y + size * 0.55], fill=colour)


def icon_flame(canvas, x, y, size, colour):
    """Flame silhouette with a gold inner ellipse."""
    canvas.polygon([(x + size * 0.5, y),
                    (x + size * 0.85, y + size * 0.55),
                    (x + size * 0.65, y + size * 0.55),
                    (x + size * 0.8, y + size * 0.85),
                    (x + size * 0.2, y + size * 0.85),
                    (x + size * 0.35, y + size * 0.55),
                    (x + size * 0.15, y + size * 0.55)], fill=colour)
    canvas.ellipse([x + size * 0.35, y + size * 0.6,
                    x + size * 0.65, y + size * 0.9], fill=(255, 200, 60))


def icon_chart_down(canvas, x, y, size, colour):
    """Falling line chart: axes plus a red zig-zag."""
    canvas.line([(x, y + size * 0.85), (x + size, y + size * 0.85)],
                fill=colour, width=2)
    canvas.line([(x, y + size * 0.85), (x, y + size * 0.1)],
                fill=colour, width=2)
    canvas.line([(x + size * 0.1, y + size * 0.25),
                 (x + size * 0.4, y + size * 0.45),
                 (x + size * 0.6, y + size * 0.35),
                 (x + size * 0.9, y + size * 0.75)], fill=RED, width=3)


def icon_doc(canvas, x, y, size, colour):
    """Document page with three text lines and a red seal."""
    canvas.rectangle([x + size * 0.15, y, x + size * 0.85, y + size],
                     fill=WHITE, outline=colour, width=2)
    for i in range(3):
        line_y = y + size * (0.25 + i * 0.2)
        canvas.line([(x + size * 0.28, line_y),
                     (x + size * 0.72, line_y)], fill=colour, width=2)
    canvas.ellipse([x + size * 0.58, y + size * 0.68,
                    x + size * 0.82, y + size * 0.92], fill=RED)


def icon_gavel(canvas, x, y, size, colour):
    """Gavel: diagonal handle, head block, and base line."""
    canvas.line([(x + size * 0.15, y + size * 0.85),
                 (x + size * 0.85, y + size * 0.15)], fill=colour, width=4)
    canvas.rectangle([x + size * 0.55, y, x + size * 0.95,
                      y + size * 0.3], fill=colour)
    canvas.line([(x + size * 0.1, y + size * 0.9),
                 (x + size * 0.6, y + size * 0.9)], fill=colour, width=3)


def icon_flag(canvas, x, y, size, colour):
    """Flag on a pole."""
    canvas.line([(x + size * 0.2, y), (x + size * 0.2, y + size)],
                fill=colour, width=2)
    canvas.polygon([(x + size * 0.2, y),
                    (x + size * 0.9, y + size * 0.2),
                    (x + size * 0.2, y + size * 0.45)], fill=colour)


def icon_train(canvas, x, y, size, colour):
    """Train front: rounded body, two windows, a stripe."""
    canvas.rounded_rectangle([x, y, x + size, y + size], radius=4,
                             fill=colour)
    canvas.rectangle([x + size * 0.15, y + size * 0.15,
                      x + size * 0.4, y + size * 0.4], fill=WHITE)
    canvas.rectangle([x + size * 0.6, y + size * 0.15,
                      x + size * 0.85, y + size * 0.4], fill=WHITE)
    canvas.line([(x + size * 0.15, y + size * 0.65),
                 (x + size * 0.85, y + size * 0.65)], fill=WHITE, width=2)


def icon_burst(canvas, x, y, size, colour):
    """Starburst: twelve rays out of a gold centre."""
    mid_x, mid_y = x + size / 2, y + size / 2
    for deg in range(0, 360, 30):
        ang = math.radians(deg)
        canvas.line([(mid_x, mid_y),
                     (mid_x + size * 0.48 * math.cos(ang),
                      mid_y + size * 0.48 * math.sin(ang))],
                    fill=colour, width=2)
    canvas.ellipse([mid_x - size * 0.2, mid_y - size * 0.2,
                    mid_x + size * 0.2, mid_y + size * 0.2],
                   fill=(255, 176, 32))


ICONS = {"ship": icon_ship, "flame": icon_flame, "chart": icon_chart_down,
         "doc": icon_doc, "gavel": icon_gavel, "flag": icon_flag,
         "train": icon_train, "burst": icon_burst}


def load_land():
    """Read the Natural Earth land polygons, splitting any ring that
    jumps across the antimeridian so it draws as separate pieces
    instead of one long streak across the map."""
    with open(GEO) as handle:
        geo = json.load(handle)
    rings_out = []
    for feature in geo["features"]:
        geometry = feature["geometry"]
        if geometry["type"] == "MultiPolygon":
            polygons = geometry["coordinates"]
        else:
            polygons = [geometry["coordinates"]]
        for polygon in polygons:
            for ring in polygon:
                piece = [ring[0]]
                for prev, nxt in zip(ring, ring[1:]):
                    if abs(nxt[0] - prev[0]) > 180:
                        rings_out.append(piece)
                        piece = [nxt]
                    else:
                        piece.append(nxt)
                rings_out.append(piece)
    return rings_out

# ---------------------------------------------------------------- layout
HERO_TOPIC = {1: "VOTE", 2: "SALE", 3: "COURT"}

# pin nudges (story n -> dx, dy) to unclump the map
PIN_NUDGE = {1: (14, -8), 4: (-14, 8), 7: (-13, 9), 8: (13, -9),
             9: (8, -10)}

# pin nudges for the small ALSO map (175 px wide): the Europe /
# Middle East cluster (Stockholm, Kyiv, Ankara, Baghdad) and the
# Beijing / Tokyo pair are spread apart by hand. Pins whose centre
# falls under the WHERE IT HAPPENED chip (x <= map_x+96,
# y <= map top + 14) are nudged down so the number stays readable.
PIN_NUDGE_SMALL = {1: (-10, 8), 2: (-12, 6), 3: (0, 7), 5: (-10, 8),
                   6: (10, 12), 7: (0, -2), 8: (14, -2), 9: (-8, 6),
                   11: (0, 8), 13: (12, -6)}


def build_timeline(data, all_stories):
    """Build the day's UTC timeline from each story's time_utc field,
    earliest first. When no story carries a time, fall back to the
    data file's explicit 'timeline' list; with neither, the strip
    still prints the wires-read cutoff on its own."""
    events = []
    for story in all_stories:
        stamp = story.get("time_utc")
        minutes = parse_hhmm(stamp) if stamp else None
        if minutes is not None:
            caption = story.get("headline") or story.get("text") or ""
            events.append((minutes, stamp, caption))
    events.sort()
    if not events and data.get("timeline"):
        for stamp, caption in data["timeline"]:
            minutes = parse_hhmm(stamp)
            if minutes is not None:
                events.append((minutes, stamp, caption))
        events.sort()
    return events


def main():
    in_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        HERE, "stories.json")
    out_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(
        HERE, "entry_v4.png")
    with open(in_path) as handle:
        data = json.load(handle)
    heroes = data["main"]
    medium = data["medium"]
    also = data["also"]
    eight = data.get("eight") or medium[:8]
    everything = heroes + medium + also

    region_order = ["EUROPE", "MIDDLE EAST", "ASIA", "AFRICA",
                    "AMERICAS", "OCEANIA", "GLOBAL"]
    counts = {region: 0 for region in region_order}
    for story in everything:
        counts[story["region"]] = counts.get(story["region"], 0) + 1
    count_str = " · ".join(f"{region} {counts[region]}"
                           for region in region_order
                           if counts[region] > 0)
    n_total = len(everything)
    date_str = data.get("date", "")
    mast = date_str
    sub = (f"{n_total} STORIES, ALL FROM {date_str.upper()}  ·  "
           f"{count_str}")
    numbers = data.get("numbers", [
        ("11", "hurt in Riyadh tower strike"),
        ("45bn", "Ukraine loan on the table"),
        ("74,746", "Gaza death toll, WAFA says"),
        ("200 yrs", "Mackenzie jail term"),
        ("72", "orangutans rescued"),
        ("-5.54%", "KOSPI's Wednesday fall"),
    ])
    ticker = data.get("ticker", "")
    if isinstance(ticker, list):
        ticker = "  ◆  ".join(ticker[:3])
    timeline = build_timeline(data, everything)
    wires = data.get("wires_read", "")

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W - 1, H - 1], outline=INK, width=2)
    MX = 14
    CW = W - 2 * MX

    wd_abbr, doy = parse_day(date_str)
    # ---- top line: slogan left, day-of-year centre, tally right ----
    y = 8
    f_top = font(F_SANS_B, 11)
    d.text((MX, y), "THE WORLD ON ONE PAGE", font=f_top, fill=INK)
    centre = f"DAY {doy} OF 2026"
    centre_w = d.textlength(centre, font=f_top)
    d.text(((W - centre_w) / 2, y), centre, font=f_top, fill=RED)
    n_regions = sum(1 for region in region_order
                    if counts[region] > 0)
    right = f"{n_total} STORIES · {n_regions} REGIONS"
    d.text((W - MX - d.textlength(right, font=f_top), y), right,
           font=f_top, fill=INK)
    y += 14
    d.line([(MX, y), (W - MX, y)], fill=INK, width=2)
    y += 4

    # ---- masthead: the date line, shrunk until it fits the page ----
    size = 52
    while size > 40:
        f_mast = font(F_DISP_BLK, size)
        tw = d.textlength(mast, font=f_mast)
        if tw <= CW:
            break
        size -= 2
    box = d.textbbox((0, 0), mast, font=f_mast)
    d.text(((W - tw) / 2, y - box[1]), mast, font=f_mast, fill=INK)
    y += (box[3] - box[1]) + 5
    d.line([(MX, y), (W - MX, y)], fill=INK, width=1)
    y += 4

    # ---- sub-line: one-line news summary (the three lead stories) ----
    sub = ("NZ coalition falls one seat short  ·  Black Friday "
           "sales $12.9bn  ·  Top court upholds Bill 21")
    f_sub = font(F_DISP_I, 14)
    sub_w = d.textlength(sub, font=f_sub)
    d.text(((W - sub_w) / 2, y), sub, font=f_sub, fill=INK)
    y += 18
    d.line([(MX, y), (W - MX, y)], fill=INK, width=1)
    y += 3

    # ---- numbers strip: 6 cells, red figure centred over one-line
    # caption, evenly spaced with faded dividers ----
    cell_w = CW / 6
    f_num = font(F_DISP_B, 28)
    f_cap = font(F_SANS, 10)
    for idx, (big, small) in enumerate(numbers[:6]):
        cell_x = MX + idx * cell_w
        if idx > 0:
            d.line([(cell_x - 4, y + 4), (cell_x - 4, y + 44)],
                   fill=(214, 207, 193), width=1)
        num_w = d.textlength(big, font=f_num)
        d.text((cell_x + (cell_w - num_w) / 2, y + 4), big,
               font=f_num, fill=RED)
        cap_w = d.textlength(small, font=f_cap)
        d.text((cell_x + (cell_w - cap_w) / 2, y + 38), small,
               font=f_cap, fill=GRAY)
    y += 51  # captions end at y+51; keep descenders clear of the bar
    d.line([(MX, y), (W - MX, y)], fill=INK, width=1)
    y += 3

    # ---- UTC timeline: dark navy bar, bold white events ----
    bar_h = 26
    d.rectangle([MX, y, W - MX, y + bar_h], fill=(13, 27, 51))
    f_tl = font(F_SANS_B, 11)
    d.text((MX + 8, y + 7), "THE DAY IN UTC", font=f_tl, fill=GOLD)
    cursor_x = MX + 8 + d.textlength("THE DAY IN UTC", font=f_tl) + 14
    f_ev_t = font(F_SANS_B, 10)
    f_ev = font(F_SANS, 10)
    limit = W - MX - 8
    for minutes, stamp, caption in timeline:
        if caption.isupper():
            caption = caption.title()
        if len(caption) > 28:
            caption = caption[:25].rsplit(" ", 1)[0] + " …"
        item_w = (d.textlength(stamp, font=f_ev_t) + 4 +
                  d.textlength(caption, font=f_ev))
        if cursor_x + item_w > limit:
            break
        d.text((cursor_x, y + 8), stamp, font=f_ev_t, fill=GOLD)
        cursor_x += d.textlength(stamp, font=f_ev_t) + 4
        d.text((cursor_x, y + 8), caption, font=f_ev, fill=WHITE)
        cursor_x += d.textlength(caption, font=f_ev) + 12
    y += bar_h + 3
    d.line([(MX, y), (W - MX, y)], fill=INK, width=1)
    y += 5

    # ---- heroes: three lead stories, each with a vector scene ----
    polys = load_land()
    col_w, gap = 322, 15
    art_h = 116
    hero_bottom = y
    hero_painters = {
        "tower": draw_scene_riyadh,
        "treaty": lambda c, xx, yy, ww, hh: draw_scene_solomons(
            c, xx, yy, ww, hh, polys),
        "rocket": draw_scene_shenzhou,
        "fire": draw_scene_refinery,
        "chart": draw_scene_rate_chart,
        "port": draw_scene_port,
    }
    # In-art data labels, all facts from the story itself.
    hero_labels = {1: "65 OF 130", 2: "$12.9BN", 3: "UPHELD"}
    for idx, story in enumerate(heroes):
        x = MX + idx * (col_w + gap)
        region_col = REGION_COLORS[story["region"]]
        art = (story.get("art") or "").lower()
        paint = hero_painters.get(art)
        # Paint on a temporary layer so smoke, glow and flames can
        # never spill past the scene rectangle.
        layer = Image.new("RGB", (col_w, art_h), PAPER)
        layer_draw = ImageDraw.Draw(layer)
        if paint is not None:
            paint(layer_draw, 0, 0, col_w, art_h)
        else:
            mini_scene(layer_draw, 0, 0, col_w, art_h,
                       scene_for(story), 100 + idx)
        d._image.paste(layer, (x, y))
        label = hero_labels.get(story["n"])
        if label:
            f_lab = font(F_SANS_B, 11)
            lab_w = d.textlength(label, font=f_lab) + 12
            d.rectangle([x + 6, y + art_h - 24,
                         x + 6 + lab_w, y + art_h - 8], fill=RED)
            d.text((x + 12, y + art_h - 22), label, font=f_lab,
                   fill=WHITE)
        d.rectangle([x, y, x + col_w, y + art_h], outline=INK, width=1)
        yy = y + art_h + 4
        kick = (f"{story['region']} · "
                f"{HERO_TOPIC.get(story['n'], 'NEWS')}")
        f_kick = font(F_SANS_B, 11)
        kick_w = d.textlength(kick, font=f_kick) + 12
        d.rectangle([x, yy, x + kick_w, yy + 17], fill=region_col)
        d.text((x + 6, yy + 3), kick, font=f_kick, fill=WHITE)
        chip_x = x + kick_w + 5
        d.ellipse([chip_x, yy, chip_x + 17, yy + 17], fill=INK)
        num = str(story["n"])
        num_w = d.textlength(num, font=font(F_SANS_B, 10))
        d.text((chip_x + 7 - num_w / 2, yy + 3), num,
               font=font(F_SANS_B, 10), fill=WHITE)
        d.text((chip_x + 20, yy + 2), story["place"],
               font=font(F_SANS_B, 11), fill=INK)
        yy += 20
        f_hl = None
        hl = None
        trial_size = 26
        for trial_size in (26, 24, 22):
            f_hl = font(F_DISP_B, trial_size)
            hl = wrap(d, story["headline"], f_hl, col_w)
            if len(hl) <= 2:
                break
        assert len(hl) <= 2, \
            f"hero headline {len(hl)} lines: {story['n']}"
        yy = draw_lines(d, hl, x, yy, f_hl, INK, trial_size)
        yy += 2
        f_body = font(F_SERIF, 13)
        body_lines = wrap(d, story["body"], f_body, col_w)
        body_lines = trunc_lines(body_lines, 2, col_w, d, f_body)
        yy = draw_lines(d, body_lines, x, yy, f_body, (40, 40, 40), 15)
        yy += 3
        badge, badge_col = status_badge(story)
        f_src = font(F_SANS_B, 10)
        d.text((x, yy), story["source"], font=f_src, fill=GRAY)
        badge_w = d.textlength(badge, font=f_src)
        d.rectangle([x + col_w - badge_w - 10, yy - 1,
                     x + col_w, yy + 12], fill=badge_col)
        d.text((x + col_w - badge_w - 5, yy + 1), badge, font=f_src,
               fill=WHITE)
        yy += 12
        hero_bottom = max(hero_bottom, yy)
    y = hero_bottom + 6

    # ---- cards: 5 columns x N rows, each with a real illustration ----
    d.text((MX, y), "MORE OF THE DAY", font=font(F_SANS_B, 12), fill=INK)
    tagline = "EVERY PICTURE DATED, EVERY STORY SOURCED"
    tag_w = d.textlength(tagline, font=font(F_SANS_B, 9))
    d.text((W - MX - tag_w, y + 1), tagline, font=font(F_SANS_B, 9),
           fill=GRAY)
    y += 14
    card_w, card_gap = 192, 8
    card_h = 136
    scene_h = 74
    cols = 5
    for idx, story in enumerate(medium):
        col_i, row_i = idx % cols, idx // cols
        x = MX + col_i * (card_w + card_gap)
        row_y = y + row_i * (card_h + 4)
        region_col = REGION_COLORS[story["region"]]
        d.line([(x, row_y), (x + card_w, row_y)], fill=region_col,
               width=2)
        mini_scene(d, x, row_y + 2, card_w, scene_h,
                   CARD_SCENE.get(story["n"], scene_for(story)),
                   200 + story["n"])
        d.rectangle([x, row_y + 2, x + card_w,
                     row_y + 2 + scene_h], outline=INK, width=1)
        # Number chip sitting on the scene.
        d.ellipse([x + 3, row_y + 4, x + 16, row_y + 17], fill=INK)
        num = str(story["n"])
        num_w = d.textlength(num, font=font(F_SANS_B, 9))
        d.text((x + 10 - num_w / 2, row_y + 5), num,
               font=font(F_SANS_B, 9), fill=WHITE)
        yy = row_y + 2 + scene_h + 4
        f_ch = None
        head_lines = None
        trial_size = 13
        for trial_size in (13, 12, 11):
            f_ch = font(F_SANS_B, trial_size)
            head_lines = wrap(d, story["headline"], f_ch, card_w)
            if len(head_lines) <= 2:
                break
        assert len(head_lines) <= 2, \
            f"card headline {len(head_lines)} lines: {story['n']}"
        yy = draw_lines(d, head_lines[:2], x, yy, f_ch, INK,
                        trial_size + 1)
        f_cb = font(F_SANS, 11)
        body_lines = wrap(d, story.get("body", ""), f_cb, card_w)
        body_lines = trunc_lines(body_lines, 1, card_w, d, f_cb)
        if body_lines:
            yy = draw_lines(d, body_lines, x, yy + 1, f_cb,
                            (40, 40, 40), 12)
        d.text((x, row_y + card_h - 10), story["source"],
               font=font(F_SANS_B, 9), fill=GRAY)
    rows = (len(medium) + cols - 1) // cols
    y += rows * (card_h + 4) - 4 + 6

    # ---- ALSO: world map on the left, two columns of briefs right ----
    d.text((MX, y), f"ALSO ON {date_str.upper()}",
           font=font(F_SANS_B, 12), fill=INK)
    note = "pins 1–13 locate the pictured stories"
    note_w = d.textlength(note, font=font(F_DISP_I, 10))
    d.text((W - MX - note_w, y + 1), note, font=font(F_DISP_I, 10),
           fill=GRAY)
    y += 13
    also_top = y
    # Map: real vector land + numbered pins, with the legend below it.
    map_h = 84
    map_x, map_w = MX, 175
    d.rectangle([map_x, y, map_x + map_w, y + map_h], fill=MAP_SEA)
    for ring in polys:
        outline = []
        for lon, lat in ring:
            if lat < -60:
                continue
            px = map_x + (lon + 180) / 360.0 * map_w
            py = y + (78 - lat) / 138.0 * map_h
            outline.append((px, py))
        if len(outline) >= 3:
            d.polygon(outline, fill=MAP_LAND, outline=MAP_LINE)
    for story in heroes + medium:
        if "lon" not in story or "lat" not in story:
            continue
        pin_x = map_x + (story["lon"] + 180) / 360.0 * map_w
        pin_y = y + (78 - story["lat"]) / 138.0 * map_h
        nudge_x, nudge_y = PIN_NUDGE_SMALL.get(story["n"], (0, 0))
        pin_x = min(max(pin_x + nudge_x, map_x + 6),
                    map_x + map_w - 6)
        pin_y = min(max(pin_y + nudge_y, y + 6), y + map_h - 6)
        pin_col = REGION_COLORS[story["region"]]
        d.ellipse([pin_x - 5, pin_y - 5, pin_x + 5, pin_y + 5],
                  fill=pin_col, outline=WHITE, width=1)
        num = str(story["n"])
        num_w = d.textlength(num, font=font(F_SANS_B, 7))
        d.text((pin_x - num_w / 2, pin_y - 4), num,
               font=font(F_SANS_B, 7), fill=WHITE)
    # Label chip on top of the map corner, drawn last so it sits above.
    d.rectangle([map_x, y, map_x + 96, y + 14], fill=INK)
    d.text((map_x + 6, y + 2), "WHERE IT HAPPENED",
           font=font(F_SANS_B, 9), fill=WHITE)
    leg_y = y + map_h + 6
    d.text((map_x, leg_y), "HOW TO READ THIS PAGE",
           font=font(F_SANS_B, 9), fill=INK)
    leg_y += 13
    region_rows = [(region, counts[region]) for region in region_order
                   if counts[region] > 0]
    for k, (region, count) in enumerate(region_rows):
        cell_x = map_x + (k % 2) * 88
        cell_y = leg_y + (k // 2) * 12
        d.rectangle([cell_x, cell_y + 1, cell_x + 8, cell_y + 10],
                    fill=REGION_COLORS[region])
        d.text((cell_x + 11, cell_y), f"{region} {count}",
               font=font(F_SANS, 9), fill=INK)
    leg_y += ((len(region_rows) + 1) // 2) * 12 + 2
    d.text((map_x, leg_y), "CONFIRMED = 2+ outlets",
           font=font(F_SANS, 8), fill=GRAY)
    leg_y += 11
    d.text((map_x, leg_y), "REPORTED = one wire",
           font=font(F_SANS, 8), fill=GRAY)
    leg_y += 11
    map_bottom = leg_y
    # ALSO briefs: two columns, one line per story.
    also_x = MX + map_w + 13
    also_w = 398
    f_head = font(F_SANS_B, 11)
    f_text = font(F_SANS, 11)
    for idx, story in enumerate(also):
        col_i, row_i = idx % 2, idx // 2
        x = also_x + col_i * (also_w + 13)
        row_y = also_top + row_i * 14
        head = f"{story['n']} · {story['place']}: "
        head_w = d.textlength(head, font=f_head)
        d.text((x, row_y), head, font=f_head, fill=(31, 58, 95))
        text_lines = wrap(d, story["text"], f_text, also_w - head_w)
        text_lines = trunc_lines(text_lines, 1, also_w - head_w, d,
                                 f_text)
        first = text_lines[0] if text_lines else ""
        d.text((x + head_w, row_y), first, font=f_text, fill=INK)
    also_bottom = also_top + ((len(also) + 1) // 2) * 14
    y = max(map_bottom, also_bottom) + 4

    # ---- footer: DATE CHECK, left-out items, sources, sign-off ----
    d.line([(MX, y), (W - MX, y)], fill=INK, width=2)
    y += 5
    f_dc = font(F_SANS_B, 12)
    d.text((MX, y), "DATE CHECK  ", font=f_dc, fill=RED)
    dc_w = d.textlength("DATE CHECK  ", font=f_dc)
    f_decl = font(F_SERIF, 11)
    decl_lines = wrap(d, data.get("datecheck", ""), f_decl, CW - dc_w)
    y = draw_lines(d, decl_lines, MX + dc_w, y, f_decl, INK, 13) + 1
    left_out = "LEFT OUT:  " + "  •  ".join(data.get("excluded", []))
    f_left = font(F_SANS, 10)
    left_lines = wrap(d, left_out, f_left, CW)
    y = draw_lines(d, left_lines, MX, y, f_left, GRAY, 12)
    y += 1
    seen, srcs = [], []
    for story in everything:
        for outlet in story["source"].split("·"):
            outlet = outlet.strip()
            if outlet and outlet not in seen:
                seen.append(outlet)
                srcs.append(outlet)
    f_srcs = font(F_SANS, 10)
    src_lines = wrap(d, "Sources: " + " · ".join(srcs), f_srcs, CW)
    y = draw_lines(d, src_lines, MX, y, f_srcs, GRAY, 12)
    foot = f"{date_str.upper()}  ·  ONE PAGE, ONE DAY"
    foot_w = d.textlength(foot, font=font(F_SANS, 8))
    d.text(((W - foot_w) / 2, y + 1), foot, font=font(F_SANS, 9),
           fill=GRAY)
    y += 8
    print(f"final y={y} (canvas {H})  stories={n_total} "
          f"medium={len(medium)} also={len(also)} "
          f"timeline={len(timeline)}")
    assert y <= H, f"overflow: {y} > {H}"

    img.save(out_path, format="PNG")
    print(f"wrote {out_path} {os.path.getsize(out_path)} bytes")


if __name__ == "__main__":
    main()
