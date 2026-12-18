"""Thumbnails for the 4 long videos, same style as make.py (puzzle panel left, big text right, red badge, BRAIN GAMES pill)."""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from PIL import Image, ImageDraw, ImageFilter

W, H = 1280, 720
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "thumbs")
os.makedirs(OUT, exist_ok=True)


def grid(cells, rows, cols, pw=720, ph=560, scale=0.84):
    g = Image.new("RGBA", (pw, ph), "white")
    cs, pos = grid_positions((10, 10, pw - 10, ph - 10), rows, cols)
    for c, (cx, cy) in zip(cells, pos):
        if c is None: continue
        e = cell_img(c, int(cs * scale))
        g.alpha_composite(e, (int(cx - e.width / 2), int(cy - e.height / 2)))
    return g


def make(g, lines, badge, out, c1, c2, accent=YELLOW):
    bg = sunburst(W, H, c1, c2).copy()
    x0, y0 = 40, (H - g.height) // 2 + 10
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0 + 8, y0 + 14, x0 + g.width + 28, y0 + g.height + 34], 24, fill=(0, 0, 0, 160))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(bg)
    d.rounded_rectangle([x0 - 10, y0 - 10, x0 + g.width + 10, y0 + g.height + 10], 22, fill="white", outline=accent, width=8)
    bg.alpha_composite(g, (x0, y0))
    mg = emoji("\U0001F50D", 150)
    bg.alpha_composite(mg, (x0 + g.width - 95, y0 + g.height - 110))
    cx = (x0 + g.width + 45 + W) // 2
    for (t, col), y in zip(lines, (128, 236, 340)):
        stroke_text(d, (cx, y), t, 108 if col == "white" else 92, col if col != "accent" else accent, maxw=W - (x0 + g.width + 60))
    bx, by, r = cx, 510, 74
    d.ellipse([bx - r - 6, by - r - 6, bx + r + 6, by + r + 6], fill="black")
    d.ellipse([bx - r, by - r, bx + r, by + r], fill=RED)
    stroke_text(d, (bx, by - 10), badge[0], 86 if len(badge[0]) <= 2 else 64, "white", stroke=4)
    stroke_text(d, (bx, by + 46), badge[1], 30, "white", stroke=3)
    pill(d, cx, 643, "BRAIN GAMES", 46, bg=accent)
    bg.convert("RGB").save(out, "JPEG", quality=92)


rng = random.Random(7)
E_ = lambda c, f=False, r=0: ("e", c, f, r)

cells = [E_("🎅")] * 20; cells[13] = E_("🤶")
make(grid(cells, 4, 5), [("FIND", "white"), ("THE ODD", YELLOW), ("SANTA!", "white")], ("3", "SEC"),
     f"{OUT}/L1_xmas_odd100.jpg", (200, 20, 40), (50, 0, 15))

cells = [E_("🎄")] * 20; cells[7] = E_("🌲")
make(grid(cells, 4, 5), [("CAN YOU", "white"), ("GET", YELLOW), ("30/30?", "white")], ("30", "PUZZLES"),
     f"{OUT}/L2_xmas_brain30.jpg", (0, 140, 80), (0, 30, 20))

pool = ["🐱", "🐶", "🐼", "🐰", "🐱", "🐭"]
cells = [E_(rng.choice(pool)) if rng.random() < .85 else None for _ in range(20)]
make(grid(cells, 4, 5), [("HOW", "white"), ("MANY", YELLOW), ("CATS?", "white")], ("40", "PUZZLES"),
     f"{OUT}/L3_count40.jpg", (20, 80, 210), (5, 10, 50))

cells = [("t", "2027")] * 16; cells[10] = ("t", "2021")
make(grid(cells, 4, 4, scale=0.95), [("2027", "white"), ("BRAIN", YELLOW), ("TEST", "white")], ("30", "PUZZLES"),
     f"{OUT}/L4_ny_brain30.jpg", (120, 30, 190), (20, 0, 50))
print("ok")
