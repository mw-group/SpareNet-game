#!/opt/homebrew/bin/python3
"""Goldfish, for Lantern Drums. Run beside the original band's band.py."""
import json
import sys
from pathlib import Path

import numpy as np

import band
from band import SR, TAU, hz, time, air, fade, modes, stereo, combine, db

SEED = 350897
BPM, BARS = 140, 42
Q = 60 * SR // BPM
assert Q * BPM == 60 * SR and Q % 12 == 0
BEAT = Q / SR
FRAMES = Q * 4 * BARS
META = dict(bpm=BPM, beatsPerBar=4, bars=BARS, seconds=FRAMES/SR, loop=False)
rng = np.random.default_rng(SEED)


def part():
    # One cell per quarter, four characters per cell. Upper case is the
    # child's line. Lower case fills it in. + and - are extra skin and rim.
    dart = 'L..- ..r. R... l.+-'   # three strokes at the tail of the tune
    dart_up = 'L..- ..r. R... l.-+'
    catch = 'L... r.-. L... ..-.'  # two answering taps in the hole
    skip = 'R.+. ..l. L.-+ ....'
    hop = 'L.-. r... R..+ r.+.'
    chase = 'L.-+ r... ..l. R...'
    turn = 'R... l.+. L..- ..r.'
    run = 'L.-. l..+ R.-. ....'
    bars = [
        '.... .... .... ....', '.... .... .... ....',
        dart, catch, dart, 'L..- ..l. R... l.+-',
        dart_up, skip, 'L.-. r..- .... ..r.', 'R... l.+- L.-. ..-.',
        hop, run, chase, '.... r.-. R... ..l-',
        hop, turn, 'L.-+ r.-. R... ....', None,
        '.... L.+. ..-. r...', 'R.+. l... R.-. l.+-',
        'L... .... ..-. ....', 'R... .... .... ....',
        'b... L.-. ..l. ....', 'R..+ ..l. L.-. r.-+',
        skip, catch, 'R..- l... L.+- ....', 'L... r.-+ .... ..l.',
        'B... ..r. R.+. l.+-', catch, dart_up, turn,
        dart_up, 'R.+. ..l. l.-+ ....', 'L.-. l.-. R... ....', 'B... r..- L.-. r.+-',
        chase, '..+. ..r+ R... l.+.', 'B... ..r. L.-. ....', None,
        '.... R.-. ..l. l.-.', 'B... .... .... ....'
    ]
    assert len(bars) == BARS
    notes = []
    for b, bar in enumerate(bars):
        if bar is None:
            continue
        cells = bar.replace(' ', '')
        assert len(cells) == 16
        for i, c in enumerate(cells):
            if c == '.':
                continue
            hand = {'+': 'L', '-': 'R'}.get(c, c.upper())
            rank = 3 if c in '+-' else 1 if c.isupper() else 2
            notes.append(dict(beat=b*4 + i/4, hand=hand, rank=rank))
    sections = [(0, 'Paper hoops'), (2, 'There!'), (10, 'Around the bowl'),
                (18, 'Cornered'), (20, 'Under the surface'), (22, 'Splash!'),
                (24, 'Wet sleeves'), (28, 'One more try'), (36, 'Got you'),
                (40, 'Or have I?')]
    return dict(bpm=BPM, beatsPerBar=4, bars=BARS,
                sections=[dict(bar=i, name=name) for i, name in sections],
                notes=notes, rolls=[dict(beat=68, beats=4, rank=2),
                                    dict(beat=156, beats=4, rank=3)])


# The lowest G here is G4. Capitals start on the C above it.
PITCH = dict(d=62, e=64, f=66, g=67, a=69, b=71, C=72, D=74, E=76,
             F=78, G=79, A=81, B=83)
# Bass, alternating bass, four strings in increasing order.
VOICES = dict(G=(43, 50, 55, 59, 62, 69), C=(48, 43, 55, 60, 64, 67),
              D=(50, 45, 57, 62, 66, 69), E=(40, 47, 55, 59, 64, 67),
              A=(45, 52, 57, 60, 64, 67), B=(47, 42, 54, 59, 62, 69),
              S=(50, 45, 55, 57, 62, 67), I=(47, 50, 55, 59, 62, 67),
              F=(42, 45, 57, 62, 66, 69))
HARMONY = 'GS' + 'GGCDGEAD' + 'CEBADGAD' + 'GC' + 'SS' + 'GC' + 'EACD' + 'GICDGEAD' + 'CEGD' + 'SG'
assert len(HARMONY) == BARS

# Dashes allow the note to ring. Dots damp it. Leave the ends of the
# questions open for the player's stick. The third note jumps over beat 3.
HOOK = 'b.D. E--. ..D. b.a.'
FLIP = 'b.D. E--. ..G. E.D.'
REST = '.... .... .... ....'
BARS_LINE = [
    HOOK, 'g... g... .... d.ga',
    HOOK, 'g--- .... ..d. g.a.',
    FLIP, 'a--- ..ga b.a. ....',
    HOOK, 'g.b. ..a. g.e. d---',
    'e.g. a.C. ..b. a.g.', 'a--- f.a. D... ....',
    # Drop into the lower register to answer the flute.
    '.... .... ..e. g.b.', '.... ..g. b... e...',
    '.... .... ..d. f.a.', '.... ..e. g.a. ....',
    '.... .... ..f. a.D.', '.... ..b. a.g. ..d.',
    'e.a. ..b. C--. ..a.', 'f.a. D.F. A.F. D.a.',
    HOOK, 'g.C. E... .... ....',
    REST, REST,
    'G--- ..D. E.D. b.D.', 'C.b. g.e. .... g.a.',
    'b... ..g. e..g ..b.', 'C... ..a. e..a ..C.',
    'E.D. b.g. ..e. g.b.', 'a--- ..f. a.D. ..a.',
    HOOK, 'g--- .... ..d. g.a.',
    FLIP, 'a--- ..ga b.a. D.F.',
    HOOK, 'g.b. ..a. g.e. d---',
    'e.g. a.C. E.C. b.a.', 'D--- ..a. D... ....',
    'E.G. A--. ..G. E.D.', 'b.D. E... .... b.a.',
    'g--- .... .... ....', 'd.f. a.D. faDF A.F.',
    'D... .... .... a.b.', 'g--- .... .... ....'
]
assert len(BARS_LINE) == BARS

# The wind player first just heckles the marimba. At bar 10 she takes
# the melody, and in the last strain they sing in two parts.
WIND = {
    1: '.... .... D.a. ....',
    3: '.... D.b. a--- ....',
    5: '.... .... .... f.a.',
    7: '.... .... ..g. b.a.',
    8: '.... .... E--- D.C.',
    9: 'D--- a.D. F... ....',
    10:'G--- --E. D.E- ----', 11:'b--- --a. b--- D---',
    12:'F--- --D. b.D- ----', 13:'C--- --b. a--- ..a.',
    14:'a.D. F--- A--- G.F.', 15:'G--- D--- b--- a.g.',
    16:'a--- --b. C--- E---', 17:'D--- ---- ---- ....',
    18:'.... .... ..D. b.a.', 19:'g.C. E... .... ....',
    22:'G--- ---- --E. D.b.', 23:'g--- .... E.D. C...',
    24:'.... g.b. .... D.b.', 25:'.... a.C. .... E.C.',
    # A two-beat recollection of Firstlight, answered differently here.
    26:'a--- D.b. a--- g---', 27:'f.a. D--- .... D.F.',
    28:'G--- ---- ..D. b.a.', 29:'g--- D.b. a--- ..D.',
    30:'E--- ---- ..G. E.D.', 31:'F--- ..ED a--- ....',
    32:'b.D. E--. ..D. G.F.', 33:'E--- D--- b--- ..g.',
    34:'a.C. E--- G.E. D.C.', 35:'D--- --a. D... ....',
    36:'.... .... ..G. E.D.', 37:'b.D. E... G.E. D.a.',
    38:'g--- ---- .... ....', 39:'.... .... a.D. F.A.',
    40:'G... .... .... ....', 41:'g--- .... .... ....'
}


def phrase(bar, line):
    s = line.replace(' ', '')
    assert len(s) == 16, (bar, s)
    for i, key in enumerate(s):
        if key in '.-':
            continue
        j = i+1
        while j < 16 and s[j] == '-':
            j += 1
        yield 4*bar+i/4, PITCH[key], (j-i)/4, j < 16 and s[j] != '.'


def bamboo(n, beats, force):
    """An arched bar with a stopped tube beneath. The air column blooms
    after the mallet rebounds. The high bending modes go away very fast."""
    t = time(beats*BEAT+.119)
    f = hz(n)*rng.normal(1, .0011)
    tau = .174*(590/f)**.42
    y = modes(t, f, [1, 3.976, 8.89, 2.02, 5.41],
              [1, .42*force, .145*force, .27, .10],
              [tau, .052, .012, .073, .023], .008, .009, .0008)
    y += (.78*np.sin(TAU*f*.997*t)+.14*np.sin(TAU*f*2.99*t)) * (
        (1-np.exp(-t/.023))*np.exp(-t/(tau*1.12)))
    y += .20*air(t, 570, 4300)*np.exp(-t/.006)
    y += .27*np.sin(TAU*245*t)*np.exp(-t/.021)
    return y*fade(t, .00075, .118)


def doghouse(n, beats, velocity):
    """Short double bass with a fingerboard knock and a soft hand mute."""
    t = time(beats*BEAT)
    f = hz(n)
    p = TAU*f*(t + .0009*(1-np.exp(-t/.024)))
    y = np.zeros_like(t)
    pick = rng.uniform(.195, .241)
    for k in range(1, 13):
        body = .70+.5*np.exp(-((k*f-203)/94)**2)
        amp = body*np.sin(k*np.pi*pick)/k**.95
        y += amp*np.sin(p*k*(1+.000031*k*k)+.13*k)*np.exp(-t*(3.7+.61*k))
    y += .11*velocity*air(t, 190, 1460)*np.exp(-t/.014)
    return np.tanh(1.65*y)*fade(t, .0024, min(t[-1]*.42,.091))


def rattle(loud):
    # A small bundle of loose wooden slats. A flick and a softer return.
    t = time(.123)
    y = air(t, 3300, 9100)*fade(t, .004, .06)*np.exp(-t/.038)*.32
    for k in range(9):
        u = time(.034)
        f = rng.uniform(1560, 3230)
        click = modes(u, f, [1, 2.26], [.52,.21], [.004,.002])
        click += .35*air(u, 700, 5700)*np.exp(-u/.003)
        combine(y, click*fade(u,.0003,.006), k**1.29*.003, np.exp(-k/(6 if loud else 3)))
    return y


def bubble(n, size=1):
    t = time(.208*size)
    f = hz(n)
    # The pitch rises as an air pocket pinches off.
    p = TAU*f*(t - .0043*size*(1-np.exp(-t/(.016*size))))
    y = np.sin(p)+.21*np.sin(2*p)+.07*np.sin(3*p)
    return y*np.exp(-t/(.036*size))*fade(t, .0022, .052*size)


class Basin:
    def __init__(self):
        self.mix = np.zeros((FRAMES, 2))
        self.send = np.zeros(FRAMES)
        self.skin = {note['beat'] for note in part()['notes'] if note['hand'] in ('L','B')}

    def add(self, q, x, gain, pan=0, wet=.2):
        # Always count from sample zero, including the attacks in the last bar.
        i = round(q*Q)
        n = min(len(x), FRAMES-i)
        self.mix[i:i+n] += stereo(x[:n], pan)*gain
        self.send[i:i+n] += x[:n]*(gain*wet)

    def strings(self, q, chord, kind, duration, level, pan):
        for i, n in enumerate(chord):
            offset = i*rng.uniform(.007,.014)
            x = band.pluck(n, duration*BEAT, kind)
            # On the player's low accents, the string players use a
            # lighter pick on the low strings. Keep the treble response.
            weight = .69 if q in self.skin and n <= 67 else 1
            self.add(q+offset, x, weight*level*rng.uniform(.9,1.08), pan, .25)

    def song(self):
        for b, line in enumerate(BARS_LINE):
            for q, n, d, link in phrase(b, line):
                amp = (.89 if q%1 else 1.07) * rng.uniform(.95,1.055)
                if line in (HOOK, FLIP):
                    # Spring off the first pair, hang on E, detach the tail.
                    amp *= {0:.97,.5:1.09,1:1.18,2.5:1.10,3:.94,3.5:.83}[q%4]
                if 10 <= b < 16:
                    amp *= .63
                if b in (17,39):
                    amp *= (.65+.09*(q%4))
                x = bamboo(n, d, amp)
                self.add(q, x, .70*amp, -.115+(n-71)*.013, .23)
                if (b < 10 or b >= 24 or b in (18,19,22)) and (q%1 == 0 or d >= .5):
                    self.strings(q, [n-12], 'lute', d+.19, .37*amp, .30)
        for b, line in WIND.items():
            prev = None
            for q, n, d, link in phrase(b, line):
                seconds = (d if link else .91*d)*BEAT+.022
                grace = -2 if q in (40,48,58,88,112,120) else 0
                x = band.pipe(n, seconds, prev, grace)
                vol = .55 if 10 <= b < 18 or b in (3,5,7,23,24,25,26,27,37) else .38
                self.add(q, x, vol*(.89 if n>=78 else 1)*rng.uniform(.94,1.04),
                         .13, .30)
                prev = n if link else None

    def groove(self):
        # Where everyone cuts off, keep only the timekeeper's small wood tap.
        cuts = {1:2, 5:3, 9:2.5, 19:1.48, 35:2.5, 37:1.5, 38:2, 40:1, 41:1}
        for b, ch in enumerate(HARMONY):
            if b in (20,21):
                continue
            q = b*4
            root, alt, *tones = VOICES[ch]
            end = cuts.get(b, 4)
            full = 10<=b<18 or 22<=b<24 or 28<=b<40
            light = b in (18,19,24,25,26,27)
            final = b==41
            # A plucked bounce on one and three, little pushes into new roots.
            bass = [(0, root, 1.24, 1.08), (2, alt, .87, .91)]
            if b in (0,2,4,6,14,18,22,28,30,32,36):
                bass += [(1.5,root+12,.42,.62)]
            if (full and b%2) or b in (3,7,8,24,26,34):
                bass += [(3.5, VOICES[HARMONY[b+1]][0]+7, .49, .67)]
            if b in (17,39):
                bass = [(i, n, .77, .80+i*.065) for i,n in enumerate([50,45,42,45])]
            for p,n,d,v in bass:
                if p < end:
                    x = doghouse(n, 1.91 if final else min(d,end-p), v)
                    if q+p in self.skin:
                        # Let the bass bloom behind the impact of the stick.
                        t = np.arange(len(x))/SR
                        x *= 1-.58*np.exp(-(t/.046)**2)
                    self.add(q+p, x, 1.22*v, 0, .099)
            # Short dry pairs on the upstrokes and broad koto washes in the B strain.
            chucks = [1,3] if b%2 else [.5,1,2.5,3]
            if light:
                chucks = [1, 2.5]
            if b in (17,39):
                chucks = [.5,1.5,2.5,3.5]
            for p in chucks:
                if p >= end:
                    continue
                dyad = tones[:2] if p%1 else tones[1:3]
                self.strings(q+p, dyad, 'lute', .355 if p%1 else .49,
                             .24 if p%1 else .39, -.42)
            if full or final or b in (0,1,8,26,40):
                self.strings(q, tones[:3], 'silk', 2.2 if final else min(2,end),
                             .37 if b in (0,22,28,41) else .26, .39)
            if (full or b in (7,25,27)) and end==4:
                for j,p in enumerate([1.5,2.5,3,3.5] if b%2 else [1.5,2,3.5]):
                    n = tones[[3,2,1,2][j]]
                    self.strings(q+p, [n], 'silk', 1.18, .30, .46)
            for i in range(4):
                if i >= end:
                    if not final:
                        self.add(q+i, band.wood(715,.126,.51), .37 if b!=19 else .27, -.18)
                    continue
                v = [1,.94,.88,.89][i]*(1.21 if b<2 else .95 if light else 1)
                self.add(q+i, band.shime(i%2), (.60 if q+i in self.skin else .75)*v, -.22,.16)
                if i%2 and b not in (17,39):
                    for k in range(2 if light else 4 if full or b<2 else 3):
                        self.add(q+i+.008*k, band.clap(), .324*v, (-1)**k*rng.uniform(.2,.73),.32)
                if i+.5 < end and (full or not light or i%2==0):
                    self.add(q+i+.5, rattle(i%2), .39 if i%2 else .30, .43)
                if full and end==4:
                    self.add(q+i, rattle(False), .183, .39)
            if b in (0,4,10,14,18,22,28,32,35,38,41):
                ring = b in (0,10,22,28,38,41)
                self.add(q, band.bronze(hz(86), 1.26 if ring else .39),
                         .33 if ring else .18, .51, .39)
            if full and b%2==0 and end==4:
                self.add(q+2.5, band.bronze(1087,.173,True), .16,.53,.19)
            if b in (1,9,27,35):
                for j,p in enumerate([3,3.5,3.75]):
                    self.add(q+p, band.wood(610+101*j,.125), .205+.054*j, -.35)

    def water(self):
        # The scoop goes under. Replace the beat with a thinning succession
        # of damped taps, each with its own pitched air pocket.
        for i,n in enumerate([86,83,81,79,74,71,69,62]):
            v = [.272,.22,.24,.19,.19,.175,.17,.204][i]
            self.add(80+i, band.wood(795-i*34,.147,.39), v, -.21)
            self.add(80+i, bubble(n, .98+.09*i), v*1.08, .39-.092*i, .43)
        self.strings(80,[50,57,62], 'silk', 2.35, .13, -.24)
        t = time(BEAT*.91)
        self.add(87, (air(t,160,830)+.16*air(t,700,3300))*np.sin(np.pi*t/t[-1])**3,
                 .074, .07,.28)
        # A sheet of water and many tiny independent jets, all narrowing
        # to high droplets as the splash subsides.
        for side in (-1,1):
            t = time(1.29)
            noise = (air(t,150,830)*np.exp(-t/.148) +
                     .62*air(t,570,3100)*np.exp(-t/.26) +
                     .32*air(t,2700,9400)*np.exp(-t/.319))
            noise *= (1+.24*air(t,3,43))*fade(t,.007,.29)
            self.add(88, noise, .285, .67*side,.24)
            for i in range(98):
                p = rng.exponential(.71)
                if p>2.3:
                    continue
                n = rng.uniform(64,103)+5*p
                self.add(88+p, bubble(n, rng.uniform(.35,1.21)),
                         rng.uniform(.029,.106)*np.exp(-p*.81), side*rng.uniform(.13,.91), .16)
        for i,n in enumerate([55,59,62,67,71,74,79,83]):
            self.strings(88+i*.056,[n], 'silk', 2.4, .35, (-1)**i*.59)
        # Three staggered chuckles after the downbeat.
        for j, (f,pan) in enumerate([(334,-.59),(252,.43),(391,.65)]):
            for i in range(3):
                v = band.voice(f*(1.11-.066*i), f*(.88-.048*i), .178-.016*i,
                               [856,1420,3020], True)
                self.add(90+j*.37+i*.49, v, .187-.026*i, pan,.43)
        # A last flick of the tail after the apparent ending.
        self.add(165.5, bamboo(79,.42,1), .65, .24,.41)
        self.add(165.5, bubble(91,1.06), .45, -.29,.32)

    def render(self):
        self.song()
        self.groove()
        self.water()
        self.mix += band.echo(self.send*.66,.812)[:FRAMES]
        self.mix[-SR//3:] *= np.linspace(1,0,SR//3)[:,None]**2
        return self.mix


def main(out):
    global rng
    rng = band.rng = np.random.default_rng(SEED)
    out.mkdir(exist_ok=True, parents=True)
    x = Basin().render()
    x *= .1 / band.rms(x)
    x *= db(-18-band.loudness(x)[0])
    print('Unrestricted peak %.2f dBFS' % (20*np.log10(np.max(abs(x)))))
    band.write(out/'goldfish.wav', band.knee(x))
    for name,data in [('goldfish.part',part()), ('music',dict(goldfish=META))]:
        (out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')


if __name__ == '__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
