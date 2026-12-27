"""Mixes the game's sounds from real recordings (sources.json says where each came from). No tone is made by a program: every grain is cut
from a recording; only level, pitch by a few percent, colour, order and room are set here.

    python3 mix.py [out folder]      reads raw/, writes 44.1 kHz stereo WAV files and grains.json (what each sound is made of);
                                      without a folder: listen/new, for the listening page

Needs numpy and ffmpeg."""
import glob, json, os, shutil, subprocess, sys, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(HERE, 'raw'); OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'listen', 'new')
SR = 44100; FF = shutil.which('ffmpeg') or '/opt/homebrew/bin/ffmpeg'; rng = np.random.default_rng(8); _files = {}; used = {}; now = ''
db = lambda d: 10 ** (d / 20)


def whole(pat):
    """A recording as mono, found by a part of its path."""
    if pat not in _files:
        p = sorted(p for p in glob.glob(os.path.join(RAW, '**', pat), recursive=True) if not os.path.isdir(p)); assert p, 'no recording ' + pat
        b = subprocess.run([FF, '-v', 'error', '-i', p[0], '-af', 'pan=mono|c0=c0', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout; _files[pat] = (np.frombuffer(b, '<f4').astype(np.float64), os.path.relpath(p[0], RAW))
    return _files[pat]


def eq(x, *pts):
    """Colour: (Hz, dB) points, straight lines between them over the octaves."""
    n = len(x) + 32768; f = np.maximum(np.fft.rfftfreq(n, 1 / SR), 1); g = np.interp(np.log2(f), np.log2([p[0] for p in pts]), [p[1] for p in pts]); return np.fft.irfft(np.fft.rfft(x, n) * db(g), n)[:len(x)]


low = lambda x, hz: eq(x, (hz, 0), (hz * 2, -18), (hz * 4, -42))
high = lambda x, hz: eq(x, (hz / 4, -42), (hz / 2, -18), (hz, 0))


def clean(x, noise, much=14):
    """Takes the hiss of the old tapes away: every band is let down where it is no louder than in the stretch `noise`."""
    N, H = 1024, 256; w = np.hanning(N + 1)[:N]; pad = np.concatenate([np.zeros(N), x, np.zeros(N)]); fr = np.array([np.fft.rfft(w * pad[i:i + N]) for i in range(0, len(pad) - N, H)])
    nz = np.concatenate([noise, noise])[:max(len(noise), N * 2)]; fl = np.sqrt(np.mean([np.abs(np.fft.rfft(w * nz[i:i + N])) ** 2 for i in range(0, len(nz) - N + 1, H)], 0)) + 1e-9
    m = np.abs(fr); m = np.apply_along_axis(lambda a: np.convolve(a, np.ones(5) / 5, 'same'), 1, m); g = np.clip((m / fl - 1.6) / 2.2, 0, 1); g = np.maximum(g, db(-much) * (g < 1)); g[1:-1] = (g[:-2] + 2 * g[1:-1] + g[2:]) / 4
    out = np.zeros(len(pad)); 
    for k, i in enumerate(range(0, len(pad) - N, H)): out[i:i + N] += w * np.fft.irfft(fr[k] * g[k], N)
    return out[N:N + len(x)] / 1.5


def cut(pat, at=None, long=0.4, pre=0.006, rate=1.0, quiet=None, hit=True, fade=0.35, dies=None):
    """One grain, loudest moment 1. `at`: about where it is (whole file if None), the exact start is looked for; `quiet`: a stretch of the same
    tape with nothing on it, for the hiss. Faded over its last part, so it never stops short; `dies`: seconds in
    which it is let down to a third, for blows that should be short and hard."""
    x, name = whole(pat)
    if at is None: seg = x; st = 0
    else: st = int(max(0, at - 0.12) * SR); seg = x[st:st + int((long / rate + 0.35) * SR * max(1, rate))]
    if hit:
        n = 88; e = np.sqrt(np.convolve(seg ** 2, np.ones(n) / n, 'same')); pk = np.argmax(e[:int(0.45 * SR)]); i = pk
        while i > 0 and e[i] > e[pk] * 0.12: i -= 1
        i = max(0, i - int(pre * SR))
    else: i = int(0.12 * SR) if at is not None and at >= 0.12 else 0
    y = seg[i:i + int(long * rate * SR) + 2].copy(); used.setdefault(now, []).append([name, round((st + i) / SR, 3), round(len(y) / SR, 3)])
    if quiet is not None: y = clean(y, x[int(quiet[0] * SR):int(quiet[1] * SR)])
    if rate != 1: y = np.interp(np.arange(0, len(y) - 1, rate), np.arange(len(y)), y)
    if dies: pk = np.argmax(np.abs(y)); y *= np.exp(-np.maximum(0, np.arange(len(y)) - pk) / SR / dies)
    k = max(8, int(len(y) * fade)); y[-k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2; a = min(len(y), int(0.002 * SR)); y[:a] *= np.linspace(0, 1, a)
    return y / (np.abs(y).max() + 1e-9)


def level(x):
    """Loudness as the ear weighs it, of the loudest 60 ms."""
    y = eq(x, (40, -14), (100, -3), (300, -1), (1000, 0), (2000, 3), (8000, 4), (16000, 0)); n = int(0.06 * SR); return np.sqrt(np.max(np.convolve(y ** 2, np.ones(n) / n, 'same')) + 1e-12)


class Mix:
    def __init__(self, long): self.l = np.zeros(int(long * SR)); self.r = self.l.copy(); self.wet = self.l.copy()
    def put(self, t, x, d=0.0, pan=0.0, send=0.0):
        """Lays a grain down at `t` seconds, `d` decibels, `pan` -1 left to 1 right; `send`: decibels more or less into the room."""
        i = int(t * SR); x = x[:max(0, len(self.l) - i)] * db(d)
        self.l[i:i + len(x)] += x * np.sqrt((1 - pan) / 2) * 1.414; self.r[i:i + len(x)] += x * np.sqrt((1 + pan) / 2) * 1.414; self.wet[i:i + len(x)] += x * db(send); return self


def room(long, dark, first, seed):
    """An echo of a place: a few early returns off the walls, then a tail that gets darker."""
    r = np.random.default_rng(seed); n = int(long * 1.6 * SR); t = np.arange(n) / SR; o = []
    for _ in (0, 1):
        x = np.zeros(n); lo = low(r.standard_normal(n), dark); mid = low(r.standard_normal(n), dark * 3)
        x += lo * np.exp(-6.9 * t / long) + 0.5 * mid * np.exp(-6.9 * t / (long * 0.55)); x *= np.clip((t - first * 0.6) / 0.02, 0, 1); x *= 0.05
        for k in range(7): x[int((first * (1 + k * 0.62) + r.uniform(0, 0.006)) * SR)] += (0.72 ** k) * r.choice([-1, 1]) * 0.8
        o.append(high(x, 140) / np.sqrt(np.sum(x ** 2)))
    return o


ROOMS = {'court': room(0.95, 2600, 0.017, 1), 'floor': room(0.45, 1900, 0.009, 2), 'open': room(0.35, 1500, 0.026, 3)}


def out(name, m, where, wet, loud, warm, tone=()):
    """Room, colour of the whole, a little rounding of the peaks as a loud thing has in the ear, ends at nothing, and saved. `loud`: decibels
    as `level` weighs them, so that all variants of one sound are equally loud; that is what the game plays at volume 1."""
    N = len(m.l) + len(ROOMS[where][0]); f = lambda a, b: np.fft.irfft(np.fft.rfft(a, N) * np.fft.rfft(b, N), N)
    x = np.stack([np.concatenate([d, np.zeros(N - len(d))]) + f(m.wet, h) * db(wet) for d, h in zip((m.l, m.r), ROOMS[where])]); x = np.stack([eq(high(c, 32), *tone) if tone else high(c, 32) for c in x]); x /= np.abs(x).max(); x = np.tanh(x * warm) / np.tanh(warm)
    e = np.abs(x).max(0); last = np.nonzero(e > db(-52))[0][-1]; x = x[:, :last + 1]; k = min(len(x[0]) // 3, int(0.08 * SR)); x[:, -k:] *= np.linspace(1, 0, k) ** 2; x *= min(db(loud) / level(x.mean(0)), 0.97 / np.abs(x).max())
    os.makedirs(OUT, exist_ok=True)
    with wave.open(os.path.join(OUT, name + '.wav'), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x.T, -1, 1) * 32767).astype('<i2').tobytes())


def one(n):
    global now; now = n


u = lambda a, b: float(rng.uniform(a, b))
def deal(items, n):
    """n things out of a list, none twice before all were used."""
    o = []
    while len(o) < n: q = list(items); rng.shuffle(q); o += q
    return o[:n]


# ───────── What there is, by hand: times on the tapes, spoken numbers left out ─────────
BOOT = ['boots-leather-step-01.wav', 'boots-leather-step-02.wav', 'boots-leather-step-03.wav', 'boots-leather-step-04.wav', 'boots-leather-jump-03.wav', 'boots-leather-jump-01.wav']
GRIT = [f'Fantozzi-Stone{s}{i}.flac' for s in 'LR' for i in (1, 2, 3)]; SAND = [f'Fantozzi-Sand{s}{i}.flac' for s in 'LR' for i in (1, 2, 3)]
STONE = [('R10-50*.wav', t) for t in (0.86, 1.53, 2.2, 2.92, 3.6, 4.31, 5.05, 6.76, 7.54)]; TILE = [('R10-49*.wav', t) for t in (0.53, 1.12, 1.71, 2.3, 2.87, 3.5, 4.1)]
SCRAPE = [('R10-38*.wav', t) for t in (1.0, 1.65, 2.2, 2.87, 3.58, 4.14, 6.62, 7.1)]
MUD = [('mud-steps-01.wav', t) for t in (0.45, 0.93, 1.42, 1.96, 2.45, 3.02, 3.75)] + [('mud-steps-02.wav', 0.2), ('mud-steps-02.wav', 0.75), ('mud-steps-04.wav', 0.2), ('mud-steps-04.wav', 0.88), ('mud-steps-05.wav', 0.18), ('mud-steps-05.wav', 0.78), ('soil-steps-01.wav', 0.17), ('soil-steps-01.wav', 0.8)]
DIRT = [('R19-19*.wav', t) for t in (0.85, 1.52, 2.62, 3.56, 4.9, 5.9, 7.0)]
WOOD = [('R10-09*.wav', t) for t in (0.35, 1.23, 2.02, 2.75, 3.73, 4.49, 5.92, 6.6, 7.33)] + [('R30-17*.wav', t) for t in (3.31, 4.41, 5.35, 6.51, 7.58)]
RUSTLE = [('R19-04*.wav', t) for t in (1.2, 2.1, 3.6, 4.4, 5.8, 7.5, 8.6, 9.5, 10.2, 11.0, 13.0, 15.0, 17.0, 19.0, 21.0, 23.0)]
LEATHER = [('sheath-squeeze-01.wav', None), ('sheath-squeeze-02.wav', None), ('sheath-squeeze-03.wav', None), ('sheath-squeeze-05.wav', None)] + [('sheath-squeeze-07.wav', t) for t in (0.3, 0.9)]; BUCKLE = ['belt-buckle-01.wav', 'belt-buckle-04.wav', 'belt-buckle-05.wav', 'handcuffs-metal-lock-01.wav']
WHOOSH = [('R26-27*.wav', t) for t in (2.87, 5.51, 8.15, 13.94, 16.34)] + [('R26-29*.wav', t) for t in (5.53, 8.79, 10.59, 12.46, 16.84, 18.77)]; LARGE = [('R26-31*.wav', t) for t in (3.95, 5.9, 7.85, 9.93, 11.85, 13.79, 15.6)]; WHIP = [('*Whip whoosh*.wav', t) for t in (3.17, 5.43, 7.6, 9.73)]
SLICE = [('R26-30*.wav', t) for t in (3.9, 5.57, 7.58, 9.63, 11.94, 14.26, 16.49, 21.02, 23.18)]
CLASH = [('R27-02*.wav', t) for t in (0.76, 5.98, 7.73, 9.61, 13.39, 16.14, 17.69, 19.18, 24.01, 26.93, 29.06)]; RING = [('R26-32*.wav', t) for t in (0.81, 3.42, 6.21, 15.3, 17.64, 19.86, 22.41, 25.34, 28.04, 30.96)]; GREAT = [('R26-33*.wav', t) for t in (0.73, 5.05, 14.24, 18.56, 23.4, 27.46, 31.93, 41.46, 46.55)]; LONG = [('sword-knife-clash-%02d.wav' % i, None) for i in (4, 5, 6, 7, 10, 11)]
BOARD = [('R19-45*.wav', t) for t in (6.71, 8.15, 9.28, 10.57, 11.68, 17.66, 18.81, 20.13, 21.2, 22.26, 23.42, 27.99)]; PLANK = [f'impactwood{i:02d}.mp3.flac' for i in (1, 4, 5, 9, 10, 14, 23, 24)]
THUMP = [f'hit{i:02d}.mp3.flac' for i in (2, 5, 7, 8, 19, 20, 21, 22, 24, 27, 28, 29, 33, 34, 35, 36)]; SLAP = [f'wet_towel_on_body-{i:02d}.flac' for i in (4, 5, 6, 26, 34, 39)]; CLOTHHIT = [f'wet_towel_on_floor-{i:02d}.flac' for i in range(1, 13)]; CARD = [f'impact.{i}.ogg' for i in (1, 2, 3, 6, 7, 8)]
WHACK = [('R24-08*.wav', t) for t in (5.95, 7.1, 8.5, 10.0, 13.0, 14.8, 16.0, 17.2, 18.6, 19.9, 21.6, 23.1, 24.5, 26.6)]; BAG = [('R28-56*.wav', t) for t in (6.42, 7.73, 8.78, 9.3, 10.63)]; FALL = [('R09-75*.wav', None)]
Q = {'R10-50*.wav': (6.3, 6.6), 'R10-49*.wav': (0.36, 0.5), 'R10-38*.wav': (5.2, 5.5), 'R19-19*.wav': (6.45, 6.7), 'R10-09*.wav': (3.35, 3.6), 'R30-17*.wav': (2.65, 2.95), 'R19-04*.wav': (13.6, 13.9), 'R24-08*.wav': (3.0, 4.4), 'R28-56*.wav': (5.5, 6.2), 'R19-45*.wav': (7.9, 8.1),
     'R26-27*.wav': (4.0, 5.0), 'R26-29*.wav': (7.9, 8.6), 'R26-31*.wav': (5.0, 5.7), 'R26-30*.wav': (6.6, 7.4), 'R26-32*.wav': (4.3, 5.3), 'R26-33*.wav': (3.0, 3.4), 'R27-02*.wav': (5.3, 5.9), '*Whip whoosh*.wav': (4.7, 5.3)}
g = lambda src, **k: cut(src[0], src[1], quiet=Q.get(src[0]) if src[1] is not None else None, **k) if isinstance(src, tuple) else cut(src, **k)


def step(name, ground, gait, v):
    """One step: the heel comes down, the sole follows, the foot rolls off with a rub; cloth moves with it."""
    one(name); run, load = gait == 'run', gait == 'laden'; m = Mix(0.75); r = lambda: u(0.94, 1.07) * (0.9 if load else 1.03 if run else 1); sole = u(0.036, 0.052) if run else u(0.105, 0.135) if load else u(0.078, 0.1); off = sole + (u(0.07, 0.1) if run else u(0.11, 0.16)); side = 0.1 if v % 2 else -0.1
    B, C = D['boot'], D['cloth']
    heel = eq(g(B[v], long=0.28, rate=r()), (60, 3), (150, 2), (600, 0), (2500, 6), (9000, 9)); toe = eq(g(B[v + 9], long=0.22, rate=r() * 1.12), (60, -6), (200, -2), (1000, 2), (4000, 8), (9000, 10))
    m.put(0.02, heel, (-1 if load else -2) if ground != 'mud' else -5, side); m.put(0.02 + sole, toe, (-7 if run else -9) if ground != 'mud' else -13, side)
    if ground == 'stone':
        a, b = D['grit'][v], D['grit'][v + 8]
        m.put(0.02, eq(g(a, long=0.13, rate=r(), fade=0.7), (200, -10), (700, 0), (5000, 2), (12000, 4)), -5 if run else -8, side); m.put(0.022 + sole, eq(g(b, long=0.24, rate=r(), fade=0.6), (200, -12), (700, -1), (5000, 3), (12000, 5)), -7 if run else -9, side, 2)
        m.put(0.012, eq(g(D['stone'][v], long=0.34, rate=r()), (80, 0), (400, 1), (4000, 5), (9000, 0)), -4, side, 3); m.put(off, high(g(D['scrape'][v], long=0.17, rate=u(0.95, 1.15), hit=False, fade=0.6), 900), -20 if run else -18 if load else -21, side)
    elif ground == 'mud':
        m.put(0.02, eq(g(D['mud'][v], long=0.34, rate=r() * 0.96, fade=0.5), (90, 2), (400, 2), (3000, 0), (9000, -3)), -1, side); m.put(0.03 + sole, eq(g(D['mud'][v + 8], long=0.26, rate=r() * 1.06, fade=0.6), (150, -6), (600, 1), (4000, 1), (10000, 0)), -7, side)
        m.put(off, eq(g(D['dirt'][v], long=0.26, rate=r(), hit=False, fade=0.6), (150, -8), (700, 0), (6000, 2)), -11 if load else -14, side)
    else:
        m.put(0.014, eq(g(D['wood'][v], long=0.26 if run else 0.42, rate=r(), dies=0.13), (70, 2), (250, 2), (2000, 6), (6000, 6)), 0, side, 3); m.put(0.016 + sole, eq(g(D['wood'][v + 9], long=0.26, rate=r() * 1.15), (100, -4), (400, 0), (3000, 6)), -8, side)
        m.put(0.018, high(g(D['knock'][v], long=0.12, rate=r() * 0.8, fade=0.7), 700), -17 if not load else -14, side); m.put(0.02 + sole, high(g(D['grit'][v], long=0.13, rate=r() * 0.9, fade=0.7), 1200), -17, side)
        if load and v % 3 == 0: m.put(0.06, low(g('floor-creak-01.wav', long=0.3, rate=u(0.6, 0.75)), 3500), -17)
    m.put(0 if run else 0.05, eq(shaped(g(C[v], long=0.3, rate=u(0.95, 1.1), hit=False)), (200, -14), (800, 0), (5000, 4)), -17 if run else -21, -side)
    if load: m.put(0.03 + sole, shaped(high(g(D['leather'][v], long=0.3, rate=0.85, hit=False), 500)), -19, -side); (v % 2 == 0) and m.put(0.05 + sole, g(D['buckle'][v], long=0.16, rate=0.8), -23, -side)
    out(name, m, {'stone': 'court', 'mud': 'open', 'wood': 'floor'}[ground], {'stone': -13, 'mud': -20, 'wood': -14}[ground], {'walk': -26, 'run': -21, 'laden': -23}[gait], 1.9 if run or load else 1.5,
        {'stone': ((50, 0), (120, -2), (1500, 0), (5000, 3), (12000, 4)), 'mud': ((60, -2), (150, -4), (800, 0), (10000, 0)), 'wood': ((60, -4), (150, -2), (400, -1), (1500, 4), (4000, 9), (12000, 10))}[ground])


def shaped(x): return x * np.sin(np.linspace(0, np.pi, len(x))) ** 1.5 / (np.abs(x).max() + 1e-9)


D = dict(boot=deal(BOOT, 20), grit=deal(GRIT, 18), stone=deal(STONE, 9), scrape=deal(SCRAPE, 9), mud=deal(MUD, 18), dirt=deal(DIRT, 9), wood=deal(WOOD, 18), knock=deal(['wood%d.aif' % i for i in (1, 2, 16, 13, 17, 3)], 9), cloth=deal(RUSTLE, 16), leather=deal(LEATHER, 9), buckle=deal(BUCKLE, 9))


def swing(name, v, heavy):
    """Air parted by a blade: the real whoosh, a body of slower air under it, cloth of the arm. The loudest moment lies where the blow lands."""
    one(name); m = Mix(1.1); a = (LARGE if heavy else WHOOSH)[v]; b = (LARGE if heavy else WHOOSH)[-1 - v]; top = 0.2 if heavy else 0.13
    def air(src, long, rate): x = g(src, long=long, rate=rate, hit=False, fade=0.4); n = 441; e = np.convolve(x ** 2, np.ones(n) / n, 'same'); return x, np.argmax(e) / SR
    for src, d, rate, col in ((a, 0, u(0.96, 1.05) * (0.82 if heavy else 1), ((80, 0), (400, 0), (3000, 4), (10000, 7))), (WHIP[v % 4], -3 if heavy else -8, 0.72 if heavy else 1.0, ((60, 2), (300, 1), (1500, -4), (6000, -8))), (b, -9, 1.2 if not heavy else 1.05, ((200, -18), (1200, -4), (4000, 3), (12000, 7)))):
        x, pk = air(src, 0.62 if heavy else 0.46, rate); t = top - pk; x = x[int(max(0, -t) * SR):]; k = min(len(x), 600); x[:k] *= np.linspace(0, 1, k); m.put(max(0, t), eq(x, *col), d, 0.12 * (-1) ** v)
    m.put(0.0, shaped(eq(g(RUSTLE[v + 3], long=0.38, hit=False), (200, -10), (800, 0), (5000, 4))), -12 if heavy else -16)
    if heavy: m.put(0.02, shaped(high(g(LEATHER[v % 6], long=0.35, rate=0.8, hit=False), 500)), -15); m.put(0.05, eq(g(BOOT[v], long=0.3, rate=0.85), (60, 2), (2000, 3), (8000, 6)), -11)
    out(name, m, 'court', -15, -14 if heavy else -19, 1.5, ((60, 3), (300, 2), (1200, 0), (5000, 0 if heavy else -4), (12000, -1 if heavy else -5)))


def hit(name, v, heavy):
    """A blade goes into a clothed, stuffed body: a crack at the front, a body that gives, a deep push, cloth torn along, bits falling after it. Nothing wet."""
    one(name); m = Mix(1.2); k = 0.15 if heavy else 0.085; r = lambda: u(0.95, 1.06) * (0.86 if heavy else 1)
    m.put(0.004, high(g(D2['whack'][v], long=0.12, rate=r() * 1.1, fade=0.6), 500), -6); m.put(0.004, eq(g(D2['card'][v], long=0.2, rate=r(), dies=0.04), (200, -4), (1500, 2), (6000, 8), (12000, 8)), -4)
    m.put(0.005, eq(g(D2['bodyhit'][v], long=0.3, rate=r(), dies=k * 0.8), (100, 3), (400, 2), (3000, 2)), -2); m.put(0.008, low(g(D2['thump'][v], long=0.45, rate=r() * 0.92, dies=k), 420), -3 if heavy else -6)
    m.put(0.0, eq(g(SLICE[v], long=0.34 if not heavy else 0.46, rate=1.05 if not heavy else 0.88, fade=0.6, dies=k), (300, -12), (1500, 0), (6000, 5), (12000, 6)), -8); m.put(0.05, shaped(high(g(RUSTLE[v + 5], long=0.36, rate=0.95, hit=False), 500)), -15)
    m.put(0.002, high(g(CLASH[v], long=0.16, rate=0.92, fade=0.7), 1800), -17)
    if heavy: m.put(0.012, eq(g(PLANK[v], long=0.6, rate=0.85, dies=0.13), (60, 3), (300, 0), (3000, 3), (9000, 4)), -4); m.put(0.03, low(g(BAG[v], long=0.7, rate=0.8, dies=0.22), 1500), -6); m.put(0.13, high(g(D2['debris'][v], long=0.55, hit=False, rate=0.9), 700), -16, 0.3)
    else: m.put(0.12, high(g(D2['debris'][v], long=0.3, hit=False), 900), -23, 0.25)
    out(name, m, 'court', -14, -6.5 if heavy else -10, 1.5 if heavy else 1.35, ((50, -3), (110, -5), (300, 0), (2000, 3), (6000, 6), (12000, 6)))


def block(name, v):
    """A blow on the lid: iron on wood, the boards boom, the straps take it, the rim rings a little."""
    one(name); m = Mix(1.1); r = lambda: u(0.94, 1.05)
    m.put(0.004, eq(g(BOARD[v], long=0.5, rate=r(), dies=0.11), (80, 2), (400, 1), (3000, 6), (7000, 8)), 0); m.put(0.004, eq(g(PLANK[v + 1], long=0.5, rate=r() * 0.9, dies=0.12), (80, 2), (500, 0), (4000, 2)), -5); m.put(0.004, low(g(THUMP[v + 4], long=0.35, rate=0.95, dies=0.1), 350), -6)
    m.put(0.003, high(g(RING[v], long=0.5, rate=r() * 0.94, fade=0.7, dies=0.16), 900), -11, 0.15); m.put(0.004, high(g(CLASH[v + 3], long=0.12, fade=0.7), 2500), -12); m.put(0.06, shaped(high(g(LEATHER[v], long=0.34, rate=0.85, hit=False), 400)), -17); m.put(0.07, high(g(BUCKLE[v % 4], long=0.18, rate=0.85), 1500), -23, -0.3)
    out(name, m, 'court', -13, -9.5, 1.4, ((50, -4), (110, -5), (300, 0), (2000, 2), (6000, 5), (12000, 5)))


def parry(name, v):
    """Turned aside: two blades meet hard, one long clear ring, and the weight behind it knocked away."""
    one(name); m = Mix(2.2)
    m.put(0.004, eq(g(CLASH[v * 2], long=0.4, rate=u(0.95, 1.0), dies=0.1), (300, 0), (3000, 0), (9000, -3)), 0); m.put(0.004, eq(g(GREAT[[3, 7, 4][v]], long=1.7, rate=u(0.95, 1.02), fade=0.8), (100, 0), (600, 2), (6000, 0)), -2, -0.15); m.put(0.006, eq(g(LONG[v], long=1.9, rate=0.8, fade=0.8), (400, 0), (4000, -2), (9000, -8)), -10, 0.25)
    m.put(0.004, low(g(THUMP[v + 8], long=0.4, rate=0.9, dies=0.09), 300), -5); m.put(0.004, eq(g(BOARD[v + 5], long=0.3, dies=0.06), (100, 0), (800, 2), (4000, 2)), -9); m.put(0.1, high(g(SLICE[v + 5], long=0.4, rate=1.1, hit=False), 1500), -20, 0.4)
    out(name, m, 'court', -11, -7.5, 1.3)


def roll(name, v):
    """Down and round: hand and shoulder, the back, both feet; cloth and leather all the way. The feet land where the roll ends."""
    one(name); m = Mix(1.2); s = [0.0, u(0.13, 0.17), u(0.27, 0.31), u(0.5, 0.54), u(0.56, 0.61)]
    m.put(0, shaped(eq(g(RUSTLE[v * 2], long=0.62, rate=0.95, hit=False), (150, -8), (700, 0), (5000, 5), (9000, 5))), -6, -0.15); m.put(0.1, shaped(eq(g(('R19-04*.wav', 13 + 3 * v), long=0.55, rate=1.08, hit=False), (150, -8), (700, 0), (5000, 5))), -8, 0.2)
    m.put(s[1], eq(g(BAG[v], long=0.4, rate=1.1, dies=0.12), (60, 2), (400, 1), (2500, 6)), -5); m.put(s[2], eq(g(THUMP[v + 5], long=0.35, rate=1.05, dies=0.08), (80, 1), (500, 0), (3000, 4)), -8); m.put(s[2], high(g(SCRAPE[v], long=0.24, hit=False, fade=0.6), 700), -14)
    m.put(s[3], eq(g(BOOT[v], long=0.28), (60, 3), (600, 2), (5000, 9)), -4, -0.12); m.put(s[4], eq(g(BOOT[v + 2], long=0.26, rate=1.08), (60, 1), (600, 2), (5000, 9)), -6, 0.12); m.put(s[3], high(g(GRIT[v], long=0.24, fade=0.6), 500), -9, -0.12); m.put(s[4], high(g(GRIT[v + 3], long=0.22, fade=0.6), 500), -10, 0.12)
    m.put(0.12, shaped(high(g(LEATHER[v], long=0.5, rate=0.9, hit=False), 500)), -15); m.put(s[1] + 0.03, high(g(BUCKLE[v], long=0.2, rate=0.9), 1500), -22, 0.3); m.put(s[3] + 0.02, high(g(BUCKLE[v + 1], long=0.2, rate=0.8), 1500), -22, -0.3)
    out(name, m, 'court', -16, -19, 1.4, ((60, -4), (150, -4), (500, 0), (2000, 3), (6000, 7), (12000, 7)))


def hurt(name, v):
    """He is struck: dull and near, in the chest; leather and buckles jump, breath of cloth after it. No voice."""
    one(name); m = Mix(1.0); r = lambda: u(0.93, 1.02)
    m.put(0.004, low(g(THUMP[v + 10], long=0.45, rate=r(), dies=0.1), 500), 0); m.put(0.004, eq(g(SLAP[v], long=0.25, rate=r() * 0.9, dies=0.06), (150, 2), (900, 0), (4000, 1)), -3); m.put(0.004, eq(g(D2['whack'][v + 7], long=0.2, rate=r(), dies=0.05), (200, 0), (2000, 5), (7000, 6)), -5)
    m.put(0.02, high(g(BUCKLE[v % 4], long=0.2, rate=0.9), 1200), -14, 0.25); m.put(0.05, high(g(BUCKLE[(v + 1) % 4], long=0.2, rate=0.75), 1200), -18, -0.25); m.put(0.03, shaped(eq(g(RUSTLE[v + 9], long=0.42, hit=False), (150, -8), (700, 0), (5000, 5))), -9); m.put(0.2, eq(g(BOOT[v], long=0.25), (60, 1), (5000, 8)), -13, -0.15); m.put(0.2, high(g(GRIT[v], long=0.2, fade=0.6), 600), -15, -0.15)
    out(name, m, 'court', -17, -11, 1.4, ((50, -5), (110, -7), (300, -1), (1500, 4), (5000, 9), (12000, 9)))


def falls(name, v):
    """A foe goes down: knees, then the whole weight, an arm after it, its iron on the stone, dust and cloth settling."""
    one(name); m = Mix(2.4); a, b, c = u(0.0, 0.02), u(0.34, 0.42), u(0.56, 0.66)
    m.put(a, eq(g(BAG[v], long=0.4, rate=1.12, dies=0.12), (70, 1), (500, 1), (3000, 6)), -7); m.put(0, shaped(eq(g(RUSTLE[v + 1], long=0.75, rate=0.85, hit=False), (150, -6), (700, 0), (5000, 4))), -10)
    m.put(b, eq(g(BAG[v + 1], long=0.9, rate=0.82, dies=0.24), (50, 4), (300, 2), (2500, 5)), 0); m.put(b, low(g(THUMP[v + 12], long=0.6, rate=0.8, dies=0.17), 260), -2); m.put(b + 0.005, eq(g(CLOTHHIT[v * 3], long=0.4, rate=0.85, dies=0.12), (100, 0), (800, 0), (5000, 5)), -5); m.put(b + 0.004, high(g(GRIT[v], long=0.26, rate=0.8, fade=0.6), 500), -9)
    m.put(c, eq(g(WHACK[v], long=0.25, rate=0.9), (100, 0), (3000, 5)), -11, 0.2)
    for k, (t, d) in enumerate(((b + 0.14, -9), (b + 0.31, -13), (b + 0.42, -17))): m.put(t + u(0, 0.03), eq(g(RING[(v * 3 + k) % 10], long=0.7, rate=u(0.72, 0.8), fade=0.7), (300, 0), (2500, 0), (8000, -3)), d, 0.35)
    m.put(b + 0.16, shaped(high(g(D2['debris'][v + 3], long=0.8, rate=0.85, hit=False), 500)), -16, -0.3); m.put(b + 0.35, shaped(eq(g(RUSTLE[v + 11], long=0.6, rate=0.8, hit=False), (200, -8), (900, 0), (5000, 3))), -17)
    out(name, m, 'court', -12, -10, 1.35, ((50, -2), (110, -4), (300, 0), (1500, 5), (5000, 10), (12000, 10)))


D2 = dict(whack=deal(WHACK, 14), card=deal(CARD, 8), bodyhit=deal(CLOTHHIT + SLAP[:3], 9), thump=deal(THUMP, 9), debris=[('*Falling rock*.wav', t) for t in (0.6, 2.0, 3.5, 5.0, 6.5, 8.0, 9.5, 11.0, 12.5)])

if __name__ == '__main__':
    for ground in ('stone', 'mud', 'wood'):
        for gait in ('walk', 'run', 'laden'):
            for v in range(8): step(f'step-{ground}-{gait}{v + 1}', ground, gait, v)
            for k in ('boot', 'grit', 'cloth', 'mud', 'wood'): D[k] = D[k][3:] + D[k][:3]
    for v in range(6): swing(f'swing{v + 1}', v, False)
    for v in range(4): swing(f'swing-heavy{v + 1}', v, True); hit(f'hit-heavy{v + 1}', v, True); block(f'block{v + 1}', v); roll(f'roll{v + 1}', v) if v < 3 else None; hurt(f'hurt{v + 1}', v)
    for v in range(6): hit(f'hit{v + 1}', v, False)
    for v in range(3): parry(f'parry{v + 1}', v); falls(f'falls{v + 1}', v)
    json.dump(used, open(os.path.join(OUT, 'grains.json'), 'w'), indent=0, ensure_ascii=False); print(len(used), 'sounds')
