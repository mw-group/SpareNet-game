#!/opt/homebrew/bin/python3
"""Answer Isle. All oscillators, instruments, spaces and scores live here."""
import json
import re
import subprocess
import sys
import time
import wave
from pathlib import Path

import numpy as np

SR = 44100
FF = '/opt/homebrew/bin/ffmpeg'
TAU = 2 * np.pi
SEED = 22031974
rng = np.random.default_rng(SEED)
u = rng.uniform
SCORES = dict(isle=dict(bpm=80, beats_per_bar=4, bars=40, seconds=120),
              title=dict(bpm=72, beats_per_bar=4, bars=18, seconds=60))


def frames(sec):
    return round(sec * SR)


def clock(d):
    return np.arange(frames(d)) / SR


def pitch(note):
    if isinstance(note, str):
        note = (12 * (1 + int(note[-1])) +
                dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)[note[0]]
                + note.count('#') - note.count('b'))
    return 440 * 2 ** ((note - 69) / 12)


def rms(x):
    return np.sqrt(np.mean(x*x) + 1.e-20)


def gain(d):
    return 10 ** (d / 20)


def phase(freq):
    return (TAU / SR) * np.cumsum(freq)


def line(t, *points):
    return np.interp(t, points[::2], points[1::2])


def ease(x):
    a = np.clip(x, 0, 1)
    return a*a*(3 - 2*a)


def edge(t, a=.001, r=.01):
    return ease(t/a) * ease((t[-1]-t)/r)


def air(t, lo, hi, slope=0):
    """Band of random pressure, also periodic at the edges for the sea."""
    n = len(t)
    # Pad odd-sized grains to avoid large prime FFTs. Keep the sea circular.
    size = n if n == 12*SR else (1 << (n-1).bit_length())
    f = np.fft.rfftfreq(size, 1/SR)
    w = 1 / np.sqrt((1 + (lo / (f+1))**6) * (1 + (f/hi)**8))
    w *= (f+40)**float(slope)
    w[0] = 0
    x = np.fft.irfft(np.fft.rfft(rng.standard_normal(size))*w)[:n]
    return x/rms(x)


def wander(t, speed):
    p = np.linspace(0, t[-1], max(3, int(t[-1]*speed)+2))
    return np.interp(t, p, rng.standard_normal(len(p)))


def modes(t, f, table, attack=.0015, split=0):
    """Damped normal modes. Tuples give frequency ratio, strength and e-fold time."""
    x = np.zeros_like(t)
    for k, a, decay in table:
        if f*k > 16800:
            continue
        b = TAU * f*k*t
        y = np.sin(b + u(-.55, .55))
        if split:
            y = .64*y + .36*np.sin(b*(1+split*u(.55, 1.4)) + u(-.55, .55))
        x += a*y*np.exp(-t/decay)
    return x*edge(t, attack, min(t[-1]*.28, .12))


def space(x, length, amount, color, wrap):
    """Convolve in blocks. Reflections arrive from different sides of the listener."""
    t = clock(length)
    tail = np.zeros((len(x)+len(t), 2))
    for side in (0, 1):
        h = np.zeros_like(t)
        for low, high, start, amp in [(144, 910, .035, .39), (730, color, .023, .49),
                                       (color, color*1.8, .021, .15)]:
            h += amp*air(t, low, high)*np.exp(-t/length*(5+high*.00065))*ease((t-start)/.06)
        h *= edge(t, .001, length*.1)
        h *= .47/np.linalg.norm(h)
        for ms, g in zip((13, 24, 32, 47, 64, 85, 111), (.33,.28,.23,-.18,.15,-.12,.09)):
            delay = frames(ms*.001*u(.84, 1.14))
            if delay < len(h):
                h[delay] += g
        n = 1 << (len(h)*2-1).bit_length()
        step = n - len(h) + 1
        H = np.fft.rfft(h, n)
        for i in range(0, len(x), step):
            dry = x[i:i+step]
            z = np.fft.irfft(np.fft.rfft(.74*dry[:, side]+.26*dry[:, 1-side], n)*H)
            section = tail[i:i+n, side]
            section += z[:len(section)]
    x += amount*tail[:len(x)]
    if wrap:
        x[:len(t)] += amount*tail[len(x):]


class Scene:
    def __init__(self, duration, loop=False):
        self.d = duration
        self.loop = loop
        self.x = np.zeros((frames(duration), 2))

    def put(self, at, sound, volume=1, pan=0):
        i = frames(at)
        if self.loop:
            i %= len(self.x)
        s = volume*sound
        for ch, v in enumerate((1-pan, 1+pan)):
            y = s*np.sqrt(v)
            n = min(len(y), len(self.x)-i)
            if n > 0:
                self.x[i:i+n, ch] += y[:n]
            if self.loop and n < len(y):
                self.x[:len(y)-n, ch] += y[n:]

    def room(self, length=.45, amount=.16, color=3100):
        space(self.x, length, amount, color, self.loop)

    def write(self, name, level, fade=.018):
        if not self.loop:
            t = clock(self.d)
            self.x *= edge(t, .00065, fade)[:, None]
        x = master(self.x, name, level)
        with wave.open(str(folder/(name+'.wav')), 'wb') as w:
            w.setparams((2, 2, SR, 0, 'NONE', 'NONE'))
            for i in range(0, len(x), SR*2):
                a = x[i:i+SR*2]
                dither = rng.random(a.shape)-rng.random(a.shape)
                w.writeframesraw(np.rint(a*32767 + dither).astype('<i2').tobytes())


def measure(x):
    p = subprocess.run([FF, '-hide_banner', '-nostats', '-f', 'f32le', '-ar', str(SR),
                        '-ac', '2', '-i', '-', '-af', 'ebur128=peak=true:framelog=verbose',
                        '-f', 'null', '-'], input=x.astype('<f4').tobytes(),
                       stderr=subprocess.PIPE, check=True)
    return [float(re.findall(k + r':\s*(-?[.0-9]+)', p.stderr.decode())[-1])
            for k in ('I', 'Peak')]


def impact_level(x):
    # K-weighting, evaluated as a transfer function. Blend body with the
    # strongest 160 ms so a ringing tail doesn't inflate the initial blow.
    z = np.exp(-1j*TAU*np.fft.rfftfreq(len(x)))
    h = ((1.53084123 - 2.65098*z + 1.16907908*z*z)/(1 - 1.66365511*z + .71259543*z*z)
         * (1-z)**2/(1 - 1.98916967*z + .98919904*z*z))
    y = np.fft.irfft(np.fft.rfft(x, axis=0)*h[:, None], n=len(x), axis=0)
    power = np.sum(y*y, axis=1)
    p = np.cumsum(np.r_[0., power])
    n = min(frames(.16), len(x))
    return -.691 + 10*np.log10(.64*np.max(p[n:]-p[:-n])/n + .36*power.mean())


def master(x, name, target):
    if name in SCORES:
        # Slow stereo-linked gain riding, including the wrap between phrases.
        power = (x*x).reshape(-1, 441*2).mean(1)
        w = np.hanning(77)
        avg = np.convolve(np.pad(power, 38, mode='wrap'), w/w.sum(), 'valid')
        ride = (avg/power.mean()+.35)**(-.19)
        grid = np.arange(len(ride))*441+220
        x *= np.interp(np.arange(len(x)), grid, ride, period=len(x))[:, None]
        level, _ = measure(x)
        x *= gain(target-level)
        x = .87*np.tanh(x/.87)
        level, peak = measure(x)
        print(name, 'bus', level, 'LUFS', peak, 'dBTP', flush=True)
        return x*gain(min(target-level, -1.9-peak))
    x = x*gain(target-impact_level(x))
    return .78*np.tanh(x/.78)


# The little upright, a gut-strung guitar and a plucked double bass.
# Each string has two decay rates, pitch relaxation and a bridge response.
def string(kind, f, hold, strength):
    piano = kind == 'p'
    bass = kind == 'b'
    decay = (1.85 if piano else 1.14 if bass else .96)*(250/f)**.29
    attack = (.008 if piano else .004 if bass else .0028)*u(.82, 1.21)
    release = .23 if piano else .125
    t = clock(min(hold+release*5, decay*6))
    gate = np.exp(-np.maximum(0, t-hold)/release)*edge(t, attack, .09)
    pos = u(.109, .134) if piano else u(.18, .265) if bass else u(.125, .215)
    stiffness = (.00023*(f/330)**.6 if piano else .000051 if bass else .000029)
    a = TAU*f*(t + (1-np.exp(-t/.04))*(.000043 if piano else .000175))
    x = np.zeros_like(t)
    detune = u(.0009, .00165) if piano else .00056
    for i in range(1, min(21, int(13200/f)+1)):
        hz = f*i
        # Strike position, loss at the felt, and the low soundboard resonances.
        coeff = np.sin(i*np.pi*pos)/np.sin(np.pi*pos)
        coeff /= i**(1.26 if piano else 1.18 if bass else 1.03)
        coeff *= np.exp(-(hz-f)/((1990 if piano else 2990)*(.57+.58*strength)))
        coeff *= (.85 + .26*np.cos(hz*.017) + .34*np.exp(-((hz-440)/145)**2))
        coeff *= u(.91, 1.09)
        tau = decay/(1+.31*(i-1)**1.27)
        theta = i*np.sqrt(1+stiffness*(i*i-1))*a + u(-.18, .18)
        main = np.sin(theta)
        if piano and i <= 9:
            main = .55*main + .26*np.sin(theta*(1+detune)) + .19*np.sin(theta*(1-detune*.79))
        fast = .34 if piano else .47
        x += coeff * main * ((1-fast)*np.exp(-t/tau) + fast*np.exp(-t*5.7/tau))
    x *= gate
    short = clock(min(t[-1], .21))
    body = modes(short, 92 if bass else 119 if piano else 101,
                 [(1,.42,.047),(1.96,.47,.034),(3.9,.27,.017),(6.7,.13,.012)], attack)
    touch = air(short, 390, 2460 if piano else 4850, -.36)
    x[:len(short)] += (.16*body + (.082 if piano else .114)*touch*np.exp(-short/.012)
                       * edge(short, attack*.45))
    # Lifting a finger catches the winding. On the piano an unpitched
    # felt return is audible just behind the end of a held note.
    if not bass and hold > .46:
        start = frames(hold)
        m = min(len(x)-start, frames(.109))
        if m > 0:
            local = short[:m]
            release_noise = touch[:m][::-1].copy()
            if piano:
                release_noise = .014*release_noise + .031*body[:m]
            else:
                slide = TAU*(1160*local+3600*local**2)
                rub = np.sin(slide)+.43*np.sin(2.03*slide)
                release_noise = .024*release_noise + .013*rub
            x[start:start+m] += release_noise*edge(local,.016,.085)*np.exp(-local/.047)
    return x * (280/f)**.145 * (.94 if piano else .82 if bass else .92)


def wind(kind, f, hold):
    flute = kind == 'f'
    release = .24 if flute else .46
    t = clock(hold+release)
    vib = np.sin(TAU*u(4.68, 5.31)*t + u(0, 6) + .12*wander(t, 6))
    pressure = .055*wander(t, 7)+.024*wander(t, 25)+.028*vib
    env = edge(t, min(hold*.56, u(.065,.13) if flute else .29), release)
    env *= 1+pressure
    bend = .0027*vib*ease((t-.1)/.4) + .00075*wander(t, 12)
    a = phase(f*(1 + bend - (.014 if flute else .006)*np.exp(-t/.04)))
    y = np.zeros_like(t)
    spectrum = [1,.29,.113,.059,.024,.02,.008] if flute else [1,.35,.44,.137,.15,.098,.09,.05,.025]
    for i, amp in enumerate(spectrum, 1):
        b = i*a + u(-.22, .22)
        y += amp*(1+pressure*.23*i)*(np.sin(b) if flute else .65*np.sin(b)+.35*np.sin(b*1.0036))
    y += air(t, 900, 5100, -.37)*(.047 if flute else .017)*(1+2*np.exp(-t/.08))
    y += air(t, f*.92, f*1.09)*.048
    return y*env*(.61 if flute else .49)


class Player(Scene):
    def __init__(self, name):
        meta = SCORES[name]
        super().__init__(meta['seconds'], True)
        self.beat = 60/meta['bpm']
        self.solo = name == 'title'
        self.bar = 0

    def play(self, kind, beat, note, dur, amp, pan=None):
        f = pitch(note)*2**(rng.normal(0, 1.5)/1200)
        at = (self.bar*4 + beat)*self.beat
        # A little weight on the back of each beat.
        at += .025*np.sin(np.pi*beat)**2 + u(-.013,.013)
        if pan is None:
            pan = dict(g=-.34, b=-.04, f=.16, r=.29, p=.095+.17*np.log2(f/330))[kind]
        hold = self.beat*dur*u(.965, 1.038)
        amp *= u(.93, 1.065)
        y = string(kind, f, hold, amp) if kind in 'pgb' else wind(kind, f, hold)
        self.put(at, y, amp, np.clip(pan+u(-.037, .037), -.62, .62))

    def melody(self, kind, notes, amp=1.):
        # Entries are beat / pitch / length / accent. Rests belong to the score.
        for word in notes.split():
            b, n, d, *a = word.split('/')
            self.play(kind, float(b), n, float(d), amp*(float(a[0]) if a else 1.))

    def backing(self, harmony, figure):
        bass, *v = CHORD[harmony].split()
        if figure != '_':
            self.play('p' if self.solo or figure in 'iq' else 'b', 0, bass,
                      3.65 if figure in 'siq' else 2.26, .49 if self.solo else .54)
        if figure in '_s':
            return
        if figure in 'iq':
            for j in range(3):
                self.play('p', [.14,.69,1.52][j] if figure == 'i' else [.26,.32,.38][j],
                          v[j], 3.64-j*.32, [.32,.39,.29][j])
            return
        # Thumb and two fingers, sometimes catching two strings together.
        for b, j, a in PATTERNS[figure]:
            self.play('g', b, v[j], min(1.87, 4.06-b), a)
        if figure in 'cd':
            self.play('b', 2.55 if figure == 'c' else 3, v[0], .74, .29)
        if figure in 'bde':
            t = clock(.165)
            for at in ([1, 3] if figure == 'd' else [2.5]):
                y = air(t, 1300, 6900, -.28)*edge(t, .028, .118)*np.exp(-t/.076)
                self.put(self.beat*(4*self.bar+at)-.02, y, .028, -.34)

    def section(self, bar, chords, fingers):
        for j, (h, pattern) in enumerate(zip(chords.split(), fingers, strict=True)):
            self.bar = bar+j
            self.backing(h, pattern)
        self.bar = bar

    def reed(self, bar, notes, beats=3.28, volume=.12):
        self.bar = bar
        for i, n in enumerate(notes.split()):
            self.play('r', i*.09, n, beats, volume, .29-i*.46)


# Voicings are written from the bass up. The top two lines move independently.
CHORD = {
    'F':'F2 C3 A3 C4 G4', 'F6':'F2 C3 A3 D4 G4', 'FA':'A2 F3 A3 C4 E4',
    'FC':'C3 F3 A3 C4 F4', 'FM':'F2 C3 A3 C4 E4', 'C':'C3 G3 C4 E4 G4',
    'CE':'E2 C3 G3 C4 E4', 'Cs':'C2 G3 Bb3 D4 F4', 'C7':'C2 G3 Bb3 E4 G4',
    'D':'D2 A3 C4 F4 A4', 'D9':'D2 F3 A3 C4 E4', 'A':'A2 E3 G3 C4 E4',
    'A7':'C#3 E3 G3 Bb3 E4', 'Bb':'Bb2 F3 A3 D4 F4', 'Bb6':'Bb2 F3 G3 D4 F4',
    'G':'G2 D3 Bb3 D4 F4', 'G9':'G2 F3 Bb3 D4 A4', 'G7':'G2 D3 B3 D4 F4',
    'Bbm':'Bb2 F3 Ab3 Db4 F4', 'Bm6':'Bb2 F3 G3 Db4 F4', 'Eb':'Eb2 Bb3 D4 G4 Bb4',
}
PATTERNS = {
    'a':[(.5,0,.42),(1,1,.48),(1.54,2,.33),(2.98,1,.35)],
    'b':[(.02,0,.35),(.53,2,.45),(1.5,1,.38),(2.45,3,.33),(3.5,2,.31)],
    'c':[(.45,1,.42),(.51,2,.37),(1.49,0,.37),(2,2,.46),(3.48,1,.32)],
    'd':[(.48,0,.4),(1,2,.44),(1.04,1,.38),(2.5,1,.42),(2.55,3,.36),(3.46,2,.32)],
    'e':[(0,0,.37),(.08,1,.4),(.17,2,.38),(2.45,1,.37)],
    'l':[(.66,1,.36),(1.65,2,.39),(2.47,3,.26)],
}

QUESTION = '0/C5/.88/.87 1/E5/1.39 2.5/D5/.64/.78 3.5/A4/1/.81 5/G4/.45/.63 5.5/A4/.55/.74 6/F4/1.69/.86'


def island():
    s = Player('isle')
    # Morning. The first phrase rocks across the bar line.
    s.section(0, 'FM Bb6 D9 A Bb FA G Cs', 'alaebalc')
    s.melody('p', QUESTION)
    s.melody('p', '9/A4/.44/.7 9.5/C5/.48/.76 10/E5/1.55/.96 12/G5/1.17 13.5/E5/.49/.75 14/C5/1.06/.84')
    s.melody('p', '16/D5/1.58 18/C5/.55/.78 18.75/A4/.61/.67 19.5/F4/1.34/.8 22/G4/.84/.65 23/A4/.51/.72 24/Bb4/1.18 25.5/A4/.56/.74 26/G4/2.54/.91')
    s.melody('g', '29/D4/.83 30/E4/.55/.9 30.5/G4/.85/.8', .49)

    # Along the pier. Wind takes the longer notes, the keys fill the silences.
    s.section(8, 'D A Bb F G9 D9 G7 C7', 'ebcdabcd')
    s.melody('f', '.45/A4/1.13 2/F5/1.58 4/E5/.79 5/C5/1.85/.89 7.5/A4/.34/.67 8/Bb4/1.33 9.5/D5/.8 10.5/C5/2.61/.91', .67)
    s.melody('p', '3/A3/.6 3.5/C4/1 6.5/E4/.67 7/G4/.6 13/F4/.72 14/A4/.46 14.5/C5/.46 15/D5/.67', .63)
    s.melody('f', '16/F5/1.32 17.5/D5/.69/.9 18.5/A4/1.47/.79 21/C5/.48/.85 21.5/A4/.41/.7 22/F4/1.36 24/G4/2.06 26/B4/.79 27/D5/.62/.85 28/E5/1.56', .65)
    s.melody('p', '29.48/Bb4/.43 30/G4/.58 30.52/E4/.83', .65)
    s.reed(14, 'B3 F4')
    s.reed(15, 'Bb3 E4')

    # Same question, this time from just behind the player.
    s.section(16, 'FA Bb D9 A7 D G7 G9 C', 'cdabdebl')
    s.melody('g', QUESTION, 1.05)
    s.melody('p', '.08/A3/2 .18/E4/2 4.18/D4/1.6 4.25/A3/1.6 7.52/C4/.6', .34)
    s.melody('p', '8.5/A4/.44/.81 9/C5/.76 10/E5/1.25 11.52/F5/.43/.64 12/E5/.92 13/C#5/1.47/.79 15/A4/.42/.71 15.5/C#5/.4/.72 16/D5/1.84 18/A4/.76/.72 19/F4/.7/.7 20/G4/1.47 21.5/B4/.5/.79 22/D5/1.57/.88 24/Bb4/.95 25/A4/.45/.74 25.5/G4/1.58/.86 28/E4/2.55/.72', .9)
    s.melody('g', '29.5/C4/.41 30/D4/.68 31/E4/.6', .47)

    # The shadow of an old song. A borrowed minor subdominant.
    s.section(24, 'Bb Bm6 FA D9 Eb Bb G Cs', 'iqlaeais')
    s.melody('p', '.5/F4/1.1 2/D5/1.89 4/Db5/2.45 7/G4/.72/.62 8/A4/2.23 10/C5/.61/.71 11/G4/.5/.65 11.5/A4/.46/.81 12/F4/2.4', .83)
    s.melody('f', '6/Bb4/1.08 8/C5/1.55 10/E5/1.5 12/D5/2.11', .38)
    s.melody('p', '16/G4/1.5 17.5/Bb4/.55 18/D5/1.32 20/F5/1.77 22/D5/.73/.74 23/A4/.59/.76 24/Bb4/1.34 25.5/G4/.7 26/D4/1.71/.7 28/F4/.89 29/E4/1.77/.82', .82)
    s.reed(28, 'G3 D4')
    s.reed(29, 'A3 D4')
    s.reed(30, 'Bb3 F4')
    s.reed(31, 'G3 D4', 2.72)
    s.melody('g', '28/G3/2.3 28.1/Bb3/2.2 29.5/C4/1 30/G4/.8', .41)

    # Back at the gate. The last C in the bass leads across the splice.
    s.section(32, 'FM Bb6 FA D9 G9 Bm6 FC C7', 'bdacbeal')
    s.melody('p', QUESTION, .88)
    s.melody('f', '0/C5/.87 1/E5/1.2 2.5/D5/.57 3.5/A4/1.1 5/G4/.37 5.5/A4/.39 6/F4/1.19', .31)
    s.melody('p', '9/A4/.43/.78 9.5/C5/.43/.82 10/E5/1.43 12/A5/.95/.86 13/G5/.43/.66 13.5/E5/.47/.72 14/D5/1.79/.83 16/Bb4/1.48 17.5/A4/.6/.77 18/G4/1.23/.85 20/F4/.68 21/G4/.5/.79 21.5/Db5/1.68 24/C5/1.36 25.5/A4/.58/.69 26/F4/2.37/.82', .93)
    s.melody('g', '28.6/E4/.75 29.5/D4/.48 30/C4/1.92', .51)
    s.reed(39, 'E3 Bb3', 3.83, .085)
    s.room(1.67, .235, 3070)
    s.write('isle', -17.7)


def horizon():
    s = Player('title')
    s.section(0, 'FM Bb6', 'sq')
    s.melody('p', '0/C4/2.14 2/E4/3.6 6/G3/1.9/.52', .84)
    s.melody('f', '.08/C4/1.55 2.07/E4/2.76', .43)
    s.section(2, 'FM Bb6 D9 A Bb Bm6 FC C', 'iqsliqiq')
    s.melody('p', '.5/C5/1.34 2/E5/1.85 4/D5/1.36/.79 5.5/A4/1.38/.75 7.5/G4/.45/.65 8/A4/.89/.86 9/F4/2.83 12/E4/1.59/.72 14/G4/1/.67 16/D5/2.45 19/A4/.62/.71 20/Db5/2.64 23/G4/.77/.65 24/A4/2.61 27/F4/.68/.68 28/G4/2.52/.84', .8)
    s.melody('g', '8.5/F3/1.7 9.51/C4/1.3 10.5/E4/1.32 15.47/C4/.76 29.5/G3/1.56 30.5/C4/1.72', .42)
    s.reed(4, 'F3 C4', 3.55)
    s.reed(5, 'E3 C4', 3.43)
    s.reed(6, 'F3 D4', 3.61)
    s.reed(7, 'G3 Db4', 3.47)
    s.section(10, 'D9 A Bb FA G9 Bm6', 'ilqiqi')
    s.melody('f', '.41/A4/1.29 2/F5/1.92 4/E5/1.29 5.5/C5/1.76 8/D5/1.43 10/A4/.8/.79 11/F4/1.35 13/E4/1.68 16/G4/1.5 18/D5/1.61 20/Db5/2.35', .53)
    s.melody('p', '3/F4/1.66 6/G4/.92 7/E4/.76 9/F4/1.5 11/D4/1.34 14/C4/1.42 15/A3/.89 16/Bb3/2 18/F4/1.67 20/G4/1.83 22/F4/1.14', .53)
    s.section(16, 'FC C', 'ls')
    s.melody('p', '0/C5/1.74 2/E5/3.59 4/G3/3.4/.46 4.14/C4/3.66/.5 5.5/E4/2.77/.65', .82)
    s.reed(17, 'G3 E4', 3.7, .105)
    s.room(2.65, .34, 2490)
    s.write('title', -18.9)


# Foley. None of the short noises below is reused across takes.
def brush(s, at, d, lo, hi, vol, pan=0, rise=.15, rough=.25):
    t = clock(d)
    a = 1+rough*wander(t, 111)
    s.put(at, air(t, lo, hi, -.26)*a*edge(t, d*rise, d*(1-rise)), vol, pan)


def knock(s, at, f, vol, pan=0, d=.17, hollow=1.):
    t = clock(d)
    table = [(1,.86,.028), (1.59*hollow,.55,.018),(2.38,.39,.022),
             (3.93,.19,.008),(5.43,.11,.006)]
    y = modes(t, f, table, .0013)
    y += air(t, 170, 3700)*np.exp(-t/.009)*edge(t, .001)*.21
    s.put(at, y, vol, pan)


def grit(s, start, d, n, f, vol, pan=0):
    for i in range(n):
        a = u(.0, 1.)
        t = clock(u(.008, .032))
        k = f*u(.57, 2.55)
        x = modes(t, k, [(1,.8,.0029),(1.78,.39,.0021)], .0006)
        x += air(t, 600, 6300)*np.exp(-t/.0033)*edge(t, .00045,.002)*.54
        s.put(start+a*d, x, vol*u(.32, 1.24)*(.23+np.sin(np.pi*a)), pan+u(-.26,.26))


def drop(s, at, f, vol, pan=0, d=.09, bend=.46):
    t = clock(d)
    # An air bubble rising to the surface with a small, noisy crown.
    a = phase(f*(1 + bend*(1-np.exp(-t/(d*.31)))))
    y = np.sin(a)+.24*np.sin(2*a)+.11*np.sin(3.04*a)
    y += .33*air(t, f*.7, min(7400, f*3.3))*np.exp(-t/(d*.11))
    s.put(at, y*edge(t, .0017, d*.33)*np.exp(-t/(d*.23)), vol, pan)


def splash(s, at, d, vol, pan=0, size=1.):
    brush(s, at, .58*d, 105, 950/size, vol*.52, pan, .11)
    for side in (-1,1):
        brush(s, at+.042*d, .82*d, 810, 6800, vol*.185, pan+.23*side, .19, .48)
    for j in range(19):
        a = u(.01,.78)
        drop(s, at+a*d, (340+1350*a)*u(.6,1.75)/size, vol*u(.21,.88)*(1-a),
             pan+u(-.27,.27), u(.026,.082), u(.09,.47))


def glass(s, at, note, vol, d=.37, pan=0):
    t = clock(d)
    y = modes(t, pitch(note), [(1,1,d*.26), (2,.24,d*.19), (3.94,.135,d*.135),
                               (5.13,.088,d*.09), (7.95,.05,d*.06)], .004, .003)
    s.put(at, y, vol, pan)


def small():
    s = Scene(.12)
    knock(s, 0, 548, 1)
    knock(s, .009, 314, .35)
    # A very short sound of the paint against a fingernail.
    t = clock(.048)
    s.put(.002, modes(t, 1920, [(1,.38,.008),(1.55,.28,.006),
                                  (2.13,.11,.003)], .00086), .92)
    brush(s, 0, .065, 760, 3000, .039)
    s.room(.12,.065)
    s.write('tap', -25.8)

    s = Scene(.3)
    brush(s, 0, .119, 630, 5450, .31, -.25, .49)
    brush(s, .047, .21, 270, 1970, .57, 0, .42)
    brush(s, .089, .156, 1400, 8100, .27, .25, .15)
    grit(s, .055, .128, 23, 1310, .29)
    brush(s, .204, .09, 110, 1040, .55, .26, .08)
    s.write('page', -26)

    for i in range(1,5):
        s = Scene(.12)
        p = .118*(-1)**i
        brush(s, 0, .101, 72, u(275,410), .66, p, .13)
        brush(s, .004, .115, 550, u(2500,4100), .33, p, u(.17,.38), .45)
        grit(s, .006, .092, 18, u(760,1220), .34, p)
        s.write('step'+str(i), -32+u(-.6,.6))

    for i in range(3):
        s = Scene(.3)
        brush(s, 0, .094, 610, 4100, .06)
        knock(s, 0, 695+u(-52,43), .44)
        glass(s, .014, ['A5','G5','C6'][i], .61, .202, -.11)
        glass(s, .083+u(-.009,.01), ['C6','A5','D6'][i], .37, .22, .15)
        s.room(.27,.123)
        s.write('pick'+str(i+1), -25)

        s = Scene(.4)
        brush(s, 0, .146, 280, 2060, .28, -.1, .33)
        grit(s, .007, .15, 22, 760, .35)
        at = u(.093,.142)
        drop(s, at, u(470,550), 1., d=.092, bend=-.57)
        brush(s, at+.026, .195, 91, 690, .39, .086, .23)
        grit(s, at+.041, .17, 22, 530, .28)
        s.write('plant'+str(i+1), -26)

        s = Scene(.4)
        brush(s, 0, .136, 580, 3220, .21, -.12, .32)
        grit(s, .01, .12, 15, 980, .48)
        at = u(.084,.127)
        drop(s, at, u(176,220), 1.35, d=.171, bend=1.52)
        knock(s, at+.028, u(410,517), .49)
        brush(s, at+.045, .204, 1600, 6680, .12, .16, .21, .64)
        glass(s, at+.065, ['C5','F5','A4'][i], .56, .235)
        s.write('reap'+str(i+1), -24.8)

    for i in range(1,3):
        s = Scene(.7)
        for p in (-.35,.31):
            brush(s, 0, .648, 670, 5830, .086, p, .16, .17)
            brush(s, .013, .664, 160, 990, .112, p, .56)
        for j in range(118):
            at = u(.001,.61)
            drop(s, at, u(480,2850)*(1-.53*at), u(.061,.29)*(1-at),
                 u(-.43,.43), u(.022,.069), u(.1,.52))
        drop(s, u(.557,.59), u(520,725), .25)
        s.write('water'+str(i), -26)

    s = Scene(.4)
    for at, f, p, a in [(0,1391,-.18,.85),(.068,1730,.2,.52),(.13,1572,-.08,1),(.18,1988,.16,.38)]:
        t = clock(.29)
        s.put(at, modes(t, f, [(1,.82,.058),(1.51,.42,.077),(2.77,.33,.027),
                              (3.55,.15,.016)], split=.009), a, p)
        knock(s, at, 568, .28, p)
    s.room(.27,.093)
    s.write('coin', -24.7)


def cord(s, at, d, start, end, vol, pan=0):
    t = clock(d)
    a = phase(start+(end-start)*(1-np.exp(-t/(d*.25))) + 4*wander(t,29))
    y = sum(np.sin(i*a+.1*i)*np.exp(-t*(2.2+.88*i)/d)/i**.81 for i in range(1,9))
    s.put(at, y*edge(t, .004, .045), vol, pan)


def fishing():
    s = Scene(.9)
    knock(s, 0, 327, .44)
    brush(s, 0, .321, 160, 1540, .38, -.23, .39)
    brush(s, .075, .496, 1500, 5910, .13, .15, .24)
    for i in range(23):
        knock(s, .127+i*.009+i*i*.00049, u(870,1170), .136*(1-i/26), .1)
    splash(s, .58, .313, .64, .27)
    drop(s, .592, 346, 1.15, .27, .115)
    s.room(.47,.13)
    s.write('cast', -23.4)

    s = Scene(.5)
    drop(s, 0, 615, 1.38, -.05, .127, .63)
    splash(s, .005, .301, .54)
    drop(s, .094, 342, 1.69, .04, .236, -.44)
    glass(s, .058, 'D6', .88, .394, .08)
    s.room(.42, .17)
    s.write('dip', -17.6)

    s = Scene(.4)
    knock(s, 0, 562, .74)
    brush(s, .005, .17, 1250, 6300, .14, -.15)
    cord(s, .012, .38, 192, 574, 1)
    cord(s, .044, .25, 289, 862, .34, .14)
    s.room(.34,.107)
    s.write('hook', -20.6)

    for i in range(1,4):
        s = Scene(.45)
        brush(s, 0, .36, 130, 1450, .16, 0, .17)
        cord(s, 0, .344, u(186,220), u(310,378), .53)
        for j in range(9):
            knock(s, .018+j*u(.017,.021)+.0027*j*j, u(486,675), .46*(1-j/14), .12)
        splash(s, .155, .29, .245, -.21)
        s.write('tug'+str(i), -22.4)

    s = Scene(1.2)
    splash(s, 0, .68, .89, -.18, 1.32)
    drop(s, .02, 230, 1.38, .1, .17, .86)
    for a,n,p in [(.14,'F4',-.13),(.259,'A4',.03),(.32,'C5',.13),(.51,'F5',.18)]:
        s.put(a, string('g',pitch(n),.37,.8), .93, p)
        glass(s, a+.008, n, .38, .59, -p)
    splash(s, .63, .32, .28, .21)
    s.room(.78,.235)
    s.write('catch', -20.9, .127)

    s = Scene(.7)
    cord(s, 0, .27, 524, 159, .63)
    for j in range(7):
        drop(s, .024+.046*j+.004*j*j, 914*.756**j, .87-j*.051, -.18+.063*j, .139, .31)
    splash(s, .265, .398, .37, .16)
    s.room(.55,.15)
    s.write('slip', -23.4, .066)


def mallet(s, at, f, vol, pan):
    knock(s, at, f*2.1, .71*vol, pan)
    brush(s, at, .184, 80, 738, .29*vol, pan, .051)
    t = clock(.417)
    s.put(at, modes(t, f, [(1,.73,.093),(1.38,.49,.073),(2.46,.31,.077),
                           (3.11,.19,.048),(4.78,.24,.052),(7.17,.19,.024)],.0024),
          vol, pan)


def island_events():
    s = Scene(1.1)
    brush(s, 0, .285, 170, 1540, .26, -.12, .156)
    grit(s, 0, .247, 28, 586, .37)
    mallet(s, .199, 174, .68, -.19)
    mallet(s, .457, 183, .85, -.11)
    mallet(s, .784, 254, 1, .14)
    s.room(.61, .197)
    s.write('build', -21, .067)

    s = Scene(2.4)
    mallet(s, 0, 175, .72, -.15)
    for a,n,p,v in [(.06,'F3',-.12,.68),(.117,'C4',-.3,.83),(.276,'E4',.13,.95),
                    (.515,'F4',.02,1),(.54,'A4',-.18,.69),(.596,'C5',.28,.68),
                    (1.048,'A5',-.04,.49)]:
        s.put(a, string('p',pitch(n),1.13,v), v, p)
        glass(s, a+.005, n, v*.29, 1.44, -p)
    s.room(1.55,.32)
    s.write('done', -18.2, .42)

    s = Scene(1)
    for at, f in [(0,143),(.185,168)]:
        t = clock(.35)
        s.put(at, modes(t,f,[(1,.8,.072),(2,.44,.057),(2.98,.16,.04)],.021), .74)
    for at,n,v,p in [(.017,'F4',.57,-.14),(.237,'A4',.63,.12),(.284,'C5',.29,.25)]:
        s.put(at, wind('r',pitch(n),.328), v, p)
        glass(s, at,n,.43,.695,-p)
    s.room(.87,.25,1900)
    s.write('heart', -21.3, .18)

    s = Scene(2.5)
    brush(s, 0, .314, 560, 3200, .113, -.23, .065)
    drop(s, .003, 825, .18, -.23)
    for p in (-.46,.46):
        brush(s, 0, 2.4, 140, 1510, .18, p, .148, .17)
        brush(s, .06, 1.9, 1170, 5900, .11, p, .23, .24)
    grit(s, .08, 1.49, 108, 1370, .148)
    for at,n,p in [(.19,'D5',-.31),(.52,'A4',.21),(1.,'F4',-.16),(1.34,'C5',.26)]:
        glass(s,at,n,.42,1.12,p)
        drop(s,at+.056,pitch(n)*1.52,.31,p)
    s.room(1.4,.31)
    s.write('tide', -22.3, .32)


def sea():
    # Three overlapping breakers. The wash, hiss and offshore rumble peak
    # at different times. Use circular distance for every swell.
    s = Scene(12, True)
    t = clock(12)
    s.put(0, air(t, 68, 370, -.54), .3)
    for p in (-.69,.69,0):
        roll = np.zeros_like(t)
        foam = np.zeros_like(t)
        for at, w, a in [(.78,1.18,1.09),(4.55,1.43,.74),(9.08,1.36,.92)]:
            d = (t-at-p*.29+6)%12-6
            roll += a*np.exp(-(d/np.where(d<0,.77*w,w*1.52))**2)
            foam += a*np.exp(-((d-.52)/np.where(d<.52,.55*w,w*1.25))**2)
        drift = air(t,.42,3.8)*.076
        s.put(0,air(t,91,616,-.41)*(.18+.44*roll)*(1+drift),.86,p)
        s.put(0,air(t,516,2410,-.63)*(.098+.28*foam)*(1+drift),.83,p)
        s.put(0,air(t,1890,6320,-.59)*(.04+.094*foam)*(1+2*drift),.77,p)
    for j in range(53):
        drop(s,u(0,12),u(430,1730),.16,u(-.59,.59),u(.023,.116),.23)
    s.write('waves', -34.5)


# A voiced source through smoothly moving formants. A nasal start can
# open into a vowel or turn back into a closed-mouth murmur.
VOWELS = {'m':(259,1100,2100,3150), 'a':(757,1230,2620,3550),
          'o':(483,861,2430,3390), 'u':(331,751,2230,3430),
          'e':(521,1810,2440,3420), 'i':(298,2090,2740,3520)}


def voice(d, keys, vowels, scale=1., grain=.1, vibrato=.007):
    t = clock(d)
    r = t/d
    wobble = np.sin(TAU*5.39*t+.22*wander(t,6))*vibrato
    f = line(r,*keys)*(1+wobble+.0035*wander(t,63)+.0043*wander(t,14))
    a = phase(f)
    # Interpolate the spectral envelope on a control grid, keeping phase
    # continuous while the glottal period changes.
    g = np.linspace(0,1,round(d*320))
    base = np.interp(g,r,f)
    formants = [scale*np.interp(g,[v[0] for v in vowels],[VOWELS[v[1]][j] for v in vowels])
                for j in range(4)]
    open_mouth = np.interp(g,[v[0] for v in vowels],[float(v[1]!='m') for v in vowels])
    y = np.zeros_like(t)
    for k in range(1, int(5100/f.max())+1):
        amp = np.zeros_like(g)
        for j, (center, width, level) in enumerate(zip(formants,[79,112,170,241],[1,.66,.35,.16])):
            amp += level*(1 if j == 0 else .12+.88*open_mouth)/(1+((k*base-center)/width)**2)
        amp = (amp+.14/k)/k**.76
        y += np.interp(r,g,amp)*np.sin(k*a-.37*np.log(k))
    y *= .28/rms(y)
    env = edge(t,min(.039,d*.16),min(.143,d*.37))*(1+.057*wander(t,26)+.032*wander(t,98))
    hiss = air(t, 590, 4190, -.65)
    y += grain*(.32+.21*np.sin(a))*hiss
    y += grain*.39*air(t, 315,1110)*np.exp(-t/.075)
    return np.tanh(1.21*y)*env


def talk():
    for i, (f, vowel, scale, end) in enumerate([(147,'o',.91,1.09),(207,'e',1.07,.97),
                                                 (121,'a',.95,1.16),(221,'o',1.13,1.07)]):
        s = Scene(.25)
        keys = (0,.91*f,.19,f,.62,f*(1.19 if i%2 else 1.14),1,f*end)
        y = voice(.239, keys, [(0,'m'),(.22,'m'),(.57,vowel),(.78,vowel),(1,'m')], scale, .086)
        s.put(0,y)
        s.room(.252,.116,2340)
        s.write('talk'+str(i+1), -25.2, .039)


def horn(d, f, boat=False):
    t = clock(d)
    env = edge(t,.069 if boat else .085,.186 if boat else .238)
    pressure = env*(1+.017*wander(t,11)+.012*wander(t,39))
    a = phase(f*(1-.031*(1-env)-.006*t+.00095*wander(t,19)))
    y = np.zeros_like(t)
    # Two slightly unequal mouths coupled to the same steam chest.
    spectrum = [1,.83,.64,.38,.36,.25,.091,.13,.065,.04] if boat else [1,.46,.295,.169,.135,.096,.064,.041]
    for k, amp in enumerate(spectrum, 1):
        y += amp*(.7*np.sin(a*k)+.3*np.sin(a*k*1.005+.51))*pressure**(1+k*.13)
    y += air(t, f*1.3, 2900,-.68)*.043*env
    y += air(t, 760, 3680,-.4)*.075*edge(t,.028,.131)*np.exp(-t/.119)
    return y


def story():
    s = Scene(2.6)
    brush(s, 0, .226, 305, 2490, .077, -.16, .154)
    s.put(0,horn(.824,pitch('C4')),1.,-.16)
    s.put(.953,horn(1.19,pitch('E4')),.96,.082)
    # A discrete, subdued reflection across the water keeps the pitch
    # legible in mono while the diffuse field hangs behind it.
    s.put(.211,horn(.824,pitch('C4')),.094,.57)
    s.put(1.183,horn(1.19,pitch('E4')),.103,-.51)
    s.room(1.97,.295,2120)
    s.write('ferry', -16.35, .271)

    for j in range(1,9):
        s = Scene(1.2)
        if j == 1:
            t = clock(1.13)
            for at, a in [(0,.95),(.316,.43)]:
                s.put(at,modes(t,364,[(1,.91,.25),(1.47,.67,.22),(2.19,.62,.37),
                                       (3.65,.44,.19),(4.51,.37,.094),(7.24,.21,.08)],
                               split=.011),a,-.13)
                knock(s, at, 412, a*.42)
        elif j == 2:
            for at,f,v in [(0,122,.82),(.259,131,.57),(.657,166,1)]:
                mallet(s,at,f,v,.12)
                knock(s,at+.034,f*2.81,.55,-.16)
        elif j == 3:
            for i,n in enumerate([72,80,74,76,83,81,87,84,77]):
                t = clock(.53)
                at = [0,.095,.163,.27,.366,.42,.563,.627,.784][i]
                s.put(at,modes(t,pitch(n+u(-.37,.37)),[(1,1,.098),(2.28,.57,.141),
                                                       (3.66,.37,.064),(6.13,.18,.028)],split=.007),
                      u(.49,1),u(-.4,.4))
        elif j == 4:
            t = clock(.897)
            a = phase(line(t,0,798,.11,1036,.31,1028,.48,1284,.75,1267,.897,1160)
                      + 7*np.sin(TAU*5*t)+2*wander(t,35))
            s.put(0,(np.sin(a)+.128*np.sin(2*a)+.07*air(t,1380,6500))*edge(t,.074,.175)
                  *line(t,0,1,.29,1,.36,.21,.46,1,.9,.85),.85,.19)
            brush(s,0,.173,740,4830,.12,.19)
        elif j == 5:
            s.put(0,voice(.993,(0,225,.16,315,.33,281,.45,246,.63,338,.8,331,1,269),
                          [(0,'e'),(.21,'a'),(.4,'o'),(.47,'u'),(.62,'o'),(.87,'u'),(1,'m')],
                          1.027,.17,.024),1,-.12)
        elif j == 6:
            s.put(0,horn(.39,147,True),.85)
            s.put(.407,horn(.606,168,True),1,.12)
        elif j == 7:
            t = clock(.86)
            can = modes(t,725,[(1,1,.092),(1.74,.61,.073),(2.62,.5,.061),(3.88,.41,.041)],split=.019)
            s.put(0,can,.27)
            s.put(.091,can,.18)
            y = voice(.79,(0,222,.27,277,.57,293,.8,367,1,320),
                      [(0,'m'),(.3,'e'),(.55,'a'),(.88,'o'),(1,'u')],1.21,.12)
            f = np.fft.rfftfreq(len(y),1/SR)
            tube = .085+1/(1+((f-856)/144)**2)+.48/(1+((f-1530)/177)**2)
            s.put(.108,np.fft.irfft(np.fft.rfft(y)*tube,n=len(y)),2.5,.09)
        else:
            s.put(0,voice(1.079,(0,92,.16,105,.33,108,.68,109.7,.9,109,1,102),
                          [(0,'m'),(.22,'o'),(.53,'a'),(.8,'o'),(1,'m')],.87,.068,.012))
        s.room(1.08,.266,2710)
        reply_level = [-19.1, -18.9, -21.1, -21.6, -20, -20, -19.7, -20.4]
        s.write('answer'+str(j), reply_level[j-1], .16)

    s = Scene(6)
    # Hum, prime, tierce, quint, nominal and upper rim modes. Each pair
    # beats at a different rate because the bronze is not perfectly round.
    t = clock(6)
    for k, a, decay, beat in [(.499,.43,2.55,.29),(1,.87,2.12,.46),(1.19,.38,1.52,.71),
                             (1.501,.32,1.36,.92),(2.003,1.07,1.95,.32),(2.517,.21,1.03,1.32),
                             (2.996,.41,1.21,.66),(3.37,.13,.96,1.61),(4.08,.288,.93,1.13),
                             (4.78,.107,.56,2.22),(5.49,.188,.74,1.18),(6.75,.16,.51,2.01),
                             (8.88,.083,.39,2.13),(11.7,.057,.32,4.04),(14.8,.031,.23,3.81)]:
        f = k*pitch('F3')
        p = u(-.34,.34)
        for offset, weight, pan in [(0,.65,p),(beat,.35,-p)]:
            x = np.sin(TAU*(f+offset)*t+u(-.37,.37))*edge(t,.004+.033/(.6+k),.94)
            s.put(0,x*np.exp(-t/decay),weight*a,pan)
    mallet(s,0,118,.52,0)
    brush(s,0,.165,320,3480,.089,0,.061)
    s.room(3.56,.36,2560)
    s.write('bell', -15.7, 1.28)


if __name__ == '__main__':
    start = time.monotonic()
    folder = Path(sys.argv[1]) if len(sys.argv)>1 else Path('out')
    folder.mkdir(parents=True, exist_ok=True)
    island()
    horizon()
    small()
    fishing()
    island_events()
    sea()
    talk()
    story()
    (folder/'music.json').write_text(json.dumps(SCORES, indent=2)+'\n', encoding='utf-8')
    print('Rendered in %.2f s' % (time.monotonic()-start))
