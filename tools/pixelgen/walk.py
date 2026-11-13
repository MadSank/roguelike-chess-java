"""
The White Smile's walk cycle for the opening, cut from one generated sprite sheet (frames drawn together in one
picture match each other far better than separate pictures do).

Usage (from C:\\Ashes, ComfyUI running):  python tools/pixelgen/walk.py [sheet] [cut]
  sheet - generate candidate sheets into tools/pixelgen/out/walk/
  cut   - slice the chosen sheet into assets/intro/walk.png and walk_bare.png (frames side by side, feet on the bottom row,
          heads lined up), painting the half-drawn face over with his white mask
          (walk.png) or with shadow under the hat brim (walk_bare.png, before he puts the mask on)
"""
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate  # noqa: E402

OUT = os.path.join(generate.OUT, "walk")
ASSET = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "intro", "walk.png")
STYLE = "pixel art, game sprite sheet, dark horror, black and dark plum, highly detailed, plain flat light grey background"
PROMPT = ("walk cycle sprite sheet, (four frames of the same man walking to the right in a row:1.4), side view, a tall thin "
          "man in a black top hat and a long black coat, (white grinning mask covering his face:1.3), leather gloves, arms "
          "at his sides, each frame a different step of the walk, evenly spaced")
SEED = 1301
CHOSEN = 5                                     # sheet number picked by eye
COLUMNS = [(520, 660), (705, 860), (950, 1175), (1220, 1440)]   # x ranges of the side-view frames in that sheet
ORDER = [0, 2, 1, 3]                           # passing, stride, passing, stride


def sheet():
    os.makedirs(OUT, exist_ok=True)
    generate.NEGATIVE += ", front view, back view, different people, text, numbers, cane, umbrella, weapon"
    for i, data in enumerate(generate.generate(PROMPT, 6, SEED, 1536, 512, STYLE)):
        with open(os.path.join(OUT, f"sheet_{i + 1}_raw.png"), "wb") as f:
            f.write(data)


def face(img, mask):
    """The generator half-drew a face: in the head (top third) the skin and the pale bits of mask become either his
    white mask or deep shadow under the hat brim (before he puts the mask on). The floor shadow goes too."""
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if not a:
                continue
            if y > img.height - 12 and min(r, g, b) > 110:         # the grey floor shadow under and between the feet
                px[x, y] = (0, 0, 0, 0)
            elif 4 < y < img.height // 4 and (r > g + 25 and r > 80 or min(r, g, b) > 150):
                if mask:
                    lit = min(250, 196 + max(r, g, b) // 6)
                    px[x, y] = (lit, lit - 4, lit - 10, 255)
                else:
                    px[x, y] = (30 + r // 10, 22 + g // 12, 30 + b // 10, 255)
    return img


def cut():
    for mask, name in ((True, "walk"), (False, "walk_bare")):
        frames(mask, name)


def frames(mask, name):
    raw = Image.open(os.path.join(OUT, f"sheet_{CHOSEN}_raw.png"))
    frames = []
    for x0, x1 in COLUMNS:
        piece = generate.clean(raw.crop((x0, 0, x1, raw.height)), tol=40)
        frames.append(face(piece.convert("RGBA"), mask))
    # line the heads up: centre of the hat's top rows
    def hat(f):
        px = f.load()
        xs = [x for y in range(4) for x in range(f.width) if px[x, y][3]]
        return sum(xs) / len(xs)
    left = max(round(hat(f)) for f in frames)
    right = max(f.width - round(hat(f)) for f in frames)
    h = max(f.height for f in frames)
    w = left + right
    out = Image.new("RGBA", (w * len(ORDER), h))
    for i, k in enumerate(ORDER):
        f = frames[k]
        out.paste(f, (i * w + left - round(hat(f)), h - f.height), f)
    out.save(ASSET.replace("walk.png", name + ".png"))
    out.resize((out.width * 4, out.height * 4), Image.NEAREST).save(os.path.join(OUT, name + "_preview.png"))
    print("frames", len(ORDER), "size", w, "x", h)


if __name__ == "__main__":
    for job in sys.argv[1:] or ["cut"]:
        {"sheet": sheet, "cut": cut}[job]()
