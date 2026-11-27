#!/usr/bin/env python3
"""Draw the 27 November 2026 front page for news-image-20261127.

A single-page newspaper built from scratch with Pillow: a masthead, one
lead story, a six-card grid and an "also on the day" strip.  Every story is
kept as plain data (kicker, headline, deck, pictogram kind) and one shared
card painter lays them out, so adding or fixing a story never means
re-drawing the page by hand.

Run from the entry directory:  python3 render.py
Writes entry.png (1024x1024) next to this file.  Deterministic: no clock,
no randomness, no network, fixed fonts, so repeated runs are identical.
"""

from __future__ import annotations

import math
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- page setup

PAGE = 1024
MARGIN = 28
GUTTER = 14

PAPER = (250, 244, 232)      # warm newsprint
CARD = (255, 253, 247)       # card paper
INK = (24, 26, 30)           # body text
FAINT = (90, 88, 82)         # secondary text
NAVY = (18, 52, 86)          # masthead + lead art
RED = (178, 34, 34)          # rules, kickers, accents
GOLD = (201, 148, 42)        # small highlights
TEAL = (32, 110, 110)        # chart / sea
SLATE = (52, 68, 92)         # pictogram darks
LINE = (196, 186, 170)       # hairlines and card borders

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def face(name: str, size: int) -> ImageFont.FreeTypeFont:
    """Load a DejaVu face; fall back to Pillow's built-in bitmap font."""
    try:
        return ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    except OSError:
        return ImageFont.load_default()


SERIF_BIG = face("DejaVuSerif-Bold.ttf", 74)
SERIF = face("DejaVuSerif-Bold.ttf", 40)
SANS_BIG = face("DejaVuSans-Bold.ttf", 30)
SANS_HEAD = face("DejaVuSans-Bold.ttf", 27)
SANS = face("DejaVuSans-Bold.ttf", 20)
SANS_SM = face("DejaVuSans-Bold.ttf", 17)
BODY = face("DejaVuSans.ttf", 19)
BODY_SM = face("DejaVuSans.ttf", 16)
STRIP = face("DejaVuSans.ttf", 16)
DRONE_LBL = face("DejaVuSans-Bold.ttf", 26)


def wrap(draw: ImageDraw.ImageDraw, text: str, font, width: int,
         limit: int = 4) -> list[str]:
    """Greedy word wrap measured with the real font; at most `limit` lines."""
    words, lines, current = text.split(), [], ""
    for word in words:
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=font) <= width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines[:limit]


def para(draw: ImageDraw.ImageDraw, x: int, y: int, text: str, font,
         width: int, colour=INK, gap: int = 5, limit: int = 4) -> int:
    """Draw a wrapped paragraph; return the y just below its last line."""
    for line in wrap(draw, text, font, width, limit):
        draw.text((x, y), line, font=font, fill=colour)
        y += font.size + gap
    return y


def kicker(draw: ImageDraw.ImageDraw, x: int, y: int, text: str,
           colour: tuple) -> int:
    """Small coloured section label; returns the y below it."""
    draw.text((x, y), text.upper(), font=SANS_SM, fill=colour)
    return y + SANS_SM.size + 6


# ---------------------------------------------------------------- pictograms
# Each one draws a flat, simple emblem in a box of about 120x110 px.
# They are deliberately schematic: a newspaper pictogram, not a photo.

def pic_drone(d: ImageDraw.ImageDraw, x: int, y: int) -> None:
    d.rectangle([x, y, x + 250, y + 150], fill=NAVY)
    d.text((x + 16, y + 10), "DRONE", font=DRONE_LBL, fill=(255, 255, 255))
    d.text((x + 16, y + 42), "STRIKE", font=DRONE_LBL, fill=GOLD)
    # Drone body sits clear of the label, in the right-hand half.
    cx, cy = x + 185, y + 82
    for ox, oy in ((-40, -12), (40, -12), (-40, 24), (40, 24)):
        d.ellipse([cx + ox - 24, cy + oy - 10, cx + ox + 24, cy + oy + 10],
                  outline=(255, 255, 255), width=3)
        d.line([cx, cy, cx + ox, cy + oy], fill=(255, 255, 255), width=3)
    d.ellipse([cx - 24, cy - 14, cx + 24, cy + 14], fill=(255, 255, 255))
    d.ellipse([cx - 7, cy - 4, cx + 7, cy + 4], fill=RED)
    # blast star below the drone
    bx, by = x + 118, y + 122
    for ang in range(0, 360, 30):
        r = 26 if ang % 60 == 0 else 13
        ex = bx + r * math.cos(math.radians(ang))
        ey = by + r * math.sin(math.radians(ang))
        d.line([bx, by, ex, ey], fill=GOLD, width=5)
    d.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=GOLD)


def pic_mosque(d: ImageDraw.ImageDraw, x: int, y: int) -> None:
    bx, by = x + 10, y + 66
    d.rectangle([bx, by, bx + 56, by + 34], fill=NAVY)
    d.pieslice([bx, by - 30, bx + 56, by + 8], 180, 360, fill=NAVY)
    d.ellipse([bx + 23, by - 40, bx + 33, by - 30], fill=GOLD)
    d.rectangle([bx + 68, by - 44, bx + 80, by + 34], fill=SLATE)
    d.polygon([(bx + 66, by - 44), (bx + 82, by - 44), (bx + 74, by - 58)],
              fill=NAVY)
    d.rectangle([bx - 6, by + 34, bx + 86, by + 42], fill=GOLD)


def pic_storm(d: ImageDraw.ImageDraw, x: int, y: int) -> None:
    d.ellipse([x + 6, y + 8, x + 66, y + 58], fill=SLATE)
    d.ellipse([x + 44, y - 6, x + 114, y + 58], fill=SLATE)
    d.rectangle([x + 6, y + 34, x + 114, y + 58], fill=SLATE)
    for rx in (x + 18, x + 48, x + 78):
        d.line([rx, y + 66, rx, y + 80], fill=TEAL, width=4)
    # lightning bolt (kept short so it stays inside the card)
    d.polygon([(x + 66, y + 56), (x + 46, y + 92), (x + 62, y + 92),
               (x + 52, y + 110), (x + 78, y + 74), (x + 62, y + 74)],
              fill=GOLD)


def pic_chart(d: ImageDraw.ImageDraw, x: int, y: int) -> None:
    bars = [(0, 62), (28, 46), (56, 30)]
    for ox, hgt in bars:
        d.rectangle([x + ox, y + 86 - hgt, x + ox + 20, y + 86], fill=TEAL)
    d.line([x - 4, y + 90, x + 86, y + 90], fill=INK, width=3)
    d.line([x + 4, y + 18, x + 40, y + 40, x + 76, y + 66], fill=RED, width=4)
    d.polygon([(x + 76, y + 66), (x + 92, y + 58), (x + 86, y + 76)],
              fill=RED)


def pic_scales(d: ImageDraw.ImageDraw, x: int, y: int) -> None:
    d.line([x + 55, y + 12, x + 55, y + 96], fill=INK, width=4)
    d.line([x + 10, y + 24, x + 100, y + 24], fill=INK, width=4)
    d.ellipse([x + 50, y + 2, x + 60, y + 12], fill=RED)
    for side in (0, 1):
        cx = x + 14 + side * 82
        d.line([cx, y + 24, cx, y + 52], fill=INK, width=3)
        d.polygon([(cx - 20, y + 52), (cx + 20, y + 52), (cx, y + 70)],
                  fill=GOLD)
    d.rectangle([x + 40, y + 96, x + 70, y + 104], fill=INK)


def pic_tanker(d: ImageDraw.ImageDraw, x: int, y: int) -> None:
    d.polygon([(x + 6, y + 52), (x + 104, y + 52), (x + 88, y + 82),
               (x + 22, y + 82)], fill=NAVY)
    d.rectangle([x + 62, y + 26, x + 80, y + 52], fill=SLATE)
    d.ellipse([x + 72, y + 8, x + 90, y + 26], fill=FAINT)
    d.ellipse([x + 82, y + 2, x + 98, y + 18], fill=FAINT)
    for wy in (y + 92, y + 100):
        d.line([x + 6, wy, x + 104, wy], fill=TEAL, width=3)


def pic_chess(d: ImageDraw.ImageDraw, x: int, y: int) -> None:
    d.rectangle([x, y, x + 34, y + 34], fill=NAVY)
    d.rectangle([x + 34, y + 34, x + 68, y + 68], fill=NAVY)
    d.ellipse([x + 78, y + 6, x + 112, y + 40], fill=INK)
    d.polygon([(x + 72, y + 58), (x + 118, y + 58), (x + 108, y + 96),
               (x + 82, y + 96)], fill=INK)


PICTOGRAMS = {
    "drone": pic_drone,
    "mosque": pic_mosque,
    "storm": pic_storm,
    "chart": pic_chart,
    "scales": pic_scales,
    "tanker": pic_tanker,
    "chess": pic_chess,
}

# ---------------------------------------------------------------- the stories
# All of these happened, or were first reported, on 27 November 2026.
# Stories that broke on 26 November (Kim Jong Un's nuclear order, the Bank
# of Korea hike, the Saudi refinery attack, the Macy's centenary) are kept
# off the page entirely; the parade appears only as its 27 Nov postponement.

LEAD = {
    "kicker": "Kuwait · Middle East",
    "headline": "Iranian drone strike in Kuwait kills two Italians",
    "deck": "Kuwait says an Iranian drone killed two Italian workers; "
            "Iran denies responsibility for the strike.",
    "pic": "drone",
}

GRID = [
    {"kicker": "Gaza", "colour": RED,
     "headline": "Hamas weighs reply after Israel kills 10 in Gaza",
     "deck": "Hamas considers its response after Israeli strikes kill "
             "10 in Gaza.",
     "pic": "mosque"},
    {"kicker": "United States", "colour": NAVY,
     "headline": "Storms snarl Thanksgiving travel",
     "deck": "Storms cut power to 800,000, force cancellations; NYC "
             "delays parade.",
     "pic": "storm"},
    {"kicker": "Britain", "colour": TEAL,
     "headline": "UK net migration falls to lowest since 1997",
     "deck": "Net migration falls to its lowest since 1997, excluding "
             "the pandemic years.",
     "pic": "chart"},
    {"kicker": "France", "colour": GOLD,
     "headline": "Depardieu to stand trial over alleged rape",
     "deck": "Court orders Gérard Depardieu to stand trial over an "
             "alleged rape in 2018.",
     "pic": "scales"},
    {"kicker": "Spain", "colour": NAVY,
     "headline": "Tanker capsizes off Ibiza, one dead",
     "deck": "A diesel tanker carrying up to 7,000 tonnes capsizes off "
             "Ibiza; one dead.",
     "pic": "tanker"},
    {"kicker": "Chess", "colour": TEAL,
     "headline": "Gukesh, Sindarov draw marathon Game 3",
     "deck": "Gukesh, Sindarov draw marathon Game 3 of the title match.",
     "pic": "chess"},
]

ALSO = [
    "Black Friday shoppers brace as inflation bites",
    "Trump seeks 'fake' GDP probe as growth revised to 4.3%",
    "Musk: every US child to get two SpaceX shares",
    "Bangkok refinery blast injures nine",
    "New Zealand's final election count due today",
]

# ---------------------------------------------------------------- layout

LEAD_H = 172
CARD_H = 176
VGAP = 10
CARD_W = (PAGE - 2 * MARGIN - GUTTER) // 2


def draw_masthead(d: ImageDraw.ImageDraw) -> None:
    title = "THE WORLD TODAY"
    tw = d.textlength(title, font=SERIF_BIG)
    d.text(((PAGE - tw) / 2, 14), title, font=SERIF_BIG, fill=NAVY)
    d.line([MARGIN, 100, PAGE - MARGIN, 100], fill=RED, width=4)
    date = "FRIDAY 27 NOVEMBER 2026"
    dw = d.textlength(date, font=SANS_BIG)
    d.text(((PAGE - dw) / 2, 112), date, font=SANS_BIG, fill=RED)
    tag = "One day's world news, in one page"
    gw = d.textlength(tag, font=BODY)
    d.text(((PAGE - gw) / 2, 148), tag, font=BODY, fill=FAINT)
    d.line([MARGIN, 172, PAGE - MARGIN, 172], fill=INK, width=3)


def draw_lead(d: ImageDraw.ImageDraw, y: int) -> None:
    d.rounded_rectangle([MARGIN, y, PAGE - MARGIN, y + LEAD_H], radius=8,
                        fill=CARD, outline=LINE, width=1)
    d.rectangle([MARGIN, y + 8, MARGIN + 6, y + LEAD_H - 8], fill=RED)
    tx = MARGIN + 20
    ty = y + 12
    ty = kicker(d, tx, ty, LEAD["kicker"], RED)
    ty = para(d, tx, ty, LEAD["headline"], SERIF, 640, gap=2, limit=2)
    para(d, tx, ty + 6, LEAD["deck"], BODY, 640, limit=3)
    PICTOGRAMS[LEAD["pic"]](d, PAGE - MARGIN - 20 - 250, y + 11)


def draw_card(d: ImageDraw.ImageDraw, x: int, y: int, story: dict) -> None:
    d.rounded_rectangle([x, y, x + CARD_W, y + CARD_H], radius=8,
                        fill=CARD, outline=LINE, width=1)
    tx, ty = x + 16, y + 10
    ty = kicker(d, tx, ty, story["kicker"], story["colour"])
    text_w = CARD_W - 32 - 118
    ty = para(d, tx, ty, story["headline"], SANS_HEAD, text_w, gap=1,
              limit=3)
    para(d, tx, ty + 4, story["deck"], BODY_SM, text_w, gap=3, limit=2)
    PICTOGRAMS[story["pic"]](d, x + CARD_W - 128, y + CARD_H - 116)


def draw_strip(d: ImageDraw.ImageDraw, y: int) -> None:
    d.line([MARGIN, y, PAGE - MARGIN, y], fill=INK, width=2)
    d.text((MARGIN, y + 8), "ALSO ON THE DAY", font=SANS, fill=RED)
    joined = " · ".join(ALSO)
    para(d, MARGIN, y + 34, joined, STRIP, PAGE - 2 * MARGIN, gap=3,
         limit=2)


def build() -> Image.Image:
    img = Image.new("RGB", (PAGE, PAGE), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    top = 184
    draw_lead(d, top)
    gy = top + LEAD_H + 12
    for i, story in enumerate(GRID):
        row, col = divmod(i, 2)
        draw_card(d, MARGIN + col * (CARD_W + GUTTER),
                  gy + row * (CARD_H + VGAP), story)
    draw_strip(d, gy + 3 * CARD_H + 2 * VGAP + 12)
    return img


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "entry.png"
    build().save(out, format="PNG", optimize=True)
    print(f"wrote {out} ({out.stat().st_size} bytes)")
