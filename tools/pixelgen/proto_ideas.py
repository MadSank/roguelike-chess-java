r"""
Short test clips, one per idea for the opening walk, each with the opening music (beats 15-29; his footsteps
start on beat 17, one a beat). Not used by the game.
  sound  - idea 2: he is only heard; puddles ripple, a beggar flinches, neon stutters on each step; reveal at the end
  strobe - idea 3: darkness; lightning on each footstep freezes him mid-stride
  top    - idea 4: straight down from above: hat, shoulders, coat tails, boot tips
  tiny   - idea 5: a tiny figure crossing a huge city
  comic  - idea 6: big stills with slow pushes, moving on the footsteps
Usage (from C:\Ashes):  python tools/pixelgen/proto_ideas.py [sound strobe top tiny comic]
Writes tools/pixelgen/out/proto/idea_<name>.mp4
"""
import math
import os
import random
import subprocess
import sys

from PIL import Image, ImageDraw, ImageEnhance

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
PROTO = os.path.join(generate.OUT, "proto")
CONC = os.path.join(generate.OUT, "concepts")
W, H, FPS, BPM = 480, 360, 24, 96
SPB = 60 / BPM
START, END = 15.0, 29.0


def asset(*p):
    return Image.open(os.path.join(ROOT, *p)).convert("RGBA")


def cells(img, w, h, colours=48):
    return img.convert("RGB").resize((w, h), Image.BOX).quantize(colors=colours).convert("RGB")


def since_step(b):
    """Beats since the last footstep (None before the first)."""
    if b < 17:
        return None
    return b - math.floor(b)


def rain(d, t, n=160, alpha=70):
    for i in range(n):
        rx = (i * 97 + int(t * -60)) % (W + 40) - 20
        ry = int((i * 53 + t * (420 + i % 5 * 60)) % H)
        d.line([(rx, ry), (rx - 3, ry + 12)], fill=(210, 180, 220, alpha))


def encode(name, render):
    frames = os.path.join(PROTO, "frames_" + name)
    os.makedirs(frames, exist_ok=True)
    for f in os.listdir(frames):
        os.remove(os.path.join(frames, f))
    n = int((END - START) * SPB * FPS)
    for i in range(n):
        t = START * SPB + i / FPS
        render(t / SPB, t).convert("RGB").resize((W * 2, H * 2), Image.NEAREST).save(os.path.join(frames, f"f{i:05d}.png"))
    out = os.path.join(PROTO, f"idea_{name}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(frames, "f%05d.png"),
                    "-ss", str(START * SPB), "-t", str((END - START) * SPB), "-i", os.path.join(PROTO, "music", "opening.wav"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", out], check=True)
    print("wrote", out, flush=True)


# ─── idea 2: only heard ─────────────────────────────────────────
def sound():
    raw = Image.open(os.path.join(generate.OUT, "boots", "ground_3_raw.png"))
    back = cells(raw, 320, 120).resize((960, 360), Image.NEAREST)
    beggar = asset("assets", "intro", "beg_cup.png")
    beggar = beggar.resize((beggar.width * 2, beggar.height * 2), Image.NEAREST)
    reveal = Image.open(os.path.join(CONC, "panels_6_2.png")).convert("RGB")
    reveal = reveal.resize((W, int(reveal.height * W / reveal.width)), Image.NEAREST)
    puddles = [(70 + i * 97 % 400, 300 + (i * 37) % 50) for i in range(9)]

    def render(b, t):
        cam = (b - START) * 22                                         # the camera glides along at his pace
        img = Image.new("RGB", (W, H))
        img.paste(back, (-int(cam) % 480 - 480, 0))
        img.paste(back, (-int(cam) % 480, 0))
        d = ImageDraw.Draw(img, "RGBA")
        s = since_step(b)
        if s is not None and s < 0.12:                                # the neon stutters on the step
            d.rectangle([0, 0, W, 240], fill=(0, 0, 0, 110))
        bx = int(330 - cam * 1.0)                                      # a beggar he passes: flinches back on each step
        if -120 < bx < W:
            jolt = 6 if s is not None and s < 0.2 and b > 19 else 0
            img.paste(beggar, (bx - jolt, 312 - beggar.height), beggar)
        for k, (px, py) in enumerate(puddles):                        # every puddle shivers when he steps
            x = int(px - cam) % (W + 80) - 40
            d.ellipse([x - 26, py - 3, x + 26, py + 3], fill=(40, 20, 50, 160))
            if s is not None:
                for ring in range(3):
                    r = (s * 40 + ring * 9) * (0.6 + 0.1 * (k % 4))
                    a = max(0, int(200 * (1 - s) - ring * 50))
                    d.ellipse([x - r, py - r * 0.18, x + r, py + r * 0.18], outline=(230, 140, 230, a))
        rx = int(W - (b - 20) * 160)                                   # a rat bolts at the steps
        if 20 < b < 23:
            d.ellipse([rx, 326, rx + 14, 332], fill=(20, 16, 18))
            d.line([(rx + 14, 329), (rx + 26, 327)], fill=(40, 30, 34))
        rain(d, t)
        if b > 26:                                                     # the reveal: him at the door
            k = min(1.0, (b - 26) / 1.2)
            frame = Image.new("RGB", (W, H))
            frame.paste(reveal, (0, (H - reveal.height) // 2))
            img = Image.blend(img, frame, k)
        return img
    encode("sound", render)


# ─── idea 3: lightning strobe ──────────────────────────────────
def strobe():
    street = Image.open(os.path.join(ROOT, "assets", "intro", "street.png")).convert("RGB")
    walk = asset("assets", "intro", "walk_bare.png")
    frames = [walk.crop((i * 26, 0, i * 26 + 26, 60)).resize((78, 180), Image.NEAREST) for i in range(4)]

    def render(b, t):
        x = 140 + max(0, b - 16.5) * 34                               # world x of his feet
        cam = max(0, int(x - 180))
        lit = street.crop((cam, 0, cam + W, H))
        s = since_step(b)
        flash = math.exp(-s * 9) if s is not None else (math.exp(-((b - 15.4) % 10) * 9) if b > 15.4 else 0)
        dark = ImageEnhance.Brightness(lit).enhance(0.08)
        img = Image.blend(dark, ImageEnhance.Brightness(lit).enhance(1.6), min(1, flash))
        tint = Image.new("RGB", (W, H), (200, 160, 255))
        img = Image.blend(img, tint, 0.25 * flash)
        pose = frames[1 if (math.floor(b) % 2) else 3] if s is not None else frames[0]
        sil = Image.new("RGBA", pose.size)
        sp, pp = sil.load(), pose.load()
        for yy in range(pose.height):                                  # in the dark he is a black shape; the flash shows him
            for xx in range(pose.width):
                r, g, bb, a = pp[xx, yy]
                if a:
                    m = min(1.0, flash * 1.2)
                    sp[xx, yy] = (int(r * m), int(g * m), int(bb * m), 255)
        img.paste(sil, (int(x - cam - 39), 326 - 180), sil)
        d = ImageDraw.Draw(img, "RGBA")
        rain(d, t, 200, int(40 + 160 * flash))
        if s is not None and s < 0.06:                                 # the bolt itself, now and then
            rnd = random.Random(int(b))
            if rnd.random() < 0.5:
                px, py = rnd.randrange(60, 420), 0
                for _ in range(10):
                    nx, ny = px + rnd.randrange(-20, 20), py + rnd.randrange(10, 24)
                    d.line([(px, py), (nx, ny)], fill=(255, 240, 255), width=2)
                    px, py = nx, ny
        return img
    encode("strobe", render)


# ─── idea 4: straight down from above ───────────────────────────
def top():
    guard = generate.clean(Image.open(os.path.join(PROTO, "topb_4_raw.png")), tol=40).convert("RGBA")
    guard = guard.resize((guard.width * 2, guard.height * 2), Image.NEAREST).rotate(-90, expand=True)   # walking right
    ground = cells(Image.open(os.path.join(PROTO, "topground_1_raw.png")).rotate(90, expand=True), 210, 120).resize((840, 480), Image.NEAREST)

    def render(b, t):
        walked = max(0, b - 16.5) * 36
        img = Image.new("RGB", (W, H))
        off = int(walked) % ground.width
        img.paste(ground, (-off, -60))
        img.paste(ground, (-off + ground.width, -60))
        d = ImageDraw.Draw(img, "RGBA")
        walking = b > 16.5
        ph = (b - 16.5) * math.pi if walking else 0
        cx, cy = 240, 180
        for side in (-1, 1):                                          # boot tips poke out front and back in turn
            reach = 26 * math.sin(ph) * side if walking else 0
            d.ellipse([cx + reach - 9, cy + side * 14 - 6, cx + reach + 13, cy + side * 14 + 6], fill=(14, 12, 16))
            d.point((cx + reach + 9, cy + side * 14 - 3), fill=(120, 100, 130))
        sway = 4 * math.sin(ph) if walking else 0
        g = guard.rotate(sway, resample=Image.NEAREST, expand=True)
        img.paste(g, (cx - g.width // 2 - 6, cy - g.height // 2), g)
        d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], outline=(200, 80, 180, 120))   # neon catching the hat brim
        for i in range(120):                                          # rain seen from above: drops landing, rings
            rx, ry = (i * 131 + int(t * 7)) % W, (i * 71) % H
            age = (t * 2 + i * 0.37) % 1
            d.ellipse([rx - age * 8, ry - age * 8, rx + age * 8, ry + age * 8], outline=(220, 160, 230, int(140 * (1 - age))))
        return img
    encode("top", render)


# ─── idea 5: tiny figure, huge city ─────────────────────────────
def tiny():
    city = Image.open(os.path.join(ROOT, "assets", "intro", "city.png")).convert("RGB")

    def figure(img, x, y, b, walking):
        """A small black silhouette (drawn at 1x then doubled, so it stays crisp pixels)."""
        ph = (b - 16.5) * math.pi if walking else 0
        f = Image.new("RGBA", (16, 26))
        d = ImageDraw.Draw(f)
        black = (6, 4, 8, 255)
        d.rectangle([6, 0, 9, 4], fill=black)                         # top hat
        d.rectangle([4, 4, 11, 5], fill=black)                        # brim
        d.rectangle([6, 5, 9, 8], fill=black)                         # head
        d.polygon([(4, 8), (11, 8), (12, 18), (3, 18)], fill=black)   # coat
        for side in (-1, 1):
            sw = round(math.sin(ph) * side * 3) if walking else 0
            d.line([(8, 17), (8 + sw, 25)], fill=black, width=2)
        d.point((10, 6), fill=(240, 236, 230, 255))                    # the white of his mask catching the light
        f = f.resize((32, 52), Image.NEAREST)
        img.paste(f, (x - 16, y - 52), f)

    def render(b, t):
        img = city.crop((int((b - START) * 6), 0, int((b - START) * 6) + W, H)) if city.width >= W else city.resize((W, H))
        img = img.copy()
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle([0, 286, W, 292], fill=(20, 12, 22))              # the skywalk
        d.line([(0, 286), (W, 286)], fill=(150, 70, 140))
        for x in range(0, W, 24):
            d.line([(x, 276), (x, 286)], fill=(20, 12, 22))
        d.line([(0, 276), (W, 276)], fill=(30, 18, 32))
        walking = b > 16.5
        x = 60 + max(0, b - 16.5) * 24 - (b - START) * 6
        figure(img, int(x), 287, b, walking)
        rain(d, t, 220, 50)
        return img
    encode("tiny", render)


# ─── idea 6: moving comic ───────────────────────────────────────
def comic():
    names = ["panels_1_2", "panels_2_1", "panels_3_2", "panels_4_1", "panels_5_2", "panels_6_2"]
    stills = [Image.open(os.path.join(CONC, n + ".png")).convert("RGB") for n in names]
    beats = [15, 17, 19, 21, 23, 25, 29]                             # each still holds for two footsteps

    def shot(i, b):
        s = stills[i]
        k = (b - beats[i]) / (beats[i + 1] - beats[i])                # a slow push in and drift
        z = 1.0 + 0.12 * k
        w, h = int(W * z), int(W * z * s.height / s.width)
        big = s.resize((w, h), Image.NEAREST)
        frame = Image.new("RGB", (W, H))
        frame.paste(big, (-(w - W) // 2 - int(10 * k * (1 if i % 2 else -1)), (H - h) // 2))
        return frame

    def render(b, t):
        i = max(0, min(len(stills) - 1, max(j for j in range(len(stills)) if beats[j] <= b)))
        img = shot(i, b)
        if i + 1 < len(stills) and b > beats[i + 1] - 0.35:            # cross-fade into the next on the footstep
            img = Image.blend(img, shot(i + 1, b), (b - (beats[i + 1] - 0.35)) / 0.35)
        d = ImageDraw.Draw(img, "RGBA")
        s = since_step(b)
        if s is not None and s < 0.1:
            d.rectangle([0, 0, W, H], fill=(255, 220, 255, int(60 * (1 - s / 0.1))))   # a pulse on each step
        d.rectangle([0, 0, W, 36], fill=(0, 0, 0))                    # letterbox
        d.rectangle([0, H - 36, W, H], fill=(0, 0, 0))
        rain(d, t, 140, 50)
        return img
    encode("comic", render)


if __name__ == "__main__":
    jobs = {"sound": sound, "strobe": strobe, "top": top, "tiny": tiny, "comic": comic}
    for j in sys.argv[1:] or list(jobs):
        jobs[j]()
