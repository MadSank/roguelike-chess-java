"""
The skywalk for the opening: the walkway strip (deck and back railing, seen from the side, tiled along the
walk) and the people and rubbish on it, from the local generator.

Usage (from C:\\Ashes, ComfyUI running):  python tools/pixelgen/path.py [deck|beg_cup|beg_lying|beg_sign|beg_mother|heap ...]
Outputs in tools/pixelgen/out/path/: <name>_<n>_raw.png, <name>_<n>.png (cleaned) and <name>_sheet.png.
"""
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate  # noqa: E402

OUT = os.path.join(generate.OUT, "path")
STYLE = ("pixel art, dystopian cyberpunk slum, grimy, magenta neon light from behind, warm orange light from the left, "
         "purple shadows, highly detailed")
SPRITE = STYLE + ", isolated on a plain flat light grey background, side view"
NOFACE = ", face hidden, no face visible"

JOBS = {
    "deck": (801, 2, 2048, 512, STYLE + ", side view, seamless horizontal strip",
             "side view of a long grimy steel skywalk walkway, riveted metal deck plates with puddles and litter, a rusted "
             "back railing with posts, cables running along it, stained and broken, no people, empty"),
    "beg_cup": (811, 3, 1024, 1024, SPRITE,
                "a homeless beggar sitting huddled on the ground, wrapped in a dirty blanket and a hood, holding out a tin cup"
                + NOFACE),
    "beg_lying": (812, 3, 1024, 1024, SPRITE,
                  "a homeless person lying asleep on the ground under a dirty blanket, curled up" + NOFACE),
    "beg_sign": (813, 3, 1024, 1024, SPRITE,
                 "a homeless beggar sitting on the ground with a hood up, holding a cardboard sign" + NOFACE),
    "beg_mother": (814, 3, 1024, 1024, SPRITE,
                   "a homeless mother in a hooded shawl sitting on the ground holding a small child close" + NOFACE),
    "passer": (816, 4, 768, 1152, SPRITE.replace("side view", "seen exactly from the side, full body"),
               "a thin ragged man in a long dirty hooded coat walking to the right, hood up, hunched, hands in his pockets"
               + NOFACE),
    "heap": (815, 3, 1024, 1024, SPRITE,
             "a heap of black rubbish bags, broken boxes and litter piled on the ground"),
}


def main():
    names = sys.argv[1:] or list(JOBS)
    os.makedirs(OUT, exist_ok=True)
    generate.NEGATIVE += ", visible face, human face, nose, lips" + ("" if "passer" in names else ", standing, full body standing")
    for name in names:
        seed, count, w, h, style, prompt = JOBS[name]
        imgs = generate.generate(prompt, count, seed, w, h, style)
        tiles = []
        for i, data in enumerate(imgs):
            raw = os.path.join(OUT, f"{name}_{i + 1}_raw.png")
            with open(raw, "wb") as f:
                f.write(data)
            pic = Image.open(raw)
            if name != "deck":
                generate.clean(pic, tol=40).save(os.path.join(OUT, f"{name}_{i + 1}.png"))
            tiles.append(pic.convert("RGB").resize((512, 128) if w > h else (256, 256)))
        sheet = Image.new("RGB", (sum(t.width for t in tiles), max(t.height for t in tiles)))
        x = 0
        for t in tiles:
            sheet.paste(t, (x, 0))
            x += t.width
        sheet.save(os.path.join(OUT, f"{name}_sheet.png"))
        print("done", name, flush=True)


if __name__ == "__main__":
    main()
