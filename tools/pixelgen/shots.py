"""
The opening's walk as five painted shots. Each shot is one complete picture (walkway, people, rubbish, city behind),
so everything in it stands on the same ground, unlike separate sprites laid over a code-drawn walkway. The walker
crosses each shot along its walkway; the height his feet go at is set per shot in Opening.FEET.

Usage (from C:\\Ashes, ComfyUI running):  python tools/pixelgen/shots.py [paint 1 2 ...] [cut 1:2 2:1 ...]
  paint n ... - four candidates per shot: out/shots/shot_<n>_<k>_raw.png and shot_<n>_sheet.png
  cut n:k ... - candidate k of shot n (n:kf mirrored) becomes assets/intro/walk_<n>.png (480 x 360: 240 x 180 cells at 2x)

Shots: 1 awning in the rain, 2 beggars and rubbish, 3 burning drum, 4 the credits tower, 5 the door.
Painted at 1536 x 1152 (near the size the model knows) and shrunk to 240 x 180 cells.
"""
import io
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate  # noqa: E402

OUT = os.path.join(generate.OUT, "shots")
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "intro")
W, H = 240, 180
STYLE = ("pixel art, (2D side-scrolling game level, flat side view:1.4), dystopian cyberpunk slum high above a megacity, "
         "grimy, rotting, magenta and plum haze, deep purple shadows, highly detailed, no text")
FLOOR = ", (a long flat walkway running straight across the bottom of the picture:1.3), empty space on the walkway"
PROMPTS = {
    1: "a torn red awning over a shuttered doorway in a filthy brick wall on the left, a dim lamp under the awning, "
       "a drainpipe, hard rain, a rusted railing along the walkway, dark towers in haze behind",
    2: "homeless beggars huddled under dirty blankets sitting on the walkway against a rusted railing, heaps of black "
       "rubbish bags and broken crates, a glowing red screen on a tower behind, dark towers in haze",
    3: "hooded homeless people warming their hands at a fire burning in a rusted oil drum on the walkway, a wall "
       "covered in graffiti behind them, rubbish bags, warm orange firelight, dark towers in haze",
    4: "a colossal dark skyscraper wall beside the walkway with big empty black sign boards mounted on it, pipes and "
       "cables, litter on the walkway, a rusted railing, dark towers in haze",
    5: "a heavy steel door in a stained concrete wall on the right at the end of the walkway, a red lamp above the "
       "door, a security camera, puddles, rubbish, dark towers in haze behind",
}


def paint(n, count=4):
    generate.NEGATIVE = (generate.NEGATIVE.replace(", scenery", "").replace(", green", "")
                         + ", text, letters, words, close-up, top-down, perspective, vanishing point, bridge seen from above")
    tiles = []
    for k, data in enumerate(generate.generate(PROMPTS[n] + FLOOR, count, 1500 + n * 10, 1536, 1152, STYLE)):
        with open(os.path.join(OUT, f"shot_{n}_{k + 1}_raw.png"), "wb") as f:
            f.write(data)
        tiles.append(Image.open(io.BytesIO(data)).convert("RGB").resize((480, 360)))
    sheet = Image.new("RGB", (480 * 2, 360 * ((len(tiles) + 1) // 2)))
    for k, t in enumerate(tiles):
        sheet.paste(t, (480 * (k % 2), 360 * (k // 2)))
    sheet.save(os.path.join(OUT, f"shot_{n}_sheet.png"))
    print("painted", n, flush=True)


def cut(n, k, flip=False):
    raw = Image.open(os.path.join(OUT, f"shot_{n}_{k}_raw.png")).convert("RGB")
    if flip:
        raw = raw.transpose(Image.FLIP_LEFT_RIGHT)
    cells = raw.resize((W, H), Image.BOX).quantize(colors=64).convert("RGB")
    cells.resize((W * 2, H * 2), Image.NEAREST).save(os.path.join(ASSETS, f"walk_{n}.png"))
    print("cut", n, k)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    mode = None
    for a in sys.argv[1:]:
        if a in ("paint", "cut"):
            mode = a
        elif mode == "paint":
            paint(int(a))
        elif mode == "cut":
            n, k = a.split(":")
            cut(int(n), int(k.rstrip("f")), k.endswith("f"))
