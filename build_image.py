#!/usr/bin/env python3
# Front page for Sunday 29 November 2026, drawn from news_data.json.
# Output is a deterministic 1024 by 1024 PNG under 1 MiB.
# Usage: python3 build_image.py   (writes entry.png next to this file)
import json
import math
import os

from PIL import Image
from PIL import ImageDraw
from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "news_data.json"), encoding="utf-8") as fh:
    NEWS = json.load(fh)

SIZE = 1024
MARGIN = 10
BACKGROUND = (253, 248, 238)
INKCOL = (20, 20, 20)
NAVYCOL = (15, 42, 74)
MIDNAVY = (23, 58, 99)
SCARLET = (178, 34, 34)
DEEPRED = (139, 0, 0)
GOLDCOL = (212, 175, 55)
MUTED = (90, 90, 90)
RULE = (210, 205, 195)
LEAF = (27, 120, 60)
TANGERINE = (214, 110, 20)
SEAGREEN = (0, 120, 120)
WHITE = (255, 255, 255)

FONT_FILES = {
    "headline": "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
    "serif": "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
    "italic": "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
    "bold": "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "plain": "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "plainitalic": "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf",
}


def get_font(kind, pts):
    return ImageFont.truetype(FONT_FILES[kind], pts)


def split_words(draw, sentence, face, limit):
    out = []
    current = ""
    for word in sentence.split():
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=face) <= limit:
            current = trial
        else:
            if current:
                out.append(current)
            current = word
    if current:
        out.append(current)
    return out


def put_lines(draw, left, top, sentence, face, limit, colour=INKCOL, gap=None, cap=None):
    rows = split_words(draw, sentence, face, limit)
    if cap is not None:
        rows = rows[:cap]
    step = gap if gap is not None else int(face.size * 1.18)
    cursor = top
    for row in rows:
        draw.text((left, cursor), row, font=face, fill=colour)
        cursor += step
    return cursor


def chip(draw, left, top, label, fill, fg=WHITE, pts=11):
    face = get_font("bold", pts)
    width = draw.textlength(label, font=face)
    draw.rounded_rectangle([left, top, left + width + 14, top + 20], radius=10, fill=tuple(fill))
    draw.text((left + 7, top + 4), label, font=face, fill=fg)
    return left + width + 20


def tag(draw, left, top, label, fill, pts=10):
    face = get_font("bold", pts)
    width = draw.textlength(label, font=face)
    draw.rounded_rectangle([left, top, left + width + 10, top + 16], radius=3, fill=fill)
    draw.text((left + 5, top + 3), label, font=face, fill=WHITE)
    return width + 10


# --- small flat scenes, one per pictured story -------------------------
def scene_ballot(c, a, b, w, h):
    c.rectangle([a, b, a + w, b + h], fill=(240, 235, 220))
    c.rectangle([a + w * 0.38, b + h * 0.06, a + w * 0.62, b + h * 0.5], fill=WHITE, outline=(170, 170, 170))
    c.line([(a + w * 0.43, b + h * 0.3), (a + w * 0.49, b + h * 0.38), (a + w * 0.58, b + h * 0.2)], fill=LEAF, width=4)
    c.rectangle([a + w * 0.18, b + h * 0.48, a + w * 0.82, b + h * 0.9], fill=SCARLET)
    c.rectangle([a + w * 0.3, b + h * 0.48, a + w * 0.7, b + h * 0.56], fill=(120, 20, 20))


def scene_tower(c, a, b, w, h):
    c.rectangle([a, b, a + w, b + h], fill=NAVYCOL)
    for idx, frac in enumerate([0.3, 0.5, 0.85, 0.45, 0.6]):
        bx = a + w * (0.06 + idx * 0.18)
        c.rectangle([bx, b + h * (1 - frac), bx + w * 0.13, b + h], fill=MIDNAVY)
    c.polygon([(a + w * 0.38, b + h * 0.15), (a + w * 0.5, b + h * 0.05), (a + w * 0.62, b + h * 0.15)], fill=GOLDCOL)
    for row in range(5):
        c.rectangle([a + w * 0.4, b + h * (0.2 + row * 0.14), a + w * 0.6, b + h * (0.28 + row * 0.14)], fill=(60, 120, 180))


def scene_smoke(c, a, b, w, h):
    c.rectangle([a, b, a + w, b + h], fill=(60, 60, 60))
    c.rectangle([a, b + h * 0.7, a + w, b + h], fill=(30, 30, 30))
    for cx, cy, r in [(0.3, 0.35, 0.18), (0.5, 0.25, 0.24), (0.7, 0.38, 0.16)]:
        c.ellipse([a + w * (cx - r), b + h * (cy - r), a + w * (cx + r), b + h * (cy + r)], fill=(180, 180, 180))
    c.polygon([(a + w * 0.2, b + h * 0.7), (a + w * 0.35, b + h * 0.45), (a + w * 0.5, b + h * 0.7)], fill=(120, 40, 30))


def scene_night(c, a, b, w, h):
    c.rectangle([a, b, a + w, b + h], fill=(10, 20, 45))
    for idx in range(14):
        px = a + w * (0.05 + 0.06 * idx)
        py = b + h * (0.15 + (idx % 4) * 0.12)
        c.ellipse([px, py, px + 3, py + 3], fill=WHITE)
    for idx, frac in enumerate([0.3, 0.45, 0.35, 0.55, 0.4]):
        bx = a + w * (0.05 + idx * 0.19)
        c.rectangle([bx, b + h * (1 - frac), bx + w * 0.15, b + h], fill=(25, 40, 70))
    c.ellipse([a + w * 0.68, b + h * 0.25, a + w * 0.82, b + h * 0.45], fill=(255, 180, 40))


def scene_volcano(c, a, b, w, h):
    c.rectangle([a, b, a + w, b + h], fill=(220, 210, 190))
    c.polygon([(a, b + h), (a + w * 0.35, b + h * 0.25), (a + w * 0.7, b + h), (a + w, b + h)], fill=(120, 100, 80))
    c.polygon([(a + w * 0.3, b + h * 0.3), (a + w * 0.4, b + h * 0.18), (a + w * 0.5, b + h * 0.3)], fill=WHITE)
    for rad in (0.2, 0.32, 0.44):
        c.arc([a + w * (0.5 - rad), b + h * (0.3 - rad), a + w * (0.5 + rad), b + h * (0.3 + rad)], 200, 340, fill=SCARLET, width=3)


def scene_water(c, a, b, w, h):
    c.rectangle([a, b, a + w, b + h], fill=(180, 200, 220))
    c.rectangle([a, b + h * 0.55, a + w, b + h], fill=(30, 90, 140))
    for idx in range(3):
        c.line([(a, b + h * (0.62 + idx * 0.1)), (a + w, b + h * (0.62 + idx * 0.1))], fill=WHITE, width=2)
    c.rectangle([a + w * 0.15, b + h * 0.2, a + w * 0.4, b + h * 0.55], fill=(200, 180, 150))
    c.rectangle([a + w * 0.6, b + h * 0.3, a + w * 0.85, b + h * 0.55], fill=(180, 160, 130))


def scene_cross(c, a, b, w, h):
    c.rectangle([a, b, a + w, b + h], fill=(225, 235, 240))
    c.rectangle([a + w * 0.15, b + h * 0.3, a + w * 0.85, b + h * 0.85], fill=WHITE)
    c.rectangle([a + w * 0.45, b + h * 0.38, a + w * 0.55, b + h * 0.72], fill=SCARLET)
    c.rectangle([a + w * 0.32, b + h * 0.5, a + w * 0.68, b + h * 0.6], fill=SCARLET)


def scene_rocket(c, a, b, w, h):
    c.rectangle([a, b, a + w, b + h], fill=(10, 20, 45))
    c.polygon([(a + w * 0.45, b + h * 0.15), (a + w * 0.55, b + h * 0.35), (a + w * 0.45, b + h * 0.3), (a + w * 0.35, b + h * 0.35)], fill=(200, 200, 200))
    c.line([(a + w * 0.45, b + h * 0.35), (a + w * 0.45, b + h * 0.7)], fill=(255, 180, 40), width=4)
    c.ellipse([a + w * 0.2, b + h * 0.7, a + w * 0.8, b + h * 0.9], fill=(255, 200, 80))


def scene_crowd(c, a, b, w, h):
    c.rectangle([a, b, a + w, b + h], fill=(240, 240, 235))
    palette = [(0, 120, 60), (255, 255, 255), (200, 30, 30), (0, 80, 160)]
    for idx, colour in enumerate(palette):
        fx = a + w * (0.08 + idx * 0.23)
        c.rectangle([fx, b + h * 0.15, fx + w * 0.18, b + h * 0.55], fill=colour)
        c.line([(fx + w * 0.09, b + h * 0.15), (fx + w * 0.09, b + h * 0.9)], fill=(80, 80, 80), width=3)


def scene_seats(c, a, b, w, h):
    c.rectangle([a, b, a + w, b + h], fill=(235, 240, 245))
    cx, cy = a + w * 0.5, b + h * 0.95
    for row, (count, colour) in enumerate([(7, SCARLET), (11, MIDNAVY), (15, SEAGREEN)]):
        radius = h * (0.78 - row * 0.2)
        for idx in range(count):
            angle = math.pi * idx / max(count - 1, 1)
            px = cx + radius * math.cos(angle)
            py = cy - radius * math.sin(angle) * 0.85
            c.ellipse([px - 4, py - 4, px + 4, py + 4], fill=colour)
    c.rectangle([a, b + h * 0.88, a + w, b + h], fill=(200, 200, 200))


def scene_market(c, a, b, w, h):
    c.rectangle([a, b, a + w, b + h], fill=NAVYCOL)
    for idx, frac in enumerate([0.35, 0.55, 0.4, 0.7, 0.5, 0.62, 0.45]):
        bx = a + w * (0.02 + idx * 0.14)
        c.rectangle([bx, b + h * (1 - frac), bx + w * 0.11, b + h], fill=(35, 70, 110))
    points = [(a + w * 0.05, b + h * 0.78), (a + w * 0.25, b + h * 0.7), (a + w * 0.45, b + h * 0.72),
              (a + w * 0.6, b + h * 0.5), (a + w * 0.8, b + h * 0.42), (a + w * 0.96, b + h * 0.16)]
    for idx in range(len(points) - 1):
        c.line([points[idx], points[idx + 1]], fill=GOLDCOL, width=4)


def scene_plain(c, a, b, w, h, colour=MIDNAVY):
    c.rectangle([a, b, a + w, b + h], fill=colour)
    c.ellipse([a + w * 0.35, b + h * 0.2, a + w * 0.65, b + h * 0.6], fill=WHITE)
    c.rectangle([a + w * 0.2, b + h * 0.65, a + w * 0.8, b + h * 0.72], fill=WHITE)
    c.rectangle([a + w * 0.3, b + h * 0.78, a + w * 0.7, b + h * 0.84], fill=WHITE)


SCENES = {
    "ballot": scene_ballot,
    "taipei": scene_tower,
    "smoke": scene_smoke,
    "drones": scene_night,
    "quake": scene_volcano,
    "flood": scene_water,
    "clinic": scene_cross,
    "missile": scene_rocket,
    "protest": scene_crowd,
    "flags": scene_crowd,
    "parliament": scene_seats,
    "chart": scene_market,
}

CONF_TINT = {"OFFICIAL": LEAF, "CONFIRMED": LEAF, "REPORTED": (150, 90, 0), "ON RECORD": (90, 60, 140), "CLAIM": SCARLET}


def story_card(c, left, top, width, height, story, big=False):
    c.rectangle([left, top, left + width, top + height], outline=RULE, width=1, fill=WHITE)
    pic_h = 88 if big else 62
    painter = SCENES.get(story.get("ill", ""), scene_plain)
    painter(c, left + 1, top + 1, width - 2, pic_h)
    c.ellipse([left + 6, top + 6, left + 28, top + 28], fill=NAVYCOL, outline=WHITE, width=2)
    num_face = get_font("bold", 13)
    label = str(story["n"])
    c.text((left + 17 - c.textlength(label, font=num_face) / 2, top + 10), label, font=num_face, fill=WHITE)
    if story.get("stat"):
        tag(c, left + width - 8 - (c.textlength(story["stat"], font=get_font("bold", 10)) + 10), top + 8, story["stat"], SCARLET)
    cursor = top + pic_h + 5
    c.text((left + 6, cursor), story["kicker"], font=get_font("bold", 9 if big else 8), fill=SCARLET)
    if story.get("conf"):
        tint = CONF_TINT.get(story["conf"], MUTED)
        tag(c, left + width - 8 - (c.textlength(story["conf"], font=get_font("bold", 8)) + 10), cursor - 1, story["conf"], tint, pts=8)
    cursor += 13 if big else 12
    cursor = put_lines(c, left + 6, cursor, story["headline"], get_font("headline", 20 if big else 14), width - 12, gap=21 if big else 15, cap=3)
    cursor += 2
    cursor = put_lines(c, left + 6, cursor, story["detail"], get_font("plain", 11 if big else 10), width - 12, gap=13 if big else 12, cap=3)
    c.text((left + 6, top + height - 13), story["source"], font=get_font("plain", 8), fill=MUTED)


def render():
    canvas = Image.new("RGB", (SIZE, SIZE), BACKGROUND)
    c = ImageDraw.Draw(canvas)
    content_w = SIZE - 2 * MARGIN
    c.rectangle([0, 0, SIZE, 22], fill=NAVYCOL)
    c.text((MARGIN, 5), "THE DAY'S NEWS, WORLDWIDE", font=get_font("bold", 11), fill=WHITE)
    topline = f"{NEWS['total_stories']} STORIES  •  {NEWS['regions']} REGIONS  •  {NEWS['fields']} FIELDS  •  EVERY ONE FROM SUNDAY 29 NOVEMBER 2026"
    c.text((SIZE - MARGIN - c.textlength(topline, font=get_font("bold", 10)), 6), topline, font=get_font("bold", 10), fill=GOLDCOL)
    mast = "Sunday 29 November 2026"
    mast_face = get_font("headline", 64)
    c.text(((SIZE - c.textlength(mast, font=mast_face)) / 2, 26), mast, font=mast_face, fill=INKCOL)
    standfirst = NEWS["subhead"]
    stand_face = get_font("italic", 17)
    c.text(((SIZE - c.textlength(standfirst, font=stand_face)) / 2, 98), standfirst, font=stand_face, fill=DEEPRED)
    c.line([(MARGIN, 122), (SIZE - MARGIN, 122)], fill=INKCOL, width=2)
    cursor_x = MARGIN
    for name, total, colour in NEWS["region_pills"]:
        cursor_x = chip(c, cursor_x, 128, f"{name} {total}", colour)
    c.rectangle([MARGIN, 154, SIZE - MARGIN, 176], fill=NAVYCOL)
    c.text((MARGIN + 6, 159), "SUNDAY IN UTC", font=get_font("bold", 10), fill=GOLDCOL)
    clock_x = MARGIN + 110
    for when, what in NEWS["timeline"]:
        piece = f"{when}  {what}"
        c.text((clock_x, 160), piece, font=get_font("plain", 10), fill=WHITE)
        clock_x += c.textlength(piece, font=get_font("plain", 10)) + 22
    top = 182
    leaders = [s for s in NEWS["stories"] if s["n"] <= 3]
    middles = [s for s in NEWS["stories"] if 4 <= s["n"] <= 13]
    hero_h = 208
    side_w = 208
    hero_w = (content_w - side_w - 3 * 8) // 3
    pos_x = MARGIN
    for story in leaders:
        story_card(c, pos_x, top, hero_w, hero_h, story, big=True)
        pos_x += hero_w + 8
    panel_x = pos_x
    c.rectangle([panel_x, top, panel_x + side_w, top + hero_h], fill=NAVYCOL)
    c.text((panel_x + 10, top + 8), "THE DAY IN NUMBERS", font=get_font("bold", 12), fill=GOLDCOL)
    num_y = top + 28
    for big_num, caption in NEWS["numbers"]:
        c.text((panel_x + 10, num_y), big_num, font=get_font("bold", 21), fill=WHITE)
        num_y += 23
        c.text((panel_x + 10, num_y), caption, font=get_font("plain", 9), fill=(200, 210, 220))
        num_y += 13
    top += hero_h + 8
    cell_w = (content_w - 4 * 8) // 5
    cell_h = 168
    for chunk in (middles[:5], middles[5:]):
        pos_x = MARGIN
        for story in chunk:
            story_card(c, pos_x, top, cell_w, cell_h, story)
            pos_x += cell_w + 8
        top += cell_h + 8
    foot_y = top
    foot_h = SIZE - foot_y - 62
    c.text((MARGIN, foot_y), f"ALSO ON SUNDAY 29 NOVEMBER:  {len(NEWS['also'])} MORE STORIES, BY REGION", font=get_font("bold", 11), fill=INKCOL)
    c.line([(MARGIN, foot_y + 16), (MARGIN + 760, foot_y + 16)], fill=INKCOL, width=1)
    per = (len(NEWS["also"]) + 2) // 3
    for col in range(3):
        group = NEWS["also"][col * per:(col + 1) * per]
        col_x = MARGIN + col * 258
        row_y = foot_y + 20
        for item in group:
            c.text((col_x, row_y), f"{item['n']}", font=get_font("bold", 10), fill=SCARLET)
            put_lines(c, col_x + 22, row_y, item["text"], get_font("plain", 10), 230, gap=12, cap=2)
            row_y += 22
    map_x = MARGIN + 772
    map_w = SIZE - MARGIN - map_x
    c.rectangle([map_x, foot_y, map_x + map_w, foot_y + foot_h - 6], outline=RULE, fill=(240, 238, 225))
    c.text((map_x + 8, foot_y + 6), "WHERE IT HAPPENED", font=get_font("bold", 11), fill=INKCOL)
    c.text((map_x + 8, foot_y + 22), "pins = pictured stories", font=get_font("plain", 9), fill=MUTED)
    map_top = foot_y + 42
    c.ellipse([map_x + 8, map_top + 10, map_x + 70, map_top + 55], fill=(210, 200, 170))
    c.ellipse([map_x + 45, map_top + 60, map_x + 85, map_top + 115], fill=(210, 200, 170))
    c.ellipse([map_x + 95, map_top + 8, map_x + 135, map_top + 40], fill=(210, 200, 170))
    c.ellipse([map_x + 95, map_top + 45, map_x + 140, map_top + 95], fill=(210, 200, 170))
    c.ellipse([map_x + 140, map_top + 5, map_x + 205, map_top + 60], fill=(210, 200, 170))
    c.ellipse([map_x + 175, map_top + 85, map_x + 205, map_top + 105], fill=(210, 200, 170))
    for px, py, lab in [(28, 22, "8"), (40, 50, "13"), (112, 22, "6"), (118, 65, "7"), (165, 30, "2"), (138, 40, "10"), (195, 98, "3")]:
        c.ellipse([map_x + px - 7, map_top + py - 7, map_x + px + 7, map_top + py + 7], fill=SCARLET, outline=WHITE, width=1)
        c.text((map_x + px - 3, map_top + py - 5), lab, font=get_font("bold", 8), fill=WHITE)
    c.text((map_x + 8, foot_y + foot_h - 32), "pins = stories 1-13; colours = regions", font=get_font("plain", 9), fill=MUTED)
    check_y = foot_y + foot_h + 4
    c.rectangle([MARGIN, check_y, MARGIN + 78, check_y + 26], fill=SCARLET)
    c.text((MARGIN + 6, check_y + 3), "DATE CHECK", font=get_font("bold", 10), fill=WHITE)
    c.rectangle([MARGIN, check_y, SIZE - MARGIN, check_y + 26], outline=SCARLET, width=1)
    c.text((MARGIN + 86, check_y + 4), NEWS["date_check"], font=get_font("plain", 10), fill=INKCOL)
    check_y += 30
    c.text((MARGIN, check_y), "HOW SURE:  OFFICIAL an authority's own word or count   •   REPORTED carried by named outlets   •   ON RECORD a named person said it   •   CLAIM one side's word, unverified", font=get_font("plain", 9), fill=MUTED)
    check_y += 14
    c.text((MARGIN, check_y), NEWS["sources_line"], font=get_font("plain", 8), fill=MUTED)
    target = os.path.join(HERE, "entry.png")
    canvas.save(target, optimize=True)
    print(target, os.path.getsize(target), canvas.size)


if __name__ == "__main__":
    render()
