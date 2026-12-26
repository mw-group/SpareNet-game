#!/opt/homebrew/bin/python3
"""Lighter Than the Dead. Render the complete score and foley from scratch."""
import json
import sys
import wave
from pathlib import Path

import numpy as np

SR = 44100
TAU = 2 * np.pi
SEED = 735918
rng = np.random.default_rng(SEED)
rand = lambda lo, hi: rng.uniform(lo, hi)


def clock(seconds):
    return np.arange(round(seconds * SR)) / SR


def ramp(x):
    u = np.clip(x, 0, 1)
    return u*u*(3-2*u)


def bump(t, peak, before, after):
    return np.exp(-0.5*((t-peak)/np.where(t < peak, before, after))**2)


def unit(x):
    return x / (np.mean(x*x)**.5 + 1e-12)


def grain(t, center, width=.88):
    """Random pressure field. Width is the Gaussian sigma in octaves."""
    n = len(t)
    f = np.fft.rfftfreq(n, 1/SR)
    shape = np.exp(-.5*(np.log2(np.maximum(1, f)/center)/width)**2)
    shape *= ramp((f-24)/40) * ramp((16000-f)/7500)
    z = rng.normal(size=(2, len(f)))
    return unit(np.fft.irfft(shape*(z[0]+1j*z[1]), n))


def drift(t, rate):
    n = int(t[-1]*rate)+3
    y = rng.normal(size=n)
    u = t*rate
    i = u.astype(int)
    return y[i]+(y[i+1]-y[i])*ramp(u-i)


def friction(t, rate, rough):
    # Irregular stick-slip gaps, as the skin crosses individual ridges.
    gaps = rng.exponential(SR/rate, int(3*rate*t[-1])+32)
    ii = np.cumsum(gaps).astype(int)
    z = np.zeros(len(t))
    z[ii[ii < len(t)]] = rng.standard_normal(sum(ii < len(t)))
    texture = np.sqrt(np.convolve(z*z, np.hanning(105), 'same'))
    return (1-rough+rough*unit(texture)) * (.92+.15*drift(t, 75))


def delay(x, seconds):
    n = int(SR * seconds)
    return np.pad(x, (n, 0))[:len(x)]


def close(x, side, pan=0):
    # The direct pressure is shared, with a little diffuse sound off axis.
    left = (1-pan)*x+side+.068*delay(x, .0053)-.041*delay(x, .0134)
    right = (1+pan)*x-side+.065*delay(x, .0067)-.039*delay(x, .0119)
    return np.column_stack((left, right))


def rush(t, kind, p, k):
    # Broad, overlapping bands change balance as the head passes the ear.
    def wind(hz, width=.83):
        return grain(t, p*hz, width)

    if kind == 'pole-air':
        c = [.048, .040, .055][k]
        front = bump(t, c, .029, .069)*ramp(t/.0035)
        grip = bump(t, .126+k*.006, .061, .078)*ramp(t/.029)
        shaft = (.63*wind(870, .54)+.37*wind(1950, .62))*friction(t, 690, .73)
        push = .78*wind(440)+.46*wind(1080, .70)*np.exp(-t*9)
        x = front*push + grip*(.195*shaft+.18*wind(285, .64))
        return close(x, .062*(front+.35*grip)*wind(750))
    if kind == 'maul-air':
        c = .45
        head = bump(t, c, .175, .066)*(.36+.64*ramp(t/.138))
        mass = bump(t, c+.012, .133, .067)
        wake = bump(t, c+.042, .043, .058)
        air = .64*wind(127)+.4*wind(255)
        x = head*air + mass*[1.24, 1.04, .93][k]*(.37*wind(380)+.118*wind(820)) + .37*wake*wind(106)
        x *= 1+.085*drift(t, 23)
        # Control the macroscopic envelope despite stochastic low frequencies.
        e = unit(np.convolve(x*x, np.hanning(995)/497, mode='same')**.5)
        x *= (.034+head)/(.037+.51*e)
        x *= 1+.44*bump(t, c, .026, .026)
        # A trace of the moving handle precedes the head.
        x += .049*air*ramp(t/.003)*np.exp(-t/.116)
        return close(x, .17*mass*wind(276), (.23-.02*k)*np.tanh((t-.44)*9))
    if kind == 'small-hammer-air':
        c = [.111, .125, .100][k]
        puff = bump(t, c, .049, .057)*ramp(t/.006)
        body = bump(t, c+.019, .045, .062)
        x = puff*(.79*wind(244, .76)+.32*wind(484, .62)) + .43*body*wind(160)
        x += .09*bump(t, c-.02, .037, .04)*wind(835)
        return close(x, .1*puff*wind(407), .09*np.tanh(22*(t-c)))
    # Rotation gradually slows, each broadside exposing a little less edge.
    turns = 13*t - 6*t*t
    fins = (.5+.5*np.cos(TAU*(turns-.20)))**1.7
    env = ramp(t/.0019)*np.exp(-6.8*t)*(.29+.9*fins)
    edge = (.77*wind(2120, .64)+.28*wind(3730, .45))*np.exp(-6*t)
    x = env*(edge+.56*wind(885, .7)+.25*wind(450)*t*4)
    return close(x, .105*env*wind(1620), .11*np.sin(TAU*turns))


def pulse(t, at, decay, attack=.0006):
    u = np.maximum(t-at, 0)
    return ramp(u/attack)*np.exp(-u/decay)


def modes(t, at, base, decay, ratios, fall=.09):
    """Overlapping short modes excited by one impulse, with pressure sag."""
    u = np.maximum(0, t-at)
    phase = TAU*base*(u+fall*.009*(1-np.exp(-u/.009)))
    s = np.zeros_like(t)
    for i, (multiple, gain) in enumerate(ratios):
        tau = decay*rand(.85, 1.15)/multiple**.51
        s += gain*np.sin(phase*multiple*rand(.97, 1.03)+rand(-.45, .45))*np.exp(-u/tau)
    return s*ramp(u/.00084)


def bite(t, large, p, k):
    # Separate the solid compression, the wood in the fist and the loose coat.
    if large:
        give = [.067, .076, .061][k]
        solid = modes(t, 0, 76*p, .068, [(1, 1), (1.48, .57), (2.12, .47),
                        (2.83, .26), (3.78, .18)], .46)
        block = modes(t, .002, 348*p, .028, [(1, .8), (1.59, .54), (2.36, .4),
                      (3.54, .23), (4.4, .12)])
        x = .94*solid+.61*block+.48*grain(t, 177)*pulse(t, .001, .062)
        x += pulse(t, 0, .015)*(.45*grain(t, 589)+.21*grain(t, 1390))
        coat = pulse(t, give, .054, .009)*[.94, 1.05, .81][k]
        x += .31*modes(t, give, 93*p, .052, [(1, 1), (1.52, .62), (2.34, .32)], .17)
        x += coat*(.38*grain(t, 211)+.24*grain(t, 580)*friction(t, 1100, .41))
        x += .112*grain(t, 132)*pulse(t, .041, .115, .035)
    else:
        lock = [.011, .008, .0095][k]
        solid = modes(t, 0, 169*p, .035, [(1, 1), (1.42, .52), (2.25, .34)], .27)
        block = modes(t, lock, 477*p, .024, [(1, 1), (1.78, .51), (2.9, .35),
                      (4.26, .15)], .035)
        x = .86*solid+.79*block
        x += pulse(t, 0, .012)*(.59*grain(t, 728)+.31*grain(t, 1900, .67))
        x += pulse(t, lock, .022)*.42*grain(t, 687, .89)
        coat = pulse(t, .004, .047, .009)
        x += coat*(.29*grain(t, 365)+.16*grain(t, 1250)*friction(t, 935, .57))
        x += .128*grain(t, 207)*pulse(t, .024, .072, .022)
    return close(x, .073*coat*grain(t, 660)+.037*block, rand(-.034, .034))


def effect(kind, length, p, k):
    t = clock(length)
    hit = 'bite' in kind
    if hit:
        a = bite(t, kind == 'maul-bite', p, k)
    else:
        a = rush(t, kind, p, k)
    a *= (ramp(t/.00045)*ramp((t[-1]-t)/.057))[:, None]
    peak = {'pole-air': -10.5, 'maul-air': -10, 'small-hammer-air': -10.3,
            'spike-thrown': -10.3, 'maul-bite': -9.0, 'pole-bite': -9.8}[kind]
    # Gentle rounding for dense attacks, with room above the whole frequent set.
    energy = np.cumsum((a*a).mean(axis=1))
    ms20 = np.sqrt(np.max(energy[882:]-energy[:-882])/882)
    a = np.tanh((.515 if hit else .386)*a/ms20)
    # Roll off the subsonic bias left by asymmetric impacts.
    if hit:
        f = np.fft.rfftfreq(2*len(t))
        pole = np.exp(-TAU*26/SR)
        z = np.exp(-1j*TAU*f)
        h = (1-z)/(1-pole*z)
        a = np.fft.irfft(np.fft.rfft(a, 2*len(t), axis=0)*h[:, None], axis=0)[:len(t)]
        a *= ramp((t[-1]-t)/.018)[:, None]
    return a*(10**(peak/20)/np.max(np.abs(a)))


EFFECTS = {
    'pole-air': (.4, [1.0, 1.11, .91]),
    'maul-air': (.7, [.97, 1.07, 1]),
    'pole-bite': (.45, [1.01, .93, 1.085]),
    'maul-bite': (.7, [1.025, .95, 1.065]),
    'small-hammer-air': (.35, [.99, .91, 1.105]),
    'spike-thrown': (.4, [1.]),
}


def write(path, signal):
    with wave.open(str(path)+'.wav', 'wb') as f:
        f.setparams((2, 2, SR, 0, 'NONE', 'NONE'))
        assert np.max(np.abs(signal)) < 1
        f.writeframes(np.rint(32767*signal).astype('<i2').tobytes())


def foley(out):
    for kind, (length, pitches) in EFFECTS.items():
        for i, pitch in enumerate(pitches):
            write(out / (kind+str(i+1)), effect(kind, length, pitch, i))


# Instruments. A stopped viol and a short, double-strung wooden lute share
# a few body resonances. The player moves the point of contact on each note.
def pitch(note):
    semi = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}[note[0]]
    semi += note.count('#')-note.count('b')
    return 440*2**((12*(int(note[-1])-4)+semi-9)/12)


def bridge(hz, low):
    peaks = [(112, .25, .50), (221, .18, .62), (375, .14, .56),
             (690, .26, .27), (1210, .16, .42), (2180, .27, .33)]
    f = hz*(1.14 if low else .85)
    return .64 + sum(g*np.exp(-.5*(np.log2(f/c)/w)**2) for c,w,g in peaks)


def pluck(freq, held, paired, mute):
    # Two polarizations of the string die away at different rates. Upper
    # partials stretch with stiffness and are damped first by the wood.
    life = (235/freq)**.21 * (.43 if mute else 1.)
    release = .085 if mute else .19
    t = clock(min(held+release, 3.05*life))
    y = np.zeros_like(t)
    pos = rand(.136, .237)
    # Bass courses carry a thinner octave string. Keep the second
    # string close to a whole cycle behind so the pair speaks in mono.
    rub = max(1, round(rand(.003, .007)*freq))/freq
    octave = freq < 250
    for course in range(1+int(paired)):
        u = np.maximum(t-course*rub, 0)
        f = freq*2**((rand(-2, 2)+course*rand(3, 6))/1200)
        if course and octave:
            f *= 2
        phase = TAU*f*(u+.00038*(1-np.exp(-u/.05))+.00006*np.sin(10*u))
        stiff = rand(.000045, .000135)
        s = np.zeros_like(t)
        weights = 0.
        for h in range(1, min(25, int(6500/f))+1):
            amp = np.sin(np.pi*h*pos)*bridge(h*f, f<150)*rand(.83, 1.14)
            amp *= np.exp(-h*f/(2350 if mute else 4700))/h**1.34
            tau = life*rand(.86, 1.12)*1.02/(1+.24*h+.00031*h*f)
            ph = h*(1+stiff*h*h)**.5
            s += amp*np.cos(phase*ph+rand(-.34, .34))*np.exp(-u/tau)
            weights += amp**2
        y += s*ramp(u/.0027)*((.43 if octave else .56)**course)/np.sqrt(weights)
    if paired:
        # Level the pluck, keeping the player's accents in the score.
        attack = y[:int(.29*SR)]
        y *= np.clip((.62/np.sqrt(np.mean(attack**2)))**.68, .74, 1.21)
    # The nail, the air in the box, and finally the finger lifting.
    y += .158*grain(t, 1760)*pulse(t, 0, .014, .0011)
    y += .18*modes(t, .0004, 141, .036, [(1, 1), (1.82, .56), (3.11, .38)])
    y += .034*grain(t, 860)*pulse(t, held-.016, .022, .006)
    return y*ramp((t[-1]-t)/release)


def bow(freq, held):
    t = clock(held+.25)
    # Small, aperiodic changes in finger pressure and speed. The player
    # leans into longer notes, relaxing vibrato before lifting the bow.
    low = freq < 140
    rate = rand(4.3, 5.36)
    vib = np.sin(TAU*rate*t+.24*drift(t, 4)+rand(0, TAU))
    cents = rand(-3, 2)+1.8*drift(t, 6)+.63*drift(t, 56)
    cents -= rand(7, 24)*np.exp(-t/.046)
    cents += (4 if low else 12)*vib*ramp((t-.105)/.41)*ramp((held-t)/.32)
    phase = TAU*freq/SR*np.cumsum(2**(cents/1200))
    hair = grain(t, 1220 if low else 1710)
    force = .94+.073*drift(t, 4)+.024*drift(t, 29)
    # Lean toward the middle of the down-bow, leave space at the change.
    force *= .91+.14*bump(t, .38*held, .23*held, .31*held)
    bright = .53*force+.37*bump(t, .13, .087, .33)+.11*drift(t, 9)
    y = np.zeros_like(t)
    weights = 0.
    frac = rand(.073, .132)
    for h in range(1, min(28, int(6200/freq))+1):
        g = bridge(freq*h, low)*rand(.78, 1.2)*(.84 if h == 1 else 1.)
        g *= (.7+.3*np.cos(TAU*frac*h))*np.exp(-h*freq/2920)/h**.88
        s = np.sin(phase*h+rand(-.65, .65)+.004*h*hair)
        y += g*s*(1+min(h*.12, 1)*(bright-.57))
        weights += g*g
    y = force*y/np.sqrt(weights)+(.021+.043*np.exp(-t/.14))*hair+.038*grain(t, 490)
    attack = rand(.112, .215) if low else rand(.064, .133)
    env = ramp(t/attack)*ramp((t[-1]-t)/.34)*(.77+.23*np.sin(np.pi*t/t[-1]))
    return y*env


def skin(rim):
    t = clock(.63)
    f = rand(145, 164) if rim else rand(79, 86)
    y = modes(t, 0, f, .079 if rim else .126,
              [(1, .86), (1.55, .53), (2.11, .44), (2.87, .26), (3.7, .19)], .16)
    y += .21*grain(t, 730 if rim else 363)*pulse(t, 0, .047, .004)
    return y*ramp((t[-1]-t)/.053)


class Score:
    def __init__(self, bpm, beats, bars):
        self.beats = beats
        self.bars = bars
        self.eighth = 30/bpm
        seconds = self.eighth*2*beats*bars
        self.info = dict(bpm=bpm, beats_per_bar=beats, bars=bars, seconds=round(seconds, 8))
        self.audio = np.zeros((round(seconds*SR), 2))
        # Ensemble rubato is common to all players. Bar zero stays fixed.
        self.lean = rng.normal(0, .016, bars+1)
        self.lean[[0, -1]] = 0

    def put(self, bar, pos, y, level, pan, offset=0):
        u = bar+pos/(2*self.beats)
        t = u*self.beats*2*self.eighth+offset+rand(-.009, .009)
        t += np.interp(u, np.arange(self.bars+1), self.lean)
        n = len(self.audio)
        i = round(t*SR) % n
        pan += rand(-.031, .031)
        voice = (level*rand(.94, 1.05))*y[:, None]*np.sqrt([1-pan, 1+pan])
        length = min(n-i, len(y))
        self.audio[i:i+length] += voice[:length]
        if length < len(y):
            self.audio[:len(y)-length] += voice[length:]

    def sing(self, bar, line, level, bowed=False, pan=.08):
        # Final digit counts eighth notes. A dash is a rest.
        pos = 0
        for token in line.split():
            length = int(token[-1])
            note = token[:-1]
            if note != '-':
                dur = length*self.eighth
                gain = level*(1 if pos == 0 else (.76 if length == 1 else .92))
                if bowed:
                    self.put(bar, pos, bow(pitch(note), dur-.052), gain, pan, -.049)
                else:
                    self.put(bar, pos, pluck(pitch(note), dur*.92, True, False),
                             gain, pan, .019)
            pos += length
        assert pos == self.beats*2, (bar, line)

    def hand(self, bar, chord, pattern, level):
        # Index into the voicing from the bass up. Dots leave strings ringing.
        for pos, key in enumerate(pattern):
            if key == '.':
                continue
            j = int(key)
            mute = pos % 3 == 2 or (self.beats == 4 and pos not in (0, 3, 6))
            if self.beats == 4 and bar == self.bars-1 and pos == 5:
                mute = False
            dur = self.eighth*(1.1 if mute else (3.6 if j == 0 else 2.4))
            gain = level*(1.07 if j == 0 else (.62 if mute else .8))
            self.put(bar, pos, pluck(pitch(chord[j]), dur, False, mute), gain,
                     -.09 if j == 0 else -.32, .013*(pos % 2))

    def ground(self, bar, chord, length, level, pos=0):
        self.put(bar, pos, bow(pitch(chord[0]), self.eighth*length-.15),
                 level, .066, -.062)


# Hemp. Three eight-bar phrases. A falling third, one step down, then
# the awkward reach from E to Bb and the small release onto A.
HEMP = [
    ('D2 A2 D3 F3',  '0..132', 'A43 F41 E42'),
    ('Bb1 F2 D3 A3', '0.2.13', 'Bb42 A43 -1'),
    ('G2 D3 G3 Bb3', '0.13.1', 'G43 F41 D42'),
    ('A1 E2 G3 C#3', '0.12.1', 'E44 -1 C#41'),
    ('F2 A2 D3 F3',  '0..231', 'A43 F41 E42'),
    ('E2 G2 C3 G3',  '0.13.2', 'G42 E42 C42'),
    ('Bb1 F2 A2 D3', '0.13.2', 'D43 E41 F42'),
    ('A1 E2 G3 C#3', '0.2.31', 'E42 D41 C#42 -1'),
    ('G2 D3 G3 Bb3', '.1..32', 'D43 Bb31 C42'),
    ('F2 A2 D3 A3',  '0..23.', 'A34 -1 G31'),
    ('Eb2 Bb2 G3 D3','..12.3', 'G33 Bb31 A32'),
    ('C2 G2 C3 E3',  '0.3.12', 'E44 -1 C41'),
    ('Bb1 F2 D3 F3', '0..1.2', 'F43 D41 C42'),
    ('G2 D3 G3 Bb3', '.1.32.', 'Bb33 G31 A32'),
    ('A1 E2 G3 D3',  '0.12.1', 'D42 C42 A32'),
    ('A1 E2 A2 C#3', '...321', 'C#44 -1 E41'),
    ('D2 A2 D3 F3',  '0..132', 'A43 F41 E42'),
    ('Bb1 F2 D3 A3', '0.2.1.', 'Bb42 A43 D51'),
    ('F2 C3 A3 F3',  '0..132', 'C53 G41 A42'),
    ('E2 G2 C3 G3',  '0.13.2', 'G42 E43 -1'),
    ('G2 D3 G3 Bb3', '0..132', 'Bb43 A41 F42'),
    ('A1 D3 F3 A3',  '.1.2..', 'E42 F41 D43'),
    ('Bb1 F2 A2 D3', '0.1.32', 'C42 D42 A32'),
    ('A1 E2 G3 C#3', '0.1.3.', 'C#43 E41 -2')
]


def hemp():
    score = Score(60, 3, len(HEMP))
    for b, (notes, pattern, tune) in enumerate(HEMP):
        chord = notes.split()
        lift = [1, .92, .96, .86, 1.04, .95, .95, .83][b%8]
        inside = 8 <= b < 16
        score.sing(b, tune, lift*(.61 if inside else .87), inside, .21 if inside else .06)
        score.hand(b, chord, pattern, .49 if inside else .44)
        if b in (0, 2, 4, 5, 6, 7, 8, 10, 12, 13, 14, 16, 17, 18, 19, 20, 21, 23):
            score.ground(b, chord, 5.8 if b%4 != 3 else 4, .39 if inside else .51)
        if b == 3:
            score.ground(b, chord, 3.6, .29, 2)
        if b in (9, 11, 13, 15):
            score.sing(b, {9:'-3 F41 E42', 11:'-3 G41 E42', 13:'-2 D43 C41',
                           15:'-3 A31 E42'}[b], .44, pan=-.18)
        if b in (17, 18, 19, 20, 21, 22):
            score.sing(b, ['D36', 'F34 E32', 'G36', 'D36', 'A34 F32', 'F36'][b-17],
                       .29, True, .34)
    return score


# Lead. The low course and skin divide four beats into 3 + 3 + 2.
# Take a foot away under the held notes and let the high part answer late.
LEAD = [
    ('D2 A2 D3 F3',  '0..1..20', 'A33 F31 E32 -2',   'X..x..o.'),
    ('D2 Bb2 D3 F3', '0..2.10.', 'Bb32 A34 -2',      'X..o..x.'),
    ('D2 G2 Bb2 D3', '0.13..10', 'G33 F31 D32 F32',  'X..x..o.'),
    ('C2 G2 C3 E3',  '0..1.32.', 'E34 -2 C32',       'X....o..'),
    ('D2 A2 D3 F3',  '0..1..20', 'A33 F31 E32 D32',  'X..x..o.'),
    ('Bb1 F2 D3 F3', '0..1.32.', 'Bb32 A33 -1 F32',  'X..o.x..'),
    ('G2 D3 G3 Bb3', '0..1..31', 'D43 C41 Bb32 G32', 'X..x..o.'),
    ('A1 E2 A2 C#3', '0..2.31.', 'A35 -3',           'X.....o.'),
    ('F2 C3 F3 A3',  '0..1..21', 'C43 A31 G32 F32',  'X..o..x.'),
    ('E2 G2 C3 G3',  '0..2.10.', 'E34 G32 C42',      'X..x..o.'),
    ('D2 A2 D3 F3',  '0.12..31', 'A33 F31 E32 -2',   'X..o.x..'),
    ('Bb1 F2 A2 D3', '0..3..10', 'Bb32 A34 D42',     'X..x..o.'),
    ('G2 D3 G3 Bb3', '0..1.32.', 'F43 E41 D43 C41',  'X..o..x.'),
    ('Eb2 Bb2 G3 D3','0..1..21', 'Bb34 G32 F32',     'X..x..o.'),
    ('A1 E2 G3 D3',  '0..2..13', 'E33 G31 A32 D42',  'X..o.x..'),
    ('A1 E2 G3 C#3', '0..1....', 'C#45 -3',          'X.......'),
    ('D2 A2 D3 F3',  '0..1..20', 'A43 F41 E42 -2',   'X..x..o.'),
    ('Bb1 F2 D3 A3', '0..2.10.', 'Bb42 A44 F42',     'X..o.x..'),
    ('G2 D3 G3 Bb3', '0.13..10', 'G43 F41 D42 E42',  'X..x..o.'),
    ('C2 G2 C3 E3',  '0..1.32.', 'C44 -2 G32',       'X....o..'),
    ('F2 A2 D3 F3',  '0..2..10', 'A43 F41 E42 D42',  'X..x..o.'),
    ('Eb2 Bb2 G3 D3','0..1..21', 'Bb43 G41 F42 Eb42','X..o..x.'),
    ('D2 A2 D3 F3',  '0..1.32.', 'D44 A32 F32',      'X..x..o.'),
    ('A1 E2 G3 C#3', '0..2.1.1', 'E33 C#31 -4',      'X..o...o')
]


def lead():
    score = Score(75, 4, len(LEAD))
    for b, (notes, pattern, tune, drum) in enumerate(LEAD):
        chord = notes.split()
        inside = 8 <= b < 16
        lift = [1, .94, .97, .87, 1.05, .98, 1, .81][b%8]
        level = (.60 if inside else (.90 if b < 8 else .83))
        score.sing(b, tune, lift*level, inside)
        score.hand(b, chord, pattern, .60)
        if b not in (3, 7, 11, 15, 19, 23):
            score.ground(b, chord, 5.75 if b%2 else 7.9, .53)
        for j, strike in enumerate(drum):
            if strike != '.':
                score.put(b, j, skin(strike == 'o'), {'X': .56, 'x': .38, 'o': .255}[strike],
                          .18 if strike == 'o' else -.04, .012)
        if b in (1, 3, 5, 7, 9, 11, 13, 15):
            line = ['-5 D42 A31', '-4 G42 E42', '-5 F42 D41', '-5 C#42 E41',
                    '-5 E41 C42', '-4 F43 E41', '-5 G42 D41', '-5 E41 F41 E41'][b//2]
            score.sing(b, line, .43, pan=.32)
        if b >= 16:
            line = ['-3 D35', 'F34 D34', 'Bb24 D34', 'E36 -2',
                    'A34 F34', 'G35 Bb23', 'A25 D33', 'E35 -3'][b-16]
            score.sing(b, line, .32, True, .27)
    return score


def chamber(a):
    # Short reflections off two stone walls. Circular convolution also
    # returns the decay of the last bar underneath the first downbeat.
    n = len(a)
    f = np.fft.rfftfreq(n, 1/SR)
    mono = np.fft.rfft(a.mean(axis=1))
    for ch in range(2):
        t = clock(.515)
        h = grain(t, 710, 1.6)*np.exp(-t/.083)*ramp((t-.022)/.04)*ramp((.515-t)/.04)
        h *= .104/np.linalg.norm(h)
        for d, gain in zip([.009+.005*ch, .019-.003*ch, .028+.003*ch, .043-.004*ch],
                           [.116, -.074, .059, .043]):
            h[int(SR*d)] += gain
        a[:, ch] += np.fft.irfft(mono*np.fft.rfft(h, n)/(1+(f/4900)**2), n)
    return a


def loudness(a):
    # BS.1770 K weighting at 44.1 kHz, in the frequency domain so the
    # filtering has no startup transient. 400 ms blocks, 75% overlap.
    n = len(a)
    z = np.exp(-1j*TAU*np.fft.rfftfreq(n))
    h = (1.53084123-2.65097999*z+1.16907908*z*z)/(1-1.66365511*z+.71259543*z*z)
    h *= (1-2*z+z*z)/(1-1.98916967*z+.98919904*z*z)
    e = np.zeros(n)
    for ch in range(2):
        e += np.fft.irfft(np.fft.rfft(a[:, ch])*h, n)**2
    sums = np.cumsum(np.r_[0., e])[::4410]
    blocks = (sums[4:]-sums[:-4])/17640
    return -.691+10*np.log10(np.mean(blocks[blocks > blocks.mean()*.1]))


def mix(score):
    a = chamber(score.audio)
    a *= 10**((-18-loudness(a))/20)
    a = .79*np.tanh(a/.79)
    return a*10**((-18-loudness(a))/20)


def render(folder):
    folder.mkdir(exist_ok=True, parents=True)
    global rng
    rng = np.random.default_rng(SEED)
    foley(folder)
    info = {}
    for index, piece in enumerate([hemp, lead]):
        rng = np.random.default_rng(SEED+index+1)
        score = piece()
        info[piece.__name__] = score.info
        write(folder/piece.__name__, mix(score))
    (folder/'music.json').write_text(json.dumps(info, indent=2)+'\n')


if __name__ == '__main__':
    render(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
