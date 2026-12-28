"""Batch 3: same look as make.py, with per-video wording, badge and pill.

Usage: python3 batch3.py <folder with source thumbnails> <output folder>
"""
import sys
from PIL import Image, ImageDraw, ImageFilter
from make import BLACK, W, H, font, gradient, stroke_text, emoji

YELLOW = (255, 214, 0)
P = [((180, 20, 40), (40, 0, 20)), ((20, 70, 200), (5, 10, 50)), ((110, 30, 180), (20, 0, 50)),
     ((0, 140, 110), (0, 30, 30)), ((230, 110, 0), (60, 15, 0)), ((200, 0, 120), (40, 0, 30))]


def fit(d, text, size, width, face=BLACK):
    while d.textlength(text, font=font(size, face)) > width:
        size -= 2
    return font(size, face)


def blue_panel(w, h):
    top, bot = (110, 165, 225), (40, 90, 160)
    im = Image.new("RGB", (1, h))
    for y in range(h):
        im.putpixel((0, y), tuple(int(a + (b - a) * y / h) for a, b in zip(top, bot)))
    return im.resize((w, h))


def country_map(src):
    """Redraw the black silhouette alone, without the arrow and the flag that gives the answer away."""
    im = src.crop((80, 180, 620, 625)).convert("L").point(lambda v: 255 if v < 45 else 0)
    ImageDraw.Draw(im).polygon([(345, 335), (540, 335), (540, 445), (345, 445)], fill=0)
    im = im.resize((im.width * 5 // 4, im.height * 5 // 4), Image.LANCZOS)
    out = blue_panel(720, 560)
    mask = Image.new("L", out.size, 0)
    mask.paste(im, ((720 - im.width) // 2, (560 - im.height) // 2))
    out.paste("white", mask=mask.filter(ImageFilter.MaxFilter(13)))
    out.paste("black", mask=mask)
    return out


def letter_tiles(word, cols):
    out = blue_panel(660, 560)
    d = ImageDraw.Draw(out)
    s, gap = 160, 18
    rows = len(word) // cols
    x0, y0 = (660 - cols * s - (cols - 1) * gap) // 2, (560 - rows * s - (rows - 1) * gap) // 2
    for i, ch in enumerate(word):
        x, y = x0 + i % cols * (s + gap), y0 + i // cols * (s + gap)
        d.rounded_rectangle([x, y + 8, x + s, y + s + 8], 24, fill=(15, 40, 90))
        d.rounded_rectangle([x, y, x + s, y + s], 24, fill="white")
        d.text((x + s / 2, y + s / 2), ch, font=font(124), fill=(20, 70, 200), anchor="mm")
    return out


def make(g, lines, badge, pill, out, colors, magnifier=True, stretch=1.0, face=BLACK):
    scale = min(720 / g.width, 560 / (g.height * stretch))
    g = g.resize((int(g.width * scale), int(g.height * stretch * scale)), Image.LANCZOS)
    g = g.filter(ImageFilter.UnsharpMask(radius=2, percent=80))
    bg = gradient(*colors)
    x0, y0 = 40, (H - g.height) // 2
    box = [x0 - 10, y0 - 10, x0 + g.width + 10, y0 + g.height + 10]
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([box[0] + 18, box[1] + 24, box[2] + 18, box[3] + 24], 24, fill=(0, 0, 0, 160))
    bg = Image.alpha_composite(bg, sh.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(bg)
    bg.paste(g, (x0, y0))
    d.rounded_rectangle(box, 22, outline=YELLOW, width=12)
    if magnifier:
        bg.alpha_composite(emoji("\U0001F50D", 130), (x0 - 30 if magnifier == "left" else x0 + g.width - 70, y0 + g.height - 80))
    rx = x0 + g.width + 45
    cx, room = (rx + W) // 2, W - rx - 45
    for (text, size, fill), y in zip(lines, (150, 262, 365)):
        stroke_text(d, (cx, y), text, fit(d, text, size, room, face), fill, anchor="mm")
    by, r = 500, 78
    d.ellipse([cx - r - 6, by - r - 6, cx + r + 6, by + r + 6], fill="black")
    d.ellipse([cx - r, by - r, cx + r, by + r], fill=(230, 30, 40))
    big, small = badge
    stroke_text(d, (cx, by - (10 if small else 0)), big, fit(d, big, 92 if small else 120, 120), "white", stroke=4, anchor="mm")
    if small:
        stroke_text(d, (cx, by + 48), small, font(30), "white", stroke=3, anchor="mm")
    pf = fit(d, pill, 46, room - 30, face)
    tw = d.textlength(pill, font=pf)
    d.rounded_rectangle([cx - tw / 2 - 22, 605, cx + tw / 2 + 22, 681], 18, fill=YELLOW, outline="black", width=5)
    d.text((cx, 643), pill, font=pf, fill="black", anchor="mm")
    bg.convert("RGB").save(out, "JPEG", quality=92)


def words(a, b, c):
    return [(a, 108, "white"), (b, 92, YELLOW), (c, 108, "white")]


ODD = words("FIND", "THE ODD", "ONE!")
MISSING = words("WHICH", "NUMBER IS", "MISSING?")
Q = ("?", "")
SEC3 = ("3", "SEC")

# video id: (crop box, or a function that draws the panel; words; badge; pill; extra options)
JOBS = {
    "MJTBg1Sd8HU": (country_map, words("WHICH", "COUNTRY", "IS THIS?"), ("99", "MAPS"), "MAP QUIZ", {"magnifier": False}),
    "cmejK9SiNw8": ((67, 132, 1217, 585), MISSING, ("25", "BOXES"), "SCHULTE TABLE", {"stretch": 1.75, "magnifier": False}),
    "JBJvu8XeCJ8": ((8, 146, 728, 536), words("GUESS", "THE LOGO", "FAST!"), SEC3, "LOGO QUIZ", {"magnifier": False, "stretch": 1.15}),
    "fE4Yi1684DM": ((266, 143, 1005, 593), words("WHO", "ARE", "THEY?"), Q, "DISNEY QUIZ", {"magnifier": False}),
    "2EhX_tuoMU8": (lambda s: letter_tiles("TINAARGEN", 3), words("WHICH", "COUNTRY", "IS THIS?"), Q, "WORD QUIZ", {"magnifier": False}),
    "1ErHZTF3gKk": ((194, 244, 780, 622), ODD, Q, "EYE TEST", {}),
    "5CTiRDU7oOU": ((45, 255, 461, 555), ODD, Q, "BRAIN GAMES", {}),
    "kKjYXWIykms": ((57, 129, 588, 498), ODD, Q, "BRAIN GAMES", {}),
    "FTxwhTEKyNE": ((447, 180, 1203, 653), ODD, Q, "BRAIN GAMES", {}),
    "V8fkks-SXYQ": ((48, 180, 713, 667), words("FIND", "ALL THE", "ODDS!"), Q, "BRAIN GAMES", {}),
    "bCZtuujESJU": ((52, 146, 672, 670), words("FIND", "THE ODD", "NUMBER!"), Q, "BRAIN GAMES", {}),
    "gX3WGj4xe_w": ((553, 138, 1250, 695), ODD, Q, "BRAIN GAMES", {}),
    "GrMu3J2Iafo": ((86, 124, 1190, 558), MISSING, ("25", "BOXES"), "SCHULTE TABLE", {"stretch": 1.75, "magnifier": False}),
    "45wlp94E_jg": ((139, 146, 1139, 524), MISSING, ("25", "BOXES"), "SCHULTE TABLE", {"stretch": 1.75, "magnifier": False}),
}

if __name__ == "__main__":
    src_dir, out_dir = sys.argv[1:3]
    for i, (vid, (panel, lines, badge, pill, opts)) in enumerate(JOBS.items()):
        src = Image.open(f"{src_dir}/{vid}.jpg").convert("RGB")
        g = panel(src) if callable(panel) else src.crop(panel)
        make(g, lines, badge, pill, f"{out_dir}/{vid}.jpg", P[i % len(P)], **opts)
