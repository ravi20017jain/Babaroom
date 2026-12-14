"""Spec-driven reel renderer.  python3 engine.py spec.json voice.mp3 out.mp4 [preview t1 t2 ...]"""
import sys, json, math, re, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from multiprocessing import Pool
import align, ill2, ill3

W, H, FPS = 1080, 1920, 30
NAVY = (15, 42, 85); BLUE = (30, 86, 240); GREEN = (40, 180, 90); RED = (225, 60, 60); GREY = (150, 160, 180); YEL = (255, 214, 10)
FBOLD = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
CARD = (60, 460, 960, 620); PANEL_Y = 1110
PRESET = {  # name: (cx, cy, zoom, box)
 "gym": (443, 150, 1.25, (16, 16, 408, 64)), "gym_list": (443, 369, 1.0, (8, 100, 412, 330)), "rest": (443, 150, 1.25, (16, 16, 408, 64)), "rest_list": (443, 369, 1.0, (8, 140, 412, 350)),
 "bb/header": (207, 200, 2.62, (20, 262, 390, 345)), "bb/info": (207, 470, 2.62, (20, 415, 410, 550)), "bb/photos": (207, 530, 2.62, (12, 335, 408, 730)),
 "bb/about": (207, 250, 2.62, (30, 160, 400, 345)), "bb/post": (207, 400, 2.62, (14, 205, 405, 595)), "reviewsE": (1095, 410, 1.5, (948, 330, 1462, 495)),
 "gm_reviews": (640, 270, 2.62, (450, 215, 820, 325)), "site_home": (768, 369, 1.0, (255, 108, 415, 158)), "geogrid": (768, 369, 1.0, (330, 40, 1430, 600)),
 "google/restaurants_search_aura_mall": (536, 369, 1.0, (8, 100, 412, 330)), "google/salon_search_bhopal": (536, 369, 1.0, (8, 100, 412, 330)), "google/skin_clinic_search_bhopal": (536, 369, 1.0, (8, 100, 412, 330)),
 "google/gym_search_bhopal": (536, 369, 1.0, (8, 100, 412, 330)), "google/hotels_search_bhopal": (536, 369, 1.0, None), "google/multi_location_chain_map_naveens": (768, 369, 1.0, None),
 "google/profile_overview_naveens": (536, 369, 1.0, None), "google/review_with_photos": (536, 369, 1.0, None), "google/hotel_lemon_tree_profile": (300, 369, 1.0, None),
 "content39": (880, 420, 1.0, (342, 305, 1420, 413)), "posts": (768, 369, 1.0, None), "contentE": (768, 369, 1.0, None),
}
ALIAS = {"gym_list": "gym", "rest_list": "rest"}
_fonts = {}; _assets = {}
def font(sz): 
    if sz not in _fonts: _fonts[sz] = ImageFont.truetype(FBOLD, sz)
    return _fonts[sz]
def img(name):
    n = ALIAS.get(name, name)
    if n not in _assets:
        p = f"assets/{n}.jpg" if not n.startswith("google/") else f"assets/{n}.jpg"
        _assets[n] = Image.open(p).convert("RGB")
    return _assets[n]
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def back(x):
    x = max(0.0, min(1.0, x)); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def prog(t, t0, d=0.35): return max(0.0, min(1.0, (t - t0) / d))

class Reel:
    def __init__(self, spec, mp3):
        self.sp = spec; self.day = spec["day"]
        self.sents = [s["rom"] for s in spec["sents"]]
        self.al = align.align(mp3, self.sents); self.words = self.al["words"]; self.chunks = self.al["chunks"]
        self.audio = self.al["dur"]; self.total = self.audio + 1.0
        self.hook = spec["hook"]
        sc = spec["scenes"]; self.scenes = []
        for i, s in enumerate(sc):
            first = s["first"]; st = 0.0 if i == 0 else self.al["wins"][first][0] - 0.1
            self.scenes.append(st)
        self.end_at = self.anchor(spec["end_at"]) - 0.0
        self.scenes.append(self.end_at); self.scenes.append(self.total)
        self.beats = []; self.pills = []
        for i, s in enumerate(sc):
            a, b = self.scenes[i], self.scenes[i + 1]
            bl = s["beats"]; ts = [a] + [max(a + 0.4, self.anchor(x["at"])) if x.get("at") else a for x in bl[1:]]
            for k, bt in enumerate(bl):
                self.beats.append(dict(t0=ts[k], t1=ts[k + 1] if k + 1 < len(bl) else b, **bt))
            for p in s.get("pills", []): self.pills.append((i, p["label"], p.get("state", "good"), self.anchor(p["at"])))
        self.wa = self.anchor(spec.get("whatsapp_at", spec["end_at"]))
    def anchor(self, a):
        m = re.match(r"s(\d+)(?::([a-z0-9]+)(?:#(\d+))?)?$", a)
        si = int(m.group(1))
        if not m.group(2): return self.al["wins"][si][0]
        return align.find(self.words, self.sents, si, m.group(2), int(m.group(3) or 0))

# ---------- primitives ----------
def rounded(w, h, r, fill, outline=None, width=0):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=fill, outline=outline, width=width); return im
def pill(label, state, w, h, fs):
    col = {"bad": RED, "good": GREEN, "pending": GREY}[state]
    im = rounded(w, h, h // 2, (255, 255, 255, 255), col + (255,), 4); d = ImageDraw.Draw(im)
    r = h // 2 - 12; cx = 12 + r + 4; cy = h // 2
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (255,))
    if state == "bad":
        d.line([(cx - r * .38, cy - r * .38), (cx + r * .38, cy + r * .38)], fill=(255, 255, 255), width=6); d.line([(cx - r * .38, cy + r * .38), (cx + r * .38, cy - r * .38)], fill=(255, 255, 255), width=6)
    elif state == "good":
        d.line([(cx - r * .45, cy), (cx - r * .1, cy + r * .38), (cx + r * .5, cy - r * .38)], fill=(255, 255, 255), width=7, joint="curve")
    f = font(fs)
    while d.textlength(label, font=f) > w - (cx + r + 16) - 14 and fs > 16: fs -= 1; f = font(fs)
    d.text((cx + r + 16, cy), label, font=f, fill=NAVY if state != "pending" else (110, 120, 140), anchor="lm"); return im
def sc_layer(layer, p, cx, cy, canvas, pop=True):
    if p <= 0: return
    s = (0.6 + 0.4 * back(p)) if pop else 1.0; a = ease(p * 1.6)
    w, h = layer.size; nw, nh = max(1, int(w * s)), max(1, int(h * s))
    L = layer.resize((nw, nh), Image.LANCZOS) if (nw, nh) != (w, h) else layer.copy()
    if a < 1: L.putalpha(L.split()[3].point(lambda v: int(v * a)))
    canvas.alpha_composite(L, (int(cx - nw / 2), int(cy - nh / 2)))
def pin(color, size):
    S = 4; s = size * S; im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = s * .36; cx = s / 2; cy = s * .38
    d.polygon([(cx - r * .86, cy + r * .5), (cx + r * .86, cy + r * .5), (cx, s * .97)], fill=color + (255,)); d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color + (255,)); d.ellipse([cx - r * .42, cy - r * .42, cx + r * .42, cy + r * .42], fill=(255, 255, 255, 255))
    return im.resize((size, size), Image.LANCZOS)

_sh = None; _mk = None; _bg = None; _logo = None
def card_shadow():
    global _sh
    if _sh is None:
        x, y, w, h = CARD; sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([x, y + 14, x + w, y + h + 14], 36, fill=(20, 50, 120, 70)); _sh = sh.filter(ImageFilter.GaussianBlur(24))
    return _sh
def rmask():
    global _mk
    if _mk is None: _mk = Image.new("L", CARD[2:], 0); ImageDraw.Draw(_mk).rounded_rectangle([0, 0, CARD[2] - 1, CARD[3] - 1], 30, fill=255)
    return _mk
def logo():
    global _logo
    if _logo is None: _logo = Image.open("assets/logo.png").convert("RGBA")
    return _logo

_GEN = {}
def _gen(n):
    if n not in _GEN: _GEN[n] = Image.open("assets/gen/%s.png" % n).convert("RGB")
    return _GEN[n]
def beat_img(R, b, t):
    vis = b["vis"]; t0, t1 = b["t0"], b["t1"]
    if vis.startswith("ill:"):
        return ill2.render(vis[4:], max(0.0, t - t0), **b.get("args", {})).resize(CARD[2:])
    if vis.startswith("gen:"):
        x, y, w, h = CARD; p = ease((t - t0) / max(0.01, t1 - t0)); src = _gen(vis[4:]); iw, ih = src.size
        zz = 1 + 0.08 * p; cw = iw / zz; ch = cw * h / w
        if ch > ih / zz: ch = ih / zz; cw = ch * w / h
        x0 = (iw - cw) / 2 + (iw - cw) * 0.15 * (p - .5); y0 = (ih - ch) / 2
        return src.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((w, h), Image.BICUBIC)
    name = vis[4:]; cx, cy, z, box = PRESET.get(name, (768, 369, 1.0, None))
    if "crop" in b: cx, cy, z = b["crop"]
    if "box" in b: box = tuple(b["box"]) if b["box"] else None
    x, y, w, h = CARD; p = ease((t - t0) / max(0.01, t1 - t0)); zz = z * (1 + 0.06 * p)
    ch = 738 / zz; cw = ch * w / h
    x0 = min(max(cx + 8 * p - cw / 2, 0), 1536 - cw); y0 = min(max(cy - ch / 2, 0), 738 - ch)
    im = img(name).crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((w, h), Image.BICUBIC); d = ImageDraw.Draw(im, "RGBA")
    if box:
        a = ease((t - t0 - b.get("box_delay", 0.3)) / 0.35)
        if a > 0:
            sx = w / cw; bx = [(box[0] - x0) * sx, (box[1] - y0) * sx, (box[2] - x0) * sx, (box[3] - y0) * sx]; pulse = .5 + .5 * math.sin((t - t0) * 6)
            d.rounded_rectangle(bx, 14, fill=(30, 86, 240, int(35 * a))); d.rounded_rectangle(bx, 14, outline=(30, 86, 240, int(255 * a)), width=int(5 + 3 * pulse))
    return im

def draw_card(R, canvas, t):
    bs = R.beats; cur = bs[-1]
    for b in bs:
        if b["t0"] <= t < b["t1"]: cur = b; break
    i = bs.index(cur); im = beat_img(R, cur, t); f = ease((t - cur["t0"]) / .25)
    if i > 0 and f < 1 and bs[i - 1]["t1"] <= cur["t0"] + 1e-6: im = Image.blend(beat_img(R, bs[i - 1], bs[i - 1]["t1"] - .01), im, f)
    canvas.alpha_composite(card_shadow()); canvas.paste(im.convert("RGBA"), (CARD[0], CARD[1]), rmask())

def grid_pos(i, n, cols, pw, ph, gx=16, gy=14):
    rows = math.ceil(n / cols); r, c = divmod(i, cols); cnt = cols if r < rows - 1 else n - cols * (rows - 1)
    totw = cnt * pw + (cnt - 1) * gx; return (W - totw) / 2 + c * (pw + gx) + pw / 2, PANEL_Y + r * (ph + gy) + ph / 2
def panel(R, c, t, si):
    ps = [p for p in R.pills if p[0] == si]; n = len(ps)
    if not n: return
    cols, pw, ph, fs = (2, 440, 84, 29) if n <= 4 else (3, 300, 80, 26)
    for i, (_, lab, st, t0) in enumerate(ps):
        if t < t0 - .05: continue
        x, y = grid_pos(i, n, cols, pw, ph); sc_layer(pill(lab, st, pw, ph, fs), prog(t, t0 - .05, .35), x, y, c, pop=(st != "pending"))

def badge(R, c):
    L = rounded(250, 64, 32, NAVY + (255,)); ImageDraw.Draw(L).text((125, 33), f"DAY {R.day}", font=font(32), fill=(255, 255, 255), anchor="mm"); c.alpha_composite(L, (56, 118))
def bar(R, d):
    d.rectangle([0, 0, W, 14], fill=(200, 214, 244)); d.rectangle([0, 0, int(W * (((R.day - 1) % 30) + 1) / 30), 14], fill=BLUE)
def head(R, c, t, i):
    d = ImageDraw.Draw(c, "RGBA"); H0 = R.sp["scenes"][i]["head"]
    if i == 0 and t < 2.5:
        a = ease(t / .18) * (1 - ease((t - 1.8) / .35)); sc = 1 + .12 * (1 - ease(t / .35))
        if a > .01: d.multiline_text((W / 2, 250 + (1 - ease(t / .25)) * 18), R.hook, font=font(int(86 * sc)), fill=(225, 60, 60, int(255 * a)), anchor="ma", align="center", spacing=14)
        ta = ease((t - 2.2) / .35)
        if ta > .01: d.multiline_text((W / 2, 262), H0, font=font(66), fill=NAVY + (int(255 * ta),), anchor="ma", align="center", spacing=14)
        return
    ta = ease((t - R.scenes[i]) / .4); d.multiline_text((W / 2, 262 + (1 - ta) * 25), H0, font=font(66), fill=NAVY, anchor="ma", align="center", spacing=14)
def subtitle(R, c, t):
    cur = None
    for s, e, ws in R.chunks:
        if s <= t < e: cur = (s, e, ws)
    if not cur: return
    d = ImageDraw.Draw(c, "RGBA"); f = font(56); ws = cur[2]; lines = []; line = []
    for w in ws:
        if d.textlength(" ".join(x[0] for x in line + [w]), font=f) <= 900 or not line: line.append(w)
        else: lines.append(line); line = [w]
    lines.append(line); lh = 80; bh = lh * len(lines) + 40; y0 = 1500 - bh; a = ease((t - cur[0]) / .12)
    d.rounded_rectangle([60, y0, W - 60, 1500], 30, fill=(12, 30, 70, int(228 * a))); sp = d.textlength(" ", font=f)
    for li, ln in enumerate(lines):
        tot = sum(d.textlength(w[0], font=f) for w in ln) + sp * (len(ln) - 1); x = (W - tot) / 2; yy = y0 + 20 + lh * li + lh / 2
        for w in ln:
            on = w[1] - .02 <= t < w[2] + .02; d.text((x, yy), w[0], font=f, fill=(YEL if on else (255, 255, 255)) + (int(255 * a),), anchor="lm"); x += d.textlength(w[0], font=f) + sp

def bg(R):
    global _bg
    if _bg is None:
        g = np.linspace(0, 1, H)[:, None, None]; arr = (np.array([255, 255, 255]) * (1 - g) + np.array([222, 235, 255]) * g) * np.ones((H, W, 3))
        _bg = Image.fromarray(arr.astype("uint8")).convert("RGBA"); bar(R, ImageDraw.Draw(_bg))
    return _bg.copy()
def end_card(R, t):
    g = np.linspace(0, 1, H)[:, None, None]; arr = (np.array([225, 238, 255]) * (1 - g) + np.array([255, 255, 255]) * g) * np.ones((H, W, 3))
    c = Image.fromarray(arr.astype("uint8")).convert("RGBA"); d = ImageDraw.Draw(c, "RGBA"); bar(R, d); tt = t - R.end_at
    for k in range(3):
        ph = ((tt * .6) + k / 3.0) % 1.0; r = 120 + ph * 520; d.ellipse([W / 2 - r, 760 - r, W / 2 + r, 760 + r], outline=BLUE + (int(90 * (1 - ph)),), width=4)
    a = ease(tt / .9); sc = .92 + .08 * a; lg = logo(); lw = int(900 * sc); lh = int(lg.height * lw / lg.width); lg2 = lg.resize((lw, lh), Image.LANCZOS); lg2.putalpha(lg2.split()[3].point(lambda v: int(v * a)))
    c.alpha_composite(lg2, (int((W - lw) / 2), 640)); q = prog(tt, .2, .7)
    if q > 0: c.alpha_composite(pin(BLUE, 120), (W // 2 - 60, int(420 - (1 - back(q)) * 220)))
    d.text((W / 2, 900), "Grow Your Local Business", font=font(58), fill=NAVY + (int(255 * ease((tt - 2.0) / .6)),), anchor="mm")
    p3 = prog(t, R.wa - .2, .5)
    if p3 > 0:
        L = rounded(860, 210, 44, BLUE + (255,)); dd = ImageDraw.Draw(L); dd.text((430, 70), "WhatsApp par contact kijiye", font=font(50), fill=(255, 255, 255), anchor="mm"); dd.text((430, 145), "+91 88896 52586", font=font(58), fill=(255, 255, 255), anchor="mm"); sc_layer(L, p3, W / 2, 1140, c)
    return c

def scene_idx(R, t):
    for i in range(len(R.scenes) - 2):
        if R.scenes[i] <= t < R.scenes[i + 1]: return i
    return len(R.scenes) - 2
def frame_at(R, t, subs=True):
    i = scene_idx(R, t); n = len(R.scenes) - 2
    if i == n:
        c = end_card(R, t); badge(R, c)
        if subs: subtitle(R, c, t)
        return c
    c = bg(R); li = logo(); lw = 330; lh = int(li.height * lw / li.width); c.alpha_composite(li.resize((lw, lh), Image.LANCZOS), (int((W - lw) / 2), 110))
    head(R, c, t, i); badge(R, c); draw_card(R, c, t); panel(R, c, t, i)
    if subs: subtitle(R, c, t)
    return c
def render_frame(n):
    R = G["R"]; t = n / FPS; f = frame_at(R, t)
    for k in range(1, len(R.scenes) - 1):
        if R.scenes[k] <= t < R.scenes[k] + .3: f = Image.blend(frame_at(R, R.scenes[k] - .02, False), f, ease((t - R.scenes[k]) / .3))
    if t < .5:
        z = 1 + .06 * (1 - ease(t / .5)); w2, h2 = int(W / z), int(H / z); f = f.crop(((W - w2) // 2, (H - h2) // 2, (W - w2) // 2 + w2, (H - h2) // 2 + h2)).resize((W, H), Image.BICUBIC)
    return f.convert("RGB").tobytes()
G = {}
def make_audio(R, mp3, out_m4a):
    import soundfile as sf, sfxlib as S
    sfx = np.zeros(int(R.total * S.SR) + S.SR)
    def put(t, x, g=.5): i = int(t * S.SR); sfx[i:i + len(x)] += x[:len(sfx) - i] * g
    for (_, _, st, t0) in R.pills: put(t0, S.pop() if st == "good" else S.thud(), .45 if st == "good" else .5)
    for k in range(1, len(R.scenes) - 1): put(R.scenes[k] - .12, S.whoosh(.5, k), .55)
    for b in R.beats[1:]: put(b["t0"], S.tick(), .35)
    put(R.wa - .2, S.chime(), .6)
    sf.write("/tmp/_music.wav", S.music(R.total), S.SR); sf.write("/tmp/_sfx.wav", sfx, S.SR)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-i", "/tmp/_music.wav", "-i", "/tmp/_sfx.wav", "-filter_complex",
        f"[0:a]apad,atrim=0:{R.total},asplit[v][v2];[1:a]volume=0.55[m];[m][v2]sidechaincompress=threshold=0.015:ratio=10:attack=15:release=350[md];[v][md][2:a]amix=inputs=3:normalize=0:duration=first[x];[x]alimiter=limit=0.89[o]",
        "-map", "[o]", "-t", str(R.total), "-ar", "44100", "-c:a", "aac", "-b:a", "192k", out_m4a], check=True)
def main():
    spec = json.load(open(sys.argv[1])); mp3 = sys.argv[2]; out = sys.argv[3]
    R = Reel(spec, mp3); G["R"] = R
    if len(sys.argv) > 4 and sys.argv[4] == "preview":
        for tt in [float(x) for x in sys.argv[5:]]: frame_at(R, tt).convert("RGB").save(f"out/pv_{tt}.png")
        return
    make_audio(R, mp3, "/tmp/_mix.m4a"); N = int(R.total * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", "/tmp/_mix.m4a", "-t", f"{R.total}",
        "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    with Pool(2) as pool:
        for b in pool.imap(render_frame, range(N), chunksize=8): p.stdin.write(b)
    p.stdin.close(); p.wait(); print("done", out, R.total)
if __name__ == "__main__": main()
