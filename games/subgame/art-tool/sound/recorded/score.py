"""The music of the game as scores for band.py: the great fight with the one who swallowed the weights, in three states over the same bars, and the title.

    python3 score.py [boss1 boss2 boss3 title]      writes listen/music/<name>.wav and listen/music/music.json

A tune of its own: a fifth up, a semitone more, then home by steps, and at the end the semitone leans down from above. The three states share tempo,
bars and harmony, so that the game may cross from one to the other at any moment."""
import json, os, shutil, sys
import band
from band import Band
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'listen', 'music')
# ───────── The great fight: 32 bars ─────────
CHORDS = [(38, 45, 53, 57, 62), (31, 43, 50, 58, 62), (41, 45, 53, 57, 62), (34, 46, 53, 58, 62), (38, 45, 53, 57, 60), (39, 46, 55, 58, 63), (33, 45, 52, 57, 62), (33, 45, 52, 57, 61),
  (41, 48, 53, 57, 60), (34, 41, 50, 58, 62), (31, 43, 50, 58, 62), (36, 43, 52, 55, 60), (33, 45, 53, 60, 65), (34, 46, 53, 58, 65), (40, 43, 50, 58, 64), (33, 45, 55, 57, 61),
  (34, 46, 53, 62, 65), (36, 48, 55, 60, 64), (38, 45, 57, 62, 65), (36, 45, 57, 62, 65), (31, 43, 55, 62, 67), (39, 46, 55, 63, 67), (34, 43, 55, 62, 67), (33, 45, 57, 61, 64),
  (38, 45, 50, 57, 62), (38, 46, 50, 58, 62), (38, 43, 50, 58, 62), (38, 45, 50, 57, 65), (38, 46, 51, 58, 63), (39, 46, 51, 58, 63), (33, 45, 52, 55, 61), (33, 45, 52, 58, 61)]
TUNE = [[(0, 50, 2.9), (3, 57, 1)], [(0, 58, 2.9), (3, 57, .5), (3.5, 55, .5)], [(0, 53, 2), (2, 52, 1.7)], [(0, 50, 3.4)], [(0, 50, 1.5), (1.5, 57, 1.5), (3, 60, 1)], [(0, 58, 2), (2, 55, 1), (3, 51, 1)], [(0, 52, 1), (1, 53, 1), (2, 52, 2)], [(0, 49, 2.7)],
  [(0, 53, 1.5), (1.5, 57, .5), (2, 60, 2)], [(0, 62, 3), (3, 60, 1)], [(0, 58, 1.5), (1.5, 57, .5), (2, 55, 2)], [(0, 52, 1), (1, 55, 1), (2, 60, 2)], [(0, 57, 1.5), (1.5, 60, .5), (2, 65, 2)], [(0, 62, 2), (2, 58, 1), (3, 60, 1)], [(0, 55, 1), (1, 58, 1), (2, 64, 1.5), (3.5, 62, .5)], [(0, 61, 3.4)],
  [(0, 62, 1), (1, 65, 1), (2, 70, 2)], [(0, 67, 1.5), (1.5, 64, .5), (2, 60, 1), (3, 64, 1)], [(0, 65, 1), (1, 69, 3)], [(0, 69, 1), (1, 67, .5), (1.5, 65, .5), (2, 62, 2)], [(0, 67, 1.5), (1.5, 70, .5), (2, 74, 2)], [(0, 75, 2), (2, 70, 1), (3, 67, 1)], [(0, 74, 1), (1, 70, 1), (2, 67, 1), (3, 65, 1)], [(0, 64, 2), (2, 61, 2)],
  [(0, 62, 3.4)], [], [(0, 58, 2), (2, 57, 2)], [(0, 53, 3.4)], [(1, 55, 1), (2, 58, 2)], [(0, 51, 3.4)], [(0, 52, 2), (2, 55, 2)], [(0, 58, 1.5), (1.5, 57, 1.5), (3, 61, 1)]]
# How much stands behind every bar: it grows for a minute, breaks, and gathers itself again to where it began.
FORCE = [.70, .66, .68, .64, .70, .74, .73, .66, .70, .73, .75, .77, .81, .85, .87, .80, .90, .91, .94, .94, .98, 1., .97, .90, .52, .42, .45, .47, .53, .58, .68, .80]
ENDS = (7, 15, 23, 31)


def tune(s, name, bars, up, v, gain=0., tone=None, scoop=0., pan=None, every=None):
    for i in bars:
        q = TUNE[i]
        for k, (b, n, d) in enumerate(q):
            if every and not every(i, k): continue
            f = FORCE[i]; last = k == len(q) - 1; s.sing(name, i * 4 + b, n + up, d, v * (.55 + .45 * f), (.86, 1, .62) if last and d >= 2 else (.9, 1, .93), tie=k > 0, scoop=scoop if k == 0 or n > q[k - 1][1] + 2 else 0, gain=gain, tone=tone, pan=pan)


def falls(s, name, beat, many, first, v, gain=0., shrink=.8, midi=0):
    """A wooden stroke that comes quicker and quicker until it is a rattle: how the stage of the East holds its breath."""
    t = beat
    for k in range(many): s.hit(name, t, midi, v * (.62 + .38 * (1 - abs(k / (many - 1) - .72))), gain=gain); t += first * shrink ** k


def start(seed): return Band(128, 80, (2.3, 7000), seed, breath=((31.2, .10), (63.2, .12), (94.6, .30), (127.2, .16)))


def boss1():
    """A mountain of flesh and lead drags himself along: two steps to a bar, the second one late. Everything lies low; what sings, sings downward."""
    s = start(11)
    for i, c in enumerate(CHORDS):
        f, a, big = FORCE[i], i * 4, i < 24
        if big or i > 27:
            s.sing('bass', a, c[0] if c[0] >= 30 else c[0] + 12, 4, .42 + .4 * f, (.8, 1, .75), gain=-1, off=.6); s.sing('cello', a, c[1], 4, .3 + .42 * f, (.7, 1, .8), gain=-4)
            if i not in (3, 7, 15): s.sing('tuba', a, c[0], 3.3, .28 + .5 * f, (.95, .8, .5), gain=-3)
        else: s.sing('bass~', a, c[0], 4, .22 + .3 * f, (.6, 1, .6), gain=-3)
        # His feet.
        for b, k, late in ((0, 1., 0.), (2, .82, .07)):
            if i in (25, 27) and b == 2 or i == 24 and b == 2: continue
            v = f * k; s.hit('deep', a + b, 0, v, gain=1, late=late); s.hit('deep2', a + b, 0, v * .8, gain=-4, late=late + .012)
            if f > .5: s.hit('giant', a + b, 0, v * .92, gain=-2, late=late + .006); s.hit('bass.', a + b, c[0] if c[0] >= 28 else 28, v, gain=-3, late=late); s.hit('cello.', a + b, c[1], v * .9, gain=-6, late=late + .01); s.hit('bone.', a + b, c[1] if c[1] < 47 else c[1] - 12, v * .85, gain=-8, late=late)
            if big and b == 0: s.hit('timpani', a, c[0] + 12 if c[0] < 40 else c[0], v * .85, gain=-4)
            # What he carries knocks a little after every step.
            s.hit('iron', a + b, iron_pitch(i), v * .6, gain=-9, late=late + .11); 
            if i % 2 and b == 2: s.hit('anvil', a + b, -5, v * .45, gain=-13, late=late + .15)
        if big and i % 4 != 3: s.hit('tom', a + 3, -3, f * .5, gain=-7); s.hit('tom', a + 3.5, -3, f * .62, gain=-6)
        # Damped strings: somebody counts under him.
        if i not in (24, 25): 
            for b, n in ((.75, c[1] + 12), (1.5, c[2]), (2.75, c[1] + 12), (3.5, c[2] + (1 if i % 4 == 1 else 0))): s.hit('lute', a + b, max(50, n), .35 + .35 * f, dies=.10, gain=-6, tone=((200, 2), (900, 0), (3000, -4), (9000, -10)))
        if i % 2 == 0: s.hit('log', a + 1.5, 0, .3 + .4 * f, gain=-10); s.hit('log', a + 3.25, -2, .3 + .3 * f, gain=-12)
    # The tune, in the deep: trombones and horn, cellos under them. In the middle the bows take it, then all.
    tune(s, 'bone', range(0, 8), 0, .74, -1, scoop=30); tune(s, 'horn', range(0, 8), 0, .66, -4); tune(s, 'cello', range(0, 8), 0, .7, -5)
    tune(s, 'cello', range(8, 16), 0, .85, 0, scoop=25); tune(s, 'viola', range(8, 16), 0, .78, -3); tune(s, 'bassoon', range(8, 16), 0, .6, -6); tune(s, 'horn', range(12, 16), 0, .7, -3)
    tune(s, 'horn', range(16, 24), -5 + 5, .92, 0); tune(s, 'bone', range(16, 24), -12, .95, 0); tune(s, 'viola', range(16, 24), 0, .95, -1); tune(s, 'cello', range(16, 24), -12, .95, -1); tune(s, 'violin', range(16, 24), 0, .9, -2)
    # Bows tremble above, from nowhere to a wall.
    for i in range(8, 24):
        f, c, a = FORCE[i], CHORDS[i], i * 4; g = -13 + (i - 8) * .55; s.sing('viola~', a, c[3], 4, .3 + .55 * f, (.7, .85, 1), gain=g); s.sing('violin~', a, c[4], 4, .3 + .5 * f, (.7, .85, 1), gain=g - 1)
        if i > 15: s.sing('violin~', a, c[2] + 12, 4, .55 * f + .3, (.8, .9, 1), gain=g - 2)
    for i in (16, 18, 20, 21, 22): 
        c, a = CHORDS[i], i * 4
        for n in c[1:3]: s.sing('bone', a, n, 2.6, .85, (1, .7, .5), gain=-5)
    # After the fall nothing is left but breath, a gong, and his feet far away.
    s.gesture('rise 4', 64, .72, gain=-6); s.gesture('rise 7', 80, .85, gain=-6); s.gesture('rise 4', 128, .7, gain=-7); s.gesture('drum rise', 128, .72, gain=-6); s.gesture('sweep down', 95.2, .7, gain=-10, front=True)
    for b, v, g in ((0, .6, -7), (32, .55, -10), (64, .75, -6), (80, .95, -4), (96, .7, -4)): s.hit('gong', b, -4, v, gain=g)
    s.hit('cymbal', 64, 0, .7, gain=-9); s.hit('cymbal', 80, 0, .9, gain=-7)
    tune(s, 'low pipe', range(24, 30), 12, .75, 1, scoop=90); tune(s, 'cello', range(27, 32), 0, .6, -5); tune(s, 'bone', range(30, 32), 0, .62, -4); tune(s, 'horn', range(30, 32), 0, .6, -5)
    for i in (24, 26, 28): s.hit('zither^', i * 4 + 3, CHORDS[i][3], .5, gain=-6); s.hit('zither', i * 4 + 3.5, CHORDS[i][2], .4, gain=-8)
    s.sing('viola~', 112, 58, 8, .3, (.4, .8, 1), gain=-10); s.sing('viola~', 120, 57, 4, .45, (.8, .9, 1), gain=-8); s.sing('violin~', 124, 61, 4, .55, (.6, .85, 1), gain=-9)
    for b, v in ((29, .5), (61, .6), (125.4, .62)): falls(s, 'wood', b, 9, .5, v, -9)
    s.gesture('iron bow', 100, .6, gain=-17, semis=2, front=True); s.gesture('drum rub', 106, .7, gain=-8, front=True)
    return s


def iron_pitch(i): return (-3, -4, -3, -5)[i % 4]


def boss2():
    """Lead has run out of him: the same bars, but now they run. Groups of three, three and two; the ground gives way under the one who runs on it."""
    s = start(22); FIG = ((1, 3, 2, 1, 4, 2, 1, 2), (1, 2, 3, 1, 3, 4, 2, 3), (1, 4, 3, 1, 2, 3, 4, 2), (1, 3, 4, 2, 3, 1, 2, 4))
    for i, c in enumerate(CHORDS):
        f, a = FORCE[i], i * 4; calm = i in (24, 25, 26, 27); fig = FIG[(i // 2 + i // 7) % 4]
        for m, k in enumerate(fig):
            hard = m in (0, 3, 6); v = (.94 if hard else .56) * (.5 + .5 * f); b = a + m * .5
            if not calm:
                s.hit('cello.', b, c[k] if c[k] < 60 else c[k] - 12, v, gain=-2); s.hit('viola.', b, c[k] + (12 if c[k] < 48 else 0), v * .92, gain=-4)
                if hard: s.hit('bass.', b, c[0] if c[0] >= 28 else 28, v, gain=-2); s.hit('tuba.', b, c[0], v * .8, gain=-9)
                if i >= 12: s.hit('violin.', b, c[k] + (24 if c[k] < 44 else 12), v * .85, gain=-7)
                if i >= 16 and not hard: s.hit('viola.', b + .25, c[k] + 12, v * .7, gain=-9); s.hit('violin.', b + .25, c[k] + (24 if c[k] < 44 else 12), v * .7, gain=-9)
            elif m in (0, 3, 6) or m == 5 and i > 25: s.hit('cello,', b, c[k] if c[k] < 60 else c[k] - 12, v * .8, gain=-3); s.hit('bass,', b, c[0], v * .7, gain=-6) if m == 0 else None
        # Drums: a pattern that never closes, one beat of the four always missing.
        pat = ((0, 'giant', 1.), (.75, 'giant sticks', .45), (1.5, 'giant', .78), (2.25, 'giant sticks', .4), (2.5, 'tom', .55), (3, 'giant', .85), (3.5, 'tom', .6), (3.75, 'tom', .5)) if not calm else ((0, 'frame', .8), (1.5, 'frame dull', .6), (3, 'frame', .6), (3.5, 'frame dull', .5))
        for b, n, v in pat:
            if i % 4 == 3 and b in (2.25, 2.5): continue
            s.hit(n, a + b, 0 if n != 'tom' else -2, v * (.35 + .65 * f), gain=-2 if n == 'giant' else -6)
        if not calm: s.hit('deep', a, 0, .9 * f, gain=-1); s.hit('deep2', a + 1.5, 0, .7 * f, gain=-4); s.hit('timpani', a, c[0] + 12 if c[0] < 40 else c[0], .8 * f, gain=-6); s.hit('timpani', a + 3, (c[1] if c[1] > 41 else c[1] + 12), .6 * f, gain=-8)
        for b in ((1, 2.75) if i % 2 else (1, 3.25)): s.hit('iron hard' if f > .85 else 'iron', a + b, -2, .3 + .35 * f, gain=-13 if f > .85 else -10)
        if i % 4 == 1: s.hit('anvil', a + 2, 0, .35 + .3 * f, gain=-15)
        for b in (.5, 1.25, 2, 3.25): 
            if f > .6: s.hit('lute', a + b, max(50, c[2] + (12 if c[2] < 50 else 0)), .55 * f + .2, dies=.07, gain=-8, tone=((200, 0), (1000, 2), (3500, 0), (9000, -8)))
        if i not in (24, 25): s.hit('log', a + .5, 3, .35 + .3 * f, gain=-13); s.hit('log high', a + 2, 0, .3 + .35 * f, gain=-14)
        if not calm: s.sing('bass', a, c[0] if c[0] >= 30 else c[0] + 12, 4, .3 + .35 * f, (.9, .8, .8), gain=-6)
    tune(s, 'viola', range(0, 8), 0, .86, 1, scoop=30); tune(s, 'cello', range(0, 8), 0, .84, 1, scoop=20); tune(s, 'bassoon', range(0, 8), 0, .6, -6)
    tune(s, 'violin', range(8, 16), 12, .82, 0); tune(s, 'viola', range(8, 16), 0, .84, 0); tune(s, 'horn', range(8, 16), 0, .72, -3)
    tune(s, 'violin', range(16, 24), 12, .97, 1); tune(s, 'viola', range(16, 24), 0, .97, 0); tune(s, 'horn', range(16, 24), 0, .97, 0); tune(s, 'bone', range(16, 24), -12, .92, -1)
    for i in list(range(1, 24, 2)) + [29, 31]:
        c, f = CHORDS[i], FORCE[i]
        for b, v in ((2, .8), (2.75, .7), (3.5, .95)):
            for n in (c[1], c[2]): s.hit('bone.', i * 4 + b, n, v * f, gain=-8)
            s.hit('horn.', i * 4 + b, c[3], v * f, gain=-8)
    for i in range(16, 24): s.sing('violin~', i * 4, CHORDS[i][4] + 12, 4, .85, (.8, .9, 1), gain=-9); s.sing('bone', i * 4, CHORDS[i][1], 2.8, .8, (1, .75, .6), gain=-7)
    # Plucked runs tear across the ends of the lines.
    for i in (3, 7, 11, 15, 19, 22):
        c = CHORDS[i]; run = [c[2] + 12, c[3] + 12, c[4] + 12, c[3] + 12, c[4] + 12, c[2] + 24 if c[2] < 55 else c[4] + 12, c[4] + 12, c[3] + 12]
        for k, n in enumerate(run): s.hit('zither', i * 4 + 2 + k * .25, min(83, n), .5 + .4 * (k / 7) * FORCE[i], gain=-4)
    s.gesture('sweep up', 64, .85, gain=-7); s.gesture('sweep up', 80, .9, gain=-7); s.gesture('sweep down', 95, .8, gain=-8, front=True); s.gesture('sweep up', 128, .72, gain=-10)
    s.sing('zither~', 28, 69, 3.6, .7, (.6, .8, 1), gain=-7); s.sing('zither~', 60, 69, 3.6, .8, (.6, .8, 1), gain=-6)
    s.gesture('rise 2', 32, .6, gain=-8); s.gesture('rise 4', 64, .8, gain=-6); s.gesture('rise 4', 80, .9, gain=-6); s.gesture('rise 4', 128, .75, gain=-7)
    for b, v in ((0, .6), (32, .55), (64, .85), (80, .95)): s.hit('cymbal', b, 0, v, gain=-9)
    for b, v in ((64, .7), (96, .75)): s.hit('gong', b, -3, v, gain=-6)
    tune(s, 'pipe', range(24, 30), 12, .75, 0, scoop=110); tune(s, 'cello', range(28, 32), 0, .72, -2); tune(s, 'viola', range(30, 32), 0, .74, -2)
    for i in (28, 29, 30, 31): s.sing('viola~', i * 4, CHORDS[i][3], 4, .35 + .12 * (i - 28), (.7, .85, 1), gain=-8); s.sing('violin~', i * 4, CHORDS[i][4], 4, .3 + .14 * (i - 28), (.7, .85, 1), gain=-9)
    for k in range(16): s.hit('giant sticks', 124 + k * .25, 0, .25 + .5 * k / 15, gain=-6); s.hit('tom', 126 + k * .125, -2, .3 + .5 * k / 15, gain=-8)
    for b, v in ((14.6, .6), (46.6, .65), (93.4, .7)): falls(s, 'claves', b, 7, .34, v, -12)
    return s


def boss3():
    """He hardly weighs anything. What lay at the bottom is gone, and for the first time the whole tune is heard, high up, almost beautiful, and nobody can stop it."""
    s = start(33); UP = ((0, 1, 2, 3, 4, 3, 2, 1, 2, 3, 4, 5, 4, 3, 2, 3), (2, 3, 4, 5, 4, 3, 2, 1, 0, 1, 2, 3, 4, 5, 4, 3), (4, 3, 2, 3, 5, 4, 3, 4, 2, 1, 2, 3, 4, 3, 5, 4))
    for i, c in enumerate(CHORDS):
        f, a = FORCE[i], i * 4; hi = [n + 12 for n in c[1:]] + [c[2] + 24, c[3] + 24]; run = UP[(i + i // 4) % 3]; thin = i in (24, 25, 26, 27)
        for m, k in enumerate(run):
            b = a + m * .25; v = (.8 if m in (0, 6, 12) else .62 if m % 2 == 0 else .45) * (.5 + .5 * f)
            if thin and m % 4: continue
            if i % 8 < 4 or i > 27 or thin: s.hit('harp', b, hi[k], v, gain=-4, ring=2.2)
            else: s.hit('zither', b, min(83, hi[k]), v, dies=.5, gain=-6)
            if not thin and (m % 2 == 0 or f > .88): s.hit('violin.', b, hi[k] + (12 if hi[k] < 60 else 0), v * .9, gain=-7); s.hit('viola.', b, hi[k], v * .85, gain=-9) if m % 2 == 0 else None
            if i >= 12 and i < 24 and m % 4 == 2: s.hit('pluck', b, hi[k] + 12 if hi[k] < 72 else hi[k], v, gain=-9)
        for n, g in ((c[2] + 12, -8), (c[3] + 12, -9)): s.sing('violin~' if not thin else 'violin', a, n, 4, (.22 if thin else .3) + .4 * f, (.75, 1, .85), gain=g)
        s.sing('viola', a, c[2] if c[2] >= 50 else c[2] + 12, 4, .25 + .4 * f, (.7, 1, .8), gain=-6)
        if 16 <= i < 24: s.sing('cello', a, c[1], 4, .35 + .4 * f, (.8, 1, .8), gain=-5)
        # Light feet: skin and wood, never the deep drum; it only comes back for the one moment at the top.
        for b, n, v in ((0, 'frame high', .8), (.75, 'frame high', .45), (1.5, 'frame', .6), (2.5, 'frame high', .5), (3, 'frame', .7), (3.5, 'frame high', .5)):
            if not thin or b in (0, 3): s.hit(n, a + b, 2, v * (.35 + .65 * f), gain=-4)
        if not thin:
            for m in range(0, 16, 1 if f > .9 else 2): s.hit('wood', a + m * .25, -2, (.5 if m % 6 == 0 else .28) * f, gain=-17)
        if i % 2: s.hit('cup', a + 2, 0, .4, gain=-12)
        if i % 4 == 2: s.sing('glass', a, [n for n in (62, 65, 69, 74, 70) if (n - c[0]) % 12 in {(q - c[0]) % 12 for q in c}][-1], 6, .5, (.5, 1, .6), gain=-7)
    tune(s, 'violin', range(0, 8), 24, .72, 1, scoop=20); tune(s, 'pipe', range(0, 8), 12, .7, -2, scoop=80)
    tune(s, 'violin', range(8, 16), 12, .84, 2, scoop=20); tune(s, 'viola', range(8, 16), 12, .78, -1); tune(s, 'thin bow', range(8, 16), 12, .7, -7)
    tune(s, 'violin', range(16, 24), 12, .98, 3); tune(s, 'viola', range(16, 24), 0, .97, 1); tune(s, 'horn', range(16, 24), 0, .95, 1); tune(s, 'cello', range(16, 24), 0, .95, 0); tune(s, 'pipe', range(16, 24), 12 if max(n for i in range(16, 24) for _, n, _ in TUNE[i]) < 73 else 0, .8, -6)
    for i in range(16, 24):
        c, a = CHORDS[i], i * 4
        for n in c[1:4]: s.sing('horn' if n > 52 else 'bone', a, n, 3.7, .62, (.8, 1, .7), gain=-9)
        if i in (16, 20, 21): s.hit('deep', a, 0, .75, gain=-4); s.hit('giant', a, 0, .7, gain=-6)
    tune(s, 'pipe', range(24, 32), 12, .78, 2, scoop=120); tune(s, 'thin bow', range(26, 32), 24, .6, -9); tune(s, 'violin', range(28, 32), 12, .6, -3)
    # Between the lines a second voice answers, always a little too late.
    for b, n, d in ((14, 69, 1), (15, 70, 1), (30, 73, 2), (46, 72, 1), (47, 67, 1), (62, 69, 1), (63, 73, 1), (70, 77, 2), (78, 74, 2), (102, 74, 2), (110, 69, 2)): s.sing('thin bow', b, n, d, .7, (.8, 1, .7), late=.06, gain=-4)
    for b, n in ((13.5, 74), (14.5, 70), (29.5, 69), (45.5, 74), (61.5, 73), (101, 70), (101.5, 69), (109, 65), (117, 63)): s.hit('zither^', b, n, .7, gain=-3)
    s.gesture('sweep up slow', 32, .7, gain=-7); s.gesture('sweep up', 64, .9, gain=-6); s.gesture('sweep up', 80, .92, gain=-6); s.gesture('sweep slow', 95.5, .8, gain=-5, front=True)
    s.gesture('rise 4', 32, .6, gain=-9); s.gesture('rise 7', 64, .85, gain=-7); s.gesture('rise 4', 80, .92, gain=-6); s.gesture('rise 4', 128, .66, gain=-9); s.hit('cymbal', 64, 0, .85, gain=-9); s.hit('cymbal', 80, 0, .95, gain=-7); s.gesture('cymbal bow', 98, .7, gain=-9, front=True)
    for b, v in ((31, .5), (125.5, .55)): falls(s, 'claves', b - 2, 9, .4, v, -13)
    return s


def title():
    """A lone figure looks up at a city that hangs in the sky on chains. Very little, very slowly; between the thoughts nothing at all."""
    s = Band(88, 50, (4.2, 6500), 7, breath=((14, .5), (30, .6), (46, .7), (62, .6), (86, .5))); call = [[(0, 62, 1.45), (1.5, 69, 1.5), (3, 70, 2.35)], [(1.5, 65, 1), (2.5, 64, 1.45)], [(0, 62, 3)], []]
    far = [[(0, 62, 1), (1, 69, 1.25), (2.25, 70, .75), (3, 72, 1.8)], [(.85, 67, 1.15), (2, 64, 1.9)], [(0, 65, 1.75), (1.75, 64, .75), (2.5, 62, 2)], [(.6, 58, .9), (1.5, 57, 2.3)]]
    def say(name, bar, lines, up, v, gain=0., scoop=60., tone=None):
        for i, q in enumerate(lines):
            for k, (b, n, d) in enumerate(q): s.sing(name, (bar + i) * 4 + b, n + up, d, v, (.7, 1, .55) if d > 1.8 else (.85, 1, .85), tie=k > 0, scoop=scoop if n >= 69 or k == 0 else 0, gain=gain, tone=tone)
    def drops(bar, notes, v=.5, gain=0.):
        for b, n, name in notes: s.hit(name, bar * 4 + b, n, v, gain=gain, bend=(lambda t: 14 * band.np.sin(t * 31) * band.np.clip((t - .35) / .5, 0, 1)) if name == 'zither' else None)
    # 0-1: something heavy hangs and does not fall. 2-5: a pipe alone. 6-9: again, with an answer. 10-13: it reaches. 14-17: all remember it, softly. 18-21: strings let go one after the other.
    s.hit('gong', 0, -5, .42, gain=2); s.hit('deep', 0, 0, .2, gain=-3); s.gesture('gong scrape', 6, .55, gain=-6)
    drops(0, [(1.5, 50, 'zither'), (3, 57, 'zither^')], .5); drops(1, [(1, 62, 'harp'), (2.5, 45, 'harp')], .42)
    say('low pipe', 2, call, 0, .68, -1)
    drops(4, [(2.5, 57, 'zither'), (3.25, 58, 'zither')], .42); drops(5, [(.5, 53, 'zither^'), (2, 50, 'harp')], .42, -1)
    say('low pipe', 6, call, 0, .74, 0); say('thin bow', 6, call[:2], 12, .5, -9, 0)
    for i, (n, m, k) in enumerate(((38, 45, 57), (34, 50, 58), (31, 50, 58), (33, 52, 57))): s.sing('bass', (6 + i) * 4, n if n > 30 else n + 12, 4, .32, (.6, 1, .5), gain=-3, off=1.1); s.sing('cello', (6 + i) * 4 + .3, m, 3.6, .3, (.5, 1, .4), gain=-4, off=1.); s.sing('viola', (6 + i) * 4 + .8, k, 3, .22, (.4, 1, .4), gain=-7, off=1.)
    drops(8, [(1.5, 69, 'zither^'), (2.25, 65, 'zither'), (3, 62, 'zither')], .5); drops(9, [(1, 57, 'zither^'), (3, 45, 'harp')], .45); s.hit('gong', 24, -5, .3, gain=0)
    say('cello', 10, far, 0, .56, 3, 25); say('viola', 10, far, 0, .42, -4, 0); s.hit('deep', 40, 0, .24, gain=-2)
    for i, c in enumerate(((38, 45, 53, 65), (36, 43, 55, 64), (34, 41, 53, 65), (31, 43, 50, 62))): 
        for name, n, v, g in (('bass', c[0] if c[0] > 30 else c[0] + 12, .4, -3), ('cello', c[1], .36, -5), ('viola', c[2], .34, -5), ('violin', c[3], .28, -7)): s.sing(name, (10 + i) * 4, n, 4, v, (.75, 1, .75), gain=g, off=.9)
        drops(10 + i, [(b, n, 'harp') for b, n in zip((0, 1, 2.5), (c[0] + 12, c[1] + 12, c[3]))], .4, -2)
    s.sing('horn+', 52, 58, 3.4, .3, (.5, 1, .4), gain=-8)
    say('violin', 14, call, 12, .46, 1, 0); say('low pipe', 14, call, 0, .66, 0); s.gesture('rise 7', 56, .35, gain=-8); s.hit('gong', 56, -4, .4, gain=1); s.hit('deep', 56, 0, .25, gain=-2)
    for i, c in enumerate(((38, 45, 57, 65), (34, 46, 58, 62), (31, 43, 58, 62), (33, 45, 57, 61))):
        for name, n, v, g in (('bass', c[0] if c[0] > 30 else c[0] + 12, .42, -3), ('cello', c[1], .38, -4), ('viola', c[2], .36, -5), ('violin', c[3], .3, -6)): s.sing(name, (14 + i) * 4, n, 4 if i < 3 else 3, v * (1 - .1 * i), (.8, 1, .6), gain=g, off=1.2)
    drops(14, [(1, 57, 'zither'), (2.5, 62, 'zither')], .45, -2); drops(15, [(1, 58, 'zither^')], .45, -2)
    # The chains, far up; a cup that rings by itself; the semitone from above, once, and it stays open.
    s.gesture('iron bow 2', 66, .5, gain=-14, semis=1.85, front=True); drops(18, [(0, 50, 'zither'), (1.5, 57, 'zither'), (3, 63, 'zither^')], .5); drops(19, [(1.5, 62, 'zither^')], .42); s.sing('glass', 74, 57, 6, .5, (.4, 1, .4), gain=-5); s.hit('cups', 77, 0, .3, gain=-8)
    drops(20, [(0, 45, 'harp'), (2, 58, 'zither^'), (3.5, 57, 'zither')], .4); s.sing('low pipe', 82.5, 57, 3, .5, (.6, 1, .3), scoop=130, gain=0); s.sing('bass', 80, 33, 7, .26, (.4, 1, .3), gain=-3, off=1.5); s.hit('iron', 79, -6, .18, gain=-10)
    return s


EVEN = ((0, 0), (62, 0), (66, -2), (94, -2), (98, 3), (112, 3), (122, 1), (127.9, 0))
SONGS = {'boss1': (boss1, -18.4, ((35, -2), (90, -3), (250, -2), (900, 0), (2000, 4), (5000, 7), (9000, 6), (14000, 3)), 1.15, EVEN), 'boss2': (boss2, -18.4, ((35, 0), (90, -2), (250, -1), (900, -1), (2000, 3), (5000, 6), (9000, 6), (14000, 3)), 1.15, ((0, 1), (62, 1), (66, -2), (94, -2), (98, 6), (112, 5), (122, 3), (127.9, 1))),
  'boss3': (boss3, -18.4, ((35, -3), (120, 0), (400, 0), (900, -1.5), (2500, 1.5), (6000, 5), (9000, 5), (14000, 2)), 1.05, ((0, 5), (32, 4), (62, 3), (66, -2), (94, -2), (98, 5), (112, 6), (127.9, 5))), 'title': (title, -19.4, ((35, 0), (120, 0), (400, -1), (1500, 1), (3000, 4), (6000, 6), (14000, 4)), .8, ())}
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); book = os.path.join(OUT, 'music.json'); told = json.load(open(book)) if os.path.exists(book) else {}
    for n in sys.argv[1:] or SONGS: make, lufs, tone, warm, ride = SONGS[n]; s = make(); told[n] = s.finish(os.path.join(OUT, n + '.wav'), lufs, tone, warm, ride); told[n]['used'] = sorted(s.names); print(n, {k: v for k, v in told[n].items() if k != 'used'}, flush=True)
    json.dump(told, open(book, 'w'), indent=1)
    # What the game plays now, for the page that sets both side by side.
    game = os.path.join(HERE, '..', '..', '..', 'soulwork', 'assets', 'sfx')
    for n in SONGS:
        if os.path.exists(os.path.join(game, n + '.mp3')): shutil.copy(os.path.join(game, n + '.mp3'), os.path.join(OUT, 'old-' + n + '.mp3'))
