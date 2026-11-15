r"""
A second round of test clips for the opening walk (not used by the game), each with the opening music:
  cctv  - the walk seen on the city's security cameras: choppy frame rate, scanlines, timestamps, feeds switching
  hood  - you are the prisoner with a sack over your head, dragged along by him: the street through the weave,
          his boots ahead of you at the bottom, the sack pulled off in the game room
  door  - never outside: the game room in the dark, his footsteps coming closer, light under the door, the door opens
  type  - the footsteps drive big words and shapes on black (title-sequence style), his silhouette striding along
Usage (from C:\Ashes):  python tools/pixelgen/proto_ideas2.py [cctv hood door type]
Writes tools/pixelgen/out/proto/idea_<name>.mp4
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate  # noqa: E402
import proto_ideas as pi  # noqa: E402

ROOT, PROTO, W, H, SPB = pi.ROOT, pi.PROTO, pi.W, pi.H, pi.SPB


def pixel_text(text, scale, colour):
    """Crisp pixel lettering: the small bitmap font, thresholded, blown up."""
    f = ImageFont.load_default()
    box = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((0, 0), text, font=f)
    m = Image.new("L", (box[2] + 2, box[3] + 2))
    ImageDraw.Draw(m).text((1, 1), text, fill=255, font=f)
    m = m.point(lambda v: 255 if v > 110 else 0)
    m = m.resize((m.width * scale, m.height * scale), Image.NEAREST)
    out = Image.new("RGBA", m.size, colour)
    out.putalpha(m)
    return out


def walk_frames(name="walk_bare", k=3):
    w = pi.asset("assets", "intro", name + ".png")
    return [w.crop((i * 26, 0, i * 26 + 26, 60)).resize((26 * k, 60 * k), Image.NEAREST) for i in range(4)]


def step_frame(b):
    if b < 16.5:
        return 0
    return int(math.floor((b - 16.5) * 2 + 0.5)) % 4


# ─── security cameras ───────────────────────────────────────────
def cctv():
    street = Image.open(os.path.join(ROOT, "assets", "intro", "street.png")).convert("RGB")
    frames = walk_frames()
    feeds = [(15, "CAM 03  SKYWALK E"), (19, "CAM 07  SKYWALK E"), (23, "CAM 11  MARKET LVL 9"), (27, "CAM 12  HOUSE DOOR")]

    def render(b, t):
        b = math.floor(b * 8) / 8                                      # the feed runs at a choppy 8 frames a beat
        t = b * SPB
        cam_i = max(i for i, f in enumerate(feeds) if f[0] <= b) if b >= feeds[0][0] else 0
        x = 160 + max(0, b - 16.5) * 38                               # where he is on the street
        view = [x - 260, x - 120, x - 360, x - 200][cam_i]             # each camera hangs somewhere different
        view = int(max(0, min(street.width - W, view)))
        img = street.crop((view, 0, view + W, H))
        f = frames[step_frame(b)]
        img.paste(f, (int(x - view - 39), 326 - f.height), f)
        img = ImageEnhance.Color(img).enhance(0.15)                    # washed-out camera colour, a green cast
        img = Image.blend(img, Image.new("RGB", (W, H), (60, 120, 70)), 0.18)
        img = img.resize((W // 2, H // 2), Image.BOX).resize((W, H), Image.NEAREST)   # low resolution
        d = ImageDraw.Draw(img, "RGBA")
        rnd = random.Random(int(b * 8))
        for y in range(0, H, 2):
            d.line([(0, y), (W, y)], fill=(0, 0, 0, 70))
        for _ in range(300):
            d.point((rnd.randrange(W), rnd.randrange(H)), fill=(200, 220, 200, rnd.randrange(30, 90)))
        if rnd.random() < 0.08:                                        # a tracking glitch
            gy = rnd.randrange(H)
            d.rectangle([0, gy, W, gy + 6], fill=(220, 240, 220, 60))
        name = feeds[cam_i][1]
        secs = int(23 * 3600 + 41 * 60 + 7 + t)
        img.paste(pt := pixel_text(name, 2, (220, 240, 220)), (16, 14), pt)
        stamp = "%02d:%02d:%02d" % (secs // 3600 % 24, secs // 60 % 60, secs % 60)
        img.paste(st := pixel_text(stamp, 2, (220, 240, 220)), (W - st.width - 16, 14), st)
        if int(t * 2) % 2 == 0:
            d.ellipse([16, H - 30, 26, H - 20], fill=(230, 40, 40))
            img.paste(rc := pixel_text("REC", 2, (230, 60, 60)), (32, H - 34), rc)
        if b - feeds[cam_i][0] < 0.15 and cam_i > 0:                  # the switch between feeds
            img = Image.new("RGB", (W, H), (20, 30, 22))
        return img
    pi.encode("cctv", render)


# ─── through the hood ───────────────────────────────────────────
def hood():
    street = Image.open(os.path.join(ROOT, "assets", "intro", "street.png")).convert("RGB")
    room = Image.open(os.path.join(PROTO, "room_104.6.png")).convert("RGB").resize((W, H), Image.NEAREST)
    boot = generate.clean(Image.open(os.path.join(generate.OUT, "boots", "boot_2_raw.png")), tol=40).convert("RGBA")
    boot = boot.crop(boot.getbbox())
    boot = boot.resize((boot.width * 3 // 2, boot.height * 3 // 2), Image.NEAREST)
    weave = Image.new("RGBA", (W, H))                                  # the sack: coarse threads, light through the gaps
    wd = ImageDraw.Draw(weave)
    rnd = random.Random(4)
    for y in range(0, H, 6):
        wd.rectangle([0, y, W, y + 2], fill=(46, 34, 22, 150))
    for x in range(0, W, 6):
        wd.rectangle([x, 0, x + 2, H], fill=(56, 42, 28, 120))
    for _ in range(4000):
        wd.point((rnd.randrange(W), rnd.randrange(H)), fill=(30, 22, 14, 230))
    vignette = Image.new("RGBA", (W, H))
    vd = ImageDraw.Draw(vignette)
    for k in range(40):
        vd.ellipse([-120 + k * 4, -160 + k * 4, W + 120 - k * 4, H + 160 - k * 4], outline=(10, 6, 4, 255 - k * 6), width=4)

    def render(b, t):
        if b > 27.6:                                                   # the sack is pulled off
            k = min(1, (b - 27.6) / 0.5)
            return Image.blend(Image.new("RGB", (W, H), (255, 240, 220)), room, k)
        walked = max(0, b - 16.5) * 38
        bob = 6 * abs(math.sin(math.pi * (b - 16.5))) if b > 16.5 else 0   # you stumble along behind him
        lurch = 3 * math.sin(math.pi * (b - 16.5) / 2) if b > 16.5 else 0
        view = int(walked) % (street.width - W)
        img = street.crop((view, 0, view + W, H)).filter(ImageFilter.GaussianBlur(3))
        img = ImageEnhance.Brightness(img).enhance(1.25)
        d = ImageDraw.Draw(img)
        for side, ph in ((-1, 0.0), (1, 1.0)):                         # his boots, just ahead of you, walking away
            c = ((b - ph) % 2) if b > 16.5 else 0
            lift = math.sin(math.pi * max(0, c - 1.5) / 0.5) * 10 if c > 1.5 else 0
            bx = 240 + side * 30 - 30
            bb = boot.transpose(Image.FLIP_LEFT_RIGHT) if False else boot
            img.paste(bb, (bx - 20, int(H - 90 - lift + bob)), bb)
        img = img.rotate(lurch, resample=Image.BILINEAR)
        img = img.convert("RGBA")
        img.alpha_composite(weave)
        img.alpha_composite(vignette)
        s = pi.since_step(b)
        if s is not None and s < 0.12:                                 # every step jolts you
            img = img.transform(img.size, Image.AFFINE, (1, 0, 0, 0, 1, -4))
        return img.convert("RGB")
    pi.encode("hood", render)


# ─── footsteps approaching the room ─────────────────────────────
def door():
    room = Image.open(os.path.join(PROTO, "room_104.6.png")).convert("RGB").resize((W, H), Image.NEAREST)
    dark = ImageEnhance.Brightness(room).enhance(0.12)
    frames = walk_frames("walk", 2)

    def render(b, t):
        near = max(0.0, min(1.0, (b - 16) / 11))                       # how close the footsteps are
        s = pi.since_step(b)
        flick = 0.06 if s is not None and s < 0.08 else 0             # the lamp shivers on each step
        img = Image.blend(dark, room, 0.08 + 0.25 * near + flick)
        d = ImageDraw.Draw(img, "RGBA")
        opened = min(1, max(0, (b - 27) / 0.8))
        if opened < 1:                                                 # he isn't here yet: the closed door
            d.rectangle([316, 36, 410, 198], fill=(16, 9, 8))             # the wall where he will stand
            d.rectangle([316, 70, 362, 198], fill=(8, 5, 6))
            d.rectangle([316, 196, 362, 198], fill=(255, 210, 140, int(40 + 200 * near)))   # light under it, growing
            if s is not None and 0.15 < s < 0.75 and b > 21:           # his feet crossing the gap
                fx = 318 + int((s - 0.15) / 0.6 * 36)
                d.rectangle([fx, 196, fx + 6, 198], fill=(0, 0, 0))
            if opened > 0:                                             # the door swings open onto light, him in it
                d.rectangle([318, 72, 318 + int(42 * opened), 196], fill=(250, 220, 170))
                f = frames[0]
                sil = Image.new("RGBA", f.size, (0, 0, 0, 0))
                sil.paste((6, 4, 8, 255), (0, 0), f)
                if opened > 0.5:
                    img.paste(sil, (339 - f.width // 2, 198 - f.height), sil)
        return img
    pi.encode("door", render)


# ─── footsteps as typography ────────────────────────────────────
def typeset():
    words = {17: "THE CITY", 18: "NEVER", 19: "SLEEPS.", 20: "", 21: "WORK.", 22: "OBEY.", 23: "PLAY.", 24: "",
             25: "THE HOUSE", 26: "ALWAYS", 27: "WINS.", 28: "ASHES"}
    frames = walk_frames("walk", 2)
    red = (230, 50, 60)

    def render(b, t):
        img = Image.new("RGB", (W, H), (8, 6, 10))
        d = ImageDraw.Draw(img, "RGBA")
        s = pi.since_step(b)
        beat = math.floor(b)
        for k in range(beat - 16):                                     # a bar for every step so far, a rhythm on screen
            x = 24 + k * 34
            if x < W - 24:
                d.rectangle([x, 300, x + 20, 304], fill=red if k % 4 == 3 else (200, 190, 180))
        x = 24 + max(0, b - 16.5) * 34                                 # his silhouette striding along the bars
        f = frames[step_frame(b)]
        sil = Image.new("RGBA", f.size, (0, 0, 0, 0))
        sil.paste((235, 228, 216, 255), (0, 0), f)
        img.paste(sil, (int(x) - 26, 296 - f.height), sil)
        word = words.get(beat, "") if b >= 17 else ""
        if word:
            scale = 9 if word == "ASHES" else 6
            col = red if word in ("WINS.", "ASHES", "OBEY.") else (235, 228, 216)
            tx = pixel_text(word, scale, col)
            punch = 1 + 0.15 * math.exp(-(s or 0) * 10)               # slams in on the step
            tx = tx.resize((int(tx.width * punch), int(tx.height * punch)), Image.NEAREST)
            img.paste(tx, ((W - tx.width) // 2, 120 - tx.height // 2), tx)
        if s is not None and s < 0.06:
            d.rectangle([0, 0, W, H], fill=(255, 255, 255, 30))
        return img
    pi.encode("type", render)


if __name__ == "__main__":
    jobs = {"cctv": cctv, "hood": hood, "door": door, "type": typeset}
    for j in sys.argv[1:] or list(jobs):
        jobs[j]()
