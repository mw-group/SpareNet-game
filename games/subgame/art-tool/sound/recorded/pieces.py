"""More of the game's music, for band.py like score.py: beside the lamp, the house that walks, the one who straightens, the shadow on the scale.

    python3 pieces.py [name ...]      writes listen/music/<name>.wav and adds it to music.json; swap.py music <name> puts it into the game

Each great foe has a tune, a gait and a colour of its own: the house marches on wooden legs, later it turns in rounds of seven with an empty place;
the Straightener walks in state, a hair beside the tone of the tower and then exactly on it; the shadow has only the title's rhythm, on drums."""
import json, os, sys
import band, score
from band import Band
from score import falls, OUT


class Hall(Band):
    """A band that can stand a little beside the pitch, all of it, and tells how far notes had to be moved from what was recorded."""
    beside = 0.; far = None
    def pick(self, name, midi, x):
        k, s = super().pick(name, midi, x)
        if self.far is None: self.far = {}
        if name in band.LONG or name in band.SHORT: self.far[name] = max(self.far.get(name, 0), abs(s))
        return k, s + self.beside / 100


def line(s, name, at, notes, up, v, gain=0., scoop=0., short=False, last=.6, **more):
    """One bar of a tune: long notes tied as one breath, or struck ones."""
    for k, (b, n, d) in enumerate(notes):
        if short: s.hit(name, at + b, n + up, v * (1 if b in (0, 2) else .85), gain=gain, **more); continue
        end = k == len(notes) - 1; s.sing(name, at + b, n + up, d, v, (.88, 1, last) if end else (.92, 1, .9), tie=k > 0 and notes[k - 1][1] != n, scoop=scoop if k == 0 else 0, gain=gain, **more)


# ───────── Beside the lamp ─────────
def lamp():
    """Hardly a piece: somebody hums a few notes of the title without noticing. Close, warm, with long silences."""
    s = Hall(56, 56, (1.6, 4200), 41, breath=((12, .5), (26, .6), (40, .6), (55, .8)))
    warm = ((60, 0), (300, 2), (1500, -1), (5000, -5), (12000, -10))
    def pluck(bar, notes, v=.4, gain=0.):
        for b, n, who in notes: s.hit(who, bar * 4 + b, n, v, gain=gain, tone=warm)
    def hum(bar, notes, v=.42, who='cello', gain=0., up=0): line(s, who, bar * 4, notes, up, v, gain, 35, tone=warm)
    # The title's fifth and its lean, but the ground under it is F and B flat: the same words, said at home.
    pluck(0, [(0, 53, 'harp'), (1.5, 60, 'lute'), (3, 65, 'harp')]); pluck(1, [(1.5, 57, 'lute')], .34)
    hum(1, [(2, 62, 1.4), (3.5, 69, 1.4)], up=-12); hum(2, [(1, 70, .9), (2, 69, 2.6)], up=-12)
    pluck(2, [(0, 58, 'harp'), (2, 53, 'harp')], .34); pluck(3, [(1, 62, 'lute'), (2.5, 57, 'harp')], .32)
    pluck(4, [(2, 60, 'zither'), (3, 65, 'zither')], .3, -3); pluck(5, [(0, 48, 'harp'), (1.5, 55, 'lute'), (3, 64, 'harp')], .36)
    hum(5, [(2, 65, 1), (3, 64, 1.4)], .4, 'low pipe', -3); hum(6, [(1, 62, 2.8)], .38, 'low pipe', -3); pluck(6, [(1, 46, 'harp'), (2.5, 58, 'harp')], .36)
    pluck(8, [(0, 53, 'harp'), (1.5, 57, 'lute'), (2.5, 60, 'lute')], .36)
    hum(8, [(3, 62, 1)], up=-12); hum(9, [(0, 69, 1.4), (1.5, 72, 1), (2.5, 70, 1.4)], .46, up=-12); hum(10, [(0, 69, 1), (1, 67, 1), (2, 65, 2.4)], .42, up=-12)
    pluck(9, [(0, 58, 'harp'), (2, 62, 'lute')], .36); pluck(10, [(0, 48, 'harp'), (1, 55, 'lute'), (2, 53, 'harp')], .34); pluck(11, [(1.5, 60, 'lute'), (3, 57, 'harp')], .3)
    s.sing('viola', 36, 53, 4, .24, (.4, 1, .5), gain=-6, tone=warm, off=1.); s.sing('viola', 40, 53, 4.5, .24, (.7, 1, .3), gain=-6, tone=warm, off=1.4)
    pluck(12, [(2, 65, 'zither^')], .3, -3); pluck(13, [(0.5, 53, 'harp')], .28)
    return s


# ───────── The house that walks ─────────
G, C, D, E, B, A, H = (43, 50, 55, 58, 62), (36, 48, 55, 60, 63), (38, 50, 54, 57, 62), (39, 51, 55, 58, 63), (46, 50, 53, 58, 65), (44, 51, 56, 60, 63), (45, 51, 55, 60, 63)
HOUSE = [[G], [G], [C], [D], [G], [E], [C, D], [G]]; YARD = [[E], [B], [C], [G], [A], [E], [H], [D]]
MOVE = [[(0, 67, 1), (1, 62, .5), (1.5, 62, .5), (2, 67, 1), (3, 70, 1)], [(0, 69, .5), (.5, 67, .5), (1, 66, .5), (1.5, 67, .5), (2, 62, 1.8)], [(0, 72, 1), (1, 67, .5), (1.5, 67, .5), (2, 72, 1), (3, 75, 1)], [(0, 74, .5), (.5, 72, .5), (1, 70, .5), (1.5, 69, .5), (2, 66, 1.8)],
  [(0, 67, 1), (1, 62, .5), (1.5, 62, .5), (2, 67, 1), (3, 70, 1)], [(0, 70, .5), (.5, 72, .5), (1, 70, .5), (1.5, 67, .5), (2, 63, 1.8)], [(0, 72, .5), (.5, 70, .5), (1, 69, .5), (1.5, 67, .5), (2, 66, 1), (3, 69, 1)], [(0, 67, 1.5), (1.5, 66, .5), (2, 67, 1.7)]]
AWAY = [[(0, 67, 3), (3, 70, 1)], [(0, 65, 3), (3, 62, 1)], [(0, 63, 2), (2, 67, 2)], [(0, 62, 3.6)], [(0, 72, 3), (3, 75, 1)], [(0, 70, 3), (3, 67, 1)], [(0, 69, 2), (2, 72, 2)], [(0, 66, 3.6)]]


def legs(s, beat, v, many=5, gain=0.):
    """Table legs, bed legs, chair legs: all want to come down on the beat, and most of them do."""
    for k in range(many):
        name, midi, g = (('log', 0, -8), ('log high', -2, -11), ('logs', -3, -9), ('wood', -7, -15), ('log', -4, -8), ('wood', -10, -15), ('logs', 2, -11))[(k + int(beat * 2)) % 7]; s.hit(name, beat, midi, v * s.u(.6, 1), gain=gain + g, late=0 if k == 0 else s.u(.004, .055), pan=s.u(-.7, .7))


def house1():
    """A family is moving house. The way is long, they keep in step, almost funny at first; after a minute one knows that they will never stop."""
    s = Hall(128, 120, (1.7, 6500), 51); dry = ((200, 1), (900, 0), (3000, -3), (9000, -8))
    for i in range(32):
        part, bar, a = i // 8, i % 8, i * 4; f = (.62, .78, .74, 1.)[part] + .02 * bar; ch = (YARD if part == 2 else HOUSE)[bar]
        for b in range(4):
            c = ch[-1] if b >= 2 else ch[0]; low = c[0] if b == 0 or part == 2 else c[1] - (12 if c[1] >= 50 else 0)
            legs(s, a + b, (.8 if b % 2 == 0 else .55) * f, 3 + part + (b == 0))
            if part: legs(s, a + b + .5, .36 * f, 2, -3)
            if b % 2 == 0:
                s.hit('bass,', a + b, low, .8 * f, gain=-1); s.hit('cello,', a + b, low + 12 if low < 43 else low, .7 * f, gain=-3); s.hit('giant' if part != 2 else 'giant hand', a + b, 0, (.75 if b == 0 else .6) * f, gain=-5)
                if part in (1, 3): s.hit('tuba.', a + b, low if low > 32 else low + 12, .7 * f, gain=-7)
            else:
                for n in c[2:4]: s.hit('viola,', a + b, n, .62 * f, gain=-4); s.hit('lute', a + b, n if n > 54 else n + 12, .6 * f, dies=.09, gain=-6, tone=dry)
                s.hit('tom', a + b, 1, .5 * f, gain=-9)
        if part in (1, 3) or part == 2 and bar > 5:
            for m in range(8): c = ch[-1] if m >= 4 else ch[0]; s.hit('cello.', a + m * .5, c[(1, 2, 3, 2)[m % 4]], (.72 if m % 4 == 0 else .52) * f, gain=-6 if part != 3 else -4)
        if part == 3:
            for b in (0, 1.5, 3): 
                for n in ch[-1 if b > 2 else 0][1:3]: s.hit('bone.', a + b, n, .8, gain=-9)
            for m in range(8): c = ch[-1] if m >= 4 else ch[0]; s.hit('violin.', a + m * .5, c[(4, 3, 2, 3)[m % 4]] + 12, (.75 if m % 4 == 0 else .5), gain=-9)
        if bar == 7 and part < 3: falls(s, 'claves', a + 2.5, 6, .3, .5, -11)
        if bar in (3, 7): s.hit('cup', a + 3, -5, .3, gain=-14)
    for i, q in enumerate(MOVE):
        line(s, 'bassoon', i * 4, q, -12, .72, 2, 20); line(s, 'lute', i * 4, q, 0, .5, -8, short=True, dies=.12, tone=dry)
        a = 32 + i * 4; line(s, 'bassoon', a, q, -12, .8, 1); line(s, 'viola', a, q, 0, .72, -2, 15); line(s, 'pipe', a, q, 12 if max(n for _, n, _ in q) < 73 else 0, .62, -8, 40); line(s, 'zither', a, q, 0, .6, -6, short=True, dies=.4)
        a = 96 + i * 4; line(s, 'viola', a, q, 0, .92, 0); line(s, 'violin', a, q, 12 if max(n for _, n, _ in q) < 76 else 0, .88, -2, 15); line(s, 'horn', a, q, -12, .9, -1); line(s, 'bone', a, q, -12, .8, -4)
    for i, q in enumerate(AWAY):
        a = 64 + i * 4; line(s, 'cello', a, q, -12, .85, 2, 30, last=.75); line(s, 'horn', a, q, -12, .62, -4); line(s, 'thin bow', a, q, 12, .5, -11, 60)
        for n in YARD[i][0][2:4]: s.sing('viola', a, n, 4, .42, (.7, 1, .8), gain=-8)
    s.gesture('rise 2', 64, .5, gain=-10); s.gesture('rise 4', 96, .8, gain=-7); s.gesture('sweep up', 96, .75, gain=-9); s.hit('cymbal', 96, 0, .75, gain=-10); s.gesture('rise 2', 32, .45, gain=-11)
    return s


ROUND = [[(0, 67, 1), (1, 62, .5), (1.5, 62, .5), (2, 67, 1), (3, 70, 1), (4, 69, .5), (4.5, 67, .5), (5, 62, .7)], [(0, 67, 1), (1, 62, .5), (1.5, 62, .5), (2, 67, 1), (3, 70, 1), (4, 72, .5), (4.5, 70, .5), (5, 67, .7)], [(0, 72, 1), (1, 67, .5), (1.5, 67, .5), (2, 72, 1), (3, 75, 1), (4, 74, .5), (4.5, 72, .5), (5, 67, .7)], [(0, 74, 1), (1, 69, .5), (1.5, 69, .5), (2, 72, 1), (3, 70, 1), (4, 69, .5), (4.5, 67, .5), (5, 66, .7)],
  [(0, 67, 1), (1, 62, .5), (1.5, 62, .5), (2, 67, 1), (3, 70, 1), (4, 69, .5), (4.5, 67, .5), (5, 62, .7)], [(0, 70, 1), (1, 67, .5), (1.5, 67, .5), (2, 70, 1), (3, 75, 1), (4, 74, .5), (4.5, 72, .5), (5, 70, .7)], [(0, 72, .5), (.5, 70, .5), (1, 67, 1), (2, 63, 1), (3, 69, .5), (3.5, 67, .5), (4, 66, 1), (5, 69, .7)], [(0, 67, 1), (1, 66, .5), (1.5, 67, .5), (2, 70, 1), (3, 67, 1), (4, 62, 1), (5, 55, .7)]]


def house2():
    """Six stand round a table, hand in hand, and whirl. Six beats, and one where nothing is: the empty place."""
    s = Hall(168, 164, (.9, 6500), 52); dry = ((200, 1), (900, 0), (3000, -2), (9000, -6)); t = .16
    for i in range(24):
        part, bar, a = i // 8, i % 8, i * 7; f = (.72, .86, 1.)[part]; ch = HOUSE[bar]
        for b in range(6):
            c = ch[-1] if b >= 3 else ch[0]; hard = b in (0, 3)
            legs(s, a + b, (.85 if hard else .5) * f, 4 if hard else 2); s.hit('giant' if hard else 'giant sticks', a + b, 0, (.85 if hard else .45) * f, gain=-4 if hard else -8, ring=.5)
            if hard: s.hit('bass.', a + b, c[0] if c[0] >= 28 else c[0] + 12, .85 * f, gain=-2, ring=.45); s.hit('deep2', a + b, 0, .7 * f, gain=-7, ring=.6); s.hit('bone.', a + b, c[1], .72 * f, gain=-8, ring=.45)
            for m in (0, .5):
                if a + b + m < a + 5.6: k = int((b + m) * 2); s.hit('cello.', a + b + m, c[(1, 3, 2, 3, 4, 3)[k % 6]], (.75 if k % 3 == 0 else .5) * f, gain=-4, ring=.35); part and s.hit('viola.', a + b + m, c[(4, 2, 3, 4, 3, 2)[k % 6]] + (0 if part == 1 else 12), (.7 if k % 3 == 0 else .48) * f, gain=-7, ring=.35)
        q = ROUND[bar]
        if part == 0: line(s, 'viola', a, q, 0, .85, 2, 20, last=.7, off=t); line(s, 'bassoon', a, q, -12, .75, 0, last=.7, off=t); line(s, 'lute', a, q, 0, .6, -7, short=True, dies=.1, tone=dry)
        if part == 1: line(s, 'violin', a, q, 0, .9, 1, 20, last=.8, off=t); line(s, 'horn', a, q, -12, .82, -1, last=.8, off=t); line(s, 'zither', a, q, 0, .7, -4, short=True, dies=.22)
        if part == 2: line(s, 'violin', a, q, 12 if max(n for _, n, _ in q) < 76 else 0, .98, 1, last=.9, off=t); line(s, 'viola', a, q, 0, .96, 0, last=.9, off=t); line(s, 'horn', a, q, -12, .95, 0, last=.9, off=t); line(s, 'bone', a, q, -12, .9, -3, last=.9, off=t); line(s, 'zither', a, q, 0, .75, -6, short=True, dies=.2)
        if bar in (3, 7): s.hit('claves', a + 5, 0, .5 * f, gain=-9, ring=.3)
    return s


# ───────── The one who straightens ─────────
AM, GG, F, EE, DM, BB, CC, AA = (45, 52, 57, 60, 64), (43, 50, 55, 59, 62), (41, 48, 57, 60, 65), (40, 47, 56, 59, 64), (38, 50, 57, 62, 65), (46, 53, 58, 62, 65), (48, 55, 60, 64, 67), (45, 52, 57, 60, 64)
STATE = [AM, GG, F, EE, AM, DM, BB, EE]; DECREE = [CC, GG, DM, AM, F, CC, BB, EE]
WALK = [[(0, 69, 1.5), (1.5, 71, .5), (2, 72, 1), (3, 76, 1)], [(0, 74, 1.5), (1.5, 72, .5), (2, 71, 1.8)], [(0, 72, 1.5), (1.5, 71, .5), (2, 69, 1), (3, 65, 1)], [(0, 71, 2), (2, 68, 1.7)], [(0, 69, 1.5), (1.5, 71, .5), (2, 72, 1), (3, 76, 1)], [(0, 77, 1.5), (1.5, 76, .5), (2, 74, 1.8)], [(0, 74, 1), (1, 70, 1), (2, 77, 1), (3, 74, 1)], [(0, 76, 1), (1, 74, .5), (1.5, 71, .5), (2, 68, 1.7)]]
WORD = [[(0, 76, 3), (3, 79, 1)], [(0, 74, 3), (3, 71, 1)], [(0, 77, 2), (2, 74, 2)], [(0, 72, 3.6)], [(0, 69, 2), (2, 72, 2)], [(0, 76, 3), (3, 74, 1)], [(0, 74, 2), (2, 70, 2)], [(0, 71, 2), (2, 68, 1.7)]]


def ruler(second):
    s = Hall(96, 88, (2.6, 7000), 62 if second else 61); s.beside = 0 if second else -32.
    for i in range(24):
        part, bar, a = i // 8, i % 8, i * 4; c = (DECREE if part == 1 else STATE)[bar]; f = (.62, .7, .86)[part] + .015 * bar + (.12 if second else 0)
        # Nothing here is early or late: the wood ticks like a level being knocked true.
        for b in range(4): s.hit('wood', a + b, -5, .5 if b else .7, gain=-13); s.hit('claves', a + b + .5, -3, .25, gain=-19) if part or second else None
        s.hit('timpani', a, (c[0] if c[0] >= 41 else c[0] + 12), .8 * f, gain=-3); s.hit('timpani', a + 2.75, (c[1] if c[1] < 56 else c[1] - 12), .45 * f, gain=-7); s.hit('timpani', a + 3, (c[1] if c[1] < 56 else c[1] - 12), .6 * f, gain=-5)
        s.hit('frame', a, 0, .7 * f, gain=-5); s.hit('frame dull', a + 1.5, 0, .5 * f, gain=-8); s.hit('frame', a + 2, 0, .6 * f, gain=-6); s.hit('frame high', a + 3.5, 0, .45 * f, gain=-9)
        for m in range(8): s.hit('zither', a + m * .5, c[(1, 3, 2, 4, 3, 4, 2, 3)[m]] + 12, (.66 if m % 4 == 0 else .46) * f, dies=.5, gain=-3); s.hit('cello.', a + m * .5, c[1] if m % 4 else c[0] + (12 if c[0] < 40 else 0), (.8 if m % 4 == 0 else .55) * f, gain=-5)
        if part or second:
            for m in range(16):
                if m % 4: s.hit('viola.', a + m * .25, c[2 + (m // 4) % 2] , (.5 if m % 2 == 0 else .38) * f, gain=-10)
        s.sing('bass', a, c[0] if c[0] < 44 else c[0] - 12, 4, .5 * f + .1, (.9, 1, .8), gain=-3)
        for name, n, g in (('cello', c[1], -5), ('viola', c[2], -6), ('viola', c[3], -7)): s.sing(name, a, n, 4, .42 * f + .12, (.85, 1, .8), gain=g)
        if second or part == 2:
            for n, g in ((c[1], -6), (c[2], -7)): s.sing('bone', a, n, 3.6, .62 * f, (1, .8, .6), gain=g)
            s.sing('violin~' if second else 'violin', a, c[4] + 12, 4, .5 * f, (.8, 1, .9), gain=-9); s.sing('violin~' if second else 'violin', a, c[3] + 12, 4, .45 * f, (.8, 1, .9), gain=-10)
        if second: s.hit('giant', a, 0, .85 * f, gain=-4); s.hit('deep', a, 0, .7 * f, gain=-5); s.hit('giant sticks', a + 2, 0, .6 * f, gain=-7); s.hit('giant', a + 3, 0, .55 * f, gain=-8)
        if bar % 4 == 0: s.hit('gong', a, -3, (.75 if second else .45), gain=-6); s.hit('cup', a, 0, .45, gain=-9)
        elif bar % 2 == 0: s.hit('cup', a, 0, .32, gain=-12)
    for part, theme in enumerate((WALK, WORD, WALK)):
        for i, q in enumerate(theme):
            a = (part * 8 + i) * 4; high = max(n for _, n, _ in q)
            if part == 0: line(s, 'horn', a, q, -12, .7 + .2 * second, 2); line(s, 'viola', a, q, -12 if not second else 0, .6 + .3 * second, -3); second and line(s, 'violin', a, q, 0, .9, 0)
            if part == 1: line(s, 'cello', a, q, -12, .8 + .1 * second, 2, 15); line(s, 'thin bow', a, q, 0, .6, -7, 25); line(s, 'bone' if second else 'low pipe', a, q, -12 if second else 0, .75, -5)
            if part == 2: line(s, 'violin', a, q, 0 if not second else 12 if high < 77 else 0, .88 + .1 * second, 1); line(s, 'viola', a, q, 0, .85, -1); line(s, 'horn', a, q, -12, .9, 1); line(s, 'pipe', a, q, 0, .7, -8, 20)
    s.gesture('rise 4', 64, .7, gain=-8); s.gesture('rise 2', 96, .5, gain=-11)
    if second: s.hit('cymbal', 64, 0, .85, gain=-9); s.hit('cymbal', 0, 0, .7, gain=-10); s.gesture('sweep up', 64, .85, gain=-9); s.gesture('sweep up slow', 32, .7, gain=-9)
    return s


def ruler1():
    """The first who saw that the needle was off, and wrote that it was not. Upright, decent, not one step out of place; but all of it stands a hair beside the tone of the tower."""
    return ruler(False)
def ruler2():
    """He has seen the plumb line and stands up straight. The same bars, now true to that tone, clear and terrible."""
    return ruler(True)


# ───────── The shadow on the scale ─────────
# When the title's notes come, bar by bar; the tune itself is not played. Its weight stands beside each beat.
BEATEN = [[(0, .9), (1.5, .7), (3, 1.)], [(1.5, .75), (2.5, .6)], [(0, .95)], [], [(0, .85), (1, .7), (2.25, .65), (3, 1.)], [(.85, .7), (2, .8)], [(0, .9), (1.75, .55), (2.5, .85)], [(.6, .6), (1.5, .8)]]


def shade(second):
    s = Hall(96, 90, (3.2, 5500), 72 if second else 71)
    for i in range(24):
        a = i * 4; f = (.72, .86, 1.)[i // 8]; q = BEATEN[i % 8]
        for b, v in q:
            s.hit('giant', a + b, 0, v * f, gain=0); s.hit('deep', a + b, 0, v * f * .8, gain=-5)
            if i >= 16: s.hit('giant rim', a + b, 0, v * .6, gain=-9)
            # The other one does what he does, a beat later, from the other side.
            if second: s.hit('deep2', a + b + 1, 0, v * f * .95, gain=0, pan=.55); s.hit('tom', a + b + 1, -4, v * f * .85, gain=-3, pan=.55); i >= 8 and s.hit('frame dull', a + b + 1, -2, v * f * .7, gain=-7, pan=.6)
        # What keeps the time under it is hardly more than a pulse: hand on skin.
        for m in range(8):
            v = (.42 if m in (0, 3, 6) else .2) * f; s.hit('giant hand', a + m * .5, 0, v, gain=-8 if not second else -9)
            if second and i >= 8: s.hit('frame', a + m * .5 + .25, -3, v * .8, gain=-14, pan=.5)
        if i % 8 == 3: falls(s, 'giant sticks', a + .5, 13, .62, .6 * f, -5, .86); 
        if second and i % 8 == 3: falls(s, 'tom', a + 1.5, 11, .55, .6 * f, -7, .85, -3)
        if i % 8 == 7: falls(s, 'giant rim', a + 2.25, 8, .4, .5 * f, -10, .82)
        if i % 8 == 0: s.hit('gong', a, -7, .4 * f, gain=-9)
        if second and i % 8 == 4: s.hit('gong', a, -5, .35 * f, gain=-12, pan=.5)
    s.gesture('drum rise', 64, .7, gain=-6); s.gesture('drum rise', 96, .55, gain=-9); s.gesture('drum rub', 14, .6, gain=-9, front=True); s.gesture('drum rub', 78, .6, gain=-9, front=True)
    return s


def shade1():
    """He himself, as he stood on the scale. One drum has the title's rhythm and nobody has its notes."""
    return shade(False)
def shade2():
    """A second drum does what the first does, a beat later."""
    return shade(True)


AIRY = ((35, -2), (90, -2), (250, -1), (900, 0), (2000, 3), (5000, 5), (9000, 5), (14000, 2)); SOFT = ((35, -4), (120, 0), (400, 0), (2000, 0), (6000, 1), (14000, -2)); SKIN = ((35, -1), (90, 0), (250, 0), (900, 2), (3000, 4), (8000, 4), (14000, 0))
SONGS = {'lamp': (lamp, -22.4, SOFT, .7, ()), 'house1': (house1, -18.4, AIRY, 1.1, ((0, 2), (30, 1), (62, 1), (66, 1), (94, 0), (98, -1), (126, -1), (127.9, 2))), 'house2': (house2, -18.4, AIRY, 1.1, ()), 'ruler1': (ruler1, -18.4, AIRY, 1.05, ((0, 1), (30, 1), (62, 0), (66, -1), (95, -1))), 'ruler2': (ruler2, -18.4, AIRY, 1.1, ((0, 0), (30, 0), (34, 1), (62, 1), (66, -1), (95, -1))),
  'shade1': (shade1, -19.4, SKIN, 1.1, ()), 'shade2': (shade2, -18.9, SKIN, 1.1, ())}


def write(songs, names):
    book = os.path.join(OUT, 'music.json')
    for n in names:
        make, lufs, tone, warm, ride = songs[n]; s = make(); o = s.finish(os.path.join(OUT, n + '.wav'), lufs, tone, warm, ride); o['used'] = sorted(s.names); told = json.load(open(book)) if os.path.exists(book) else {}; told[n] = o; json.dump(told, open(book, 'w'), indent=1)
        print(n, {k: v for k, v in o.items() if k != 'used'}, 'moved furthest:', {k: round(v, 1) for k, v in s.far.items() if v > 3.2} if s.far else '', flush=True)


if __name__ == '__main__': write(SONGS, sys.argv[1:] or SONGS)
