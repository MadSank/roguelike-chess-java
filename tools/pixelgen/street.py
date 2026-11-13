"""
The opening's whole walk as one continuous painted street, for the camera to pan along while he walks.

It starts from the chosen rain picture (shots.py, shot 1) and keeps painting to the right: each new piece is
1536 x 1152 with the last 512 pixels of the street so far on its left, so the generator continues the walkway,
the wall and the light from there (the rest is masked for repainting). The new area is prefilled with the
context mirrored, and the bottom band (the ground) copied straight across, so the floor stays at the same height.

Usage (from C:\\Ashes, ComfyUI running):  python tools/pixelgen/street.py [paint] [cut]
  paint - out/street/piece_<i>.png and street_raw.png (the whole strip at full size)
  cut   - assets/intro/street.png: 6.4 raw pixels to a cell, shown at 2x (360 high)
"""
import io
import json
import os
import sys
import time
import urllib.parse

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate  # noqa: E402
import shots  # noqa: E402

OUT = os.path.join(generate.OUT, "street")
ASSET = os.path.join(shots.ASSETS, "street.png")
TW, TH, CTX = 1536, 1152, 512
START = os.path.join(shots.OUT, "shot_1_3_raw.png")
STYLE = shots.STYLE + ", (the walkway floor continues straight across at the same height:1.3), hard rain"
PIECES = [
    "homeless beggars huddled under dirty blankets sitting against the wall on the walkway, rubbish bags",
    "heaps of black rubbish bags and broken crates on the walkway, a glowing red screen on a dark tower behind",
    "a rusted railing along the walkway, dark towers in haze behind it, a person asleep under a blanket on the ground",
    "hooded homeless people warming their hands at a fire burning in a rusted oil drum on the walkway, orange firelight",
    "a filthy wall covered in graffiti, heaps of rubbish, a rat, puddles on the walkway",
    "a colossal dark skyscraper wall beside the walkway with big empty black sign boards mounted on it, pipes, cables",
    "a rusted railing, dark towers in haze behind, beggars sitting on the walkway, hanging cables",
    "steaming pipes along a stained wall, rubbish heaps, puddles on the walkway",
    "a stained concrete wall, puddles, a flickering red light",
    "a heavy steel door in a stained concrete wall, a red lamp above the door, a security camera, puddles",
]


def upload_png(img, name):
    path = os.path.join(OUT, name)
    img.save(path)
    return generate.upload(path)


def piece(prompt, canvas, mask, seed):
    wf = generate.workflow(prompt, seed, 1, TW, TH, STYLE)
    wf["11"] = {"class_type": "LoadImage", "inputs": {"image": upload_png(canvas, "in_canvas.png")}}
    wf["14"] = {"class_type": "LoadImageMask", "inputs": {"image": upload_png(mask, "in_mask.png"), "channel": "red"}}
    wf["12"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["11", 0], "vae": ["4", 2]}}
    wf["13"] = {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["12", 0], "mask": ["14", 0]}}
    wf["3"]["inputs"]["latent_image"] = ["13", 0]
    wf["3"]["inputs"]["denoise"] = 1.0
    del wf["5"]
    pid = generate.post("/prompt", {"prompt": wf})["prompt_id"]
    while True:
        hist = json.loads(generate.get("/history/" + pid))
        if pid in hist and hist[pid].get("outputs"):
            break
        time.sleep(1.5)
    im = hist[pid]["outputs"]["9"]["images"][0]
    q = urllib.parse.urlencode({"filename": im["filename"], "subfolder": im["subfolder"], "type": im["type"]})
    return Image.open(io.BytesIO(generate.get("/view?" + q))).convert("RGB")


def paint():
    os.makedirs(OUT, exist_ok=True)
    generate.NEGATIVE = (generate.NEGATIVE.replace(", scenery", "").replace(", green", "")
                         + ", text, letters, words, close-up, top-down, perspective, vanishing point, people in the foreground, diagonal railing, bridge, road going into the distance, depth")
    strip = Image.open(START).convert("RGB")
    mask = Image.new("RGB", (TW, TH), (0, 0, 0))
    d = ImageDraw.Draw(mask)
    for x in range(CTX - 256, TW):                                    # a wide soft edge where the new painting starts
        v = min(255, int(255 * (x - (CTX - 256)) / 320))
        d.line([(x, 0), (x, TH)], fill=(v, v, v))
    for i, prompt in enumerate(PIECES):
        ctx = strip.crop((strip.width - CTX, 0, strip.width, TH))
        canvas = Image.new("RGB", (TW, TH))
        canvas.paste(ctx, (0, 0))
        flipped = ctx.transpose(Image.FLIP_LEFT_RIGHT)
        for k, x in enumerate(range(CTX, TW, CTX)):
            canvas.paste(flipped if k % 2 == 0 else ctx, (x, 0))
        ground = ctx.crop((0, TH - 260, CTX, TH))                        # the ground runs straight on
        for x in range(CTX, TW, CTX):
            canvas.paste(ground, (x, TH - 260))
        canvas = canvas.filter(ImageFilter.GaussianBlur(3))
        canvas.paste(ctx, (0, 0))
        out = piece(prompt, canvas, mask, 1700 + i)
        out.save(os.path.join(OUT, f"piece_{i + 1}.png"))
        grown = Image.new("RGB", (strip.width - CTX + TW, TH))
        grown.paste(strip, (0, 0))
        fade = Image.new("L", (TW, TH), 255)                          # blend the overlap so no seam shows
        fd = ImageDraw.Draw(fade)
        for x in range(CTX):
            fd.line([(x, 0), (x, TH)], fill=int(255 * min(1, max(0, (x - 128) / 320))))
        grown.paste(out, (strip.width - CTX, 0), fade)
        strip = grown
        strip.save(os.path.join(OUT, "street_raw.png"))
        print("piece", i + 1, "width", strip.width, flush=True)


def cut():
    raw = Image.open(os.path.join(OUT, "street_raw.png")).convert("RGB")
    w = round(raw.width / 6.4)
    cells = raw.resize((w, 180), Image.BOX).quantize(colors=96).convert("RGB")
    cells.resize((w * 2, 360), Image.NEAREST).save(ASSET)
    cells.resize((w // 2, 90)).save(os.path.join(OUT, "street_preview.png"))
    print("street", w * 2, "x 360")


if __name__ == "__main__":
    for job in sys.argv[1:] or ["paint", "cut"]:
        {"paint": paint, "cut": cut}[job]()
