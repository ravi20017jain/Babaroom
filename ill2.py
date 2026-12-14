"""Parametrised illustration templates. render(name, t0, **args) -> 900x620 RGB"""
import math
from PIL import Image, ImageDraw, ImageFont
import ill_old
CW, CH = 900, 620
FB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
_f = {}
def F(s):
    if s not in _f: _f[s] = ImageFont.truetype(FB, s)
    return _f[s]
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def back(x):
    x = max(0.0, min(1.0, x)); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
NAVY = (15, 42, 85); BLUE = (30, 86, 240); RED = (225, 60, 60); GREEN = (40, 180, 90); GOLD = (255, 190, 30); GREY = (150, 160, 180)

def canvas(kind="sky"):
    im = Image.new("RGBA", (CW, CH)); d = ImageDraw.Draw(im)
    for y in range(CH):
        k = y / CH
        c = (int(214 + 20 * k), int(232 + 10 * k), 255) if kind == "sky" else (int(120 + 25 * k), int(130 + 25 * k), int(155 + 25 * k))
        d.line([(0, y), (CW, y)], fill=c)
    return im, ImageDraw.Draw(im, "RGBA")

def fit(d, text, size, maxw):
    while size > 16 and d.textlength(text, font=F(size)) > maxw: size -= 2
    return F(size)

def pillbox(d, xy, text, fill, fg=(255, 255, 255), size=30, a=1.0):
    x0, y0, x1, y1 = xy
    d.rounded_rectangle(xy, (y1 - y0) // 2, fill=tuple(fill[:3]) + (int(255 * a),))
    d.text(((x0 + x1) / 2, (y0 + y1) / 2 + 1), text, font=fit(d, text, size, x1 - x0 - 30), fill=tuple(fg[:3]) + (int(255 * a),), anchor="mm")

def tick(d, cx, cy, r, col=GREEN, a=1.0):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (int(255 * a),))
    d.line([(cx - r * .45, cy), (cx - r * .1, cy + r * .4), (cx + r * .5, cy - r * .4)], fill=(255, 255, 255, int(255 * a)), width=max(3, int(r * .22)), joint="curve")

def cross(d, cx, cy, r, col=RED, a=1.0):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (int(255 * a),))
    for s in (1, -1): d.line([(cx - r * .4, cy - s * r * .4), (cx + r * .4, cy + s * r * .4)], fill=(255, 255, 255, int(255 * a)), width=max(3, int(r * .22)))

def star(d, cx, cy, r, fill):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * .45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill)

def caption(d, t0, text, y=572, col=BLUE, delay=0.9):
    if not text: return
    a = ease((t0 - delay) / 0.4)
    if a > 0: pillbox(d, [150, y - 28, 750, y + 28], text, col, size=28, a=a)

def person(d, x, y, col, s=1.0, mood="neutral", phone=False):
    hd = 17 * s
    d.ellipse([x - hd, y - 150 * s, x + hd, y - 150 * s + 2 * hd], fill=(245, 200, 160))
    d.rounded_rectangle([x - 24 * s, y - 112 * s, x + 24 * s, y - 52 * s], 12, fill=col)
    d.rectangle([x - 20 * s, y - 56 * s, x - 4 * s, y - 2 * s], fill=(50, 60, 90)); d.rectangle([x + 4 * s, y - 56 * s, x + 20 * s, y - 2 * s], fill=(50, 60, 90))
    # face
    fy = y - 150 * s + hd
    d.ellipse([x - 7 * s - 2, fy - 5 * s, x - 7 * s + 2, fy - 5 * s + 4], fill=(40, 40, 60)); d.ellipse([x + 7 * s - 2, fy - 5 * s, x + 7 * s + 2, fy - 5 * s + 4], fill=(40, 40, 60))
    if mood == "sad": d.arc([x - 8 * s, fy + 4 * s, x + 8 * s, fy + 14 * s], 200, 340, fill=(40, 40, 60), width=2)
    elif mood == "happy": d.arc([x - 8 * s, fy - 2 * s, x + 8 * s, fy + 10 * s], 20, 160, fill=(40, 40, 60), width=2)
    if phone:
        d.rectangle([x + 8 * s, y - 100 * s, x + 22 * s, y - 76 * s], fill=(20, 24, 40)); d.rectangle([x + 10 * s, y - 98 * s, x + 20 * s, y - 80 * s], fill=(120, 190, 255))

def pin(d, px, py, r, col):
    d.polygon([(px - r * .7, py + r * .4), (px + r * .7, py + r * .4), (px, py + r * 1.9)], fill=col)
    d.ellipse([px - r, py - r, px + r, py + r], fill=col); d.ellipse([px - r * .4, py - r * .4, px + r * .4, py + r * .4], fill=(255, 255, 255, 255))

def map_bg(size=(CW, CH)):
    im = Image.new("RGBA", (CW, CH), (233, 240, 232, 255)); d = ImageDraw.Draw(im, "RGBA")
    for y in (90, 250, 410, 560): d.rectangle([0, y, CW, y + 22], fill=(255, 255, 255, 255))
    for x in (130, 360, 600, 790): d.rectangle([x, 0, x + 22, CH], fill=(255, 255, 255, 255))
    d.rectangle([380, 270, 580, 390], fill=(190, 226, 190, 255)); d.ellipse([650, 430, 860, 540], fill=(176, 212, 245, 255))
    return im, d

# ---------- templates ----------
def search(t0, query="dukaan near me", cap="Customer search kar raha hai", **k):
    im, d = canvas(); n = int(max(0, min(len(query), (t0 - 0.3) * 9)))
    d.rounded_rectangle([90, 50, 810, 130], 40, fill=(255, 255, 255, 255), outline=(66, 133, 244, 255), width=5)
    d.ellipse([122, 76, 150, 104], outline=(66, 133, 244, 255), width=5); d.line([(146, 100), (162, 116)], fill=(66, 133, 244, 255), width=5)
    d.text((190, 90), query[:n] + ("|" if int(t0 * 3) % 2 == 0 else ""), font=fit(d, query, 36, 580), fill=NAVY + (255,), anchor="lm")
    mp, md = map_bg(); tt = max(0, t0 - 1.2)
    for i, (px, py) in enumerate([(210, 330), (430, 250), (690, 320), (300, 480), (560, 470)]):
        a = ease((tt - 0.15 - i * .12) / .3)
        if a > 0: pin(md, px, py - (1 - a) * 40, int(30 * back(a)), RED + (255,))
    m = mp.crop((60, 120, 820, 560)).resize((720, 417)); mask = Image.new("L", m.size, 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, m.size[0] - 1, m.size[1] - 1], 30, fill=255)
    im.paste(m, (90, 160), mask); d.rounded_rectangle([90, 160, 810, 577], 30, outline=(255, 255, 255, 255), width=6)
    caption(d, t0, cap, 576, BLUE, 0.9); return im.convert("RGB")

def mapq(t0, label="Aapka business yahan hai?", **k):
    im, d = map_bg(); im = im.convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    for i, (px, py) in enumerate([(180, 160), (400, 230), (660, 170), (250, 440), (700, 430), (520, 480)]):
        a = ease((t0 - .15 - i * .12) / .3)
        if a > 0: pin(d, px, py - (1 - a) * 40, int(30 * back(a)), RED + (255,))
    a = ease((t0 - 1.0) / .4)
    if a > 0:
        r = 64 + 6 * math.sin(t0 * 5); d.ellipse([450 - r, 340 - r, 450 + r, 340 + r], fill=(255, 255, 255, int(235 * a)), outline=RED + (int(255 * a),), width=6)
        d.text((450, 342), "?", font=F(int(96 * max(.4, a))), fill=RED + (int(255 * a),), anchor="mm")
        d.rounded_rectangle([130, 16, 770, 76], 28, fill=(255, 255, 255, int(245 * a)), outline=RED + (int(255 * a),), width=4)
        d.text((450, 46), label, font=fit(d, label, 32, 580), fill=NAVY + (int(255 * a),), anchor="mm")
    return im.convert("RGB")

def profile(t0, mode="bad", name="Aapka Business", fields=("Address", "Phone", "Services", "Photos"), cap="", **k):
    im, d = canvas(); bad = mode == "bad"
    d.rounded_rectangle([170, 40, 730, 580], 36, fill=(255, 255, 255, 255), outline=(210, 218, 235, 255), width=4)
    d.rounded_rectangle([170, 40, 730, 220], 36, fill=(236, 240, 248, 255)); d.rectangle([170, 180, 730, 220], fill=(236, 240, 248, 255))
    if bad: d.text((450, 130), "No photo", font=F(34), fill=(160, 170, 195, 255), anchor="mm")
    else:
        d.rectangle([170, 70, 730, 220], fill=(255, 224, 160, 255)); d.rounded_rectangle([280, 100, 620, 220], 8, fill=(40, 90, 170, 255)); d.text((450, 160), "OPEN", font=F(40), fill=(255, 255, 255, 255), anchor="mm")
    d.text((210, 262), name, font=fit(d, name, 38, 480), fill=NAVY + (255,), anchor="lm")
    if not bad:
        for i in range(5): star(d, 222 + i * 34, 305, 14, GOLD + (255,))
    y0 = 336 if not bad else 312; step = min(58, int(184 / max(1, len(fields))))
    for i, f in enumerate(fields):
        y = y0 + i * step; b = ease((t0 - .5 - i * .3) / .3)
        col = RED if bad else GREEN
        d.rounded_rectangle([210, y, 690, y + step - 10], 14, fill=((255, 235, 235) if bad else (232, 248, 238)) + (255,), outline=col + (int(255 * b),), width=3 if b > 0 else 0)
        lab = f"{f}: ?" if (bad and b > .3) else (f if b > .3 else "......")
        d.text((232, y + (step - 10) / 2), lab, font=F(26), fill=(col if b > .3 else (190, 200, 220)) + (255,), anchor="lm")
        if not bad and b > .3: tick(d, 660, y + (step - 10) / 2, 14, GREEN, b)
    c = ease((t0 - 0.5 - len(fields) * .3 - .2) / .4)
    if c > 0 and cap: pillbox(d, [230, 538, 670, 580], cap, RED if bad else GREEN, size=28, a=c)
    return im.convert("RGB")

def chat(t0, title="WhatsApp", msgs=(("them", "Hello, price kya hai?"), ("us", "Ji, details bhej raha hoon")), **k):
    im, d = canvas()
    d.rounded_rectangle([140, 20, 760, 600], 40, fill=(236, 229, 221, 255), outline=(25, 30, 48, 255), width=8)
    d.rounded_rectangle([140, 20, 760, 100], 40, fill=(7, 94, 84, 255)); d.rectangle([140, 70, 760, 100], fill=(7, 94, 84, 255))
    d.ellipse([165, 38, 215, 88], fill=(255, 255, 255, 255)); d.text((240, 62), title, font=fit(d, title, 32, 450), fill=(255, 255, 255, 255), anchor="lm")
    y = 125
    for i, (who, tx) in enumerate(msgs):
        a = ease((t0 - .3 - i * .8) / .35)
        if a <= 0: break
        f = fit(d, tx, 28, 400); w = min(440, int(d.textlength(tx, font=f)) + 44); x0 = 170 if who == "them" else 730 - w
        yy = y + (1 - a) * 20
        d.rounded_rectangle([x0, yy, x0 + w, yy + 62], 22, fill=((255, 255, 255) if who == "them" else (220, 248, 198)) + (int(255 * a),))
        d.text((x0 + 22, yy + 31), tx, font=f, fill=NAVY + (int(255 * a),), anchor="lm")
        if who == "us": d.text((x0 + w - 18, yy + 50), "✓✓", font=F(16), fill=(60, 140, 220, int(255 * a)), anchor="rm")
        y += 82
    return im.convert("RGB")

def stat(t0, value=48, suffix="%", label="Growth", sub="", col=GREEN, **k):
    im, d = canvas(); p = ease(t0 / 1.4); v = value * p
    cx, cy, r = 450, 270, 190
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 255), outline=(215, 224, 240, 255), width=18)
    d.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * min(1, p) * min(1, value / 100 if suffix == "%" else 0.75), fill=col + (255,), width=18)
    txt = f"{v:,.0f}{suffix}" if value >= 10 else f"{v:.1f}{suffix}"
    d.text((cx, cy - 8), txt, font=fit(d, txt, 120, 300), fill=NAVY + (255,), anchor="mm")
    a = ease((t0 - .6) / .4)
    pillbox(d, [150, 500, 750, 560], label, col, size=36, a=a)
    if sub: d.text((450, 590), sub, font=F(24), fill=(90, 100, 130, int(255 * a)), anchor="mm")
    return im.convert("RGB")

def checklist(t0, title="Checklist", items=("Ek", "Do", "Teen"), good=True, **k):
    im, d = canvas(); d.rounded_rectangle([110, 30, 790, 590], 36, fill=(255, 255, 255, 255), outline=(210, 218, 235, 255), width=4)
    d.text((450, 85), title, font=fit(d, title, 42, 560), fill=NAVY + (255,), anchor="mm")
    step = min(92, int(440 / max(1, len(items))))
    for i, it in enumerate(items):
        y = 150 + i * step; b = ease((t0 - .3 - i * .45) / .3)
        d.rounded_rectangle([150, y, 750, y + step - 14], 18, fill=(244, 247, 253, 255))
        d.text((235, y + (step - 14) / 2), it, font=fit(d, it, 32, 480), fill=NAVY + (255,), anchor="lm")
        if b > 0:
            (tick if good else cross)(d, 192, y + (step - 14) / 2, int(24 * back(b)), GREEN if good else RED)
        else: d.ellipse([168, y + (step - 14) / 2 - 24, 216, y + (step - 14) / 2 + 24], outline=(190, 200, 220, 255), width=4)
    return im.convert("RGB")

def compare(t0, lt="Pehle", li=("Adhoori profile",), rt="Baad mein", ri=("Poori profile",), **k):
    im, d = canvas()
    for side, (title, items, col) in enumerate([(lt, li, RED), (rt, ri, GREEN)]):
        x0 = 40 + side * 440; a = ease((t0 - side * .6) / .4)
        d.rounded_rectangle([x0, 40, x0 + 380, 590], 30, fill=(255, 255, 255, 255), outline=col + (255,), width=5)
        pillbox(d, [x0 + 40, 70, x0 + 340, 130], title, col, size=34, a=a)
        step = min(100, int(400 / max(1, len(items))))
        for i, it in enumerate(items):
            b = ease((t0 - side * .6 - .4 - i * .3) / .3); y = 160 + i * step
            if b > 0:
                (cross if side == 0 else tick)(d, x0 + 50, y + 35, int(22 * back(b)), col)
                d.text((x0 + 90, y + 35), it, font=fit(d, it, 28, 270), fill=NAVY + (int(255 * b),), anchor="lm")
    return im.convert("RGB")

def bars(t0, title="Growth", labels=("Pehle", "Baad mein"), values=(30, 80), **k):
    im, d = canvas(); d.rounded_rectangle([90, 30, 810, 590], 36, fill=(255, 255, 255, 255), outline=(210, 218, 235, 255), width=4)
    d.text((450, 80), title, font=fit(d, title, 40, 600), fill=NAVY + (255,), anchor="mm")
    n = len(values); w = int(560 / n) - 30; mx = max(values)
    for i, (l, v) in enumerate(zip(labels, values)):
        p = ease((t0 - .3 - i * .35) / .8); h = 340 * v / mx * p; x0 = 170 + i * (w + 30)
        col = GREEN if i == n - 1 else GREY
        d.rounded_rectangle([x0, 520 - h, x0 + w, 520], 14, fill=col + (255,))
        if p > .3: d.text((x0 + w / 2, 520 - h - 22), f"{v}", font=F(34), fill=NAVY + (255,), anchor="mm")
        d.text((x0 + w / 2, 556), l, font=fit(d, l, 26, w + 20), fill=(90, 100, 130, 255), anchor="mm")
    return im.convert("RGB")

def calendar(t0, title="Regular posts", posted=(1, 3, 5, 8, 10, 12, 15, 17, 19, 22), **k):
    im, d = canvas(); d.rounded_rectangle([90, 30, 810, 590], 36, fill=(255, 255, 255, 255), outline=(210, 218, 235, 255), width=4)
    d.text((450, 80), title, font=fit(d, title, 40, 600), fill=NAVY + (255,), anchor="mm")
    cnt = 0
    for i in range(28):
        r, c = divmod(i, 7); x = 150 + c * 88; y = 140 + r * 100
        d.rounded_rectangle([x, y, x + 76, y + 84], 14, fill=(244, 247, 253, 255)); d.text((x + 10, y + 8), str(i + 1), font=F(18), fill=(150, 160, 180, 255))
        if i + 1 in posted:
            b = ease((t0 - .3 - cnt * .18) / .25); cnt += 1
            if b > 0: tick(d, x + 38, y + 50, int(22 * back(b)), GREEN)
    return im.convert("RGB")

def person_scene(t0, mood="sad", bubbles=("?", "?", "?"), cap="", **k):
    im, d = canvas("dark" if mood == "sad" else "sky"); d.rectangle([0, 540, CW, CH], fill=(70, 76, 95, 255) if mood == "sad" else (104, 110, 128, 255))
    person(d, 450, 560, (230, 90, 90) if mood == "sad" else (80, 140, 230), 2.0, mood, phone=True)
    for i, (bx, by) in enumerate([(300, 190), (450, 140), (600, 190)][:len(bubbles)]):
        a = ease((t0 - .2 - i * .35) / .3)
        if a > 0:
            r = 56 * back(a); col = RED if mood == "sad" else GREEN
            d.ellipse([bx - r, by - r, bx + r, by + r], fill=(255, 255, 255, 235), outline=col + (255,), width=5)
            t = bubbles[i]; d.text((bx, by + 2), t, font=fit(d, t, int(64 * max(.3, a)), 100), fill=col + (255,), anchor="mm")
    if cap:
        a = ease((t0 - 1.3) / .35)
        if a > 0: d.rounded_rectangle([100, 14, 800, 74], 26, fill=(255, 255, 255, int(245 * a)), outline=(RED if mood == "sad" else GREEN) + (int(255 * a),), width=4); d.text((450, 44), cap, font=fit(d, cap, 32, 640), fill=NAVY + (int(255 * a),), anchor="mm")
    return im.convert("RGB")

def stars(t0, rating=5, text="Bahut accha kaam!", reply="Dhanyavaad, aapka swagat hai!", **k):
    im, d = canvas(); d.rounded_rectangle([90, 40, 810, 580], 36, fill=(255, 255, 255, 255), outline=(210, 218, 235, 255), width=4)
    d.ellipse([130, 80, 200, 150], fill=(190, 200, 225, 255)); d.rounded_rectangle([225, 90, 480, 108], 8, fill=(200, 208, 228, 255)); d.rounded_rectangle([225, 120, 400, 134], 6, fill=(220, 226, 238, 255))
    for i in range(5):
        a = ease((t0 - .2 - i * .15) / .25); star(d, 150 + i * 46, 190, 20, GOLD + (255,) if (a > .5 and i < rating) else (205, 210, 222, 255))
    a = ease((t0 - .9) / .4)
    d.text((130, 245), text, font=fit(d, text, 32, 640), fill=NAVY + (int(255 * a),), anchor="lm")
    b = ease((t0 - 1.6) / .45)
    if b > 0 and not reply:
        d.rounded_rectangle([160, 310, 790, 490], 24, outline=(RED + (int(255 * b),)), width=4, fill=(255, 240, 240, int(255 * b)))
        d.text((475, 400), "Koi reply nahi", font=F(40), fill=RED + (int(255 * b),), anchor="mm")
    elif b > 0:
        d.rounded_rectangle([160, 310 + (1 - b) * 20, 790, 490 + (1 - b) * 20], 24, fill=(232, 240, 255, int(255 * b)))
        d.text((190, 345 + (1 - b) * 20), "Owner ka reply", font=F(24), fill=BLUE + (int(255 * b),), anchor="lm")
        d.text((190, 410 + (1 - b) * 20), reply, font=fit(d, reply, 30, 560), fill=NAVY + (int(255 * b),), anchor="lm")
    return im.convert("RGB")

def phone_notif(t0, items=(("Call", "Naya customer call"), ("Directions", "Directions request"), ("Message", "WhatsApp message")), **k):
    im, d = canvas(); d.rounded_rectangle([230, 10, 670, 610], 48, fill=(25, 30, 48, 255)); d.rounded_rectangle([244, 26, 656, 594], 38, fill=(245, 248, 255, 255))
    cols = [BLUE, GREEN, (255, 140, 40), RED]
    for i, (h, tx) in enumerate(items[:4]):
        a = ease((t0 - .3 - i * .7) / .4)
        if a <= 0: continue
        y = 70 + i * 135 + (1 - a) * 30
        d.rounded_rectangle([264, y, 636, y + 112], 22, fill=(255, 255, 255, int(255 * a)), outline=(215, 224, 240, int(255 * a)), width=3)
        d.ellipse([280, y + 26, 340, y + 86], fill=cols[i % 4] + (int(255 * a),))
        d.text((360, y + 36), h, font=fit(d, h, 28, 260), fill=NAVY + (int(255 * a),), anchor="lm"); d.text((360, y + 78), tx, font=fit(d, tx, 22, 260), fill=(90, 100, 130, int(255 * a)), anchor="lm")
    return im.convert("RGB")

def shop(t0, sign="Aapki Shop", **k):
    im = ill_old.bg_shop().convert("RGBA"); return im.convert("RGB")

T = dict(search=search, mapq=mapq, profile=profile, chat=chat, stat=stat, checklist=checklist, compare=compare, bars=bars, calendar=calendar, person=person_scene, stars=stars, phone=phone_notif, shop=shop)
def render(_n, t0, **args): return T[_n](max(0.0, t0), **args)
