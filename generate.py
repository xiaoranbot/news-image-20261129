"""Render THE WORLD TODAY, the front page for Sunday 29 November 2026.

Draws a 1024x1024 newspaper front page with Pillow and DejaVu fonts:
masthead, UTC timeline, numbers bar, region bar, 3 leads with scenes,
10 illustrated stories, a world map with numbered pins, 23 briefs and a
DATE CHECK footer. 36 stories in all, every one first reported on
29 November 2026 (in some time zone).

Run:  python3 generate.py            (writes entry.png next to itself)
The program is deterministic: same input, same bytes.
"""

import math
import os
import random
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def F_SERIF_B(s):
    return font("DejaVuSerif-Bold.ttf", s)


def F_SERIF(s):
    return font("DejaVuSerif.ttf", s)


def F_SANS_B(s):
    return font("DejaVuSans-Bold.ttf", s)


def F_SANS(s):
    return font("DejaVuSans.ttf", s)


def F_MONO_B(s):
    return font("DejaVuSansMono-Bold.ttf", s)


def F_MONO(s):
    return font("DejaVuSansMono.ttf", s)


# ---------------------------------------------------------------- palette
def C(hexcode):
    n = int(hexcode, 16)
    return (n >> 16 & 255, n >> 8 & 255, n & 255)


PAPER = C("f6f1e5")
PAPER_DARK = C("ece4d0")
INK = C("191919")
NAVY = C("101840")
NAVY_SOFT = C("1c2a5e")
RED = C("a81e1e")
GOLD = C("b8860b")
GOLD_LT = C("e8b820")
GREY = C("6b675c")
LINE = C("b9b2a0")
SEA = C("b7d3e6")
LAND = C("e6dcc2")
LAND_LINE = C("9a8f74")
WHITE = C("ffffff")
BLACK = C("000000")

REGION_COLORS = {
    "Europe": C("1f4e9c"),
    "Middle East": C("0e7c7b"),
    "North America": C("a81e1e"),
    "Asia-Pacific": C("c85a17"),
    "Africa": C("2e7d32"),
    "Latin America": C("6a3fa0"),
    "Culture & Tech": C("8e2a6e"),
}

# ---------------------------------------------------------------- data
# Every story: number, region, headline, deck (2 lines max), source, scene.
LEADS = [
    dict(n=1, region="Europe",
         title="SPAIN VOTES TODAY \u2014 38.6M TO DECIDE SANCHEZ'S FATE",
         deck="Polls open across Spain in a general election that could keep "
              "Pedro Sanchez in power or hand victory to the People's Party.",
         why="Why it matters: the result sets Spain's course for years.",
         src="ANI", scene="spain"),
    dict(n=2, region="Asia-Pacific",
         title="TAIWAN: DPP GAINS SIX, KMT KEEPS TAIPEI",
         deck="The ruling DPP wins six more city and county leaderships in "
              "Saturday's local elections; the opposition KMT holds the capital.",
         why="Why it matters: a mid-term read on Taiwan's politics.",
         src="ANI", scene="taiwan"),
    dict(n=3, region="Europe",
         title="UK CONFIRMS DWP WAS A CYBER ATTACK",
         deck="Pension and benefits portals stay offline after Thursday's "
              "incident; the department says it was an attempt to gain "
              "unauthorised access.",
         why="Why it matters: millions of claimants locked out of services.",
         src="BBC / PA", scene="dwp"),
]

ILLUSTRATED = [
    dict(n=4, region="Middle East",
         title="NETANYAHU OFFERS EISENKOT FIRST TURN AS PM",
         deck="The prime minister says he would yield first in a unity "
              "government; the two men hold coalition talks today.",
         src="BBC", scene="israel"),
    dict(n=5, region="Middle East",
         title="IRAN: HORMUZ \u201cTO REMAIN CLOSED\u201d",
         deck="Army chief Hatami says the strait stays shut until Tehran's "
              "conditions are met.",
         src="ANI", scene="hormuz"),
    dict(n=6, region="Middle East",
         title="REPORT: IRAN USED STARLINK TO HIT US FORCES",
         deck="Tehran used Musk's satellite network to coordinate attacks on "
              "American forces, a report says.",
         src="THE HINDU", scene="starlink"),
    dict(n=7, region="North America",
         title="SNAP CUTS STRIP FOOD STAMPS FROM 2M CHILDREN",
         deck="Trump's cuts have taken food aid from two million children, "
              "the NYT reports.",
         src="NYT", scene="snap"),
    dict(n=8, region="North America",
         title="HACKERS GOT INTO US AIR FORCE CLOUD",
         deck="Intruders reached the service's cloud computing system; "
              "critical parts were not impacted, a report says.",
         src="THE HINDU", scene="cloud"),
    dict(n=9, region="Asia-Pacific",
         title="NZ ELECTION ENDS IN DEADLOCK",
         deck="No bloc wins a majority; an outsider becomes kingmaker in "
              "Wellington.",
         src="REPORTS", scene="nz"),
    dict(n=10, region="Asia-Pacific",
         title="WHO: MEASLES GAPS PUT SE ASIA AT RISK",
         deck="The region accounts for 47% of global cases despite the "
              "highest vaccination coverage.",
         src="WHO / ANI", scene="measles"),
    dict(n=11, region="Asia-Pacific",
         title="VICTORIA VOTES: GREENS EYE OPPOSITION",
         deck="Live results from Australia's Victorian election; the Greens "
              "leader calls the result \u2018historic\u2019.",
         src="REPORTS", scene="victoria"),
    dict(n=12, region="Middle East",
         title="TANKER ON FIRE IN HORMUZ AS YEMEN FIGHTING GOES ON",
         deck="Iran war live: a tanker burns in the strait while fighting "
              "continues in Yemen.",
         src="REPORTS", scene="tanker"),
    dict(n=13, region="Europe",
         title="UKRAINE'S LONG-RANGE STRIKES EXPAND",
         deck="Kyiv's deep strikes into Russia grow in scale and scope, "
              "drawing Trump administration criticism.",
         src="NYT", scene="ukraine"),
]

# One line each, kept short enough to fit a 325 px column at 10 pt.
BRIEFS = [
    (14, "Davis Cup: Alcaraz powers Spain into final, 2-0 over Britain (The Hindu)"),
    (15, "Kunar school blast kills 10, wounds 110 in Afghanistan (ANI)"),
    (16, "Spain election: why Sunday's vote matters to the world (NPR)"),
    (17, "Turkey flags BrahMos sale to Cyprus at UNSC (TOI)"),
    (18, "Raisina Tokyo Dialogue: MDB panel urges private capital (ANI)"),
    (19, "Akasa Air extends Jeddah, Riyadh flight suspensions (ANI)"),
    (20, "Chess: Sindarov holds draw in game 4 as Gukesh surprises (Chess)"),
    (21, "WWE WarGames 2026: full Survivor Series results (WWE)"),
    (22, "Men in Vienna rally against violence towards women (Reports)"),
    (23, "Boy rescued from borehole in Indonesia (Reports)"),
    (24, "Can the US regain influence in the Sahel? (Reports)"),
    (25, "Greek president visits Istanbul for patriarchate feast (Reuters)"),
    (26, "Princess Kate climbs mountains, fights cancer in film (Reuters)"),
    (27, "France marches largely peaceful as turnout drops sharply (Reports)"),
    (28, "Venezuela's capitulation to the US (NYT)"),
    (29, "Freed from notorious Syrian prison, still trapped by terror (NYT)"),
    (30, "New Zealand beats England in Nations Championship (Reports)"),
    (31, "Humphries knocked out of Players Championship by Clayton (Reports)"),
    (32, "Rangers go top of Scottish Premiership (Reports)"),
    (33, "Keanu Reeves and Alexandra Grant greet Marquez at Cheste (Reports)"),
    (34, "Leeds climb to sixth in Premier League (Reports)"),
    (35, "NY Senate leader Andrea Stewart-Cousins dies at 76 (Reports)"),
    (36, "China's premium puffer push meets consumer resistance (Reuters)"),
]

TIMELINE = [
    ("00:11", "DWP confirms cyber attack"),
    ("02:42", "Alcaraz to Davis Cup final"),
    ("05:25", "Starlink 'used by Iran'"),
    ("08:00", "Spain votes: polls open"),
    ("10:00", "Taiwan: DPP gains six"),
    ("12:00", "Netanyahu, Eisenkot talk"),
]

NUMBERS = [
    ("38.6m", "Spaniards eligible to vote"),
    ("6", "extra DPP wins in Taiwan"),
    ("10", "dead in Kunar school blast"),
    ("110", "wounded in Kunar blast"),
    ("47%", "SE Asia share of measles cases"),
    ("2m", "children off food stamps"),
]

REGIONS = [
    ("Europe", 8), ("Asia-Pacific", 10), ("Middle East", 5),
    ("North America", 3), ("Culture & Tech", 8), ("Africa", 1),
    ("Latin America", 1),
]

DATE_CHECK = (
    "DATE CHECK \u2014 LEFT OUT: LA M5.0 quake (Sat 28 Nov) \u00b7 COP31 collapse "
    "(Sun 22 Nov) \u00b7 Ecuador floods, 34 dead (reported Fri 27 Nov) \u00b7 Black "
    "Friday $13.1bn (Sat 28 Nov) \u00b7 World Liberty token -50% (Sat 28 Nov).  "
    "CARRIED: DWP attack (detected Thu 26 Nov) \u2014 first confirmed Sun 29 Nov.  "
    "NOT YET: Spain results \u00b7 Taiwan final counts."
)

# Map pins for stories 1-13: (number, lon, lat).
# London and Tehran are nudged a few degrees so neighbouring pins
# (Madrid, Hormuz) stay readable on the small locator map.
PINS = [
    (1, -3.7, 40.4), (2, 121.5, 25.0), (3, 4.0, 55.0), (4, 35.2, 31.8),
    (5, 56.3, 26.6), (6, 48.0, 37.0), (7, -77.0, 38.9), (8, -104.8, 38.8),
    (9, 174.8, -41.3), (10, 100.5, 13.75), (11, 144.96, -37.8),
    (12, 45.0, 12.8), (13, 30.5, 50.4),
]


# ---------------------------------------------------------------- helpers
def wrap(text, face, max_w):
    """Pack words into lines no wider than max_w, breaking between words."""
    out = []
    line = ""
    for word in text.split():
        nxt = word if not line else line + " " + word
        if face.getlength(nxt) <= max_w:
            line = nxt
        else:
            if line:
                out.append(line)
            line = word
    if line:
        out.append(line)
    return out


def text_block(d, x, y, lines, face, fill, leading=None):
    """Render each line beneath the last; return the y below the block."""
    step = int(face.size * 1.25) if leading is None else leading
    top = y
    for row in lines:
        d.text((x, top), row, font=face, fill=fill)
        top += step
    return top


def fit_text(d, x, y, text, face, max_w, fill):
    """Draw text, stepping the size down until it fits (never below 8)."""
    size = face.size
    cur = face
    while size > 8 and cur.getlength(text) > max_w:
        size = size - 1
        cur = font("DejaVuSans.ttf", size)
    d.text((x, y), text, font=cur, fill=fill)
    return size


def hline(d, left, right, yy, fill=INK, width=1):
    d.line([(left, yy), (right, yy)], fill=fill, width=width)


def vline(d, xx, top, bottom, fill=INK, width=1):
    d.line([(xx, top), (xx, bottom)], fill=fill, width=width)


def star(d, ox, oy, r, fill):
    """Five-pointed star with its centre at (ox, oy)."""
    corners = []
    for k in range(10):
        theta = -math.pi / 2 + k * math.pi / 5
        rad = r if k % 2 == 0 else r * 0.45
        corners.append((ox + rad * math.cos(theta), oy + rad * math.sin(theta)))
    d.polygon(corners, fill=fill)


def tag(d, x, y, text, fill):
    """Solid little source label; returns the x just past it."""
    face = F_SANS_B(9)
    wide = face.getlength(text)
    d.rectangle([x, y, x + wide + 10, y + 14], fill=fill)
    d.text((x + 5, y + 2), text, font=face, fill=WHITE)
    return x + wide + 10


def region_chip(d, x, y, region, num):
    """Rounded chip with the region number and name; returns the x past it."""
    col = REGION_COLORS[region]
    face = F_SANS_B(10)
    label = "%d %s" % (num, region.upper())
    wide = face.getlength(label)
    d.rounded_rectangle([x, y, x + wide + 14, y + 17], radius=8, fill=col)
    d.text((x + 7, y + 3), label, font=face, fill=WHITE)
    return x + wide + 14


# ---------------------------------------------------------------- scenes
# Each scene draws one story's picture inside the box (x, y, w, h).
# No scene is reused for two stories.

def scene_spain(d, x, y, w, h):
    # Spanish flag bands with a ballot box and a big tick.
    d.rectangle([x, y, x + w, y + h], fill=C("aa151b"))
    d.rectangle([x, y + h // 3, x + w, y + 2 * h // 3], fill=C("f1bf00"))
    bw = max(26, int(w * 0.30))
    bx0 = x + w // 2 - bw // 2
    by0 = y + int(h * 0.52)
    d.rectangle([bx0, by0, bx0 + bw, y + int(h * 0.94)], fill=C("e8e0cc"),
                outline=INK, width=2)
    slot_w = int(bw * 0.5)
    d.rectangle([x + w // 2 - slot_w // 2, by0 + 4,
                 x + w // 2 + slot_w // 2, by0 + 8], fill=INK)
    # Ballot paper sliding in, with a tick.
    px0 = x + w // 2 - int(bw * 0.22)
    d.rectangle([px0, y + int(h * 0.30), px0 + int(bw * 0.44),
                 by0 + 10], fill=WHITE, outline=INK)
    d.line([(px0 + 4, y + int(h * 0.40)), (px0 + 9, y + int(h * 0.46)),
            (px0 + 18, y + int(h * 0.32))], fill=RED, width=3)
    d.text((x + 8, y + 4), "38.6m VOTE", font=F_SANS_B(max(9, h // 8)),
           fill=WHITE)


def scene_taiwan(d, x, y, w, h):
    # Island silhouette on a teal sea, with a ballot box and rising bars.
    d.rectangle([x, y, x + w, y + h], fill=C("7fb3d5"))
    d.ellipse([x + int(w * 0.55), y + int(h * 0.08),
               x + int(w * 0.98), y + int(h * 0.42)], fill=C("ffe08a"))
    # Taiwan island shape (stylised).
    ix = x + int(w * 0.30)
    d.polygon([(ix, y + int(h * 0.78)), (ix + 10, y + int(h * 0.34)),
               (ix + 26, y + int(h * 0.18)), (ix + 40, y + int(h * 0.30)),
               (ix + 38, y + int(h * 0.62)), (ix + 22, y + int(h * 0.86))],
              fill=C("2e7d32"))
    # Rising result bars at the bottom left.
    bw = max(7, int(w * 0.09))
    for i, f in enumerate((0.18, 0.30, 0.44)):
        bh = int(h * f)
        bx = x + 10 + i * (bw + 5)
        d.rectangle([bx, y + int(h * 0.92) - bh, bx + bw, y + int(h * 0.92)],
                    fill=C("1f4e9c"))
    d.text((x + w - 52, y + 4), "DPP +6", font=F_SANS_B(max(9, h // 8)),
           fill=NAVY)


def scene_dwp(d, x, y, w, h):
    # Dark terminal screen with a padlock and a warning line.
    d.rectangle([x, y, x + w, y + h], fill=C("1a1a2e"))
    d.rectangle([x + 6, y + 6, x + w - 6, y + h - 6], outline=C("4a4a6a"))
    # Padlock.
    cx = x + w // 2
    ly = y + int(h * 0.30)
    d.rectangle([cx - 16, ly, cx + 16, ly + 24], fill=GOLD_LT)
    d.arc([cx - 11, ly - 14, cx + 11, ly + 4], 180, 360, fill=GOLD_LT,
          width=4)
    d.ellipse([cx - 3, ly + 8, cx + 3, ly + 14], fill=C("1a1a2e"))
    # Code lines.
    for i, ln in enumerate((0.62, 0.72, 0.82)):
        d.line([(x + 12, y + int(h * ln)), (x + w - 12 - i * 14,
                y + int(h * ln))], fill=C("7fa8d8"), width=2)
    d.text((x + 8, y + 4), "SYSTEMS OFFLINE", font=F_SANS_B(max(8, h // 9)),
           fill=C("ff6b6b"))


def scene_israel(d, x, y, w, h):
    # Two flags side by side, meeting in the middle: blue-white and a star.
    d.rectangle([x, y, x + w, y + h], fill=C("f6f1e5"))
    # Left flag: blue stripes.
    d.rectangle([x + 8, y + int(h * 0.14), x + w // 2 - 4, y + int(h * 0.30)],
                fill=C("1f4e9c"))
    d.rectangle([x + 8, y + int(h * 0.62), x + w // 2 - 4, y + int(h * 0.78)],
                fill=C("1f4e9c"))
    star(d, x + w // 4, y + int(h * 0.46), max(7, int(h * 0.16)), C("1f4e9c"))
    # Right flag: light blue field with a white star.
    d.rectangle([x + w // 2 + 4, y + int(h * 0.14), x + w - 8,
                 y + int(h * 0.78)], fill=C("7fb3d5"))
    star(d, x + int(w * 0.75), y + int(h * 0.46), max(7, int(h * 0.16)),
         WHITE)
    # Small olive branch under the two flags.
    d.line([(x + w // 2 - 18, y + int(h * 0.90)),
            (x + w // 2 + 18, y + int(h * 0.90))], fill=C("2e7d32"), width=3)
    d.ellipse([x + w // 2 - 4, y + int(h * 0.86), x + w // 2 + 4,
               y + int(h * 0.94)], fill=C("2e7d32"))


def scene_hormuz(d, x, y, w, h):
    # Narrow strait between two cliffs, a tanker held at the chokepoint.
    d.rectangle([x, y, x + w, y + h], fill=C("9fc6dd"))
    # Cliffs left and right.
    d.polygon([(x, y), (x + int(w * 0.26), y), (x + int(w * 0.18), y + h),
               (x, y + h)], fill=C("8a7f66"))
    d.polygon([(x + w, y), (x + int(w * 0.74), y), (x + int(w * 0.82), y + h),
               (x + w, y + h)], fill=C("8a7f66"))
    # Sea lane.
    d.rectangle([x + int(w * 0.26), y + int(h * 0.55), x + int(w * 0.74),
                 y + h], fill=C("2a6fc2"))
    # Tanker in the lane.
    top = y + int(h * 0.60)
    bot = y + int(h * 0.84)
    d.polygon([(x + int(w * 0.30), top), (x + int(w * 0.70), top),
               (x + int(w * 0.66), bot), (x + int(w * 0.34), bot)],
              fill=C("5a3b2e"))
    d.rectangle([x + int(w * 0.44), y + int(h * 0.44), x + int(w * 0.56),
                 top], fill=C("8a6d5a"))
    # Red barrier line across the lane.
    d.line([(x + int(w * 0.26), y + int(h * 0.50)),
            (x + int(w * 0.74), y + int(h * 0.50))], fill=RED, width=4)
    d.text((x + 8, y + 4), "STRAIT SHUT", font=F_SANS_B(max(9, h // 8)),
           fill=NAVY)


def scene_starlink(d, x, y, w, h):
    # Night sky, a satellite beaming down to a ground dish.
    d.rectangle([x, y, x + w, y + h], fill=C("0b1026"))
    rnd = random.Random(29)
    for _ in range(22):
        sx, sy = x + rnd.randint(2, w - 2), y + rnd.randint(2, max(3, h - 14))
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=WHITE)
    # Satellite.
    sx, sy = x + int(w * 0.68), y + int(h * 0.20)
    d.rectangle([sx - 8, sy - 5, sx + 8, sy + 5], fill=C("c8c8c8"))
    d.rectangle([sx - 26, sy - 3, sx - 8, sy + 3], fill=C("1f4e9c"))
    d.rectangle([sx + 8, sy - 3, sx + 26, sy + 3], fill=C("1f4e9c"))
    # Beam down to the dish.
    dx, dy = x + int(w * 0.30), y + int(h * 0.82)
    d.line([(sx, sy + 5), (dx, dy)], fill=GOLD_LT, width=2)
    d.line([(sx - 4, sy + 5), (dx - 8, dy)], fill=GOLD_LT, width=1)
    # Ground dish.
    d.pieslice([dx - 16, dy - 10, dx + 16, dy + 10], 180, 360,
               fill=C("8a8a8a"))
    d.line([(dx, dy), (dx, y + int(h * 0.96))], fill=C("8a8a8a"), width=3)
    d.text((x + 8, y + 4), "SAT LINK", font=F_SANS_B(max(8, h // 9)),
           fill=WHITE)


def scene_snap(d, x, y, w, h):
    # An empty plate on a table, with a red slash through a grocery bag.
    d.rectangle([x, y, x + w, y + h], fill=C("e8e0cc"))
    d.rectangle([x, y + int(h * 0.72), x + w, y + h], fill=C("b89a68"))
    # Plate, kept small so the caption stays clear of it.
    cx, cy = x + int(w * 0.38), y + int(h * 0.62)
    rx = max(12, int(w * 0.22))
    d.ellipse([cx - rx, cy - int(rx * 0.55), cx + rx, cy + int(rx * 0.55)],
              fill=WHITE, outline=C("8a7f66"), width=2)
    d.ellipse([cx - rx // 2, cy - int(rx * 0.28), cx + rx // 2,
               cy + int(rx * 0.28)], outline=C("b9b2a0"), width=1)
    # Grocery bag, crossed out, top right.
    gx, gy = x + int(w * 0.82), y + int(h * 0.20)
    d.polygon([(gx - 8, gy), (gx + 8, gy), (gx + 6, gy + 14),
               (gx - 6, gy + 14)], fill=C("2e7d32"))
    d.line([(gx - 10, gy - 2), (gx + 10, gy + 16)], fill=RED, width=3)
    d.line([(gx + 10, gy - 2), (gx - 10, gy + 16)], fill=RED, width=3)
    fnt = F_SANS_B(max(9, h // 8))
    d.rectangle([x + 4, y + 2, x + 8 + fnt.getlength("2m CHILDREN"),
                 y + 16], fill=C("e8e0cc"))
    d.text((x + 8, y + 4), "2m CHILDREN", font=fnt, fill=RED)


def scene_cloud(d, x, y, w, h):
    # Server racks under a cloud, one rack flashing red.
    d.rectangle([x, y, x + w, y + h], fill=C("dfe9f2"))
    # Cloud.
    d.ellipse([x + int(w * 0.18), y + int(h * 0.06), x + int(w * 0.52),
               y + int(h * 0.34)], fill=WHITE)
    d.ellipse([x + int(w * 0.40), y + int(h * 0.02), x + int(w * 0.78),
               y + int(h * 0.34)], fill=WHITE)
    d.rectangle([x + int(w * 0.18), y + int(h * 0.20), x + int(w * 0.78),
                 y + int(h * 0.36)], fill=WHITE)
    # Three server racks.
    rw = max(12, int(w * 0.20))
    for i in range(3):
        rx = x + 10 + i * (rw + 8)
        d.rectangle([rx, y + int(h * 0.44), rx + rw, y + int(h * 0.92)],
                    fill=C("3a3f4a"), outline=C("22252c"))
        for row in range(4):
            yy = y + int(h * 0.48) + row * max(5, int(h * 0.10))
            col = RED if (i == 2 and row == 1) else C("7fd08a")
            d.rectangle([rx + 3, yy, rx + rw - 3, yy + 3], fill=col)
    d.text((x + 8, y + 2), "BREACH",
           font=F_SANS_B(max(9, h // 7)), fill=RED)


def scene_nz(d, x, y, w, h):
    # Beehive tower split down the middle: two halves, no majority.
    d.rectangle([x, y, x + w, y + h], fill=C("b7d3e6"))
    bx = x + w // 2
    base = y + int(h * 0.82)
    tier_h = max(4, int(h * 0.13))
    for i, wf in enumerate((0.17, 0.20, 0.23, 0.26)):
        wd = int(w * wf)
        yy = base - i * tier_h
        left = C("a81e1e") if i % 2 == 0 else C("1f4e9c")
        right = C("1f4e9c") if i % 2 == 0 else C("a81e1e")
        d.rectangle([bx - wd // 2, yy - tier_h + 2, bx, yy + 2], fill=left,
                    outline=C("8a7f66"))
        d.rectangle([bx, yy - tier_h + 2, bx + wd // 2, yy + 2], fill=right,
                    outline=C("8a7f66"))
    d.rectangle([x + 8, base, x + w - 8, y + int(h * 0.92)],
                fill=C("2e7d32"))
    # A small crown piece hovering above, undecided.
    d.polygon([(bx - 10, y + int(h * 0.10)), (bx, y + int(h * 0.02)),
               (bx + 10, y + int(h * 0.10))], fill=GOLD_LT)
    d.text((x + 8, y + 4), "DEADLOCK", font=F_SANS_B(max(8, h // 9)),
           fill=NAVY)


def scene_measles(d, x, y, w, h):
    # Big syringe over a dotted virus field, with a 47% gauge.
    d.rectangle([x, y, x + w, y + h], fill=C("f2e8d8"))
    rnd = random.Random(47)
    for _ in range(14):
        vx, vy = x + rnd.randint(6, w - 6), y + rnd.randint(6, max(7, h - 8))
        r = rnd.randint(3, 6)
        d.ellipse([vx - r, vy - r, vx + r, vy + r], fill=C("c85a17"))
    # Syringe diagonal.
    d.line([(x + int(w * 0.20), y + int(h * 0.78)),
            (x + int(w * 0.62), y + int(h * 0.30))], fill=C("9a9a9a"),
           width=5)
    d.rectangle([x + int(w * 0.60), y + int(h * 0.22),
                 x + int(w * 0.76), y + int(h * 0.38)], fill=C("2a6fc2"))
    d.line([(x + int(w * 0.76), y + int(h * 0.22)),
            (x + int(w * 0.88), y + int(h * 0.10))], fill=C("666666"),
           width=2)
    # Gauge bar.
    gy = y + int(h * 0.86)
    d.rectangle([x + 8, gy, x + w - 8, gy + 6], fill=C("d8d0c0"))
    d.rectangle([x + 8, gy, x + int((w - 16) * 0.47), gy + 6], fill=RED)
    fnt = F_SANS_B(max(8, h // 9))
    d.rectangle([x + 4, y + 2, x + 8 + fnt.getlength("47% OF CASES"),
                 y + 16], fill=C("f2e8d8"))
    d.text((x + 8, y + 4), "47% OF CASES", font=fnt, fill=RED)


def scene_victoria(d, x, y, w, h):
    # Green rising bars over a ballot box, Melbourne skyline behind.
    d.rectangle([x, y, x + w, y + h], fill=C("dcead9"))
    base = y + int(h * 0.80)
    d.rectangle([x, base, x + w, y + h], fill=C("2e7d32"))
    # Skyline.
    for bx, bh in [(0.04, 0.20), (0.14, 0.30), (0.24, 0.16), (0.80, 0.24),
                   (0.90, 0.18)]:
        d.rectangle([x + int(w * bx), base - int(h * bh),
                     x + int(w * bx) + max(8, w // 14), base],
                    fill=C("4a6a4a"))
    # Rising green bars.
    bw = max(8, int(w * 0.12))
    for i, f in enumerate((0.22, 0.38, 0.58)):
        bh = int(h * f)
        bx = x + 10 + i * (bw + 6)
        d.rectangle([bx, y + int(h * 0.88) - bh, bx + bw, y + int(h * 0.88)],
                    fill=C("2e7d32"))
    star(d, x + int(w * 0.85), y + int(h * 0.16), 6, GOLD_LT)
    d.text((x + 8, y + 4), "GREENS SURGE", font=F_SANS_B(max(8, h // 9)),
           fill=C("1e4d1e"))


def scene_tanker(d, x, y, w, h):
    # A tanker burning at sea at dusk, smoke column rising.
    for i in range(h):
        t = i / max(h - 1, 1)
        r = int(60 + 120 * t)
        g = int(40 + 60 * t)
        b = int(60 + 40 * t)
        d.line([(x, y + i), (x + w, y + i)], fill=(r, g, b))
    # Sea.
    d.rectangle([x, y + int(h * 0.68), x + w, y + h], fill=C("1c2a5e"))
    # Smoke column.
    sx = x + int(w * 0.62)
    for i, r in enumerate((6, 9, 12, 15)):
        d.ellipse([sx - r, y + int(h * 0.10) + i * 8,
                   sx + r, y + int(h * 0.10) + i * 8 + 2 * r],
                  fill=C("3a3a3a"))
    # Burning tanker.
    top = y + int(h * 0.52)
    bot = y + int(h * 0.80)
    d.polygon([(x + 12, top), (x + w - 14, top), (x + w - 26, bot),
               (x + 24, bot)], fill=C("5a3b2e"))
    # Flames.
    for fx, fh in [(0.30, 16), (0.45, 24), (0.60, 18)]:
        fxx = x + int(w * fx)
        d.polygon([(fxx - 8, top), (fxx, top - fh), (fxx + 8, top)],
                  fill=C("ff8c1a"))
    d.text((x + 8, y + 4), "ON FIRE", font=F_SANS_B(max(9, h // 8)),
           fill=C("ff8c1a"))


def scene_ukraine(d, x, y, w, h):
    # Night map: a drone arrow flying deep into a dark field.
    d.rectangle([x, y, x + w, y + h // 2], fill=C("2a6fc2"))
    d.rectangle([x, y + h // 2, x + w, y + h], fill=C("f2c200"))
    # Dark target zone on the right.
    d.rectangle([x + int(w * 0.62), y + int(h * 0.10), x + w - 6,
                 y + int(h * 0.90)], fill=C("3a3f4a"))
    # Drone arrow from left to right.
    ax0, ay = x + int(w * 0.10), y + int(h * 0.46)
    ax1 = x + int(w * 0.72)
    d.line([(ax0, ay), (ax1, ay)], fill=INK, width=3)
    d.polygon([(ax1, ay), (ax1 - 12, ay - 7), (ax1 - 12, ay + 7)],
              fill=INK)
    # Drone body.
    d.ellipse([ax0 - 8, ay - 5, ax0 + 8, ay + 5], fill=INK)
    # Impact star.
    star(d, x + int(w * 0.80), y + int(h * 0.46), 8, C("ff8c1a"))
    d.text((x + 8, y + h - max(11, int(h * 0.18))), "DEEP STRIKES",
           font=F_SANS_B(max(8, h // 9)), fill=NAVY)


SCENES = {
    "spain": scene_spain, "taiwan": scene_taiwan, "dwp": scene_dwp,
    "israel": scene_israel, "hormuz": scene_hormuz,
    "starlink": scene_starlink, "snap": scene_snap, "cloud": scene_cloud,
    "nz": scene_nz, "measles": scene_measles, "victoria": scene_victoria,
    "tanker": scene_tanker, "ukraine": scene_ukraine,
}


# ---------------------------------------------------------------- world map
# Simplified continent outlines as (lon, lat) points, equirectangular.
CONTINENTS = [
    [(-168, 66), (-150, 70), (-130, 71), (-110, 72), (-95, 80), (-85, 79),
     (-75, 73), (-65, 62), (-55, 52), (-60, 46), (-70, 42), (-75, 35),
     (-81, 25), (-90, 21), (-97, 16), (-92, 14), (-83, 9), (-80, 8),
     (-85, 12), (-90, 14), (-97, 16), (-105, 20), (-112, 24), (-120, 32),
     (-124, 40), (-125, 49), (-135, 58), (-150, 60), (-165, 60)],
    [(-58, 64), (-45, 60), (-32, 68), (-25, 74), (-35, 78), (-55, 80),
     (-65, 76)],
    [(-80, 10), (-75, 5), (-68, 2), (-60, 0), (-52, -4), (-44, -8),
     (-35, -10), (-38, -18), (-42, -26), (-48, -30), (-56, -36),
     (-64, -42), (-68, -50), (-70, -54), (-74, -44), (-73, -34),
     (-72, -22), (-78, -12), (-80, -4)],
    [(-18, 15), (-16, 22), (-10, 30), (-5, 35), (2, 37), (10, 37),
     (18, 33), (25, 32), (32, 31), (35, 28), (38, 20), (43, 12),
     (51, 11), (48, 4), (42, -2), (40, -10), (36, -18), (32, -26),
     (28, -33), (20, -35), (16, -28), (13, -18), (12, -8), (9, 4),
     (4, 6), (-4, 5), (-10, 6), (-16, 10)],
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (2, 51), (6, 53),
     (8, 57), (12, 56), (18, 56), (21, 55), (24, 58), (28, 60),
     (30, 62), (34, 66), (40, 68), (44, 68), (48, 66), (44, 60),
     (40, 56), (38, 52), (36, 48), (32, 46), (28, 44), (24, 40),
     (22, 38), (18, 40), (14, 42), (10, 44), (6, 43), (0, 40),
     (-4, 37)],
    [(30, 62), (40, 68), (55, 69), (70, 72), (90, 75), (110, 74),
     (130, 72), (150, 70), (170, 67), (178, 65), (170, 60), (162, 56),
     (150, 59), (142, 50), (138, 44), (130, 42), (127, 38), (122, 32),
     (118, 26), (110, 20), (106, 10), (100, 8), (97, 12), (92, 18),
     (88, 22), (82, 16), (78, 8), (74, 12), (70, 20), (64, 25),
     (58, 26), (54, 28), (50, 30), (46, 30), (42, 28), (38, 32),
     (35, 36), (30, 36)],
    [(113, -22), (114, -30), (118, -34), (126, -32), (132, -32),
     (138, -35), (144, -38), (150, -37), (153, -28), (150, -22),
     (146, -19), (142, -11), (136, -12), (130, -13), (124, -14),
     (118, -20)],
    [(128, 31), (130, 33), (132, 34), (136, 35), (139, 37), (141, 40),
     (142, 44), (140, 42), (136, 38), (132, 35), (130, 32)],
]


def draw_map(d, x, y, w, h):
    """Stylised world map with numbered pins for stories 1-13."""
    d.rectangle([x, y, x + w, y + h], fill=SEA)
    # Graticule.
    for gx in range(x, x + w + 1, w // 12):
        d.line([(gx, y), (gx, y + h)], fill=C("9dbfd6"), width=1)
    for gy in range(y, y + h + 1, h // 4):
        d.line([(x, gy), (x + w, gy)], fill=C("9dbfd6"), width=1)

    def proj(lon, lat):
        px = x + (lon + 180.0) / 360.0 * w
        py = y + (90.0 - lat) / 180.0 * h
        return (px, py)

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_LINE)
    # Equator.
    ey = y + h // 2
    d.line([(x, ey), (x + w, ey)], fill=C("8fb0c8"), width=1)
    # Pins.
    fnt = F_SANS_B(8)
    for num, lon, lat in PINS:
        px, py = proj(lon, lat)
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED,
                  outline=WHITE, width=1)
        tw = fnt.getlength(str(num))
        d.text((px - tw / 2, py - 5), str(num), font=fnt, fill=WHITE)


# ---------------------------------------------------------------- layout
def draw_masthead(d):
    d.rectangle([0, 0, W, 80], fill=NAVY)
    d.text((16, 6), "THE WORLD TODAY", font=F_SERIF_B(44), fill=WHITE)
    d.text((W - 16 - F_SANS_B(13).getlength("SUNDAY EDITION"),
            16), "SUNDAY EDITION", font=F_SANS_B(13), fill=GOLD_LT)
    sub = ("SUNDAY 29 NOVEMBER 2026  \u00b7  36 STORIES  \u00b7  7 REGIONS  "
           "\u00b7  ALL FIRST REPORTED TODAY")
    d.text((16, 56), sub, font=F_SANS_B(13), fill=C("c8d2ea"))
    hline(d, 0, W, 80, fill=GOLD, width=3)


def draw_timeline(d):
    y = 88
    d.text((16, y), "THE DAY IN UTC", font=F_SANS_B(12), fill=NAVY)
    d.text((W - 16 - F_SANS(11).getlength("times as reported"),
            y + 1), "times as reported", font=F_SANS(11), fill=GREY)
    y0 = y + 34
    hline(d, 30, W - 30, y0, fill=LINE, width=2)
    n = len(TIMELINE)
    for i, (t, label) in enumerate(TIMELINE):
        cx = 90 + i * (W - 180) // (n - 1)
        d.ellipse([cx - 5, y0 - 5, cx + 5, y0 + 5], fill=RED,
                  outline=WHITE, width=1)
        fnt = F_MONO_B(11)
        tw = fnt.getlength(t)
        d.text((cx - tw / 2, y0 - 16), t, font=fnt, fill=NAVY)
        fnt2 = F_SANS(10)
        lines = wrap(label, fnt2, 150)
        lx = max(16, min(cx - 75, W - 16 - 150))
        text_block(d, lx, y0 + 8, lines[:1], fnt2, INK, leading=12)
    return y0 + 22


def draw_numbers(d, y):
    d.text((16, y), "THE DAY IN NUMBERS", font=F_SANS_B(12), fill=NAVY)
    y += 18
    cell_w = (W - 32) // 6
    for i, (num, label) in enumerate(NUMBERS):
        x = 16 + i * cell_w
        d.rectangle([x + 2, y, x + cell_w - 2, y + 40], fill=PAPER_DARK)
        d.text((x + 8, y + 3), num, font=F_SANS_B(17),
               fill=RED if i % 2 == 0 else NAVY)
        fit_text(d, x + 8, y + 24, label, F_SANS(10), cell_w - 16, INK)
    return y + 40


def draw_regions(d, y):
    x = 16
    for name, count in REGIONS:
        x = region_chip(d, x, y, name, count) + 8
    return y + 17


def draw_leads(d, y):
    col_w, gap = 320, 16
    bottom = y
    for i, s in enumerate(LEADS):
        x = 16 + i * (col_w + gap)
        col = REGION_COLORS[s["region"]]
        d.rectangle([x, y, x + col_w, y + 3], fill=col)
        SCENES[s["scene"]](d, x, y + 8, col_w, 96)
        yy = y + 110
        # Number + region tag row.
        tag(d, x, yy, "LEAD %d" % s["n"], col)
        d.text((x + 52, yy + 2), s["region"].upper(), font=F_SANS_B(9),
               fill=GREY)
        yy += 18
        lines = wrap(s["title"], F_SERIF_B(19), col_w)
        yy = text_block(d, x, yy, lines[:3], F_SERIF_B(19), INK, leading=22)
        yy += 4
        lines = wrap(s["deck"], F_SANS(12), col_w)
        yy = text_block(d, x, yy, lines[:3], F_SANS(12), INK, leading=15)
        yy += 3
        lines = wrap(s["why"], F_SERIF(11), col_w)
        yy = text_block(d, x, yy, lines[:2], F_SERIF(11), NAVY, leading=14)
        d.text((x, yy + 2), "SOURCE: " + s["src"], font=F_SANS_B(9),
               fill=GREY)
        bottom = max(bottom, yy + 14)
    return bottom


def draw_grid(d, y):
    d.text((16, y), "THE DAY IN TEN MORE PICTURES",
           font=F_SANS_B(12), fill=NAVY)
    y += 18
    cell_w, cell_h, gap = 194, 84, 4
    for i, s in enumerate(ILLUSTRATED):
        row, col = divmod(i, 5)
        x = 16 + col * (cell_w + gap)
        yy = y + row * (cell_h + gap)
        colr = REGION_COLORS[s["region"]]
        d.rectangle([x, yy, x + cell_w, yy + 2], fill=colr)
        SCENES[s["scene"]](d, x, yy + 4, cell_w, 40)
        ty = yy + 48
        d.text((x, ty), "%d. " % s["n"], font=F_SANS_B(11), fill=RED)
        lines = wrap(s["title"], F_SANS_B(11), cell_w - 22)
        text_block(d, x + 20, ty, lines[:2], F_SANS_B(11), INK, leading=13)
        d.text((x, yy + cell_h - 11), s["src"], font=F_SANS(9), fill=GREY)
    return y + 2 * cell_h + gap


def draw_map_section(d, y):
    d.text((16, y), "STORY LOCATOR \u2014 THE WORLD AT A GLANCE",
           font=F_SANS_B(12), fill=NAVY)
    y += 18
    map_w, map_h = 640, 110
    draw_map(d, 16, y, map_w, map_h)
    # Right column: how to read + how sure (kept inside the map height).
    x = 16 + map_w + 16
    w = W - 16 - x
    d.text((x, y), "HOW TO READ", font=F_SANS_B(11), fill=NAVY)
    tips = ["1  Read the three leads, then the ten pictures.",
            "2  Pins on the map match the story numbers.",
            "3  Briefs 14\u201336 complete the day."]
    yy = text_block(d, x, y + 16, tips, F_SANS(10), INK, leading=13)
    yy += 4
    d.text((x, yy), "HOW SURE", font=F_SANS_B(11), fill=NAVY)
    yy += 16
    legend = [(("CONFIRMED", "2+ outlets"), ("OFFICIAL", "official record")),
              (("REPORTED", "one outlet"), ("CLAIM", "one side's claim"))]
    for left, right in legend:
        for xx, off, (name, meaning) in ((x, 70, left), (x + 160, 64, right)):
            d.text((xx, yy), name, font=F_SANS_B(10), fill=RED)
            d.text((xx + off, yy), meaning, font=F_SANS(10), fill=INK)
        yy += 13
    return y + map_h


def draw_briefs(d, y):
    d.text((16, y), "ALSO ON SUNDAY \u2014 BRIEFS 14\u201336",
           font=F_SANS_B(12), fill=NAVY)
    y += 20
    col_w = (W - 32) // 3
    for i, (num, text) in enumerate(BRIEFS):
        col, row = divmod(i, 8)
        x = 16 + col * col_w
        yy = y + row * 13
        d.text((x, yy), "%d." % num, font=F_SANS_B(10), fill=RED)
        fit_text(d, x + 24, yy, text, F_SANS(10), col_w - 28, INK)
    return y + 8 * 13


def draw_footer(d, y):
    hline(d, 16, W - 16, y, fill=LINE, width=1)
    lines = wrap(DATE_CHECK, F_SANS(10), W - 32)
    text_block(d, 16, y + 6, lines, F_SANS(10), INK, leading=13)
    d.text((16, H - 14), "THE WORLD TODAY \u00b7 SUNDAY 29 NOVEMBER 2026 \u00b7 "
           "SOURCES: ANI, BBC, NYT, WHO, REUTERS AND OFFICIAL RECORDS",
           font=F_SANS(8), fill=GREY)


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    y = draw_timeline(d)
    y = draw_numbers(d, y + 6)
    y = draw_regions(d, y + 6)
    y = draw_leads(d, y + 8)
    y = draw_grid(d, y + 6)
    y = draw_map_section(d, y + 6)
    y = draw_briefs(d, y + 6)
    draw_footer(d, y + 4)
    return img


def main():
    img = render()
    out = os.path.join(HERE, "entry.png")
    img.save(out, format="PNG")
    os.chmod(out, 0o644)
    size = os.path.getsize(out)
    print("wrote", out, size, "bytes", img.size)
    assert size <= 1048576, "entry.png over 1 MiB"
    assert img.size[0] <= 1024 and img.size[1] <= 1024, "too large"
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
