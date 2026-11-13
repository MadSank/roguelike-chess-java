"""
Art for the opening, from the local generator (see generate.py):
  city   - the far megacity: towers in haze under a shaft of light (one wide panorama, panned slowly)
  near   - nearer dark buildings with balconies, cables and neon, cut out so the city shows through
  back   - you, seen from behind at the table (the game room shot)

Usage (from C:\\Ashes, ComfyUI running):  python tools/pixelgen/intro.py [city|near|back ...]
Outputs in tools/pixelgen/out/intro/: <name>_<n>.png (ready) and <name>_sheet.png.
Panoramas are 1792 x 1024 -> 224 x 128 cells shown at 3x (672 x 384).
"""
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate  # noqa: E402

OUT = os.path.join(generate.OUT, "intro")
CITY_STYLE = ("pixel art, dystopian cyberpunk, sepia and olive haze, deep purple shadows, red and green neon accents, "
              "highly detailed, cinematic, side view, no people")

JOBS = {
    "city": (701, 3, 1792, 1024, CITY_STYLE,
             "a vast canyon of colossal dark skyscrapers in an overcrowded megacity, the towers fading into thick haze, "
             "a huge circular opening in the sky far above letting in a pale shaft of light, flying cars, tiny lit "
             "windows, cables strung between the towers, neon signs"),
    "near": (702, 3, 1792, 1024, CITY_STYLE.replace("cinematic", "flat") + ", isolated on a plain flat light grey background",
             "the dark grimy walls of nearby skyscrapers seen up close, balconies, pipes, air conditioners, hanging cables "
             "and glowing neon signs, the buildings standing on the bottom edge with gaps of sky between them"),
    "back": (703, 4, 1024, 1024, "pixel art, dark horror, warm lamplight from above, muted colours, highly detailed, "
                                 "isolated on a plain flat dark grey background",
             "the back of a hooded prisoner sitting at a table, seen from directly behind, head and shoulders only, a "
             "brown hooded cloak, string of a mask tied at the back of the head, no face"),
}


def main():
    names = sys.argv[1:] or list(JOBS)
    os.makedirs(OUT, exist_ok=True)
    for name in names:
        seed, count, w, h, style, prompt = JOBS[name]
        imgs = generate.generate(prompt, count, seed, w, h, style)
        tiles = []
        for i, data in enumerate(imgs):
            raw = os.path.join(OUT, f"{name}_{i + 1}_raw.png")
            with open(raw, "wb") as f:
                f.write(data)
            pic = Image.open(raw)
            if name == "city":
                cells = pic.convert("RGB").resize((w // 8, h // 8), Image.NEAREST).quantize(colors=48).convert("RGB")
                ready = cells.resize((cells.width * 3, cells.height * 3), Image.NEAREST)
            elif name == "near":
                cut = generate.clean(pic, colours=40)
                ready = cut.resize((cut.width * 3, cut.height * 3), Image.NEAREST)
            else:
                ready = generate.clean(pic)
            ready.save(os.path.join(OUT, f"{name}_{i + 1}.png"))
            tiles.append(pic.convert("RGB").resize((448, 256) if w > h else (256, 256)))
        sheet = Image.new("RGB", (sum(t.width for t in tiles), tiles[0].height))
        x = 0
        for t in tiles:
            sheet.paste(t, (x, 0))
            x += t.width
        sheet.save(os.path.join(OUT, f"{name}_sheet.png"))
        print("done", name, flush=True)


if __name__ == "__main__":
    main()
