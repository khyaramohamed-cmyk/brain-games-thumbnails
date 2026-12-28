"""Batch 6: "Spot the odd out" grids of vehicles, food and anime, close-ups around the odd item.

Usage: python3 batch6.py <folder with source thumbnails> <output folder>
"""
import sys
from PIL import Image
from batch3 import P, Q, make, words

# video id, crop box, word for the item, level printed on the old thumbnail (0 = none), magnifier corner
JOBS = [
    ("vY2OGYX-r5w", (630, 103, 1205, 554), "TRUCK", 20, True),
    ("YJlJ-3dZDbg", (449, 109, 1214, 660), "PEPPER", 8, True),
    ("eQiBkUyWQQY", (450, 109, 1216, 669), "FACE", 5, True),
    ("c_mBwlMwFUQ", (107, 224, 696, 645), "ICE CREAM", 0, True),
    ("Bb4h8o1NsD8", (336, 213, 930, 660), "HOT DOG", 0, True),
    ("dKD0Us6NwCA", (554, 185, 1214, 693), "PEPPER", 0, True),
    ("O8GiRvY7mvI", (100, 199, 660, 571), "BURGER", 0, True),
    ("aOAMBMjkvxo", (360, 213, 908, 654), "TRUCK", 19, True),
    ("ihPUhoJTM9A", (445, 198, 1098, 663), "TRUCK", 17, True),
    ("ItlVC2J1-8g", (633, 110, 1228, 538), "VAN", 16, True),
    ("Y0eEGuGMeqU", (410, 114, 1145, 626), "PEPPER", 7, True),
    ("_TS-S0_lR58", (428, 109, 1205, 663), "PEPPER", 6, True),
    ("U5E1IFnt4Jg", (454, 109, 1191, 669), "GIRL", 7, True),
    ("ba4tww390Tg", (590, 329, 1112, 716), "CAR", 0, True),
    ("U1IO1AjV0f8", (814, 135, 1279, 466), "CAR", 0, True),
    ("HloSwyww77E", (191, 109, 749, 520), "FACE", 6, True),
    ("umvJL-dFUXQ", (65, 109, 524, 440), "SWEET", 8, True),
    ("YFfWuSYnNHc", (487, 103, 1051, 552), "TRACTOR", 14, True),
    ("R3YNIMb8ow4", (337, 103, 922, 544), "CAR", 13, True),
    ("4KqRrnQcHEI", (44, 109, 513, 475), "SWEET", 7, True),
    ("se9gEnXIfO8", (629, 249, 1070, 593), "CAR", 12, True),
    ("yxi64LPl8ug", (65, 109, 644, 515), "PEPPER", 4, True),
    ("gMdb-ud1NNk", (162, 231, 678, 616), "VAN", 0, True),
    ("iLJT8trqt1o", (638, 105, 1231, 529), "CAR", 11, True),
    ("h2WP3tquOxY", (65, 109, 578, 526), "GIRL", 4, True),
    ("Gp6Z-wqw7x4", (69, 109, 632, 545), "SWEET", 6, True),
    ("RpM1isGnr7U", (696, 336, 1186, 716), "CAR", 0, True),
    ("1Ja-cZuqajE", (497, 103, 1059, 466), "CAR", 10, True),
    ("4vLohqpZOac", (635, 248, 1068, 590), "CAR", 9, True),
    ("y5iI9cBblgs", (490, 210, 1098, 648), "SWEET", 5, True),
    ("aUGeftSpQ9g", (767, 374, 1221, 711), "CAR", 0, True),
    ("Kpk8aHvIja4", (306, 105, 843, 536), "TRUCK", 7, True),
    ("LC0-lkAX1jw", (404, 212, 981, 658), "CAKE", 4, True),
    ("-DcXaSzF_YI", (79, 109, 689, 524), "FACE", 3, True),
    ("Lhtb05L0iW0", (459, 132, 1212, 716), "MONSTER", 0, True),
    ("Lus8Z1OR1PU", (65, 109, 639, 510), "PEPPER", 3, True),
    ("AUQBH6A_iWY", (632, 104, 1227, 532), "CAMPER", 5, True),
    ("sdN6mB3R4UE", (51, 109, 507, 438), "CAKE", 3, True),
    ("MN1xUh74nm8", (77, 121, 634, 532), "DIGGER", 4, True),
    ("nSEgtt6xfkA", (402, 109, 1224, 670), "FACE", 0, True),
    ("8GKY16eT7oc", (414, 109, 867, 476), "PASTRY", 0, True),
    ("YXYwoBSi_mc", (52, 141, 573, 525), "DIGGER", 0, True),
    ("o6dwks5F0NI", (498, 109, 1195, 669), "FACE", 1, True),
    ("mFoM98aSLyo", (495, 183, 1066, 579), "CAR", 0, True),
    ("8bILQDwVULM", (745, 345, 1206, 666), "SWEET", 1, True),
    ("-gEB-WGBcqE", (71, 109, 596, 506), "PEPPER", 1, True),
    ("yDpQ-78f_fY", (175, 154, 756, 577), "CAR", 0, True),
    ("fMN75KVZ6_E", (776, 132, 1224, 491), "CAR", 0, True),
    ("dykJ-XbJJrw", (413, 144, 860, 497), "CAR", 0, True),
    ("we7Wecp3siM", (644, 158, 1232, 597), "VAN", 0, True),
]

if __name__ == "__main__":
    src_dir, out_dir = sys.argv[1:3]
    for i, (vid, crop, item, level, magnifier) in enumerate(JOBS):
        g = Image.open(f"{src_dir}/{vid}.jpg").convert("RGB").crop(crop)
        lines = words(("SPOT", "FIND")[i % 2], "THE ODD", item + "!")
        pill = f"LEVEL {level}" if level else "BRAIN GAMES"
        make(g, lines, Q, pill, f"{out_dir}/{vid}.jpg", P[i % len(P)], magnifier=magnifier)
