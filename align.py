"""Audio + known sentences -> word timings (no ASR needed)."""
import re, subprocess, numpy as np, soundfile as sf

def speech_segs(mp3, gap=0.10):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-ar", "16000", "-ac", "1", "/tmp/_al.wav"], check=True)
    a, sr = sf.read("/tmp/_al.wav", dtype="float32")
    hop = 160; n = len(a) // hop
    e = np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(1)); db = 20 * np.log10(e + 1e-9)
    on = db > max(db.max() - 38, -55)
    segs = []; i = 0
    while i < n:
        if on[i]:
            j = i
            while j < n and on[j]: j += 1
            segs.append([i * 0.01, j * 0.01]); i = j
        else: i += 1
    m = []
    for s in segs:
        if m and s[0] - m[-1][1] < gap: m[-1][1] = s[1]
        else: m.append(s)
    return [(s, e) for s, e in m if e - s > 0.15], n * 0.01

def syl(w):
    w = re.sub(r"[^A-Za-z]", "", w).lower()
    return max(1, len(re.findall(r"[aeiouy]+", w)))

def sentence_windows(segs, sents):
    """choose K-1 biggest pauses as sentence boundaries, weighted by expected syllable position"""
    K = len(sents)
    if K == 1: return [(segs[0][0], segs[-1][1])]
    gaps = [((segs[i][1] + segs[i + 1][0]) / 2, segs[i + 1][0] - segs[i][1], i) for i in range(len(segs) - 1)]
    wt = [sum(syl(w) for w in s.split()) for s in sents]; tot = sum(wt)
    D = sum(e - s for s, e in segs)
    def real(u):  # speech-time -> clock time
        for s, e in segs:
            if u <= e - s: return s + u
            u -= (e - s)
        return segs[-1][1]
    chosen = []; cum = 0; last = -1
    for k in range(K - 1):
        cum += wt[k]; exp = real(D * cum / tot)
        room = len(gaps) - 1 - (K - 2 - k)
        cand = [g for g in gaps if last < g[2] <= room and g[1] >= 0.2]
        if not cand: cand = [g for g in gaps if last < g[2] <= room]
        g = min(cand, key=lambda g: abs(g[0] - exp) - 3.0 * g[1])
        chosen.append(g); last = g[2]
    wins = []; si = 0
    for g in chosen:
        wins.append((segs[si][0], segs[g[2]][1])); si = g[2] + 1
    wins.append((segs[si][0], segs[-1][1]))
    return wins

def build_words(segs, sents, wins):
    gaps = [((segs[i][1] + segs[i + 1][0]) / 2, segs[i + 1][0] - segs[i][1]) for i in range(len(segs) - 1)]
    gaps = [g for g in gaps if g[1] >= 0.08]
    def region(a, b):
        return [(max(s, a), min(e, b)) for s, e in segs if e > a and s < b and min(e, b) > max(s, a)]
    def spread(toks, a, b):
        rs = region(a, b); D = sum(e - s for s, e in rs) or 0.01
        if not rs: rs = [(a, b)]
        wt = [syl(t) for t in toks]; tot = sum(wt); res = []; cum = 0
        def real(u):
            for s, e in rs:
                if u <= e - s + 1e-9: return s + u
                u -= (e - s)
            return rs[-1][1]
        for t, w in zip(toks, wt):
            s0 = real(D * cum / tot); cum += w; s1 = real(D * cum / tot); res.append((t, s0, s1))
        return res
    out = []
    for (a, b), text in zip(wins, sents):
        toks = text.split(); base = spread(toks, a, b)
        ends = [i for i, t in enumerate(toks[:-1]) if re.search(r"[,.?!]$", t)]
        bounds = [a]
        for i in ends:
            exp = base[i][2]
            cand = [g for g in gaps if abs(g[0] - exp) <= 1.2 and a < g[0] < b and g[0] > bounds[-1] + 0.3]
            bounds.append(min(cand, key=lambda g: abs(g[0] - exp) - 0.5 * g[1])[0] if cand else exp)
        bounds.append(b)
        idx = [0] + [i + 1 for i in ends] + [len(toks)]
        for k in range(len(idx) - 1): out += spread(toks[idx[k]:idx[k + 1]], bounds[k], bounds[k + 1])
    return out

def chunks(words, sents):
    res = []; i = 0
    for text in sents:
        n = len(text.split()); ws = words[i:i + n]; i += n; cur = []
        for j, w in enumerate(ws):
            cur.append(w)
            if j == len(ws) - 1 or re.search(r"[,.?!]$", w[0]) or len(cur) >= 6: res.append(cur); cur = []
        if cur: res.append(cur)
    out = []
    for k, c in enumerate(res):
        s = c[0][1] - 0.08; e = c[-1][2] + 0.15
        if k + 1 < len(res): e = min(e, res[k + 1][0][1] - 0.03)
        out.append((s, e, c))
    return out

def align(mp3, sents):
    segs, dur = speech_segs(mp3)
    wins = sentence_windows(segs, sents)
    words = build_words(segs, sents, wins)
    return dict(segs=segs, wins=wins, words=words, chunks=chunks(words, sents), dur=dur)

def find(words, sents, sidx, key, nth=0):
    """time of nth occurrence of word `key` inside sentence sidx"""
    off = sum(len(s.split()) for s in sents[:sidx]); k = 0
    for t, s, e in words[off:off + len(sents[sidx].split())]:
        if re.sub(r"[^a-z0-9]", "", t.lower()) == key:
            if k == nth: return s
            k += 1
    raise KeyError((sidx, key))
