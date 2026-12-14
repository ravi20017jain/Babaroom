import math
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
CW, CH = 900, 620
FB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
_f = {}
def F(s):
    if s not in _f: _f[s] = ImageFont.truetype(FB, s)
    return _f[s]
def ease(x):
    x = max(0.0, min(1.0, x)); return x*x*(3-2*x)
def back(x):
    x = max(0.0, min(1.0, x)); c1 = 1.70158; c3 = c1+1
    return 1 + c3*(x-1)**3 + c1*(x-1)**2

def sky(d, im):
    for y in range(CH):
        k = y/CH
        d.line([(0,y),(CW,y)], fill=(int(205+30*k), int(232+14*k), 255))

def road(d):
    d.rectangle([0,500,CW,CH], fill=(104,110,128))
    d.rectangle([0,486,CW,506], fill=(205,210,222))
    for x in range(-20, CW, 110): d.rectangle([x,568,x+60,576], fill=(235,238,245))

def bottle(d, x, y, col):
    d.rounded_rectangle([x,y+14,x+22,y+62], 6, fill=col); d.rectangle([x+7,y,x+15,y+16], fill=col)
    d.rectangle([x+3,y+30,x+19,y+44], fill=(255,255,255))
def box(d, x, y, col):
    d.rounded_rectangle([x,y,x+46,y+44], 5, fill=col); d.rectangle([x+6,y+14,x+40,y+24], fill=(255,255,255))
def jar(d, x, y, col):
    d.rounded_rectangle([x,y+8,x+34,y+54], 8, fill=col); d.rounded_rectangle([x+2,y,x+32,y+12], 4, fill=(70,70,90))

def shelf_items(d, x0, y0, w, n, seed, scale=1.0):
    cols = [(230,80,70),(250,170,40),(60,170,110),(60,120,230),(160,90,200),(240,120,160)]
    x = x0
    for i in range(n):
        c = cols[(i+seed) % len(cols)]
        k = (i+seed) % 3
        if k == 0: bottle(d, x, y0-62, c); x += 34
        elif k == 1: box(d, x, y0-44, c); x += 58
        else: jar(d, x, y0-54, c); x += 46
        if x > x0+w-40: break

def awning(d, x0, x1, y0, y1, a=(215,50,60), b=(255,255,255)):
    n = 12; w = (x1-x0)/n
    for i in range(n):
        d.polygon([(x0+i*w,y0),(x0+(i+1)*w,y0),(x0+(i+1)*w,y1),(x0+i*w,y1)], fill=a if i%2==0 else b)
        d.pieslice([x0+i*w, y1-w/2, x0+(i+1)*w, y1+w/2], 0, 180, fill=a if i%2==0 else b)

def shop(d, x0=140, y0=130, w=620, h=360, sign="Aapki Shop", open_=True):
    d.rectangle([x0,y0+70,x0+w,y0+h], fill=(255,244,224))
    d.rectangle([x0-10,y0+h-10,x0+w+10,y0+h], fill=(150,120,95))
    awning(d, x0-20, x0+w+20, y0+40, y0+100)
    # sign
    d.rounded_rectangle([x0+w/2-130,y0-6,x0+w/2+130,y0+44], 12, fill=(20,50,100))
    d.text((x0+w/2,y0+19), sign, font=F(32), fill=(255,255,255), anchor="mm")
    # windows with shelves
    for wx in (x0+30, x0+w-230):
        d.rounded_rectangle([wx,y0+150,wx+200,y0+h-30], 10, fill=(190,225,250), outline=(120,90,70), width=6)
        for sy in (y0+215, y0+280):
            d.rectangle([wx+8,sy,wx+192,sy+6], fill=(150,110,80))
            shelf_items(d, wx+14, sy, 170, 5, wx//7+sy//9)
    # door
    dx = x0+w/2-50
    d.rounded_rectangle([dx,y0+140,dx+100,y0+h], 8, fill=(170,215,245), outline=(120,90,70), width=6)
    d.line([(dx+50,y0+140),(dx+50,y0+h)], fill=(120,90,70), width=4)
    d.ellipse([dx+40,y0+250,dx+48,y0+258], fill=(120,90,70)); d.ellipse([dx+52,y0+250,dx+60,y0+258], fill=(120,90,70))
    d.rounded_rectangle([dx+14,y0+160,dx+86,y0+188], 6, fill=(30,160,90) if open_ else (150,150,160))
    d.text((dx+50,y0+174), "OPEN" if open_ else "...", font=F(18), fill=(255,255,255), anchor="mm")

def star(d, cx, cy, r, fill):
    pts = []
    for i in range(10):
        a = -math.pi/2 + i*math.pi/5; rr = r if i%2==0 else r*0.45
        pts.append((cx+rr*math.cos(a), cy+rr*math.sin(a)))
    d.polygon(pts, fill=fill)

def person(d, x, y, col, phone=True, s=1.0, flip=False):
    # simple flat figure, feet at y
    hd = 17*s
    d.ellipse([x-hd, y-150*s, x+hd, y-150*s+2*hd], fill=(245,200,160))
    d.rounded_rectangle([x-24*s, y-112*s, x+24*s, y-52*s], 12, fill=col)
    d.rectangle([x-20*s, y-56*s, x-4*s, y-2*s], fill=(50,60,90)); d.rectangle([x+4*s, y-56*s, x+20*s, y-2*s], fill=(50,60,90))
    if phone:
        d.rectangle([x+(8 if not flip else -22)*s, y-100*s, x+(22 if not flip else -8)*s, y-76*s], fill=(20,24,40))
        d.rectangle([x+(10 if not flip else -20)*s, y-98*s, x+(20 if not flip else -10)*s, y-80*s], fill=(120,190,255))

# ---------------- scenes ----------------
_cache = {}
def base(name):
    if name in _cache: return _cache[name].copy()
    im = Image.new("RGB", (CW*2, CH*2)); 
    big = Image.new("RGB", (CW, CH)); d = ImageDraw.Draw(big)
    sky(d, big)
    # draw at 2x for smooth edges
    S = Image.new("RGB", (CW*2, CH*2), (255,255,255)); ds = ImageDraw.Draw(S)
    for y in range(CH*2):
        k = y/(CH*2); ds.line([(0,y),(CW*2,y)], fill=(int(205+30*k), int(232+14*k), 255))
    return None

def make_layer(fn):
    S = Image.new("RGB", (CW*2, CH*2)); d = ImageDraw.Draw(S)
    d.scale = 2
    return S, d

def draw_scaled(fn):
    """draw using 1x coordinates onto 2x canvas via transform proxy"""
    S = Image.new("RGB", (CW*2, CH*2), (255,255,255))
    class P:
        def __init__(s): s.d = ImageDraw.Draw(S)
        def _sc(s, v):
            if isinstance(v, (list, tuple)): return [s._sc(i) for i in v]
            return v*2
        def line(s, xy, **k): 
            if 'width' in k: k['width'] *= 2
            s.d.line(s._flat(xy), **k)
        def _flat(s, xy):
            if isinstance(xy[0], (list, tuple)): return [(a*2, b*2) for a, b in xy]
            return [v*2 for v in xy]
        def rectangle(s, xy, **k):
            if 'width' in k: k['width'] *= 2
            s.d.rectangle(s._flat(xy), **k)
        def rounded_rectangle(s, xy, r, **k):
            if 'width' in k: k['width'] *= 2
            s.d.rounded_rectangle(s._flat(xy), r*2, **k)
        def ellipse(s, xy, **k):
            if 'width' in k: k['width'] *= 2
            s.d.ellipse(s._flat(xy), **k)
        def pieslice(s, xy, a, b, **k): s.d.pieslice(s._flat(xy), a, b, **k)
        def polygon(s, xy, **k): s.d.polygon(s._flat(xy), **k)
        def text(s, xy, t, font=None, **k):
            f = ImageFont.truetype(FB, font.size*2)
            s.d.text((xy[0]*2, xy[1]*2), t, font=f, **k)
    p = P(); fn(p)
    return S.resize((CW, CH), Image.LANCZOS)

def _street_bg(p):
    for y in range(0, CH, 4):
        k = y/CH; p.rectangle([0,y,CW,y+4], fill=(int(205+30*k), int(232+14*k), 255))
    road(p)

def bg_shop():
    if "shop" not in _cache:
        def fn(p):
            _street_bg(p); shop(p)
        _cache["shop"] = draw_scaled(fn)
    return _cache["shop"].copy()

def ill_shop(t0):
    """t0 = seconds since beat start"""
    im = bg_shop().convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    # stars pop
    for i in range(5):
        p = ease((t0 - (0.9 + i*0.1)) / 0.3)
        if p > 0:
            r = 22*back(p); star(d, 330+i*60, 90, r, (255,190,30,255))
    # sparkle on the shop
    for k, (sx, sy) in enumerate([(160,170),(740,200),(450,120)]):
        a = max(0, math.sin(t0*5 + k*2)); 
        if a > 0.2: 
            r = 10*a; d.line([(sx-r,sy),(sx+r,sy)], fill=(255,255,255,255), width=3); d.line([(sx,sy-r),(sx,sy+r)], fill=(255,255,255,255), width=3)
    return im.convert("RGB")

def ill_products(t0):
    def fn(p):
        for y in range(0, CH, 4):
            k = y/CH; p.rectangle([0,y,CW,y+4], fill=(int(255-10*k), int(246-18*k), int(228-30*k)))
    S = draw_scaled(fn).convert("RGBA")
    d = ImageDraw.Draw(S)
    cols = [(230,80,70),(250,170,40),(60,170,110),(60,120,230),(160,90,200),(240,120,160)]
    BASE = 1.8; idx = 0
    for sy, seed in [(215, 0), (390, 3), (565, 5)]:
        d.rectangle([30, sy, 870, sy+16], fill=(150,110,80)); d.rectangle([30, sy+16, 870, sy+24], fill=(120,88,62))
        x = 70; i = 0
        while x < 820:
            kind = (i+seed) % 3; c = cols[(i+seed) % 6]
            ap = ease((t0 - 0.12 - idx*0.06) / 0.25)
            lay = Image.new("RGBA", (80, 80), (0,0,0,0)); ld = ImageDraw.Draw(lay)
            if kind == 0: bottle(ld, 28, 8, c); adv = 66
            elif kind == 1: box(ld, 17, 26, c); adv = 104
            else: jar(ld, 23, 16, c); adv = 86
            if ap > 0:
                sc = BASE * (0.5 + 0.5*back(ap))
                lay = lay.resize((int(80*sc), int(80*sc)), Image.LANCZOS)
                S.alpha_composite(lay, (int(x - 40*sc), int(sy - 70*sc)))
            x += adv; i += 1; idx += 1
    return S.convert("RGB")

def ill_tension(t0):
    """t0 since beat start. shop fades to dull, passers-by walk past to a competitor"""
    base_im = bg_shop()
    dull = ImageEnhance.Color(base_im).enhance(0.15); dull = ImageEnhance.Brightness(dull).enhance(0.72)
    k = ease(t0 / 0.9)
    im = Image.blend(base_im, dull, k).convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    # dark vignette
    ov = Image.new("RGBA", (CW, CH), (10, 20, 50, int(70*k))); im.alpha_composite(ov)
    d = ImageDraw.Draw(im, "RGBA")
    # people walking past (left -> right), none stop
    cols = [(230,90,90),(80,140,230),(70,170,120),(240,170,50)]
    for i in range(4):
        x = -80 + ((t0*170 + i*300) % 1200)
        y = 560 + (i % 2)*8
        bob = abs(math.sin(t0*8 + i))*5
        person(d, x, y - bob, cols[i], phone=True, s=0.95)
    # counter
    cx, cy = CW/2, 52
    d.rounded_rectangle([cx-220, cy-34, cx+220, cy+34], 22, fill=(255,255,255,235), outline=(225,60,60,255), width=4)
    d.text((cx-196, cy), "Aaj ke customers:", font=F(30), fill=(15,42,85,255), anchor="lm")
    pul = 0.5+0.5*math.sin(t0*6)
    d.text((cx+176, cy), "0", font=F(46), fill=(225, int(60+40*pul), int(60+40*pul), 255), anchor="mm")
    # arrow showing customers going to the next shop on the right
    ax = 700
    a = ease((t0-1.2)/0.4)
    if a > 0:
        d.rounded_rectangle([ax-110, 160, ax+150, 214], 20, fill=(30,86,240,int(240*a)))
        d.text((ax+20, 187), "Dusri shop ki taraf", font=F(24), fill=(255,255,255,int(255*a)), anchor="mm")
    return im.convert("RGB")

def ill_customer(t0):
    im = bg_shop().convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    x = -60 + min(t0, 3.6) * 150
    bob = abs(math.sin(t0*7))*5
    person(d, x, 548 - bob, (80,140,230), phone=True, s=1.25)
    a = ease((t0-0.9)/0.35)
    if a > 0:
        bx = min(max(x, 120), 760)
        d.rounded_rectangle([bx-120, 262, bx+120, 316], 20, fill=(30,86,240,int(240*a)))
        d.text((bx, 289), "Naya grahak", font=F(28), fill=(255,255,255,int(255*a)), anchor="mm")
    return im.convert("RGB")

def ill_phone(t0):
    im = Image.new("RGBA", (CW, CH)); d0 = ImageDraw.Draw(im)
    for y in range(CH):
        k = y/CH; d0.line([(0,y),(CW,y)], fill=(int(214+20*k), int(232+10*k), 255))
    def fn(p):
        p.rounded_rectangle([250, 20, 650, 640], 44, fill=(25, 30, 48))
        p.rounded_rectangle([262, 34, 638, 626], 34, fill=(255, 255, 255))
        p.text((450, 72), "Google", font=F(36), fill=(66,133,244), anchor="mm")
        p.rounded_rectangle([282, 110, 618, 160], 25, fill=(238,242,250))
        p.text((300, 135), "Aapki Shop reviews", font=F(22), fill=(60,70,100))
        p.rounded_rectangle([282, 185, 618, 330], 18, fill=(255,255,255), outline=(210,218,235), width=3)
        p.text((300, 215), "Aapki Shop", font=F(28), fill=(15,42,85))
    S = draw_scaled(fn).convert("RGBA")
    # draw only phone region: overlay on gradient via mask where S is not white-fill background
    mask = Image.new("L", (CW, CH), 0); md = ImageDraw.Draw(mask); md.rounded_rectangle([250,20,650,640], 44, fill=255)
    im.paste(S, (0,0), mask)
    d = ImageDraw.Draw(im, "RGBA")
    # stars fill one by one
    for i in range(5):
        a = ease((t0 - 0.9 - i*0.18)/0.25)
        star(d, 318+i*34, 262, 14, (255,190,30,255) if a > 0.5 else (200,205,215,255))
    d.text((505, 262), "(reviews...)", font=F(20), fill=(90,100,130,255), anchor="lm")
    # review lines with scanner
    ys = [352, 420, 488]
    for k, y in enumerate(ys):
        d.rounded_rectangle([290, y, 610, y+46], 12, fill=(240,244,252,255))
        d.ellipse([298, y+8, 328, y+38], fill=(190,200,225,255))
        d.rounded_rectangle([340, y+10, 580, y+20], 5, fill=(200,208,228,255)); d.rounded_rectangle([340, y+28, 520, y+36], 4, fill=(215,221,236,255))
    sy = 352 + ((t0*1.4) % 1.0)*160
    d.rounded_rectangle([284, sy-6, 616, sy+52], 14, outline=(30,86,240,255), width=4)
    # magnifier
    mx, my = 640 + math.sin(t0*3)*8, 440
    d.ellipse([mx-10, my-10, mx+70, my+70], outline=(30,86,240,255), width=10); d.line([(mx+60,my+60),(mx+100,my+100)], fill=(30,86,240,255), width=12)
    return im.convert("RGB")

def ill_doubt(t0):
    im = Image.new("RGB", (CW, CH)); d0 = ImageDraw.Draw(im)
    for y in range(CH):
        k = y/CH; d0.line([(0,y),(CW,y)], fill=(int(120+25*k), int(130+25*k), int(155+25*k)))
    im = im.convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([0,540,CW,CH], fill=(70,76,95,255))
    person(d, 450, 560, (230,90,90), phone=True, s=2.0)
    for i, (bx, by) in enumerate([(300,190),(450,140),(600,190)]):
        a = ease((t0-0.2-i*0.35)/0.3)
        if a > 0:
            r = 52*back(a)
            d.ellipse([bx-r, by-r, bx+r, by+r], fill=(255,255,255,235), outline=(225,60,60,255), width=5)
            d.text((bx, by+2), "?", font=F(int(70*max(0.3,a))), fill=(225,60,60,255), anchor="mm")
    a = ease((t0-1.3)/0.35)
    if a > 0:
        d.rounded_rectangle([140, 14, 760, 74], 26, fill=(255,255,255,int(245*a)), outline=(225,60,60,int(255*a)), width=4)
        d.text((450, 44), "Kya yahan jaana theek hai?", font=F(32), fill=(15,42,85,int(255*a)), anchor="mm")
    return im.convert("RGB")


def _map_bg(t0, pins, mine=None, show_mine=True, label=None, dim=False):
    im = Image.new("RGBA", (CW, CH), (233, 240, 232, 255)); d = ImageDraw.Draw(im, "RGBA")
    # streets
    for y in (90, 250, 410, 560): d.rectangle([0, y, CW, y+22], fill=(255, 255, 255, 255))
    for x in (130, 360, 600, 790): d.rectangle([x, 0, x+22, CH], fill=(255, 255, 255, 255))
    d.rectangle([380, 270, 580, 390], fill=(190, 226, 190, 255))
    d.ellipse([650, 430, 860, 540], fill=(176, 212, 245, 255))
    for k, (px, py, col) in enumerate(pins):
        a = ease((t0 - 0.15 - k*0.12)/0.3)
        if a <= 0: continue
        r = int(30*back(a)); py2 = py - (1-a)*40
        d.polygon([(px-r*0.7, py2+r*0.4), (px+r*0.7, py2+r*0.4), (px, py2+r*1.9)], fill=col)
        d.ellipse([px-r, py2-r, px+r, py2+r], fill=col); d.ellipse([px-r*0.4, py2-r*0.4, px+r*0.4, py2+r*0.4], fill=(255, 255, 255, 255))
    return im, d

def ill_search(t0):
    im = Image.new("RGBA", (CW, CH)); d0 = ImageDraw.Draw(im)
    for y in range(CH):
        k = y/CH; d0.line([(0,y),(CW,y)], fill=(int(214+20*k), int(232+10*k), 255))
    d = ImageDraw.Draw(im, "RGBA")
    # search bar typing
    txt = "dukaan near me"
    n = int(max(0, min(len(txt), (t0-0.3)*9)))
    d.rounded_rectangle([90, 50, 810, 130], 40, fill=(255,255,255,255), outline=(66,133,244,255), width=5)
    d.ellipse([122, 76, 150, 104], outline=(66,133,244,255), width=5); d.line([(146,100),(162,116)], fill=(66,133,244,255), width=5)
    d.text((190, 90), txt[:n] + ("|" if int(t0*3) % 2 == 0 else ""), font=F(36), fill=(15,42,85,255), anchor="lm")
    # map with pins around + person
    mp, md = _map_bg(max(0, t0-1.2), [(210,330,(225,60,60,255)),(430,250,(225,60,60,255)),(690,320,(225,60,60,255)),(300,480,(225,60,60,255)),(560,470,(225,60,60,255))])
    m = mp.crop((60, 120, 820, 560)).resize((720, 417)); mask = Image.new("L", m.size, 0); ImageDraw.Draw(mask).rounded_rectangle([0,0,m.size[0]-1,m.size[1]-1], 30, fill=255)
    im.paste(m, (90, 160), mask)
    d.rounded_rectangle([90, 160, 810, 577], 30, outline=(255,255,255,255), width=6)
    a = ease((t0-0.9)/0.4)
    if a > 0:
        sc = 0.8 + 0.2*back(a)
        d.rounded_rectangle([200, 548, 700, 604], 24, fill=(30,86,240,int(240*a)))
        d.text((450, 576), "Customer search kar raha hai", font=F(28), fill=(255,255,255,int(255*a)), anchor="mm")
    return im.convert("RGB")

def ill_mapsq(t0):
    pins = [(180,160,(225,60,60,255)),(400,230,(225,60,60,255)),(660,170,(225,60,60,255)),(250,440,(225,60,60,255)),(700,430,(225,60,60,255)),(520,480,(225,60,60,255))]
    im, d = _map_bg(t0, pins)
    # missing pin: dashed circle with ?
    a = ease((t0-1.0)/0.4)
    if a > 0:
        cx, cy = 450, 340; r = 64 + 6*math.sin(t0*5)
        d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(255,255,255,int(235*a)), outline=(225,60,60,int(255*a)), width=6)
        d.text((cx, cy+2), "?", font=F(int(96*max(0.4,a))), fill=(225,60,60,int(255*a)), anchor="mm")
        d.rounded_rectangle([190, 16, 710, 76], 28, fill=(255,255,255,int(245*a)), outline=(225,60,60,int(255*a)), width=4)
        d.text((450, 46), "Aapka business yahan hai?", font=F(32), fill=(15,42,85,int(255*a)), anchor="mm")
    return im.convert("RGB")

def ill_listing(t0):
    im = Image.new("RGBA", (CW, CH)); d0 = ImageDraw.Draw(im)
    for y in range(CH):
        k = y/CH; d0.line([(0,y),(CW,y)], fill=(int(214+20*k), int(232+10*k), 255))
    d = ImageDraw.Draw(im, "RGBA")
    a = ease(t0/0.4)
    d.rounded_rectangle([170, 70, 730, 560], 36, fill=(255,255,255,255), outline=(210,218,235,255), width=4)
    d.rectangle([170, 70, 730, 250], fill=(236,240,248,255))
    d.rounded_rectangle([170, 70, 730, 250], 36, fill=(236,240,248,255))
    d.rectangle([170, 200, 730, 250], fill=(236,240,248,255))
    d.text((450, 160), "No photo", font=F(34), fill=(160,170,195,255), anchor="mm")
    d.text((210, 288), "Business", font=F(40), fill=(15,42,85,255), anchor="lm")
    rows = [(325, "Address: ?"), (378, "Phone: ?"), (431, "Services: ?")]
    for k, (y, tx) in enumerate(rows):
        b = ease((t0-0.5-k*0.3)/0.3)
        d.rounded_rectangle([210, y, 690, y+44], 14, fill=(255,235,235,int(255*b)) if b > 0 else (240,244,252,255), outline=(225,60,60,int(255*b)), width=3)
        d.text((232, y+22), tx if b > 0.3 else "......", font=F(26), fill=(225,60,60,255) if b > 0.3 else (190,200,220,255), anchor="lm")
    c = ease((t0-1.5)/0.4)
    if c > 0:
        d.rounded_rectangle([230, 492, 670, 543], 24, fill=(225,60,60,int(255*c)))
        d.text((450, 518), "Adhoori profile", font=F(30), fill=(255,255,255,int(255*c)), anchor="mm")
    return im.convert("RGB")

def render(name, t0):
    return {"ill_shop": ill_shop, "ill_products": ill_products, "ill_tension": ill_tension, "ill_customer": ill_customer, "ill_phone": ill_phone, "ill_doubt": ill_doubt, "ill_search": ill_search, "ill_mapsq": ill_mapsq, "ill_listing": ill_listing}[name](t0)

if __name__ == "__main__":
    import sys
    for nm, tt in [("ill_shop",1.5),("ill_products",1.4),("ill_tension",2.5)]:
        render(nm, tt).save(f"out/ill_{nm}.png")
