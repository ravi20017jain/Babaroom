import numpy as np
SR = 44100
def _env(n, a=0.004, d=8.0):
    t = np.arange(n)/SR
    return np.minimum(1, t/a) * np.exp(-d*t)
def pop(f0=700, f1=1200, dur=0.16):
    n = int(SR*dur); t = np.arange(n)/SR
    f = f0 + (f1-f0)*np.minimum(1, t/0.05)
    return np.sin(2*np.pi*np.cumsum(f)/SR) * _env(n, 0.003, 22)
def ding():
    n = int(SR*0.5); t = np.arange(n)/SR
    x = np.sin(2*np.pi*1318*t) + 0.5*np.sin(2*np.pi*1975*t) + 0.25*np.sin(2*np.pi*2637*t)
    return x * _env(n, 0.002, 7) * 0.6
def thud():
    n = int(SR*0.28); t = np.arange(n)/SR
    f = 180 - 90*np.minimum(1, t/0.2)
    return np.sin(2*np.pi*np.cumsum(f)/SR) * _env(n, 0.003, 12)
def tick():
    n = int(SR*0.05); t = np.arange(n)/SR
    return np.sin(2*np.pi*2200*t) * _env(n, 0.001, 70) * 0.5
def whoosh(dur=0.5, seed=1):
    rng = np.random.default_rng(seed); n = int(SR*dur)
    x = rng.standard_normal(n)
    # sweeping band: simple moving-average low-pass whose width shrinks (bright sweep)
    out = np.zeros(n); k = 1
    y = np.cumsum(x); 
    for w in (6, 30):
        out += (y[w:].tolist() and np.concatenate([np.zeros(w), (y[w:]-y[:-w])/w]))
    t = np.arange(n)/SR; env = np.sin(np.pi*np.clip(t/dur, 0, 1))**2
    return out*env*0.5/ (np.abs(out).max()+1e-9)
def chime():
    n = int(SR*1.0); t = np.arange(n)/SR; x = np.zeros(n)
    for i, f in enumerate([784, 988, 1175, 1568]):
        s = int(i*0.09*SR); m = n-s
        x[s:] += np.sin(2*np.pi*f*t[:m]) * _env(m, 0.003, 4.5) * 0.5
    return x

def music(total, bpm=96):
    n = int(total*SR); t = np.arange(n)/SR; beat = 60/bpm
    chords = [([110, 164.8, 220, 261.6], [440, 523.3, 659.3]), ([87.3, 130.8, 174.6, 220], [349.2, 440, 523.3]),
              ([130.8, 196, 261.6, 329.6], [523.3, 659.3, 784]), ([98, 146.8, 196, 246.9], [392, 493.9, 587.3])]
    out = np.zeros(n)
    bar = beat*4
    for b in range(int(total/bar)+1):
        pad, arp = chords[b % 4]; s0 = int(b*bar*SR); L = min(int(bar*SR), n-s0)
        if L <= 0: break
        tt = np.arange(L)/SR
        env = np.minimum(1, tt/0.5) * np.minimum(1, (bar-tt)/0.4).clip(0, 1)
        for f in pad:
            out[s0:s0+L] += (np.sin(2*np.pi*f*tt) + 0.3*np.sin(2*np.pi*2*f*tt)) * env * 0.07
        for k in range(8):
            ps = s0 + int(k*beat/2*SR); m = min(int(0.5*SR), n-ps)
            if m <= 0: continue
            f = arp[(k*2+ (k//3)) % len(arp)]; tp = np.arange(m)/SR
            out[ps:ps+m] += (np.sin(2*np.pi*f*tp) + 0.4*np.sin(2*np.pi*2*f*tp)) * np.exp(-7*tp) * 0.06
        for k in (0, 2):  # soft kick on beats 1 and 3
            ps = s0 + int(k*beat*SR); m = min(int(0.3*SR), n-ps)
            if m <= 0: continue
            tp = np.arange(m)/SR; f = 55 + 70*np.exp(-30*tp)
            out[ps:ps+m] += np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-9*tp) * 0.22
        rng = np.random.default_rng(b)
        for k in range(8):  # hats on off-beats
            if k % 2 == 0: continue
            ps = s0 + int(k*beat/2*SR); m = min(int(0.06*SR), n-ps)
            if m <= 0: continue
            nz = np.diff(rng.standard_normal(m+1)); out[ps:ps+m] += nz * np.exp(-60*np.arange(m)/SR) * 0.05
    fade = np.minimum(1, t/0.8) * np.minimum(1, (total-t)/1.5).clip(0, 1)
    out *= fade
    return out / (np.abs(out).max()+1e-9) * 0.7
