#!/usr/bin/env python3
"""Ask the Goldfish. He'll Tell You It Wasn't Me.

A wide-eyed tabby performs a paws-up shrug beside a toppled coffee mug,
while a wet pawprint trail, a coffee-stained paw, and a pointing goldfish
tell a different story. Procedural PIL, deterministic, no network.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersample factor; final image is 1024x1024
W = H = 1024


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(coords):
    return [(sc(x), sc(y)) for x, y in coords]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# palette — warm storybook kitchen
WALL_TOP = (250, 222, 178)
WALL_BOT = (243, 188, 138)
TABLE_TOP = (196, 138, 86)
TABLE_BOT = (156, 102, 60)
FUR = (232, 146, 66)       # orange tabby
FUR_DARK = (196, 108, 42)
FUR_LIGHT = (246, 184, 110)
CREAM = (252, 238, 214)
PINK = (244, 150, 150)
COFFEE = (74, 42, 24)
COFFEE_LT = (110, 68, 38)
INK = (58, 36, 26)


def gradient(size, top, bot):
    img = Image.new("RGB", size, top)
    d = ImageDraw.Draw(img)
    for y in range(size[1]):
        d.line([(0, y), (size[0], y)], fill=lerp(top, bot, y / max(1, size[1] - 1)))
    return img


def soft_shadow(base, cx, cy, rx, ry, alpha=90):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), fill=(60, 30, 12, alpha))
    layer = layer.filter(ImageFilter.GaussianBlur(sc(14)))
    base.alpha_composite(layer)


def capsule(d, p0, p1, width, fill):
    d.line(pts([p0, p1]), fill=fill, width=int(sc(width)))
    r = width / 2
    for p in (p0, p1):
        d.ellipse(box(p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=fill)


def pawprint(d, cx, cy, size, angle, colour):
    """One wet coffee pawprint: main pad + four toes, rotated by angle (deg)."""
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)

    def place(dx, dy, rx, ry):
        x = cx + dx * ca - dy * sa
        y = cy + dx * sa + dy * ca
        d.ellipse(box(x - rx, y - ry, x + rx, y + ry), fill=colour)

    place(0, size * 0.28, size * 0.52, size * 0.42)
    for dx, dy in ((-0.62, -0.34), (-0.22, -0.58), (0.22, -0.58), (0.62, -0.34)):
        place(dx * size, dy * size, size * 0.20, size * 0.27)


def draw_scene():
    img = Image.new("RGBA", (sc(W), sc(H)), WALL_TOP + (255,))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- wall gradient + warm light disc behind cat (halo of innocence) ----
    wall = gradient((sc(W), sc(716)), WALL_TOP, WALL_BOT).convert("RGBA")
    img.alpha_composite(wall, (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse(box(560 - 330, 420 - 330, 560 + 330, 420 + 330),
               fill=(255, 240, 200, 120))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(sc(60))))
    d = ImageDraw.Draw(img, "RGBA")

    # arched window, upper left, morning light
    d.rounded_rectangle(box(66, 70, 300, 430), radius=sc(110),
                        fill=(255, 243, 210, 255), outline=(150, 96, 58, 255),
                        width=int(sc(10)))
    d.rectangle(box(66, 250, 300, 430), fill=(255, 243, 210, 255))
    d.rounded_rectangle(box(66, 70, 300, 430), radius=sc(110),
                        outline=(150, 96, 58, 255), width=int(sc(10)))
    d.line(pts([(183, 78), (183, 430)]), fill=(150, 96, 58, 255), width=int(sc(8)))
    d.line(pts([(72, 258), (294, 258)]), fill=(150, 96, 58, 255), width=int(sc(8)))
    # little sun + hill in window
    d.ellipse(box(105, 120, 165, 180), fill=(250, 196, 84, 255))
    d.polygon(pts([(72, 430), (138, 348), (208, 402), (294, 338), (294, 430)]),
              fill=(186, 208, 150, 255))
    d.line(pts([(72, 258), (294, 258)]), fill=(150, 96, 58, 255), width=int(sc(8)))
    d.line(pts([(183, 78), (183, 430)]), fill=(150, 96, 58, 255), width=int(sc(8)))

    # small framed picture, upper right (a fish, foreshadowing the witness)
    d.rounded_rectangle(box(796, 92, 958, 252), radius=sc(14),
                        fill=(214, 236, 238, 255), outline=(150, 96, 58, 255),
                        width=int(sc(9)))
    d.ellipse(box(838, 150, 916, 198), fill=(240, 140, 60, 255))
    d.polygon(pts([(912, 174), (942, 148), (942, 200)]), fill=(240, 140, 60, 255))
    d.ellipse(box(852, 164, 866, 178), fill=(40, 40, 40, 255))

    # ---- table ----
    table = gradient((sc(W), sc(H - 700)), TABLE_TOP, TABLE_BOT).convert("RGBA")
    img.alpha_composite(table, (0, sc(700)))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle(box(0, 694, W, 712), fill=(188, 128, 78, 255))  # table lip light
    rng = random.Random(42)
    for i in range(46):  # wood grain streaks
        y = rng.uniform(724, 1006)
        x = rng.uniform(-60, 900)
        ln = rng.uniform(90, 320)
        d.line(pts([(x, y), (x + ln, y + rng.uniform(-4, 4))]),
               fill=(96, 56, 30, rng.randint(28, 60)), width=int(sc(rng.uniform(2, 4))))

    soft_shadow(img, 560, 906, 250, 42, 100)
    soft_shadow(img, 205, 902, 150, 30, 100)
    soft_shadow(img, 862, 884, 118, 26, 90)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- the cat ----
    cx = 560
    # tail curling round the right side, striped, tip flicking up
    tail = [(690, 868), (786, 876), (852, 838), (864, 772)]
    for i in range(len(tail) - 1):
        capsule(d, tail[i], tail[i + 1], 58 - i * 6, FUR + (255,))
    for tx in (760, 812):
        d.line(pts([(tx, 848), (tx + 6, 900)]), fill=FUR_DARK + (255,),
               width=int(sc(13)))
    capsule(d, tail[-2], tail[-1], 44, FUR_DARK + (255,))
    d.ellipse(box(864 - 20, 772 - 20, 864 + 20, 772 + 20), fill=CREAM + (255,))

    # body
    d.ellipse(box(cx - 178, 478, cx + 178, 902), fill=FUR + (255,))
    d.ellipse(box(cx - 178, 478, cx + 60, 902), fill=FUR_LIGHT + (110,))  # light side
    d.ellipse(box(cx - 104, 580, cx + 104, 896), fill=CREAM + (255,))  # belly
    # hind paws
    for hx in (cx - 128, cx + 128):
        d.ellipse(box(hx - 62, 848, hx + 62, 906), fill=FUR + (255,))
        for t in (-30, 0, 30):
            d.line(pts([(hx + t, 856), (hx + t, 880)]), fill=FUR_DARK + (255,),
                   width=int(sc(5)))

    # raised forelegs — the shrug. Paws up, palms out.
    capsule(d, (cx - 128, 600), (cx - 238, 452), 76, FUR + (255,))
    capsule(d, (cx + 128, 600), (cx + 238, 452), 76, FUR + (255,))
    for px, py, stained in ((cx - 252, 428, False), (cx + 252, 428, True)):
        d.ellipse(box(px - 56, py - 62, px + 56, py + 62), fill=FUR + (255,))
        d.ellipse(box(px - 40, py - 46, px + 40, py + 46), fill=CREAM + (255,))
        # toe beans + main pad
        for tx, ty in ((-30, -34), (-10, -44), (12, -44), (32, -32)):
            d.ellipse(box(px + tx - 11, py + ty - 14, px + tx + 11, py + ty + 14),
                      fill=PINK + (255,))
        d.ellipse(box(px - 24, py - 6, px + 24, py + 34), fill=PINK + (255,))
        if stained:
            # coffee all over the pad. The evidence points at the actor.
            d.ellipse(box(px - 30, py - 16, px + 34, py + 40), fill=COFFEE + (215,))
            d.ellipse(box(px + 6, py - 52, px + 34, py - 24), fill=COFFEE + (215,))
            d.ellipse(box(px - 40, py - 44, px - 16, py - 20), fill=COFFEE + (200,))

    # ears
    for ex, flip in ((cx - 128, -1), (cx + 128, 1)):
        d.polygon(pts([(ex - 62 * flip, 322), (ex + 30 * flip, 168),
                       (ex + 78 * flip, 330)]), fill=FUR + (255,))
        d.polygon(pts([(ex - 34 * flip, 308), (ex + 26 * flip, 204),
                       (ex + 52 * flip, 312)]), fill=PINK + (255,))
    # head
    d.ellipse(box(cx - 176, 238, cx + 176, 560), fill=FUR + (255,))
    d.ellipse(box(cx - 176, 238, cx + 40, 560), fill=FUR_LIGHT + (100,))
    # forehead + cheek stripes
    for sx in (-56, 0, 56):
        capsule(d, (cx + sx, 252), (cx + sx, 306), 17, FUR_DARK + (255,))
    # muzzle
    d.ellipse(box(cx - 92, 428, cx + 92, 548), fill=CREAM + (255,))
    # gentle relaxed brows — serene innocence, not caught-and-alarmed
    d.arc(box(cx - 112, 320, cx - 34, 370), 202, 338, fill=(96, 60, 38, 255),
          width=int(sc(7)))
    d.arc(box(cx + 34, 320, cx + 112, 370), 202, 338, fill=(96, 60, 38, 255),
          width=int(sc(7)))
    # wide eyes, glancing sideways toward the mug (guilty glance)
    for ex in (cx - 74, cx + 74):
        d.ellipse(box(ex - 47, 344, ex + 47, 446), fill=(255, 255, 255, 255))
        d.ellipse(box(ex - 48, 352, ex + 14, 438), fill=(88, 168, 96, 255))  # iris, shifted left
        d.ellipse(box(ex - 38, 368, ex - 4, 424), fill=(30, 26, 24, 255))  # pupil
        d.ellipse(box(ex - 34, 362, ex - 16, 380), fill=(255, 255, 255, 255))
        d.ellipse(box(ex - 6, 404, ex + 6, 416), fill=(255, 255, 255, 220))
        d.ellipse(box(ex - 47, 344, ex + 47, 446), outline=INK + (255,),
                  width=int(sc(6)))
    # nose + small closed w-mouth: a soft, unbothered smile
    d.polygon(pts([(cx - 20, 458), (cx + 20, 458), (cx, 482)]), fill=(232, 110, 120, 255))
    d.line(pts([(cx - 28, 496), (cx - 14, 511), (cx, 499),
                (cx + 14, 511), (cx + 28, 496)]),
           fill=INK + (255,), width=int(sc(6)), joint="curve")
    for mx, my in ((cx - 28, 496), (cx + 28, 496)):
        d.ellipse(box(mx - 3, my - 3, mx + 3, my + 3), fill=INK + (255,))
    # blush
    for bx2 in (cx - 128, cx + 128):
        d.ellipse(box(bx2 - 30, 452, bx2 + 30, 484), fill=(244, 150, 130, 110))
    # whiskers
    for side in (-1, 1):
        for i, dy in enumerate((-14, 4, 22)):
            d.line(pts([(cx + side * 70, 470 + dy),
                        (cx + side * 196, 452 + dy * 2.2)]),
                   fill=(255, 250, 240, 235), width=int(sc(5)))

    # ---- goldfish bowl (the witness), right ----
    bx, by, br = 862, 742, 118
    d.ellipse(box(bx - br, by - br, bx + br, by + br), fill=(186, 226, 238, 120))
    d.pieslice(box(bx - br + 8, by - br + 8, bx + br - 8, by + br - 8),
               18, 162, fill=(120, 196, 224, 170))  # water
    for i in range(14):  # gravel
        gx = bx + rng.uniform(-78, 78)
        gy = by + br - rng.uniform(16, 40)
        d.ellipse(box(gx - 9, gy - 6, gx + 9, gy + 6),
                  fill=rng.choice([(214, 180, 140, 255), (180, 150, 120, 255),
                                   (226, 200, 164, 255)]))
    # seaweed
    for sx, lean in ((bx + 66, 14), (bx + 84, -10)):
        for t in range(9):
            yy = by + br - 26 - t * 15
            xx = sx + math.sin(t * 0.9) * lean * 0.5
            d.ellipse(box(xx - 8, yy - 12, xx + 8, yy + 12), fill=(84, 160, 96, 255))
    # fish, facing left toward the cat, fin pointing at the culprit
    fx, fy = bx - 8, by + 6
    d.polygon(pts([(fx + 44, fy), (fx + 92, fy - 38), (fx + 92, fy + 38)]),
              fill=(232, 116, 44, 255))  # tail
    d.ellipse(box(fx - 62, fy - 40, fx + 58, fy + 40), fill=(246, 146, 56, 255))
    d.ellipse(box(fx - 62, fy - 40, fx + 58, fy + 16), fill=(250, 170, 84, 255))
    # pointing fin: long, thick, dark-outlined, aimed left at the cat so the
    # betrayal beat still reads at 128px (separated from the body silhouette)
    capsule(d, (fx - 12, fy + 30), (fx - 88, fy + 44), 36, (122, 52, 24, 255))
    capsule(d, (fx - 12, fy + 30), (fx - 88, fy + 44), 26, (232, 96, 32, 255))
    for ray in (-8, 0, 8):  # fin rays
        d.line(pts([(fx - 34, fy + 33 + ray // 2), (fx - 78, fy + 43 + ray)]),
               fill=(170, 66, 26, 255), width=int(sc(4)))
    # accusing brow slanting down toward the cat + gaze locked left on the cat
    capsule(d, (fx - 56, fy - 22), (fx - 20, fy - 36), 8, (90, 44, 24, 255))
    d.ellipse(box(fx - 54, fy - 24, fx - 18, fy + 10), fill=(255, 255, 255, 255),
              outline=(90, 44, 24, 255), width=int(sc(4)))
    d.ellipse(box(fx - 53, fy - 18, fx - 33, fy + 4), fill=(36, 30, 28, 255))
    d.ellipse(box(fx - 50, fy - 15, fx - 42, fy - 7), fill=(255, 255, 255, 255))
    d.ellipse(box(fx - 64, fy + 8, fx - 38, fy + 34), fill=(120, 52, 30, 255))  # open mouth
    for cx, cy, r in ((fx - 66, fy - 34, 7), (fx - 80, fy - 58, 5), (fx - 56, fy - 74, 4)):
        d.ellipse(box(cx - r, cy - r, cx + r, cy + r),
                  outline=(255, 255, 255, 200), width=int(sc(3)))  # bubbles
    d.ellipse(box(bx - br, by - br, bx + br, by + br),
              outline=(140, 190, 210, 255), width=int(sc(7)))  # glass rim
    d.arc(box(bx - br + 18, by - br + 14, bx + br - 40, by + br - 60),
          120, 205, fill=(255, 255, 255, 170), width=int(sc(10)))  # glass shine
    d.rectangle(box(bx - 56, by + br - 4, bx + 56, by + br + 16),
                fill=(120, 170, 196, 255))  # bowl foot

    # ---- coffee spill, foreground: spreads toward the viewer ----
    for cx2, cy2, rx, ry in ((420, 938, 156, 54), (562, 932, 154, 58),
                              (664, 942, 92, 44), (338, 930, 74, 42)):
        d.ellipse(box(cx2 - rx, cy2 - ry, cx2 + rx, cy2 + ry), fill=COFFEE + (242,))
    for cx2, cy2, rx, ry in ((440, 928, 128, 40), (566, 922, 122, 42)):
        d.ellipse(box(cx2 - rx, cy2 - ry, cx2 + rx, cy2 + ry),
                   fill=COFFEE_LT + (190,))
    for cx2, cy2, r in ((268, 950, 13), (772, 926, 10), (716, 984, 8),
                        (292, 886, 8), (800, 964, 6)):
        d.ellipse(box(cx2 - r, cy2 - r * 0.7, cx2 + r, cy2 + r * 0.7),
                  fill=COFFEE + (235,))  # droplets
    # pawprint trail through the spill, straight to the cat. Evidence.
    pawprint(d, 414, 940, 37, 78, (210, 168, 118, 240))
    pawprint(d, 526, 958, 37, 98, (210, 168, 118, 240))
    pawprint(d, 630, 934, 37, 84, (210, 168, 118, 240))

    # ---- toppled mug, foreground left, mouth toward the spill ----
    mug = Image.new("RGBA", (sc(470), sc(340)), (0, 0, 0, 0))
    md = ImageDraw.Draw(mug, "RGBA")
    # handle loop at the base end (mug lying on its side, mouth to the right)
    md.arc(box(8, 116, 158, 284), 90, 270, fill=(238, 226, 206, 255),
           width=int(sc(32)))
    # body
    md.rounded_rectangle(box(78, 96, 362, 300), radius=sc(46),
                         fill=(250, 242, 226, 255))
    md.rounded_rectangle(box(78, 96, 362, 300), radius=sc(46),
                         outline=(196, 178, 152, 255), width=int(sc(5)))
    md.rectangle(box(134, 100, 178, 296), fill=(238, 130, 62, 255))  # orange band
    pawprint(md, 264, 196, 42, 0, (238, 130, 62, 255))  # paw motif (of course)
    # mouth ellipse with coffee still inside
    md.ellipse(box(322, 96, 414, 300), fill=(238, 226, 206, 255),
               outline=(196, 178, 152, 255), width=int(sc(5)))
    md.ellipse(box(340, 116, 400, 280), fill=COFFEE + (255,))
    md.ellipse(box(350, 140, 382, 198), fill=COFFEE_LT + (255,))
    mug = mug.rotate(7, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(mug, (int(sc(-6)), int(sc(598))))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- warm vignette + grain ----
    vig = Image.new("RGBA", img.size, (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vd.ellipse(box(-260, -260, W + 260, H + 260), outline=(90, 44, 16, 72),
               width=int(sc(240)))
    img.alpha_composite(vig.filter(ImageFilter.GaussianBlur(sc(90))))

    out = img.convert("RGB").resize((W, H), Image.LANCZOS)
    grain = Image.new("L", (W, H), 0)
    gd = ImageDraw.Draw(grain)
    for _ in range(5200):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        gd.point((x, y), fill=rng.randint(0, 26))
    out = Image.composite(
        Image.new("RGB", (W, H), (255, 246, 230)), out,
        grain.point(lambda v: v * 3))
    return out


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    img = draw_scene()
    img.save(os.path.join(out_dir, "entry.png"), format="PNG", optimize=True)


if __name__ == "__main__":
    main()
