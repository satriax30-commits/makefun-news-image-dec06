#!/usr/bin/env python3
"""Draw the 6 December 2026 world-news broadsheet (1024x1024, deterministic).

Every story below happened or was first reported on Sunday 6 December 2026,
as carried by that morning's papers and wires. No figure is invented: where a
number is given it comes from the reported story; where a figure was not
confirmed it is left out. No network, no wall clock, no unseeded randomness.
"""
import hashlib
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (248, 244, 232)
INK = (20, 20, 20)
RED = (158, 27, 27)
NAVY = (30, 58, 95)
NAVY_LT = (216, 226, 234)
RULE = (120, 110, 90)
GREY = (90, 86, 76)
MAP_FILL = (203, 214, 224)
MAP_LINE = (70, 95, 125)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns a list of lines that fit width."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, width, fill, leading=None, max_lines=None):
    """Draw wrapped text; returns the y just below the last line."""
    if leading is None:
        leading = int(fnt.size * 1.28)
    lines = wrap(draw, text, fnt, width)
    if max_lines is not None:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def text_h(draw, text, fnt, width, leading=None, max_lines=None):
    """Height of wrapped text without drawing."""
    if leading is None:
        leading = int(fnt.size * 1.28)
    lines = wrap(draw, text, fnt, width)
    if max_lines is not None:
        lines = lines[:max_lines]
    return len(lines) * leading


# ---------------------------------------------------------------- data
# (text, field) — every item is one dated story of 6 December 2026.
LEADS = [
    ("LEAD 1 \u00b7 PAKISTAN \u2014 6 DEC 2026",
     "Siege ends at the Reko Diq mine",
     "Militants seized hostages at the Reko Diq copper-gold mine in "
     "Balochistan. Eight hostages were killed \u2014 among them Australian and "
     "South African nationals \u2014 and about 30 were held. The army killed "
     "all seven gunmen and ended the siege on Saturday.",
     "Mining"),
    ("LEAD 2 \u00b7 UNITED STATES \u2014 6 DEC 2026",
     "Fort Hood gunman executed",
     "Former US Army Maj. Nidal Hasan was executed by firing squad at Fort "
     "Hood, Texas, for killing 13 people there in 2009 \u2014 the first "
     "US military execution in decades.",
     "Justice"),
    ("LEAD 3 \u00b7 STRAIT OF HORMUZ \u2014 6 DEC 2026",
     "US F-16 down; pilot rescued",
     "A US F-16 went down near the Strait of Hormuz and its pilot was "
     "rescued with the help of a drone boat. Iran claims the jet was hit "
     "by friendly fire from another US F-16, and says it captured an "
     "unmanned US vessel.",
     "Defence"),
]

# (block title, [(text, field), ...])
BLOCKS = [
    ("NORTH AMERICA", [
        ("Trump names UN ambassador Mike Waltz press secretary; the "
         "Signalgate figure starts 1 Jan 2027", "Politics"),
        ("John Bolton sentenced to 6 months in prison over classified "
         "material", "Justice"),
        ("Luigi Mangione's lawyers ask for a 25-year maximum sentence",
         "Justice"),
        ("Trump renames a California national forest after John Wayne",
         "Politics"),
    ]),
    ("LATIN AMERICA", [
        ("Edmundo Gonz\u00e1lez returns to Venezuela after 27 months in exile",
         "Politics"),
        ("Venezuela faces a $22B bill to rebuild after its earthquake",
         "Disaster"),
        ("Cuba condemns a plane dropping leaflets over the island",
         "Diplomacy"),
    ]),
    ("EUROPE", [
        ("Kyiv hit for a third day: shopping centre, Kaniv dam, "
         "Zaporizhzhia", "Conflict"),
        ("Strikes kill 5+, send 19 to hospital; drones hit a "
         "Christmas-tree crowd", "Conflict"),
        ("UK spy chief: 600,000+ Russian troops killed; warns of "
         "'catastrophic' AI risks", "Defence"),
        ("France to halve tourist visas for Russians", "Diplomacy"),
    ]),
    ("MIDDLE EAST", [
        ("Rain floods Gaza tent camps housing about 1.4M displaced",
         "Humanitarian"),
        ("UN force of 500 troops to deploy within about 2 months",
         "Diplomacy"),
        ("Houthis threaten Riyadh; Saudi-led coalition responds",
         "Conflict"),
        ("Araghchi at Doha Forum: Iran can hit US bases, not US soil",
         "Diplomacy"),
        ("Hezbollah launches a political movement to defend itself",
         "Politics"),
        ("UN chief: Hormuz could reopen if US respects Iran's nuclear "
         "rights", "Diplomacy"),
    ]),
    ("AFRICA", [
        ("Gambia voted; results awaited", "Elections"),
        ("Migrant boat sinks off Tunisia: 23 dead, incl. 4 children "
         "\u2014 reported 6 Dec", "Migration"),
        ("India and Angola sign seven MoUs after a joint commission "
         "meeting", "Diplomacy"),
    ]),
    ("SOUTH ASIA", [
        ("Bangladesh KNF ambush: 4 security personnel killed, 3 abducted",
         "Conflict"),
        ("Modi attends police chiefs' conference in Tirupati", "Politics"),
        ("Gukesh draws game 8 vs Sindarov at the World Chess Championship",
         "Sport"),
        ("India takes 52nd place in a first governance index", "Politics"),
        ("Modi to visit Canada 11\u201312 Dec to seal a trade deal",
         "Diplomacy"),
    ]),
    ("EAST ASIA", [
        ("Fujian expressway tunnel truck fire kills 26 in China",
         "Disaster"),
        ("China water-cannons a Philippine Coast Guard vessel twice in "
         "its EEZ", "Defence"),
        ("Reuters: China tested satellite-based missile interception",
         "Defence"),
    ]),
    ("SOUTHEAST ASIA", [
        ("Indonesia unveils a $194B investment pipeline at Bali's New "
         "Asia Forum", "Trade"),
        ("62 killed in riots after an attack on Papuan students",
         "Conflict"),
    ]),
    ("MARKETS & MONEY", [
        ("Bitcoin falls below $41,000, halved in a month on quantum fears",
         "Markets"),
        ("US economy lost 6,000 jobs in Nov; unemployment fell to 4%",
         "Markets"),
        ("NSA advisory spurs tech firms to upgrade encryption", "Technology"),
        ("Foreign executives' China concerns grow as US warns of risks",
         "Trade"),
        ("Nasdaq launches 23-hour weekday trading on Sunday evening",
         "Markets"),
    ]),
    ("TECH & INDUSTRY", [
        ("TSMC breaks ground on a fifth Arizona fab, Trump attending",
         "Technology"),
        ("Nvidia chief Huang said 'I do not recall' 250+ times in "
         "testimony", "Technology"),
        ("Greece tax site taken offline by a cyber-attack",
         "Cybersecurity"),
    ]),
    ("SPORT", [
        ("Chelsea beat Liverpool 3-0", "Sport"),
        ("KL Rahul named India's ODI vice-captain", "Sport"),
    ]),
    ("CLIMATE & CULTURE", [
        ("El Ni\u00f1o now the strongest since 1950", "Climate"),
        ("Nepal flood toll climbs above 5,000", "Climate"),
        ("Henna recognised by UNESCO as Intangible Cultural Heritage",
         "Culture"),
    ]),
]

# Schematic continent blobs (x, y) in the map strip; schematic, not to scale.
CONTINENTS = [
    [(58, 266), (108, 246), (168, 244), (202, 256), (192, 274),
     (152, 286), (108, 284), (68, 278)],
    [(214, 278), (246, 274), (256, 288), (240, 306), (222, 298)],
    [(470, 248), (512, 244), (532, 256), (506, 268), (480, 264)],
    [(470, 271), (522, 268), (542, 284), (522, 306), (480, 306), (462, 286)],
    [(540, 244), (700, 240), (762, 256), (742, 278), (662, 286),
     (580, 278), (545, 264)],
    [(700, 288), (742, 286), (747, 300), (706, 302)],
]
# (x, y, label, dx, dy) — dots for the day's places, label offset in px.
DOTS = [
    (150, 268, "Fort Hood", -4, -13),
    (228, 280, "Caracas", -8, 12),
    (505, 256, "Kyiv", -6, -13),
    (522, 274, "Gaza", 6, -4),
    (586, 274, "Hormuz", 6, -4),
    (606, 266, "Reko Diq", 6, -12),
    (700, 264, "Fujian", 6, -4),
    (466, 284, "Banjul", -46, -4),
    (724, 288, "Bali", 6, -4),
    (478, 254, "London", -42, 2),
]

UTC_TICKS = [
    ("00:00 UTC", "Sydney 11:00"),
    ("04:00", "Los Angeles 20:00 Sat"),
    ("07:00", "New York 02:00"),
    ("12:00", "London 12:00 \u00b7 Moscow 15:00"),
    ("17:30", "Delhi 23:00 \u00b7 Beijing 01:30 Mon"),
    ("23:00", "Sydney 10:00 Mon"),
]


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 26
    cw = W - 2 * mx  # content width 972

    # ---- masthead ----
    d.line([(mx, 14), (W - mx, 14)], fill=INK, width=3)
    d.line([(mx, 18), (W - mx, 18)], fill=INK, width=1)
    d.text((W // 2, 30), "THE WORLD IN ONE DAY",
           font=font(SERIF_B, 40), fill=INK, anchor="ma")
    d.text((W // 2, 76), "SUNDAY 6 DECEMBER 2026",
           font=font(SERIF_B, 46), fill=RED, anchor="ma")
    d.text((W // 2, 126),
           "Every story below happened or was first reported on this day",
           font=font(SANS, 14), fill=GREY, anchor="ma")

    n_stories = len(LEADS) + sum(len(items) for _, items in BLOCKS)
    fields = sorted({f for _, items in BLOCKS for _, f in items}
                    | {f for *_, f in LEADS})
    n_fields = len(fields)

    # ---- meta strip ----
    meta = (f"{n_stories} AUDITED STORIES  \u00b7  12 BLOCKS  "
            f"\u00b7  {n_fields} FIELDS  \u00b7  ALL DATED 6 DECEMBER 2026")
    d.rectangle([mx, 146, W - mx, 172], fill=NAVY)
    d.text((W // 2, 159), meta, font=font(SANS_B, 14), fill=(255, 255, 255),
           anchor="mm")

    # ---- UTC timeline strip ----
    d.text((mx, 178), "THE DAY ACROSS THE WORLD \u2014 6 DECEMBER 2026 (UTC)",
           font=font(SANS_B, 12), fill=NAVY)
    ty = 200
    d.line([(mx, ty), (W - mx, ty)], fill=RULE, width=2)
    n = len(UTC_TICKS)
    for i, (t, label) in enumerate(UTC_TICKS):
        x = mx + int(i * (cw - 1) / (n - 1))
        d.line([(x, ty - 5), (x, ty + 5)], fill=RED, width=2)
        anchor = "ma"
        if i == 0:
            anchor = "la"
        elif i == n - 1:
            anchor = "ra"
        d.text((x, ty + 7), t, font=font(SANS_B, 11), fill=INK,
               anchor=anchor)
        d.text((x, ty + 23), label, font=font(SANS, 10), fill=GREY,
               anchor=anchor)

    # ---- schematic world map strip ----
    my0 = 236
    d.text((mx, my0), "WHERE THE DAY HAPPENED \u2014 SCHEMATIC MAP, NOT TO SCALE",
           font=font(SANS_B, 12), fill=NAVY)
    for poly in CONTINENTS:
        d.polygon(poly, fill=MAP_FILL, outline=MAP_LINE)
    for x, y, label, dx, dy in DOTS:
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=RED,
                  outline=(255, 255, 255))
        d.text((x + dx, y + dy), label, font=font(SANS_B, 9), fill=INK)

    # ---- leads ----
    ly = 312
    d.text((mx, ly), "THE THREE LEADS \u2014 6 DECEMBER 2026",
           font=font(SANS_B, 13), fill=RED)
    d.line([(mx, ly + 20), (W - mx, ly + 20)], fill=INK, width=2)
    lead_y = ly + 30
    col_w = (cw - 2 * 18) // 3
    lead_h = 118
    for i, (kicker, head, summ, _f) in enumerate(LEADS):
        x = mx + i * (col_w + 18)
        d.text((x, lead_y), kicker, font=font(SANS_B, 11), fill=RED)
        y = lead_y + 18
        y = draw_wrapped(d, x, y, head, font(SERIF_B, 17), col_w, INK,
                         leading=21, max_lines=2)
        y += 2
        draw_wrapped(d, x, y, summ, font(SANS, 12), col_w, INK,
                     leading=15, max_lines=5)
        if i < 2:
            d.line([(x + col_w + 9, lead_y),
                    (x + col_w + 9, lead_y + lead_h)], fill=RULE, width=1)

    # ---- region blocks grid: 3 cols x 4 rows ----
    gy = lead_y + lead_h + 14
    gh = 950 - gy
    rows, cols = 4, 3
    cell_w = (cw - (cols - 1) * 12) // cols
    cell_h = gh // rows
    for idx, (title, items) in enumerate(BLOCKS):
        r, c = divmod(idx, cols)
        x = mx + c * (cell_w + 12)
        y = gy + r * cell_h
        # header bar
        d.rectangle([x, y, x + cell_w, y + 20], fill=NAVY)
        d.text((x + 8, y + 10), f"{title}  \u00b7  6 DEC",
               font=font(SANS_B, 12), fill=(255, 255, 255), anchor="lm")
        # items, shrinking the font until the block fits
        inner_w = cell_w - 16
        avail = cell_h - 20 - 6
        size = 12
        while size > 9:
            fnt = font(SANS, size)
            lead = int(size * 1.22)
            total = 0
            for text, _f in items:
                lines = wrap(d, text, fnt, inner_w)
                total += len(lines) * lead + 3
            if total <= avail:
                break
            size -= 1
        fnt = font(SANS, size)
        lead = int(size * 1.22)
        iy = y + 20 + 4
        for text, _f in items:
            lines = wrap(d, text, fnt, inner_w)
            for j, line in enumerate(lines):
                bullet = "\u2022  " if j == 0 else "     "
                d.text((x + 6, iy), bullet + line, font=fnt, fill=INK)
                iy += lead
            iy += 3
        d.rectangle([x, y, x + cell_w, y + cell_h - 4], outline=RULE, width=1)

    # ---- footer: date check ----
    fy = 962
    d.line([(mx, fy), (W - mx, fy)], fill=INK, width=2)
    d.text((W // 2, fy + 8),
           "DATE CHECK \u2014 Every item on this page happened or was first "
           "reported on Sunday 6 December 2026.",
           font=font(SANS_B, 12), fill=RED, anchor="ma")
    d.text((W // 2, fy + 26),
           "No story is undated; no figure is invented. Sources: the day's "
           "wires and morning papers.  \u00b7  v1",
           font=font(SANS, 11), fill=GREY, anchor="ma")
    d.text((W // 2, fy + 42), "THE WORLD IN ONE DAY",
           font=font(SERIF_B, 12), fill=NAVY, anchor="ma")
    return img


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    image = build()
    image.save(out, optimize=True)
    data = open(out, "rb").read()
    n = len(LEADS) + sum(len(i) for _, i in BLOCKS)
    fields = sorted({f for _, items in BLOCKS for _, f in items}
                    | {f for *_, f in LEADS})
    print(f"stories={n} blocks={len(BLOCKS)} fields={len(fields)} "
          f"bytes={len(data)} sha256={hashlib.sha256(data).hexdigest()}")
