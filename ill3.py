"""Scene templates v3: richer, ICP-themed, animated. Registered into ill2.T on import.
render(name, t0, **args) -> 900x620 RGB.  All drawn in code (no external images)."""
import math
from PIL import Image, ImageDraw
import ill2
from ill2 import CW, CH, F, ease, back, fit, pillbox, tick, cross, star, NAVY, BLUE, RED, GREEN, GOLD, GREY

ICP = {  # awning colour, sign text, window glow
    "restaurant": ((214, 64, 52), "RESTAURANT"), "cafe": ((140, 90, 50), "CAFE"),
    "salon": ((150, 70, 190), "SALON"), "clinic": ((20, 150, 160), "CLINIC"),
    "gym": ((240, 120, 30), "GYM"), "hotel": ((25, 60, 130), "HOTEL"),
    "shop": ((30, 86, 240), "SHOP"), "repair": ((90, 100, 120), "REPAIR"), "jeweller": ((190, 140, 30), "JEWELLERS"),
}
def _icp(k): return ICP.get(k, ICP["shop"])
def mix(a, b, k): return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))

def sky(kind="dusk"):
    im = Image.new("RGBA", (CW, CH)); d = ImageDraw.Draw(im, "RGBA")
    top, bot = {"dusk": ((60, 70, 140), (250, 170, 120)), "day": ((120, 180, 250), (225, 240, 255)), "night": ((14, 20, 50), (50, 60, 110))}[kind]
    for y in range(CH): d.line([(0, y), (CW, y)], fill=mix(top, bot, y / CH))
    if kind != "day":
        for i in range(26):
            x = (i * 137) % CW; y = (i * 59) % 200
            d.ellipse([x, y, x + 3, y + 3], fill=(255, 255, 255, 150))
    # skyline
    for i, (x, w, h) in enumerate([(0, 120, 220), (110, 90, 300), (190, 130, 180), (330, 100, 260), (420, 120, 200), (530, 90, 310), (610, 140, 210), (740, 160, 270)]):
        d.rectangle([x, 430 - h, x + w, 430], fill=mix(top, (20, 30, 60), .55))
        for yy in range(430 - h + 20, 420, 38):
            for xx in range(x + 14, x + w - 14, 28):
                if (xx * 7 + yy * 3 + i) % 5 < 2: d.rectangle([xx, yy, xx + 10, yy + 16], fill=(255, 220, 130, 170))
    d.rectangle([0, 470, CW, CH], fill=(58, 62, 78)); d.rectangle([0, 455, CW, 478], fill=(150, 150, 165))
    for x in range(20, CW, 120): d.rectangle([x, 560, x + 60, 566], fill=(235, 235, 240))
    return im, d

def prop(d, icp, cx, cy, s=1.0):
    w = (255, 255, 255, 235)
    if icp in ("restaurant", "cafe"):
        d.ellipse([cx - 34 * s, cy - 14 * s, cx + 34 * s, cy + 22 * s], fill=w); d.ellipse([cx - 20 * s, cy - 4 * s, cx + 20 * s, cy + 14 * s], fill=(240, 190, 120, 255))
        d.line([(cx - 52 * s, cy - 18 * s), (cx - 52 * s, cy + 24 * s)], fill=w, width=int(4 * s)); d.line([(cx + 52 * s, cy - 18 * s), (cx + 52 * s, cy + 24 * s)], fill=w, width=int(4 * s))
    elif icp == "salon":
        for sgn in (-1, 1): d.line([(cx, cy + 4 * s), (cx + sgn * 26 * s, cy - 26 * s)], fill=w, width=int(5 * s)); d.ellipse([cx + sgn * 14 * s - 12 * s, cy + 6 * s, cx + sgn * 14 * s + 12 * s, cy + 30 * s], outline=w, width=int(4 * s))
    elif icp == "clinic":
        d.rounded_rectangle([cx - 14 * s, cy - 34 * s, cx + 14 * s, cy + 34 * s], 6, fill=(255, 255, 255, 240)); d.rounded_rectangle([cx - 34 * s, cy - 14 * s, cx + 34 * s, cy + 14 * s], 6, fill=(255, 255, 255, 240))
    elif icp == "gym":
        d.line([(cx - 38 * s, cy), (cx + 38 * s, cy)], fill=w, width=int(7 * s))
        for sgn in (-1, 1): d.rounded_rectangle([cx + sgn * 38 * s - 9 * s, cy - 26 * s, cx + sgn * 38 * s + 9 * s, cy + 26 * s], 4, fill=w); d.rounded_rectangle([cx + sgn * 52 * s - 6 * s, cy - 18 * s, cx + sgn * 52 * s + 6 * s, cy + 18 * s], 4, fill=w)
    elif icp == "hotel":
        d.rounded_rectangle([cx - 46 * s, cy - 6 * s, cx + 46 * s, cy + 22 * s], 6, fill=w); d.rounded_rectangle([cx - 40 * s, cy - 22 * s, cx - 8 * s, cy - 4 * s], 6, fill=(255, 220, 170, 255)); d.rectangle([cx - 46 * s, cy + 22 * s, cx - 38 * s, cy + 34 * s], fill=w); d.rectangle([cx + 38 * s, cy + 22 * s, cx + 46 * s, cy + 34 * s], fill=w)
    else:
        d.polygon([(cx - 30 * s, cy - 10 * s), (cx + 30 * s, cy - 10 * s), (cx + 22 * s, cy + 26 * s), (cx - 22 * s, cy + 26 * s)], fill=w); d.arc([cx - 16 * s, cy - 32 * s, cx + 16 * s, cy], 180, 360, fill=w, width=int(5 * s))

def walker(d, x, y, col, s=1.0, t=0.0, phone=False):
    sw = math.sin(t * 9) * 8 * s
    d.line([(x - 6 * s, y + 40 * s), (x - 6 * s + sw, y + 82 * s)], fill=(40, 45, 70), width=int(9 * s)); d.line([(x + 6 * s, y + 40 * s), (x + 6 * s - sw, y + 82 * s)], fill=(40, 45, 70), width=int(9 * s))
    d.rounded_rectangle([x - 18 * s, y - 6 * s, x + 18 * s, y + 48 * s], 14 * s, fill=col)
    d.ellipse([x - 15 * s, y - 40 * s, x + 15 * s, y - 8 * s], fill=(235, 190, 150)); d.pieslice([x - 16 * s, y - 44 * s, x + 16 * s, y - 14 * s], 180, 360, fill=(40, 30, 30))
    if phone: d.rounded_rectangle([x + 10 * s, y + 6 * s, x + 24 * s, y + 30 * s], 3, fill=(30, 40, 70)); d.rectangle([x + 12 * s, y + 9 * s, x + 22 * s, y + 26 * s], fill=(120, 190, 255))

def building(d, x, y, w, h, icp, lit, name=None):
    col, sign = _icp(icp); name = (name or sign).upper()
    d.rectangle([x, y, x + w, y + h], fill=(236, 230, 222)); d.rectangle([x, y, x + w, y + 18], fill=(200, 192, 184))
    # sign board
    d.rounded_rectangle([x + 20, y + 28, x + w - 20, y + 84], 10, fill=NAVY if lit else (50, 55, 75)); d.text((x + w / 2, y + 57), name, font=fit(d, name, 34, w - 70), fill=(255, 255, 255) if lit else (150, 155, 175), anchor="mm")
    # awning stripes
    n = 8; sw = (w - 8) / n
    for i in range(n):
        c = col if i % 2 == 0 else (250, 250, 250)
        if not lit: c = mix(c, (60, 60, 70), .5)
        d.polygon([(x + 4 + i * sw, y + 92), (x + 4 + (i + 1) * sw, y + 92), (x + 4 + (i + 1) * sw + 4, y + 124), (x + i * sw + 4 - 4 + 4, y + 124)], fill=c)
    # window and door
    wx0, wx1 = x + 22, x + w * .62; wy0, wy1 = y + 136, y + h - 22
    d.rounded_rectangle([wx0, wy0, wx1, wy1], 10, fill=(255, 226, 150) if lit else (80, 88, 110)); d.rounded_rectangle([wx0, wy0, wx1, wy1], 10, outline=(90, 80, 70), width=5)
    pc = mix(col, (0, 0, 0), .15) if lit else (110, 115, 135); d.rounded_rectangle([wx0 + 10, wy0 + 10, wx1 - 10, wy1 - 10], 8, fill=pc)
    prop(d, icp, (wx0 + wx1) / 2, (wy0 + wy1) / 2, 0.9)
    dx0 = x + w * .68; d.rounded_rectangle([dx0, wy0 - 8, x + w - 20, y + h], 6, fill=(120, 80, 55) if lit else (70, 60, 60)); d.ellipse([x + w - 36, y + h - 70, x + w - 28, y + h - 62], fill=GOLD)
    d.rounded_rectangle([dx0 + 12, wy0 + 6, x + w - 32, wy0 + 40], 6, fill=(255, 255, 255, 220) if lit else (90, 95, 110)); d.text(((dx0 + x + w - 20) / 2, wy0 + 24), "OPEN" if lit else "...", font=F(18), fill=GREEN if lit else GREY, anchor="mm")

def storefront(t0, icp="restaurant", mode="empty", name=None, cap="", **k):
    im, d = sky("dusk" if mode == "empty" else "night"); lit = mode != "empty"
    bw = 520; bx = (CW - bw) // 2; by = 150; bh = 320
    building(d, bx, by, bw, bh, icp, True if mode != "dark" else False, name)
    cols = [(230, 90, 90), (60, 150, 220), (240, 170, 40), (120, 80, 200), (40, 170, 110), (220, 110, 160)]
    if mode == "busy":
        for i in range(7):
            x = bx + bw + 30 - ((t0 * 70 + i * 62) % 360) if i < 4 else bx - 40 + ((t0 * 60 + i * 75) % 330) - 0
            yy = 458 + (i % 3) * 6; walker(d, x, yy, cols[i % 6], 1.0, t0 + i)
        for i in range(3): walker(d, bx + 60 + i * 52, 462, cols[(i + 2) % 6], .95, 0)
    elif mode == "empty":
        x = 40 + (t0 * 55) % (CW + 80); walker(d, CW - x, 458, (110, 120, 140), 1.0, t0, phone=True)
        d.text((bx + bw / 2, 520), "Koi customer nahi", font=F(30), fill=(255, 255, 255, int(220 * ease(t0 - .6))), anchor="mm")
    if cap: ill2.caption(d, t0, cap, y=590)
    return im.convert("RGB")

def street(t0, icp="restaurant", left="Aap", right="Competitor", cap="", **k):
    im, d = sky("night"); bw = 400
    building(d, 20, 170, bw, 300, icp, False, left); building(d, CW - bw - 20, 170, bw, 300, icp, True, right)
    cols = [(230, 90, 90), (60, 150, 220), (240, 170, 40), (120, 80, 200), (40, 170, 110)]
    arrive = ease(t0 / 2.5)
    for i in range(5):
        x0 = 450 - 40 * i + 0.0; x = x0 + (CW - bw + 40 - x0 + i * 38 - 30) * arrive * (1 if i else 1)
        walker(d, x, 458 + (i % 2) * 6, cols[i % 5], 1.0, t0 + i)
    pillbox(d, (60, 120, 330, 170), "Khaali", RED, size=28); pillbox(d, (CW - 330 - 20, 120, CW - 60, 170), "Bhara hua", GREEN, size=28)
    if cap: ill2.caption(d, t0, cap, y=590)
    return im.convert("RGB")

def phone_rank(t0, query="restaurant near me", you="Aapka Restaurant", rivals=("Taste Hub", "Spice Garden", "Food Court", "Royal Dine", "City Bites"), start=5, end=1, cap="", **k):
    im, d = ill2.canvas("sky"); px, py, pw, ph = 250, 24, 400, 575
    d.rounded_rectangle([px - 8, py - 8, px + pw + 8, py + ph + 8], 54, fill=(25, 30, 50)); d.rounded_rectangle([px, py, px + pw, py + ph], 46, fill=(250, 252, 255))
    d.rounded_rectangle([px + 20, py + 28, px + pw - 20, py + 78], 25, fill=(235, 240, 250)); d.text((px + 44, py + 53), query, font=fit(d, query, 24, pw - 100), fill=NAVY, anchor="lm")
    p = ease((t0 - .6) / 2.6); rank = start + (end - start) * p
    others = list(rivals[:5]); rowh = 92; y0 = py + 100; rows = []
    for i, nm in enumerate(others):
        shift = max(0.0, min(1.0, (i + 1) - (rank - 1)))
        rows.append((nm, i + 1 + shift))
    for nm, pf in rows:
        yy = y0 + (pf - 1) * rowh
        if yy > py + ph - 80: continue
        d.rounded_rectangle([px + 18, yy, px + pw - 18, yy + rowh - 10], 16, fill=(240, 243, 250)); d.ellipse([px + 30, yy + 18, px + 76, yy + 64], fill=(200, 208, 226)); d.text((px + 96, yy + 30), nm, font=F(26), fill=(90, 100, 125), anchor="lm"); d.text((px + 96, yy + 58), "4.1 ★", font=F(20), fill=GREY, anchor="lm")
    yy = y0 + (rank - 1) * rowh
    d.rounded_rectangle([px + 12, yy - 4, px + pw - 12, yy + rowh - 6], 18, fill=(224, 238, 255), outline=BLUE, width=5); d.ellipse([px + 30, yy + 14, px + 78, yy + 62], fill=BLUE)
    d.text((px + 54, yy + 38), str(int(round(rank))), font=F(30), fill=(255, 255, 255), anchor="mm"); d.text((px + 96, yy + 30), you, font=fit(d, you, 26, 150), fill=NAVY, anchor="lm")
    for i in range(5): star(d, px + 106 + i * 24, yy + 62, 10, GOLD)
    if p > .98: pillbox(d, (px + pw - 112, yy + 20, px + pw - 28, yy + 56), "Top!", GREEN, size=22)
    if cap: ill2.caption(d, t0, cap, y=590)
    return im.convert("RGB")

def map_grow(t0, label="Aapka Business", cap="", pins=7, **k):
    im, _ = ill2.map_bg(); d = ImageDraw.Draw(im, "RGBA"); cx, cy = 450, 300
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    for r, a in ((210, 25), (140, 45), (70, 70)):
        rr = r * ease(t0 / 1.4)
        od.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(30, 86, 240, int(a * ease(t0))), outline=(30, 86, 240, int(150 * ease(t0))), width=3)
    im = Image.alpha_composite(im, ov); d = ImageDraw.Draw(im, "RGBA")
    pos = [(250, 200), (640, 210), (300, 420), (610, 410), (450, 140), (170, 330), (730, 330), (520, 470)]
    for i in range(min(pins, 8)):
        tt = t0 - 1.0 - i * 0.28
        if tt <= 0: continue
        x, y = pos[i]; s = back(tt / .4); ill2.pin(d, x, y - 30 * (1 - ease(tt / .4)) , int(20 * s), GREEN)
        if tt < .8: d.ellipse([x - 40 * tt, y - 40 * tt, x + 40 * tt, y + 40 * tt], outline=(40, 180, 90, int(200 * (1 - tt / .8))), width=4)
    ill2.pin(d, cx, cy - 6, 34, RED); pillbox(d, (cx - 130, cy + 40, cx + 130, cy + 86), label, NAVY, size=26)
    n = int(max(0, min(pins, (t0 - 1.0) / .28)));
    pillbox(d, (20, 20, 290, 74), "Directions badh rahe" if n else "Directions", GREEN if n else GREY, size=24)
    if cap: ill2.caption(d, t0, cap, y=590)
    return im.convert("RGB")

def owner(t0, icp="restaurant", mood="worried", say="", cap="", **k):
    im, d = sky("day"); d.rectangle([0, 0, CW, CH], fill=(238, 244, 255))
    col, sign = _icp(icp); d.rounded_rectangle([60, 60, CW - 60, 440], 30, fill=(255, 255, 255)); d.rectangle([60, 440, CW - 60, 470], fill=mix(col, (255, 255, 255), .3))
    d.rounded_rectangle([90, 110, 320, 300], 28, fill=col); prop(d, icp, 205, 205, 1.6); d.rectangle([60, 330, CW - 60, 350], fill=mix(col, (0, 0, 0), .1))
    x, y = 560, 330; bob = math.sin(t0 * 2.2) * 4
    d.rounded_rectangle([x - 62, y - 120 + bob, x + 62, y + 150], 40, fill=col); d.rectangle([x - 28, y - 120 + bob, x + 28, y - 70 + bob], fill=(255, 255, 255))
    d.ellipse([x - 56, y - 230 + bob, x + 56, y - 118 + bob], fill=(232, 186, 146)); d.pieslice([x - 60, y - 240 + bob, x + 60, y - 150 + bob], 180, 360, fill=(36, 28, 28))
    eb = {"worried": -8, "happy": 6, "angry": -14}.get(mood, 0)
    for sx in (-1, 1):
        d.ellipse([x + sx * 24 - 6, y - 184 + bob, x + sx * 24 + 6, y - 170 + bob], fill=(30, 30, 40)); d.line([(x + sx * 40, y - 198 + bob + (eb * sx * -1) * .5), (x + sx * 10, y - 198 + bob - (eb * sx * -1) * .5)], fill=(36, 28, 28), width=5)
    if mood == "happy": d.arc([x - 28, y - 168 + bob, x + 28, y - 140 + bob], 20, 160, fill=(150, 60, 60), width=5)
    else: d.arc([x - 24, y - 150 + bob, x + 24, y - 130 + bob], 200, 340, fill=(150, 60, 60), width=5)
    d.rounded_rectangle([x + 40, y - 20 + bob, x + 100, y + 70 + bob], 10, fill=(30, 40, 70)); d.rectangle([x + 46, y - 12 + bob, x + 94, y + 60 + bob], fill=(120, 190, 255))
    if say:
        a = ease(t0 / .5); bx0, by0 = 100, 70
        d.rounded_rectangle([bx0, by0, bx0 + 330, by0 + 84], 24, fill=(255, 255, 255, int(255 * a)), outline=BLUE, width=4); d.text((bx0 + 165, by0 + 42), say, font=fit(d, say, 28, 300), fill=NAVY, anchor="mm")
    if cap: ill2.caption(d, t0, cap, y=590)
    return im.convert("RGB")

def trend(t0, title="Dheere dheere badhta hai", labels=("Pehle", "Baad mein"), cap="", up=True, **k):
    im, d = ill2.canvas("sky"); d.rounded_rectangle([40, 30, CW - 40, 560], 30, fill=(255, 255, 255)); d.text((CW / 2, 80), title, font=fit(d, title, 34, 760), fill=NAVY, anchor="mm")
    x0, y0, x1, y1 = 110, 480, 810, 150
    for i in range(5): d.line([(x0, y0 - i * 82), (x1, y0 - i * 82)], fill=(228, 233, 245), width=2)
    pts = [(x0 + i * (x1 - x0) / 7, y0 - ((i * 9 + 14) if up else (120 - i * 9)) * 2.4 * (1 + (i % 2) * .04)) for i in range(8)]
    n = (len(pts) - 1) * ease(t0 / 2.4)
    for i in range(int(n)): d.line([pts[i], pts[i + 1]], fill=GREEN if up else RED, width=9, joint="curve")
    f = n - int(n)
    if int(n) < len(pts) - 1:
        a, b = pts[int(n)], pts[int(n) + 1]; e = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f); d.line([a, e], fill=GREEN if up else RED, width=9); ex = e
    else: ex = pts[-1]
    d.ellipse([ex[0] - 16, ex[1] - 16, ex[0] + 16, ex[1] + 16], fill=GREEN if up else RED, outline=(255, 255, 255), width=5)
    d.text((x0, y0 + 36), labels[0], font=F(26), fill=GREY, anchor="lm"); d.text((x1, y0 + 36), labels[1], font=F(26), fill=GREY, anchor="rm")
    if cap: ill2.caption(d, t0, cap, y=590)
    return im.convert("RGB")

T = dict(storefront=storefront, street=street, phone_rank=phone_rank, map_grow=map_grow, owner=owner, trend=trend)
ill2.T.update(T)
