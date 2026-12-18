"""Build the 18 videos of the 2-week plan (Dec 21 2026 - Jan 3 2027).
Usage: python3 build.py [name ...]   (no names = all)"""
import sys, os, json, random
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

OUT = os.environ.get("OUT", "/tmp/bgvideos")
os.makedirs(OUT, exist_ok=True)

XMAS = ((200, 20, 40), (50, 0, 15))
GREENP = ((0, 140, 80), (0, 30, 20))
BLUE = ((20, 80, 210), (5, 10, 50))
PURPLE = ((120, 30, 190), (20, 0, 50))
ORANGE = ((230, 110, 0), (60, 15, 0))
PINK = ((200, 0, 120), (40, 0, 30))

E = lambda ch, flip=False, rot=0: ("e", ch, flip, rot)
T = lambda t: ("t", t)

XMAS_PAIRS = [("🎅", "🤶"), ("🎄", "🌲"), ("🍪", "🥠"), ("⭐", "🌟"), ("🔔", "🛎️"), ("🍬", "🍭"), ("🧸", "🐻"),
              ("🦌", "🐐"), ("🧦", "🧤"), ("🎁", "📦"), ("❄️", "💠"), ("⛄", "☃️"), ("🕯️", "🧨"), ("🎀", "🎗️"),
              ("🍷", "🥂"), ("🧣", "🧥"), ("🛷", "🛹"), ("🥛", "🍶")]
XMAS_BASES = ["🎅", "🤶", "🦌", "🧦", "🛷", "🍬", "🧸", "🎄", "🎁", "⛄", "🍪", "🔔", "🧣", "🕯️", "🎀", "🍭"]
NY_PAIRS = [("🎆", "🎇"), ("🎉", "🎊"), ("🥂", "🍷"), ("🍾", "🍶"), ("🕛", "🕐"), ("⏰", "⏱️"), ("🐐", "🐑"),
            ("😀", "😃"), ("😁", "😆"), ("🙂", "🙃"), ("🐱", "😺"), ("🍎", "🍅"), ("🌕", "🌝"), ("🎈", "🪅"),
            ("🥳", "🤩"), ("🍰", "🎂"), ("🌟", "⭐"), ("🎵", "🎶")]
NY_BASES = ["🥳", "🎉", "🍾", "🐐", "🎈", "😀", "🙂", "🐱", "🍎", "⏰", "🎵", "🍰", "🥂", "🎆"]
ANIMALS = ["🐱", "🐶", "🐭", "🐰", "🦊", "🐼", "🐨", "🐯", "🦁", "🐮", "🐷", "🐸", "🐵", "🐔", "🐧", "🐻"]
SIMILAR = {"🐱": ["😺", "😸", "🐯", "🦁"], "🐶": ["🐕", "🦮", "🐺", "🦊"], "🐭": ["🐹", "🐀", "🐁", "🐰"],
           "🐰": ["🐇", "🐭", "🐹"], "🦊": ["🐶", "🐺", "🐯"], "🐼": ["🐨", "🐻", "🐻‍❄️"], "🐸": ["🐢", "🦎", "🐊"],
           "🐷": ["🐽", "🐮", "🐗"], "🐧": ["🐦", "🦆", "🐤"], "🐵": ["🙈", "🙉", "🙊"]}
XMAS_COUNT = {"🦌": ["🐐", "🐪", "🦙"], "🎅": ["🤶", "🧑‍🎄", "⛄"], "🎁": ["📦", "🧧", "🎀"], "🎄": ["🌲", "🌳", "🌴"],
              "⛄": ["☃️", "🎅", "❄️"], "🔔": ["🛎️", "⭐", "🎀"]}
TEXT_ODD = [("O", "Q", 1), ("8", "B", 2), ("E", "F", 1), ("M", "N", 2), ("6", "9", 1), ("W", "VV", 3), ("rn", "m", 3),
            ("l", "I", 3), ("0", "O", 3), ("5", "S", 2), ("2", "Z", 2)]


FLIPPABLE = set("🦌🧦🛷🍭🧣🎅🎉🍾🐐🎵🥳")


def flips_ok(ch):
    return ch in FLIPPABLE


def odd_puzzle(rng, level, pairs, bases, vertical, header=None, secs=None, reveal=None):
    grid = {False: {1: (4, 6), 2: (6, 8), 3: (7, 10)}, True: {1: (5, 4), 2: (7, 6), 3: (8, 7)}}[vertical][level]
    if level < 3:
        a, b = rng.choice(pairs)
        if rng.random() < .5: a, b = b, a
        base, odd = E(a), E(b)
    else:
        while True:
            ch = rng.choice(bases)
            if rng.random() < .55 and flips_ok(ch):
                base, odd = E(ch), E(ch, True); break
            rot = rng.choice([25, -25, 30, -30])
            if visual_diff(E(ch), E(ch, False, rot)) > 2.0:
                base, odd = E(ch), E(ch, False, rot); break
    kw = {}
    if secs: kw["secs"] = secs
    if reveal: kw["reveal"] = reveal
    return OddOne(base, odd, grid[0], grid[1], rng, header=header, **kw)


def text_odd(rng, level, vertical, header=None, secs=None, pair=None):
    if pair is None:
        a, b, _ = rng.choice([t for t in TEXT_ODD if t[2] == level] or TEXT_ODD)
    else:
        a, b = pair
    if rng.random() < .5 and pair is None: a, b = b, a
    rows, cols = ((8, 6) if vertical else (6, 10)) if len(a) <= 2 else ((7, 4) if vertical else (5, 7))
    return OddOne(T(a), T(b), rows, cols, rng, header=header, secs=secs or 3, scale=0.9)


def count_puzzle(rng, level, vertical, table=None, header=None, secs=None):
    if table:
        target = rng.choice(list(table)); others = table[target]
    else:
        target = rng.choice(list(SIMILAR))
        others = SIMILAR[target] if level > 1 else [a for a in ANIMALS if a not in (target, *SIMILAR.get(target, []))][:5]
    rows, cols = {False: {1: (4, 7), 2: (5, 9), 3: (6, 11)}, True: {1: (5, 4), 2: (6, 5), 3: (7, 6)}}[vertical][level]
    n = {1: rng.randint(4, 7), 2: rng.randint(7, 12), 3: rng.randint(11, 17)}[level]
    n = min(n, int(rows * cols * 0.75) - 2)
    return Count(target, others, rows, cols, n, rng, header=header, secs=secs or {1: 7, 2: 9, 3: 11}[level])


def seq_puzzle(rng, level):
    if level == 1:
        k = rng.choice(["add", "dbl"])
        if k == "add":
            s, d = rng.randint(1, 9), rng.randint(2, 7); xs = [s + d * i for i in range(6)]
        else:
            s = rng.randint(1, 4); xs = [s * 2 ** i for i in range(6)]
    elif level == 2:
        k = rng.choice(["sq", "inc", "fib"])
        if k == "sq":
            o = rng.randint(1, 3); xs = [(i + o) ** 2 for i in range(6)]
        elif k == "inc":
            s = rng.randint(1, 10); xs = [s]
            for i in range(5): xs.append(xs[-1] + i + 2)
        else:
            a, b = rng.randint(1, 3), rng.randint(2, 5); xs = [a, b]
            while len(xs) < 6: xs.append(xs[-1] + xs[-2])
    else:
        k = rng.choice(["x2p1", "sqp1", "alt", "cube"])
        if k == "x2p1":
            s = rng.randint(1, 4); xs = [s]
            while len(xs) < 6: xs.append(xs[-1] * 2 + 1)
        elif k == "sqp1":
            o = rng.randint(1, 3); xs = [(i + o) ** 2 + 1 for i in range(6)]
        elif k == "alt":
            s = rng.randint(2, 6); xs = [s]
            for i in range(5): xs.append(xs[-1] * 2 if i % 2 == 0 else xs[-1] - 3)
        else:
            xs = [i ** 3 for i in range(1, 7)]
    return Sequence(xs[:5], xs[5], secs={1: 10, 2: 12, 3: 15}[level], reveal=4)


def brain_test(rng, pairs, bases, math_syms, text_extra, vertical=False):
    """30 puzzles, 10 per level. Returns list of (level, puzzle)."""
    out = []
    for lvl in (1, 2, 3):
        t = {1: 6, 2: 8, 3: 10}[lvl]
        mt = {1: 10, 2: 12, 3: 15}[lvl]
        ps = [odd_puzzle(rng, min(lvl, 2) if lvl < 3 else 3, pairs, bases, vertical, secs=t, reveal=3) for _ in range(3 if lvl != 2 else 2)]
        if lvl == 2: ps.append(odd_puzzle(rng, 3, pairs, bases, vertical, secs=t, reveal=3))
        ps += [count_puzzle(rng, lvl, vertical, secs=t + 2) for _ in range(2)]
        for _ in range(2):
            ps.append(EmojiMath(rng.sample(math_syms, 3), rng, lvl, secs=mt, reveal=4))
        ps += [seq_puzzle(rng, lvl) for _ in range(2)]
        tp = text_odd(rng, lvl, vertical, secs=t, pair=text_extra if (lvl == 2 and text_extra) else None)
        tp.reveal = 3
        ps.append(tp)
        rng.shuffle(ps)
        out += [(lvl, p) for p in ps]
    return out


LEVELS = {1: ("EASY", GREEN), 2: ("MEDIUM", (240, 140, 0)), 3: ("HARD", RED)}


def long_video(name, pal, intro, puzzles, total, outro_emoji):
    v = Video(name, False, pal, OUT)
    v.chapter("Intro")
    v.card(intro, 3, sub="KEEP SCORE AS YOU GO", emoji_ch=outro_emoji)
    cur = None
    for i, (lvl, p) in enumerate(puzzles):
        if lvl != cur:
            cur = lvl
            v.chapter(f"Level {lvl}: {LEVELS[lvl][0].title()} (puzzles {i + 1}+)")
            v.card([f"LEVEL {lvl}", LEVELS[lvl][0]], 2)
        v.puzzle(p, counter=f"{i + 1}/{total}", level=LEVELS[lvl])
    v.chapter("Your score")
    v.card(["HOW MANY", "DID YOU GET?"], 6, sub="COMMENT YOUR SCORE", emoji_ch="👇")
    return v


def build(name):
    rng = random.Random(name)
    if name == "L1_xmas_odd100":
        ps = []
        for lvl, n in ((1, 30), (2, 35), (3, 35)):
            ps += [(lvl, odd_puzzle(rng, lvl, XMAS_PAIRS, XMAS_BASES, False)) for _ in range(n)]
        v = long_video(name, XMAS, ["100 CHRISTMAS", "PUZZLES", "FIND THE ODD ONE"], ps, 100, "🎅")
    elif name == "L2_xmas_brain30":
        v = long_video(name, GREENP, ["CHRISTMAS", "BRAIN TEST", "30 PUZZLES"],
                       brain_test(rng, XMAS_PAIRS, XMAS_BASES, ["🎄", "🎁", "🎅", "⛄", "🔔", "🦌", "🍪"], None), 30, "🎁")
    elif name == "L3_count40":
        ps = []
        for lvl, n in ((1, 13), (2, 13), (3, 14)):
            ps += [(lvl, count_puzzle(rng, lvl, False)) for _ in range(n)]
        v = long_video(name, BLUE, ["COUNT THE", "EMOJIS", "40 PUZZLES"], ps, 40, "🐱")
    elif name == "L4_ny_brain30":
        v = long_video(name, PURPLE, ["NEW YEAR", "BRAIN TEST", "2027"],
                       brain_test(rng, NY_PAIRS, NY_BASES, ["🥳", "🍾", "🎈", "🐐", "🍰", "⏰", "🎉"], ("2027", "2021")), 30, "🎆")
    else:
        v = build_short(name, rng)
    path = os.path.join(OUT, name + ".mp4")
    v.render(path)
    # keep a question frame for thumbnails
    return name, path, round(v.t, 1), [(ts(t), c) for t, c in v.chapters]


def build_short(name, rng):
    S = lambda pal: Video(name, True, pal, OUT)
    if name == "S01_odd_santa":
        v = S(XMAS); v.puzzle(OddOne(E("🎅"), E("🎅", True), 7, 6, rng, header=["FIND THE", "ODD SANTA!"], secs=5, reveal=3))
    elif name == "S02_xmas10":
        v = S(XMAS)
        for i in range(10):
            p = odd_puzzle(rng, 1 if i < 4 else 2 if i < 8 else 3, XMAS_PAIRS, XMAS_BASES, True, header=["10 PUZZLES", "30 SECONDS"], secs=2, reveal=1)
            v.puzzle(p, counter=f"{i + 1}/10")
    elif name == "S03_es_papanoel":
        v = S(XMAS); v.puzzle(OddOne(E("🎅"), E("🤶"), 7, 6, rng, header=["¿CUÁL ES", "DIFERENTE?"], secs=5, reveal=3))
    elif name == "S04_reindeer":
        v = S(GREENP); v.puzzle(Count("🦌", ["🐐", "🎄", "🎁"], 6, 5, 9, rng, header=["HOW MANY", "REINDEER?"], secs=7, reveal=3))
    elif name == "S05_xmas_hardest":
        v = S(GREENP); v.puzzle(EmojiMath(("🎄", "🎁", "🎅"), rng, 3, header=["PUZZLE 30/30", "THE HARDEST"], secs=15, reveal=4))
    elif name == "S06_einstein_xmas":
        v = S(BLUE); v.puzzle(EmojiMath(("⛄", "🔔", "🍪"), rng, 2, header=["EINSTEIN", "RIDDLE"], secs=12, reveal=4))
    elif name == "S07_ja_santa":
        v = S(XMAS); v.puzzle(OddOne(E("🎄"), E("🌲"), 7, 6, rng, header=["違うのは", "どれ？"], secs=5, reveal=3))
    elif name == "S08_cat_count":
        v = S(BLUE); v.puzzle(Count("🐱", ["😺", "🐯", "❄️"], 6, 5, 8, rng, header=["HOW MANY", "CATS?"], secs=7, reveal=3))
    elif name == "S09_count10":
        v = S(ORANGE)
        for i in range(10):
            t = rng.choice(ANIMALS); others = [a for a in ANIMALS if a != t]
            v.puzzle(Count(t, others[:4], 3, 3, rng.randint(2, 5), rng, header=["10 PUZZLES", "30 SECONDS"], secs=2, reveal=1, fill=0.9), counter=f"{i + 1}/10")
    elif name == "S10_flags":
        v = S(PINK)
        qs = [("🇧🇷", ["Brazil", "Portugal", "Argentina", "Mexico"], 0), ("🇯🇵", ["China", "Korea", "Japan", "Vietnam"], 2),
              ("🇲🇦", ["Tunisia", "Morocco", "Turkey", "Vietnam"], 1), ("🇨🇦", ["Peru", "Austria", "Denmark", "Canada"], 3),
              ("🇮🇩", ["Monaco", "Indonesia", "Poland", "Singapore"], 1), ("🇵🇭", ["Philippines", "Cuba", "Thailand", "Chile"], 0)]
        for i, (f, o, c) in enumerate(qs):
            v.puzzle(FlagQuiz(f, o, c, header=["GUESS THE", "FLAG!"], secs=3, reveal=2), counter=f"{i + 1}/{len(qs)}")
    elif name == "S11_diff_midnight":
        v = S(PURPLE); v.puzzle(Differences(["🎆", "🎉", "🥂", "🍾", "🕛", "🎈", "⭐", "🎊"], rng, header=["FIND 3", "DIFFERENCES"], secs=12, reveal=4, k=4))
    elif name == "S12_odd_2027":
        v = S(PURPLE); v.puzzle(OddOne(T("2027"), T("2072"), 8, 4, rng, header=["FIND THE", "ODD 2027"], secs=5, reveal=3, scale=0.9))
    elif name == "S13_es_numero":
        v = S(ORANGE); v.puzzle(OddOne(T("69"), T("96"), 8, 6, rng, header=["¿CUÁL ES", "DIFERENTE?"], secs=5, reveal=3, scale=0.9))
    elif name == "S14_ja_oshogatsu":
        v = S(PINK); v.puzzle(OddOne(E("🐐"), E("🐑"), 7, 6, rng, header=["違うのは", "どれ？"], secs=5, reveal=3))
    else:
        raise SystemExit("unknown " + name)
    return v


ALL = ["L1_xmas_odd100", "L2_xmas_brain30", "L3_count40", "L4_ny_brain30"] + \
      ["S01_odd_santa", "S02_xmas10", "S03_es_papanoel", "S04_reindeer", "S05_xmas_hardest", "S06_einstein_xmas",
       "S07_ja_santa", "S08_cat_count", "S09_count10", "S10_flags", "S11_diff_midnight", "S12_odd_2027",
       "S13_es_numero", "S14_ja_oshogatsu"]

if __name__ == "__main__":
    names = sys.argv[1:] or ALL
    with Pool(4) as pool:
        res = pool.map(build, names)
    info = {}
    p = os.path.join(OUT, "render.json")
    if os.path.exists(p): info = json.load(open(p))
    for n, path, dur, ch in res:
        info[n] = {"path": path, "duration": dur, "chapters": ch}
        print(n, dur, ch)
    json.dump(info, open(p, "w"), indent=1, ensure_ascii=False)
