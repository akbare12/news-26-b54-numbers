#!/usr/bin/env python3
"""Render the news-image-20261126 entry (b54, layout V52).

V52: masthead + 2-line DATE CHECK, three HERO columns side by side on
top (art box, headline, deck, WHY IT MATTERS, stat strip), 10 cards in
2 cols x 5 rows, full-width map strip, ALSO in 3 columns, timeline,
footer. 50 stories, 12 map pins. All text measured with PIL metrics;
no truncation, no ellipsis.
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FD = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def tw(draw, text, f):
    return draw.textlength(text, font=f)


def wrap(draw, text, f, maxw):
    """Greedy wrap; returns list of lines, every line fits maxw."""
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if tw(draw, trial, f) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, f, maxw, max_lines):
    """Shrink font until text fits in max_lines; returns (lines, font)."""
    size = f.size
    while size >= 9:
        ff = font(f.path, size) if hasattr(f, "path") else font(FD, size)
        lines = wrap(draw, text, ff, maxw)
        if len(lines) <= max_lines:
            return lines, ff
        size -= 1
    ff = font(FD, 9)
    return wrap(draw, text, ff, maxw), ff


def draw_lines(draw, lines, f, x, y, lh, color):
    for ln in lines:
        draw.text((x, y), ln, font=f, fill=color)
        y += lh
    return y  # bottom (y after last line)


# Palette
INK = (18, 24, 38)
PAPER = (250, 248, 242)
NAVY = (16, 42, 84)
NAVY2 = (24, 62, 118)
RED = (178, 34, 34)
GOLD = (198, 142, 32)
TEAL = (14, 110, 110)
GREY = (90, 96, 110)
LINE = (200, 196, 188)
CARD = (255, 255, 255)
MAPBG = (226, 232, 222)
LAND = (178, 196, 158)
SEA = (206, 222, 232)

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

MX = 16          # side margin
CW = W - 2 * MX  # 992 content width

# ---------------------------------------------------------------- masthead
d.rectangle([0, 0, W, 76], fill=NAVY)
d.text((MX, 8), "THE WORLD IN ONE DAY", font=font(FB, 30), fill=(255, 255, 255))
sub = "THURSDAY, 26 NOVEMBER 2026"
sub_f = font(FB, 15)
d.text((MX, 46), sub, font=sub_f, fill=(255, 214, 90))
sub_box = d.textbbox((MX, 46), sub, font=sub_f)
# DATE CHECK block, right side, 2 lines
dc_f = font(FD, 10)
dc_b = font(FB, 10)
dc1 = "DATE CHECK: only events of 26 Nov 2026 are shown as that day's news."
dc2 = "OUT: COP31 fail (22 Nov)  |  Shenzhou-24 (25 Nov)  |  Cairo tanker, 31 dead (25 Nov)"
d.text((W - MX - tw(d, dc1, dc_f), 10), dc1, font=dc_f, fill=(255, 255, 255))
d.text((W - MX - tw(d, dc2, dc_f), 26), dc2, font=dc_f, fill=(200, 214, 235))
dc2_box = d.textbbox((0, 26), dc2, font=dc_f)
# divider: must sit at least 2 px below the lowest masthead text
div_y = max(sub_box[3], dc2_box[3] + 26) + 4
assert div_y >= sub_box[3] + 2, "divider cuts date text"
assert div_y >= dc2_box[3] + 26 + 2, "divider cuts DATE CHECK"
d.line([(0, div_y), (W, div_y)], fill=GOLD, width=3)
d.text((MX, 80), "50 STORIES  \u00b7  12 MAP PINS  \u00b7  10+ REGIONS",
       font=font(FB, 10), fill=GREY)
# Hero columns start at y=100 (below the strip line, bottom ~92).

# ---------------------------------------------------------------- heroes
# Three vertical columns side by side, full width. Each: art box on top
# (~90 px), headline, deck, WHY IT MATTERS (full sentence), stat strip.
HERO_Y = 100
HERO_H = 236
COLW = 320
COLX = [MX, MX + COLW + 16, MX + 2 * (COLW + 16)]


def hero_art(idx, x, y, w, h):
    """Simple vector scene per hero; big number badge bottom-right."""
    if idx == 0:  # Macy's parade, storm sky, balloon
        d.rectangle([x, y, x + w, y + h], fill=(58, 84, 120))
        for i in range(14):  # rain
            rx = x + 12 + i * 23
            d.line([(rx, y + 8), (rx - 6, y + 34)], fill=(170, 190, 215), width=2)
        for bx in (x + 18, x + 150, x + 262):  # buildings
            d.rectangle([bx, y + h - 46, bx + 44, y + h], fill=(30, 44, 66))
        d.ellipse([x + 78, y + 8, x + 242, y + 62], fill=(214, 48, 48))
        d.ellipse([x + 96, y + 8, x + 150, y + 62], fill=(255, 214, 90))
        d.ellipse([x + 168, y + 8, x + 222, y + 62], fill=(255, 255, 255))
        d.rectangle([x + 78, y + 60, x + 242, y + 66], fill=(120, 30, 30))
        badge, bcol = "100TH", RED
    elif idx == 1:  # Hormuz: sea, tanker, fire, mines
        d.rectangle([x, y, x + w, y + h], fill=(24, 52, 74))
        d.rectangle([x, y + 58, x + w, y + h], fill=(16, 74, 96))
        d.rectangle([x + 52, y + 34, x + 268, y + 62], fill=(40, 40, 44))
        d.rectangle([x + 60, y + 18, x + 92, y + 34], fill=(40, 40, 44))
        d.polygon([(x + 210, y + 22), (x + 226, y + 44), (x + 242, y + 22)],
                  fill=(255, 140, 20))
        d.polygon([(x + 224, y + 30), (x + 236, y + 48), (x + 248, y + 30)],
                  fill=(255, 210, 60))
        for mx, my in ((x + 24, y + 70), (x + 292, y + 74)):
            d.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=(20, 20, 20))
            for ang in range(0, 360, 45):
                import math as _m
                ex = mx + int(11 * _m.cos(_m.radians(ang)))
                ey = my + int(11 * _m.sin(_m.radians(ang)))
                d.line([(mx, my), (ex, ey)], fill=(20, 20, 20), width=2)
        badge, bcol = "2M", RED
    else:  # Tariffs: rising bars, containers
        d.rectangle([x, y, x + w, y + h], fill=(232, 238, 226))
        bars = [(44, 30), (72, 48), (72, 66), (72, 84)]
        bx = x + 30
        for bw, bh in bars:
            d.rectangle([bx, y + h - 18 - bh, bx + bw, y + h - 18],
                        fill=TEAL)
            bx += 56
        d.line([(x + 22, y + h - 52), (x + w - 22, y + h - 78)],
               fill=RED, width=3)
        d.polygon([(x + w - 34, y + h - 86), (x + w - 16, y + h - 78),
                   (x + w - 34, y + h - 70)], fill=RED)
        for cx, cy, cc in ((x + 240, y + 12, GOLD), (x + 240, y + 30, NAVY2),
                           (x + 240, y + 48, RED)):
            d.rectangle([cx, cy, cx + 56, cy + 14], fill=cc)
        badge, bcol = "14", NAVY2
    bf = font(FB, 26)
    bw = tw(d, badge, bf)
    d.rectangle([x + w - bw - 22, y + h - 40, x + w - 6, y + h - 6], fill=bcol)
    d.text((x + w - bw - 14, y + h - 38), badge, font=bf, fill=(255, 255, 255))


HEROES = [
    ("MACY'S 100TH PARADE POSTPONED [C]",
     "Thanksgiving parade delayed by a major East Coast storm; back Sat 28 Nov, 08:30 ET.",
     "The first weather delay in a century turns America's biggest Thanksgiving ritual into a national weather story.",
     "100TH  \u00b7  FIRST WEATHER DELAY"),
    ("IRGC: 2 TANKERS HIT MINES OFF HORMUZ [CL]",
     "Iran claims two tankers struck mines off Khasab; one supertanker carried over 2M barrels.",
     "An unverified mine claim in the world's busiest oil chokepoint pushes prices up and widens the Iran war at sea.",
     "2M BARRELS  \u00b7  2 TANKERS"),
    ("TRUMP TARIFFS: MARKETS REBOUND [C]",
     "Global stocks recover as the salvo looks milder than feared; Europe and Asia lead the bounce.",
     "Relief that the new tariffs will not stack on July duties shows how markets now price Trump's trade salvos.",
     "14 PARTNERS  \u00b7  20% CHINA"),
]

why_bottoms = []
for i, (head, deck, why, stat) in enumerate(HEROES):
    x = COLX[i]
    hero_art(i, x, HERO_Y, COLW, 90)
    # headline, max 2 lines
    hl, hf = fit_lines(d, head, font(FB, 16), COLW, 2)
    assert len(hl) <= 2, "hero headline over 2 lines"
    y = draw_lines(d, hl, hf, x, HERO_Y + 96, 18, INK)
    dl, df = fit_lines(d, deck, font(FD, 12), COLW, 2)
    assert len(dl) <= 2, "hero deck over 2 lines"
    y = draw_lines(d, dl, df, x, y + 2, 14, (52, 58, 72))
    d.text((x, y + 4), "WHY IT MATTERS", font=font(FB, 10), fill=RED)
    wl, wf = fit_lines(d, why, font(FD, 11), COLW, 2)
    assert len(wl) <= 2, "hero WHY over 2 lines"
    assert why.endswith("."), "WHY must be a full sentence"
    yb = draw_lines(d, wl, wf, x, y + 18, 13, INK)
    why_bottoms.append(yb)
    stat_y = max(HERO_Y + 218, yb + 6)
    assert stat_y - yb >= 6, "WHY-stat gap under 6 px"
    d.rectangle([x, stat_y, x + COLW, stat_y + 18], fill=NAVY)
    sf = font(FB, 11)
    d.text((x + 6, stat_y + 3), stat, font=sf, fill=(255, 255, 255))
    assert stat_y + 18 <= HERO_Y + HERO_H, "hero overflows its column"

# ---------------------------------------------------------------- cards 2x5
CARDS_Y = 342
ROW_H = 56
ROW_GAP = 4
CARDW = 488
CARDS = [
    ("GAZA", "[C]", "Israel kills Hamas education chief in Gaza",
     "Khaled Abu Nada and his wife killed in Deir al-Balah; 9 dead overnight, third night of strikes."),
    ("KYIV", "[C]", "Russian missiles hit Kyiv mall",
     "Desnianskyi mall struck amid 113 drones; 7 hurt overnight."),
    ("BOGOR", "[C]", "Illegal gold mine floods in Bogor",
     "13 dead, 13 missing ~100 m underground after heavy rain."),
    ("NETANYAHU", "[C]", "Judge urges dropping Netanyahu bribery charge",
     "Court recommends prosecutors drop Case 4000, the only bribery count."),
    ("NORTH KOREA", "[C]", "Kim tours nuclear plant, urges tactical nukes",
     "Kim Jong Un visits nuclear-material plant; calls for wider tactical use."),
    ("SPACEX", "[CL]", "FCC clears 1M SpaceX orbital data satellites",
     "Starmind approved 25 Nov; AI chips to process data in orbit."),
    ("UK", "[C]", "UK net migration falls to 77,000",
     "Lowest since 1997 outside the pandemic, ONS figures show."),
    ("RUSSIA", "[C]", "Russia approves record post-Soviet military budget",
     "Record peacetime-era defence spending signed off in Moscow."),
    ("BANGKOK", "[C]", "Bangkok oil depot blast hurts 7",
     "Explosion at Bangkok oil depot; fire out in ~30 minutes, unit shut."),
    ("GERMANY", "[C]", "Germany arrests 2 over synagogue plot",
     "Two Iraqi suspects held in Cologne and Heidelberg; raids carried out."),
]
# Kyiv card must carry the exact deck + stat required by the brief.
assert CARDS[1][3] == "Desnianskyi mall struck amid 113 drones; 7 hurt overnight."
for r in range(5):
    for c in range(2):
        region, tag, title, deck = CARDS[r * 2 + c]
        x = MX + c * (CARDW + 16)
        y = CARDS_Y + r * (ROW_H + ROW_GAP)
        d.rectangle([x, y, x + CARDW, y + ROW_H], fill=CARD,
                    outline=LINE, width=1)
        d.rectangle([x, y, x + 6, y + ROW_H], fill=NAVY2)
        tx = x + 14
        d.text((tx, y + 4), region, font=font(FB, 9), fill=TEAL)
        tagw = tw(d, tag, font(FB, 10))
        d.rectangle([x + CARDW - tagw - 14, y + 4, x + CARDW - 6, y + 18],
                    fill=RED if tag == "[CL]" else NAVY)
        d.text((x + CARDW - tagw - 10, y + 5), tag, font=font(FB, 10),
               fill=(255, 255, 255))
        tl, tf = fit_lines(d, title, font(FB, 13), CARDW - 24, 1)
        assert len(tl) == 1, "card title wraps: " + title
        draw_lines(d, tl, tf, tx, y + 16, 15, INK)
        dl, df = fit_lines(d, deck, font(FD, 11), CARDW - 24, 2)
        assert len(dl) <= 2, "card deck over 2 lines: " + deck
        db = draw_lines(d, dl, df, tx, y + 32, 12, (52, 58, 72))
        if region == "KYIV":
            assert len(dl) == 1, "Kyiv deck must be 1 line to fit its stat"
            d.text((tx, y + 45), "7 HURT  \u00b7  113 DRONES",
                   font=font(FB, 10), fill=RED)
MAP_Y = 644

# ---------------------------------------------------------------- map strip
MAP_H = 136  # MAP_Y=644 .. 780
d.rectangle([MX, MAP_Y, MX + CW, MAP_Y + MAP_H], fill=MAPBG,
            outline=LINE, width=1)
# Real-world map: longitude is equirectangular, latitude is Mercator,
# so every pin sits on the actual coast/region of its story. Latitudes
# are clamped to 75..-55 (Antarctica off-strip); the header band drawn
# below covers the top edge.
import math as _m


def _merc(lat):
    return _m.log(_m.tan(_m.pi / 4 + _m.radians(lat) / 2))


_MMAX = _merc(75.0)
_MMIN = _merc(-55.0)


def ll2xy(lon, lat):
    lat = max(-55.0, min(75.0, lat))
    x = MX + (lon + 180.0) / 360.0 * CW
    y = MAP_Y + 18 + (_MMAX - _merc(lat)) / (_MMAX - _MMIN) * (MAP_H - 18)
    return (round(x), round(y))


# Simplified real continent outlines (lon, lat), traced along the coasts
# so the shapes read as North/South America, Eurasia, Africa, Australia.
NORTH_AMERICA = [(-168, 66), (-158, 58), (-150, 59), (-140, 60), (-135, 57), (-130, 54), (-125, 49), (-124, 40), (-120, 34), (-114, 29), (-109, 23), (-105, 20), (-97, 16), (-92, 15), (-87, 13), (-83, 9), (-79, 9), (-81, 13), (-85, 16), (-88, 18), (-87, 21), (-90, 21), (-92, 19), (-96, 19), (-97, 26), (-94, 30), (-89, 30), (-84, 30), (-81, 25), (-80, 32), (-76, 35), (-75, 39), (-70, 42), (-68, 45), (-64, 44), (-59, 47), (-55, 47), (-59, 50), (-64, 58), (-67, 58), (-72, 62), (-77, 62), (-82, 66), (-88, 66), (-94, 69), (-105, 68), (-115, 69), (-125, 70), (-135, 69), (-145, 70), (-155, 71), (-162, 70), (-168, 66)]
GREENLAND = [(-45, 60), (-40, 64), (-32, 68), (-22, 70), (-20, 74), (-25, 78), (-35, 80), (-50, 80), (-58, 76), (-55, 70), (-52, 64), (-45, 60)]
SOUTH_AMERICA = [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18), (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-74, -50), (-70, -54), (-66, -55), (-65, -50), (-62, -45), (-58, -38), (-52, -33), (-48, -28), (-41, -23), (-39, -17), (-35, -9), (-35, -6), (-40, -3), (-44, -2), (-50, 0), (-52, 4), (-58, 6), (-62, 9), (-68, 11), (-72, 12), (-75, 10), (-79, 9)]
AFRICA = [(-6, 36), (0, 36), (10, 37), (11, 34), (15, 32), (20, 31), (25, 32), (30, 31), (32, 31), (34, 28), (35, 23), (37, 20), (39, 15), (41, 11), (43, 12), (46, 11), (51, 11), (51, 5), (48, 1), (42, -3), (40, -9), (39, -14), (36, -19), (33, -26), (32, -29), (28, -33), (20, -35), (17, -32), (15, -27), (13, -21), (12, -15), (13, -10), (12, -6), (9, -1), (9, 4), (4, 6), (-2, 5), (-8, 5), (-13, 8), (-17, 12), (-17, 15), (-16, 20), (-15, 25), (-10, 30), (-6, 33), (-6, 36)]
EURASIA = [(-9, 37), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (0, 50), (3, 51), (7, 54), (8, 57), (10, 59), (6, 58), (5, 60), (5, 62), (10, 64), (12, 66), (18, 69), (25, 71), (30, 70), (32, 68), (40, 68), (45, 68), (50, 69), (55, 68), (60, 69), (68, 69), (73, 72), (78, 72), (83, 74), (88, 75), (93, 76), (98, 76), (103, 77), (108, 74), (113, 73), (118, 73), (123, 72), (128, 71), (133, 72), (138, 72), (143, 72), (148, 71), (153, 70), (158, 69), (163, 68), (168, 66), (173, 65), (178, 65), (178, 62), (170, 60), (162, 59), (158, 53), (156, 51), (150, 59), (142, 55), (140, 50), (138, 46), (135, 43), (131, 42), (129, 40), (128, 38), (127, 36), (126, 35), (124, 37), (123, 39), (121, 38), (120, 35), (122, 32), (120, 28), (118, 25), (115, 22), (110, 20), (108, 18), (106, 10), (103, 9), (101, 13.5), (100, 10), (101, 7), (103, 2), (100, 3), (98, 8), (97, 12), (96, 16), (93, 18), (91, 22), (89, 22), (88, 22), (86, 20), (84, 18), (82, 16), (80, 13), (80, 10), (79, 8), (77, 8), (76, 10), (74, 15), (72, 20), (70, 21), (68, 23), (66, 25), (64, 25), (62, 25), (60, 25), (58, 26), (57, 26), (56, 27), (54, 26), (52, 25), (50, 26), (48, 29), (50, 29), (52, 28), (54, 27), (56, 27), (58, 25), (59, 23), (57, 20), (55, 17), (52, 15), (50, 15), (48, 14), (45, 13), (43, 12), (41, 12), (39, 15), (38, 18), (37, 20), (36, 22), (35, 24), (35, 28), (34, 30.5), (34.2, 31.5), (35, 32.5), (36, 36), (33, 36), (30, 36), (27, 37), (26, 38), (23, 36), (22, 37), (20, 39), (18, 40), (16, 38), (15, 40), (12, 42), (10, 44), (8, 44), (6, 43), (3, 43), (0, 40), (-2, 37), (-5, 36), (-9, 37)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51), (-2, 50), (-5, 50)]
JAPAN = [(130, 31), (132, 33), (134, 34), (136, 35), (138, 35), (140, 36), (141, 39), (141, 42), (142, 44), (140, 42), (139, 38), (137, 37), (135, 34), (132, 33), (130, 31)]
SUMATRA = [(95, 5), (98, 3), (101, 0), (104, -3), (106, -6), (103, -4), (100, -1), (97, 2), (95, 5)]
BORNEO = [(109, 1), (111, 3), (114, 4), (117, 6), (118, 2), (117, -2), (114, -3), (110, -3), (109, 1)]
JAVA = [(105, -5), (108, -6), (111, -6), (114, -7), (112, -9.5), (108, -9.5), (105, -7.5)]
NEW_GUINEA = [(131, -1), (135, -2), (138, -3), (141, -4), (144, -6), (147, -7), (150, -9), (147, -8), (143, -7), (140, -8), (137, -6), (134, -4), (131, -1)]
PHILIPPINES = [(120, 18), (122, 17), (122, 14), (121, 13), (123, 11), (121, 10), (120, 13), (119, 16), (120, 18)]
AUSTRALIA = [(113, -22), (114, -30), (115, -33), (118, -35), (124, -33), (129, -32), (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27), (150, -23), (146, -19), (142, -15), (142, -11), (140, -17), (136, -15), (135, -12), (132, -11), (130, -13), (126, -14), (122, -17), (118, -20), (114, -22), (113, -22)]
MADAGASCAR = [(44, -16), (47, -15), (50, -16), (49, -20), (47, -24), (45, -25), (43, -22), (43, -18), (44, -16)]
NEW_ZEALAND = [(167, -45), (170, -43), (173, -41), (175, -38), (178, -38), (176, -40), (173, -42), (170, -44), (167, -45)]
SRI_LANKA = [(80, 9), (81, 8), (80, 6), (79, 8), (80, 9)]
for poly_ll in (NORTH_AMERICA, GREENLAND, SOUTH_AMERICA, AFRICA, EURASIA,
                UK, JAPAN, SUMATRA, BORNEO, JAVA, NEW_GUINEA, PHILIPPINES,
                AUSTRALIA, MADAGASCAR, NEW_ZEALAND, SRI_LANKA):
    d.polygon([ll2xy(lon, lat) for lon, lat in poly_ll], fill=LAND)
# solid header band drawn AFTER the land polygons
d.rectangle([MX, MAP_Y, MX + CW, MAP_Y + 18], fill=NAVY)
map_title = "WORLD MAP \u2014 WHERE IT HAPPENED"
map_title_f = font(FB, 11)
d.text((MX + 8, MAP_Y + 3), map_title, font=map_title_f,
       fill=(255, 255, 255))
map_leg = "RED DOT = STORY SITE"
map_leg_f = font(FB, 11)
map_leg_w = tw(d, map_leg, map_leg_f)
map_leg_x = MX + CW - 8 - map_leg_w
d.ellipse([map_leg_x - 16, MAP_Y + 5, map_leg_x - 6, MAP_Y + 15],
          fill=RED, outline=(255, 255, 255), width=1)
d.text((map_leg_x, MAP_Y + 3), map_leg, font=map_leg_f,
       fill=(255, 255, 255))
assert map_leg_x - 18 > MX + 8 + tw(d, map_title, map_title_f), \
    "map legend collides with map title"
# 12 pins at the stories' real geographic locations (lon, lat).
# Label side per pin: above / below / left / right, with x/y offsets
# to keep every label clear of the Europe/Middle-East cluster.
PINS = [
    ("NEW YORK", -74.0, 40.7, "above", 0, 0),
    ("HORMUZ", 56.3, 26.2, "above", 17, 0),
    ("KYIV", 30.5, 50.45, "above", -11, 0),
    ("GAZA", 34.5, 31.5, "below", -22, 0),
    ("BOGOR", 106.8, -6.6, "below", 0, 0),
    ("BANGKOK", 100.5, 13.75, "above", 0, 0),
    ("LONDON", -0.13, 51.5, "left", 0, 0),
    ("BERLIN", 13.4, 52.5, "below", -4, 0),
    ("RIYADH", 46.7, 24.6, "below", 9, 0),
    ("PYONGYANG", 125.75, 39.0, "above", 0, 0),
    ("MOSCOW", 37.6, 55.75, "right", 0, -23),
    ("NAIROBI", 36.8, -1.3, "below", 0, 0),
]
label_boxes = []
pin_xy = []
lab_f = font(FB, 10)
for name, lon, lat, side, xoff, yoff in PINS:
    px, py = ll2xy(lon, lat)
    lw = tw(d, name, lab_f)
    if side == "above":
        lx = px - lw / 2 + xoff
        ly = py - 8 - 9 - 13
    elif side == "below":
        lx = px - lw / 2 + xoff
        ly = py + 8 + 9
    elif side == "left":
        lx = px - 8 - 9 - lw
        ly = py - 6
    else:  # right
        lx = px + 8 + 9
        ly = py - 6 + yoff
    box = (lx, ly, lx + lw, ly + 13)
    label_boxes.append(box)
    pin_xy.append((px, py))
for a in range(len(label_boxes)):
    for b in range(a + 1, len(label_boxes)):
        x0, y0, x1, y1 = label_boxes[a]
        u0, v0, u1, v1 = label_boxes[b]
        assert x1 <= u0 or u1 <= x0 or y1 <= v0 or v1 <= y0, \
            "map label boxes overlap"
for (px, py), box in zip(pin_xy, label_boxes):
    # dot must be >=9 px from every label box, dot-dot >=18 px
    for (x0, y0, x1, y1) in label_boxes:
        dx = max(x0 - px, 0, px - x1)
        dy = max(y0 - py, 0, py - y1)
        assert dx * dx + dy * dy >= 81, "dot too close to a label box"
for i in range(len(pin_xy)):
    for j in range(i + 1, len(pin_xy)):
        dx = pin_xy[i][0] - pin_xy[j][0]
        dy = pin_xy[i][1] - pin_xy[j][1]
        assert dx * dx + dy * dy >= 18 * 18, "dots too close"
for (name, lon, lat, side, xoff, yoff), (px, py), box in zip(
        PINS, pin_xy, label_boxes):
    if side in ("left", "right"):
        # short leader line from the dot to the offset label box
        cx = min(max(px, box[0]), box[2])
        cy = min(max(py, box[1]), box[3])
        d.line([(px, py), (cx, cy)], fill=GREY, width=1)
    d.text((box[0], box[1]), name, font=lab_f, fill=INK)
    d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
              outline=(255, 255, 255), width=2)
    d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(255, 255, 255))
# pixel scan: zero red pixels inside any label box
px = img.load()
for (x0, y0, x1, y1) in label_boxes:
    for sx in range(int(x0), int(x1)):
        for sy in range(int(y0), int(y1)):
            r, g, b = px[sx, sy]
            assert not (r > 150 and g < 100 and b < 100), \
                "red pixel inside a map label box"

# ---------------------------------------------------------------- ALSO x37
ALSO_Y = 786
d.text((MX, ALSO_Y), "ALSO ON 26 NOVEMBER",
       font=font(FB, 12), fill=NAVY)
d.line([(MX, ALSO_Y + 18), (MX + CW, ALSO_Y + 18)], fill=NAVY, width=2)
ALSO = [
    ("[R]", "Eisenkot seals first Israel coalition deal."),
    ("[C]", "Merz: Russia's ambitions go beyond Ukraine."),
    ("[R]", "UK on alert over drone threat to airbases."),
    ("[C]", "Norse Atlantic suspends all flights."),
    ("[C]", "Poundland in administration; 11,000 jobs at risk."),
    ("[C]", "Malaysia sues Google for $146m."),
    ("[C]", "Kenya court halts US-backed Ebola facility."),
    ("[R]", "Belarus offers to fly Zelensky; he declines."),
    ("[C]", "Kushner: Putin \u201cgrandmaster of politics\u201d, \u201chistoric figure\u201d."),
    ("[C]", "Estonia decides to close its border."),
    ("[C]", "Copernicus: longest stretch above 2\u00b0C."),
    ("[R]", "Nvidia halts AI server shipments to 4 countries."),
    ("[C]", "US Bitcoin funds hit a record $4.94bn."),
    ("[R]", "Savasleyka: 5 jets damaged (3 MiG-31, 2 Su-34)."),
    ("[R]", "Subkhankulovo pump station ablaze in Bashkortostan."),
    ("[R]", "Kharkiv: couple, 37 and 38, killed in strike."),
    ("[R]", "Kryvyi Rih: 18 hurt in Russian strikes."),
    ("[C]", "Philadelphia Thanksgiving parade also cancelled."),
    ("[C]", "UN's Turk warns of atrocity-crime risk in Gaza."),
    ("[C]", "OPEC+ meets 29 Nov on 2027 output."),
    ("[C]", "Gold at $3,572/oz, down 8% in a month."),
    ("[CL]", "Ras Tanura: Houthi claim strike, 25 Nov."),
    ("[C]", "UKMTO 222-26: blast west of Dubai; crew safe."),
    ("[C]", "Trump disputes Q3 GDP revised up to 4.3%."),
    ("[R]", "Mamdani to miss Sat parade after leg surgery."),
    ("[C]", "NBC airs 2025 parade Thu; live parade Sat."),
    ("[C]", "Macy's balloons inflated, then deflated Wed night."),
    ("[C]", "Wall Street shut; futures +0.5%."),
    ("[R]", "Cargo ship near Odesa claimed hit."),
    ("[CL]", "Russia says Kyiv strikes hit drone-linked sites."),
    ("[CL]", "UKMTO 223-26 (25 Nov): blast east of Khasab."),
    ("[C]", "Dollar flat at 103.71."),
    ("[C]", "NYC balloon rule: grounded above 23 mph wind."),
    ("[C]", "Indonesia faces 18% in US tariff plan."),
    ("[C]", "Nvidia fell 3.91% Wed to $149.30."),
    ("[CL]", "Houthi claim strike on Riyadh district, 25 Nov."),
    ("[C]", "Brent crude +0.9% Thu to $93.8."),
]
assert len(ALSO) == 37, "ALSO must hold 37 items"
assert len(HEROES) + len(CARDS) + len(ALSO) == 50, "total must be 50 stories"
also_f = font(FD, 10)
COL_A = [MX, MX + 333, MX + 666]
COL_AW = 326
for col in range(3):
    items = ALSO[col::3]
    y = ALSO_Y + 24
    for tag, text in items:
        full = tag + " " + text
        lines = wrap(d, full, also_f, COL_AW)
        assert len(lines) <= 2, "ALSO item wraps past 2 lines: " + full
        assert "\u2026" not in full, "ellipsis forbidden"
        y = draw_lines(d, lines, also_f, COL_A[col], y, 12, (38, 44, 58))
    if col == 0:
        also_bottom = y
assert also_bottom <= 972, "ALSO overflows into timeline"
# timeline + footer
TL_Y = 976
d.line([(MX, TL_Y - 4), (MX + CW, TL_Y - 4)], fill=LINE, width=1)
tl = ("TIMELINE \u2014 OVERNIGHT Kyiv missile strike  \u00b7  10:00 NYC wind warning  "
      "\u00b7  MORNING Europe rebounds  \u00b7  MIDDAY IRGC mine claim  "
      "\u00b7  EVENING Gaza toll 9  \u00b7  SAT 08:30 Parade returns")
tlf = font(FB, 10)
tl_lines = wrap(d, tl, tlf, CW)
assert len(tl_lines) == 1, "timeline must be one line"
d.text((MX, TL_Y), tl_lines[0], font=tlf, fill=INK)
ft = font(FD, 9)
src_txt = ("Sources: Reuters  \u00b7  AP  \u00b7  BBC  \u00b7  CNN  \u00b7  ONS  "
           "\u00b7  UKMTO  \u00b7  KCNA  \u00b7  FCC  \u00b7  All events 26 Nov 2026 "
           "unless marked  \u00b7  50 stories, 12 map pins")
d.text((MX, 996), src_txt, font=ft, fill=GREY)
tag_leg = "[C] CONFIRMED \u00b7 [R] REPORTED \u00b7 [CL] CLAIM / 25 NOV EVENT"
tag_leg_f = font(FB, 9)
tag_leg_w = tw(d, tag_leg, tag_leg_f)
assert MX + tw(d, src_txt, ft) + 20 <= MX + CW - tag_leg_w, \
    "tag legend collides with footer Sources"
d.text((MX + CW - tag_leg_w, 996), tag_leg, font=tag_leg_f, fill=GREY)
d.text((MX, 1010), "news-image-20261126  \u00b7  b54  \u00b7  layout V52",
       font=ft, fill=GREY)

img.save(OUT, optimize=True)
data = open(OUT, "rb").read()
print("stories=50 heroes=3 cards=10 also=37 pins=12")
print("sha256=" + hashlib.sha256(data).hexdigest())
print("bytes=%d size=%sx%s" % (len(data), W, H))
assert len(data) <= 1048576, "entry over 1 MiB"
assert W <= 1024 and H <= 1024, "entry over 1024 px"
print("ASSERTS PASS")
