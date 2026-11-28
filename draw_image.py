#!/usr/bin/env python3
"""Renderer for make.fun news-image-20261127 — draws entry.png (1024x1024).

Locked set: 35 stories of Friday 27 November 2026 (research file,
"## NEWS-27 FINAL SWEEP — Sat 28 Nov"). New 35-story format, formation
3-4-4-3: 3 heroes + 8 panels (4 per row) + one band with the world map
in 1 column and the 24 supporting stories in 2 columns (12 per column).
Numbering circles WITHOUT outline, region color alone; hero/panel
numbers on the LEFT of the illustration; certainty chip to the RIGHT
AFTER the title; supporting numbered DOWN each column, full-word
certainty chip at the right edge of each row.
"""
import math
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONTO = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf"


def font(sz, bold=False, oblique=False):
    if bold:
        return ImageFont.truetype(FONTB, sz)
    return ImageFont.truetype(FONT, sz)


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, s, f, maxw):
    """Greedy word wrap, returns list of lines."""
    words = s.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- regions
REGIONS = {
    "EUROPE": (31, 78, 156),
    "ASIA": (179, 39, 30),
    "MIDDLE EAST": (168, 106, 0),
    "AMERICAS": (23, 114, 69),
    "AFRICA": (107, 45, 143),
    "OCEANIA": (14, 110, 110),
}
REGION_ORDER = ["EUROPE", "ASIA", "MIDDLE EAST", "AMERICAS", "AFRICA", "OCEANIA"]
CERT = {
    "CONFIRMED": (30, 122, 52),
    "OFFICIAL": (31, 78, 156),
    "REPORTED": (138, 90, 0),
    "CLAIM": (160, 32, 32),
    "PROPOSAL": (85, 85, 85),
}
CERT_SHORT = {"CONFIRMED": "CONF", "OFFICIAL": "OFF", "REPORTED": "REP",
              "CLAIM": "CLAIM", "PROPOSAL": "PROP"}

INK = (26, 26, 26)
MUTED = (90, 88, 82)
PAPER = (251, 248, 241)
CARD = (255, 255, 255)
LINE = (205, 198, 186)

# ---------------------------------------------------------------- data
# heroes: n, region, cert, title, sub, why, scene
HEROES = [
    dict(n=1, region="EUROPE", cert="CONFIRMED",
         title="EU SUMMIT FAILS", sub="€45bn Ukraine loan delayed to December",
         why="Ukraine's 2027 funding hangs — and the EU cannot act without "
             "unanimity, as war enters winter.",
         scene="eu"),
    dict(n=2, region="ASIA", cert="CONFIRMED",
         title="ASIA RALLIES", sub="Nikkei 58,711 — Kospi +4.3%",
         why="After AI stocks' worst month, Beijing stepped in — and Asia's "
             "rally shows markets still believe the AI story.",
         scene="asia"),
    dict(n=3, region="MIDDLE EAST", cert="REPORTED",
         title="GAZA SCHOOL HIT", sub="Refugee shelter struck Friday",
         why="The fragile ceasefire enters a fourth day of strikes — and a "
             "refugee school is a target again.",
         scene="gaza"),
]
# panels: n, region, cert, title, sub, scene
PANELS = [
    dict(n=4, region="EUROPE", cert="CONFIRMED",
         title="DRONE ENTERS LATVIA", sub="NATO airspace breached again",
         scene="drone"),
    dict(n=5, region="EUROPE", cert="CONFIRMED",
         title="ZELENSKY SLAMS TRUMP", sub='Putin friendship "like Hitler\'s"',
         scene="zelensky"),
    dict(n=6, region="ASIA", cert="CONFIRMED",
         title="TOKYO CPI 2.9%", sub="16-month high — BoJ hike looms",
         scene="tokyo"),
    dict(n=7, region="OCEANIA", cert="CONFIRMED",
         title="AUSTRALIA KEEPS 20% OF GAS", sub="LNG law passed — home first",
         scene="lng"),
    dict(n=8, region="EUROPE", cert="CONFIRMED",
         title="RUSSIAN SABOTAGE +16%", sub="IISS: Europe attacks rising",
         scene="sabotage"),
    dict(n=9, region="EUROPE", cert="CONFIRMED",
         title="FRANCE: INFLATION COOLS", sub="3.2% — GDP shrinks 0.2%",
         scene="france"),
    dict(n=10, region="AFRICA", cert="CONFIRMED",
         title="OBADO JAILED 25 YEARS", sub="Sharon Otieno murder verdict",
         scene="court"),
    dict(n=11, region="AFRICA", cert="CONFIRMED",
         title="FAMINE RISK RISES", sub="UN: 16 hotspots worsening",
         scene="famine"),
]
# supporting: n, region, cert, title, text
SUPPORTING = [
    (12, "AMERICAS", "CONFIRMED", "US POSTURE REVIEW DELAYED",
     "Washington delays Europe force review"),
    (13, "ASIA", "CONFIRMED", "CHINA PROFITS +20.1%",
     "Industrial profits jump, fastest since May"),
    (14, "MIDDLE EAST", "REPORTED", "WEST BANK RAIDS",
     "27 arrested, ~50 structures demolished"),
    (15, "OCEANIA", "CONFIRMED", "PATTERSON APPEAL",
     "Mushroom killer appeals to High Court"),
    (16, "OCEANIA", "CONFIRMED", "AFLW THREE-PEAT",
     "North Melbourne 44–18 Melbourne"),
    (17, "ASIA", "CONFIRMED", "MODI CABINET MEETS",
     "Delimitation, women's quota on agenda"),
    (18, "ASIA", "REPORTED", "NOIDA SCAM RAID",
     "Delhi police free 164 foreigners"),
    (19, "EUROPE", "CONFIRMED", "SPAIN INFLATION 4.1%",
     "Annual rate falls from 4.9%"),
    (20, "MIDDLE EAST", "CONFIRMED", "ARAB STATES CONDEMN JAZAN",
     "Statements Friday on refinery attack"),
    (21, "ASIA", "OFFICIAL", "INDIA PMLA RULING",
     "Judicial member must sit on cases"),
    (22, "OCEANIA", "REPORTED", "NAZI POSTS CHARGES",
     "Two charged in Australia"),
    (23, "MIDDLE EAST", "CONFIRMED", "U-17 WORLD CUP",
     "Japan 7–0 Honduras, Brazil 3–0"),
    (24, "ASIA", "REPORTED", "CHINA: RIGHT TO RETALIATE",
     "Beijing on Trump tariff plan"),
    (25, "AMERICAS", "CONFIRMED", "WALL ST REBOUNDS",
     "S&P +1.6%, best week since April"),
    (26, "EUROPE", "CONFIRMED", "EUROPE RALLIES TOO",
     "STOXX 600 +1.1%, tech leads"),
    (27, "AMERICAS", "CONFIRMED", "METALS SURGE",
     "Silver +10%, gold back over $3,600"),
    (28, "MIDDLE EAST", "CONFIRMED", "BRENT $95.44",
     "Oil eases, OPEC+ meets Sunday"),
    (29, "EUROPE", "REPORTED", "UKRAINE HITS DEEP",
     "Drones strike Tula, St Petersburg"),
    (30, "MIDDLE EAST", "REPORTED", "ISRAEL HITS BEKAA CAMP",
     "Radwan rockets struck — IDF"),
    (31, "MIDDLE EAST", "CLAIM", "SAUDI–HOUTHI WAR: FRIDAY",
     "Riyadh drone downed — Taiz claim"),
    (32, "AMERICAS", "CONFIRMED", "THANKSGIVING SALES RECORD",
     "$7.1bn online — Adobe"),
    (33, "EUROPE", "CONFIRMED", "WERDER 3–3 GLADBACH",
     "Füllkrug rescues point at 90+2'"),
    (34, "AFRICA", "REPORTED", "CAMEROON: $438M OFF-BOOK",
     "Probe: spending bypassed rules"),
    (35, "AMERICAS", "CONFIRMED", "NFL THANKSGIVING THRILLER",
     "Three games, three last-minute finishes"),
]

BIG_NUMBERS = [
    ("58,711.11", "NIKKEI CLOSE +2.11%"),
    ("+4.34%", "KOSPI"),
    ("$95.44", "BRENT SETTLEMENT −1.2%"),
    ("+2.31%", "NASDAQ"),
    ("2.9%", "TOKYO CORE CPI"),
    ("+20.1%", "CHINA IND. PROFITS OCT"),
]
TIMELINE = [
    ("00:00", "IDF strikes Bekaa camp"),
    ("00:02", "Ukraine drones hit Efremov"),
    ("00:30", "Drone enters Latvia"),
    ("06:09", "EU summit failure announced"),
    ("07:45", "INSEE: France CPI + GDP"),
    ("18:00", "US markets close early"),
]
SOURCES = ("Sources: Reuters · AP · BBC · AFP · Dow Jones/Morningstar · INSEE · "
           "Statistics Bureau of Japan · RFE/RL · IISS · FAO/WFP · Capital FM · "
           "ANI · The Hindu · ONA · FIFA/Sportradar · afl.com.au · Adobe Analytics · "
           "The Guardian · Xinhua · Hamer Intelligence")

# ---------------------------------------------------------------- helpers
def vgrad(draw, box, top, bottom, steps=24):
    """Vertical gradient bands inside box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    h = max(1, y1 - y0)
    for i in range(steps):
        t = i / (steps - 1)
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        draw.rectangle([x0, y0 + i * h // steps, x1,
                        y0 + (i + 1) * h // steps], fill=c)


def star4(draw, cx, cy, r, color):
    """Four-point sparkle star."""
    pts = [(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy),
           (cx + r * 0.28, cy + r * 0.28), (cx, cy + r),
           (cx - r * 0.28, cy + r * 0.28), (cx - r, cy),
           (cx - r * 0.28, cy - r * 0.28)]
    draw.polygon(pts, fill=color)


def num_circle(draw, cx, cy, r, region, n):
    """Number circle: region color alone, NO outline."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=REGIONS[region])
    f = font(max(9, int(r * 0.95)), bold=True)
    s = str(n)
    w = draw.textlength(s, font=f)
    draw.text((cx - w / 2, cy - r * 0.62), s, font=f, fill=(255, 255, 255))


def chip(draw, x, y, label, h=14, fsz=8):
    """Certainty chip; returns width used."""
    f = font(fsz, bold=True)
    w = draw.textlength(label, font=f) + 10
    draw.rounded_rectangle([x, y, x + w, y + h], radius=h // 2,
                           fill=CERT[label])
    draw.text((x + 5, y + h / 2 - fsz * 0.62), label, font=f,
              fill=(255, 255, 255))
    return w


def title_with_chip(draw, x, y, title, cert, maxw, fsz=17, chiph=14):
    """Title text followed immediately by the certainty chip."""
    f = font(fsz, bold=True)
    cf = font(8, bold=True)
    cw = draw.textlength(cert, font=cf) + 10
    tw = draw.textlength(title, font=f)
    # shrink title if it does not fit with the chip
    while tw + 6 + cw > maxw and fsz > 9:
        fsz -= 1
        f = font(fsz, bold=True)
        tw = draw.textlength(title, font=f)
    while tw + 6 + cw > maxw and len(title) > 4:
        title = title[:-1]
        tw = draw.textlength(title + "…", font=f)
        title = title + "…" if False else title
    if tw + 6 + cw > maxw:
        # truncate with ellipsis
        while draw.textlength(title, font=f) + 6 + cw > maxw - 8 and len(title) > 4:
            title = title[:-1]
        title = title.rstrip() + "…"
        tw = draw.textlength(title, font=f)
    draw.text((x, y), title, font=f, fill=INK)
    chip(draw, x + tw + 6, y + 1, cert, h=chiph, fsz=8)
    return fsz


# ---------------------------------------------------------------- hero scenes
def scene_eu(draw, x, y, w, h):
    """EU summit fails: Brussels hemicycle, EU flag, storm cloud, empty chairs."""
    vgrad(draw, (x, y, x + w, y + h), (28, 52, 110), (74, 110, 168))
    # storm cloud top right
    for cx, cy, r in [(x + w - 46, y + 22, 26), (x + w - 20, y + 30, 20),
                      (x + w - 70, y + 30, 18)]:
        draw.ellipse([cx - r, cy - r * 0.7, cx + r, cy + r * 0.7],
                     fill=(52, 62, 92))
    # EU flag on pole, left
    px, py = x + 26, y + 18
    draw.rectangle([px, py, px + 3, y + h - 26], fill=(210, 180, 60))
    fx, fy, fw, fh = px + 3, py + 4, 62, 40
    draw.rectangle([fx, fy, fx + fw, fy + fh], fill=(0, 51, 153))
    for i in range(12):
        a = -math.pi / 2 + i * math.pi / 6
        sx = fx + fw / 2 + 15 * math.cos(a)
        sy = fy + fh / 2 + 12 * math.sin(a)
        star4(draw, sx, sy, 3.2, (255, 209, 0))
    # Berlaymont-style building, right
    bx, by, bw, bh = x + w - 128, y + 46, 112, h - 46
    draw.rectangle([bx, by, bx + bw, by + bh], fill=(168, 172, 178))
    draw.rectangle([bx, by, bx + bw, by + 10], fill=(120, 124, 132))
    for r in range(3):
        for c in range(6):
            wx = bx + 8 + c * 17
            wy = by + 18 + r * 20
            draw.rectangle([wx, wy, wx + 11, wy + 12], fill=(52, 68, 96))
    # hemicycle of empty seats, bottom
    cy0 = y + h - 8
    for i in range(9):
        a = math.pi * (0.15 + 0.7 * i / 8)
        sx = x + w / 2 + 92 * math.cos(a)
        sy = cy0 - 34 * math.sin(a)
        draw.ellipse([sx - 7, sy - 7, sx + 7, sy + 7], fill=(226, 220, 202))
        draw.rectangle([sx - 7, sy + 2, sx + 7, sy + 12], fill=(176, 168, 146))
    # red X over the centre seat = no deal
    draw.line([x + w / 2 - 18, y + h - 46, x + w / 2 + 18, y + h - 22],
              fill=(200, 40, 40), width=4)
    draw.line([x + w / 2 + 18, y + h - 46, x + w / 2 - 18, y + h - 22],
              fill=(200, 40, 40), width=4)


def scene_asia(draw, x, y, w, h):
    """Asia rallies: sunrise over Tokyo skyline, green rising chart."""
    vgrad(draw, (x, y, x + w, y + h), (255, 176, 66), (255, 224, 150))
    # rising sun
    draw.ellipse([x + w - 96, y + 12, x + w - 36, y + 72], fill=(255, 120, 40))
    draw.ellipse([x + w - 88, y + 20, x + w - 44, y + 64], fill=(255, 170, 60))
    # skyline silhouettes
    base = y + h
    for (ox, ow, oh, _t) in [(0, 30, 96, 0), (34, 26, 82, 0), (64, 34, 104, 0),
                             (102, 24, 76, 0), (130, 30, 94, 0), (164, 26, 84, 0),
                             (194, 32, 102, 0), (230, 26, 80, 0), (260, 30, 92, 0),
                             (294, 24, 78, 0)]:
        draw.rectangle([x + ox, base - oh, x + ox + ow, base], fill=(44, 52, 86))
        for wy in range(base - oh + 8, base - 8, 12):
            draw.rectangle([x + ox + 5, wy, x + ox + ow - 5, wy + 4],
                           fill=(255, 214, 120))
    # Tokyo Tower triangle (small, left of centre)
    tx0 = x + 44
    draw.polygon([(tx0, base - 66), (tx0 + 26, base - 66),
                  (tx0 + 16, base - 22), (tx0 + 10, base - 22)],
                 fill=(200, 60, 40))
    draw.rectangle([tx0 + 11, base - 76, tx0 + 15, base - 66], fill=(200, 60, 40))
    # rising green chart line
    pts = [(x + 8, base - 34), (x + 60, base - 52), (x + 110, base - 44),
           (x + 170, base - 78), (x + 230, base - 66), (x + 300, base - 104)]
    draw.line(pts, fill=(16, 122, 60), width=5, joint="curve")
    ax, ay = pts[-1]
    draw.polygon([(ax - 2, ay + 12), (ax + 16, ay - 2), (ax + 2, ay - 12)],
                 fill=(16, 122, 60))
    # small green candlesticks
    for cx, cy0, ch in [(x + 40, base - 44, 16), (x + 150, base - 66, 18),
                        (x + 250, base - 84, 20)]:
        draw.rectangle([cx, cy0 - ch, cx + 8, cy0], fill=(22, 140, 70))
        draw.line([cx + 4, cy0 - ch - 6, cx + 4, cy0 + 5], fill=(22, 140, 70),
                  width=2)


def scene_gaza(draw, x, y, w, h):
    """Gaza school hit: school building, smoke, ambulance, stretcher team."""
    vgrad(draw, (x, y, x + w, y + h), (196, 196, 188), (232, 226, 210))
    # smoke plume
    for cx, cy, r, c in [(x + w - 70, y + 26, 30, (120, 118, 112)),
                         (x + w - 44, y + 14, 24, (140, 138, 132)),
                         (x + w - 92, y + 12, 20, (140, 138, 132)),
                         (x + w - 58, y + 40, 34, (105, 103, 98))]:
        draw.ellipse([cx - r, cy - r * 0.7, cx + r, cy + r * 0.7], fill=c)
    # school building
    bx, by, bw, bh = x + 24, y + 52, w - 96, h - 52
    draw.rectangle([bx, by, bx + bw, by + bh], fill=(238, 228, 200))
    draw.rectangle([bx, by, bx + bw, by + 12], fill=(176, 138, 96))
    # damaged roof corner (broken edge)
    draw.polygon([(bx + bw - 46, by), (bx + bw, by), (bx + bw, by + 26),
                  (bx + bw - 30, by + 12)], fill=(120, 100, 78))
    for r in range(2):
        for c in range(7):
            wx = bx + 12 + c * 30
            wy = by + 24 + r * 30
            draw.rectangle([wx, wy, wx + 18, wy + 20], fill=(70, 96, 120))
    # school sign band
    draw.rectangle([bx + 12, by + 58, bx + bw - 12, by + 72], fill=(70, 96, 120))
    # label shifted right: the ambulance (x+30..x+104) hid it at bx+20
    draw.text((bx + 92, by + 61), "SCHOOL", font=font(10, bold=True),
              fill=(255, 255, 255))
    # ambulance
    ax, ay = x + 30, y + h - 34
    draw.rectangle([ax, ay, ax + 74, ay + 24], fill=(255, 255, 255))
    draw.rectangle([ax + 52, ay - 6, ax + 74, ay + 24], fill=(240, 240, 240))
    draw.ellipse([ax + 12, ay + 20, ax + 26, ay + 34], fill=(30, 30, 30))
    draw.ellipse([ax + 56, ay + 20, ax + 70, ay + 34], fill=(30, 30, 30))
    # red crescent
    cx, cy = ax + 26, ay + 10
    draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(200, 40, 40))
    draw.ellipse([cx - 4, cy - 8, cx + 9, cy + 8], fill=(255, 255, 255))
    # stretcher team (two figures + stretcher)
    sx = x + w - 108
    sy = y + h - 30
    draw.line([sx, sy, sx + 44, sy], fill=(120, 60, 40), width=3)
    for fx in (sx + 6, sx + 38):
        draw.ellipse([fx - 4, sy - 22, fx + 4, sy - 14], fill=(60, 60, 70))
        draw.line([fx, sy - 14, fx, sy], fill=(60, 60, 70), width=4)
    draw.ellipse([sx + 18, sy - 8, sx + 28, sy - 2], fill=(90, 120, 160))

# ---------------------------------------------------------------- panel scenes
def scene_drone(draw, x, y, w, h):
    """Latvia drone: night sky, quadcopter, NATO jet, radar arcs."""
    vgrad(draw, (x, y, x + w, y + h), (16, 24, 52), (40, 60, 110))
    for sx, sy in [(x + 14, y + 10), (x + 60, y + 20), (x + 100, y + 8),
                   (x + 180, y + 14), (x + 220, y + 24)]:
        star4(draw, sx, sy, 2.5, (255, 255, 220))
    # radar arcs bottom left
    for r in (10, 20, 30):
        draw.arc([x + 6 - r, y + h - 6 - r, x + 6 + r, y + h - 6 + r],
                 270, 360, fill=(90, 200, 120), width=2)
    # drone centre
    cx, cy = x + w // 2, y + h // 2 - 6
    draw.rectangle([cx - 16, cy - 5, cx + 16, cy + 5], fill=(20, 20, 26))
    draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(255, 60, 60))
    for dx, dy in [(-20, -8), (20, -8), (-20, 8), (20, 8)]:
        draw.line([cx + dx * 0.6, cy + dy * 0.6, cx + dx, cy + dy],
                  fill=(150, 150, 160), width=2)
        draw.ellipse([cx + dx - 6, cy + dy - 2, cx + dx + 6, cy + dy + 2],
                     fill=(200, 200, 210))
    # jet top right with contrail
    jx, jy = x + w - 58, y + 12
    draw.polygon([(jx, jy + 6), (jx + 34, jy), (jx + 44, jy + 4),
                  (jx + 34, jy + 9), (jx + 10, jy + 10)], fill=(210, 214, 220))
    draw.polygon([(jx + 12, jy + 2), (jx + 20, jy - 6), (jx + 24, jy + 2)],
                 fill=(210, 214, 220))
    draw.line([jx - 26, jy + 8, jx - 2, jy + 6], fill=(255, 255, 255), width=2)


def scene_zelensky(draw, x, y, w, h):
    """Zelensky BBC interview: podium, microphones, Ukraine flag."""
    vgrad(draw, (x, y, x + w, y + h), (40, 60, 110), (90, 110, 160))
    # Ukraine flag band
    draw.rectangle([x, y + 10, x + w, y + 30], fill=(0, 91, 187))
    draw.rectangle([x, y + 30, x + w, y + 50], fill=(255, 213, 0))
    # podium
    px, py = x + w // 2 - 34, y + h - 14
    draw.polygon([(px, py), (px + 68, py), (px + 60, y + h),
                  (px + 8, y + h)], fill=(70, 52, 40))
    draw.rectangle([px - 4, py - 4, px + 72, py], fill=(50, 36, 26))
    # microphones
    for mx, a in [(x + w // 2 - 14, -0.5), (x + w // 2 + 14, 0.5)]:
        draw.line([mx, py - 4, mx + int(10 * a), py - 18], fill=(30, 30, 30),
                  width=3)
        draw.ellipse([mx + int(10 * a) - 5, py - 24, mx + int(10 * a) + 5,
                      py - 14], fill=(30, 30, 30))
    # speaker silhouette
    cx = x + w // 2
    draw.ellipse([cx - 9, y + 24, cx + 9, y + 40], fill=(52, 44, 36))
    draw.polygon([(cx - 17, y + 40), (cx + 17, y + 40), (cx + 22, y + h - 14),
                  (cx - 22, y + h - 14)], fill=(58, 72, 52))


def scene_tokyo(draw, x, y, w, h):
    """Tokyo CPI: Tokyo Tower, yen symbol, rising red arrow."""
    vgrad(draw, (x, y, x + w, y + h), (250, 226, 190), (250, 196, 140))
    # tower
    tx0 = x + 12
    base = y + h
    draw.polygon([(tx0, base - 4), (tx0 + 26, base - 4), (tx0 + 20, base - 26),
                  (tx0 + 6, base - 26)], fill=(200, 70, 40))
    draw.polygon([(tx0 + 8, base - 26), (tx0 + 18, base - 26),
                  (tx0 + 15, base - 36), (tx0 + 11, base - 36)],
                 fill=(200, 70, 40))
    draw.rectangle([tx0 + 12, base - 42, tx0 + 14, base - 36], fill=(200, 70, 40))
    # yen symbol
    f = font(30, bold=True)
    draw.text((x + w - 66, y + 8), "¥", font=f, fill=(140, 30, 20))
    # rising arrow
    pts = [(x + 84, base - 22), (x + 130, base - 34), (x + 176, base - 30),
           (x + 216, base - 52)]
    draw.line(pts, fill=(178, 34, 34), width=4, joint="curve")
    draw.polygon([(pts[-1][0] - 2, pts[-1][1] + 10), (pts[-1][0] + 14, pts[-1][1] - 2),
                  (pts[-1][0] + 2, pts[-1][1] - 10)], fill=(178, 34, 34))
    # price bars
    for i, bh in enumerate((14, 20, 28)):
        bx = x + 92 + i * 18
        draw.rectangle([bx, base - 8 - bh, bx + 12, base - 8], fill=(178, 34, 34))


def scene_lng(draw, x, y, w, h):
    """Australia LNG: flame over ship and pipeline, green-gold."""
    vgrad(draw, (x, y, x + w, y + h), (20, 90, 80), (60, 150, 130))
    # sea
    draw.rectangle([x, y + h - 26, x + w, y + h], fill=(14, 60, 90))
    for i in range(5):
        wx = x + 12 + i * 46
        draw.arc([wx, y + h - 20, wx + 30, y + h - 6], 0, 180,
                 fill=(120, 200, 220), width=2)
    # LNG ship
    sx, sy = x + 30, y + h - 44
    draw.rectangle([sx, sy, sx + 150, sy + 18], fill=(200, 60, 50))
    for i in range(4):
        draw.ellipse([sx + 12 + i * 34, sy + 4, sx + 30 + i * 34, sy + 15],
                     fill=(255, 255, 255))
    draw.rectangle([sx + 118, sy - 8, sx + 130, sy], fill=(220, 220, 220))
    # flame
    fx, fy = x + w - 52, y + 26
    draw.polygon([(fx, fy + 26), (fx - 16, fy + 4), (fx - 6, fy - 10),
                  (fx + 4, fy - 22), (fx + 10, fy - 4), (fx + 18, fy + 10),
                  (fx + 10, fy + 26)], fill=(255, 160, 30))
    draw.polygon([(fx + 2, fy + 24), (fx - 6, fy + 10), (fx + 4, fy - 2),
                  (fx + 10, fy + 12)], fill=(255, 220, 80))
    # pipeline
    draw.rectangle([x, y + h - 8, x + w, y + h - 2], fill=(255, 213, 0))
    draw.rectangle([x + 8, y + h - 14, x + 14, y + h - 2], fill=(255, 213, 0))
    draw.rectangle([x + w - 14, y + h - 14, x + w - 8, y + h - 2],
                   fill=(255, 213, 0))


def scene_sabotage(draw, x, y, w, h):
    """Russian sabotage: Europe map outline, sparks, factory smoke."""
    vgrad(draw, (x, y, x + w, y + h), (30, 34, 48), (70, 76, 96))
    # rough Europe outline
    pts = [(x + 60, y + 14), (x + 120, y + 8), (x + 180, y + 18),
           (x + 200, y + 34), (x + 170, y + 46), (x + 150, y + 40),
           (x + 120, y + 52), (x + 90, y + 44), (x + 60, y + 36),
           (x + 46, y + 24)]
    draw.polygon(pts, fill=(120, 130, 110))
    # explosion starbursts
    for ex, ey in [(x + 96, y + 22), (x + 150, y + 30), (x + 120, y + 44)]:
        star4(draw, ex, ey, 12, (255, 170, 30))
        star4(draw, ex, ey, 6, (255, 220, 90))
    # factory bottom right
    fx, fy = x + w - 66, y + h - 30
    draw.rectangle([fx, fy, fx + 56, y + h], fill=(40, 42, 52))
    draw.rectangle([fx + 6, fy - 10, fx + 12, fy], fill=(40, 42, 52))
    draw.ellipse([fx + 2, fy - 18, fx + 16, fy - 6], fill=(150, 150, 150))
    draw.ellipse([fx + 12, fy - 24, fx + 24, fy - 14], fill=(130, 130, 130))


def scene_france(draw, x, y, w, h):
    """France inflation: Eiffel Tower, shopping basket, cooling arrow."""
    vgrad(draw, (x, y, x + w, y + h), (214, 226, 244), (240, 238, 230))
    # Eiffel Tower
    tx0, base = x + 16, y + h
    draw.polygon([(tx0, base), (tx0 + 52, base), (tx0 + 38, base - 42),
                  (tx0 + 14, base - 42)], fill=(70, 76, 92))
    draw.polygon([(tx0 + 18, base - 42), (tx0 + 34, base - 42),
                  (tx0 + 29, base - 52), (tx0 + 23, base - 52)],
                 fill=(70, 76, 92))
    draw.rectangle([tx0 + 24, base - 58, tx0 + 28, base - 52], fill=(70, 76, 92))
    draw.arc([tx0 + 12, base - 22, tx0 + 40, base - 2], 0, 180,
             fill=(240, 238, 230), width=4)
    # basket
    bx, by = x + w - 84, y + h - 34
    draw.polygon([(bx, by), (bx + 64, by), (bx + 56, by + 26),
                  (bx + 8, by + 26)], fill=(160, 90, 40))
    draw.arc([bx + 14, by - 12, bx + 50, by + 6], 180, 360, fill=(120, 60, 20),
             width=3)
    for gx in (bx + 12, bx + 26, bx + 40, bx + 52):
        draw.ellipse([gx - 5, by - 12, gx + 5, by - 2],
                     fill=(90, 160, 70) if gx % 2 else (220, 80, 60))
    # cooling (down) arrow
    ax = x + w - 40
    draw.line([ax, y + 12, ax, y + 44], fill=(30, 122, 52), width=4)
    draw.polygon([(ax - 8, y + 38), (ax + 8, y + 38), (ax, y + 52)],
                 fill=(30, 122, 52))


def scene_court(draw, x, y, w, h):
    """Obado verdict: courthouse columns, scales of justice, gavel."""
    vgrad(draw, (x, y, x + w, y + h), (232, 222, 196), (250, 244, 224))
    # courthouse
    cx = x + w // 2
    draw.polygon([(cx - 78, y + 12), (cx + 78, y + 12), (cx, y + 2)],
                 fill=(150, 130, 96))
    for i in range(4):
        colx = cx - 66 + i * 44
        draw.rectangle([colx, y + 14, colx + 10, y + 32], fill=(200, 184, 150))
    draw.rectangle([cx - 82, y + 32, cx + 82, y + 36], fill=(150, 130, 96))
    draw.rectangle([cx - 82, y + 36, cx + 82, y + h], fill=(120, 102, 74))
    # scales of justice
    sx, sy = cx, y + h - 6
    draw.line([sx, sy - 16, sx, sy], fill=(60, 52, 40), width=3)
    draw.line([sx - 18, sy - 14, sx + 18, sy - 14], fill=(60, 52, 40), width=3)
    for dx in (-18, 18):
        draw.line([sx + dx, sy - 14, sx + dx, sy - 6], fill=(60, 52, 40),
                  width=2)
        draw.polygon([(sx + dx - 7, sy - 6), (sx + dx + 7, sy - 6),
                      (sx + dx, sy)], fill=(200, 170, 60))
    draw.ellipse([sx - 3, sy - 21, sx + 3, sy - 15], fill=(200, 170, 60))
    # gavel
    draw.line([x + 14, y + h - 14, x + 44, y + h - 30], fill=(90, 60, 30),
              width=4)
    draw.rectangle([x + 40, y + h - 36, x + 58, y + h - 24], fill=(120, 80, 40))


def scene_famine(draw, x, y, w, h):
    """Famine risk: cracked dry earth, empty bowl, wilting wheat, harsh sun."""
    vgrad(draw, (x, y, x + w, y + h), (255, 214, 150), (240, 180, 110))
    # harsh sun
    draw.ellipse([x + w - 52, y + 6, x + w - 16, y + 42], fill=(255, 200, 60))
    for i in range(8):
        a = i * math.pi / 4
        sx = x + w - 34 + 24 * math.cos(a)
        sy = y + 24 + 24 * math.sin(a)
        draw.line([x + w - 34 + 20 * math.cos(a), y + 24 + 20 * math.sin(a),
                   sx, sy], fill=(255, 200, 60), width=3)
    # cracked earth
    ey = y + h - 40
    draw.rectangle([x, ey, x + w, y + h], fill=(168, 120, 70))
    for (cx0, cy0, cx1, cy1) in [(x + 20, ey + 6, x + 60, ey + 22),
                                 (x + 60, ey + 22, x + 44, ey + 38),
                                 (x + 120, ey + 4, x + 150, ey + 26),
                                 (x + 150, ey + 26, x + 190, ey + 34),
                                 (x + 200, ey + 8, x + 170, ey + 30)]:
        draw.line([cx0, cy0, cx1, cy1], fill=(110, 70, 36), width=3)
    # wilting wheat
    for wx in (x + 30, x + 60, x + 200):
        draw.line([wx, ey, wx + 4, ey - 12], fill=(150, 120, 50), width=3)
        draw.ellipse([wx + 2, ey - 17, wx + 10, ey - 8], fill=(180, 150, 70))
    # empty bowl
    bx, by = x + w // 2 - 26, y + h - 30
    draw.pieslice([bx, by, bx + 52, by + 26], 0, 180, fill=(90, 110, 140))
    draw.rectangle([bx, by, bx + 52, by + 4], fill=(70, 88, 116))

# ---------------------------------------------------------------- map
# ---------------------------------------------------------------- real coastlines
# Land polygons: Natural Earth 110m land (public domain),
# projected equirectangular into the 324 x 230 map space
# (lon -180..180 across, lat 90..-60 down), simplified to
# 0.5 px, embedded so the renderer stays self-contained.
# LAND_HOLES is the Caspian Sea, cut back to ocean colour.
LAND_POLYS = [
    [(101.0, 220.6), (103.5, 221.9), (103.0, 222.6), (101.7, 222.2), (100.7, 223.3), (99.7, 223.1), (97.0, 221.6), (94.8, 219.0), (98.0, 220.9), (99.6, 218.5), (101.0, 220.6)],
    [(109.3, 216.4), (109.8, 217.6), (107.4, 218.2), (106.9, 217.5), (109.3, 216.4)],
    [(225.3, 214.2), (223.9, 214.3), (224.0, 212.6), (225.5, 213.2), (225.3, 214.2)],
    [(292.9, 200.5), (295.5, 200.7), (295.1, 204.3), (294.8, 203.8), (294.2, 204.9), (292.9, 203.5), (292.2, 201.1), (292.9, 200.5)],
    [(317.7, 200.7), (318.8, 201.4), (317.4, 204.5), (317.8, 205.2), (316.3, 205.8), (315.6, 208.4), (314.4, 209.5), (312.0, 208.9), (312.3, 207.2), (315.5, 204.0), (316.9, 200.8), (317.5, 200.1), (317.7, 200.7)],
    [(319.2, 193.4), (321.1, 196.1), (322.7, 195.8), (322.2, 198.1), (321.5, 198.0), (319.7, 201.9), (319.4, 199.2), (318.4, 198.6), (319.2, 195.3), (317.4, 190.9), (318.9, 192.1), (319.2, 193.4)],
    [(312.4, 172.0), (310.9, 171.2), (309.6, 168.8), (312.4, 172.0)],
    [(207.1, 158.8), (207.3, 162.1), (206.7, 162.1), (204.8, 174.5), (204.4, 176.2), (202.9, 177.3), (201.6, 176.3), (201.0, 172.9), (202.0, 167.8), (201.6, 164.7), (202.0, 162.9), (203.7, 162.2), (204.9, 160.4), (206.3, 156.5), (207.1, 158.8)],
    [(291.2, 159.1), (291.5, 160.3), (292.1, 159.7), (292.8, 161.0), (293.7, 167.1), (296.0, 169.3), (296.7, 172.3), (297.7, 172.4), (299.8, 178.0), (299.6, 186.5), (297.0, 195.4), (293.7, 197.9), (292.4, 196.9), (292.5, 196.1), (291.2, 197.5), (288.6, 196.3), (287.6, 193.4), (286.3, 192.6), (286.4, 190.7), (285.1, 192.1), (286.0, 188.4), (284.4, 191.5), (282.8, 188.0), (280.2, 186.3), (275.5, 187.4), (273.8, 188.5), (273.3, 190.0), (269.9, 190.1), (268.2, 191.8), (267.0, 191.7), (265.5, 190.4), (266.1, 186.5), (264.0, 178.0), (264.1, 177.3), (264.8, 178.3), (264.1, 175.4), (264.7, 171.4), (264.8, 172.5), (267.0, 169.7), (270.8, 168.2), (272.7, 163.2), (273.5, 164.2), (273.2, 163.4), (275.1, 159.8), (276.4, 159.2), (277.5, 160.8), (278.7, 161.0), (279.6, 157.2), (281.3, 156.6), (280.6, 155.3), (281.1, 155.1), (283.8, 156.8), (284.8, 156.2), (285.3, 156.9), (284.0, 161.0), (288.2, 165.2), (289.5, 161.1), (289.9, 154.9), (290.3, 154.4), (290.5, 155.1), (291.2, 159.1)],
    [(274.0, 153.5), (273.1, 153.7), (273.6, 152.2), (276.6, 150.9), (274.0, 153.5)],
    [(268.1, 150.4), (269.2, 151.3), (267.1, 151.9), (268.1, 150.4)],
    [(272.6, 150.4), (272.5, 151.3), (269.9, 151.5), (270.6, 150.6), (271.2, 151.1), (272.6, 150.4)],
    [(259.8, 148.4), (261.5, 148.5), (261.7, 147.9), (266.1, 150.8), (265.1, 151.4), (259.4, 149.9), (256.8, 148.5), (257.4, 147.0), (259.8, 148.4)],
    [(298.8, 146.4), (297.2, 147.7), (295.5, 146.8), (297.1, 145.7), (297.7, 146.4), (298.4, 144.4), (299.1, 144.6), (298.8, 146.4)],
    [(279.4, 142.7), (279.8, 143.9), (277.1, 143.2), (277.3, 142.4), (279.4, 142.7)],
    [(282.7, 139.8), (283.0, 142.2), (283.9, 143.2), (284.7, 141.5), (286.5, 140.6), (292.1, 143.9), (293.4, 146.4), (294.9, 147.3), (294.5, 149.3), (297.6, 154.2), (295.1, 153.5), (293.4, 150.4), (292.3, 149.7), (291.0, 150.6), (290.4, 152.3), (287.2, 150.4), (285.9, 150.9), (286.8, 149.2), (286.1, 146.3), (282.3, 143.4), (281.7, 144.3), (280.8, 142.3), (282.3, 141.4), (281.0, 141.4), (279.5, 139.4), (281.1, 138.6), (282.7, 139.8)],
    [(274.7, 135.8), (273.3, 137.6), (270.2, 137.6), (270.8, 140.2), (273.0, 138.9), (271.4, 140.9), (272.8, 146.2), (272.0, 146.1), (272.4, 144.8), (271.3, 145.0), (270.9, 142.0), (270.3, 142.5), (270.4, 146.5), (269.8, 146.7), (268.9, 142.3), (270.0, 137.1), (270.8, 136.0), (272.6, 136.7), (274.7, 135.8)],
    [(277.8, 136.3), (277.3, 139.4), (276.8, 135.2), (277.1, 134.7), (277.8, 136.3)],
    [(257.2, 147.0), (256.2, 147.0), (254.3, 144.5), (247.8, 129.6), (249.7, 130.0), (252.6, 134.8), (253.5, 134.8), (255.5, 137.8), (255.1, 139.1), (257.5, 142.7), (257.2, 147.0)],
    [(268.1, 135.2), (269.1, 136.6), (268.0, 136.8), (266.5, 144.2), (266.4, 143.6), (265.4, 144.3), (263.9, 142.8), (262.9, 143.3), (262.5, 142.6), (261.2, 142.5), (260.2, 135.9), (260.7, 134.9), (262.1, 135.2), (262.2, 133.9), (263.7, 133.2), (267.1, 127.4), (269.3, 129.7), (267.6, 133.0), (268.1, 135.2)],
    [(275.7, 125.1), (275.9, 127.0), (275.6, 128.4), (275.2, 126.8), (274.8, 127.6), (274.9, 129.4), (273.8, 128.6), (273.2, 126.0), (271.9, 127.4), (272.1, 125.7), (274.9, 124.2), (274.9, 123.0), (275.7, 125.1)],
    [(235.1, 128.5), (234.3, 128.8), (233.9, 127.6), (234.1, 122.9), (235.6, 126.5), (235.1, 128.5)],
    [(273.6, 122.2), (272.7, 124.2), (272.1, 123.1), (272.7, 121.3), (273.0, 122.3), (273.7, 120.8), (273.6, 122.2)],
    [(268.7, 123.7), (267.5, 125.2), (269.6, 120.6), (268.7, 123.7)],
    [(271.7, 119.8), (272.8, 120.2), (271.8, 122.0), (271.7, 119.8)],
    [(275.0, 119.4), (275.2, 121.1), (274.5, 120.7), (274.3, 122.5), (273.8, 118.7), (275.0, 119.4)],
    [(271.2, 109.6), (272.0, 109.7), (272.3, 111.8), (271.6, 116.0), (273.6, 116.9), (273.7, 118.8), (272.6, 117.2), (272.4, 117.8), (271.8, 116.9), (270.6, 116.8), (270.9, 115.7), (270.1, 115.0), (269.9, 112.9), (270.3, 113.4), (270.6, 109.6), (271.2, 109.6)],
    [(96.7, 107.5), (99.0, 107.9), (100.5, 109.5), (100.2, 110.1), (98.4, 109.7), (97.7, 111.0), (96.9, 110.1), (95.5, 110.4), (95.1, 109.4), (96.9, 109.4), (95.9, 107.9), (96.7, 107.5)],
    [(261.3, 109.4), (260.5, 110.1), (259.8, 109.6), (259.8, 108.3), (261.2, 107.2), (261.9, 107.8), (261.3, 109.4)],
    [(90.3, 103.1), (95.1, 107.3), (92.0, 107.6), (92.6, 106.7), (91.2, 104.9), (88.4, 104.0), (88.4, 103.3), (85.5, 104.4), (88.0, 102.4), (90.3, 103.1)],
    [(271.1, 103.1), (270.7, 104.3), (270.1, 101.9), (271.3, 99.2), (271.1, 103.1)],
    [(283.2, 85.6), (282.8, 87.1), (282.4, 86.6), (281.7, 87.9), (281.1, 87.4), (281.6, 85.8), (283.2, 85.6)],
    [(193.1, 83.3), (192.6, 84.4), (191.2, 84.8), (191.0, 84.2), (193.1, 83.3)],
    [(183.3, 83.3), (185.5, 84.3), (184.3, 84.5), (183.2, 83.9), (183.3, 83.3)],
    [(176.0, 79.4), (175.6, 81.8), (173.2, 80.3), (173.3, 79.5), (176.0, 79.4)],
    [(170.3, 74.8), (170.7, 77.9), (169.9, 78.3), (169.3, 75.2), (170.3, 74.8)],
    [(288.9, 81.0), (288.2, 84.1), (285.5, 84.9), (284.2, 86.7), (283.6, 85.0), (279.9, 86.0), (280.8, 87.2), (279.6, 90.4), (278.5, 86.9), (281.4, 83.7), (284.1, 83.5), (285.1, 80.8), (285.7, 81.5), (287.5, 79.4), (288.3, 74.8), (289.2, 74.6), (289.7, 76.7), (288.9, 81.0)],
    [(170.6, 73.4), (170.3, 74.6), (169.7, 73.2), (170.5, 72.1), (170.6, 73.4)],
    [(291.5, 70.3), (292.8, 69.9), (293.0, 71.7), (291.7, 72.1), (290.9, 73.6), (289.5, 72.6), (289.0, 74.2), (288.0, 74.3), (287.8, 72.7), (288.3, 71.6), (289.2, 71.5), (289.8, 68.2), (291.5, 70.3)],
    [(50.8, 63.6), (48.9, 63.1), (46.7, 61.3), (46.5, 60.2), (48.8, 60.9), (50.8, 63.6)],
    [(111.5, 60.3), (110.9, 61.6), (111.5, 61.1), (111.8, 62.0), (113.9, 62.5), (113.6, 63.6), (114.2, 63.3), (114.6, 65.1), (114.2, 66.5), (113.2, 66.2), (113.2, 64.8), (112.1, 66.1), (111.6, 66.1), (112.2, 65.3), (111.4, 65.0), (108.7, 65.0), (110.4, 60.2), (111.7, 58.8), (111.5, 60.3)],
    [(42.6, 55.1), (43.4, 55.0), (43.2, 56.8), (43.9, 58.0), (42.3, 56.1), (42.6, 55.1)],
    [(291.3, 60.2), (292.2, 62.9), (290.9, 62.4), (290.3, 64.6), (291.2, 67.3), (290.5, 66.3), (289.9, 67.5), (289.5, 56.3), (290.4, 54.6), (291.3, 60.2)],
    [(155.9, 57.9), (154.3, 58.8), (153.0, 58.5), (153.8, 56.9), (153.3, 55.4), (155.9, 53.4), (156.9, 54.3), (155.9, 57.9)],
    [(173.4, 52.7), (172.9, 54.0), (171.8, 52.5), (173.1, 52.0), (173.4, 52.7)],
    [(24.3, 50.4), (23.4, 51.0), (22.8, 49.9), (24.7, 49.2), (25.1, 49.7), (24.3, 50.4)],
    [(159.3, 48.1), (158.3, 49.8), (160.2, 49.5), (159.2, 52.2), (160.1, 52.3), (162.4, 56.8), (163.5, 57.1), (163.3, 59.4), (162.5, 60.2), (159.3, 60.3), (157.3, 61.4), (156.8, 61.1), (158.9, 59.1), (157.3, 58.3), (158.2, 57.8), (157.9, 56.0), (159.2, 56.1), (159.3, 55.2), (157.6, 54.0), (157.5, 52.5), (157.0, 53.2), (156.5, 50.9), (157.5, 48.1), (159.3, 48.1)],
    [(88.3, 41.8), (87.2, 42.7), (86.4, 42.2), (87.1, 41.5), (88.3, 41.8)],
    [(7.4, 40.2), (10.2, 40.9), (9.4, 41.4), (7.6, 40.9), (7.4, 40.2)],
    [(85.4, 37.3), (89.9, 40.3), (89.1, 40.8), (87.2, 39.7), (85.0, 41.3), (84.7, 40.4), (83.5, 40.6), (84.7, 37.2), (85.4, 37.3)],
    [(148.9, 36.1), (148.7, 37.1), (149.8, 38.1), (145.2, 40.6), (141.5, 39.9), (142.4, 39.3), (140.4, 38.5), (142.0, 37.8), (140.1, 37.4), (140.7, 36.4), (142.1, 36.2), (143.5, 37.2), (144.8, 36.4), (146.0, 36.8), (148.9, 36.1)],
    [(93.7, 35.0), (92.7, 35.1), (92.9, 33.5), (94.4, 33.7), (93.7, 35.0)],
    [(4.5, 35.9), (5.1, 36.3), (4.9, 35.2), (7.3, 35.4), (9.1, 36.8), (6.7, 37.7), (6.3, 39.5), (3.4, 37.8), (1.5, 37.7), (1.2, 36.6), (0.1, 37.0), (0.0, 38.4), (0.0, 32.3), (4.6, 35.0), (4.5, 35.9)],
    [(75.9, 32.0), (75.4, 32.6), (72.2, 31.6), (73.6, 30.4), (75.9, 32.0)],
    [(1.2, 29.3), (0.0, 29.4), (0.0, 28.3), (2.2, 28.7), (1.2, 29.3)],
    [(80.5, 31.4), (80.5, 33.0), (81.7, 31.8), (83.4, 35.0), (85.0, 32.5), (85.0, 30.8), (87.6, 31.2), (88.8, 32.0), (88.2, 33.5), (88.9, 34.4), (87.0, 36.2), (84.8, 35.9), (83.4, 38.7), (81.1, 39.8), (80.3, 41.5), (78.2, 42.9), (76.8, 47.6), (78.1, 47.9), (78.9, 50.5), (80.2, 50.2), (85.5, 53.2), (88.0, 53.4), (88.1, 56.3), (90.1, 59.5), (91.3, 57.4), (90.2, 54.2), (93.1, 51.3), (91.3, 47.8), (92.4, 46.2), (91.7, 42.4), (95.5, 42.3), (97.8, 44.3), (99.4, 44.4), (99.6, 47.6), (101.1, 48.7), (103.9, 45.5), (106.7, 50.6), (106.4, 51.6), (110.4, 54.2), (111.8, 56.3), (111.9, 58.0), (108.0, 61.0), (102.2, 61.0), (98.0, 66.2), (100.2, 63.9), (103.4, 62.5), (104.2, 63.3), (103.4, 64.3), (104.0, 67.1), (105.1, 67.9), (106.6, 67.6), (107.5, 65.9), (108.2, 67.6), (103.2, 71.2), (102.5, 71.1), (102.5, 69.8), (104.0, 68.6), (101.6, 68.8), (98.4, 72.0), (99.0, 74.2), (95.7, 75.2), (97.2, 75.2), (95.4, 75.5), (94.6, 78.3), (94.0, 77.4), (94.4, 79.1), (93.7, 80.9), (93.3, 78.0), (93.3, 79.6), (92.7, 79.4), (93.8, 83.5), (88.8, 89.8), (89.9, 96.8), (89.7, 99.4), (88.5, 98.3), (87.4, 93.4), (86.3, 91.9), (85.4, 92.6), (84.2, 91.4), (81.7, 91.5), (81.7, 93.1), (80.9, 93.4), (77.5, 92.4), (75.1, 94.6), (74.4, 96.0), (73.9, 103.6), (75.3, 108.4), (77.0, 110.2), (79.2, 109.3), (80.3, 108.4), (80.7, 105.8), (83.7, 105.0), (82.0, 113.6), (85.5, 113.5), (86.9, 114.6), (86.6, 121.0), (88.7, 124.5), (90.4, 123.3), (92.8, 124.8), (94.6, 121.0), (95.9, 120.8), (97.4, 118.9), (98.0, 119.4), (97.2, 120.5), (97.5, 124.1), (97.7, 121.2), (98.9, 120.6), (99.1, 119.4), (100.6, 121.8), (102.4, 121.7), (103.6, 122.5), (104.1, 121.7), (106.3, 121.6), (105.5, 122.0), (105.9, 122.7), (107.3, 123.6), (107.4, 124.8), (108.8, 125.7), (110.6, 128.8), (113.4, 129.2), (115.8, 131.6), (117.0, 135.3), (116.7, 138.1), (118.2, 138.4), (118.3, 139.9), (119.0, 138.9), (121.6, 140.4), (121.9, 142.1), (122.9, 141.7), (126.0, 142.4), (128.5, 145.4), (130.0, 145.9), (130.7, 149.3), (130.4, 151.8), (127.2, 158.0), (126.7, 165.4), (125.1, 171.6), (124.2, 173.2), (121.8, 173.8), (119.1, 176.2), (118.0, 182.0), (113.6, 190.7), (111.4, 191.5), (109.4, 190.0), (110.9, 194.6), (110.0, 196.5), (108.7, 197.4), (105.9, 197.5), (105.5, 200.9), (103.4, 201.0), (103.5, 202.5), (104.6, 202.5), (104.9, 203.3), (103.3, 204.7), (103.0, 207.1), (101.4, 207.8), (101.2, 209.0), (102.9, 210.4), (102.6, 211.8), (99.8, 215.8), (100.7, 218.3), (98.2, 219.1), (97.7, 220.6), (94.5, 218.1), (94.0, 212.6), (95.3, 210.0), (93.9, 209.5), (95.1, 205.6), (96.1, 206.2), (96.6, 203.0), (95.9, 202.6), (95.7, 204.5), (95.1, 204.3), (96.1, 198.2), (95.8, 195.0), (97.7, 187.7), (98.9, 168.3), (97.7, 164.6), (93.6, 160.5), (90.2, 149.0), (88.9, 147.4), (88.7, 145.3), (90.2, 142.1), (89.1, 141.4), (89.2, 139.6), (92.6, 132.1), (91.6, 125.2), (90.4, 124.3), (89.6, 125.6), (90.0, 126.4), (89.2, 126.9), (89.0, 126.0), (86.8, 125.0), (85.5, 122.5), (85.4, 123.3), (84.9, 122.8), (83.3, 117.6), (79.9, 116.6), (76.8, 113.2), (75.1, 114.0), (68.8, 110.0), (67.1, 107.4), (66.6, 103.1), (63.7, 98.8), (63.6, 97.5), (61.0, 93.6), (59.5, 89.6), (58.7, 89.2), (58.8, 91.8), (63.5, 102.2), (63.0, 103.0), (61.0, 100.1), (60.9, 98.1), (58.5, 95.5), (59.3, 94.2), (58.0, 92.7), (56.4, 87.3), (53.4, 84.9), (50.0, 76.2), (50.5, 68.2), (49.8, 64.1), (51.2, 64.3), (51.7, 65.8), (51.4, 62.9), (47.3, 60.1), (46.9, 57.8), (45.8, 57.1), (41.3, 48.9), (39.0, 48.7), (36.1, 46.7), (29.6, 44.6), (28.6, 45.0), (28.8, 46.0), (25.5, 47.3), (26.4, 44.0), (23.4, 47.0), (24.0, 47.7), (23.2, 48.8), (19.4, 52.1), (13.7, 54.6), (20.0, 49.7), (20.7, 47.7), (18.8, 48.4), (17.7, 47.4), (16.2, 48.0), (16.3, 46.6), (14.6, 46.3), (12.5, 43.7), (13.9, 41.2), (17.3, 40.2), (16.6, 39.2), (17.3, 38.7), (13.5, 39.2), (10.7, 37.3), (14.0, 35.9), (14.7, 35.9), (14.6, 36.7), (16.5, 36.6), (11.9, 33.2), (12.4, 32.4), (15.1, 31.6), (16.3, 30.2), (21.1, 28.6), (23.1, 29.6), (32.8, 30.4), (39.1, 32.4), (45.2, 30.4), (45.8, 31.0), (46.7, 29.9), (48.8, 31.5), (50.0, 30.4), (50.1, 31.6), (52.7, 31.0), (58.3, 32.3), (59.5, 33.1), (58.2, 33.9), (63.0, 33.8), (64.0, 34.7), (65.0, 33.9), (64.1, 33.3), (64.6, 32.7), (66.5, 32.5), (70.7, 34.3), (73.4, 34.1), (73.3, 33.1), (74.1, 32.8), (75.5, 33.4), (75.5, 34.8), (77.2, 32.1), (75.2, 30.5), (75.2, 28.8), (76.3, 27.7), (78.4, 28.6), (79.6, 30.4), (78.8, 31.1), (80.5, 31.4)],
    [(59.2, 25.9), (58.8, 26.6), (60.8, 26.1), (62.1, 26.9), (63.1, 26.1), (64.6, 28.1), (65.1, 27.5), (64.4, 25.9), (66.1, 26.0), (67.1, 26.6), (68.0, 29.1), (71.1, 30.6), (71.0, 31.3), (69.5, 31.4), (69.8, 32.6), (66.6, 31.9), (60.0, 32.9), (57.5, 31.9), (56.4, 30.7), (60.8, 30.1), (55.9, 29.8), (55.4, 29.3), (57.5, 28.7), (54.5, 28.3), (55.9, 26.5), (59.2, 25.9)],
    [(68.0, 25.4), (67.2, 26.4), (65.8, 25.4), (68.0, 25.4)],
    [(93.3, 25.9), (90.5, 26.5), (89.2, 25.0), (93.3, 25.9)],
    [(84.1, 25.8), (84.8, 26.8), (85.6, 25.5), (87.9, 24.9), (89.5, 26.5), (89.3, 27.5), (92.0, 26.5), (95.3, 28.6), (97.0, 28.3), (100.9, 30.5), (101.7, 31.9), (100.1, 32.6), (106.3, 35.5), (104.5, 38.3), (102.0, 36.2), (100.8, 36.4), (100.7, 37.3), (103.2, 39.3), (103.5, 41.9), (100.1, 40.3), (102.5, 43.0), (98.1, 41.5), (94.6, 38.8), (92.1, 39.5), (91.3, 39.0), (91.9, 37.9), (95.4, 37.6), (96.4, 34.2), (92.8, 32.4), (93.4, 32.0), (90.9, 30.4), (88.8, 31.1), (82.2, 30.0), (81.4, 29.5), (82.4, 28.8), (81.1, 28.8), (80.8, 27.2), (82.4, 25.2), (84.8, 24.8), (84.1, 25.8)],
    [(71.7, 24.8), (74.4, 24.9), (73.8, 26.1), (75.1, 26.7), (75.0, 28.1), (72.6, 28.6), (69.8, 26.8), (71.6, 26.5), (70.6, 25.5), (71.7, 24.8)],
    [(291.2, 25.7), (287.9, 25.5), (289.9, 24.8), (291.2, 25.7)],
    [(78.1, 26.4), (77.2, 27.6), (76.1, 27.5), (75.6, 26.2), (76.1, 24.7), (80.5, 24.8), (78.1, 26.4)],
    [(53.6, 28.5), (51.2, 29.3), (48.7, 27.8), (50.5, 25.0), (49.6, 24.1), (56.2, 24.2), (58.0, 25.3), (54.7, 26.8), (53.6, 28.5)],
    [(297.7, 22.9), (296.6, 23.5), (293.5, 22.7), (293.7, 22.2), (297.7, 22.9)],
    [(77.7, 23.0), (77.3, 23.6), (74.9, 23.1), (76.6, 22.0), (77.7, 23.0)],
    [(292.6, 22.1), (291.9, 23.3), (287.1, 23.6), (285.3, 22.6), (285.8, 21.5), (286.9, 21.3), (292.6, 22.1)],
    [(73.3, 20.4), (74.0, 21.1), (73.7, 23.0), (69.7, 22.1), (69.7, 21.0), (73.3, 20.4)],
    [(64.6, 21.2), (66.7, 21.5), (66.3, 23.0), (59.6, 23.9), (61.4, 22.8), (56.1, 22.7), (58.1, 20.7), (63.8, 22.3), (62.6, 20.8), (63.4, 20.2), (64.6, 21.2)],
    [(213.8, 29.6), (210.3, 29.5), (208.4, 28.4), (209.2, 26.4), (211.0, 25.1), (210.2, 24.9), (212.3, 23.6), (212.1, 22.9), (217.1, 21.1), (223.3, 20.0), (224.0, 20.6), (214.6, 24.1), (211.9, 27.0), (212.1, 28.3), (213.8, 29.6)],
    [(76.8, 19.8), (79.6, 20.3), (81.7, 22.1), (89.0, 21.9), (90.1, 23.1), (88.2, 23.9), (82.7, 23.9), (78.8, 23.2), (77.5, 21.0), (74.6, 20.3), (74.9, 19.7), (76.8, 19.8)],
    [(57.4, 18.9), (56.6, 20.7), (51.4, 21.3), (54.8, 19.1), (57.4, 18.9)],
    [(258.3, 20.0), (258.5, 20.7), (262.0, 20.4), (264.7, 21.7), (264.5, 22.5), (260.5, 24.3), (263.7, 24.6), (264.2, 25.6), (266.0, 24.9), (272.9, 26.1), (272.9, 24.9), (276.3, 25.2), (277.7, 26.0), (277.6, 27.6), (280.2, 29.5), (281.0, 27.9), (282.5, 28.5), (287.9, 28.4), (287.2, 27.0), (288.4, 26.3), (296.6, 27.3), (299.7, 29.4), (305.1, 29.3), (305.7, 31.1), (306.8, 31.5), (313.1, 31.3), (314.6, 32.7), (315.7, 32.2), (315.0, 31.2), (315.4, 30.5), (322.7, 31.6), (324.0, 32.3), (324.0, 38.4), (321.7, 38.9), (323.5, 42.1), (318.3, 43.5), (315.3, 46.2), (314.0, 45.1), (311.7, 46.3), (311.3, 45.8), (309.2, 46.2), (307.8, 48.7), (308.9, 49.7), (308.8, 51.9), (307.9, 51.9), (307.5, 53.2), (307.9, 53.9), (306.3, 54.7), (306.0, 56.4), (304.7, 56.8), (303.1, 59.8), (301.9, 53.1), (302.3, 51.0), (303.1, 49.3), (304.5, 49.0), (309.3, 44.3), (310.0, 42.1), (308.9, 42.2), (306.1, 45.2), (305.4, 43.3), (303.0, 43.8), (300.8, 46.4), (301.5, 47.3), (298.1, 47.9), (298.2, 46.8), (296.8, 46.5), (295.7, 47.3), (290.0, 47.5), (283.6, 54.1), (285.0, 54.3), (286.3, 55.6), (287.9, 54.9), (289.2, 56.6), (289.2, 57.9), (288.1, 63.7), (286.4, 67.0), (283.4, 71.5), (282.2, 72.4), (281.1, 71.6), (276.8, 77.0), (278.5, 81.6), (278.2, 84.2), (275.8, 85.3), (275.5, 81.7), (276.2, 81.4), (275.6, 80.1), (274.2, 79.6), (274.8, 77.4), (273.8, 76.8), (270.9, 78.4), (272.0, 76.0), (271.5, 75.2), (269.1, 77.8), (268.2, 77.9), (267.8, 78.6), (269.0, 80.6), (269.7, 81.0), (270.7, 79.9), (272.1, 80.6), (272.3, 81.4), (271.0, 81.8), (269.2, 84.5), (271.7, 89.4), (271.1, 91.0), (271.9, 92.3), (271.5, 94.7), (268.8, 100.4), (266.3, 103.1), (261.7, 105.2), (261.4, 106.8), (260.9, 106.9), (260.9, 105.2), (259.7, 104.7), (257.3, 107.7), (257.1, 108.8), (260.0, 114.6), (260.4, 117.4), (260.3, 120.1), (256.6, 124.8), (256.6, 122.8), (255.1, 121.7), (254.3, 119.3), (252.7, 118.6), (252.9, 117.4), (252.1, 117.4), (251.3, 123.8), (254.7, 129.5), (255.8, 136.0), (253.3, 133.8), (252.1, 128.1), (250.7, 125.1), (250.5, 126.0), (250.9, 120.5), (249.4, 112.0), (247.8, 113.9), (246.8, 113.4), (246.9, 110.1), (244.3, 103.1), (243.4, 103.0), (243.2, 104.5), (242.1, 104.2), (240.3, 105.0), (239.8, 107.1), (236.0, 112.6), (234.3, 113.6), (233.9, 122.1), (231.8, 125.8), (228.2, 113.5), (227.4, 105.3), (225.4, 106.0), (224.2, 104.1), (224.4, 103.0), (221.7, 99.0), (217.3, 99.5), (213.7, 98.5), (212.8, 96.4), (211.2, 97.4), (208.4, 95.3), (207.1, 91.8), (205.2, 92.0), (207.7, 100.0), (207.9, 98.1), (208.4, 98.4), (208.6, 101.2), (210.6, 101.0), (212.7, 97.5), (213.2, 100.8), (214.9, 101.9), (215.8, 103.8), (214.0, 107.0), (213.9, 109.0), (211.7, 111.6), (209.1, 112.9), (209.0, 114.1), (205.8, 116.5), (201.1, 118.6), (200.4, 112.3), (197.2, 105.4), (196.6, 101.7), (193.2, 95.0), (193.4, 92.8), (192.5, 95.6), (191.2, 92.2), (194.0, 102.6), (195.2, 104.3), (195.7, 109.5), (197.3, 113.6), (201.0, 119.0), (200.4, 120.0), (202.2, 122.0), (208.0, 119.6), (207.9, 121.7), (205.0, 131.5), (198.2, 141.9), (197.3, 145.2), (196.9, 147.9), (198.4, 154.5), (198.7, 160.5), (197.5, 163.6), (193.3, 168.3), (193.9, 175.0), (191.3, 177.4), (191.0, 182.1), (187.4, 188.3), (185.2, 190.0), (182.3, 189.9), (179.7, 191.4), (178.4, 189.9), (178.4, 186.5), (175.7, 179.5), (174.8, 171.9), (172.6, 165.7), (172.6, 162.2), (174.3, 154.5), (172.7, 145.7), (169.9, 139.7), (170.5, 132.3), (169.7, 130.7), (167.3, 131.5), (165.9, 128.4), (163.7, 128.6), (160.2, 130.8), (157.8, 130.1), (155.2, 131.3), (153.9, 130.6), (150.8, 126.9), (148.6, 121.3), (147.0, 119.3), (146.1, 115.4), (147.5, 110.2), (146.7, 104.4), (149.0, 97.7), (153.4, 92.1), (153.6, 88.1), (155.8, 85.7), (156.7, 83.2), (160.0, 84.1), (163.3, 81.9), (170.6, 80.7), (171.2, 81.7), (172.0, 81.4), (171.3, 86.2), (175.7, 88.5), (176.1, 89.9), (179.2, 91.6), (180.0, 90.5), (180.1, 88.6), (181.4, 87.6), (188.0, 90.7), (189.9, 89.6), (190.8, 90.6), (192.4, 90.5), (194.4, 84.9), (194.5, 81.8), (193.2, 81.6), (191.3, 82.6), (190.5, 81.8), (188.7, 82.6), (186.9, 81.8), (185.6, 77.5), (186.6, 76.0), (187.9, 76.0), (188.3, 74.8), (190.0, 75.0), (192.2, 73.6), (193.7, 73.5), (196.5, 75.2), (198.3, 75.1), (199.5, 73.7), (199.3, 72.6), (195.0, 68.6), (196.4, 67.1), (195.9, 66.5), (197.2, 65.5), (193.5, 67.0), (193.5, 68.0), (194.9, 68.3), (194.7, 68.8), (192.5, 70.0), (191.2, 68.5), (192.0, 67.3), (189.7, 66.6), (188.0, 69.1), (186.9, 72.7), (187.9, 75.0), (185.7, 76.4), (185.5, 75.4), (184.4, 75.2), (183.3, 75.6), (183.5, 76.7), (182.4, 76.3), (183.6, 80.3), (182.8, 79.9), (182.8, 82.2), (182.2, 82.2), (179.5, 76.3), (179.6, 74.0), (173.8, 67.9), (173.1, 68.4), (173.3, 70.4), (178.6, 76.4), (178.5, 77.0), (177.2, 76.0), (177.3, 78.3), (176.5, 79.8), (175.9, 76.6), (172.9, 74.1), (171.2, 70.7), (170.0, 70.0), (167.9, 71.9), (164.8, 72.0), (164.7, 73.8), (162.7, 75.1), (161.7, 77.7), (162.1, 78.6), (160.1, 81.8), (158.1, 81.8), (157.2, 82.9), (156.1, 81.4), (154.0, 81.5), (153.5, 72.0), (154.8, 70.9), (160.3, 71.4), (160.8, 70.5), (160.9, 67.4), (159.3, 65.1), (158.0, 64.5), (157.9, 63.4), (160.5, 63.4), (160.3, 61.7), (161.1, 62.3), (163.2, 61.1), (163.5, 59.9), (165.4, 58.8), (166.2, 56.6), (169.3, 55.9), (169.9, 55.2), (169.7, 50.4), (171.5, 49.5), (171.8, 51.4), (170.7, 52.9), (171.8, 55.2), (173.3, 54.5), (174.7, 55.6), (177.9, 53.9), (179.7, 54.5), (181.1, 53.4), (181.4, 50.0), (182.3, 49.4), (183.7, 50.6), (184.0, 48.5), (183.0, 47.2), (187.2, 46.8), (188.2, 46.0), (187.3, 45.2), (182.6, 46.2), (181.2, 44.9), (181.4, 41.1), (184.9, 38.2), (183.5, 36.8), (182.0, 37.2), (181.2, 39.2), (178.1, 41.8), (177.4, 43.9), (178.9, 45.9), (177.1, 48.0), (176.3, 52.0), (175.2, 51.8), (174.7, 53.0), (173.6, 53.1), (171.3, 46.8), (169.5, 48.6), (168.3, 48.9), (167.1, 48.2), (166.5, 43.0), (171.5, 39.1), (175.3, 34.0), (179.3, 30.9), (182.7, 30.4), (184.1, 29.1), (187.3, 28.8), (190.2, 30.0), (189.0, 30.4), (190.0, 31.3), (190.9, 30.8), (198.3, 33.8), (199.0, 35.6), (198.0, 36.4), (196.5, 36.8), (191.9, 35.8), (193.3, 37.0), (193.4, 39.2), (195.3, 40.1), (194.9, 38.7), (195.5, 38.1), (197.6, 39.1), (198.4, 38.7), (197.8, 37.6), (199.9, 36.1), (201.6, 36.7), (202.1, 35.6), (201.1, 32.9), (203.6, 33.3), (204.1, 34.2), (203.0, 34.4), (203.0, 35.3), (203.7, 35.8), (210.3, 32.4), (211.0, 32.5), (210.1, 33.4), (214.9, 32.4), (215.9, 33.3), (217.0, 32.3), (216.0, 31.4), (216.5, 30.9), (219.2, 31.4), (223.7, 33.6), (224.3, 32.8), (222.2, 31.5), (222.0, 29.1), (224.3, 26.3), (227.3, 26.4), (226.7, 28.5), (227.5, 30.1), (227.3, 32.2), (228.3, 33.1), (226.2, 36.3), (227.2, 36.5), (229.5, 34.1), (229.4, 32.2), (228.5, 32.1), (228.2, 31.2), (229.0, 29.7), (227.8, 28.4), (229.4, 27.4), (229.2, 26.3), (230.1, 27.1), (229.8, 28.6), (230.7, 28.9), (230.3, 27.8), (231.8, 27.2), (235.4, 28.0), (234.5, 25.1), (240.1, 24.6), (239.4, 23.8), (240.5, 22.8), (245.9, 21.4), (252.7, 20.8), (253.8, 19.5), (255.9, 18.9), (257.5, 19.4), (256.2, 19.7), (258.3, 20.0)],
    [(62.8, 18.9), (59.8, 18.8), (61.9, 18.2), (63.1, 18.4), (62.8, 18.9)],
    [(184.3, 18.6), (180.7, 18.9), (181.3, 18.5), (180.7, 18.0), (182.6, 17.7), (184.3, 18.6)],
    [(75.8, 18.3), (73.7, 18.3), (73.2, 17.1), (76.0, 17.8), (75.8, 18.3)],
    [(71.9, 17.9), (72.3, 18.5), (67.3, 17.8), (68.2, 17.4), (67.1, 16.4), (71.9, 17.9)],
    [(256.6, 17.9), (251.5, 18.5), (253.9, 16.3), (256.8, 17.3), (256.6, 17.9)],
    [(178.4, 15.8), (181.4, 16.9), (179.1, 17.5), (177.4, 20.2), (176.3, 20.3), (174.4, 19.4), (175.2, 18.8), (172.1, 17.1), (171.4, 15.9), (177.3, 15.3), (178.4, 15.8)],
    [(184.9, 14.7), (186.7, 15.2), (182.7, 16.3), (177.6, 14.8), (184.9, 14.7)],
    [(208.0, 14.5), (204.8, 15.3), (203.9, 15.0), (204.4, 14.5), (202.4, 14.4), (207.0, 13.9), (208.0, 14.5)],
    [(251.9, 17.0), (247.5, 16.8), (244.1, 14.8), (248.3, 13.4), (252.2, 15.7), (251.9, 17.0)],
    [(83.7, 15.9), (84.8, 16.4), (80.3, 18.1), (78.4, 17.9), (77.4, 17.2), (78.2, 16.3), (76.5, 16.3), (75.0, 15.1), (77.1, 13.8), (76.7, 13.5), (78.8, 13.4), (83.0, 14.8), (83.7, 15.9)],
    [(100.4, 10.6), (104.7, 10.9), (106.3, 11.7), (101.1, 13.0), (103.1, 13.0), (97.9, 15.6), (92.8, 16.4), (94.0, 16.6), (93.4, 16.8), (94.1, 17.6), (90.2, 19.6), (91.9, 20.3), (89.5, 21.2), (81.5, 20.7), (81.3, 20.0), (83.0, 19.7), (82.6, 18.6), (85.5, 19.1), (82.8, 17.8), (85.4, 16.3), (83.8, 14.9), (88.3, 14.6), (83.2, 14.5), (79.6, 12.4), (85.0, 11.3), (87.1, 11.8), (87.8, 10.9), (90.6, 10.5), (100.4, 10.6)],
    [(137.6, 9.9), (143.2, 11.2), (133.7, 12.2), (141.4, 12.1), (142.1, 12.7), (141.1, 13.6), (147.8, 12.4), (151.0, 13.4), (144.0, 15.1), (146.0, 15.1), (144.3, 17.2), (144.3, 19.0), (145.4, 20.0), (142.5, 20.5), (144.1, 21.3), (144.4, 22.6), (143.4, 22.8), (144.6, 24.1), (142.6, 24.2), (143.6, 24.8), (143.3, 25.4), (140.8, 25.6), (141.9, 27.3), (139.7, 27.1), (142.1, 28.4), (142.4, 29.6), (140.8, 29.9), (139.0, 28.5), (139.3, 29.5), (138.3, 30.3), (141.9, 30.5), (137.0, 33.0), (133.4, 33.5), (131.2, 35.8), (126.2, 37.6), (124.9, 40.7), (123.5, 41.9), (123.8, 43.1), (123.0, 45.9), (118.6, 44.7), (115.5, 40.4), (113.4, 35.0), (114.3, 33.2), (115.7, 32.6), (116.2, 30.8), (113.9, 31.8), (112.8, 31.3), (113.1, 29.4), (115.7, 29.8), (111.7, 28.1), (112.8, 26.7), (109.3, 22.2), (106.9, 21.3), (100.3, 21.4), (97.7, 19.9), (101.9, 19.4), (96.0, 18.3), (96.2, 17.7), (102.9, 16.3), (103.2, 15.7), (100.8, 15.2), (106.0, 13.3), (105.6, 12.6), (110.5, 12.0), (114.3, 12.4), (116.6, 11.6), (121.9, 12.8), (119.8, 12.0), (119.9, 11.3), (122.9, 10.4), (137.6, 9.9)],
]
LAND_HOLES = [
    [(206.2, 74.7), (207.4, 76.3), (206.6, 76.4), (206.0, 78.5), (206.3, 80.4), (207.8, 81.5), (210.4, 81.3), (210.5, 78.3), (209.4, 76.6), (209.6, 75.3), (211.3, 75.2), (210.3, 73.4), (209.5, 74.9), (209.3, 72.4), (208.2, 71.9), (207.3, 69.6), (208.2, 69.7), (208.2, 68.6), (209.7, 68.6), (209.7, 66.2), (208.1, 65.9), (206.2, 66.9), (204.0, 69.6), (206.2, 74.7)],
]


def draw_map_tall(draw, x, y, w, h):
    """Tall locator map card for the map + supporting band.

    Style per Aris's example ("WHERE IT HAPPENED"): tan/beige land on
    pale blue ocean, numbered pins with small place-name labels beside
    each. Pins stay region-colored circles with white numbers (standing
    format rule — the circle IS the region tag). The caption "Pin mark
    heroes and panels #1-11" sits directly under the map drawing on
    the white panel background (part of the map area), and the certainty
    legend lives below it in its own warm-grey tinted box (v8) so it
    reads as a separate element, not part of the map. Local coords in
    a 324 x 230 map space; pins are staggered so no two overlap
    (radius 7 needs >=15 px between centres).
    """
    draw.rounded_rectangle([x, y, x + w, y + h], radius=6,
                           fill=CARD, outline=LINE, width=1)
    mx, my = x + 6, y + 6
    mw = w - 12
    draw.text((mx, my), "WHERE IT HAPPENED", font=font(10, bold=True),
              fill=INK)
    ax, ay = mx, my + 16
    aw = mw
    ah = 230
    draw.rectangle([ax, ay, ax + aw, ay + ah], fill=(200, 220, 235))
    # graticule
    for gx in range(ax + 40, ax + aw, 40):
        draw.line([gx, ay, gx, ay + ah], fill=(182, 205, 224), width=1)
    for gy in range(ay + 36, ay + ah, 36):
        draw.line([ax, gy, ax + aw, gy], fill=(182, 205, 224), width=1)
    land = (210, 190, 150)
    ocean = (200, 220, 235)
    # real coastlines (Natural Earth 110m land, embedded above)
    for pts in LAND_POLYS:
        draw.polygon([(ax + px, ay + py) for px, py in pts], fill=land)
    # lake hole (Caspian Sea) cut back to ocean colour
    for pts in LAND_HOLES:
        draw.polygon([(ax + px, ay + py) for px, py in pts], fill=ocean)
    # pins: (n, region, px, py) — projected from real lon/lat
    # (Brussels, Seoul, Gaza, Riga, Kyiv, Tokyo, Canberra, Berlin,
    # Paris, Nairobi, central Africa), nudged a few px only where
    # pins would collide (Europe cluster, Seoul/Tokyo pair)
    pins = [(1, "EUROPE", 172, 50), (2, "ASIA", 274, 78),
            (3, "MIDDLE EAST", 193, 90), (4, "EUROPE", 190, 42),
            (5, "EUROPE", 198, 58), (6, "ASIA", 289, 86),
            (7, "OCEANIA", 296, 192), (8, "EUROPE", 180, 66),
            (9, "EUROPE", 164, 63), (10, "AFRICA", 197, 142),
            (11, "AFRICA", 180, 132)]
    # place labels: (text, px, py) — each placed so it does not overlap
    # any pin or any other label, and is the nearest label to its pin
    labels = {1: ("Brussels", 122, 36), 2: ("Asia", 252, 90),
              3: ("Gaza", 204, 88), 4: ("Latvia", 200, 24),
              5: ("Kyiv", 208, 56), 6: ("Tokyo", 274, 60),
              7: ("Canberra", 232, 190), 8: ("Europe", 150, 84),
              9: ("Paris", 126, 72), 10: ("Nairobi", 208, 138),
              11: ("Africa", 150, 148)}
    lf = font(9)
    for n, region, px, py in pins:
        num_circle(draw, ax + px, ay + py, 7, region, n)
    for n, (lab, lx, ly) in labels.items():
        draw.text((ax + lx, ay + ly), lab, font=lf, fill=(30, 30, 30))
    # caption directly under the map drawing, on the white panel
    # background — part of the map area, per Aris (v8)
    cy = ay + ah + 2
    draw.text((mx, cy), "Pin mark heroes and panels #1-11",
              font=font(9), fill=MUTED)
    # certainty legend in its own tinted box below the caption (v8):
    # the warm-grey tint separates it from the white map area
    TINT = (239, 237, 231)  # #EFEDE7
    bx0, by0 = x + 4, cy + 14
    bx1, by1 = x + w - 4, y + h - 3
    draw.rounded_rectangle([bx0, by0, bx1, by1], radius=4,
                           fill=TINT, outline=(220, 216, 206), width=1)
    draw.text((bx0 + 6, by0 + 4), "CERTAINTY", font=font(9, bold=True),
              fill=INK)
    defs = ("CONFIRMED certain · OFFICIAL official statement · "
            "REPORTED named outlets · CLAIM one side's claim · "
            "PROPOSAL announced plan.")
    lines = wrap(draw, defs, font(9), (bx1 - bx0) - 12)
    yy = by0 + 16
    for ln in lines:
        draw.text((bx0 + 6, yy), ln, font=font(9), fill=MUTED)
        yy += 11


# ---------------------------------------------------------------- page
def build():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    M = 10  # margin
    x0, x1 = M, W - M
    cw = x1 - x0

    # --- masthead (newspaper nameplate, same sans font as before) ---
    # Top line: title left (red, bold), counts right, shared baseline.
    # SHRUNK (v5): smaller type so the date can grow; the freed space
    # goes to the date headline, heroes stay at y=90.
    RED = (150, 30, 20)
    NAVY = (18, 28, 64)
    draw.text((x0, 15), "THE WORLD IN ONE DAY", font=font(12, bold=True),
              fill=RED, anchor="ls")
    draw.text((x1, 15), "35 STORIES • 6 REGIONS • 11 FIELDS",
              font=font(11, bold=True), fill=INK, anchor="rs")
    draw.line([x0, 21, x1, 21], fill=LINE, width=1)
    # Big centered date headline, same sans font, dark navy — 46px (v5),
    # ink spans y 28–72, clear of the rule (21) and the region key (75).
    draw.text(((x0 + x1) / 2, 63), "Friday 27 November 2026",
              font=font(46, bold=True), fill=NAVY, anchor="ms")

    # --- region key row (directly under the date) ---
    y = 75
    chip_w = cw // 6
    for i, reg in enumerate(REGION_ORDER):
        cx0 = x0 + i * chip_w
        draw.rounded_rectangle([cx0 + 2, y, cx0 + chip_w - 2, y + 14],
                               radius=4, fill=REGIONS[reg])
        f = font(9, bold=True)
        tw = draw.textlength(reg, font=f)
        draw.text((cx0 + chip_w / 2 - tw / 2, y + 2), reg, font=f,
                  fill=(255, 255, 255))

    # --- heroes (3 across) ---
    hy, hh = 90, 226
    hw = (cw - 16) // 3
    for i, hs in enumerate(HEROES):
        hx = x0 + i * (hw + 8)
        draw.rounded_rectangle([hx, hy, hx + hw, hy + hh], radius=6,
                               fill=CARD, outline=LINE, width=1)
        ix, iy, iw, ih = hx + 6, hy + 6, hw - 12, 128
        globals()["scene_" + hs["scene"]](draw, ix, iy, iw, ih)
        draw.rectangle([ix, iy, ix + iw, iy + ih], outline=LINE, width=1)
        # number circle on the LEFT of the illustration
        num_circle(draw, ix + 16, iy + ih // 2, 14, hs["region"], hs["n"])
        ty = iy + ih + 8
        title_with_chip(draw, hx + 10, ty, hs["title"], hs["cert"], hw - 20,
                        fsz=17, chiph=15)
        draw.text((hx + 10, ty + 22), hs["sub"], font=font(11), fill=MUTED)
        why = "WHY IT MATTERS: " + hs["why"]
        lines = wrap(draw, why, font(10, oblique=True), hw - 20)
        yy = ty + 40
        for ln in lines[:3]:
            draw.text((hx + 10, yy), ln, font=font(10, oblique=True),
                      fill=(70, 66, 58))
            yy += 13

    # --- panels (2 rows x 4) ---
    py, ph = 322, 106
    pw = (cw - 24) // 4
    for i, pn in enumerate(PANELS):
        row, col = divmod(i, 4)
        px = x0 + col * (pw + 8)
        pyy = py + row * (ph + 8)
        draw.rounded_rectangle([px, pyy, px + pw, pyy + ph], radius=6,
                               fill=CARD, outline=LINE, width=1)
        ix, iy, iw, ih = px + 6, pyy + 6, pw - 12, 56
        globals()["scene_" + pn["scene"]](draw, ix, iy, iw, ih)
        draw.rectangle([ix, iy, ix + iw, iy + ih], outline=LINE, width=1)
        num_circle(draw, ix + 13, iy + ih // 2, 11, pn["region"], pn["n"])
        ty = iy + ih + 6
        title_with_chip(draw, px + 8, ty, pn["title"], pn["cert"], pw - 16,
                        fsz=12, chiph=12)
        sub_lines = wrap(draw, pn["sub"], font(10), pw - 16)
        yy = ty + 17
        for ln in sub_lines[:2]:
            draw.text((px + 8, yy), ln, font=font(10), fill=MUTED)
            yy += 12

    # --- map + supporting band: 3 columns (map | #12-23 | #24-35) ---
    by0, bh = 550, 312
    map_w, gap = 336, 8
    sup_w = (cw - map_w - 2 * gap) // 2  # 326
    draw_map_tall(draw, x0, by0, map_w, bh)
    # supporting: 2 columns x 12, numbered DOWN each column; two lines per
    # row (title + chip on line 1, full one-liner on line 2) so nothing is
    # dropped in the narrower columns
    row_h = bh // 12  # 26
    for i, (n, region, cert, title, text) in enumerate(SUPPORTING):
        col = 0 if i < 12 else 1
        row = i % 12
        rx = x0 + map_w + gap + col * (sup_w + gap)
        ry = by0 + row * row_h
        if row % 2 == 0:
            draw.rectangle([rx, ry, rx + sup_w, ry + row_h], fill=(244, 240, 230))
        num_circle(draw, rx + 10, ry + row_h // 2, 8, region, n)
        # title line + full-word certainty chip at the right edge
        f = font(11, bold=True)
        cf = font(8, bold=True)
        cw2 = draw.textlength(cert, font=cf) + 10
        t = title
        while draw.textlength(t, font=f) > sup_w - 22 - cw2 - 12 and len(t) > 4:
            t = t[:-1]
        if t != title:
            t = t.rstrip() + "…"
        draw.text((rx + 22, ry + 2), t, font=f, fill=INK)
        draw.rounded_rectangle([rx + sup_w - cw2 - 2, ry + 3,
                                rx + sup_w - 2, ry + 15], radius=5,
                               fill=CERT[cert])
        draw.text((rx + sup_w - cw2 + 3, ry + 4), cert, font=cf,
                  fill=(255, 255, 255))
        # one-liner on its own line, full column width
        tf = font(10)
        t2 = text
        while draw.textlength(t2, font=tf) > sup_w - 22 - 4 and len(t2) > 4:
            t2 = t2[:-1]
        if t2 != text:
            t2 = t2.rstrip() + "…"
        draw.text((rx + 22, ry + 14), t2, font=tf, fill=MUTED)

    # --- big numbers strip ---
    by = 874
    draw.line([x0, by - 4, x1, by - 4], fill=LINE, width=1)
    cell = cw // 6
    for i, (num, lab) in enumerate(BIG_NUMBERS):
        cx0 = x0 + i * cell
        f = font(16, bold=True)
        nw = draw.textlength(num, font=f)
        draw.text((cx0 + cell / 2 - nw / 2, by), num, font=f, fill=INK)
        lf = font(8, bold=True)
        lw = draw.textlength(lab, font=lf)
        draw.text((cx0 + cell / 2 - lw / 2, by + 19), lab, font=lf,
                  fill=MUTED)

    # --- UTC timeline ---
    ty = 908
    draw.line([x0, ty - 4, x1, ty - 4], fill=LINE, width=1)
    for i, (tm, lab) in enumerate(TIMELINE):
        cx0 = x0 + i * cell
        draw.ellipse([cx0 + 8, ty + 2, cx0 + 16, ty + 10], fill=(150, 30, 20))
        draw.text((cx0 + 20, ty), tm, font=font(10, bold=True), fill=INK)
        lines = wrap(draw, lab, font(9), cell - 24)
        yy = ty + 13
        for ln in lines[:2]:
            draw.text((cx0 + 20, yy), ln, font=font(9), fill=MUTED)
            yy += 10

    # --- date check box ---
    dy = 944
    draw.rounded_rectangle([x0, dy, x1, dy + 58], radius=6,
                           outline=(150, 30, 20), width=2, fill=(255, 250, 240))
    draw.text((x0 + 10, dy + 5), "DATE CHECK — FRIDAY 27 NOVEMBER 2026 ONLY",
              font=font(11, bold=True), fill=(150, 30, 20))
    draw.text((x0 + 10, dy + 21),
              "IN: all 35 stories above happened or were first reported on 27 Nov 2026.",
              font=font(9), fill=INK)
    draw.text((x0 + 10, dy + 33),
              "OUT — NOT 27 Nov: Nuseirat school (26 Nov) · Qatar–Sisi Cairo (26 Nov) · "
              "Ras Tanura claim (25 Nov) · Kyiv mall missile (25 Nov) · COP31 (22 Nov) · "
              "Victoria election (28 Nov) · OPEC+ meeting (29 Nov).",
              font=font(9), fill=INK)

    # --- sources ---
    draw.text((x0, 1008), SOURCES, font=font(8), fill=MUTED)
    return img


def main():
    img = build()
    img.save("entry.png", format="PNG", optimize=True)


if __name__ == "__main__":
    main()
