import sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1280, 720
BLACK = "/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

def font(sz, path=BLACK):
    return ImageFont.truetype(path, sz)

def gradient(c1, c2):
    bg = Image.new("RGB", (W, H), c1)
    px = bg.load()
    for y in range(H):
        for x in range(W):
            t = min(1, math.hypot(x - 380, y - 360) / 1000)
            px[x, y] = tuple(int(c1[i] * (1 - t) + c2[i] * t) for i in range(3))
    # light rays
    rays = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(rays)
    cx, cy = 380, 360
    for k in range(0, 360, 20):
        a1, a2 = math.radians(k), math.radians(k + 8)
        d.polygon([(cx, cy), (cx + 1600 * math.cos(a1), cy + 1600 * math.sin(a1)),
                   (cx + 1600 * math.cos(a2), cy + 1600 * math.sin(a2))], fill=(255, 255, 255, 18))
    bg = Image.alpha_composite(bg.convert("RGBA"), rays)
    return bg

def stroke_text(d, xy, text, f, fill, stroke=10, sfill="black", anchor="la"):
    d.text(xy, text, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill, anchor=anchor)

def emoji(ch, size):
    f = ImageFont.truetype(EMOJI, 109)
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)

def make(src, crop, label, out, c1, c2, accent=(255, 214, 0)):
    s = Image.open(src).convert("RGB")
    g = s.crop(crop)
    pw, ph = 720, 560
    scale = min(pw / g.width, ph / g.height)
    g = g.resize((int(g.width * scale), int(g.height * scale)), Image.LANCZOS)
    g = g.filter(ImageFilter.UnsharpMask(radius=2, percent=80))
    bg = gradient(c1, c2)
    # panel with shadow + white frame
    x0, y0 = 40, (H - g.height) // 2 + 20
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0 + 8, y0 + 14, x0 + g.width + 28, y0 + g.height + 34], 24, fill=(0, 0, 0, 160))
    bg = Image.alpha_composite(bg, sh.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(bg)
    d.rounded_rectangle([x0 - 10, y0 - 10, x0 + g.width + 10, y0 + g.height + 10], 22, fill="white")
    d.rounded_rectangle([x0 - 10, y0 - 10, x0 + g.width + 10, y0 + g.height + 10], 22, outline=accent, width=8)
    bg.paste(g, (x0, y0))
    # magnifier emoji over panel corner
    mg = emoji("\U0001F50D", 150)
    bg.alpha_composite(mg, (x0 + g.width - 95, y0 + g.height - 110))
    # right-side text
    rx = x0 + g.width + 45
    cx = (rx + W) // 2
    stroke_text(d, (cx, 150), "FIND", font(108), "white", anchor="mm")
    stroke_text(d, (cx, 262), "THE ODD", font(92), accent, anchor="mm")
    stroke_text(d, (cx, 365), "ONE!", font(108), "white", anchor="mm")
    # 3 sec badge
    bx, by, r = cx, 500, 78
    d.ellipse([bx - r - 6, by - r - 6, bx + r + 6, by + r + 6], fill="black")
    d.ellipse([bx - r, by - r, bx + r, by + r], fill=(230, 30, 40))
    stroke_text(d, (bx, by - 10), "3", font(92), "white", stroke=4, anchor="mm")
    stroke_text(d, (bx, by + 48), "SEC", font(34), "white", stroke=3, anchor="mm")
    # part pill
    pf = font(46)
    tw = d.textlength(label, font=pf)
    px, py = cx - tw / 2 - 22, 605
    d.rounded_rectangle([px, py, px + tw + 44, py + 76], 18, fill=accent, outline="black", width=5)
    d.text((cx, py + 38), label, font=pf, fill="black", anchor="mm")
    # top-left channel tag
    bg.convert("RGB").save(out, "JPEG", quality=92)

if __name__ == "__main__":
    P = [((180,20,40),(40,0,20)), ((20,70,200),(5,10,50)), ((110,30,180),(20,0,50)), ((0,140,110),(0,30,30)), ((230,110,0),(60,15,0)), ((200,0,120),(40,0,30))]
    jobs = [
        ("Ax-9GuK_7wU", (270,200,580,450)),
        ("ZfM11R3n2PI", (270,200,655,500)),
        ("RQAdOMlFf18", (45,163,420,480)),
        ("br8tsuSkbm8", (130,180,470,460)),
        ("L5nDEFmlLeU", (45,190,430,515)),
        ("2V8aU9_ss6g", (280,195,660,470)),
        ("wrLNpxTLyRM", (50,198,440,515)),
        ("wq8IIimZk38", (120,195,520,520)),
        ("XnDmeaNlkHQ", (300,178,660,470)),
        ("9NQbktLq0t8", (100,200,500,500)),
        ("8UNPuiM9UAs", (200,250,640,600)),
    ]
    for i,(vid,crop) in enumerate(jobs):
        c1,c2 = P[i % len(P)]
        make(f"src/{vid}.jpg", crop, "BRAIN GAMES", f"out/{vid}.jpg", c1, c2)
