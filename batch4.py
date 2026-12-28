"""Batch 4: "odd one out" videos, a close-up of each grid around its odd item.

Usage: python3 batch4.py <folder with source thumbnails> <output folder>
"""
import sys
from PIL import Image
from batch3 import P, Q, make, words

# video id, crop box, word for the item, magnifier corner ("left" where the odd item is bottom right)
JOBS = [
    ("A6_9nIdzvXk", (405, 85, 1217, 698), "GIRL", True),
    ("CUnP06YZrRg", (62, 300, 638, 688), "TRUCK", True),
    ("Xkbz10PE3Pg", (345, 88, 1222, 688), "FLAG", True),
    ("HzENX_7QJ1k", (326, 84, 1221, 697), "MINION", True),
    ("a-B4fwusKuw", (397, 84, 1223, 697), "GIRL", True),
    ("b_QAEb5p3_E", (706, 172, 1223, 523), "NUMBER", True),
    ("p5FyNAxVRjg", (430, 96, 1215, 699), "CAT", True),
    ("nn2_DV8zsPo", (577, 209, 1217, 697), "EMOJI", True),
    ("WL9kY9u7DLA", (459, 96, 1193, 691), "MONSTER", True),
    ("8XoDu9VkwRc", (510, 351, 954, 691), "FACE", True),
    ("U3e7Wcqiszc", (526, 84, 1227, 577), "MASK", True),
    ("uZ65FTcfqfk", (84, 84, 948, 699), "PEPPER", True),
    ("6qH-ds23cGU", (163, 84, 1006, 699), "FACE", True),
    ("VEkgimEZxDI", (404, 204, 1108, 697), "EMOJI", True),
    ("QH9b_kSzYiQ", (522, 86, 910, 391), "FACE", True),
    ("PoIZmP-whwc", (325, 89, 1227, 698), "MINION", "left"),
    ("gmSUOA4m9O0", (52, 265, 521, 618), "MELON", True),
    ("G0f3XuzVrVc", (189, 84, 1113, 697), "PEPPER", True),
    ("w6csBwMJk6s", (764, 389, 1222, 697), "SANTA", True),
    ("VgWAmjY2HGQ", (71, 95, 826, 690), "MONSTER", True),
    ("oF3XsWCWFGw", (49, 85, 757, 576), "ICON", True),
    ("v47h_rGa6kk", (83, 84, 917, 697), "FACE", True),
    ("4xBbUaritNI", (53, 86, 939, 698), "FORKLIFT", True),
    ("Lp3bp7tsHA0", (206, 239, 637, 545), "MELON", True),
    ("xM5NRUU0L7U", (54, 207, 709, 697), "EMOJI", True),
    ("sMOgVMjUMLk", (52, 84, 1105, 697), "ICON", "left"),
    ("N9bQqRLHwec", (120, 239, 534, 547), "MELON", True),
    ("mFzDBO0vl3s", (60, 84, 965, 699), "PEPPER", True),
    ("V1x1LpAtfjI", (836, 390, 1227, 693), "SANTA", True),
    ("1vmTc-2qtqE", (293, 84, 1218, 697), "HEART", True),
    ("Yc2r56gJ17k", (80, 84, 975, 697), "FACE", True),
    ("o2H-5cqh4JE", (53, 84, 872, 693), "AVOCADO", True),
    ("aiby5WvScLQ", (49, 203, 693, 699), "SMILEY", True),
    ("N4nc08vH-KI", (182, 84, 705, 500), "TRUCK", True),
    ("sPhFdUhbH1k", (316, 84, 1219, 689), "BALL", True),
    ("uAye2O7PGwQ", (53, 90, 894, 697), "MASK", True),
    ("IN8uHK6jYhc", (55, 87, 934, 692), "MINION", True),
    ("ftBRbbU2tqo", (62, 87, 757, 571), "EMOJI", True),
    ("EOHnvUmqua0", (638, 293, 1227, 699), "FACE", True),
    ("j1uqV6UHwkk", (706, 91, 1224, 489), "CAR", True),
    ("EZ41Cuin4ak", (56, 317, 475, 621), "MELON", True),
    ("xSAZmkZdnDg", (499, 228, 1217, 698), "LOGO", True),
    ("VjAo6Sz7fcI", (138, 348, 636, 698), "SANTA", True),
    ("LXmAAF9CLb0", (321, 84, 1218, 697), "LOGO", "left"),
]

if __name__ == "__main__":
    src_dir, out_dir = sys.argv[1:3]
    for i, (vid, crop, item, magnifier) in enumerate(JOBS):
        g = Image.open(f"{src_dir}/{vid}.jpg").convert("RGB").crop(crop)
        lines = words(("FIND", "SPOT")[i % 2], "THE ODD", item + "!")
        pill = ("BRAIN GAMES", "EYE TEST")[i // 2 % 2]
        make(g, lines, Q, pill, f"{out_dir}/{vid}.jpg", P[i % len(P)], magnifier=magnifier)
