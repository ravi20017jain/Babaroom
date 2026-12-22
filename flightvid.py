"""Delta aircraft review video builder.
usage: python3 flightvid.py cuts   spec.json vo.mp3   # computes cut times from silences, writes cuts.json
       python3 flightvid.py build  spec.json vo.mp3   # renders <name>.mp4 + thumbnail
spec.json: {name, number, brand, phone_img, scenes:[[img,chip,head,sub,foot|null,pan]], thumb:{img,l1,banner}}
Images are read from ./img/<img>.jpg ; fonts: Anton + Inter (system paths in build.py)."""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import build

spec = json.load(open(sys.argv[2]))
mp3 = sys.argv[3]
NUM, BRAND = spec["number"], spec["brand"]
SC = [tuple(s) for s in spec["scenes"]] + [(spec["phone_img"], "PHONE", NUM, "", BRAND, "R")]


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).decode())


def cuts():
    d = dur(mp3)
    r = subprocess.run(["ffmpeg", "-i", mp3, "-af", "silencedetect=n=-38dB:d=0.6", "-f", "null", "-"], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r)]
    gaps = [(s, e) for s, e in zip(st, en) if s > 0.5 and e < d - 0.3]
    need = len(SC) - 1
    if len(gaps) < need:
        sys.exit(f"only {len(gaps)} silent gaps found, need {need}")
    gaps = sorted(sorted(gaps, key=lambda g: g[1] - g[0], reverse=True)[:need])
    c = [0] + [round((s + e) / 2, 2) for s, e in gaps] + [round(d + 0.8, 2)]
    json.dump(c, open("cuts.json", "w"))
    print("CUTS", c, "min scene", round(min(c[i + 1] - c[i] for i in range(len(c) - 1)), 2))


def thumb(out):
    t = spec["thumb"]; W, H = 1280, 720; A = build.ANTON; IB = build.INTER_B
    im = Image.open(f"img/{t['img']}.jpg").convert("RGB")
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    l = (im.width - W) // 2; tp = (im.height - H) // 2
    im = ImageEnhance.Contrast(im.crop((l, tp, l + W, tp + H))).enhance(1.1).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=(0, 0, 0, int(max(0, 1 - y / 330) * 170)))
    im = Image.alpha_composite(im, ov); d = ImageDraw.Draw(im)
    f1 = build.fit(d, t["l1"], A, 130, W - 80)
    d.text((40, 30), t["l1"], font=f1, fill="white", stroke_width=5, stroke_fill="black")
    f2 = ImageFont.truetype(A, 64); tw = d.textlength(t["banner"], font=f2)
    d.rectangle((40, 190, 40 + tw + 40, 270), fill=(200, 16, 46)); d.text((60, 193), t["banner"], font=f2, fill="white")
    TN = spec.get("thumb_number", NUM); TL = "CALL FOR INFO, BOOK OR UPGRADE"
    fp = ImageFont.truetype(IB, 62); fl = ImageFont.truetype(IB, 25)
    tw = max(d.textlength(TN, font=fp), d.textlength(TL, font=fl)); bw = tw + 150
    x0 = W - bw - 30; y0 = H - 150; y1 = H - 24
    d.rounded_rectangle((x0, y0, W - 30, y1), radius=16, fill=(10, 30, 80), outline=(255, 204, 0), width=4)
    d.ellipse((x0 + 20, y0 + 33, x0 + 94, y0 + 107), fill=(255, 204, 0))
    d.text((x0 + 57, y0 + 68), "\u260e", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44), fill=(10, 30, 80), anchor="mm")
    d.text((x0 + 112, y0 + 34), TL, font=fl, fill="white", anchor="lm")
    d.text((x0 + 112, y0 + 82), TN, font=fp, fill="white", anchor="lm")
    if t.get("inset"):
        ins = Image.open(f"img/{t['inset']}.jpg").convert("RGB"); iw, ih = 400, 225
        sc = max(iw / ins.width, ih / ins.height); ins = ins.resize((round(ins.width * sc), round(ins.height * sc)), Image.LANCZOS)
        ins = ins.crop(((ins.width - iw) // 2, (ins.height - ih) // 2, (ins.width - iw) // 2 + iw, (ins.height - ih) // 2 + ih))
        lab = t.get("inset_label", "INTERIOR PHOTOS INSIDE"); fi = ImageFont.truetype(IB, 24)
        ix, iy = 30, H - 24 - ih - 44
        d.rounded_rectangle((ix - 5, iy - 5, ix + iw + 5, iy + ih + 49), radius=14, fill="white")
        im.paste(ins, (ix, iy)); d = ImageDraw.Draw(im)
        d.rectangle((ix, iy + ih, ix + iw, iy + ih + 44), fill=(200, 16, 46))
        d.text((ix + iw // 2, iy + ih + 22), lab, font=fi, fill="white", anchor="mm")
    im.convert("RGB").save(out, quality=93)


def render():
    C = json.load(open("cuts.json"))
    build.SCENES = SC
    build.DURS = [round(C[i + 1] - C[i], 3) for i in range(len(SC))]
    outs = [build.scene(i, sc) for i, sc in enumerate(SC)]
    open("list.txt", "w").writelines(f"file '{o}'\n" for o in outs)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "list.txt", "-c", "copy", "v.tmp.mp4"], check=True)
    end = C[-1]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "v.tmp.mp4", "-i", mp3, "-filter_complex",
                    f"[1:a]apad,atrim=0:{end},afade=t=out:st={end-0.4}:d=0.4,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "o.tmp.mp4"], check=True)
    os.replace("o.tmp.mp4", spec["name"] + ".mp4")
    thumb(spec["name"].replace("_Review", "") + "_Thumbnail.jpg")
    print("done", spec["name"])


{"cuts": cuts, "build": render, "thumb": lambda: thumb(spec["name"].replace("_Review", "") + "_Thumbnail.jpg")}[sys.argv[1]]()
