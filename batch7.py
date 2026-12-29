"""Batch 7: more odd-one-out grids, with Japanese and Spanish wording where the title is in that language.

Usage: python3 batch7.py <folder with source thumbnails> <output folder>
The Japanese thumbnails need the fonts-noto-cjk package.
"""
import sys
from PIL import Image
from batch3 import P, Q, make, words
from batch5 import CJK

SEC4 = ("4", "SEC")
# words and pill for videos whose title is not in English
LOCAL = {
    "@ja": (words("違う", "絵文字は", "どれ？"), "+60 パズル", {"face": CJK}),
    "@ja2": (words("違う", "キャラは", "どれ？"), "目のテスト", {"face": CJK}),
    "@es": (words("¿CUÁL ES", "EL EMOJI", "DIFERENTE?"), "+60 PUZZLES", {}),
}
# video id, crop box, word for the item (or a LOCAL key), pill, badge, magnifier corner
JOBS = [
    ("LGoA8VW2Kd8", (423, 82, 1034, 521), "FACE", "EYE TEST", Q, True),
    ("YAqCv5HQUHg", (49, 111, 875, 692), "ROCKET", "EYE TEST", Q, True),
    ("2ILyFm7oSF4", (180, 304, 509, 566), "FACE", "EYE TEST", Q, True),
    ("NlhMksjA63c", (329, 170, 969, 628), "HERO", "EYE TEST", Q, True),
    ("E8bBcbk1JGA", (174, 159, 949, 671), "REINDEER", "EYE TEST", Q, True),
    ("PT2AcCtJEtA", (284, 180, 887, 636), "MINION", "EYE TEST", Q, True),
    ("ScTXNuIDgow", (535, 246, 882, 505), "FACE", "EYE TEST", Q, True),
    ("cHj83vQPJe8", (228, 166, 576, 438), "FACE", "EYE TEST", Q, True),
    ("BsArIsIRJAM", (366, 405, 670, 635), "FACE", "BRAIN GAMES", Q, "left"),
    ("LGezP3xCyh0", (155, 108, 1003, 682), "PENGUIN", "BRAIN GAMES", Q, True),
    ("SALsHQgR_cc", (33, 126, 828, 695), "MONKEY", "BRAIN GAMES", Q, True),
    ("xugS0cdAxDE", (33, 129, 847, 678), "ROCKET", "BRAIN TEASER", SEC4, True),
    ("7SmZt0Vy4uc", (275, 108, 1127, 695), "MONSTER", "+50 PUZZLES", SEC4, True),
    ("_bEPtwVUBQM", (643, 379, 1046, 684), "NUMBER", "BRAIN GAMES", Q, True),
    ("hi7Yr-0AeKo", (828, 176, 1141, 405), "CAR", "BRAIN GAMES", Q, True),
    ("fCqYjOUWsVk", (149, 161, 833, 640), "FACE", "BRAIN GAMES", Q, True),
    ("7qssJpndzQE", (51, 156, 792, 667), "PEPPER", "+60 PUZZLES", Q, True),
    ("cMmsNAMONgg", (502, 341, 832, 598), "MELON", "+60 PUZZLES", Q, True),
    ("Tb3uDlNxI98", (67, 167, 740, 666), "@ja", "@ja", Q, True),
    ("hvZLMwNO3kw", (480, 136, 1098, 558), "PEPPER", "+60 PUZZLES", SEC4, True),
    ("0vO222P08bY", (84, 426, 413, 661), "@ja", "@ja", Q, True),
    ("GDfoCieAH0A", (612, 195, 954, 427), "@es", "@es", Q, True),
    ("WvXBAry7_ic", (74, 167, 728, 662), "@es", "@es", Q, True),
    ("TnevuiEreR8", (290, 145, 882, 561), "MINION", "BRAIN GAMES", Q, True),
    ("KjfO93xXAtg", (589, 145, 1204, 576), "SANTA", "BRAIN GAMES", Q, True),
    ("pAV5qGw3ZtA", (496, 145, 1181, 683), "DINOSAUR", "BRAIN GAMES", Q, True),
    ("EP-RWB-DOPk", (520, 162, 1253, 661), "@ja2", "@ja2", Q, True),
    ("bdJdOnR20-o", (467, 164, 1183, 650), "FIGHTER", "BRAIN GAMES", Q, True),
    ("6twW1nACkYo", (455, 158, 1198, 665), "BALL", "BRAIN TEASER", Q, True),
    ("Bf6VX68FNH8", (168, 170, 848, 655), "MINION", "EYE TEST", Q, True),
    ("CqXD53HtZFE", (471, 143, 1228, 650), "BOX", "EYE TEST", Q, True),
    ("h8rVoUDs2Wc", (490, 109, 1226, 668), "ICON", "+30 PUZZLES", Q, True),
    ("H6O6dKc2Alw", (225, 357, 641, 679), "SANTA", "+60 PUZZLES", SEC4, True),
    ("jDqtV4q5SsQ", (483, 186, 1175, 661), "EMOJI", "+60 PUZZLES", SEC4, True),
    ("UeGXWc__Wv8", (277, 219, 645, 513), "MELON", "+60 PUZZLES", SEC4, True),
    ("pW2UHKlqhDg", (634, 103, 1208, 541), "TRUCK", "LEVEL 18", Q, True),
    ("OQXrltTsXhI", (47, 109, 638, 519), "ICON", "+30 PUZZLES", Q, True),
    ("bk6PM4juaUU", (43, 109, 635, 521), "ICON", "+30 PUZZLES", Q, True),
    ("-1A_QpfyRfY", (498, 99, 860, 373), "MELON", "LEVEL 6", Q, True),
    ("eR74cgU7Y70", (606, 99, 1009, 372), "MELON", "LEVEL 5", Q, True),
    ("jmT5C1rcPK0", (491, 109, 1211, 670), "CONTAINER", "PUZZLE 6", Q, True),
    ("-EGCs5-8rhA", (488, 109, 1218, 660), "CONTAINER", "PUZZLE 5", Q, True),
    ("RF4PPRXQdIg", (497, 109, 1217, 658), "CONTAINER", "PUZZLE 4", Q, True),
    ("usYyJOufJcI", (480, 109, 1234, 670), "ICON", "+30 PUZZLES", Q, True),
    ("4LkGn3V-xC0", (492, 116, 1072, 532), "TRUCK", "LEVEL 8", Q, True),
    ("2UHJC51O29A", (446, 119, 977, 531), "BOAT", "LEVEL 3", Q, True),
    ("n7en9M9S9_c", (417, 132, 1171, 711), "EMOJI", "BRAIN GAMES", Q, True),
    ("FRRP29J9grE", (46, 103, 641, 539), "CRANE", "LEVEL 1", Q, True),
    ("V3Gzia2RVLE", (260, 216, 807, 641), "AVOCADO", "EYE TEST", Q, True),
    ("Lc5djC-8g-c", (781, 376, 1239, 699), "NUMBER", "BRAIN GAMES", Q, True),
    ("m_E33NQNC4E", (341, 132, 1165, 716), "EMOJI", "BRAIN GAMES", Q, True),
    ("f8dwaF7uZNY", (717, 278, 1149, 569), "BALL", "BRAIN GAMES", Q, True),
    ("0EJK-lnDUuw", (539, 133, 1106, 584), "EMOJI", "+40 PUZZLES", Q, True),
    ("x8cR7guU47U", (595, 132, 1204, 588), "SMILEY", "+40 PUZZLES", Q, True),
    ("dikW8M5iG0g", (278, 146, 940, 613), "CUPCAKE", "+40 PUZZLES", Q, True),
    ("yUvWO_g7Ykg", (261, 116, 1020, 669), "FISH", "BRAIN GAMES", Q, True),
]

if __name__ == "__main__":
    src_dir, out_dir = sys.argv[1:3]
    for i, (vid, crop, item, pill, badge, magnifier) in enumerate(JOBS):
        g = Image.open(f"{src_dir}/{vid}.jpg").convert("RGB").crop(crop)
        lines, opts = words(("FIND", "SPOT")[i % 2], "THE ODD", item + "!"), {}
        if item in LOCAL:
            lines, pill, opts = LOCAL[item]
        make(g, lines, badge, pill, f"{out_dir}/{vid}.jpg", P[i % len(P)], magnifier=magnifier, **opts)
