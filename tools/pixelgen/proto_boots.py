r"""
A test clip for the opening idea "only his boots": the camera low on the walkway, his boots stepping one footstep a
beat, his hand hanging at the top of the frame with the White Smile mask dangling from it by the strap (so you know
which of them this is). The boot is one generated picture moved like a paper cut-out: heel lifts, it swings forward
on an arc, lands heel first on the beat with a splash. Renders out/proto/boots.mp4 with the opening music.

Usage (from C:\Ashes, after the boot/ground pictures exist in out/boots and Music has written out/proto/music):
  python tools/pixelgen/proto_boots.py [start_beat] [end_beat]
"""
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
BOOTS = os.path.join(generate.OUT, "boots")
PROTO = os.path.join(generate.OUT, "proto")
W, H, FPS, BPM = 480, 360, 24, 96
SPB = 60 / BPM
K = 3                                    # cells -> screen pixels
STEP = 104                               # screen px the body moves per beat (one stride)
GROUND = 322                             # where soles rest
HIP = 230                                # his body's screen x (the camera follows him)


def cells(img, w, h):
    return img.convert("RGB").resize((w, h), Image.BOX).quantize(colors=48).convert("RGB")


def load():
    boot = generate.clean(Image.open(os.path.join(BOOTS, "boot_2_raw.png")), tol=40).convert("RGBA")
    bp = boot.load()
    for y in range(boot.height):                                    # the grey floor shadow left under the sole
        for x in range(boot.width):
            r, g, b, a = bp[x, y]
            if a and y > boot.height * 0.8 and max(r, g, b) - min(r, g, b) < 14 and max(r, g, b) > 90:
                bp[x, y] = (0, 0, 0, 0)
    boot = boot.crop(boot.getbbox())
    boot = boot.resize((boot.width * 2, boot.height * 2), Image.NEAREST)
    far = Image.eval(boot, lambda v: v)
    px = far.load()
    for y in range(far.height):
        for x in range(far.width):
            r, g, b, a = px[x, y]
            if a:
                px[x, y] = (r * 45 // 100, g * 40 // 100, b * 50 // 100, a)
    raw = Image.open(os.path.join(BOOTS, "ground_3_raw.png"))
    back = cells(raw, 320, 120).resize((960, 360), Image.NEAREST)
    strip = Image.new("RGB", (960 * 2, 360))
    strip.paste(back, (0, 0))
    strip.paste(back.transpose(Image.FLIP_LEFT_RIGHT), (960, 0))
    smile = Image.open(os.path.join(HERE, "..", "..", "assets", "people", "white_smile.png")).convert("RGBA").crop((18, 34, 47, 60))
    sp = smile.load()
    for y in range(smile.height):                                   # keep the mask: between its pale edges, row by row
        xs = [x for x in range(smile.width) if sp[x, y][3] and max(sp[x, y][:3]) > 140]
        for x in range(smile.width):
            if not xs or x < min(xs) or x > max(xs):
                sp[x, y] = (0, 0, 0, 0)
    smile = smile.resize((smile.width * 2, smile.height * 2), Image.NEAREST)
    cloth = Image.open(os.path.join(BOOTS, "trouser_2_raw.png")).convert("L").crop((140, 420, 250, 880))
    cloth = cloth.resize((cloth.width // 4, cloth.height // 4), Image.BOX)           # onto the pixel grid
    vals = list(cloth.get_flattened_data()) if hasattr(cloth, "get_flattened_data") else list(cloth.getdata())
    lo, hi = min(vals), max(vals)
    near_c, far_c = Image.new("RGB", cloth.size), Image.new("RGB", cloth.size)
    for y in range(cloth.height):                                   # its light and shade, recoloured to dark plum wool
        for x in range(cloth.width):
            fold = ((cloth.getpixel((x, y)) - lo) / max(1, hi - lo)) ** 1.6
            u = (x + 0.5) / cloth.width                             # round it: lit a third of the way across, dark at the sides
            round_ = max(0.0, math.cos((u - 0.33) * math.pi * 1.15)) ** 0.8
            crease = 0.25 if (y * 7 + x * 3) % 23 == 0 and 0.2 < u < 0.8 else 0
            v = max(0.0, min(1.0, 0.15 + 0.65 * round_ * (0.5 + 0.5 * fold) - crease))
            near_c.putpixel((x, y), (int(16 + 70 * v), int(11 + 50 * v), int(20 + 80 * v)))
            far_c.putpixel((x, y), (int(9 + 30 * v), int(7 + 22 * v), int(12 + 36 * v)))
    hand = generate.clean(Image.open(os.path.join(BOOTS, "hand_1_raw.png")), tol=40).convert("RGBA")
    hand = hand.crop((0, 20, hand.width, hand.height))              # sleeve from the cuff's elbow down, fist, chain
    hand = hand.resize((hand.width * 2, hand.height * 2), Image.NEAREST)
    return boot, far, strip, smile, (near_c, far_c), hand


def foot(b, phase):
    """Screen x of the sole's middle, lift above the ground, and tilt (degrees, + = toe down) for one foot.
    It plants at beats where (b - phase) is a whole even number; stance 1.5 beats, swing 0.5."""
    c = (b - phase) % 2                                             # 0 = just planted
    front, back = HIP + 0.75 * STEP, HIP - 0.75 * STEP
    if c < 1.5:                                                     # planted: the ground carries it back
        x = front - c * STEP
        tilt = -8 * max(0, 1 - c / 0.15)                            # heel strike, toe comes down
        if c > 1.2:
            tilt = 22 * (c - 1.2) / 0.3                             # heel peels up, toe stays
        return x, 0, tilt
    s = (c - 1.5) / 0.5                                             # swing
    e = s * s * (3 - 2 * s)
    x = back + (front - back) * e
    lift = math.sin(math.pi * s) * 34
    tilt = 22 * (1 - s) - 8 * s
    return x, lift, tilt


def leg(img, top_y, foot_x, ankle_y, dark, cloth):
    """A trouser leg from under the coat down into the boot: the generated wool, stretched along the leg row by row."""
    tex = cloth[1] if dark else cloth[0]
    kx = HIP + (foot_x - HIP) * 0.45
    top_w, bot_w = 60, 50
    rows = int(ankle_y + 8 - top_y)
    for r in range(max(0, rows)):
        f = r / max(1, rows - 1)
        cx = kx + (foot_x - kx) * f
        w = int(top_w + (bot_w - top_w) * f) + (6 if f > 0.9 else 0)  # bunched where it is tucked in
        src = tex.crop((0, int(f * (tex.height - 1)), tex.width, int(f * (tex.height - 1)) + 1)).resize((w, 1), Image.NEAREST)
        img.paste(src, (int(cx - w / 2), int(top_y + r)))
    d = ImageDraw.Draw(img)
    if not dark:
        d.line([(kx - top_w / 2, top_y), (foot_x - bot_w / 2, ankle_y)], fill=(150, 70, 140), width=2)   # neon on its edge


def frame(b, t, boot, far, strip, smile, cloth, hand, splashes):
    img = Image.new("RGB", (W, H))
    walked = max(0.0, b - 16.5) * STEP if b < 95.5 else 79 * STEP
    off = int(walked) % strip.width
    top = strip.crop((0, 0, strip.width, 240))                      # far: slower
    farx = int(walked * 0.35) % strip.width
    for k in (0, 1):
        img.paste(top, (-farx + k * strip.width, 0))
    ground = strip.crop((0, 240, strip.width, 360))                 # near ground: moves with his planted foot
    for k in (0, 1):
        img.paste(ground, (-off + k * strip.width, 240))
    d = ImageDraw.Draw(img, "RGBA")
    walking = 16.5 <= b < 95.5
    feet = []
    for phase, dark in ((1.0, True), (0.0, False)):                 # far foot plants on odd beats, near on even
        if walking:
            x, lift, tilt = foot(b, phase)
        else:
            x, lift, tilt = HIP + (-30 if dark else 30), 0, 0
        feet.append((x, lift, tilt, dark))
    for x, lift, tilt, dark in feet:                                # legs first, then boots on top
        bt = far if dark else boot
        ankle = GROUND - lift - bt.height + 10
        leg(img, 40, x - bt.width * 0.14, ankle, dark, cloth)
    for x, lift, tilt, dark in feet:
        bt = (far if dark else boot).rotate(-tilt, resample=Image.NEAREST, expand=True)
        img.paste(bt, (int(x - bt.width / 2), int(GROUND - lift - bt.height + 4)), bt)
    d = ImageDraw.Draw(img, "RGBA")
    sway = 10 * math.sin(math.pi * (b - 0.5)) if walking else 2 * math.sin(t * 1.5)   # the coat's hem, swinging with the stride
    d.polygon([(HIP - 110, 0), (HIP + 90, 0), (HIP + 84 + sway, 64), (HIP + 20 + sway * 0.6, 72), (HIP - 40 + sway * 0.3, 66), (HIP - 104, 58)], fill=(16, 11, 18))
    d.line([(HIP + 90, 0), (HIP + 84 + sway, 64)], fill=(120, 56, 116), width=2)
    d.line([(HIP - 104, 58), (HIP - 40 + sway * 0.3, 66), (HIP + 20 + sway * 0.6, 72), (HIP + 84 + sway, 64)], fill=(70, 40, 72), width=2)
    hand_x, hand_y = HIP + 130, 40                                  # his hand, the mask dangling from it by the strap
    swing = 0.12 * math.sin(math.pi * (b - 0.5)) if walking else 0.02 * math.sin(t * 2)   # his arm swings a little
    arm = hand.rotate(-math.degrees(swing), resample=Image.NEAREST, expand=True, center=(hand.width // 2, 0))
    img.paste(arm, (int(hand_x - arm.width / 2), -40), arm)
    ap = arm.load()                                                 # the end of the chain: its lowest pixel
    end = max(((x, y) for y in range(arm.height) for x in range(arm.width) if ap[x, y][3]), key=lambda q: q[1])
    hand_x, hand_y = int(hand_x - arm.width / 2) + end[0], -40 + end[1]
    swing = 0.35 * math.sin(math.pi * (b - 0.6)) if walking else 0.05 * math.sin(t * 2)    # the mask swings after it
    mx, my = hand_x + math.sin(swing) * 6, hand_y + math.cos(swing) * 6
    d.line([(hand_x, hand_y), (mx, my)], fill=(90, 86, 96), width=1)
    m = smile.rotate(-math.degrees(swing), resample=Image.NEAREST, expand=True)
    img.paste(m, (int(mx - m.width / 2), int(my - 1)), m)
    for (sx, born) in splashes:                                     # splashes where a heel lands
        age = t - born
        if 0 <= age < 0.45:
            for k in range(10):
                ang = math.pi * (0.15 + 0.07 * k)
                r = 10 + age * 120
                d.point((sx - (walked - born_walked(born)) + math.cos(ang) * r * (1 if k % 2 else -1),
                         GROUND - math.sin(ang) * r * 0.7 + age * age * 300), fill=(220, 150, 220, int(220 * (1 - age / 0.45))))
            d.ellipse([sx - 30 - age * 60, GROUND + 2, sx + 30 + age * 60, GROUND + 8], outline=(200, 120, 200, int(160 * (1 - age / 0.45))))
    for i in range(160):                                            # rain
        rx = (i * 97 + int(t * -60)) % (W + 40) - 20
        ry = int((i * 53 + t * (420 + i % 5 * 60)) % H)
        d.line([(rx, ry), (rx - 3, ry + 12)], fill=(210, 180, 220, 70))
    return img


def born_walked(born):
    return max(0.0, born / SPB - 16.5) * STEP


def main():
    start = float(sys.argv[1]) if len(sys.argv) > 1 else 15
    end = float(sys.argv[2]) if len(sys.argv) > 2 else 27
    boot, far, strip, smile, cloth, hand = load()
    frames_dir = os.path.join(PROTO, "frames")
    os.makedirs(frames_dir, exist_ok=True)
    for f in os.listdir(frames_dir):
        os.remove(os.path.join(frames_dir, f))
    n = int((end - start) * SPB * FPS)
    for i in range(n):
        t = start * SPB + i / FPS
        b = t / SPB
        splashes = [(HIP + 0.75 * STEP, beat * SPB) for beat in range(17, 96) if 0 <= t - beat * SPB < 0.5]
        frame(b, t, boot, far, strip, smile, cloth, hand, splashes).resize((W * 2, H * 2), Image.NEAREST).save(os.path.join(frames_dir, f"f{i:05d}.png"))
    out = os.path.join(PROTO, "boots.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(frames_dir, "f%05d.png"),
                    "-ss", str(start * SPB), "-t", str((end - start) * SPB), "-i", os.path.join(PROTO, "music", "opening.wav"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", out], check=True)
    print("wrote", out, n, "frames")


if __name__ == "__main__":
    main()
