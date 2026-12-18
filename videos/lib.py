"""Brain Games puzzle video generator: shared drawing, puzzle types, and video assembly."""
import math, os, random, subprocess, wave, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageChops

EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
BLACK = "/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf"
BOLD = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
CJK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
YELLOW = (255, 214, 0)
RED = (230, 30, 40)
GREEN = (30, 190, 80)
SR = 44100


@functools.lru_cache(maxsize=64)
def font(sz, path=BLACK):
    if path == CJK:
        return ImageFont.truetype(path, sz, index=0)
    return ImageFont.truetype(path, sz)


def tfont(sz, text):
    return font(sz, CJK if any(ord(c) > 0x2E80 for c in text) else BLACK)


@functools.lru_cache(maxsize=4096)
def emoji(ch, size, flip=False, rot=0):
    f = ImageFont.truetype(EMOJI, 109)
    im = Image.new("RGBA", (220, 180), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
    im = im.crop(im.getbbox())
    if flip:
        im = ImageOps.mirror(im)
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    s = size / max(im.width, im.height)
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)


@functools.lru_cache(maxsize=4096)
def text_tile(txt, size, color=(30, 30, 60)):
    f = tfont(int(size * 0.62), txt)
    im = Image.new("RGBA", (size * 3, size * 2), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((size * 1.5, size), txt, font=f, fill=color, anchor="mm")
    return im.crop(im.getbbox())


def cell_img(c, size):
    """c = ('e', char, flip, rot) or ('t', text)."""
    if c[0] == "t":
        im = text_tile(c[1], size)
        s = min(1, size / im.width)
        return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS) if s < 1 else im
    return emoji(c[1], size, c[2], c[3])


def visual_diff(a, b, size=96):
    A, B = cell_img(a, size), cell_img(b, size)
    W = max(A.width, B.width); H = max(A.height, B.height)
    ca = Image.new("RGBA", (W, H), (255, 255, 255, 255)); ca.alpha_composite(A, ((W - A.width) // 2, (H - A.height) // 2))
    cb = Image.new("RGBA", (W, H), (255, 255, 255, 255)); cb.alpha_composite(B, ((W - B.width) // 2, (H - B.height) // 2))
    d = np.asarray(ImageChops.difference(ca.convert("RGB"), cb.convert("RGB")), dtype=np.float32)
    return float(d.mean())


# ---------- background & chrome ----------
@functools.lru_cache(maxsize=32)
def sunburst(W, H, c1, c2):
    yy, xx = np.mgrid[0:H, 0:W]
    cx, cy = W / 2, H * 0.52
    t = np.clip(np.hypot(xx - cx, yy - cy) / (max(W, H) * 0.75), 0, 1)[..., None]
    arr = np.array(c1) * (1 - t) + np.array(c2) * t
    ang = (np.degrees(np.arctan2(yy - cy, xx - cx)) + 360) % 20
    arr = arr + (ang < 8)[..., None] * 14
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")


def stroke_text(d, xy, text, size, fill="white", stroke=None, anchor="mm", maxw=None):
    f = tfont(size, text)
    if maxw:
        while d.textlength(text, font=f) > maxw and size > 20:
            size -= 4; f = tfont(size, text)
    d.text(xy, text, font=f, fill=fill, stroke_width=stroke if stroke is not None else max(3, size // 10),
           stroke_fill="black", anchor=anchor)


def pill(d, cx, cy, text, size, bg=YELLOW, fg="black"):
    f = tfont(size, text)
    tw = d.textlength(text, font=f)
    h = size * 1.55
    d.rounded_rectangle([cx - tw / 2 - size * 0.5, cy - h / 2, cx + tw / 2 + size * 0.5, cy + h / 2], int(h * 0.3), fill=bg, outline="black", width=max(3, size // 12))
    d.text((cx, cy), text, font=f, fill=fg, anchor="mm")


class Layout:
    def __init__(self, vertical):
        self.v = vertical
        if vertical:
            self.W, self.H = 1080, 1920
            self.panel = (50, 430, 1030, 1410)
            self.timer = (540, 1590, 125)
            self.brand = (540, 1815)
            self.counter = (540, 95)
        else:
            self.W, self.H = 1920, 1080
            self.panel = (150, 175, 1560, 1045)
            self.timer = (1745, 470, 110)
            self.brand = (1745, 980)
            self.counter = (1745, 245)

    def base(self, pal, header, counter=None, level=None):
        im = sunburst(self.W, self.H, pal[0], pal[1]).copy()
        d = ImageDraw.Draw(im)
        x0, y0, x1, y1 = self.panel
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([x0 + 10, y0 + 16, x1 + 10, y1 + 16], 30, fill=(0, 0, 0, 150))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([x0, y0, x1, y1], 30, fill="white", outline=YELLOW, width=10)
        if self.v:
            lines = header if isinstance(header, (list, tuple)) else [header]
            ys = [250] if len(lines) == 1 else [195, 330]
            for ln, y, col in zip(lines, ys, ["white", YELLOW]):
                stroke_text(d, (540, y), ln, 120, col if len(lines) > 1 else "white", maxw=1000)
            if counter:
                pill(d, *self.counter, counter, 44)
        else:
            h = header if isinstance(header, str) else " ".join(header)
            stroke_text(d, (855, 88), h, 86, "white", maxw=1300)
            if counter:
                pill(d, *self.counter, counter, 40)
            if level:
                pill(d, self.counter[0], self.counter[1] + 95, level[0], 34, bg=level[1], fg="white")
        pill(d, *self.brand, "BRAIN GAMES", 44 if self.v else 36)
        return im

    def timer_img(self, im, n, total):
        im = im.copy(); d = ImageDraw.Draw(im)
        cx, cy, r = self.timer
        d.ellipse([cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8], fill="black")
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(40, 40, 40))
        frac = n / total
        d.pieslice([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * frac, fill=RED)
        d.ellipse([cx - r * 0.72, cy - r * 0.72, cx + r * 0.72, cy + r * 0.72], fill=RED)
        stroke_text(d, (cx, cy - 4), str(n), int(r * 0.95), "white", stroke=5)
        return im

    def answer_badge(self, im, text=None):
        im = im.copy(); d = ImageDraw.Draw(im)
        cx, cy, r = self.timer
        d.ellipse([cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8], fill="black")
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GREEN)
        if text is None:
            pts = [(cx - r * 0.45, cy + r * 0.02), (cx - r * 0.12, cy + r * 0.35), (cx + r * 0.5, cy - r * 0.35)]
            d.line(pts, fill="black", width=int(r * 0.3), joint="curve")
            d.line(pts, fill="white", width=int(r * 0.18), joint="curve")
        else:
            stroke_text(d, (cx, cy - 4), text, int(r * (0.95 if len(text) <= 2 else 0.6)), "white", stroke=5, maxw=r * 1.7)
        return im

    def inner(self, pad=30):
        x0, y0, x1, y1 = self.panel
        return (x0 + pad, y0 + pad, x1 - pad, y1 - pad)


def ring(d, cx, cy, r, color=RED, w=12):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=w)


# ---------- puzzles ----------
class Puzzle:
    secs = 3
    reveal = 2
    header = "FIND THE ODD ONE!"
    def question(self, L, im): raise NotImplementedError
    def answer(self, L, im): raise NotImplementedError


def grid_positions(box, rows, cols):
    x0, y0, x1, y1 = box
    cs = min((x1 - x0) / cols, (y1 - y0) / rows)
    gx = x0 + ((x1 - x0) - cs * cols) / 2
    gy = y0 + ((y1 - y0) - cs * rows) / 2
    return cs, [(gx + cs * (i % cols) + cs / 2, gy + cs * (i // cols) + cs / 2) for i in range(rows * cols)]


class OddOne(Puzzle):
    def __init__(self, base, odd, rows, cols, rng, header=None, secs=3, reveal=2, scale=0.82):
        self.base, self.odd, self.rows, self.cols = base, odd, rows, cols
        self.idx = rng.randrange(rows * cols)
        self.secs, self.reveal, self.scale = secs, reveal, scale
        if header: self.header = header

    def _draw(self, L, im):
        box = L.inner(40)
        cs, pos = grid_positions(box, self.rows, self.cols)
        size = int(cs * self.scale)
        for i, (cx, cy) in enumerate(pos):
            e = cell_img(self.odd if i == self.idx else self.base, size)
            im.alpha_composite(e, (int(cx - e.width / 2), int(cy - e.height / 2)))
        return cs, pos

    def question(self, L, im):
        self._draw(L, im); return im

    def answer(self, L, im):
        cs, pos = self._draw(L, im)
        d = ImageDraw.Draw(im)
        cx, cy = pos[self.idx]
        ring(d, cx, cy, cs * 0.58, RED, max(8, int(cs * 0.08)))
        return L.answer_badge(im)


class Count(Puzzle):
    def __init__(self, target, others, rows, cols, n, rng, header=None, secs=6, reveal=3, fill=0.8):
        self.target, self.rows, self.cols = target, rows, cols
        cells = rows * cols
        filled = rng.sample(range(cells), int(cells * fill))
        tset = set(rng.sample(filled, n))
        self.cells = {}
        for i in filled:
            self.cells[i] = target if i in tset else rng.choice(others)
        self.tset, self.n = tset, n
        self.jit = {i: (rng.uniform(-.12, .12), rng.uniform(-.12, .12), rng.choice([0, 0, 8, -8])) for i in filled}
        self.secs, self.reveal = secs, reveal
        self.header = header or "HOW MANY?"

    def _draw(self, L, im, mark=False):
        x0, y0, x1, y1 = L.inner(30)
        # target legend
        leg = emoji(self.target, 120 if L.v else 100)
        d = ImageDraw.Draw(im)
        if L.v:
            im.alpha_composite(leg, (540 - leg.width - 20, y0 + 5)); stroke_text(d, (540 + 90, y0 + 65), "= ?", 90, YELLOW, stroke=6)
            box = (x0, y0 + 150, x1, y1)
        else:
            im.alpha_composite(leg, (x0 + 20, y0 + 10)); stroke_text(d, (x0 + 210, y0 + 62), "= ?", 80, YELLOW, stroke=6)
            box = (x0, y0 + 130, x1, y1)
        cs, pos = grid_positions(box, self.rows, self.cols)
        size = int(cs * 0.78)
        for i, ch in self.cells.items():
            jx, jy, r = self.jit[i]
            e = emoji(ch, size, False, r)
            cx, cy = pos[i]; cx += jx * cs; cy += jy * cs
            im.alpha_composite(e, (int(cx - e.width / 2), int(cy - e.height / 2)))
            if mark and i in self.tset:
                ring(d, cx, cy, cs * 0.52, GREEN, max(6, int(cs * 0.07)))
        return im

    def question(self, L, im): return self._draw(L, im)
    def answer(self, L, im): return L.answer_badge(self._draw(L, im, True), str(self.n))


def draw_tokens(im, tokens, cx, cy, h):
    """tokens: list of str; emoji tokens start with 'E:'."""
    d = ImageDraw.Draw(im)
    f = font(int(h * 0.8))
    parts = []
    for t in tokens:
        if t.startswith("E:"):
            e = emoji(t[2:], int(h)); parts.append(("e", e, e.width))
        else:
            parts.append(("t", t, d.textlength(t, font=f)))
    gap = h * 0.18
    tw = sum(p[2] for p in parts) + gap * (len(parts) - 1)
    x = cx - tw / 2
    for kind, v, w in parts:
        if kind == "e":
            im.alpha_composite(v, (int(x), int(cy - v.height / 2)))
        else:
            d.text((x + w / 2, cy), v, font=f, fill=(25, 25, 60), anchor="mm")
        x += w + gap


class EmojiMath(Puzzle):
    def __init__(self, syms, rng, level=1, header=None, secs=10, reveal=4):
        a, b, c = syms
        if level == 1:
            va, vb = rng.randint(2, 9), rng.randint(2, 9)
            self.lines = [[f"E:{a}", "+", f"E:{a}", "=", str(2 * va)], [f"E:{a}", "+", f"E:{b}", "=", str(va + vb)],
                          [f"E:{b}", "+", f"E:{a}", "+", f"E:{b}", "=", "?"]]
            self.ans = 2 * vb + va
        elif level == 2:
            va, vb = rng.randint(3, 12), rng.randint(4, 9); vc = rng.randint(2, vb - 1)
            self.lines = [[f"E:{a}", "+", f"E:{a}", "+", f"E:{a}", "=", str(3 * va)], [f"E:{a}", "+", f"E:{b}", "+", f"E:{b}", "=", str(va + 2 * vb)],
                          [f"E:{b}", "-", f"E:{c}", "=", str(vb - vc)], [f"E:{c}", "+", f"E:{a}", "\u00d7", f"E:{b}", "=", "?"]]
            self.ans = vc + va * vb
        else:
            vb, vc = rng.randint(2, 6), rng.randint(2, 5); va = rng.randint(max(4, (vb * vc) // 2 + 1), 15)
            self.lines = [[f"E:{a}", "+", f"E:{a}", "+", f"E:{a}", "=", str(3 * va)], [f"E:{a}", "+", f"E:{b}", "\u00d7", f"E:{b}", "=", str(va + vb * vb)],
                          [f"E:{b}", "\u00d7", f"E:{c}", "-", f"E:{c}", "=", str(vb * vc - vc)], [f"E:{a}", "-", f"E:{c}", "\u00d7", f"E:{b}", "+", f"E:{a}", "=", "?"]]
            self.ans = va - vc * vb + va
        self.secs, self.reveal = secs, reveal
        self.header = header or "SOLVE IT!"

    def _draw(self, L, im, show=False):
        x0, y0, x1, y1 = L.inner(30)
        n = len(self.lines)
        h = min((y1 - y0) / (n + 0.6) * 0.62, 120 if not L.v else 105)
        for i, ln in enumerate(self.lines):
            cy = y0 + (y1 - y0) * (i + 0.5) / n
            toks = [str(self.ans) if (show and t == "?") else t for t in ln]
            draw_tokens(im, toks, (x0 + x1) / 2, cy, h)
        return im

    def question(self, L, im): return self._draw(L, im)
    def answer(self, L, im): return L.answer_badge(self._draw(L, im, True), str(self.ans))


class Sequence(Puzzle):
    def __init__(self, nums, ans, header=None, secs=10, reveal=4):
        self.nums, self.ans = nums, ans
        self.secs, self.reveal = secs, reveal
        self.header = header or "WHAT COMES NEXT?"

    def _draw(self, L, im, show=False):
        x0, y0, x1, y1 = L.inner(40)
        d = ImageDraw.Draw(im)
        items = [str(n) for n in self.nums] + [str(self.ans) if show else "?"]
        if L.v:
            rows = [items[:3], items[3:]]
        else:
            rows = [items]
        for ri, row in enumerate(rows):
            cy = y0 + (y1 - y0) * (ri + 0.5) / len(rows)
            bw = (x1 - x0) / len(row)
            for i, t in enumerate(row):
                cx = x0 + bw * (i + 0.5)
                last = (ri == len(rows) - 1 and i == len(row) - 1)
                col = GREEN if (last and show) else (RED if last else (40, 60, 200))
                r = min(bw * 0.42, 130)
                d.rounded_rectangle([cx - r, cy - r, cx + r, cy + r], 28, fill=col, outline="black", width=6)
                stroke_text(d, (cx, cy), t, int(r * (0.9 if len(t) <= 2 else 0.62 if len(t) == 3 else 0.48)), "white", stroke=4)
        return im

    def question(self, L, im): return self._draw(L, im)
    def answer(self, L, im): return L.answer_badge(self._draw(L, im, True), str(self.ans))


class Differences(Puzzle):
    def __init__(self, pool, rng, n=3, header=None, secs=12, reveal=4, k=5):
        self.k = k
        cells = rng.sample(range(k * k), int(k * k * 0.72))
        self.left = {i: (rng.choice(pool), rng.uniform(-.15, .15), rng.uniform(-.15, .15)) for i in cells}
        self.right = dict(self.left)
        self.changed = rng.sample(cells, n)
        for j, i in enumerate(self.changed):
            ch, jx, jy = self.left[i]
            kind = j % 3
            if kind == 0:
                self.right[i] = None
            elif kind == 1:
                self.right[i] = (rng.choice([p for p in pool if p != ch]), jx, jy)
            else:
                self.right[i] = ("FLIP:" + ch, jx, jy)
        self.secs, self.reveal = secs, reveal
        self.header = header or "FIND 3 DIFFERENCES"

    def _boxes(self, L):
        x0, y0, x1, y1 = L.inner(25)
        if L.v:
            m = (y0 + y1) / 2
            return [(x0 + 40, y0, x1 - 40, m - 12), (x0 + 40, m + 12, x1 - 40, y1)]
        m = (x0 + x1) / 2
        return [(x0, y0 + 80, m - 15, y1 - 80), (m + 15, y0 + 80, x1, y1 - 80)]

    def _draw(self, L, im, show=False):
        d = ImageDraw.Draw(im)
        for side, box in zip([self.left, self.right], self._boxes(L)):
            d.rounded_rectangle(box, 20, fill=(235, 245, 255), outline=(40, 60, 200), width=5)
            cs, pos = grid_positions((box[0] + 10, box[1] + 10, box[2] - 10, box[3] - 10), self.k, self.k)
            for i, v in side.items():
                cx, cy = pos[i]
                if v is not None:
                    ch, jx, jy = v
                    flip = ch.startswith("FLIP:")
                    e = emoji(ch[5:] if flip else ch, int(cs * 0.85), flip)
                    im.alpha_composite(e, (int(cx + jx * cs - e.width / 2), int(cy + jy * cs - e.height / 2)))
                if show and i in self.changed:
                    jx, jy = self.left[i][1], self.left[i][2]
                    ring(d, cx + jx * cs, cy + jy * cs, cs * 0.5, RED, 8)
        return im

    def question(self, L, im): return self._draw(L, im)
    def answer(self, L, im): return L.answer_badge(self._draw(L, im, True))


class FlagQuiz(Puzzle):
    def __init__(self, flag, options, correct, header=None, secs=4, reveal=2):
        self.flag, self.options, self.correct = flag, options, correct
        self.secs, self.reveal = secs, reveal
        self.header = header or "GUESS THE COUNTRY"

    def _draw(self, L, im, show=False):
        x0, y0, x1, y1 = L.inner(40)
        d = ImageDraw.Draw(im)
        mid = y0 + (y1 - y0) * 0.45
        e = emoji(self.flag, int(min(x1 - x0, mid - y0) * 0.85))
        im.alpha_composite(e, (int((x0 + x1) / 2 - e.width / 2), int((y0 + mid) / 2 - e.height / 2)))
        oh = (y1 - mid) / 4
        for i, o in enumerate(self.options):
            cy = mid + oh * (i + 0.5)
            col = GREEN if (show and i == self.correct) else (40, 60, 200)
            d.rounded_rectangle([x0 + 40, cy - oh * 0.4, x1 - 40, cy + oh * 0.4], 22, fill=col, outline="black", width=5)
            stroke_text(d, ((x0 + x1) / 2, cy), f"{'ABCD'[i]}. {o}", int(oh * 0.42), "white", stroke=4, maxw=(x1 - x0) - 120)
        return im

    def question(self, L, im): return self._draw(L, im)
    def answer(self, L, im): return L.answer_badge(self._draw(L, im, True))


# ---------- audio ----------
def tone(freq, dur, vol=0.35, decay=18):
    t = np.arange(int(SR * dur)) / SR
    return (np.sin(2 * np.pi * freq * t) * np.exp(-t * decay) * vol).astype(np.float32)


TICK = tone(1200, 0.08, 0.25, 40)
TOCK = tone(900, 0.08, 0.25, 40)
DING = np.concatenate([tone(880, 0.18, 0.35, 6), tone(1320, 0.5, 0.35, 5)])
WHOOSH = (np.random.default_rng(1).standard_normal(int(SR * 0.35)) * np.linspace(0, 1, int(SR * 0.35)) ** 2 * 0.08).astype(np.float32)


# ---------- assembly ----------
class Video:
    def __init__(self, name, vertical, pal, outdir):
        self.L = Layout(vertical)
        self.name, self.pal = name, pal
        self.dir = os.path.join(outdir, name + "_frames")
        os.makedirs(self.dir, exist_ok=True)
        self.seq = []  # (path, dur)
        self.events = []  # (t, sound)
        self.t = 0.0
        self.chapters = []

    def _save(self, im):
        p = os.path.join(self.dir, f"{len(self.seq):05d}.png")
        im.convert("RGB").save(p, compress_level=1)
        return p

    def still(self, im, dur, sound=None):
        if sound is not None: self.events.append((self.t, sound))
        self.seq.append((self._save(im), dur)); self.t += dur

    def card(self, lines, dur, sub=None, emoji_ch=None):
        L = self.L
        im = sunburst(L.W, L.H, self.pal[0], self.pal[1]).copy()
        d = ImageDraw.Draw(im)
        n = len(lines)
        step = 190 if L.v else 150
        y = L.H / 2 - step * (n - 1) / 2 - (80 if emoji_ch else 0)
        for i, ln in enumerate(lines):
            stroke_text(d, (L.W / 2, y + i * step), ln, 150 if L.v else 130, [ "white", YELLOW][i % 2], maxw=L.W - 120)
        if emoji_ch:
            e = emoji(emoji_ch, 260 if L.v else 200)
            im.alpha_composite(e, (int(L.W / 2 - e.width / 2), int(y + n * step - 40)))
        if sub:
            pill(d, L.W / 2, L.H - (260 if L.v else 120), sub, 56 if L.v else 48)
        self.still(im, dur, WHOOSH)

    def puzzle(self, p, counter=None, level=None):
        L = self.L
        base = L.base(self.pal, p.header, counter, level)
        q = p.question(L, base.copy())
        for n in range(p.secs, 0, -1):
            self.still(L.timer_img(q, n, p.secs), 1.0, TICK if n % 2 else TOCK)
        a = p.answer(L, base.copy())
        self.still(a, p.reveal, DING)

    def chapter(self, title):
        self.chapters.append((self.t, title))

    def render(self, out):
        lst = os.path.join(self.dir, "list.txt")
        with open(lst, "w") as f:
            for p, d in self.seq:
                f.write(f"file '{p}'\nduration {d}\n")
            f.write(f"file '{self.seq[-1][0]}'\n")
        audio = np.zeros(int(SR * (self.t + 0.5)), np.float32)
        for t, s in self.events:
            i = int(t * SR); audio[i:i + len(s)] += s[:len(audio) - i]
        audio = np.clip(audio, -1, 1)
        wav = os.path.join(self.dir, "audio.wav")
        with wave.open(wav, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((audio * 32767).astype(np.int16).tobytes())
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav,
                        "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-tune", "stillimage",
                        "-crf", "20", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", out], check=True)
        return out


def ts(t):
    t = int(t); return f"{t // 60:02d}:{t % 60:02d}"
