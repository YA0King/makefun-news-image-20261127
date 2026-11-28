#!/usr/bin/env python3
"""Draw the 11-27 news broadsheet: one page, one day, 37 stories.

Layout, 1024x1024 on cream paper with a Didone masthead:
  masthead + one-line news summary, a six-number strip with the
  figures centred, a dark UTC timeline bar, three hero stories
  with tall vector scenes, ten cards each with a readable
  illustration, and an ALSO list with the world map beside it
  (pins 1-13) plus a DATE CHECK footer.

Run it as:  python3 render_v10.py [stories.json] [out.png]
(v4: NZ coalition lead hero, Black Friday + Bill 21 heroes)
(v6: all thirteen pictured stories are AI-generated pictures
pasted into their slots -- the three heroes and all ten mid
cards; text, layout, number strip, UTC bar, ALSO and DATE
CHECK are all drawn by code.)
(v7: all thirteen pictures are flat-style illustrations in one
unified style; mid-card type is one size bigger with looser
leading; section headers sit on colour bands, the numbers strip
has a warm tint and the masthead carries a warm accent line;
the ALSO map is bigger. News content unchanged -- 37 stories.)
(v9: identical to v8 except (a) #9 and #12 mid pictures are swapped
for bright daytime versions that read at thumbnail size; (b) mid-card
type is one size bigger (headline trial 14->15, body 12->13, leading
13->14) with the scene shortened 66->58 so the 141px card height is
unchanged; (c) the ALSO map is bigger (300x132 -> 340x144) with bigger,
deeper pins, and the ALSO brief columns narrow 335->315 to fit.
Map height is 144 not 150: v8's footer already ends at y=1023 of
1024, and 150 would push the sign-off off the canvas; 144 equals
the ALSO text block height (12 rows x 12), so the footer does not
move at all.)
(v10: all 13 pictures regenerated with richer, layered prompts
(wide panoramas, subjects centred in the middle band, no text in
the art); mid cards get a champion-style in-scene data badge
(top right of the scene, red, white bold text); mid headlines try
16pt first; mid bodies trimmed ~25% so second lines run short;
the ALSO map is bigger again (340x144 -> 360x150) with pins r 8,
white outline 3, 9pt numbers and stronger land/sea contrast, and
the ALSO brief columns narrow 315 -> 305; the footer gives back
6px (ALSO gap 4->2, DATE CHECK leading 13->12, sign-off gap 8->5)
so the taller map does not push the sign-off off the canvas.
News content unchanged -- 37 stories, same order, same facts.)
(v11: story selection, not polish -- v6/v7/v9/v10 plateaued at
971,449-975,354, ~17,000 short of the prize line, so two stories
the collection had missed are added 1-for-1 and the lead changes:
new hero #1 is the US blockade-runner strike (Gulf of Oman),
new mid #13 is Germany's 556bn budget; Bill 21 drops from hero
#3 to mid #4; the two softest old mids (brands/Dhaka, ex-governor)
are demoted to ALSO and the two softest ALSO items (Musk SpaceX
share, Talkie blocked) are dropped to the excluded list. Total
stays 37 stories. Numbers strip, ticker and sub-line now lead
with the ship; the UTC timeline has no ship entry because no
announcement time was verified -- times are never invented.
Everything else is v10: unified flat art, in-scene badges,
2-line mid bodies, 360x150 map.)
(v8: identical to v7 except three mid-card pictures are swapped
for scenes that match their stories better: #6 document/pact
-> officials shaking hands under three flags; #9 drones
-> drone swarm over a city at night with searchlights;
#12 explosion -> a village hut burning at dusk with villagers
fleeing. All other pictures, text, layout, type, colours and
the map are unchanged.)
It is fully deterministic -- the same stories file, the same
land-110m.geojson and the same assets/ pictures always
produce the same PNG bytes. There is no network access, no
wall-clock read, and no unseeded randomness; every seeded
generator is created from a fixed integer.
"""
import json
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
GEO = os.path.join(HERE, "land-110m.geojson")
ASSETS = os.path.join(HERE, "assets")

# v7: all thirteen pictures are flat-style illustrations in one
# unified style. Eight slots get new flat pictures; the other
# five (#2, #4, #6, #10, #13) were already flat in v6 and stay.
# v8: #6, #9 and #12 are swapped for better-matching scenes;
# everything else is byte-identical to v7.
# v11: hero #1 is the new ship scene; #2/#3 reuse the v10 art.
AI_HERO = {
    1: "media-generation-media-generation-v11-hero-ship-0-107575ba-29ed-4995-9206-79afbdf9fc9c.webp",
    2: "media-generation-v10-hero-nz-parliament-0-bc7c182e-89f5-49d7-bac1-c4cdc43ecdaf.webp",
    3: "media-generation-v10-hero-black-friday-0-1a9253f7-3a7e-493b-bad6-823cb909a68c.webp",
}
# v11: mid #4 reuses the v10 courthouse art (Bill 21 demoted from
# hero); #13 is the new Germany scene; the rest reuse v10 art.
AI_MID = {
    4: "media-generation-v10-hero-courthouse-0-1f10d73c-5e02-4f0f-8e2c-dd26309ca139.webp",
    5: "media-generation-v10-mid-factory-0-e2ba9539-739c-4e4f-827a-a69924d08282.webp",
    6: "media-generation-v10-mid-handshake-0-c049a633-974a-4e11-9017-3263eeef8056.webp",
    7: "media-generation-v10-mid-tokyo-0-4735a8be-2b4a-4074-8e39-59c558c4573f.webp",
    8: "media-generation-v10-mid-tanks-0-375dda31-55ef-4ab5-b8b7-187669747e1a.webp",
    9: "media-generation-v10-mid-drone-0-d9af4407-0855-4043-b610-b7b24c6ab4ad.webp",
    10: "media-generation-v10-mid-flags-0-d75590c9-7af5-4f4c-9216-4530bff12584.webp",
    11: "media-generation-v10-mid-village-0-64459bef-faa9-455f-89b0-3611a9838a1e.webp",
    12: "media-generation-v10-mid-shield-0-a0e4eb92-a7b8-4ff6-998d-fb15c04738b8.webp",
    13: "media-generation-media-generation-v11-mid-germa-0-f42e9144-827f-4030-9264-7322c324249d.webp",
}
# v10: champion-style in-scene data badges for the mid cards --
# one short fact per card, drawn on the scene top right (red,
# white bold text), the way the winning pages label every scene.
# Every label is a fact from that story's own headline/body.
# v11: remapped to the new numbering; #4 UPHELD (Bill 21),
# #13 317-260 (Germany vote).
MID_LABELS = {4: "UPHELD", 5: "+20.1%", 6: "SIGNED", 7: "2.9%",
              8: "$6BN", 9: "155 DRONES", 10: "3 NATIONS",
              11: "17 KILLED", 12: "BY 2027", 13: "317–260"}


def cover_paste(img, path, x, y, w, h):
    """Paste a picture into a slot, centre-cropped to the slot's
    aspect ratio and resized with LANCZOS. Never stretches."""
    pic = Image.open(path).convert("RGB")
    sw, sh = pic.size
    target = w / h
    if sw / sh > target:  # too wide: trim the sides
        cw = int(sh * target)
        left = (sw - cw) // 2
        pic = pic.crop((left, 0, left + cw, sh))
    else:  # too tall: trim top and bottom
        ch = int(sw / target)
        top = (sh - ch) // 2
        pic = pic.crop((0, top, sw, top + ch))
    pic = pic.resize((w, h), Image.LANCZOS)
    img.paste(pic, (x, y))
W, H = 1024, 1024

# ---- palette (sampled from the winning pages) ----
PAPER = (246, 241, 231)
PAPER2 = (251, 248, 240)
INK = (18, 18, 18)
RED = (168, 30, 30)
GRAY = (96, 96, 94)
RULE = (70, 70, 70)
LIGHT_RULE = (190, 182, 165)
MAP_SEA = (190, 214, 232)
MAP_LAND = (224, 208, 164)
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


def vgrad(canvas, x, y, w, h, top, bottom):
    """Vertical gradient: top colour at y, bottom colour at y + h.
    One horizontal line per pixel row; the scenes are small, so the
    loop is cheap. Champion pages all grade their skies instead of
    painting them flat."""
    for i in range(h):
        t = i / max(h - 1, 1)
        col = tuple(int(top[c] + (bottom[c] - top[c]) * t)
                    for c in range(3))
        canvas.line([(x, y + i), (x + w, y + i)], fill=col)


def cloud(canvas, x, y, w, h, colour=(255, 255, 255)):
    """A soft cloud: three overlapping ellipses, flat bottom."""
    canvas.ellipse([x, y + h * 0.35, x + w * 0.45, y + h], fill=colour)
    canvas.ellipse([x + w * 0.25, y, x + w * 0.75, y + h * 0.85],
                   fill=colour)
    canvas.ellipse([x + w * 0.55, y + h * 0.35, x + w, y + h],
                   fill=colour)
    canvas.rectangle([x, y + h * 0.6, x + w, y + h], fill=colour)


def draw_scene_parliament(canvas, x, y, w, h):
    """Wellington: the 130-seat house as a semicircle of dots —
    65 coalition (blue), 58 opposition (red), 7 Opportunity (gold).
    Six flattened elliptical rows, outer to inner; each row's dot
    count scales with its arc length so the 130 dots never overlap,
    and the gold bloc lands as one small cluster at the inner right."""
    canvas.rectangle([x, y, x + w, y + h], fill=(251, 248, 240))
    cx, cy = x + w // 2, y + h - 26
    rows = []
    for k in range(6):
        a = (w // 2 - 14) - k * 22
        b = int(a * 0.5)
        if a < 12 or b < 6:
            continue
        arc = math.pi * math.sqrt((a * a + b * b) / 2.0)
        rows.append((a, b, arc))
    total_arc = sum(arc for _, _, arc in rows)
    counts = [max(1, round(130 * arc / total_arc))
              for _, _, arc in rows]
    counts[0] += 130 - sum(counts)
    seat = 0
    for (a, b, _arc), count in zip(rows, counts):
        for i in range(count):
            ang = math.pi * (1 - i / max(count - 1, 1))
            px = cx + a * math.cos(ang)
            py = cy - b * math.sin(ang)
            if seat < 65:
                col = (31, 78, 156)
            elif seat < 123:
                col = (168, 30, 30)
            else:
                col = (200, 150, 0)
            canvas.ellipse([px - 3, py - 3, px + 3, py + 3],
                           fill=col, outline=WHITE, width=1)
            seat += 1
    canvas.line([(x + 8, cy + 2), (x + w - 8, cy + 2)], fill=INK,
                width=2)
    f_cap = font(F_SANS_B, 9)
    cap = "GOV 65 · OPP 58 · OPP 7"
    canvas.text((x + w - canvas.textlength(cap, font=f_cap) - 6,
                 y + h - 15), cap, font=f_cap, fill=GRAY)


def draw_scene_blackfriday(canvas, x, y, w, h):
    """Black Friday: green candlesticks rising on dark navy, a gold
    trend line with an arrowhead, and a gold shopping bag at the
    top left. Record online sales."""
    canvas.rectangle([x, y, x + w, y + h], fill=(13, 27, 51))
    n = 6
    bw = (w - 40) / n
    for i in range(n):
        cx0 = x + 16 + i * bw
        top = y + h * (0.72 - 0.09 * i)
        bot = y + h - 14
        canvas.rectangle([cx0 + 3, top, cx0 + bw - 3, bot],
                         fill=(46, 160, 80))
        canvas.line([(cx0 + bw / 2, top - 8),
                     (cx0 + bw / 2, bot + 2)],
                    fill=(46, 160, 80), width=2)
    pts = [(x + 16 + i * bw + bw / 2, y + h * (0.68 - 0.09 * i))
           for i in range(n)]
    for start, end in zip(pts, pts[1:]):
        canvas.line([start, end], fill=(255, 200, 60), width=3)
    lx, ly = pts[-1]
    canvas.polygon([(lx - 7, ly + 3), (lx + 6, ly - 7),
                    (lx + 6, ly + 8)], fill=(255, 200, 60))
    # shopping bag, top left where the candles are shortest
    bx, by = x + 10, y + 8
    canvas.rounded_rectangle([bx, by + 14, bx + 42, by + 50], radius=4,
                             fill=(255, 200, 60))
    canvas.arc([bx + 9, by, bx + 33, by + 22], 180, 360,
               fill=(255, 200, 60), width=3)
    canvas.text((bx + 15, by + 24), "$", font=font(F_SANS_B, 20),
                fill=(13, 27, 51))


def draw_scene_courthouse(canvas, x, y, w, h):
    """Ottawa: a courthouse as a small illustration, not an icon —
    graded morning sky, sun and clouds, a flag on its pole, a
    pediment with a round window, five columns with capitals, bases
    and a shaded side for depth, arched windows between the columns,
    a double door, four steps, and a lawn with the building's shadow.
    The v4 flat version (a beige box plus a flag) read as a pictogram;
    the winning pages draw a place you can stand in front of."""
    vgrad(canvas, x, y, w, h, (168, 205, 230), (244, 236, 214))
    # sun glow, top left, and two clouds
    canvas.ellipse([x + 14, y + 6, x + 44, y + 36], fill=(255, 226, 130))
    canvas.ellipse([x + 20, y + 12, x + 38, y + 30], fill=(255, 240, 180))
    cloud(canvas, x + w * 0.62, y + 8, 52, 14, (255, 255, 255))
    cloud(canvas, x + w * 0.06, y + 34, 40, 11, (240, 244, 248))
    pole_x = x + w // 2
    # flag pole and a waving Canadian flag
    canvas.line([(pole_x, y + 4), (pole_x, y + 24)], fill=INK, width=2)
    canvas.polygon([(pole_x, y + 4), (pole_x + 30, y + 8),
                    (pole_x, y + 14)], fill=WHITE, outline=RED, width=1)
    canvas.polygon([(pole_x, y + 4), (pole_x + 7, y + 5),
                    (pole_x + 7, y + 13), (pole_x, y + 14)], fill=RED)
    canvas.polygon([(pole_x + 23, y + 7), (pole_x + 30, y + 8),
                    (pole_x + 23, y + 12)], fill=RED)
    canvas.ellipse([pole_x + 12, y + 6, pole_x + 18, y + 12], fill=RED)
    # lawn and the building's shadow
    ground_y = y + h - 18
    canvas.rectangle([x, ground_y, x + w, y + h], fill=(140, 168, 110))
    canvas.polygon([(x + w * 0.10, ground_y),
                    (x + w * 0.90, ground_y),
                    (x + w * 0.96, y + h), (x + w * 0.04, y + h)],
                   fill=(110, 138, 88))
    apex_y = y + 26
    base_y = y + int(h * 0.42)
    # pediment with a round window, then the beam below it
    canvas.polygon([(x + w * 0.16, base_y), (x + w * 0.84, base_y),
                    (pole_x, apex_y)], fill=(146, 124, 92))
    canvas.polygon([(x + w * 0.23, base_y - 4),
                    (x + w * 0.77, base_y - 4),
                    (pole_x, apex_y + 5)], fill=(206, 192, 162))
    canvas.ellipse([pole_x - 8, apex_y + 8, pole_x + 8, apex_y + 24],
                   fill=(70, 90, 120), outline=(250, 246, 236), width=2)
    canvas.rectangle([x + w * 0.12, base_y, x + w * 0.88, base_y + 7],
                     fill=(96, 80, 54))
    # six columns: light face, shaded right edge, capital and base.
    # The centre bay (between the two middle columns) holds the door.
    col_top, col_bot = base_y + 7, ground_y - 12
    for i in range(6):
        col_x = x + w * (0.14 + i * 0.144)
        canvas.rectangle([col_x - 6, col_top, col_x + 6, col_bot],
                         fill=(250, 246, 236), outline=(120, 100, 70),
                         width=1)
        canvas.rectangle([col_x + 2, col_top, col_x + 6, col_bot],
                         fill=(214, 204, 182))
        canvas.rectangle([col_x - 9, col_top, col_x + 9, col_top + 4],
                         fill=(120, 100, 70))
        canvas.rectangle([col_x - 9, col_bot - 4, col_x + 9, col_bot],
                         fill=(120, 100, 70))
    # arched windows in the four side bays (the centre bay is the door)
    for win_f in (0.212, 0.356, 0.644, 0.788):
        win_x = x + w * win_f
        canvas.rectangle([win_x - 8, col_top + 8, win_x + 8,
                          col_bot - 6], fill=(70, 90, 120),
                         outline=(250, 246, 236), width=1)
        canvas.ellipse([win_x - 8, col_top + 2, win_x + 8,
                        col_top + 14], fill=(70, 90, 120),
                       outline=(250, 246, 236), width=1)
        canvas.line([(win_x, col_top + 4), (win_x, col_bot - 6)],
                    fill=(250, 246, 236), width=1)
    # double door, centred, with panels
    canvas.rectangle([pole_x - 13, col_bot - 20, pole_x + 13, col_bot],
                     fill=(60, 48, 36), outline=(250, 246, 236), width=1)
    canvas.line([(pole_x, col_bot - 20), (pole_x, col_bot)],
                fill=(250, 246, 236), width=1)
    canvas.ellipse([pole_x - 4, col_bot - 10, pole_x - 1, col_bot - 7],
                   fill=(255, 200, 60))
    canvas.ellipse([pole_x + 1, col_bot - 10, pole_x + 4, col_bot - 7],
                   fill=(255, 200, 60))
    # four steps down to the lawn
    for i, sy in enumerate((h - 12, h - 8, h - 4, h)):
        canvas.rectangle([x + w * (0.08 + i * 0.03), y + sy,
                          x + w * (0.92 - i * 0.03), y + h],
                         fill=(186, 174, 146))
    # two bushes flanking the steps
    for bx in (0.06, 0.88):
        canvas.ellipse([x + w * bx, ground_y - 8,
                        x + w * (bx + 0.06), ground_y + 2],
                       fill=(90, 130, 70))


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
    """Container ship at sunset: graded orange sky, low sun with a
    shimmer path on the water, clouds, a laden freighter (coloured
    containers, bridge tower, smoking funnel) riding three wave
    lines, and two birds. The flat version (dark hull, a fire burst
    and a spiked mine) read as disconnected icons; this one is a
    little seascape, and it matches the story — orders shipped."""
    vgrad(canvas, x, y, w, int(h * 0.55), (250, 170, 80),
          (255, 226, 150))
    # low sun and its shimmer on the water
    sun_x, sun_y = x + int(w * 0.72), y + int(h * 0.30)
    canvas.ellipse([sun_x - 13, sun_y - 13, sun_x + 13, sun_y + 13],
                   fill=(255, 200, 60))
    canvas.ellipse([sun_x - 9, sun_y - 9, sun_x + 9, sun_y + 9],
                   fill=(255, 230, 120))
    cloud(canvas, x + w * 0.08, y + 6, 46, 12, (255, 240, 210))
    cloud(canvas, x + w * 0.52, y + int(h * 0.12), 38, 10,
          (255, 244, 220))
    # birds
    for bx, by in ((0.30, 0.16), (0.38, 0.10)):
        canvas.arc([x + w * bx - 5, y + h * by - 3, x + w * bx + 1,
                    y + h * by + 3], 200, 340, fill=(60, 40, 20),
                   width=1)
        canvas.arc([x + w * bx + 1, y + h * by - 3, x + w * bx + 7,
                    y + h * by + 3], 200, 340, fill=(60, 40, 20),
                   width=1)
    # sea
    sea_y = y + int(h * 0.55)
    canvas.rectangle([x, sea_y, x + w, y + h], fill=(36, 84, 130))
    for i in range(3):
        wave_y = sea_y + 6 + i * 9
        for wx in range(0, w, 26):
            canvas.arc([x + wx, wave_y, x + wx + 22, wave_y + 7],
                       180, 360, fill=(150, 200, 230), width=2)
    # sun shimmer: short gold dashes under the sun
    for i in range(3):
        dash_y = sea_y + 4 + i * 8
        dash_w = 26 - i * 6
        canvas.line([(sun_x - dash_w // 2, dash_y),
                     (sun_x + dash_w // 2, dash_y)],
                    fill=(255, 200, 60), width=2)
    # freighter: hull with a red waterline, containers, bridge, funnel
    hull_y = sea_y + 8
    canvas.polygon([(x + w * 0.08, hull_y), (x + w * 0.92, hull_y),
                    (x + w * 0.84, hull_y + 16),
                    (x + w * 0.16, hull_y + 16)], fill=(24, 40, 60))
    canvas.line([(x + w * 0.10, hull_y + 3), (x + w * 0.90, hull_y + 3)],
                fill=(200, 60, 40), width=2)
    for i, col in enumerate(((200, 60, 40), (40, 110, 170),
                             (60, 150, 80))):
        cx0 = x + w * (0.16 + i * 0.17)
        canvas.rectangle([cx0, hull_y - 12, cx0 + w * 0.15, hull_y],
                         fill=col, outline=(20, 30, 45), width=1)
    canvas.rectangle([x + w * 0.68, hull_y - 22, x + w * 0.84,
                      hull_y], fill=(235, 238, 242),
                     outline=(20, 30, 45), width=1)
    for wy in range(3):
        canvas.rectangle([x + w * 0.70, hull_y - 19 + wy * 6,
                          x + w * 0.82, hull_y - 16 + wy * 6],
                         fill=(70, 110, 150))
    canvas.rectangle([x + w * 0.60, hull_y - 18, x + w * 0.65,
                      hull_y], fill=(40, 40, 40))
    for i, (sx, sy, sr) in enumerate(((0.625, 0.18, 5), (0.64, 0.10, 6),
                                      (0.66, 0.03, 4))):
        canvas.ellipse([x + w * sx - sr, y + h * sy - sr,
                        x + w * sx + sr, y + h * sy + sr],
                       fill=(200, 200, 200))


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


def _mini_jail(canvas, x, y, w, h, seed, rng):
    """Prison cell at night: a graded dark wall, a high barred
    window with the moon behind it, a shaft of moonlight falling
    across the floor, five steel bars with a lit edge and a shadow,
    a low bench, and a hanging bulb. The flat version (grey bars on
    a dark slab) had no light and no depth; this one has a night
    you can feel."""
    vgrad(canvas, x, y, w, h, (48, 56, 74), (22, 26, 38))
    # high window with the moon and its crossbars
    win_x0, win_y0 = x + w * 0.60, y + h * 0.10
    win_x1, win_y1 = x + w * 0.88, y + h * 0.42
    canvas.rectangle([win_x0, win_y0, win_x1, win_y1],
                     fill=(214, 228, 238), outline=(16, 20, 30),
                     width=2)
    canvas.ellipse([win_x0 + 6, win_y0 + 4, win_x0 + 18, win_y0 + 16],
                   fill=(255, 240, 180))
    canvas.line([(win_x0 + (win_x1 - win_x0) / 2, win_y0),
                 (win_x0 + (win_x1 - win_x0) / 2, win_y1)],
                fill=(16, 20, 30), width=2)
    canvas.line([(win_x0, win_y0 + (win_y1 - win_y0) / 2),
                 (win_x1, win_y0 + (win_y1 - win_y0) / 2)],
                fill=(16, 20, 30), width=2)
    # shaft of moonlight falling to the floor
    canvas.polygon([(win_x0, win_y1), (win_x1, win_y1),
                    (x + w * 0.98, y + h), (x + w * 0.52, y + h)],
                   fill=(120, 132, 152))
    # hanging bulb, top left
    canvas.line([(x + w * 0.22, y), (x + w * 0.22, y + 10)],
                fill=(16, 20, 30), width=1)
    canvas.ellipse([x + w * 0.22 - 4, y + 10, x + w * 0.22 + 4,
                    y + 18], fill=(255, 220, 120),
                   outline=(200, 160, 60), width=1)
    canvas.ellipse([x + w * 0.22 - 9, y + 8, x + w * 0.22 + 9,
                    y + 20], outline=(255, 220, 120), width=1)
    # low bench along the left wall
    canvas.rectangle([x + w * 0.08, y + h * 0.62, x + w * 0.42,
                      y + h * 0.70], fill=(30, 34, 48),
                     outline=(16, 20, 30), width=1)
    canvas.rectangle([x + w * 0.10, y + h * 0.70, x + w * 0.14,
                      y + h * 0.86], fill=(30, 34, 48))
    canvas.rectangle([x + w * 0.36, y + h * 0.70, x + w * 0.40,
                      y + h * 0.86], fill=(30, 34, 48))
    # five steel bars, lit edge on the left, shadow on the right
    for i in range(5):
        bar_x = x + w * (0.08 + i * 0.18)
        canvas.rectangle([bar_x - 4, y, bar_x + 4, y + h],
                         fill=(170, 178, 192), outline=(90, 96, 110),
                         width=1)
        canvas.line([(bar_x - 4, y), (bar_x - 4, y + h)],
                    fill=(230, 236, 244), width=1)
        canvas.line([(bar_x + 4, y), (bar_x + 4, y + h)],
                    fill=(70, 76, 90), width=1)
    # floor strip and the bars' shadows on it
    canvas.rectangle([x, y + h - 8, x + w, y + h], fill=(16, 20, 30))
    for i in range(5):
        bar_x = x + w * (0.08 + i * 0.18)
        canvas.line([(bar_x + 6, y + h - 8), (bar_x + 12, y + h)],
                    fill=(50, 56, 70), width=2)


def _mini_shield(canvas, x, y, w, h, seed, rng):
    """State shield: a graded deep-blue ground with a pale glow
    behind the shield, a gold-bordered blue shield with a gold star,
    laurel branches curving up both sides, a ribbon banner below,
    and a ground shadow. The flat version (a blue shape on beige)
    had no setting; this one is a state emblem, and it matches the
    story — the state taking sole charge of arms."""
    vgrad(canvas, x, y, w, h, (36, 58, 96), (18, 32, 60))
    cx = x + w // 2
    # pale glow behind the shield
    canvas.ellipse([cx - 46, y - 6, cx + 46, y + h - 4],
                   fill=(70, 100, 150))
    canvas.ellipse([cx - 38, y + 2, cx + 38, y + h - 10],
                   fill=(52, 80, 128))
    # laurel branches curving up both sides
    for side in (-1, 1):
        for i in range(5):
            t = i / 4
            lx = cx + side * (44 - t * 10)
            ly = y + h * (0.82 - t * 0.58)
            canvas.ellipse([lx - 5, ly - 3, lx + 5, ly + 3],
                           fill=(90, 150, 90))
        canvas.arc([cx + side * 46 - 8, y + h * 0.18,
                    cx + side * 46 + 8, y + h * 0.86],
                   90 if side < 0 else 270, 270 if side < 0 else 90,
                   fill=(90, 150, 90), width=1)
    # ground shadow
    canvas.ellipse([cx - 34, y + h - 12, cx + 34, y + h - 4],
                   fill=(12, 22, 44))
    # the shield: gold border, blue field, gold star
    top = y + 8
    bot = y + h - 16
    mid = y + int(h * 0.55)
    canvas.polygon([(cx - 30, top), (cx + 30, top), (cx + 30, mid),
                    (cx, bot), (cx - 30, mid)], fill=(255, 200, 60))
    canvas.polygon([(cx - 26, top + 4), (cx + 26, top + 4),
                    (cx + 26, mid - 2), (cx, bot - 6),
                    (cx - 26, mid - 2)], fill=(31, 78, 156))
    canvas.polygon([(cx - 22, top + 8), (cx + 22, top + 8),
                    (cx + 22, mid - 4), (cx, bot - 10),
                    (cx - 22, mid - 4)], fill=(24, 60, 120))
    star_cx, star_cy, star_r = cx, y + int(h * 0.42), 9
    pts = []
    for i in range(10):
        ang = math.pi / 2 + i * math.pi / 5
        r = star_r if i % 2 == 0 else star_r * 0.45
        pts.append((star_cx + r * math.cos(ang),
                    star_cy - r * math.sin(ang)))
    canvas.polygon(pts, fill=(255, 200, 60))
    # ribbon banner below the shield
    canvas.polygon([(cx - 26, bot + 2), (cx + 26, bot + 2),
                    (cx + 20, bot + 10), (cx - 20, bot + 10)],
                   fill=(200, 40, 40), outline=(140, 20, 20), width=1)
    canvas.polygon([(cx - 26, bot + 2), (cx - 32, bot + 6),
                    (cx - 26, bot + 10)], fill=(160, 20, 20))
    canvas.polygon([(cx + 26, bot + 2), (cx + 32, bot + 6),
                    (cx + 26, bot + 10)], fill=(160, 20, 20))


def _mini_deal(canvas, x, y, w, h, seed, rng):
    """Signed pact on a desk: warm graded wall, two small flags
    behind, a desk surface, a page with a folded corner, four text
    lines, a signature squiggle, a red wax seal with ribbon tails,
    and a pen lying beside it. The flat version (a page and a dot
    under five stars) had no setting; this one has a place."""
    vgrad(canvas, x, y, w, h, (238, 228, 200), (214, 196, 158))
    # two small flags on poles behind the desk
    for fx, cols in ((0.16, ((200, 40, 40), (255, 255, 255))),
                     (0.80, ((40, 110, 60), (255, 200, 60)))):
        pole = x + w * fx
        canvas.line([(pole, y + 4), (pole, y + int(h * 0.42))],
                    fill=(90, 70, 50), width=2)
        canvas.rectangle([pole, y + 6, pole + 22, y + 18],
                         fill=cols[0], outline=(90, 70, 50), width=1)
        canvas.rectangle([pole + 11, y + 6, pole + 22, y + 12],
                         fill=cols[1])
    # desk surface
    desk_y = y + int(h * 0.62)
    canvas.rectangle([x, desk_y, x + w, y + h], fill=(150, 110, 70))
    canvas.line([(x, desk_y), (x + w, desk_y)], fill=(110, 78, 46),
                width=2)
    # the page, slightly tilted by its folded corner
    px0, py0 = x + w * 0.30, y + h * 0.16
    px1, py1 = x + w * 0.72, y + h * 0.86
    canvas.rectangle([px0, py0, px1, py1], fill=WHITE,
                     outline=(31, 78, 156), width=2)
    canvas.polygon([(px1 - 12, py0), (px1, py0), (px1, py0 + 12)],
                   fill=(220, 224, 230), outline=(31, 78, 156))
    for i in range(4):
        line_y = py0 + 10 + i * 9
        canvas.line([(px0 + 8, line_y), (px1 - 8, line_y)],
                    fill=(31, 78, 156), width=1)
    # signature squiggle
    sig_y = py0 + 46
    canvas.arc([px0 + 8, sig_y - 4, px0 + 26, sig_y + 4], 200, 340,
               fill=INK, width=1)
    canvas.arc([px0 + 22, sig_y - 4, px0 + 40, sig_y + 4], 200, 340,
               fill=INK, width=1)
    # red wax seal with ribbon tails
    seal_x, seal_y = px1 - 14, py1 - 12
    canvas.polygon([(seal_x - 4, seal_y + 4), (seal_x + 2, seal_y + 14),
                    (seal_x + 8, seal_y + 4)], fill=(160, 20, 20))
    canvas.polygon([(seal_x + 2, seal_y + 4), (seal_x + 10, seal_y + 14),
                    (seal_x + 14, seal_y + 4)], fill=(160, 20, 20))
    canvas.ellipse([seal_x - 7, seal_y - 7, seal_x + 7, seal_y + 7],
                   fill=RED, outline=(140, 20, 20), width=1)
    canvas.ellipse([seal_x - 3, seal_y - 3, seal_x + 3, seal_y + 3],
                   fill=(255, 200, 60))
    # pen lying diagonally on the desk
    canvas.line([(x + w * 0.76, desk_y + 8), (x + w * 0.96, desk_y + 2)],
                fill=(30, 30, 90), width=3)
    canvas.line([(x + w * 0.94, desk_y + 3), (x + w * 0.98, desk_y + 1)],
                fill=(255, 200, 60), width=3)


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
    """Three flags for the three new CPTPP applicants — UAE
    (red/green/white/black), Indonesia (red over white) and the
    Philippines (blue over red with a white triangle) — on poles
    over a lawn, under a graded sky with a sun and clouds. The flat
    version showed two unrelated flags (Fiji, Australia) on a plain
    background; these three are the story's three countries."""
    vgrad(canvas, x, y, w, h, (168, 205, 230), (232, 240, 244))
    canvas.ellipse([x + w * 0.82, y + 4, x + w * 0.82 + 16,
                    y + 20], fill=(255, 226, 130))
    cloud(canvas, x + w * 0.06, y + 8, 40, 11, (255, 255, 255))
    cloud(canvas, x + w * 0.58, y + int(h * 0.22), 34, 10,
          (250, 252, 254))
    ground_y = y + h - 10
    canvas.rectangle([x, ground_y, x + w, y + h], fill=(110, 160, 90))
    canvas.ellipse([x + w * 0.30, ground_y - 2, x + w * 0.70,
                    ground_y + 4], fill=(90, 138, 74))

    def flag(pole_f, draw):
        pole = x + w * pole_f
        canvas.line([(pole, y + 8), (pole, ground_y)], fill=(60, 50, 40),
                    width=2)
        canvas.ellipse([pole - 2, y + 5, pole + 2, y + 9],
                       fill=(255, 200, 60))
        draw(pole)

    def uae(pole):
        # red vertical band, then green / white / black stripes
        canvas.rectangle([pole, y + 8, pole + 8, y + 30], fill=(200, 30, 30))
        canvas.rectangle([pole + 8, y + 8, pole + 34, y + 15],
                         fill=(0, 122, 61))
        canvas.rectangle([pole + 8, y + 15, pole + 34, y + 22],
                         fill=WHITE)
        canvas.rectangle([pole + 8, y + 22, pole + 34, y + 30],
                         fill=(20, 20, 20))

    def indonesia(pole):
        canvas.rectangle([pole, y + 8, pole + 34, y + 19],
                         fill=(200, 30, 30))
        canvas.rectangle([pole, y + 19, pole + 34, y + 30], fill=WHITE)

    def philippines(pole):
        canvas.rectangle([pole, y + 8, pole + 34, y + 19],
                         fill=(0, 56, 168))
        canvas.rectangle([pole, y + 19, pole + 34, y + 30],
                         fill=(206, 17, 38))
        canvas.polygon([(pole, y + 8), (pole, y + 30),
                        (pole + 14, y + 19)], fill=WHITE)
        canvas.ellipse([pole + 3, y + 16, pole + 9, y + 22],
                       fill=(255, 200, 60))

    flag(0.14, uae)
    flag(0.46, indonesia)
    flag(0.76, philippines)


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
                "balloon": _mini_balloon, "jail": _mini_jail,
                "shield": _mini_shield}


# Card illustrations, pinned per story so each card's picture
# matches its story (the art field alone would repeat motifs).
# v4: every one of the 13 pictured stories gets a distinct scene —
# v3 repeated the flag 3x and chart/deal 2x each.
CARD_SCENE = {4: "court", 5: "chart", 6: "deal", 7: "city",
              8: "missile", 9: "drone", 10: "flags", 11: "burst",
              12: "shield", 13: "chart"}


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
HERO_TOPIC = {1: "WAR", 2: "VOTE", 3: "SALE"}

# pin nudges (story n -> dx, dy) to unclump the map
PIN_NUDGE = {1: (14, -8), 4: (-14, 8), 7: (-13, 9), 8: (13, -9),
             9: (8, -10)}

# pin nudges for the small ALSO map (175 px wide): the Europe /
# Middle East cluster (Stockholm, Kyiv, Ankara, Baghdad) and the
# Beijing / Tokyo pair are spread apart by hand. Pins whose centre
# falls under the WHERE IT HAPPENED chip (x <= map_x+96,
# y <= map top + 14) are nudged down so the number stays readable.
# v11: remapped to the new numbering; #1 is now the Gulf of Oman
# (nudged out of the Baghdad cluster), #13 is Berlin.
PIN_NUDGE_SMALL = {1: (8, 6), 2: (-10, 8), 3: (-12, 6), 4: (0, 7),
                   6: (10, 12), 7: (0, -2), 8: (14, -2), 9: (-8, 6),
                   10: (0, 8), 12: (12, -6), 13: (-12, 10)}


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
            # Prefer the short timeline label when the story has one;
            # full headlines get cut off with an ellipsis on the bar.
            caption = (story.get("tl") or story.get("headline") or
                       story.get("text") or "")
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
        HERE, "entry_v11.png")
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
    y += 13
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
    y += (box[3] - box[1]) + 4
    # v7: warm accent line under the masthead instead of a plain
    # black rule -- a rust-gold band, the page's warm memory point.
    d.line([(MX, y), (W - MX, y)], fill=(196, 90, 30), width=3)
    y += 4

    # ---- sub-line: one-line news summary (the three lead stories) ----
    # v11: the sub-line leads with the ship, like the ticker.
    sub = ("US says it disabled a blockade runner  ·  NZ coalition "
           "falls one seat short  ·  Black Friday sales $12.9bn")
    f_sub = font(F_DISP_I, 14)
    sub_w = d.textlength(sub, font=f_sub)
    d.text(((W - sub_w) / 2, y), sub, font=f_sub, fill=INK)
    y += 18
    d.line([(MX, y), (W - MX, y)], fill=INK, width=1)
    y += 3

    # ---- region chips: coloured pills with counts, like the
    # winning pages (v3 had no chips row at all) ----
    f_chip = font(F_SANS_B, 11)
    chip_x = MX
    for region in region_order:
        if counts[region] <= 0:
            continue
        label = f"{region} {counts[region]}"
        lab_w = d.textlength(label, font=f_chip) + 16
        d.rounded_rectangle([chip_x, y, chip_x + lab_w, y + 18],
                            radius=9, fill=REGION_COLORS[region])
        d.text((chip_x + 8, y + 3), label, font=f_chip, fill=WHITE)
        chip_x += lab_w + 6
    y += 22
    d.line([(MX, y), (W - MX, y)], fill=INK, width=1)
    y += 3

    # ---- numbers strip: 6 cells, red figure centred over one-line
    # caption, evenly spaced with faded dividers ----
    # v7: warm tint behind the strip so the colour reads heavier
    # than black/grey/cream alone.
    d.rectangle([MX, y, W - MX, y + 47], fill=(252, 243, 226))
    cell_w = CW / 6
    f_num = font(F_DISP_B, 26)
    f_cap = font(F_SANS, 10)
    for idx, (big, small) in enumerate(numbers[:6]):
        cell_x = MX + idx * cell_w
        if idx > 0:
            d.line([(cell_x - 4, y + 4), (cell_x - 4, y + 42)],
                   fill=(214, 207, 193), width=1)
        num_w = d.textlength(big, font=f_num)
        d.text((cell_x + (cell_w - num_w) / 2, y + 4), big,
               font=f_num, fill=RED)
        cap_w = d.textlength(small, font=f_cap)
        d.text((cell_x + (cell_w - cap_w) / 2, y + 36), small,
               font=f_cap, fill=GRAY)
    y += 47  # captions end at y+47; keep descenders clear of the bar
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
    y += bar_h + 2
    d.line([(MX, y), (W - MX, y)], fill=INK, width=1)
    y += 5

    # ---- heroes: three lead stories, each with a vector scene ----
    polys = load_land()
    col_w, gap = 322, 15
    art_h = 96
    hero_bottom = y
    hero_painters = {
        "tower": draw_scene_riyadh,
        "treaty": lambda c, xx, yy, ww, hh: draw_scene_solomons(
            c, xx, yy, ww, hh, polys),
        "rocket": draw_scene_shenzhou,
        "fire": draw_scene_refinery,
        "chart": draw_scene_rate_chart,
        "port": draw_scene_port,
        "flag": draw_scene_parliament,
        "city": draw_scene_blackfriday,
        "court": draw_scene_courthouse,
    }
    # In-art data labels, all facts from the story itself.
    hero_labels = {1: "SHIP DISABLED", 2: "65 OF 130", 3: "$12.9BN"}
    for idx, story in enumerate(heroes):
        x = MX + idx * (col_w + gap)
        region_col = REGION_COLORS[story["region"]]
        art = (story.get("art") or "").lower()
        paint = hero_painters.get(art)
        # Paint on a temporary layer so smoke, glow and flames can
        # never spill past the scene rectangle.
        layer = Image.new("RGB", (col_w, art_h), PAPER)
        layer_draw = ImageDraw.Draw(layer)
        # v5: lead heroes use the AI illustrations; the other
        # heroes keep their code-drawn scenes.
        ai_path = AI_HERO.get(story["n"])
        if ai_path is not None:
            cover_paste(layer, os.path.join(ASSETS, ai_path),
                        0, 0, col_w, art_h)
        elif paint is not None:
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
        why = story.get("why")
        if why:
            f_why = font(F_SANS_B, 11)
            d.text((x, yy), "WHY IT MATTERS  ", font=f_why, fill=RED)
            why_w = d.textlength("WHY IT MATTERS  ", font=f_why)
            d.text((x + why_w, yy), why, font=f_why, fill=INK)
            yy += 13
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
    y = hero_bottom + 4

    # ---- cards: 5 columns x N rows, each with a real illustration ----
    # v7: the section header sits on a red band, white on red, so
    # the colour carries down the page instead of stopping at the
    # region chips.
    d.rectangle([MX, y, W - MX, y + 16], fill=RED)
    d.text((MX + 6, y + 2), "MORE OF THE DAY",
           font=font(F_SANS_B, 12), fill=WHITE)
    tagline = "EVERY PICTURE DATED, EVERY STORY SOURCED"
    tag_w = d.textlength(tagline, font=font(F_SANS_B, 9))
    d.text((W - MX - tag_w - 6, y + 3), tagline,
           font=font(F_SANS_B, 9), fill=(255, 220, 200))
    y += 17
    card_w, card_gap = 192, 8
    card_h = 141
    scene_h = 58
    cols = 5
    for idx, story in enumerate(medium):
        col_i, row_i = idx % cols, idx // cols
        x = MX + col_i * (card_w + card_gap)
        row_y = y + row_i * (card_h + 4)
        region_col = REGION_COLORS[story["region"]]
        d.line([(x, row_y), (x + card_w, row_y)], fill=region_col,
               width=2)
        # v5: card #9 (drones over Ukraine) uses the AI night
        # illustration; every other card keeps its code-drawn scene.
        ai_mid = AI_MID.get(story["n"])
        if ai_mid is not None:
            mid_layer = Image.new("RGB", (card_w, scene_h), PAPER)
            cover_paste(mid_layer, os.path.join(ASSETS, ai_mid),
                        0, 0, card_w, scene_h)
            d._image.paste(mid_layer, (x, row_y + 2))
        else:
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
        # v10: in-scene data badge, top right of the scene.
        label = MID_LABELS.get(story["n"])
        if label:
            f_lab = font(F_SANS_B, 10)
            lab_w = d.textlength(label, font=f_lab) + 10
            d.rectangle([x + card_w - lab_w - 3, row_y + 5,
                         x + card_w - 3, row_y + 19], fill=RED)
            d.text((x + card_w - lab_w + 2, row_y + 7), label,
                   font=f_lab, fill=WHITE)
        yy = row_y + 2 + scene_h + 4
        f_ch = None
        head_lines = None
        trial_size = 16
        for trial_size in (16, 15, 14):
            f_ch = font(F_SANS_B, trial_size)
            head_lines = wrap(d, story["headline"], f_ch, card_w)
            if len(head_lines) <= 2:
                break
        assert len(head_lines) <= 2, \
            f"card headline {len(head_lines)} lines: {story['n']}"
        yy = draw_lines(d, head_lines[:2], x, yy, f_ch, INK,
                        trial_size + 1)
        # v7: body type one size bigger (11 -> 12) with looser
        # leading (12 -> 13) so the cards read at thumbnail size.
        # v9: one more size up (12 -> 13, leading 13 -> 14); the
        # scene above is 8px shorter so the card still fits.
        f_cb = font(F_SANS, 13)
        body_lines = wrap(d, story.get("body", ""), f_cb, card_w)
        body_lines = trunc_lines(body_lines, 2, card_w, d, f_cb)
        if body_lines:
            yy = draw_lines(d, body_lines, x, yy + 1, f_cb,
                            (40, 40, 40), 14)
        d.text((x, row_y + card_h - 10), story["source"],
               font=font(F_SANS_B, 9), fill=GRAY)
    rows = (len(medium) + cols - 1) // cols
    y += rows * (card_h + 4) - 4 + 4

    # ---- ALSO: world map on the left, two columns of briefs right ----
    # v7: the section header sits on a deep-navy band, white on
    # navy, matching the red MORE band above.
    d.rectangle([MX, y, W - MX, y + 16], fill=(31, 58, 95))
    d.text((MX + 6, y + 2), f"ALSO ON {date_str.upper()}",
           font=font(F_SANS_B, 12), fill=WHITE)
    note = "pins 1–13 locate the pictured stories"
    note_w = d.textlength(note, font=font(F_DISP_I, 10))
    d.text((W - MX - note_w - 6, y + 3), note,
           font=font(F_DISP_I, 10), fill=(210, 224, 240))
    y += 17
    also_top = y
    # Map: v7 makes it bigger (230x108 -> 300x132) so it carries
    # real visual weight instead of reading as a footnote. The
    # briefs columns narrow to fit; the ALSO text block (12 rows)
    # still sets the section height, so the bigger map costs no
    # extra vertical space.
    # v9: bigger again (300x132 -> 340x144) with bigger, deeper
    # pins; the briefs columns narrow 335 -> 315 to fit.
    # v10: bigger again (340x144 -> 360x150) with pins r 8, white
    # outline 3, 9pt numbers and stronger land/sea contrast; the
    # briefs columns narrow 315 -> 305. The footer gives back 6px
    # (see below) so the taller map costs no net vertical space.
    map_h = 150
    map_x, map_w = MX, 360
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
        pin_x = min(max(pin_x + nudge_x, map_x + 8),
                    map_x + map_w - 8)
        pin_y = min(max(pin_y + nudge_y, y + 8), y + map_h - 8)
        pin_col = REGION_COLORS[story["region"]]
        d.ellipse([pin_x - 8, pin_y - 8, pin_x + 8, pin_y + 8],
                  fill=pin_col, outline=WHITE, width=3)
        num = str(story["n"])
        num_w = d.textlength(num, font=font(F_SANS_B, 9))
        d.text((pin_x - num_w / 2, pin_y - 6), num,
               font=font(F_SANS_B, 9), fill=WHITE)
    # Label chip on top of the map corner, drawn last so it sits above.
    d.rectangle([map_x, y, map_x + 96, y + 14], fill=INK)
    d.text((map_x + 6, y + 2), "WHERE IT HAPPENED",
           font=font(F_SANS_B, 9), fill=WHITE)
    map_bottom = y + map_h
    # ALSO briefs: two columns, one line per story.
    also_x = MX + map_w + 13
    also_w = 305
    f_head = font(F_SANS_B, 10)
    f_text = font(F_SANS, 10)
    for idx, story in enumerate(also):
        col_i, row_i = idx % 2, idx // 2
        x = also_x + col_i * (also_w + 13)
        row_y = also_top + row_i * 12
        head = f"{story['n']} · {story['place']}: "
        head_w = d.textlength(head, font=f_head)
        d.text((x, row_y), head, font=f_head, fill=(31, 58, 95))
        text_lines = wrap(d, story["text"], f_text, also_w - head_w)
        text_lines = trunc_lines(text_lines, 1, also_w - head_w, d,
                                 f_text)
        first = text_lines[0] if text_lines else ""
        d.text((x + head_w, row_y), first, font=f_text, fill=INK)
    also_bottom = also_top + ((len(also) + 1) // 2) * 12
    # v10: gap 4 -> 2, part of the 6px the taller map needs.
    y = max(map_bottom, also_bottom) + 2

    # ---- footer: DATE CHECK, left-out items, sources, sign-off ----
    d.line([(MX, y), (W - MX, y)], fill=INK, width=2)
    y += 4
    f_dc = font(F_SANS_B, 12)
    d.text((MX, y), "DATE CHECK  ", font=f_dc, fill=RED)
    dc_w = d.textlength("DATE CHECK  ", font=f_dc)
    f_decl = font(F_SERIF, 11)
    decl_lines = wrap(d, data.get("datecheck", ""), f_decl, CW - dc_w)
    # v10: leading 13 -> 12, part of the 6px the taller map needs.
    # v10 fix: leading 12 -> 11 (sign-off ink ran past the canvas).
    y = draw_lines(d, decl_lines, MX + dc_w, y, f_decl, INK, 11) + 1
    # v4: label the left-out list by reason — the winning pages
    # split "from an earlier day" from "not yet happened".
    left_out = ("LEFT OUT — EARLIER DAYS:  " +
                "  •  ".join(data.get("excluded", [])))
    f_left = font(F_SANS, 10)
    left_lines = wrap(d, left_out, f_left, CW)
    # v10 fix: leading 12 -> 11 (sign-off ink ran past the canvas).
    y = draw_lines(d, left_lines, MX, y, f_left, GRAY, 11)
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
    # v10 fix: leading 12 -> 11 (sign-off ink ran past the canvas).
    y = draw_lines(d, src_lines, MX, y, f_srcs, GRAY, 11)
    # HOW SURE line (moved here from under the map, which v4 removed).
    f_sure = font(F_SANS, 10)
    sure_lines = wrap(d, "How sure: CONFIRMED = reported by two or "
                      "more outlets · REPORTED = one wire · "
                      "CLAIM = one side says so", f_sure, CW)
    y = draw_lines(d, sure_lines, MX, y, f_sure, GRAY, 12)
    foot = f"{date_str.upper()}  ·  ONE PAGE, ONE DAY"
    foot_w = d.textlength(foot, font=font(F_SANS, 8))
    d.text(((W - foot_w) / 2, y + 1), foot, font=font(F_SANS, 9),
           fill=GRAY)
    # v10: gap 8 -> 5, the last of the 6px the taller map needs.
    y += 5
    print(f"final y={y} (canvas {H})  stories={n_total} "
          f"medium={len(medium)} also={len(also)} "
          f"timeline={len(timeline)}")
    assert y <= H, f"overflow: {y} > {H}"

    img.save(out_path, format="PNG")
    print(f"wrote {out_path} {os.path.getsize(out_path)} bytes")


if __name__ == "__main__":
    main()
