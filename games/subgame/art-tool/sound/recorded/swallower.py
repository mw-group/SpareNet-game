"""The whole fight of one foe, the swallower of weights, out of real recordings: feet, every drawing back, every blow, being hit, what falls out
of it, its drifting when it is empty, its last breath and its fall. All else about it stands in foes.py; only this one is really made so far.

    python3 swallower.py [out folder]      without a folder: into listen/new, then the stretch of the fight for the page; grains go to swallower.json there
    python3 swallower.py scene             only that stretch: listen/swallower-*.wav and listen/swallower.json

Every drawing back is loudest at its end and stops short of the blow, as long before it as the game's own numbers say (WAIT); so the ear can
roll away by it. It is heavy as long as it is full: from the third part on the iron inside is gone and only cloth is left."""
import json, os, sys, zlib
import numpy as np
import mix, ground as g, foes
from mix import Mix, cut, eq, high, low, out, SR

P = {k: v[1] for k, v in foes.POOL.items()}
# Weights as they knock against each other inside: everything hard and high is kept back by the belly round it.
IN = ((60, 0), (300, 3), (900, 2), (1800, -8), (5000, -26)); DARK = ((60, 2), (400, 0), (2000, -6), (8000, -16)); AIRY = ((80, -6), (300, 0), (2500, 3), (9000, 3)); BODY = ((50, 3), (250, 2), (1500, 0), (6000, 2))
# Seconds from the beginning of each drawing back to the blow: ear.ts, how long before the blow each one begins.
WAIT = {'belly-windup': 1.26, 'stamp-windup': 0.61, 'spew-windup': 1.27, 'gulp-windup': 1.09, 'heave': 0.8, 'swoop-windup': 0.64, 'drop-windup': 1.36, 'slap-windup': 0.34, 'slap-last': 0.69, 'billow-windup': 0.69}
# Colour of the whole, so that a phone hears it too.
TONE = ((45, -3), (110, -2), (300, 0), (900, 4), (2500, 7), (8000, 7)); GROUND = ((45, -9), (100, -7), (250, -1), (700, 5), (1500, 11), (3500, 14), (9000, 12))


class One(Mix):
    """One sound: things are laid down by pool, decibels, speed, colour."""
    def __init__(self, name, long): super().__init__(long); self.name = name; self.rng = np.random.default_rng(zlib.crc32(name.encode())); self.bag = {}; mix.one(name)
    def u(self, a, b): return float(self.rng.uniform(a, b))
    def src(self, pool):
        q = self.bag.setdefault(pool, [])
        if not q: q += list(self.rng.permutation(len(P[pool])))
        s = P[pool][q.pop()]; return s if isinstance(s, tuple) else (s, None)
    def blow(self, t, pool, d, rate=1.0, long=0.5, col=BODY, dies=0.15, pan=0.0, far=0.0):
        pat, at = self.src(pool); self.put(t, eq(cut(pat, at, long=long, rate=rate * self.u(0.96, 1.04), quiet=g.QUIET.get(pat) if at is not None else None, dies=dies), *col), d, pan, far); return self
    def rub(self, a, b, pool, d, rate=1.0, col=AIRY, peak=1.0, pan=0.0, power=2.0):
        """Something that lasts from a to b and is loudest at `peak` of the way; as many pieces of tape as it takes, one fading into the next."""
        n = int((b - a) * SR); x = np.zeros(n + SR); i = 0
        while i < n:
            pat, at = self.src(pool); y = cut(pat, at, long=min(1.6, (n - i) / SR + 0.3), rate=rate * self.u(0.96, 1.04), quiet=g.QUIET.get(pat) if at is not None else None, hit=False, fade=0.3)
            e = np.sqrt(np.convolve(y ** 2, np.ones(882) / 882, 'same')); y = y / (e + 0.08 * e.max()); k = min(len(y) // 3, 4410); y[:k] *= np.sin(np.linspace(0, np.pi / 2, k)); q = min(len(y), len(x) - i); x[i:i + q] += y[:q]; i += max(2205, int(len(y) * 0.66))
        x = x[:n]; p = max(1, int(n * peak)); w = np.ones(n); w[:p] = np.linspace(0.01, 1, p) ** power; w[p:] = np.linspace(1, 0, n - p) ** 1.3 if n > p else 1; k = min(n - p + 1200, n) if peak < 1 else 900; w[-k:] *= np.cos(np.linspace(0, np.pi / 2, k)) if peak >= 1 else 1
        x = eq(x * w, *col); self.put(a, x / (np.abs(x).max() + 1e-9), d, pan); return self
    def weights(self, t, over, n, d, rate=0.75, col=BODY, fall=9, ring=0.3):
        """Weights come down on stone one after another, each a little softer than the last, and roll out."""
        for i in range(n):
            f = i / max(1, n - 1); at = t + over * f ** 1.25 + self.u(0, 0.03); pan = self.u(-0.55, 0.55); q = self.rng.integers(3)
            self.blow(at, ('clang', 'great', 'plate')[q], d - fall * f + self.u(-2, 1), rate * self.u(0.8, 1.25), 0.8, col, ring * self.u(0.6, 1.3), pan, 2); self.blow(at, 'tile', d - 2 - fall * f, rate * 0.95, 0.3, BODY, 0.07, pan)
        return self
    def inside(self, a, b, n, d, rate=0.6):
        """The same ones while it still has them in it."""
        for t in np.sort(self.rng.uniform(a, b, n)): self.blow(float(t), ('plate', 'clang')[int(self.rng.integers(2))], d + self.u(-4, 0), rate * self.u(0.85, 1.2), 0.3, IN, 0.08, self.u(-0.2, 0.2), -6)
        return self
    def grows(self, w):
        """The whole of it rises evenly until `w`, whatever the tapes do."""
        k = np.ones(len(self.l)); n = int(w * SR); k[:n] = 10 ** (np.linspace(-14, 0, n) / 20)
        for c in (self.l, self.r, self.wet): c *= k
        return self
    def end(self, loud, wet=-13, warm=1.5, tone=TONE): out(self.name, self, 'court', wet, loud, warm, tone)


def all_():
    for v in range(4):   # a foot: bag of sand on stone, the slab under it answers, then what is inside follows
        One(f'sw-step{v + 1}', 1.3).blow(0.02, 'bag', 0, 0.62, 0.7, BODY, 0.16).blow(0.02, 'rock', -7, 0.6, 0.5, DARK, 0.1).blow(0.022, 'tile', -5, 0.6, 0.4, BODY, 0.08).blow(0.02, 'thump', -2, 0.55, 0.6, ((50, 2), (160, 0), (400, -20)), 0.16).rub(0.0, 0.3, 'canvas', -14, 0.7, AIRY, 0.4).inside(0.12, 0.42, 3, -13).rub(0.1, 0.5, 'scrape', -21, 0.6, DARK, 0.3).end(-18.5, tone=GROUND)
    # Draws itself up to its whole height: skin of leather stretches, all the weights slide back; at the top nothing moves for a moment.
    w = WAIT['belly-windup']; One('sw-belly-windup', w + 0.3).rub(0, w - 0.06, 'leather', -2, 0.5, BODY).rub(0.1, w - 0.1, 'canvas', -3, 0.6).rub(0.2, w - 0.04, 'chain', -12, 0.6, IN).rub(0.4, w - 0.02, 'large', -7, 0.7, AIRY).inside(0.15, w - 0.35, 6, -8).grows(w).end(-15.5, -16)
    for v in range(3):   # the belly on the stones: everything there is, and the weights in it arrive a little later
        m = One(f'sw-slam{v + 1}', 2.2); m.blow(0.004, 'bag', 0, 0.5, 1.2, BODY, 0.3).blow(0.004, 'thump', 0, 0.5, 0.9, ((40, 4), (150, 2), (400, -18)), 0.3).blow(0.006, 'rock', -4, 0.55, 1.1, BODY, 0.2).blow(0.004, 'towel', -4, 0.7, 0.4, BODY, 0.1).blow(0.004, 'tile', -5, 0.55, 0.4, BODY, 0.08).blow(0.05, 'great', -11, 0.5, 1.2, DARK, 0.35)
        m.inside(0.05, 0.3, 5, -4).rub(0.1, 1.1, 'debris', -13, 0.8, AIRY, 0.15).end(-7.5, -10, 1.8, GROUND)
    for v in range(3):   # an arm like a beam wrapped in cloth; loudest where it passes, 0.33 s in
        One(f'sw-swipe{v + 1}', 1.0).rub(0, 0.52, 'large', 0, 0.62, ((60, 4), (400, 2), (2500, 2), (9000, 0)), 0.62).rub(0, 0.55, 'whip', -5, 0.55, ((60, 4), (300, 2), (1500, -3), (6000, -8)), 0.6).rub(0.05, 0.6, 'cloth', -6, 0.75, AIRY, 0.5).rub(0, 0.3, 'leather', -9, 0.6, BODY, 0.7).inside(0.3, 0.5, 2, -12).end(-12.5, -15)
    w = WAIT['stamp-windup']; One('sw-stamp-windup', w + 0.3).rub(0, w - 0.05, 'leather', -1, 0.6, BODY).rub(0.05, w - 0.03, 'canvas', -2, 0.7).rub(0, 0.3, 'scrape', -10, 0.6, DARK, 0.4).inside(0.1, 0.45, 3, -7).grows(w).end(-15.5, -16)
    # The belly swells and the head goes back: the weights climb, faster and faster, up a tube.
    w = WAIT['spew-windup']; m = One('sw-spew-windup', w + 0.3).rub(0, w - 0.03, 'canvas', -4, 0.55).rub(0.1, w - 0.05, 'leather', -4, 0.45, BODY).rub(0.2, w - 0.02, 'drag', -8, 0.7, DARK).rub(0.5, w, 'chain', -7, 0.9, ((60, 0), (600, 2), (2500, -2), (8000, -12)))
    for i in range(9): m.blow(0.15 + (w - 0.25) * (i / 8) ** 0.62, 'plate', -15 + i, 0.55 + 0.05 * i, 0.25, IN, 0.06)
    m.end(-15, -14)
    for v in range(3): One(f'sw-spill{v + 1}', 3.0).blow(0.004, 'bag', -6, 0.8, 0.5, BODY, 0.12).rub(0, 0.4, 'canvas', -10, 0.9, AIRY, 0.2).weights(0.01, 1.15, 9, 0, 0.62).rub(0.2, 1.5, 'debris', -20, 0.9, AIRY, 0.2).end(-11.5, -9)
    w = WAIT['gulp-windup']; One('sw-gulp-windup', w + 0.3).rub(0, w - 0.02, 'large', -3, 0.6, AIRY, 1, 0, 2.2).rub(0, w - 0.05, 'cloth', -3, 0.7).rub(0.1, w - 0.08, 'leather', -5, 0.45, BODY).inside(0.2, 0.8, 3, -12).grows(w).end(-15, -13)
    # Shut over him: he hears it from inside, everything high is gone.
    One('sw-gulp', 1.6).blow(0.004, 'towel', 0, 0.6, 0.5, DARK, 0.16).blow(0.004, 'bag', -2, 0.6, 0.8, DARK, 0.2).blow(0.05, 'canvas', -4, 0.6, 0.6, BODY, 0.2).rub(0.1, 1.1, 'leather', -7, 0.45, DARK, 0.3).inside(0.15, 0.9, 5, -7).end(-11, -16, 1.5, ((45, -2), (300, 2), (900, 4), (2500, 0), (8000, -8)))
    w = WAIT['heave']; One('sw-heave', w + 0.4).rub(0, w, 'leather', -1, 0.42, BODY).rub(0, w, 'canvas', -2, 0.5).rub(0.1, w, 'groan', -9, 0.6, DARK).inside(0.05, 0.7, 8, -4).grows(w).end(-15, -13)
    # ── Empty: wind and cloth ──
    for v in range(2): w = WAIT['swoop-windup']; One(f'sw-swoop-windup{v + 1}', w + 0.4).rub(0, w - 0.02, 'cloth', 0, 0.75, AIRY, 1, 0, 1.9).rub(0, w, 'large', -3, 0.6, ((60, 2), (400, 2), (3000, 2), (9000, 0)), 1, 0, 2).blow(0.02, 'cloth', -13, 0.7, 0.4, AIRY, 0.12).grows(w).end(-15, -14)
    for v in range(3): One(f'sw-slap{v + 1}', 0.9).rub(0, 0.22, 'whip', -3, 0.9, AIRY, 0.5).blow(0.09, 'towel', -1, 0.95, 0.3, BODY, 0.06).blow(0.09, 'slap', -3, 0.8, 0.25, ((100, 2), (800, 0), (4000, 2)), 0.05).blow(0.092, 'cloth', -2, 0.95, 0.4, AIRY, 0.1).blow(0.09, 'thump', -4, 0.8, 0.4, ((50, 2), (300, 0), (900, -12)), 0.08).rub(0.12, 0.6, 'cloth', -12, 0.9, AIRY, 0.1).end(-11.5, -15)
    for v in range(3): w = WAIT['slap-windup']; One(f'sw-slap-windup{v + 1}', w + 0.3).rub(0, w - 0.01, 'cloth', 0, 0.9, AIRY, 1, 0, 1.9).rub(0, w, 'whip', -5, 0.6, AIRY).grows(w).end(-16, -15)
    w = WAIT['slap-last']; One('sw-slap-last', w + 0.3).rub(0, 0.34, 'cloth', -4, 0.85, AIRY, 0.6).rub(0.15, w - 0.01, 'cloth', 0, 0.7, AIRY, 1, 0, 2).rub(0.2, w, 'large', -4, 0.6, AIRY, 1, 0, 2).grows(w).end(-15, -14)
    w = WAIT['billow-windup']; One('sw-billow-windup', w + 0.3).rub(0, w - 0.02, 'large', 0, 0.5, ((60, 4), (400, 2), (3000, 2), (9000, 2)), 1, 0, 2).rub(0, w, 'canvas', -3, 0.7).rub(0.1, w, 'cloth', -3, 0.6).grows(w).end(-14.5, -13)
    One('sw-billow', 1.4).blow(0.09, 'cloth', 0, 0.6, 0.7, AIRY, 0.22).blow(0.09, 'canvas', -1, 0.6, 0.6, BODY, 0.16).rub(0, 0.6, 'large', -3, 0.55, ((60, 4), (400, 2), (3000, 1)), 0.25).blow(0.09, 'thump', -4, 0.6, 0.6, ((50, 3), (300, 0), (900, -14)), 0.16).rub(0.2, 1.2, 'cloth', -13, 0.8, AIRY, 0.1).end(-10.5, -12)
    # Three beats upward, then it hangs, then the air under it.
    w = WAIT['drop-windup']; m = One('sw-drop-windup', w + 0.3)
    for i, t in enumerate((0.0, 0.27, 0.54)): m.rub(t, t + 0.3, 'cloth', -7 + i, 0.72 + 0.06 * i, AIRY, 0.35).rub(t, t + 0.3, 'large', -10 + i, 0.6, AIRY, 0.4)
    m.rub(0.85, w, 'large', -1, 0.75, ((60, 0), (400, 2), (3000, 3), (9000, 2)), 1, 0, 2.4).rub(0.9, w, 'whip', -4, 0.7, AIRY).end(-14.5, -13)
    One('sw-land', 1.8).blow(0.004, 'bag', 0, 0.62, 0.9, BODY, 0.2).blow(0.004, 'canvas', -2, 0.65, 0.6, BODY, 0.14).blow(0.006, 'towel', -3, 0.75, 0.4, BODY, 0.1).blow(0.004, 'thump', -2, 0.55, 0.7, ((45, 3), (200, 0), (500, -18)), 0.2).blow(0.008, 'tile', -8, 0.7, 0.3, BODY, 0.07).rub(0.05, 1.1, 'cloth', -8, 0.7, AIRY, 0.15).rub(0.1, 0.9, 'debris', -18, 0.9, AIRY, 0.2).end(-9, -11, 1.8, GROUND)
    for v in range(3): One(f'sw-drift{v + 1}', 1.7).rub(0, 1.3, 'cloth', 0, 0.75, AIRY, 0.45).rub(0.2, 1.4, 'rustle', -6, 0.7, AIRY, 0.5).rub(0, 1.2, 'large', -12, 0.5, DARK, 0.5).end(-23, -14)
    # Breath without a voice: a big thing of hide and boards that settles.
    for v in range(2): One(f'sw-full{v + 1}', 2.2).rub(0, 1.6, 'groan', -6, 0.55, DARK, 0.4).rub(0.1, 1.7, 'leather', -2, 0.4, BODY, 0.5).rub(0, 1.5, 'canvas', -7, 0.5, AIRY, 0.6).inside(0.4, 1.4, 5, -6).end(-21, -13)
    for v in range(2): One(f'sw-empty{v + 1}', 2.0).rub(0, 1.5, 'cloth', 0, 0.6, AIRY, 0.4).rub(0.1, 1.6, 'groan', -9, 0.9, AIRY, 0.5).rub(0.3, 1.6, 'leather', -7, 0.6, AIRY, 0.5).end(-22, -13)
    # Under his blade: a full sack, then an empty one. The blade itself is his own sound; this lies beneath it.
    for v in range(3): One(f'sw-hurt-full{v + 1}', 0.9).blow(0.004, 'canvas', 0, 0.7, 0.4, BODY, 0.09).blow(0.004, 'thump', -3, 0.7, 0.4, DARK, 0.09).inside(0.03, 0.2, 3, -4, 0.7).end(-15, -15)
    for v in range(3): One(f'sw-hurt-empty{v + 1}', 0.8).blow(0.004, 'cloth', 0, 0.85, 0.4, AIRY, 0.1).blow(0.004, 'canvas', -4, 0.95, 0.3, BODY, 0.06).rub(0.03, 0.45, 'rustle', -10, 0.8, AIRY, 0.2).end(-16, -15)
    # It lets go: the last breath runs out of the cloth, the knees, the whole of it, and last of all a single weight that rolls and lies down.
    m = One('sw-dies', 6.4).rub(0, 1.5, 'cloth', -3, 0.6, AIRY, 0.25).rub(0, 1.6, 'large', -7, 0.45, AIRY, 0.2).rub(0.1, 1.7, 'leather', -7, 0.4, BODY, 0.4).rub(0.2, 1.7, 'groan', -11, 0.55, DARK, 0.5)
    m.blow(0.95, 'bag', -8, 0.7, 0.7, BODY, 0.14).blow(0.96, 'tile', -11, 0.7, 0.3).blow(1.75, 'bag', 0, 0.48, 1.4, BODY, 0.32).blow(1.75, 'thump', 0, 0.48, 1.0, ((40, 4), (150, 2), (400, -18)), 0.32).blow(1.755, 'rock', -5, 0.5, 1.2, BODY, 0.22).blow(1.75, 'towel', -5, 0.65, 0.5, BODY, 0.12).weights(1.85, 1.3, 7, -7, 0.7).rub(1.8, 3.6, 'debris', -17, 0.8, AIRY, 0.1).rub(2.0, 4.4, 'cloth', -13, 0.55, AIRY, 0.15)
    t = 3.7; gap = 0.34; d = -13.0   # the last one: rocks on its foot, quicker and quicker, softer and softer
    while gap > 0.035 and t < 5.6: m.blow(t, 'clang', d, 1.15, 0.6, BODY, 0.12, 0.35, 2); t += gap; gap *= 0.8; d -= 1.3
    m.end(-8.5, -9, 1.6, ((45, -7), (100, -6), (250, -1), (700, 3), (2000, 6), (8000, 5)))


# ───────── One stretch of the fight, by hand: every move once, each at the times the rules give it (content/foes.ts; hit, and what follows after how long) ─────────
# What he does himself is short here: the present sound with the loudness the game gives it, and the new one. `on-soft` is today's answer of a soft body under the blade.
HERO = {'step': ([('step-stone', .38)], 'step-stone-walk'), 'run': ([('step-stone', .38)], 'step-stone-run'), 'roll': ([('roll', .9)], 'roll'), 'swing': ([('swing', .79)], 'swing'), 'swing-heavy': ([('swing-heavy', .75)], 'swing-heavy'), 'hit': ([('hit', .6), ('on-soft', .6)], 'hit'), 'hit-heavy': ([('hit-heavy', .6), ('on-soft', .83)], 'hit-heavy'), 'hurt': ([('hurt', .85)], 'hurt'), 'block': ([('block', .78)], 'block'), 'parry': ([('parry', .67)], 'parry')}
# The same for the foe: today's sound, loudness, speed; the new one, or nothing where the game is silent today.
FOE = {'tread': ('gate-step', .84, 1, 'sw-step'), 'swipe': ('gate-swipe', .92, 1, 'sw-swipe'), 'belly-windup': ('belly-windup', .94, 1, 'sw-belly-windup'), 'slam': ('gate-slam', .74, 1, 'sw-slam'), 'stamp-windup': ('stamp-windup', .93, 1, 'sw-stamp-windup'), 'stamp': ('gate-slam', .6, 1.15, 'sw-slam'), 'spew-windup': ('spew-windup', .93, 1, 'sw-spew-windup'), 'spill': ('gate-spill', .87, 1, 'sw-spill'), 'spew': ('gate-spill', .72, 1, 'sw-spill'),
       'gulp-windup': ('gulp-windup', .93, 1, 'sw-gulp-windup'), 'gulp': ('', 0, 1, 'sw-gulp'), 'heave': ('laden-windup', .75, .75, 'sw-heave'), 'swoop-windup': ('swoop-windup', .89, 1, 'sw-swoop-windup'), 'swoop': ('slap', .9, .8, 'sw-slap'), 'slap-windup': ('slap-windup', .91, 1, 'sw-slap-windup'), 'slap': ('slap', .92, 1, 'sw-slap'), 'slap-last': ('slap-last', .93, 1, 'sw-slap-last'), 'slap3': ('slap', .95, .9, 'sw-slap'),
       'billow-windup': ('billow-windup', .93, 1, 'sw-billow-windup'), 'billow': ('slap', .92, .75, 'sw-billow'), 'drop-windup': ('drop-windup', .9, 1, 'sw-drop-windup'), 'land': ('gate-slam', .62, 1.1, 'sw-land'), 'drift': ('gate-drift', .48, 1, 'sw-drift'), 'full': ('gate-voice', .68, 1, 'sw-full'), 'empty': ('gate-voice', .68, 1.12, 'sw-empty'), 'hurt-full': ('', 0, 1, 'sw-hurt-full'), 'hurt-empty': ('', 0, 1, 'sw-hurt-empty'), 'dies': ('gate-dies', .76, 1, 'sw-dies')}
def moves():
    T = []; add = lambda t, *k: T.extend((round(t, 3), q) for q in k); full = True
    def cuts(*ts):   # his blows: the air, then the blade
        for t in ts: add(t, 'swing'); add(t + 0.11, 'hit', 'hurt-full' if full else 'hurt-empty')
    def heavy(t): add(t, 'swing-heavy'); add(t + 0.2, 'hit-heavy', 'hurt-full' if full else 'hurt-empty')
    add(0.4, 'tread'); add(1.4, 'tread'); add(2.4, 'tread'); [add(t, 'step') for t in (0.7, 1.28, 1.9, 2.5)]
    s = 2.7; add(s + 0.62, 'swipe'); add(s + 0.8, 'roll'); s += 1.25; add(s + 0.47, 'swipe'); add(s + 0.68, 'roll'); cuts(5.75, 6.3)
    s = 7.1; add(s + 0.06, 'belly-windup'); [add(t, 'run') for t in (7.5, 7.73, 7.96)]; add(s + 0.98, 'roll'); add(s + 1.32, 'slam'); heavy(9.3); add(9.52, 'spill'); add(10.6, 'tread')
    s = 10.9; add(s + 0.36, 'stamp-windup'); add(s + 0.97, 'stamp'); add(s + 1.0, 'hurt'); add(12.75, 'full'); [add(t, 'step') for t in (13.0, 13.6)]
    s = 13.7; add(s + 0.06, 'spew-windup'); [add(t, 'run') for t in (14.1, 14.33, 14.56, 14.79)]; add(s + 1.33, 'spew'); cuts(16.1, 16.65); add(16.78, 'spill')
    s = 17.3; add(s + 0.11, 'gulp-windup'); add(s + 1.2, 'gulp'); add(20.2, 'step'); add(20.65, 'step')
    s = 20.9; add(s, 'heave'); add(s + 0.8, 'spill'); add(s + 2.2, 'spill'); full = False; [add(t, 'step') for t in (22.2, 22.8, 23.4)]; add(24.6, 'drift')
    s = 25.3; add(s + 0.11, 'swoop-windup'); add(s + 0.7, 'roll'); add(s + 0.75, 'swoop'); [add(t, 'run') for t in (26.75, 26.98, 27.21)]
    s = 27.5; add(s + 0.11, 'slap-windup'); add(s + 0.45, 'slap'); add(s + 0.55, 'block'); s += 0.72; add(s + 0.06, 'slap-windup'); add(s + 0.4, 'slap'); add(s + 0.5, 'block'); s += 0.67; add(s + 0.06, 'slap-last'); add(s + 0.75, 'slap3'); add(s + 0.85, 'parry'); heavy(30.3); cuts(31.15)
    s = 31.9; add(s + 0.11, 'billow-windup'); add(s + 0.7, 'roll'); add(s + 0.8, 'billow'); add(33.9, 'empty'); [add(t, 'step') for t in (33.7, 34.3)]; add(35.0, 'drift')
    s = 35.4; add(s + 0.36, 'drop-windup'); add(s + 1.55, 'roll'); add(s + 1.72, 'land'); cuts(38.0, 38.55); heavy(39.3); add(39.5, 'dies'); return sorted(T)
# The piece goes on as the game does it: by how much is left of it, faded over 1.2 s, and away in 2.5 s when it falls.
SONG = [(0.0, 'boss1'), (16.78, 'boss2'), (20.9, 'boss3'), (39.5, '')]; LONG = 46.0
# The new files are far louder than today's, the new music is a little softer. Both sides are to be equally loud here, or the louder one would win unheard: what the game would play each at.
MUSIC = {'old': 0.42, 'new': 0.65}; FIGHT = {'old': 1.0, 'new': 0.42}


def scene():
    from listen import fam, SFX, L
    import subprocess, wave
    old = lambda n: (fam(SFX, n) or [f'{n}.mp3']); T = moves(); kept = {}; r = np.random.default_rng(5); bag = {}
    pcm = lambda p: kept.setdefault(p, np.frombuffer(subprocess.run([mix.FF, '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, '<f4').reshape(-1, 2).astype(float))
    def one(side, n):
        q = bag.setdefault((side, n), [])
        if not q: q += [str(f) for f in r.permutation(old(n) if side == 'old' else fam(os.path.join(L, 'new'), n) or [n + '.wav'])]
        return pcm(os.path.join(SFX if side == 'old' else os.path.join(L, 'new'), q.pop()))
    N = int(LONG * SR); X = {(s, k): np.zeros((N, 2)) for s in ('old', 'new') for k in ('fight', 'music')}
    def lay(side, t, y, v=1.0, rate=1.0):
        if rate != 1: i = np.arange(0, len(y) - 1, rate); y = np.stack([np.interp(i, np.arange(len(y)), y[:, c]) for c in (0, 1)], 1)
        s = int(t * SR); y = y[:N - s]; X[side, 'fight'][s:s + len(y)] += y * v * FIGHT[side]
    for t, k in T:
        if k in HERO:
            for n, v in HERO[k][0]: lay('old', t, one('old', n), v)
            lay('new', t, one('new', HERO[k][1]))
        else:
            n, v, rate, new = FOE[k]; n and lay('old', t, one('old', n), v, rate); lay('new', t, one('new', new))
    for side in ('old', 'new'):
        for i, (t, n) in enumerate(SONG[:-1]):
            y = pcm(os.path.join(L, 'music', f'old-{n}.mp3' if side == 'old' else n + '.wav')); t2 = SONG[i + 1][0]; fade = 2.5 if not SONG[i + 1][1] else 1.2; at = np.arange(N) / SR; g_ = np.clip((at - t) / 1.2, 0, 1) if t else np.minimum(1, at / 0.05); g_ = g_ * np.clip((t2 + fade - at) / fade, 0, 1)
            y = np.tile(y, (N // len(y) + 1, 1))[:N]; X[side, 'music'] += y * g_[:, None] * MUSIC[side]
    down = min(1, 0.97 / max(np.abs(X[s, 'fight'] + X[s, 'music']).max() for s in ('old', 'new')), 0.97 / max(np.abs(x).max() for x in X.values()))   # all four by the same
    for (s, k), x in X.items():
        with wave.open(os.path.join(L, f'swallower-{s}-{k}.wav'), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x * down, -1, 1) * 32767).astype('<i2').tobytes())
    names = [n for n in FOE]; rows = {k: dict(old=old(FOE[k][0]) if FOE[k][0] else [], new=fam(os.path.join(L, 'new'), FOE[k][3]) or [FOE[k][3] + '.wav'], v=FOE[k][1], rate=FOE[k][2]) for k in names}
    import shutil
    for q in rows.values():
        for f in q['old']: shutil.copyfile(os.path.join(SFX, f), os.path.join(L, 'old', f))
    json.dump(dict(rows=rows, scene=T, song=SONG, soft=FIGHT['new'], seconds=LONG, down=round(float(down), 3)), open(os.path.join(L, 'swallower.json'), 'w'), indent=1); print(len(T), 'moments, turned down by', round(float(down), 3))


if __name__ == '__main__':
    a = sys.argv[1:]; del sys.argv[1:]   # listen.py reads them too
    if a[:1] != ['scene']: mix.OUT = a[0] if a else os.path.join(mix.HERE, 'listen', 'new'); mix.used.clear(); all_(); json.dump(mix.used, open(os.path.join(mix.OUT, 'swallower.json'), 'w'), indent=0, ensure_ascii=False); print(len(mix.used), 'sounds')
    if not a or a[0] == 'scene': scene()
