"""Batch 5: memory games, Schulte tables and scrambled country names.

Usage: python3 batch5.py <folder with source thumbnails> <output folder>
The Japanese thumbnail needs the fonts-noto-cjk package.
"""
import sys
from PIL import Image, ImageDraw
from batch3 import P, Q, SEC3, make, words
from make import font

CJK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
MEM = "MEMORY GAME"
REMEMBER = words("CAN YOU", "REMEMBER", "THEM ALL?")
MEMORIZE = words("MEMORIZE", "THEM", "FAST!")
TEST = words("TEST", "YOUR", "MEMORY!")

# video id: (crop box, words, badge, pill, extra options)
MEMORY = {
    "KRSCNj7uDkc": ((30, 128, 462, 558), REMEMBER, Q, MEM, {}),
    "3hFE52BXf78": ((30, 128, 462, 558), MEMORIZE, Q, MEM, {}),
    "EdKmQK2ghnE": ((30, 128, 462, 558), TEST, Q, MEM, {}),
    "Q3b39IaUghA": ((30, 128, 462, 558), REMEMBER, Q, "FOOD EDITION", {}),
    "BNQkguU5c6k": ((10, 130, 850, 712), MEMORIZE, Q, "HARD LEVEL", {}),
    "8gJFeG-aB9Q": ((116, 174, 908, 640), TEST, Q, MEM, {}),
    "6T7gLLvqdmc": ((70, 156, 840, 650), words("いくつ", "覚えて", "いる？"), Q, "記憶ゲーム", {"face": CJK}),
    "oYmw0DNh0K0": ((96, 166, 920, 656), REMEMBER, Q, MEM, {}),
    "SsyNa7pqhYc": ((436, 144, 1168, 656), MEMORIZE, Q, "HARD LEVEL", {}),
    "N7MP5tAvjl8": ((74, 148, 834, 570), TEST, Q, "FOOD EDITION", {}),
    "nLpm6otdPww": ((78, 178, 928, 616), MEMORIZE, Q, "CAR EDITION", {}),
    "KQNt0JRH74M": ((98, 176, 950, 642), REMEMBER, Q, MEM, {}),
}

# video id: crop box
SCHULTE = {
    "bka6mvLI5cg": (100, 120, 1220, 543),
    "s1LilzHdfP8": (68, 114, 1208, 544),
    "9DeAJxfPAgo": (68, 116, 1208, 558),
    "gOeBrefzW_8": (104, 106, 1172, 554),
    "_mQa-QvNOFQ": (68, 116, 1208, 560),
    "Pdk_3yEL4IY": (68, 114, 1208, 544),
    "uO84zc0qgm8": (68, 116, 1208, 558),
    "rYLXEc9kIco": (68, 132, 1208, 556),
    "7FdA0SOa0gs": (68, 116, 1208, 558),
    "PZQaL7baR-Q": (68, 132, 1208, 556),
}
SCHULTE_WORDS = [words("WHICH", "NUMBER IS", "MISSING?"), words("FIND THE", "MISSING", "NUMBER!"),
                 words("1 TO 25:", "WHAT IS", "MISSING?")]

# video id: (scrambled letters by row, badge, pill)
SCRAMBLED = {
    "apD-Y6YV_VE": ("OCCO MOR", Q, "HARD LEVEL"),
    "LUxlFbX4cYY": ("ECE GRE", Q, "WORD QUIZ"),
    "l4ODmEkNr1U": ("MANY GER", Q, "BRAIN GAMES"),
    "IwxWr0ad79o": ("MRCC OOO", Q, "WORD QUIZ"),
    "KFA_4B4-muM": ("ZIL BRA", Q, "WORD QUIZ"),
    "cOsJEFFxp5k": ("CND AAA", Q, "WORD QUIZ"),
    "feD-4-w2A4Q": ("CEF RAN", Q, "WORD QUIZ"),
    "Z5RfL1_37v0": ("GALS ENE", SEC3, "WORD QUIZ"),
    "UiRJv8agdgM": ("PNM AAA", Q, "EASY LEVEL"),
    "yidF48O_Wfo": ("LES WA", Q, "WORD QUIZ"),
    "iI7hfvIDysY": ("MAIC AJA", SEC3, "WORD QUIZ"),
    "rkYgJyz5Pm8": ("DIA IN", Q, "WORD QUIZ"),
    "N187mIOrs-c": ("NAC HI", Q, "WORD QUIZ"),
    "rhb2ObLSBWE": ("MANY GER", SEC3, "WORD QUIZ"),
    "yO6KEghhkys": ("PAN JA", Q, "WORD QUIZ"),
    "_trDxXizfkw": ("ISIA TUN", Q, "WORD QUIZ"),
    "eOEQtq0unJs": ("ARG INA ENT", SEC3, "WORD QUIZ"),
    "zwm5NSPwGTQ": ("LBEG IMU", Q, "EASY LEVEL"),
    "Yeo5-ovsU_w": ("ROON CAME", Q, "WORD QUIZ"),
    "7SLl8hD6QbY": ("TEDUNI TESSTA", Q, "WORD QUIZ"),
    "tPcUKcvrLPM": ("GALS ENE", Q, "WORD QUIZ"),
    "TNKseSGO7LQ": ("ZIL BRA", Q, "BRAIN GAMES"),
}
SCRAMBLED_WORDS = [words("WHICH", "COUNTRY", "IS THIS?"), words("GUESS", "THE", "COUNTRY!"),
                   words("UNSCRAMBLE", "THE", "COUNTRY!"), words("CAN YOU", "READ THIS", "COUNTRY?")]
# panel, tile, letter, tile edge
TILES = [((52, 120, 200), "white", (20, 70, 200), (15, 40, 90)), ((255, 205, 40), (30, 30, 40), "white", (150, 100, 0)),
         ("white", (225, 35, 45), "white", (120, 10, 20)), ((25, 130, 105), (255, 225, 80), (20, 60, 50), (10, 70, 55)),
         ((70, 45, 140), "white", (110, 30, 180), (35, 15, 80))]


def tiles(text, style):
    back, tile, letter, edge = style
    rows = text.split()
    w, h, gap = 700, 540, 18
    s = min((w - 50) // max(map(len, rows)) - gap, (h - 40) // len(rows) - gap, 190)
    out = Image.new("RGB", (w, h), back)
    d = ImageDraw.Draw(out)
    y = (h - len(rows) * (s + gap) + gap) // 2
    for row in rows:
        x = (w - len(row) * (s + gap) + gap) // 2
        for ch in row:
            d.rounded_rectangle([x, y + 9, x + s, y + s + 9], s // 7, fill=edge)
            d.rounded_rectangle([x, y, x + s, y + s], s // 7, fill=tile)
            d.text((x + s / 2, y + s / 2), ch, font=font(int(s * 0.8)), fill=letter, anchor="mm")
            x += s + gap
        y += s + gap
    return out


if __name__ == "__main__":
    src_dir, out_dir = sys.argv[1:3]

    def source(vid):
        return Image.open(f"{src_dir}/{vid}.jpg").convert("RGB")

    for i, (vid, (crop, lines, badge, pill, opts)) in enumerate(MEMORY.items()):
        make(source(vid).crop(crop), lines, badge, pill, f"{out_dir}/{vid}.jpg", P[i % 6], magnifier=False, **opts)
    for i, (vid, crop) in enumerate(SCHULTE.items()):
        make(source(vid).crop(crop), SCHULTE_WORDS[i % 3], ("25", "BOXES"), "SCHULTE TABLE", f"{out_dir}/{vid}.jpg",
             P[(i + 1) % 6], magnifier=False, stretch=1.8)
    for i, (vid, (text, badge, pill)) in enumerate(SCRAMBLED.items()):
        make(tiles(text, TILES[i % 5]), SCRAMBLED_WORDS[i % 4], badge, pill, f"{out_dir}/{vid}.jpg", P[i % 6], magnifier=False)
