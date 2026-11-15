r"""
The opening's private skywalk: one long empty walkway high between towers, side view, for the camera to pan along
while he walks. A start picture (the tower entrance where he smokes) is painted first; street.py's outpainting then
carries it on to the right, ending at the House's door.

Usage (from C:\Ashes, ComfyUI running):  python tools/pixelgen/skywalk.py start   -> out/skywalk/start_<n>_raw.png
Then set street.START / PIECES / STYLE from here and run street.py (see main()).
"""
import io
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate  # noqa: E402

OUT = os.path.join(generate.OUT, "skywalk")
STYLE = ("pixel art, (2D side-scrolling game level, flat side view:1.4), a sleek private skywalk high between colossal "
         "towers of a cyberpunk megacity, clean, empty, magenta and plum haze, deep purple shadows, highly detailed, "
         "cinematic, intricate detail, rivets, pipes, thousands of glowing windows, no text")
FLOOR = ", (a long clean empty steel walkway running straight across the bottom of the picture:1.3), a sleek steel railing with glass panels"
START = ("on the left the dark entrance of a tower with a small metal canopy over the door and a dim lamp, hard rain"
         + FLOOR + ", the vast megacity glowing far below and behind in the haze")
PIECES = [
    "the empty skywalk continues, the vast megacity glowing far below in the haze, rain" + FLOOR,
    "the empty skywalk continues, a colossal dark tower close behind with glowing windows, rain" + FLOOR,
    "the empty skywalk continues, flying cars far off in the haze, rain" + FLOOR,
    "the empty skywalk continues, a colossal dark skyscraper wall behind with big dark empty sign boards on it" + FLOOR,
    "the empty skywalk continues, the vast megacity glowing far below in the haze, rain" + FLOOR,
    "the empty skywalk continues, steel struts and cables overhead, rain" + FLOOR,
    "the empty skywalk continues toward a tower, the megacity in the haze" + FLOOR,
    "the end of the skywalk at the wall of a colossal tower, a heavy steel door with a red lamp above it" + FLOOR,
]
NEG = ", people, person, beggars, rubbish, litter, trash, text, letters, perspective, vanishing point, top-down"


def start():
    os.makedirs(OUT, exist_ok=True)
    generate.NEGATIVE = generate.NEGATIVE.replace(", scenery", "").replace(", green", "") + NEG
    tiles = []
    for half in range(2):
        for k, d in enumerate(generate.generate(START, 2, 3101 + half * 7, 1536, 1152, STYLE)):
            n = half * 2 + k + 1
            with open(os.path.join(OUT, f"start_{n}_raw.png"), "wb") as f:
                f.write(d)
            tiles.append(Image.open(io.BytesIO(d)).convert("RGB").resize((480, 360)))
            print("start", n, flush=True)
    sheet = Image.new("RGB", (960, 720))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % 2) * 480, (i // 2) * 360))
    sheet.save(os.path.join(OUT, "start_sheet.png"))


def layout(door_left=True, door_right=False, seed=1):
    """A flat side-view layout in 240 x 180 cells: sky, city, the deck at rows 150-156, a glass railing behind it,
    the deck's lit edge and a truss below. The generator repaints this, keeping its lines."""
    import random
    from PIL import ImageDraw
    rnd = random.Random(seed)
    img = Image.new("RGB", (240, 180))
    d = ImageDraw.Draw(img)
    for y in range(180):
        k = y / 180
        d.line([(0, y), (240, y)], fill=(int(60 + 150 * k), int(20 + 40 * k), int(60 + 60 * k)))
    for _ in range(22):                                         # far towers with lit windows
        x, w, top = rnd.randrange(-10, 240), rnd.randrange(8, 24), rnd.randrange(10, 110)
        d.rectangle([x, top, x + w, 180], fill=(70, 26, 70))
        for _ in range(w):
            d.point((x + rnd.randrange(w), rnd.randrange(top, 170)), fill=(240, 120, 200))
    for _ in range(6):
        x, w, top = rnd.randrange(-10, 240), rnd.randrange(20, 40), rnd.randrange(0, 60)
        d.rectangle([x, top, x + w, 180], fill=(36, 14, 40))
    d.rectangle([0, 118, 240, 120], fill=(150, 150, 170))       # the glass railing behind the deck
    for x in range(0, 240, 30):
        d.rectangle([x, 118, x + 2, 150], fill=(70, 66, 80))
    d.rectangle([0, 121, 240, 149], fill=(120, 80, 140))
    d.rectangle([0, 150, 240, 156], fill=(60, 54, 66))          # the deck
    d.line([(0, 150), (240, 150)], fill=(170, 150, 180))
    d.rectangle([0, 157, 240, 162], fill=(30, 26, 36))          # its edge, a line of small lights
    for x in range(4, 240, 12):
        d.point((x, 159), fill=(255, 90, 160))
    for x in range(0, 240, 30):                                 # the truss below
        d.line([(x, 162), (x + 15, 180)], fill=(30, 24, 36), width=2)
        d.line([(x + 30, 162), (x + 15, 180)], fill=(30, 24, 36), width=2)
    if door_left:
        d.rectangle([0, 20, 70, 150], fill=(40, 34, 46))        # the tower's wall
        d.rectangle([30, 92, 54, 150], fill=(16, 12, 18))       # its doorway
        d.polygon([(22, 84), (66, 84), (70, 92), (18, 92)], fill=(80, 70, 90))   # a small metal canopy
        d.rectangle([40, 94, 44, 96], fill=(250, 220, 160))     # its lamp
    if door_right:
        d.rectangle([170, 0, 240, 150], fill=(40, 34, 46))
        d.rectangle([190, 92, 214, 150], fill=(70, 74, 82))     # a heavy steel door
        d.rectangle([199, 84, 205, 88], fill=(240, 40, 30))     # red lamp
    return img


def start_from_layout():
    from PIL import ImageFilter
    os.makedirs(OUT, exist_ok=True)
    generate.NEGATIVE = generate.NEGATIVE.replace(", scenery", "").replace(", green", "") + NEG
    base = layout().resize((1536, 1152), Image.NEAREST).filter(ImageFilter.GaussianBlur(2))
    path = os.path.join(OUT, "start_base.png")
    base.save(path)
    tiles = []
    for i, dn in enumerate((0.72, 0.8)):
        for k, d in enumerate(generate.restyle(START, path, 2, 3201 + i, dn, STYLE)):
            n = i * 2 + k + 1
            with open(os.path.join(OUT, f"lay_{n}_raw.png"), "wb") as f:
                f.write(d)
            tiles.append(Image.open(io.BytesIO(d)).convert("RGB").resize((480, 360)))
            print("layout start", n, flush=True)
    sheet = Image.new("RGB", (960, 720))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % 2) * 480, (i // 2) * 360))
    sheet.save(os.path.join(OUT, "lay_sheet.png"))


# What worked: the side-view wording from shots.py, and starting from its empty tower-and-walkway shot (shot 4,
# candidate 1: a tall tower with a doorway at its foot, where he stands and smokes). "Skywalk" on its own makes
# the generator draw a corridor in perspective, so the pieces never say it.
SIDE_FLOOR = ", (a long flat walkway running straight across the bottom of the picture:1.3), the walkway completely empty"
SIDE_PIECES = [
    "a rusted steel railing along the walkway, colossal dark towers in the haze behind, far below the glowing megacity, rain",
    "a rusted steel railing along the walkway, a colossal dark tower close behind with a few lit windows, cables, rain",
    "a rusted steel railing along the walkway, dark towers in haze, flying cars far off, rain",
    "a colossal dark skyscraper wall close behind the walkway with big empty dark sign boards mounted on it, pipes, rain",
    "a rusted steel railing along the walkway, colossal dark towers in the haze behind, rain",
    "steel struts and hanging cables over the walkway, dark towers in haze, rain",
    "a rusted steel railing along the walkway, a colossal tower ahead, dark towers in haze, rain",
    "a heavy steel door in the wall of a colossal dark tower at the end of the walkway, a red lamp above the door",
]


def paint():
    import shots
    import street
    street.OUT = OUT
    street.ASSET = os.path.join(shots.ASSETS, "skywalk.png")
    street.START = os.path.join(shots.OUT, "shot_4_1_raw.png")
    street.STYLE = shots.STYLE + ", (the walkway continues straight across at the same height:1.3), empty, no people"
    street.PIECES = [p + SIDE_FLOOR for p in SIDE_PIECES]
    street.paint()
    os.replace(os.path.join(OUT, "street_raw.png"), os.path.join(OUT, "skywalk_raw.png"))


def cut():
    import shots
    raw = Image.open(os.path.join(OUT, "skywalk_raw.png")).convert("RGB")
    w = round(raw.width / 6.4)
    cells = raw.resize((w, 180), Image.BOX).quantize(colors=96).convert("RGB")
    cells.resize((w * 2, 360), Image.NEAREST).save(os.path.join(shots.ASSETS, "skywalk.png"))
    cells.resize((w // 2, 90)).save(os.path.join(OUT, "skywalk_preview.png"))
    print("skywalk", w * 2, "x 360")


if __name__ == "__main__":
    jobs = {"start": start, "layout": start_from_layout, "paint": paint, "cut": cut}
    for j in sys.argv[1:] or ["paint", "cut"]:
        jobs[j]()
