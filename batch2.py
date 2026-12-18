import sys
sys.path.insert(0, "/home/user/thumbs")
from make import make
P = [((180,20,40),(40,0,20)), ((20,70,200),(5,10,50)), ((110,30,180),(20,0,50)), ((0,140,110),(0,30,30)), ((230,110,0),(60,15,0)), ((200,0,120),(40,0,30))]
jobs = [
 ("6ghNc1s0SEY",(40,140,700,650)), ("9fjQ5TAh-Zo",(40,300,700,700)), ("BKA9i0fUCJ4",(520,90,1240,650)),
 ("DL2BIebaYak",(450,300,1200,710)), ("N1r4Ab7Sor4",(500,90,1220,600)), ("N3mdY_yLVKY",(75,80,740,600)),
 ("Pj-RY0BCBYU",(560,90,1220,660)), ("TJps8OGNFzg",(500,160,1220,700)), ("Vre3mHWX0mM",(300,80,1050,640)),
 ("XUVNouSwV40",(40,250,700,700)), ("_0yIUHmH1AQ",(40,80,620,540)), ("aZU-TtktWDk",(250,80,1000,640)),
 ("dT4UjNp_jb8",(520,80,1240,640)), ("jhnWjbCgLQM",(510,80,1215,660)), ("q06Rrhq8E7o",(40,80,760,640)),
 ("srJri8OHolA",(100,100,700,560)),
]
for i,(vid,crop) in enumerate(jobs):
    c1,c2 = P[(i+2) % len(P)]
    make(f"src2/{vid}.jpg", crop, "BRAIN GAMES", f"out2/{vid}.jpg", c1, c2)
