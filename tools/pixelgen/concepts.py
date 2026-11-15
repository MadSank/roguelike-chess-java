"""
Concept art for two ways of doing the opening walk (not used by the game):
  boots  - idea 2: the camera low on the walkway, only his boots and coat hem, a footstep a beat
  panels - idea 4: comic-style panels that slam in on the beat
Usage (from C:\\Ashes, ComfyUI running):  python tools/pixelgen/concepts.py [boots] [panels]
Outputs: tools/pixelgen/out/concepts/<set>_<n>_<k>.png and a sheet per set, <set>_sheet.png.
"""
import io
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate  # noqa: E402

OUT = os.path.join(generate.OUT, "concepts")
LOOK = ("pixel art, dystopian cyberpunk megacity slum, hard rain, magenta and plum neon, deep purple shadows, "
        "highly detailed, cinematic composition, no text")
BOOTS = LOOK + ", (camera at ankle level, extreme low angle close-up of the ground:1.4)"
PANEL = LOOK + ", dramatic comic book panel, strong silhouette, high contrast"
SETS = {
    "boots": (BOOTS, [
        "polished black leather boots and the hem of a long dark coat stepping into a neon puddle on a grimy riveted "
        "steel walkway, splash, rain",
        "black leather boots walking past a beggar's dirty hand holding out a tin cup from under a ragged blanket on "
        "the ground, rain",
        "a soggy cigarette butt landing in a puddle with a puff of steam, black leather boots stepping past behind it",
        "black leather boots walking past heaps of black rubbish bags and a rat on a wet walkway, neon reflections",
        "black leather boots stopping in front of a heavy steel door, red light spilling across the wet ground",
    ]),
    "panels": (PANEL, [
        "close-up of a gloved hand sparking a metal lighter in heavy rain, a cigarette, the brim of a black top hat, "
        "the face hidden in deep shadow",
        "a dead cigarette tumbling away into the rain over a rusted railing, the vast megacity far below",
        "a tall man in a black top hat and long coat walking past homeless people huddled under blankets on a "
        "skywalk, seen as a dark silhouette against neon",
        "a towering dark skyscraper covered in glowing neon signs in the rain, seen from below",
        "a gloved hand holding a white grinning theatrical mask, rain dripping off it",
        "a man in a black top hat seen from behind tying a white mask over his face in front of a steel door with "
        "a red lamp above it",
    ]),
}


def run(name):
    style, prompts = SETS[name]
    generate.NEGATIVE = (generate.NEGATIVE.replace(", scenery", "").replace(", green", "")
                         + ", text, letters, words, visible face, nose, lips, eyes")
    tiles = []
    for n, prompt in enumerate(prompts, 1):
        for k, data in enumerate(generate.generate(prompt, 2, 2000 + n * 10, 1344, 768, style), 1):
            img = Image.open(io.BytesIO(data)).convert("RGB")
            small = img.resize((168, 96), Image.BOX).quantize(colors=48).convert("RGB")   # as it would look in game
            small.resize((672, 384), Image.NEAREST).save(os.path.join(OUT, f"{name}_{n}_{k}.png"))
            tiles.append(small.resize((448, 256), Image.NEAREST))
        print(name, n, flush=True)
    sheet = Image.new("RGB", (448 * 2 + 12, (256 + 12) * len(prompts)), (12, 8, 14))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % 2) * 460, (i // 2) * 268))
    sheet.save(os.path.join(OUT, f"{name}_sheet.png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for s in sys.argv[1:] or list(SETS):
        run(s)
