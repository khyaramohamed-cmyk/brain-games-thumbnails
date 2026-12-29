"""Batch 2 of Shorts (Jan 4-17 2027): "10 puzzles in 30 seconds".
Puzzles 1-9 are find-the-odd-one-out with the answer shown. Puzzle 10 is a counting
puzzle whose answer is NEVER shown: viewers comment it. Ends with a subscribe call.
Usage: OUT=dir python3 build2.py [name ...]"""
import sys, os, json, random
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

OUT = os.environ.get("OUT", "/tmp/bg2")
os.makedirs(OUT, exist_ok=True)
E = lambda ch, flip=False, rot=0: ("e", ch, flip, rot)
T = lambda t: ("t", t)

BLUE = ((20, 80, 210), (5, 10, 50)); PURPLE = ((120, 30, 190), (20, 0, 50))
ORANGE = ((230, 110, 0), (60, 15, 0)); PINK = ((200, 0, 120), (40, 0, 30))
GREENP = ((0, 140, 80), (0, 30, 20)); REDP = ((200, 20, 40), (50, 0, 15))
TEAL = ((0, 140, 160), (0, 25, 40)); INDIGO = ((60, 50, 200), (10, 5, 45))

TXT = {
    "en": dict(head=["10 PUZZLES", "30 SECONDS"], last=["LAST ONE:", "HOW MANY?"], cta=["COMMENT", "YOUR ANSWER!"], sub="SUBSCRIBE"),
    "es": dict(head=["10 ACERTIJOS", "30 SEGUNDOS"], last=["EL ÚLTIMO:", "¿CUÁNTOS HAY?"], cta=["COMENTA", "TU RESPUESTA"], sub="SUSCRÍBETE"),
    "ja": dict(head=["10問クイズ", "30秒"], last=["最後の問題", "いくつある？"], cta=["答えを", "コメント！"], sub="チャンネル登録"),
}


class OpenCount(Puzzle):
    """Counting puzzle with no answer screen. Cells are emoji or text."""
    def __init__(self, target, others, n, rng, rows=6, cols=5, fill=0.93):
        self.target, self.rows, self.cols, self.n = target, rows, cols, n
        filled = rng.sample(range(rows * cols), int(rows * cols * fill))
        t = set(rng.sample(filled, n))
        self.cells = {i: target if i in t else rng.choice(others) for i in filled}

    def question(self, L, im):
        x0, y0, x1, y1 = L.inner(30)
        leg = cell_img(self.target, 120)
        im.alpha_composite(leg, (int(540 - leg.width - 20), int(y0 + 65 - leg.height / 2)))
        stroke_text(ImageDraw.Draw(im), (630, y0 + 65), "= ?", 90, YELLOW, stroke=6)
        cs, pos = grid_positions((x0, y0 + 150, x1, y1), self.rows, self.cols)
        for i, c in self.cells.items():
            e = cell_img(c, int(cs * 0.8))
            im.alpha_composite(e, (int(pos[i][0] - e.width / 2), int(pos[i][1] - e.height / 2)))
        return im


def sub_button(im, text):
    """Red subscribe button between the panel and the Shorts interface area."""
    d = ImageDraw.Draw(im)
    f = tfont(84, text); tw = d.textlength(text, font=f)
    cx, cy, h, bell = 540, 1530, 150, 96
    w = tw + bell + 130
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 40, fill=RED, outline="white", width=8)
    d.text((cx - bell / 2 - 10, cy), text, font=f, fill="white", anchor="mm")
    b = emoji("🔔", bell)
    im.alpha_composite(b, (int(cx + w / 2 - 45 - b.width), int(cy - b.height / 2)))
    return im


# name: (lang, palette, 9 odd pairs, (target, lookalikes, count))
P = lambda s: [tuple(E(c) for c in p.split("|")) for p in s.split()]
X = lambda s: [tuple(T(c) for c in p.split("|")) for p in s.split()]
S = {
 "N01_animals": ("en", BLUE, P("🐶|🐺 🐱|🐯 🐰|🐹 🐻|🐨 🐸|🐢 🐔|🐤 🐑|🐐 🐎|🦓 🐬|🐳"), (E("🐱"), [E("😺"), E("🐯"), E("🦊")], 9)),
 "N02_food": ("en", ORANGE, P("🍎|🍅 🍔|🥪 🍩|🥯 🍋|🍊 🍒|🍓 🍪|🥠 🧁|🍰 🍕|🧀 🍞|🥐"), (E("🍎"), [E("🍅"), E("🍓"), E("🍒")], 8)),
 "N03_faces": ("en", PURPLE, P("😀|😃 😁|😆 😍|🥰 🙂|🙃 😮|😲 😐|😑 😢|😥 🤓|😎 😴|😌"), (E("😀"), [E("😃"), E("😄"), E("😁")], 7)),
 "N04_es_animales": ("es", GREENP, P("🦁|🐯 🐭|🐹 🐧|🐦 🐷|🐽 🐵|🙈 🐊|🦎 🦋|🐝 🐘|🦏 🐪|🐫"), (E("🐵"), [E("🙈"), E("🙉"), E("🙊")], 8)),
 "N05_letters": ("en", INDIGO, X("O|Q E|F M|N 8|B 6|9 5|S 2|Z P|R C|G"), (T("6"), [T("9"), T("8"), T("0")], 9)),
 "N06_sports": ("en", TEAL, P("⚽|🏀 🏈|🏉 🥇|🥈 🎾|🥎 🏓|🏸 🚗|🚙 🚌|🚎 🚲|🛵 ⛵|🚤"), (E("⚽"), [E("🏐"), E("🏀"), E("⚾")], 10)),
 "N07_ja_doubutsu": ("ja", PINK, P("🐶|🦊 🐼|🐨 🐰|🐭 🍣|🍤 🍙|🍘 🐟|🐠 🌸|🌺 🐻|🐹 🦆|🐦"), (E("🐼"), [E("🐨"), E("🐻"), E("🐻‍❄️")], 9)),
 "N08_winter": ("en", BLUE, P("⛄|☃️ 🧤|🧦 🧣|🧥 ❄️|💠 🐧|🐤 🌨️|🌧️ 🎿|🏂 ☕|🍵 🌲|🎄"), (E("⛄"), [E("☃️"), E("🐧"), E("❄️")], 8)),
 "N09_flags": ("en", REDP, P("🇧🇷|🇵🇹 🇯🇵|🇧🇩 🇮🇹|🇲🇽 🇫🇷|🇳🇱 🇮🇪|🇨🇮 🇮🇩|🇵🇱 🇦🇺|🇳🇿 🇳🇴|🇮🇸 🇸🇪|🇫🇮"), (E("🇮🇹"), [E("🇮🇪"), E("🇲🇽"), E("🇫🇷")], 8)),
 "N10_hearts": ("en", PINK, P("❤️|🧡 💙|💜 🔴|🟠 🟦|🟪 ⭐|🌟 💚|💛 🔵|🟣 💖|💗 🤍|🩶"), (E("❤️"), [E("🧡"), E("💖"), E("💗")], 9)),
 "N11_es_comida": ("es", REDP, P("🍇|🫐 🍉|🍓 🌮|🌯 🍦|🍨 🥑|🍐 🍟|🍿 🥕|🌶️ 🍌|🌽 🍍|🥭"), (E("🌶️"), [E("🥕"), E("🍓"), E("🍅")], 9)),
 "N12_objects": ("en", GREENP, P("⏰|🕐 📱|📲 🔑|🗝️ 📕|📗 🔒|🔓 💡|🔦 🎸|🎻 ✏️|🖍️ 📷|📸"), (E("🔒"), [E("🔓"), E("🔐"), E("🔑")], 9)),
 "N13_ja_kanji": ("ja", INDIGO, X("大|犬 日|目 人|入 牛|午 鳥|烏 木|本 王|玉 土|士 未|末"), (T("犬"), [T("大"), T("太")], 8)),
 "N14_hard": ("en", ((60, 60, 70), (5, 5, 10)), None, (E("🌕"), [E("🌝"), E("🟡"), E("🪙")], 9)),
}
GRIDS = [(5, 4)] * 3 + [(7, 6)] * 3 + [(8, 7)] * 3


def pairs_for(name):
    ps = S[name][2]
    if ps is None:  # hard edition: mirrored or tilted twins
        ps = [(E(c), E(c, True)) for c in "🐘🦒🐢🚗🐌"] + [(E(c), E(c, False, r)) for c, r in (("🍕", 35), ("🍌", 40), ("🚀", 40), ("🎸", 40))]
    return sorted(ps, key=lambda p: -visual_diff(*p))


def build(name):
    rng = random.Random(name)
    lang, pal, _, (tgt, oth, n) = S[name]
    tx = TXT[lang]
    v = Video(name, True, pal, OUT); L = v.L
    log = []
    for i, (a, b) in enumerate(pairs_for(name)):
        if rng.random() < .5: a, b = b, a
        r, c = GRIDS[i]
        p = OddOne(a, b, r, c, rng, header=tx["head"], secs=2, scale=0.82)
        base = L.base(pal, tx["head"], f"{i + 1}/10")
        q = p.question(L, base.copy())
        for k in (2, 1): v.still(L.timer_img(q, k, 2), 1.0, TICK if k % 2 else TOCK)
        v.still(p.answer(L, base.copy()), 0.7, DING)
        log.append(dict(odd=b, base=a, row=p.idx // c + 1, col=p.idx % c + 1, diff=round(visual_diff(a, b), 1)))
    p = OpenCount(tgt, oth, n, rng)
    base = L.base(pal, tx["last"], "10/10")
    q = p.question(L, base)
    for k in (3, 2, 1): v.still(L.timer_img(q, k, 3), 1.0, TICK if k % 2 else TOCK)
    # same puzzle stays on screen; no answer, only the comment + subscribe call
    end = p.question(L, L.base(pal, tx["cta"], "10/10"))
    v.still(sub_button(end, tx["sub"]), 2.7, WHOOSH)
    assert sum(c == tgt for c in p.cells.values()) == n
    path = os.path.join(OUT, name + ".mp4"); v.render(path)
    return name, dict(duration=round(v.t, 2), last_answer=n, last_diff=[round(visual_diff(tgt, o), 1) for o in oth], puzzles=log)


if __name__ == "__main__":
    names = sys.argv[1:] or list(S)
    with Pool(4) as pool: res = dict(pool.map(build, names))
    json.dump(res, open(os.path.join(OUT, "answers.json"), "w"), indent=1, ensure_ascii=False)
    for n, r in res.items(): print(n, r["duration"], r["last_answer"], r["last_diff"], [(p["base"][1] + p["odd"][1], p["diff"]) for p in r["puzzles"]])
