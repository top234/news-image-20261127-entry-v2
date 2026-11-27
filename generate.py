#!/usr/bin/env python3
"""news-image-20261127 entry v2 -- "The World in One Day" (Friday 27 Nov 2026).

Draws a 1024x1024 PNG news poster from FACTS.md only (32 verified stories).
Deterministic: fixed fonts, no timestamps, no randomness, no network.
Usage: python3 generate.py <output-png-path>
Exits 1 on any text overflow / truncation (guard against clipped text).
"""
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = sys.argv[1] if len(sys.argv) > 1 else "entry.png"

FD = "/usr/share/fonts/truetype/dejavu/"
def F(bold=False, serif=False, size=14):
    if serif:
        p = FD + ("DejaVuSerif-Bold.ttf" if bold else "DejaVuSerif.ttf")
    else:
        p = FD + ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
    return ImageFont.truetype(p, size)

WARNINGS = []
def warn(msg):
    WARNINGS.append(msg)
    print("WARNING:", msg, file=sys.stderr)

def textw(draw, s, font):
    return draw.textlength(s, font=font)

def wrap(draw, s, font, maxw):
    """Greedy word wrap; returns list of lines."""
    lines, cur = [], ""
    for word in s.split(" "):
        t = (cur + " " + word).strip()
        if textw(draw, t, font) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

def fit_lines(draw, s, font, maxw, max_lines, label):
    """Wrap to max_lines; warn if it does not fit."""
    lines = wrap(draw, s, font, maxw)
    if len(lines) > max_lines:
        warn(f"{label}: needs {len(lines)} lines, max {max_lines}: {s!r}")
        lines = lines[:max_lines]
    # single-word overflow check
    for ln in lines:
        if textw(draw, ln, font) > maxw:
            warn(f"{label}: line overflows: {ln!r}")
    return lines

def draw_lines(draw, lines, x, y, font, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y

def one_line(draw, s, font, maxw, label):
    """Single line; warn if it overflows (caller must shorten text)."""
    if textw(draw, s, font) > maxw:
        warn(f"{label}: overflows ({textw(draw, s, font):.0f}px > {maxw}px): {s!r}")
    return s

# ---------------- palette ----------------
NAVY   = (15, 42, 68)
NAVY2  = (23, 62, 96)
GOLD   = (232, 163, 61)
GOLDL  = (255, 244, 214)
INK    = (24, 28, 34)
GREY   = (90, 98, 108)
LGREY  = (230, 233, 236)
PAPER  = (255, 255, 255)
CREAM  = (250, 247, 240)
OCEAN  = (214, 231, 245)
LAND   = (226, 228, 196)
LANDLN = (150, 158, 130)
RED    = (178, 44, 36)
REDBG  = (253, 236, 234)
BLUE   = (31, 97, 141)
GREEN  = (30, 132, 73)
PURPLE = (125, 60, 152)
AMBER  = (183, 149, 11)
SLATE  = (93, 109, 126)

REGION = {
    "MIDDLE EAST": RED, "AMERICAS": BLUE, "EUROPE": GREEN,
    "ASIA-PACIFIC": PURPLE, "AFRICA": AMBER, "WORLD": SLATE,
}

# ---------------- data (FACTS.md only) ----------------
HEROES = [
    dict(num=1, tag="THU 26 NOV", region="MIDDLE EAST", color=(178, 44, 36),
         head="DRONE STRIKE KILLS TWO ITALIANS IN KUWAIT",
         body="Two Italian technicians killed at a Kuwait air-defence station. Italy and Kuwait blame Iran; Tehran denies it. Two more wounded.",
         scene="radar"),
    dict(num=2, tag="THU 26 NOV", region="AMERICAS", color=(31, 97, 141),
         head="THANKSGIVING STORM BATTERS THE US",
         body="Nor'easter and Midwest snow: 800,000+ lost power, 1,500+ flights delayed. The 100th Macy's Parade moves to Sat 28 Nov.",
         scene="storm"),
    dict(num=3, tag="THU 26 NOV", region="MIDDLE EAST", color=(178, 44, 36),
         head="ISRAELI STRIKES KILL 10 IN GAZA",
         body="Strikes hit central and northern Gaza. A Hamas official and his wife were among the dead in Deir al-Balah. Ceasefire under strain.",
         scene="gaza"),
]

# medium cards #4-13: (num, headline, one-line fact, region, icon)
CARDS = [
    (4,  "BANGKOK REFINERY BLAST", "Explosion and fire injure 9, 3\u20134 critical; all units shut.", "ASIA-PACIFIC", "flame"),
    (5,  "TANKER SINKS OFF IBIZA", "Med Emre capsizes with 7,000 t of diesel; 17 crew rescued, 1 dies.", "EUROPE", "ship"),
    (6,  "TRUMP TARGETS \u2018FAKE\u2019 GDP", "Seeks a probe after growth is revised sharply up to 4.3%.", "AMERICAS", "chart"),
    (7,  "CHESS: GUKESH v SINDAROV", "Marathon draw in Game 3; nothing separates them after three games.", "WORLD", "chess"),
    (8,  "UK MIGRATION FALLS", "Net migration lowest since 1997, excluding the pandemic.", "EUROPE", "down"),
    (9,  "EBOLA PASSES 12,000", "Congo outbreak: 12,021 cases, nearly half dead \u2014 fastest on record.", "AFRICA", "virus"),
    (10, "HONG KONG, ONE YEAR ON", "168 died in the 26 Nov 2025 fire; families laid flowers at Tai Po.", "ASIA-PACIFIC", "candle"),
    (11, "NEPAL LANDSLIDE DEAD", "Government begins declaring 4,000 missing victims dead.", "ASIA-PACIFIC", "mountain"),
    (12, "UK TRAIN KNIFEMAN GUILTY", "Anthony Williams, 33, guilty of 14 counts of attempted murder.", "EUROPE", "gavel"),
    (13, "MUSK: EVERY US CHILD GETS SPACEX SHARES", "Musk says every US child will get two SpaceX shares.", "AMERICAS", "rocket"),
]

# ALSO list #14-32: (num, headline, short fact)
ALSO = [
    (14, "DEPARDIEU TO STAND TRIAL", "court rules on alleged 2018 rape"),
    (15, "TRUMP TO PUTIN: PULL BACK", "urged not to expand the Ukraine war"),
    (16, "ZELENSKY TO BBC", "Zelensky says Ukraine hit a Russian warship in Libya"),
    (17, "BLACK FRIDAY", "NZ warns 1 in 3 retailers raised prices"),
    (18, "NZ ELECTION FINAL", "coalition holds a slim majority, 67 of 131"),
    (19, "INDIA TOP COURT", "judicial member must confirm PMLA attachments"),
    (20, "SCHOOL BOMB THREATS", "schools in Germany and Denmark threatened"),
    (21, "POPE\u2019S DIARIES", "visions of the devil; a two-year spiritual crisis"),
    (22, "UN: 47,000 WOMEN KILLED", "by relatives in 2025, about five an hour"),
    (23, "IRANIAN SINGER LASHED", "Parastoo Ahmadi gets 74 lashes, no hijab"),
    (24, "CHINA DEATH FOR SPYING", "official sentenced to death for spying"),
    (25, "EARTH ABOVE 2\u00b0C", "2\u00b0C+ above pre-industrial for 6 days, 18\u201323 Nov"),
    (26, "KIM: PERMANENT NUCLEAR ARMAMENT", "accuses US of raising threats"),
    (27, "BELGIUM SATELLITE FACTORY", "Europe\u2019s largest, makes 500 satellites"),
    (28, "US ARMY DETONATES EXPLOSIVES", "toxic lead explosives in Iowa"),
    (29, "SPAIN VOTES", "elections: what to know and what\u2019s at stake"),
    (30, "MYANMAR DEFIES ICJ", "refuses parts of the genocide ruling"),
    (31, "HIV JAB REACHES AFRICA", "cheaper prevention jab brings hope"),
    (32, "UK RESERVISTS CALLED", "threat environment rises, minister says"),
]

NUMBERS = [
    ("2", "Italians killed in the Kuwait drone strike"),
    ("800,000+", "without power in the US Thanksgiving storm"),
    ("9", "hurt in the Bangkok refinery blast"),
    ("12,021", "Ebola cases in Congo"),
    ("7,000 t", "of diesel adrift off Ibiza"),
    ("168", "mourned, Hong Kong fire of 26 Nov 2025"),
]

TIMELINE = [
    ("THU", "Drone strike kills two Italians in Kuwait"),
    ("THU 2 PM ET", "1,500+ US flights delayed, 413 cancelled"),
    ("THU DAWN", "Strike hits a Gaza home; 10 killed"),
    ("THU", "100th Macy\u2019s Parade postponed to Sat 28 Nov"),
    ("FRI 00:30 GMT", "Press time: 32 stories filed"),
    ("FRI", "Black Friday sales begin; NZ warns on prices"),
    ("FRI", "NZ final results: coalition holds 67 of 131"),
]

# map pins: (story num, label, lon, lat, label dx, dy)
PINS = [
    (1,  "Kuwait",      47.5,  29.0,  12, -18),
    (2,  "New York",   -74.0,  40.7, -62, -14),
    (3,  "Gaza",        34.5,  31.5,  -4,  12),
    (4,  "Bangkok",    100.5,  13.7, -66,  10),
    (5,  "Ibiza",        1.4,  38.9, -50,   6),
    (8,  "London",      -0.1,  51.5,  12, -18),
    (9,  "Congo",       23.0,  -2.0,  10,   2),
    (10, "Hong Kong",  114.2,  22.3,  12,  -6),
    (11, "Nepal",       84.0,  28.0, -44,   8),
    (18, "New Zealand", 172.0, -41.0, -78, -14),
]

# simplified continent outlines (lon, lat) -- stylised, not survey shapes
CONTINENTS = [
    # North America
    [(-168,66),(-150,70),(-135,69),(-125,71),(-110,72),(-95,80),(-85,79),(-80,73),(-70,62),(-60,55),(-55,47),(-65,44),(-70,42),(-75,35),(-80,26),(-81,25),(-84,30),(-89,21),(-92,15),(-87,13),(-83,9),(-79,9),(-84,11),(-90,14),(-95,16),(-97,16),(-104,20),(-109,23),(-114,29),(-120,34),(-124,40),(-124,48),(-132,56),(-145,60),(-158,58),(-165,60)],
    # Greenland
    [(-58,64),(-45,60),(-40,65),(-32,68),(-22,70),(-25,76),(-40,80),(-55,77),(-60,74)],
    # South America
    [(-79,9),(-72,12),(-62,10),(-52,5),(-50,0),(-44,-3),(-35,-8),(-39,-15),(-40,-22),(-48,-28),(-57,-38),(-65,-41),(-68,-50),(-70,-54),(-73,-50),(-73,-37),(-71,-20),(-77,-12),(-81,-6),(-80,1)],
    # Europe
    [(-10,36),(-9,43),(-2,44),(-4,48),(-1,50),(3,51),(5,53),(8,57),(10,59),(18,56),(21,55),(24,59),(28,60),(24,65),(18,69),(14,71),(20,70),(26,71),(30,70),(35,68),(40,68),(44,68),(48,69),(52,69),(56,69),(60,69),(66,69),(68,72),(72,73),(70,71),(65,68),(60,66),(55,62),(50,58),(45,52),(40,48),(38,46),(34,45),(30,46),(28,44),(24,40),(23,37),(26,36),(30,36),(33,36),(36,36),(32,40),(28,43),(26,45),(22,45),(18,45),(14,45),(11,44),(8,44),(4,43),(0,40),(-2,37),(-6,36),(-9,37)],
    # Africa
    [(-6,35),(-10,31),(-16,21),(-17,15),(-16,12),(-13,8),(-8,5),(-4,5),(6,4),(9,4),(13,-1),(12,-6),(13,-12),(12,-18),(14,-22),(16,-29),(18,-34),(25,-34),(32,-29),(35,-24),(40,-16),(40,-10),(42,-4),(46,-1),(51,2),(51,11),(46,11),(42,13),(39,16),(38,19),(37,22),(34,27),(32,31),(27,33),(22,33),(16,32),(11,34),(10,37)],
    # Asia (full perimeter: Levant -> Arabia -> India -> SE Asia -> China coast
    # -> Pacific north -> Arctic coast -> Urals/Caucasus -> close)
    [(32,36),(34,30),(38,24),(42,17),(45,13),(50,14),(55,17),(59,22),(58,25),(55,26),(52,27),(50,29),(48,30),(50,28),(52,26),(54,25),(56,27),(58,26),(60,25),(62,25),(66,25),(68,24),(70,22),(72,20),(74,16),(76,11),(77,8),(80,9),(80,14),(82,17),(85,19),(88,22),(91,22),(92,21),(94,18),(96,16),(98,12),(100,8),(103,2),(104,7),(106,10),(109,13),(109,18),(106,20),(108,21),(110,20),(112,22),(116,23),(118,25),(120,28),(121,31),(122,32),(120,35),(122,38),(124,40),(126,40),(128,38),(127,35),(129,35),(130,33),(132,33),(134,34),(136,34),(138,35),(140,36),(140,39),(142,42),(141,45),(141,50),(142,55),(142,60),(150,60),(158,60),(162,62),(168,66),(178,65),(178,68),(170,70),(160,72),(150,72),(140,72),(130,72),(120,73),(110,74),(100,76),(90,75),(80,73),(70,72),(68,69),(64,68),(60,69),(56,68),(52,68),(48,68),(44,68),(40,68),(36,67),(33,65),(31,62),(30,60),(30,56),(32,52),(34,48),(36,45),(38,43),(40,42),(38,41),(36,40),(34,38)],
    # Australia
    [(113,-22),(114,-30),(115,-35),(120,-34),(124,-33),(129,-32),(132,-32),(135,-35),(138,-35),(140,-38),(145,-38),(150,-37),(153,-32),(153,-27),(150,-22),(146,-19),(142,-11),(137,-12),(135,-15),(132,-12),(130,-13),(126,-14),(122,-17),(118,-20),(114,-22)],
]

# ---------------- icons & scenes ----------------
def draw_icon(d, kind, cx, cy, r, ink):
    """Small pictogram centred at (cx, cy) inside radius r. ink = (r,g,b)."""
    if kind == "flame":
        d.polygon([(cx, cy - r), (cx + r * 0.75, cy + r * 0.4), (cx + r * 0.3, cy + r * 0.9),
                   (cx - r * 0.3, cy + r * 0.9), (cx - r * 0.75, cy + r * 0.4)], fill=ink)
        d.ellipse([cx - r * 0.3, cy - r * 0.1, cx + r * 0.3, cy + r * 0.6], fill=(255, 214, 90))
    elif kind == "ship":
        d.polygon([(cx - r, cy + r * 0.1), (cx + r, cy + r * 0.1), (cx + r * 0.7, cy + r * 0.8),
                   (cx - r * 0.7, cy + r * 0.8)], fill=ink)
        d.rectangle([cx - r * 0.5, cy - r * 0.7, cx - r * 0.1, cy + r * 0.1], fill=ink)
        d.rectangle([cx + r * 0.1, cy - r * 0.4, cx + r * 0.45, cy + r * 0.1], fill=ink)
    elif kind == "chart":
        for i, h in enumerate((0.45, 0.75, 1.0)):
            x0 = cx - r + i * (2 * r / 3)
            d.rectangle([x0, cy + r - h * 2 * r, x0 + r * 0.45, cy + r], fill=ink)
    elif kind == "chess":
        s = 2 * r / 3
        for i in range(3):
            for j in range(3):
                if (i + j) % 2 == 0:
                    d.rectangle([cx - r + i * s, cy - r + j * s, cx - r + (i + 1) * s, cy - r + (j + 1) * s], fill=ink)
        d.rectangle([cx - r, cy - r, cx + r, cy + r], outline=ink, width=2)
    elif kind == "down":
        d.line([(cx, cy - r), (cx, cy + r * 0.6)], fill=ink, width=4)
        d.polygon([(cx - r * 0.7, cy + r * 0.1), (cx + r * 0.7, cy + r * 0.1), (cx, cy + r)], fill=ink)
    elif kind == "virus":
        d.ellipse([cx - r * 0.6, cy - r * 0.6, cx + r * 0.6, cy + r * 0.6], fill=ink)
        for a in range(0, 360, 45):
            import math
            x1 = cx + r * 0.6 * math.cos(math.radians(a)); y1 = cy + r * 0.6 * math.sin(math.radians(a))
            x2 = cx + r * 1.0 * math.cos(math.radians(a)); y2 = cy + r * 1.0 * math.sin(math.radians(a))
            d.line([(x1, y1), (x2, y2)], fill=ink, width=3)
    elif kind == "candle":
        d.rectangle([cx - r * 0.3, cy - r * 0.3, cx + r * 0.3, cy + r], fill=ink)
        d.polygon([(cx, cy - r), (cx + r * 0.35, cy - r * 0.2), (cx, cy + r * 0.2), (cx - r * 0.35, cy - r * 0.2)], fill=(255, 190, 60))
    elif kind == "mountain":
        d.polygon([(cx - r, cy + r), (cx - r * 0.3, cy - r * 0.8), (cx + r * 0.1, cy - r * 0.1),
                   (cx + r * 0.4, cy - r * 0.6), (cx + r, cy + r)], fill=ink)
        d.polygon([(cx - r * 0.3, cy - r * 0.8), (cx - r * 0.05, cy - r * 0.35), (cx - r * 0.55, cy - r * 0.35)], fill=(255, 255, 255))
    elif kind == "gavel":
        d.rectangle([cx - r, cy - r * 0.55, cx + r * 0.1, cy - r * 0.05], fill=ink)
        d.line([(cx - r * 0.2, cy - r * 0.3), (cx + r * 0.7, cy + r * 0.7)], fill=ink, width=4)
        d.line([(cx - r * 0.7, cy + r * 0.85), (cx + r * 0.7, cy + r * 0.85)], fill=ink, width=3)
    elif kind == "rocket":
        d.polygon([(cx, cy - r), (cx + r * 0.45, cy + r * 0.3), (cx, cy + r * 0.1), (cx - r * 0.45, cy + r * 0.3)], fill=ink)
        d.polygon([(cx - r * 0.45, cy + r * 0.3), (cx - r * 0.8, cy + r * 0.9), (cx - r * 0.1, cy + r * 0.6)], fill=ink)
        d.polygon([(cx + r * 0.45, cy + r * 0.3), (cx + r * 0.8, cy + r * 0.9), (cx + r * 0.1, cy + r * 0.6)], fill=ink)
        d.polygon([(cx, cy + r * 0.5), (cx + r * 0.3, cy + r), (cx - r * 0.3, cy + r)], fill=(255, 170, 40))

def draw_scene(d, kind, x, y, w, h):
    """Drawn scene strip inside a hero panel: box (x, y, w, h)."""
    if kind == "radar":
        d.rectangle([x, y, x + w, y + h], fill=(28, 46, 66))
        d.ellipse([x + w * 0.08, y + h * 0.1, x + w * 0.42, y + h * 0.95], outline=(120, 180, 210), width=2)
        d.ellipse([x + w * 0.16, y + h * 0.25, x + w * 0.34, y + h * 0.8], outline=(120, 180, 210), width=2)
        d.line([(x + w * 0.25, y + h * 0.95), (x + w * 0.25, y + h * 0.45)], fill=(200, 210, 220), width=3)
        d.polygon([(x + w * 0.25, y + h * 0.45), (x + w * 0.38, y + h * 0.2), (x + w * 0.30, y + h * 0.42)], fill=(200, 210, 220))
        # drone
        dx, dy = x + w * 0.72, y + h * 0.42
        d.ellipse([dx - 22, dy - 6, dx + 22, dy + 6], fill=(232, 163, 61))
        d.line([(dx - 30, dy - 12), (dx + 30, dy - 12)], fill=(255, 255, 255), width=2)
        d.line([(dx - 30, dy + 12), (dx + 30, dy + 12)], fill=(255, 255, 255), width=2)
        d.ellipse([dx - 4, dy - 4, dx + 4, dy + 4], fill=(178, 44, 36))
        d.text((x + w * 0.52, y + h * 0.68), "AIR-DEFENCE STATION", font=F(size=10), fill=(180, 200, 220))
    elif kind == "storm":
        d.rectangle([x, y, x + w, y + h], fill=(52, 73, 94))
        for (ox, oy, r) in ((0.16, 0.42, 20), (0.32, 0.32, 26), (0.48, 0.42, 20), (0.40, 0.30, 22)):
            d.ellipse([x + w * ox - r, y + h * oy - r, x + w * ox + r, y + h * oy + r], fill=(120, 135, 150))
        d.polygon([(x + w * 0.30, y + h * 0.55), (x + w * 0.24, y + h * 0.75), (x + w * 0.30, y + h * 0.75),
                   (x + w * 0.26, y + h * 0.95), (x + w * 0.36, y + h * 0.68), (x + w * 0.30, y + h * 0.68)], fill=(255, 214, 90))
        for i in range(6):
            rx = x + w * (0.55 + i * 0.07)
            d.line([(rx, y + h * 0.45), (rx - 6, y + h * 0.8)], fill=(140, 170, 205), width=2)
        # deflated balloon, sagging
        bx, by = x + w * 0.72, y + h * 0.38
        d.ellipse([bx - 26, by - 10, bx + 26, by + 8], fill=(200, 60, 50))
        d.line([(bx, by + 8), (bx + 8, y + h * 0.9)], fill=(220, 220, 220), width=2)
        d.text((x + w * 0.55, y + h * 0.82), "PARADE BALLOON DOWN", font=F(size=10), fill=(200, 210, 220))
    elif kind == "gaza":
        d.rectangle([x, y, x + w, y + h], fill=(64, 52, 48))
        d.rectangle([x, y + h * 0.72, x + w, y + h], fill=(232, 163, 61))
        for (bx, bw, bh) in ((0.05, 0.16, 0.55), (0.24, 0.13, 0.68), (0.40, 0.18, 0.48), (0.60, 0.14, 0.62), (0.77, 0.17, 0.52)):
            d.rectangle([x + w * bx, y + h * (0.72 - bh), x + w * (bx + bw), y + h * 0.72], fill=(38, 32, 30))
            for wy in (0.2, 0.45):
                d.rectangle([x + w * (bx + 0.03), y + h * (0.72 - bh + wy * bh), x + w * (bx + 0.07), y + h * (0.72 - bh + wy * bh) + 5], fill=(255, 214, 120))
        for (sx, sy, r) in ((0.32, 0.16, 12), (0.35, 0.10, 9), (0.68, 0.14, 11)):
            d.ellipse([x + w * sx - r, y + h * sy - r, x + w * sx + r, y + h * sy + r], fill=(150, 145, 140))
        d.text((x + w * 0.05, y + h * 0.80), "DEIR AL-BALAH, AT DAWN", font=F(size=10), fill=(40, 30, 26))

# ---------------- map projection ----------------
MAP_X0, MAP_Y0, MAP_X1, MAP_Y1 = 16, 660, 596, 790
def proj(lon, lat):
    mx = MAP_X0 + (lon + 180.0) / 360.0 * (MAP_X1 - MAP_X0)
    my = MAP_Y0 + (85.0 - lat) / 145.0 * (MAP_Y1 - MAP_Y0)
    return (mx, my)

def draw_map(d):
    d.rectangle([8, 632, 604, 790], outline=LGREY, width=1)
    d.text((16, 638), "WHERE IT HAPPENED  \u2014  WORLD MAP (PINS ILLUSTRATIVE)", font=F(bold=True, size=11), fill=NAVY)
    d.rectangle([MAP_X0, MAP_Y0, MAP_X1, MAP_Y1], fill=OCEAN)
    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LANDLN)
    # graticule hints
    for lon in (-120, -60, 0, 60, 120):
        x = proj(lon, 0)[0]
        d.line([(x, MAP_Y0), (x, MAP_Y1)], fill=(190, 210, 228), width=1)
    f_pin = F(bold=True, size=10)
    f_lab = F(bold=True, size=9)
    for num, label, lon, lat, dx, dy in PINS:
        px, py = proj(lon, lat)
        lx, ly = px + dx, py + dy
        lw = d.textlength(label, font=f_lab)
        if abs(dx) > 14 or abs(dy) > 14:
            d.line([(px, py), (lx + lw / 2, ly + 5)], fill=(120, 125, 130), width=1)
        d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=RED, outline=(255, 255, 255), width=2)
        tw = d.textlength(str(num), font=f_pin)
        d.text((px - tw / 2, py - 7), str(num), font=f_pin, fill=(255, 255, 255))
        d.rectangle([lx - 2, ly - 1, lx + lw + 2, ly + 11], fill=(255, 255, 255))
        d.text((lx, ly), label, font=f_lab, fill=INK)

# ---------------- layout ----------------
img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

# ---- masthead (0-86) ----
d.rectangle([0, 0, W, 86], fill=NAVY)
d.rectangle([0, 86, W, 88], fill=GOLD)
d.text((16, 8), "THE WORLD IN ONE DAY", font=F(bold=True, serif=True, size=38), fill=(255, 255, 255))
d.text((16, 52), "FRIDAY 27 NOVEMBER 2026", font=F(bold=True, size=21), fill=GOLD)
d.text((W - 16 - d.textlength("32 STORIES  \u2022  6 REGIONS", font=F(bold=True, size=15)), 14),
       "32 STORIES  \u2022  6 REGIONS", font=F(bold=True, size=15), fill=(255, 255, 255))
d.text((W - 16 - d.textlength("BLACK FRIDAY  \u2022  PRESS TIME 00:30 GMT", font=F(size=13)), 56),
       "BLACK FRIDAY  \u2022  PRESS TIME 00:30 GMT", font=F(size=13), fill=(200, 214, 228))

# ---- DATE CHECK bar (88-130) ----
d.rectangle([0, 88, W, 130], fill=GOLDL)
d.rectangle([0, 88, 8, 130], fill=GOLD)
f_dc = F(size=14)
one_line(d, "DATE CHECK  \u2014  Today is Friday 27 November 2026 (Black Friday). Thanksgiving was Thu 26 Nov.",
         F(bold=True, size=14), 992, "datecheck-1")
one_line(d, "The 100th Macy\u2019s Parade, due yesterday, is postponed to Saturday 28 Nov \u2014 a first in 100 years.",
         f_dc, 992, "datecheck-2")
d.text((16, 92), "DATE CHECK  \u2014  Today is Friday 27 November 2026 (Black Friday). Thanksgiving was Thu 26 Nov.",
       font=F(bold=True, size=14), fill=INK)
d.text((16, 110), "The 100th Macy\u2019s Parade, due yesterday, is postponed to Saturday 28 Nov \u2014 a first in 100 years.",
       font=f_dc, fill=INK)

# ---- heroes (138-398) ----
HY0, HY1, HW = 138, 398, 328
for i, h in enumerate(HEROES):
    x0 = 8 + i * (HW + 8)
    x1 = x0 + HW
    d.rectangle([x0, HY0, x1, HY1], fill=PAPER, outline=LGREY, width=1)
    d.rectangle([x0, HY0, x1, HY0 + 5], fill=h["color"])
    # number badge + tag
    d.ellipse([x0 + 12, HY0 + 16, x0 + 42, HY0 + 46], fill=h["color"])
    f_num = F(bold=True, size=17)
    tw = d.textlength(str(h["num"]), font=f_num)
    d.text((x0 + 27 - tw / 2, HY0 + 21), str(h["num"]), font=f_num, fill=(255, 255, 255))
    d.text((x0 + 50, HY0 + 20), h["tag"], font=F(bold=True, size=13), fill=h["color"])
    d.text((x0 + 50, HY0 + 38), h["region"], font=F(bold=True, size=11), fill=GREY)
    # headline, large for thumbnail legibility
    f_head = F(bold=True, size=20)
    lines = fit_lines(d, h["head"], f_head, HW - 24, 2, f"hero{i+1}-head")
    y = draw_lines(d, lines, x0 + 12, HY0 + 56, f_head, INK, 26)
    # body
    f_body = F(size=13)
    blines = fit_lines(d, h["body"], f_body, HW - 24, 3, f"hero{i+1}-body")
    y = draw_lines(d, blines, x0 + 12, y + 4, f_body, (50, 56, 64), 17)
    if y > HY1 - 76:
        warn(f"hero{i+1}: body reaches y={y}, scene starts {HY1 - 72}")
    # scene strip at bottom
    draw_scene(d, h["scene"], x0 + 8, HY1 - 72, HW - 16, 64)

# ---- medium cards #4-13 (406-626) ----
CY0 = 406
for r in range(5):
    for c in range(2):
        num, head, fact, region, icon = CARDS[r * 2 + c]
        x0 = 8 + c * 504
        y0 = CY0 + r * 44
        x1, y1 = x0 + 496, y0 + 40
        d.rectangle([x0, y0, x1, y1], fill=CREAM, outline=LGREY, width=1)
        d.rectangle([x0, y0, x0 + 4, y1], fill=REGION[region])
        # icon disc
        d.ellipse([x0 + 12, y0 + 5, x0 + 42, y0 + 35], fill=(255, 255, 255), outline=REGION[region], width=2)
        draw_icon(d, icon, x0 + 27, y0 + 20, 10, REGION[region])
        # headline + fact, one line each
        f_ch = F(bold=True, size=14)
        one_line(d, f"{num}.  {head}", f_ch, 496 - 48 - 8, f"card{num}-head")
        d.text((x0 + 50, y0 + 3), f"{num}.  {head}", font=f_ch, fill=INK)
        f_cf = F(size=12)
        one_line(d, fact, f_cf, 496 - 48 - 8, f"card{num}-fact")
        d.text((x0 + 50, y0 + 21), fact, font=f_cf, fill=(60, 66, 74))

# ---- map + timeline (634-790) ----
draw_map(d)
# timeline panel
d.rectangle([612, 632, 1016, 790], outline=LGREY, width=1)
d.text((624, 638), "THE DAY IN UTC  \u2014  THU 26 NOV  \u2192  FRI 27 NOV", font=F(bold=True, size=11), fill=NAVY)
d.line([(624, 656), (1004, 656)], fill=LGREY, width=1)
ty = 664
f_tt = F(bold=True, size=11)
f_tx = F(size=11)
for t, txt in TIMELINE:
    d.text((624, ty), t, font=f_tt, fill=RED)
    tw = d.textlength(t, font=f_tt)
    one_line(d, txt, f_tx, 1004 - 624 - tw - 8, f"timeline-{t}")
    d.text((624 + tw + 8, ty), txt, font=f_tx, fill=INK)
    ty += 18

# ---- BY THE NUMBERS (798-852) ----
d.rectangle([8, 798, 1016, 852], fill=NAVY)
d.text((16, 818), "BY THE\nNUMBERS", font=F(bold=True, size=12), fill=GOLD)
cw = (1016 - 158) / 6
for i, (num, lab) in enumerate(NUMBERS):
    cx = 158 + i * cw
    if i:
        d.line([(cx, 804), (cx, 846)], fill=(60, 90, 120), width=1)
    f_n = F(bold=True, size=18)
    one_line(d, num, f_n, cw - 14, f"num{i}")
    d.text((cx + 8, 802), num, font=f_n, fill=(255, 255, 255))
    f_l = F(size=10)
    llines = fit_lines(d, lab, f_l, cw - 14, 2, f"numlab{i}")
    draw_lines(d, llines, cx + 8, 824, f_l, (200, 214, 228), 11)

# ---- ALSO list #14-32 (858-1000) ----
d.text((8, 856), "ALSO ON FRIDAY 27 NOVEMBER", font=F(bold=True, size=13), fill=NAVY)
d.line([(8, 874), (1016, 874)], fill=NAVY, width=2)
f_ah = F(bold=True, size=11)
f_af = F(size=11)
left = ALSO[:10]
right = ALSO[10:]
for col, items in ((8, left), (520, right)):
    y = 880
    for num, head, fact in items:
        s = f"{num}. {head} \u2014 {fact}"
        one_line(d, s, f_ah, 496 - 8, f"also{num}")
        # headline bold, fact regular: draw in two parts
        hw = d.textlength(f"{num}. {head} ", font=f_ah)
        d.text((col, y), f"{num}. {head} ", font=f_ah, fill=INK)
        d.text((col + hw, y), f"\u2014 {fact}", font=f_af, fill=(60, 66, 74))
        y += 12
    # second column starts at same y; nothing to reset (loop reassigns y)

# ---- footer (1004-1022) ----
d.line([(8, 1004), (1016, 1004)], fill=LGREY, width=1)
foot = "Sources: Reuters  \u2022  AP  \u2022  BBC  \u2022  NYT     All 32 stories from the 26\u201327 Nov 2026 wires     Map pins illustrative, not survey positions"
fw = d.textlength(foot, font=F(size=11))
d.text(((W - fw) / 2, 1010), foot, font=F(size=11), fill=GREY)

img.save(OUT, format="PNG", optimize=True)

import hashlib
data = open(OUT, "rb").read()
print(f"wrote {OUT}: {len(data)} bytes sha256={hashlib.sha256(data).hexdigest()}")
if WARNINGS:
    print(f"{len(WARNINGS)} WARNING(S) -- text overflow, fix wording", file=sys.stderr)
    sys.exit(1)
