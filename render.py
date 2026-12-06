#!/usr/bin/env python3
"""Render the news-image-20261205-r7 entry: a 1024x1024 newspaper front page.

Deterministic: fixed palette, fixed fonts, fixed layout, no randomness,
no timestamps. Run: python3 render.py  -> writes entry.png next to this file.
"""
import hashlib
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

CREAM = (250, 244, 230)
INK = (20, 20, 20)
NAVY = (18, 38, 74)
NAVY_LT = (38, 62, 104)
BRICK = (178, 52, 32)
GOLD = (201, 162, 39)
SKY = (178, 210, 232)
SEA = (168, 205, 228)
LAND = (214, 196, 150)
GREY = (90, 90, 90)
RULE = (180, 170, 150)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def serif(size, bold=False):
    name = "DejaVuSerif-Bold.ttf" if bold else "DejaVuSerif.ttf"
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def sans(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def text_w(draw, s, font):
    return draw.textlength(s, font=font)


def wrap(draw, s, font, max_w):
    words = s.split(" ")
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_w(draw, trial, font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, s, font, max_w, fill, leading=None):
    lh = leading or int(font.size * 1.25)
    lines = wrap(draw, s, font, max_w)
    for ln in lines:
        draw.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y


def badge(draw, x, y, label, fill):
    f = sans(9, True)
    w = int(text_w(draw, label, f)) + 12
    draw.rounded_rectangle([x, y, x + w, y + 15], radius=3, fill=fill)
    draw.text((x + 6, y + 2), label, font=f, fill=(255, 255, 255))
    return w


def section_head(draw, x, y, title, w=976):
    draw.text((x, y), title, font=serif(17, True), fill=NAVY)
    draw.line([(x, y + 24), (x + w, y + 24)], fill=NAVY, width=2)
    return y + 30


# ---------------------------------------------------------------- scenes
def scene_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 28, 58))
    for sx, sy in [(x + 20, y + 12), (x + 90, y + 8), (x + 190, y + 14),
                   (x + 250, y + 10), (x + 150, y + 20)]:
        d.ellipse([sx, sy, sx + 3, sy + 3], fill=(255, 255, 220))
    # missile trails
    d.line([(x + 30, y + h - 30), (x + 120, y + 18)], fill=(255, 200, 90), width=2)
    d.line([(x + 260, y + h - 24), (x + 180, y + 12)], fill=(255, 200, 90), width=2)
    d.ellipse([x + 116, y + 14, x + 124, y + 22], fill=(255, 230, 150))
    d.ellipse([x + 176, y + 8, x + 184, y + 16], fill=(255, 230, 150))
    # bell tower (kept inside the scene box)
    bx = x + w // 2 - 14
    d.rectangle([bx, y + 20, bx + 28, y + h], fill=(210, 190, 150))
    d.polygon([(bx - 4, y + 20), (bx + 32, y + 20),
               (bx + 14, y + 2)], fill=GOLD)
    d.rectangle([bx + 6, y + 30, bx + 22, y + 46], fill=(40, 60, 100))
    # city silhouette
    for bx2, bh in [(x + 6, 26), (x + 48, 36), (x + 210, 30), (x + 258, 40)]:
        d.rectangle([bx2, y + h - bh, bx2 + 34, y + h], fill=(8, 16, 36))
    for wx in range(x + 12, x + w - 8, 22):
        d.rectangle([wx, y + h - 14, wx + 5, y + h - 9], fill=(255, 210, 110))


def scene_beijing(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 226, 232))
    d.ellipse([x + w - 46, y + 8, x + w - 14, y + 40], fill=(255, 214, 120))
    # palace-style building (kept inside the scene box)
    px = x + 14
    d.polygon([(px + 26, y + 2), (px + 94, y + 2),
               (px + 106, y + 12), (px + 14, y + 12)], fill=(120, 30, 20))
    d.rectangle([px + 22, y + 12, px + 98, y + 22], fill=(201, 60, 40))
    d.polygon([(px + 8, y + 22), (px + 112, y + 22),
               (px + 128, y + 32), (px - 8, y + 32)], fill=(120, 30, 20))
    d.rectangle([px, y + 32, px + 120, y + 52], fill=(178, 52, 32))
    for cx in range(px + 12, px + 112, 22):
        d.rectangle([cx, y + 36, cx + 10, y + 48], fill=(250, 230, 160))
    # armoured train
    ty = y + h - 26
    d.rectangle([x + 150, ty, x + w - 8, ty + 18], fill=(40, 70, 50))
    d.rectangle([x + 150, ty, x + 178, ty + 18], fill=(28, 52, 38))
    for wx in range(x + 156, x + w - 16, 18):
        d.rectangle([wx, ty + 4, wx + 10, ty + 11], fill=(220, 235, 220))
    for cx in range(x + 154, x + w - 8, 16):
        d.ellipse([cx, ty + 18, cx + 8, ty + 24], fill=(30, 30, 30))


def scene_markets(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(245, 238, 226))
    # descending red candles (right of the price text, clear of the coin)
    candles = [(0.42, 0.40), (0.52, 0.48), (0.62, 0.56), (0.70, 0.64)]
    for fx, fy in candles:
        cx = x + int(w * fx)
        top = y + int(h * fy)
        d.rectangle([cx, top, cx + 14, top + 16], fill=BRICK)
        d.line([(cx + 7, top - 6), (cx + 7, top + 22)], fill=BRICK, width=2)
    # big gold bitcoin coin
    cx, cy, r = x + w - 56, y + h // 2 + 4, 26
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD)
    d.ellipse([cx - r + 5, cy - r + 5, cx + r - 5, cy + r - 5],
              outline=(140, 105, 20), width=2)
    d.text((cx - 9, cy - 13), "B", font=serif(22, True), fill=(120, 88, 10))
    d.text((x + 12, y + 6), "$45,600", font=sans(17, True), fill=BRICK)
    d.text((x + 12, y + 28), "-13.6%", font=sans(15, True), fill=BRICK)


def mini_scene(d, kind, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    if kind == 4:  # Seoul parliament
        d.rectangle([x, y + 18, x + w, y + h], fill=(120, 150, 170))
        d.rectangle([x + 60, y + 6, x + w - 60, y + 26], fill=(230, 230, 220))
        d.ellipse([x + w // 2 - 22, y + 2, x + w // 2 + 22, y + 18], fill=(200, 210, 215))
        for cx in range(x + 66, x + w - 66, 14):
            d.rectangle([cx, y + 28, cx + 6, y + h - 2], fill=(240, 240, 230))
    elif kind == 5:  # Papua mountains + tent
        d.polygon([(x, y + h), (x + 70, y + 4), (x + 140, y + h)], fill=(60, 110, 70))
        d.polygon([(x + 90, y + h), (x + 170, y + 10), (x + w, y + h)], fill=(40, 85, 55))
        d.polygon([(x + 150, y + h - 14), (x + 172, y + h - 30),
                   (x + 194, y + h - 14)], fill=(240, 240, 230))
    elif kind == 6:  # tanker + sea mine
        d.rectangle([x, y + 24, x + w, y + h], fill=(40, 90, 130))
        d.rectangle([x + 20, y + 12, x + 150, y + 28], fill=(150, 40, 30))
        d.rectangle([x + 130, y + 2, x + 146, y + 12], fill=(120, 120, 120))
        d.ellipse([x + 185, y + 26, x + 199, y + 40], fill=(30, 30, 30))
        for dx, dy in [(-7, 0), (7, 0), (0, -7), (0, 7)]:
            d.line([(x + 192 + dx, y + 33 + dy), (x + 192, y + 33)],
                   fill=(30, 30, 30), width=2)
    elif kind == 7:  # border post + hills
        d.polygon([(x, y + h), (x + 80, y + 12), (x + 160, y + h)], fill=(150, 130, 90))
        d.polygon([(x + 120, y + h), (x + 190, y + 16), (x + w, y + h)], fill=(120, 105, 75))
        d.rectangle([x + 18, y + 12, x + 34, y + h - 4], fill=(90, 90, 90))
        d.rectangle([x + 12, y + 8, x + 40, y + 14], fill=(60, 60, 60))
        d.rectangle([x + 44, y + 26, x + 120, y + 30], fill=(60, 60, 60))
    elif kind == 8:  # crowd + placards
        d.rectangle([x, y + 26, x + w, y + h], fill=(120, 120, 120))
        for i, cx in enumerate(range(x + 14, x + w - 10, 26)):
            d.ellipse([cx, y + 18, cx + 12, y + 30], fill=(240, 210, 170))
            d.rectangle([cx - 2, y + 30, cx + 14, y + h], fill=(60 + i * 18 % 80, 60, 90))
        d.rectangle([x + 30, y + 4, x + 66, y + 16], fill=(255, 255, 255))
        d.rectangle([x + 150, y + 2, x + 186, y + 14], fill=(255, 255, 255))
    elif kind == 9:  # US flag + base gate
        for i in range(7):
            d.rectangle([x + 14, y + 4 + i * 4, x + 130, y + 7 + i * 4],
                        fill=(178, 52, 32) if i % 2 == 0 else (255, 255, 255))
        d.rectangle([x + 14, y + 4, x + 56, y + 16], fill=NAVY)
        d.rectangle([x + 150, y + 6, x + 158, y + h], fill=(80, 80, 80))
        d.rectangle([x + 200, y + 6, x + 208, y + h], fill=(80, 80, 80))
        d.rectangle([x + 150, y + 6, x + 208, y + 12], fill=(60, 60, 60))
    elif kind == 10:  # thermometer + sun + cracked earth
        d.ellipse([x + w - 40, y + 2, x + w - 12, y + 30], fill=(255, 200, 60))
        d.rectangle([x, y + 28, x + w, y + h], fill=(190, 140, 90))
        d.line([(x + 20, y + 30), (x + 60, y + h - 4)], fill=(120, 70, 40), width=2)
        d.line([(x + 120, y + 28), (x + 100, y + h - 6)], fill=(120, 70, 40), width=2)
        d.rectangle([x + 22, y + 6, x + 32, y + 32], fill=(255, 255, 255))
        d.ellipse([x + 18, y + 28, x + 36, y + 40], fill=BRICK)
        d.rectangle([x + 25, y + 12, x + 29, y + 30], fill=BRICK)
    elif kind == 11:  # US Capitol dome
        d.rectangle([x, y + 26, x + w, y + h], fill=(200, 200, 195))
        d.ellipse([x + w // 2 - 34, y + 2, x + w // 2 + 34, y + 34], fill=(235, 235, 230))
        d.rectangle([x + w // 2 - 4, y + 0, x + w // 2 + 4, y + 6], fill=(120, 120, 120))
        for cx in range(x + w // 2 - 30, x + w // 2 + 30, 12):
            d.rectangle([cx, y + 30, cx + 5, y + h - 2], fill=(250, 250, 245))


# ---------------------------------------------------------------- page
def render():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    d.rectangle([8, 8, W - 9, H - 9], outline=NAVY, width=2)

    # 1. Masthead
    title = "THE WORLD TODAY"
    tf = serif(46, True)
    d.text(((W - text_w(d, title, tf)) / 2, 12), title, font=tf, fill=NAVY)
    date_s = "SATURDAY 5 DECEMBER 2026"
    df = sans(15, True)
    d.text(((W - text_w(d, date_s, df)) / 2, 66), date_s, font=df, fill=BRICK)
    d.line([(24, 90), (W - 24, 90)], fill=NAVY, width=2)

    # 2. Numbers strip
    d.rectangle([24, 96, W - 24, 122], fill=NAVY)
    nums = ("SATURDAY IN NUMBERS   2 KILLED IN KYIV  |  62 DEAD IN PAPUA  |  "
            "$45,600 BITCOIN PRICE  |  -13.6% BITCOIN DAY MOVE  |  "
            "72.66tn WON DEFENCE BUDGET  |  3 TANKERS HIT, HORMUZ")
    nf = sans(10, True)
    while text_w(d, nums, nf) > 968 and nf.size > 8:
        nf = sans(nf.size - 1, True)
    d.text((24 + (976 - text_w(d, nums, nf)) / 2, 105), nums, font=nf,
           fill=(255, 255, 255))

    # 3. Heroes
    heroes = [
        dict(kicker="1  UKRAINE WAR", scene=scene_kyiv,
             headline="RUSSIAN STRIKE HITS KYIV: 2 KILLED, 11 WOUNDED",
             deck=("A Russian strike hit Kyiv on Friday night; the German "
                   "embassy was also damaged in the attack. Two killed and "
                   "11 wounded in the capital of President Volodymyr Zelenskyy."),
             source="REUTERS", badge="CONFIRMED", badge_fill=(30, 110, 60),
             why=("Embassy damage draws Germany in: Berlin said it will "
                  "summon Russia's ambassador over the incident.")),
        dict(kicker="2  ASIA", scene=scene_beijing,
             headline="KIM JONG UN ENDS FIRST STATE VISIT TO CHINA",
             deck=("North Korea's leader wrapped up a three-day state visit "
                   "to Beijing after a summit on 1 December. Kim travelled "
                   "to Beijing by armoured train for talks with Xi Jinping."),
             source="AP", badge="OFFICIAL", badge_fill=NAVY,
             why=("The visit was Kim's first state visit to China, a rare "
                  "trip abroad for the North Korean leader.")),
        dict(kicker="3  MARKETS", scene=scene_markets,
             headline="BITCOIN CRASHES 13.6% TO $45,600, BELOW $50,000",
             deck=("Bitcoin slid 13.6% to $45,600, falling below the $50,000 "
                   "mark as investors braced for a US rate rise. Stocks also "
                   "stumbled ahead of the Fed meeting next week."),
             source="REPORTS", badge="REPORTED", badge_fill=BRICK,
             why=("The slide came as stocks also stumbled and traders priced "
                  "a US rate rise at the Fed meeting next week.")),
    ]
    col_w, gap = 309, 10
    hy, scene_h = 130, 64
    for i, hro in enumerate(heroes):
        x = 24 + i * (col_w + gap)
        hro["scene"](d, x, hy, col_w, scene_h)
        y = hy + scene_h + 6
        d.text((x, y), hro["kicker"], font=sans(10, True), fill=BRICK)
        y += 15
        y = draw_wrapped(d, x, y, hro["headline"], serif(15, True),
                         col_w, INK, leading=18)
        y += 2
        y = draw_wrapped(d, x, y, hro["deck"], serif(11, False),
                         col_w, INK, leading=13)
        y += 3
        d.text((x, y), "Source: " + hro["source"], font=sans(9, False), fill=GREY)
        badge(d, x + col_w - 78, y - 2, hro["badge"], hro["badge_fill"])
        y += 18
        # WHY IT MATTERS box
        box_h = 40
        d.rectangle([x, y, x + col_w, y + box_h], fill=(255, 255, 255),
                    outline=RULE, width=1)
        d.rectangle([x, y, x + 4, y + box_h], fill=BRICK)
        d.text((x + 10, y + 3), "WHY IT MATTERS", font=sans(8, True), fill=BRICK)
        draw_wrapped(d, x + 10, y + 15, hro["why"], serif(10, False),
                     col_w - 18, INK, leading=12)
    hero_bottom = hy + scene_h + 6 + 15 + 36 + 2 + 52 + 3 + 18 + 40
    d.line([(24, hero_bottom + 8), (W - 24, hero_bottom + 8)], fill=RULE, width=1)

    # 4. MORE WORLD NEWS grid
    gy = section_head(d, 24, hero_bottom + 16, "MORE WORLD NEWS")
    cards = [
        (4, "4  SEOUL", "SEOUL PASSES RECORD 72.66 TRILLION WON DEFENCE BUDGET",
         "Up 7.3%, the 2027 budget tops 70 trillion won for the first time. "
         "South Korea's National Assembly passed the 2027 plan on Friday.",
         "YONHAP"),
        (5, "5  PAPUA", "62 DEAD IN PAPUA UNREST, POLICE SAY",
         "Unrest after the 1 December anniversary left 62 dead; 39 died in "
         "Wamena. Police also report 69 injured and 11,111 displaced.",
         "REUTERS"),
        (6, "6  HORMUZ", "IRAN SAYS 3 TANKERS HIT MINES IN STRAIT OF HORMUZ",
         "Iran's Guards say three tankers struck mines near the border on "
         "Friday. Tehran blames mines; the claim has no independent confirmation.",
         "REUTERS"),
        (7, "7  SYRIA", "ISRAEL SAYS IT STRUCK ARMED SUSPECTS IN SOUTHERN SYRIA",
         "Israel's military said it struck six armed suspects in southern "
         "Syria. The strike was in southern Syria, near the Israeli border.",
         "REUTERS"),
        (8, "8  LEBANON", "HEZBOLLAH CALLS 'DAY OF RAGE' AS PROTESTS SPREAD",
         "Protests spread across Lebanon on Friday against a cabinet move on "
         "Hezbollah. Hezbollah supporters demonstrated nationwide on Friday.",
         "REUTERS"),
        (9, "9  FORT HOOD", "FORT HOOD SHOOTER EXECUTION SET FOR TODAY",
         "Nidal Hasan, the 2009 Fort Hood gunman, is due to die by firing "
         "squad at 1 p.m. CST. It would be the Army's first execution in 65 years.",
         "REUTERS"),
        (10, "10  CLIMATE", "STRONGEST EL NINO SINCE 1950 TO PERSIST INTO 2027",
         "The WMO warns it could push 49 million more people into acute food "
         "insecurity. The WMO calls it the strongest El Nino since 1950.",
         "REUTERS / WMO"),
        (11, "11  WASHINGTON", "NVIDIA CHIEF HUANG TO FACE HOUSE PANEL ON 10 DECEMBER",
         "Jensen Huang will appear before the House Intelligence Committee "
         "for a classified hearing on 10 December. The hearing is classified; "
         "the panel oversees intelligence.",
         "REUTERS"),
    ]
    cw, cgap, ch = 238, 8, 148
    for idx, (num, kicker, head, deck, src) in enumerate(cards):
        row, col = divmod(idx, 4)
        x = 24 + col * (cw + cgap)
        y = gy + row * (ch + 8)
        d.rectangle([x, y, x + cw, y + ch], fill=(255, 255, 255),
                    outline=RULE, width=1)
        mini_scene(d, num, x + 1, y + 1, cw - 2, 38)
        yy = y + 44
        d.text((x + 8, yy), kicker, font=sans(9, True), fill=BRICK)
        yy += 13
        yy = draw_wrapped(d, x + 8, yy, head, serif(11, True), cw - 16,
                          INK, leading=13)
        yy += 2
        yy = draw_wrapped(d, x + 8, yy, deck, serif(9, False), cw - 16,
                          INK, leading=11)
        d.text((x + 8, y + ch - 13), "Source: " + src, font=sans(8, False),
               fill=GREY)
    grid_bottom = gy + 2 * ch + 8

    # 5. Map
    my = section_head(d, 24, grid_bottom + 8, "THE WORLD IN ONE MAP")
    map_x, map_y, map_w, map_h = 24, my, 976, 78
    d.rectangle([map_x, map_y, map_x + map_w, map_y + map_h], fill=SEA)
    lat_top, lat_bot = 78.0, -58.0

    def proj(lon, lat):
        px = map_x + (lon + 180.0) / 360.0 * map_w
        py = map_y + (lat_top - lat) / (lat_top - lat_bot) * map_h
        return px, py

    continents = [
        # North America
        [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 80), (-80, 73),
         (-70, 62), (-55, 47), (-65, 44), (-75, 35), (-80, 26), (-90, 21),
         (-97, 16), (-105, 20), (-117, 33), (-125, 40), (-125, 49),
         (-140, 60), (-158, 58), (-168, 66)],
        # Greenland
        [(-58, 64), (-45, 60), (-32, 68), (-22, 70), (-30, 76), (-55, 76),
         (-68, 76), (-58, 64)],
        # South America
        [(-79, 9), (-72, 11), (-60, 8), (-52, 5), (-44, -3), (-35, -8),
         (-40, -20), (-48, -28), (-58, -35), (-65, -41), (-70, -52),
         (-73, -44), (-72, -30), (-77, -12), (-81, -5), (-79, 9)],
        # Africa
        [(-17, 15), (-10, 31), (0, 36), (10, 37), (20, 32), (32, 31),
         (35, 28), (43, 12), (51, 11), (48, 0), (40, -10), (36, -18),
         (33, -26), (20, -35), (16, -28), (12, -18), (9, -1), (-8, 4),
         (-17, 15)],
        # Eurasia
        [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (10, 59),
         (18, 56), (21, 55), (28, 59), (30, 62), (32, 70), (45, 68),
         (60, 69), (75, 72), (90, 75), (110, 76), (130, 72), (150, 70),
         (170, 66), (178, 65), (162, 60), (158, 53), (142, 50), (135, 43),
         (127, 40), (122, 31), (110, 20), (105, 9), (100, 7), (92, 16),
         (88, 22), (80, 13), (77, 8), (72, 20), (66, 25), (58, 25),
         (52, 26), (48, 29), (44, 29), (39, 21), (35, 28), (36, 36),
         (30, 36), (27, 40), (23, 40), (19, 42), (12, 44), (3, 43),
         (-2, 37), (-9, 37), (-10, 36)],
        # Australia
        [(114, -22), (122, -14), (132, -12), (142, -11), (146, -19),
         (150, -23), (153, -27), (150, -37), (140, -38), (132, -32),
         (124, -33), (115, -35), (114, -22)],
        # SE Asia islands
        [(95, 5), (100, 5), (104, 1), (108, -4), (114, -8), (119, -9),
         (120, -2), (122, 2), (120, 8), (115, 5), (105, 8), (100, 10),
         (95, 5)],
    ]
    for poly in continents:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=LAND,
                  outline=(170, 150, 105))
    # Pins: (num, true lon, true lat, shown lon, shown lat). Pins 6 and 8
    # sit almost on top of pins 3 and 7, so their numbered discs are offset
    # with a thin leader line to the true spot.
    pins = [
        (1, 30.5, 50.5, 30.5, 50.5),
        (2, 116.4, 39.9, 116.4, 39.9),
        (3, 56.5, 26.5, 56.5, 26.5),
        (4, 127.0, 37.5, 127.0, 37.5),
        (5, 141.0, -4.0, 141.0, -4.0),
        (6, 57.5, 26.0, 64.5, 21.5),
        (7, 36.8, 34.2, 36.8, 34.2),
        (8, 35.5, 33.8, 24.0, 27.0),
        (9, -97.8, 31.1, -97.8, 31.1),
        (10, -150.0, 0.0, -150.0, 0.0),
        (11, -77.0, 38.9, -77.0, 38.9),
    ]
    pf = sans(8, True)
    for num, lon, lat, slon, slat in pins:
        px, py = proj(slon, slat)
        if (lon, lat) != (slon, slat):
            tx, ty = proj(lon, lat)
            d.line([(tx, ty), (px, py)], fill=(90, 90, 90), width=1)
            d.ellipse([tx - 2, ty - 2, tx + 2, ty + 2], fill=BRICK)
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=BRICK,
                  outline=(255, 255, 255), width=1)
        lbl = str(num)
        tw = text_w(d, lbl, pf)
        d.text((px - tw / 2, py - 6), lbl, font=pf, fill=(255, 255, 255))
    d.text((map_x + 6, map_y + map_h - 13), "EQUIRECTANGULAR PROJECTION",
           font=sans(8, True), fill=NAVY)

    # 6. IN BRIEF
    by = section_head(d, 24, map_y + map_h + 8, "IN BRIEF")
    briefs = [
        "1 KYIV: Ballistic missiles hit the capital on Friday. (Reuters)",
        "2 BEIJING: Kim travelled by armoured train to China. (Reuters)",
        "3 BITCOIN: Bitcoin fell 13.6% to $45,600. (Reports)",
        "4 SEOUL: Defence budget up 7.3% to record 72.66tn won. (Yonhap)",
        "5 PAPUA: 62 dead, 69 injured, 11,111 displaced. (Reuters)",
        "6 HORMUZ: Iran says 3 tankers hit mines; unverified. (Reuters)",
        "7 SYRIA: Israel struck six armed suspects in south. (Reuters)",
        "8 LEBANON: Hezbollah supporters protested nationwide. (Reuters)",
        "9 FORT HOOD: Hasan execution set for 1 p.m. CST today. (Reuters)",
        "10 CLIMATE: El Nino, strongest since 1950, to persist. (WMO)",
        "11 WASHINGTON: Fed seen raising rates 25bp on 9 Dec. (CME)",
        "12 LONDON: Channel 4 board shake-up; three out. (Sky News)",
    ]
    bf = serif(10, False)
    for i, b in enumerate(briefs):
        col, row = divmod(i, 6)
        bx = 24 + col * 492
        d.text((bx, by + row * 14), b, font=bf, fill=INK)
    brief_bottom = by + 6 * 14

    # 7. Markets strip
    mk_y = brief_bottom + 6
    d.rectangle([24, mk_y, W - 24, mk_y + 22], fill=BRICK)
    mk = ("MARKETS   BTC $45,600 -13.6%   BRENT $95.33 +0.6%   "
          "S&P 500 FLAT   NASDAQ -0.5%   DOW +0.6%   YEN 160.67/USD   "
          "10-YR 5.068%")
    mf = sans(10, True)
    d.text((24 + (976 - text_w(d, mk, mf)) / 2, mk_y + 5), mk, font=mf,
           fill=(255, 255, 255))

    # 8. Footer
    fy = mk_y + 30
    foot = ("Sources: Reuters, AP, Yonhap, WMO, CME FedWatch, Sky News. "
            "All figures as reported on 5 December 2026. THE WORLD TODAY "
            "is a hand-drawn news summary. No photograph, no wire image.")
    ff = serif(9, False)
    while text_w(d, foot, ff) > 976 and ff.size > 7:
        ff = serif(ff.size - 1, False)
    d.text(((W - text_w(d, foot, ff)) / 2, fy), foot, font=ff, fill=GREY)

    img.save(OUT, optimize=True)
    data = open(OUT, "rb").read()
    print("entry.png", len(data), "bytes",
          hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    render()
