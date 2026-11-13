r"""
His hand raised to his mouth (lighting the cigarette), made from the standing walk frame: the arm that hangs at his
side is painted out and redrawn bent up to his face, so there is never a third arm.
Usage (from C:\Ashes):  python tools/pixelgen/smoke_pose.py   (after walk.py cut) -> assets/intro/walk_smoke.png
"""
import os

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
INTRO = os.path.join(HERE, "..", "..", "assets", "intro")
FW = 26
COAT = (30, 22, 32, 255)
SLEEVE, SLEEVE_LIT, GLOVE = (50, 36, 56, 255), (92, 66, 100, 255), (58, 38, 36, 255)

for name in ("walk_bare", "walk"):
    src = Image.open(os.path.join(INTRO, name + ".png")).convert("RGBA").crop((0, 0, FW, 60))
    px = src.load()
    for y in range(31, 39):                       # the hanging cuff and hand become coat
        for x in range(7, 15):
            r, g, b, a = px[x, y]
            if a and (max(r, g, b) > 100 or r > b + 20):
                px[x, y] = COAT
    d = ImageDraw.Draw(src)
    d.line([(10, 18), (11, 27)], fill=SLEEVE, width=3)        # upper arm down to the elbow
    d.line([(11, 27), (17, 16)], fill=SLEEVE, width=3)        # forearm up to his face
    d.line([(9, 19), (10, 27)], fill=SLEEVE_LIT, width=1)     # light along the back of the arm
    d.line([(12, 29), (17, 19)], fill=(20, 14, 22, 255), width=1)   # its underside in shadow
    d.rectangle([17, 14, 18, 16], fill=GLOVE)                 # the hand, cupped at his mouth
    d.point((19, 15), fill=(120, 110, 100, 255))              # the lighter
    src.save(os.path.join(INTRO, "walk_smoke.png" if name == "walk_bare" else "walk_mask_hand.png"))
    src.resize((FW * 10, 600), Image.NEAREST).save(os.path.join(HERE, "out", "walk", name + "_smoke_preview.png"))
print("ok")
