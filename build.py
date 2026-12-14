import os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1920, 1080
IMG = "img"
os.makedirs("plates", exist_ok=True)
os.makedirs("ov", exist_ok=True)
os.makedirs("scenes", exist_ok=True)

ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
INTER_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
INTER_SB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
RED = (200, 16, 46)

# (image, chip, headline, sub, footnote, pan)
SCENES = [
    ("b752_01_departure", "CABIN REVIEW", "DELTA BOEING 757-200", "First vs Comfort vs Main  |  Is the upgrade worth it?", None, "L"),
    ("b752_03_side", "THE AIRCRAFT", "199 SEATS. 3 CABINS.", "Delta First  •  Delta Comfort  •  Delta Main", None, "R"),
    ("b752_06_first", "DELTA FIRST", "20 FIRST CLASS SEATS", "2-2 layout  •  recliner, not a flat bed", None, "L"),
    ("b752_08_lav", "DELTA FIRST", "20.9 IN WIDE  •  UP TO 37 IN PITCH", "Delta's refreshed 757 interior", None, "R"),
    ("b752_07_cabin", "DELTA COMFORT", "35 SEATS  •  UP TO 34 IN PITCH", "Extra legroom over Main Cabin", None, "L"),
    ("b752_04_wing", "DELTA MAIN", "144 SEATS  •  31-32 IN PITCH", "3-3 layout", None, "R"),
    ("b752_02_sunset", "HEADS UP", "SOME 757s HAVE DELTA ONE", "Lie-flat seats on select routes  •  check your seat map", None, "L"),
    ("b752_05_tail", "UPGRADE TIP", "BASIC ECONOMY = NO UPGRADE", "Main Cabin can upgrade with cash or SkyMiles", None, "R"),
    ("b752_01_departure", "PHONE", "897-297-0699", "", "DialAirfares", "R"),
]
CUTS=[0,7.63,15.93,22.83,29.91,36.81,45.84,54.20,61.60,64.6]
DURS=[round(CUTS[i+1]-CUTS[i],3) for i in range(9)]
PW, PH = 2304, 1296  # plate size for panning


def plate(name):
    out = f"plates/{name}.jpg"
    if os.path.exists(out):
        return out
    im = Image.open(f"{IMG}/{name}.jpg").convert("RGB")
    s = max(PW / im.width, PH / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    l, t = (im.width - PW) // 2, (im.height - PH) // 2
    im.crop((l, t, l + PW, t + PH)).save(out, quality=95)
    return out


def fit(draw, text, path, size, maxw):
    while size > 30:
        f = ImageFont.truetype(path, size)
        if draw.textlength(text, font=f) <= maxw:
            return f
        size -= 4
    return ImageFont.truetype(path, size)


def phone_overlay(i, num, foot):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = Image.new("L", (1, H))
    for y in range(H):
        g.putpixel((0, y), int(max(0, (y - H * 0.4) / (H * 0.6)) ** 1.3 * 225))
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 255)); shade.putalpha(g.resize((W, H)))
    ov = Image.alpha_composite(ov, shade); d = ImageDraw.Draw(ov)
    fp = ImageFont.truetype(ANTON, 170); tw = d.textlength(num, font=fp)
    iw = 150; gap = 40; total = iw + gap + tw; x0 = (W - total) / 2; cy = H - 260
    d.ellipse((x0, cy - iw / 2, x0 + iw, cy + iw / 2), fill=(255, 204, 0))
    d.text((x0 + iw / 2, cy), "\u260e", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 92), fill=(10, 30, 80), anchor="mm")
    d.text((x0 + iw + gap, cy), num, font=fp, fill="white", anchor="lm", stroke_width=4, stroke_fill="black")
    if foot:
        d.text((W / 2, H - 70), foot, font=ImageFont.truetype(INTER_SB, 30), fill=(255, 255, 255, 230), anchor="ms")
    p = f"ov/{i:02d}.png"; ov.save(p); return p


def overlay(i, chip, head, sub, foot):
    if chip == "PHONE":
        return phone_overlay(i, head, foot)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # bottom gradient
    g = Image.new("L", (1, H))
    for y in range(H):
        g.putpixel((0, y), int(max(0, (y - H * 0.45) / (H * 0.55)) ** 1.4 * 215))
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    shade.putalpha(g.resize((W, H)))
    ov = Image.alpha_composite(ov, shade)
    d = ImageDraw.Draw(ov)
    x = 110
    yb = H - 120 if not foot else H - 165
    fs = ImageFont.truetype(INTER_SB, 40)
    d.text((x, yb), sub, font=fs, fill=(235, 238, 245, 255), anchor="ls")
    fh = fit(d, head, ANTON, 132, W - 2 * x)
    d.text((x, yb - 62), head, font=fh, fill=(255, 255, 255, 255), anchor="ls")
    hb = d.textbbox((x, yb - 62), head, font=fh, anchor="ls")
    fc = ImageFont.truetype(INTER_B, 30)
    cw = d.textlength(chip, font=fc)
    cy = hb[1] - 28
    d.rounded_rectangle((x, cy - 52, x + cw + 44, cy), radius=8, fill=RED + (255,))
    d.text((x + 22, cy - 26), chip, font=fc, fill="white", anchor="lm")
    if foot:
        ff = ImageFont.truetype(INTER_SB, 30)
        d.text((x, H - 95), foot, font=ff, fill=(255, 214, 102, 255), anchor="ls")
    p = f"ov/{i:02d}.png"
    ov.save(p)
    return p


def scene(i, sc):
    DUR = DURS[i]
    name, chip, head, sub, foot, pan = sc
    pl = plate(name)
    ov = overlay(i, chip, head, sub, foot)
    n = int(DUR * 30)
    dx = PW - W
    xexpr = f"{dx}*n/{n}" if pan == "L" else f"{dx}-{dx}*n/{n}"
    vf = (
        f"[0:v]format=yuv420p,loop=-1:1,trim=duration={DUR},setpts=N/30/TB,"
        f"crop={W}:{H}:x='{xexpr}':y='{(PH-H)//2}'[bg];"
        f"[1:v]format=rgba,loop=-1:1,trim=duration={DUR},setpts=N/30/TB,"
        f"fade=in:st=0.35:d=0.5:alpha=1[t];"
        f"[bg][t]overlay=0:0,fade=in:st=0:d=0.35,fade=out:st={DUR-0.35}:d=0.35,format=yuv420p[v]"
    )
    tmp, out = f"scenes/{i:02d}.tmp.mp4", f"scenes/{i:02d}.mp4"
    cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", pl, "-framerate", "30", "-i", ov,
           "-filter_complex", vf, "-map", "[v]", "-r", "30", "-c:v", "libx264", "-crf", "18",
           "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp]
    subprocess.run(cmd, check=True)
    os.replace(tmp, out)
    return out


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["stills"]:
        for i, sc in enumerate(SCENES):
            if i in (0, 3, 8):
                pl = Image.open(plate(sc[0])).crop((192, 108, 192 + W, 108 + H)).convert("RGBA")
                o = Image.open(overlay(i, *sc[1:5]))
                Image.alpha_composite(pl, o).convert("RGB").save(f"still_{i}.jpg", quality=85)
    else:
        outs = [scene(i, sc) for i, sc in enumerate(SCENES)]
        with open("list.txt", "w") as f:
            f.writelines(f"file '{o}'\n" for o in outs)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "list.txt",
                        "-c", "copy", "-movflags", "+faststart", "Delta_757-200_Review.tmp.mp4"], check=True)
        os.replace("Delta_757-200_Review.tmp.mp4", "Delta_757-200_Review.mp4")
