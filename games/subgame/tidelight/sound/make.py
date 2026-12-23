"""Tidelight. Original score and foley, rendered entirely from oscillators and noise."""
import json
import sys
import time
import wave
from pathlib import Path

import numpy as np

SR = 44100
TAU = 2 * np.pi
SEED = 239174
rng = np.random.default_rng(SEED)


def hz(note):
    return 440 * 2 ** ((note - 69) / 12)


def clock(s):
    return np.arange(round(SR * s), dtype='f') / SR


def sine(cycles):
    return np.sin(TAU * cycles)


def rise(t, a):
    u = np.clip(t / a, 0, 1)
    return u * u * (3 - 2 * u)


def shape(t, attack, release):
    return rise(t, attack) * rise(t[-1] - t, release)


def fall(t, d):
    return np.exp(-t / d)


def noise(t, *points):
    """A random, unit RMS pressure field. Breakpoints are Hz, dB pairs."""
    n = len(t)
    f = np.fft.rfftfreq(n, 1 / SR)
    mag = 10 ** (np.interp(f, points[::2], points[1::2], left=-95, right=-95) / 20)
    z = rng.standard_normal((2, len(f)))
    a = np.fft.irfft((z[0] + 1j * z[1]) * mag, n=n)
    return (a / np.std(a)).astype('f')


def band(t, freq, width):
    return noise(t, max(0, freq - width), -40, freq, 0, freq + width, -40)


def put(buf, x, start=0, vol=1., pan=0., wrap=False):
    i = round(start * SR)
    if x.ndim == 1:
        x = x[:, None] * np.sqrt([1 - pan, 1 + pan]).astype('f')
    if wrap:
        i %= len(buf)
        beyond = i + len(x) - len(buf)
        if beyond > 0:
            buf[:beyond] += vol * x[-beyond:]
            x = x[:-beyond]
    n = min(len(x), len(buf) - i)
    if n > 0:
        buf[i:i+n] += vol * x[:n]


def empty(s):
    return np.zeros((round(s * SR), 2), 'f')


def room(dry, length, loop=False):
    """Diffuse stereo reflections. The top dies out before the midrange."""
    t = clock(length)
    n = len(dry) if loop else 2 ** (len(dry) + len(t) - 2).bit_length()
    out = np.empty_like(dry)
    for c in range(2):
        tail = (noise(t, 80,-45, 230,0, 650,-2, 2100,-8, 6700,-33, 10000,-70)
                * fall(t, length * .145)
                + .59 * band(t, 3400, 6900) * fall(t, length * .077))
        tail *= rise(t - .018, .047) * rise(t[-1] - t, .03)
        # The diffuse return concentrates energy in about a tenth of the
        # audio band. Compensate for that gain on pitched sends.
        tail /= 3.45 * np.linalg.norm(tail)
        for delay, gain in [(.013, .33), (.027, -.29), (.041, .24), (.067, .19), (.089, -.12)]:
            tail[round((delay + rng.uniform(0, .006)) * SR)] += .69*gain
        send = .77 * dry[:, c] + .23 * dry[:, 1-c]
        y = np.fft.rfft(send, n) * np.fft.rfft(tail, n)
        out[:, c] = np.fft.irfft(y, n)[:len(out)]
    return out


def k_energy(x):
    """Power after the BS.1770 shelf and high pass, at 44.1 kHz."""
    z = np.exp((-1j * TAU / len(x)) * np.arange(len(x)//2 + 1))
    h = (1.53084123005 - 2.65097999515*z + 1.16907907992*z*z) / (1 - 1.66365511326*z + .71259542807*z*z)
    h *= (1-z)**2 / (1 - 1.98916967363*z + .98919903579*z*z)
    power = np.zeros(len(x))
    for a in x.T:
        power += np.fft.irfft(np.fft.rfft(a) * h, n=len(x)) ** 2
    return power


def level(x, music):
    p = k_energy(x)
    if music:
        # 400 ms blocks with 75% overlap. The pieces stay above the absolute gate.
        w = SR // 10
        bins = p[:len(p)//w*w].reshape(-1, w).mean(1)
        blocks = np.convolve(bins, [.25]*4, 'valid')
        power = np.mean(blocks[blocks > blocks.mean() * .1])
    else:
        w = SR // 10
        total = np.r_[0., p.cumsum()]
        power = (total[w:] - total[:-w]).max() / w
    return 10 * np.log10(max(power, 1e-12)) - .691


def write(folder, name, x, target, music=False):
    if not music:
        # Only the very last part of the room tone needs fading.
        x *= rise(clock(len(x)/SR)[::-1], min(.048, len(x)*.16/SR))[:, None]
    x *= 10 ** ((target - level(x, music)) / 20)
    # Keep headroom for reconstruction. Soft knee only on large excursions.
    over = np.maximum(np.abs(x) - .49, 0)
    x -= np.sign(x) * (over - .27 * np.tanh(over / .27))
    # Triangular dither at one 16-bit quantization step.
    pcm = np.rint(x*32768 + rng.random(x.shape, dtype='f') - rng.random(x.shape, dtype='f'))
    with wave.open(str(folder / (name + '.wav')), 'wb') as f:
        f.setparams((2, 2, SR, 0, 'NONE', 'not compressed'))
        f.writeframes(pcm.astype('<i2').tobytes())


# ----- The instruments -----

def string(m, hold, kind, touch=1.):
    """Struck duplex strings, fingerpicked nylon, or a palm-muted low string."""
    f = hz(m) * rng.uniform(.9993, 1.0007)
    if kind == 'piano':
        release, decay, stiffness = .56, 1.53, .00018
        amps = [1,.44,.23,.095,.12,.064,.046,.024,.022,.011,.012,.007]
        start, detune, split = .008, rng.uniform(.0014, .0026), .46
    elif kind == 'bass':
        release, decay, stiffness = .115, .64, .000055
        amps = [1,.56,.345,.15,.04,.095,.06,.057,.03,.021,.017,.007]
        start, detune, split = .006, 0, 0
    else:
        release, decay, stiffness = .205, .67, .00009
        amps = [1,.68,.41,.24,.165,.145,.115,.085,.074,.05,.033,.032,.024,.017]
        start, detune, split = .0038, .001, .14
    t = clock(hold + release)
    y = np.zeros_like(t)
    phase = f * (t + (.0026 if kind == 'bass' else .00042) * (1 - fall(t,.029)))
    pick = rng.uniform(.135,.231)
    for k, a in enumerate(amps, 1):
        if f*k > 14500:
            break
        if kind == 'nylon':
            a *= .21 + .86 * abs(sine(.5 * k * pick))
        p = phase * (k * np.sqrt(1 + stiffness*(k*k-1))) + rng.uniform(-.5,.5)
        u = sine(p)
        if split and k < 6:
            u = (1-split)*u + split*sine(p*(1+detune))
        d = decay / (1 + .19*(k-1) + .051*(k-1)**2)
        y += (a * touch**(.23*(k-1))) * u * (.81 * fall(t,d) + .19 * fall(t,.047/k))
    # Bridge and soundboard excited by the pick or the hammer.
    h = clock(min(hold,.09))
    wood = (.062*band(h, 470, 720) + .031*band(h, 2100, 2500)) * fall(h,.016)
    y[:len(h)] += wood * (.43 if kind == 'bass' else 1.)
    return y * shape(t, start, release)


def pipe(m, hold, lift=1.):
    """A breath-driven wooden pipe. A small scoop, then vibrato on held notes."""
    t = clock(hold + .182)
    f = hz(m)
    breath = rise(t, min(.072, hold*.38)) * rise(t[-1]-t, .22)
    vibrato = sine(t*rng.uniform(4.75,5.33) + .12*sine(1.12*t))
    drift = .0033 * rise(t,.41) * vibrato + .0014 * sine(2*t)
    pressure = 1 - .032*lift*fall(t,.033) - .006*(1-breath)
    p = (np.cumsum(pressure + drift, dtype=float) * (f/SR)).astype('f')
    color = .62 + .32*breath + .08*sine(2.3*t)
    y = sine(p) + color*(.25*sine(2*p+.15) + .20*sine(3*p+.21))
    y += color**2 * (.074*sine(4*p+.4) + .039*sine(5*p+.7) + .019*sine(6*p))
    air = band(t, f*2, f*2.35) + .43 * band(t, 3500, 3500)
    y += air * (.032 + .15*fall(t,.049))
    return y * breath * (.86 + .066*vibrato + .08*sine(1.68*t))


def bow(m, hold):
    """Unison players with independent bowing and tuning."""
    t = clock(hold + .63)
    y = np.zeros_like(t)
    for cents in (-5, 4):
        vib = sine(t*rng.uniform(4,5.4) + rng.random() + .11*sine(1.4*t))
        f = hz(m + (cents+rng.uniform(-2,2))*.01)
        p = (np.cumsum(1 + .0029*vib + .0021*sine(.64*t+cents),dtype=float)*(f/SR)).astype('f')
        for k, a in enumerate([1,.47,.29,.17,.12,.082,.069,.046,.032,.027,.019,.017],1):
            y += .54*a*sine(p*k+rng.random())
    y += .048*band(t, 1550, 2400)
    return y * shape(t, min(.48, hold*.51), .66) * (.9 + .1*sine(.66*t+rng.random()))


def drum(kind, scale=1.):
    if kind == 'foot':
        t = clock(.32)
        p = scale*(62*t + 1.83*(1-fall(t,.018)))
        x = (sine(p) + .41*sine(1.94*p) + .19*sine(3.18*p)) * fall(t,.081)
        x += .28*band(t, 680, 1280)*fall(t,.012)
    elif kind == 'rim':
        t = clock(.22)
        x = (.49*sine(438*scale*t)+.62*sine(763*scale*t)+.31*sine(1390*scale*t))*fall(t,.018)
        x += (.59*band(t, 1720, 3800)+.31*band(t, 5200, 4900))*fall(t,.039)
        x += .51*sine(217*t*scale)*fall(t,.054)
        x += .48 * np.roll(x,621)
    elif kind == 'tom':
        t = clock(.32)
        p = scale*(155*t + .63*(1-fall(t,.026)))
        x = (sine(p) + .53*sine(p*1.58) + .19*sine(p*2.17))*fall(t,.071)
        x += .42*band(t, 1110, 2000)*fall(t,.012)
    else:
        t = clock(.15)
        x = noise(t, 1000,-40, 3300,-9, 6100,0, 9500,-4, 16000,-38)
        x *= rise(t, .011*scale) * fall(t, .029*scale) * (1+.28*band(t, 120, 250))
    return x * shape(t, .0014, .024)


# Bass, five strings in a playable register, and three sustained inner voices.
CHORDS = {
    'D':  (38, (57,62,64,66,69), (57,62,66)),
    'Ac': (37, (57,61,64,66,69), (57,61,64)),
    'Bm': (35, (54,57,62,66,69), (54,57,62)),
    'G':  (43, (55,59,62,66,69), (55,59,62)),
    'Df': (42, (57,62,64,66,69), (57,62,66)),
    'Em': (40, (55,59,62,66,67), (55,59,64)),
    'A':  (45, (57,61,64,69,71), (57,61,64)),
    'Ag': (43, (57,61,64,69,71), (57,61,64)),
    'Fs': (42, (54,57,61,64,69), (54,57,61)),
    'Eg': (44, (56,59,62,64,71), (56,59,64)),
}
VERSE = 'D Ac Bm G Df Em G A'.split()
BRIDGE = 'G Ag Fs Bm Em Df G A'.split()
RUN = VERSE + 'Bm G D Ac Bm Eg G A'.split() + BRIDGE + VERSE

# Written in beats from the downbeat. The pickup on beat four-and comes
# from the preceding phrase, including across the loop boundary.
THEME = [
    [(0,74,.60),(.75,78,.55),(1.5,76,1.19),(3,74,.38),(3.5,69,.85)],
    [(.75,71,.51),(1.5,73,1.16),(3,69,.39),(3.5,66,.43)],
    [(0,71,.60),(.75,74,.48),(1.5,69,1.15),(3,66,.46)],
    [(0,67,.60),(.75,71,.61),(1.5,69,1.38),(3.5,69,.40)],
    [(0,74,.59),(.75,78,.56),(1.5,76,.89),(2.5,74,.40),(3,81,.88)],
    [(.5,79,.77),(1.5,78,.67),(2.5,76,1.18)],
    [(0,74,.88),(1,71,.41),(1.5,69,.95),(3,67,.43),(3.5,71,.42)],
    [(0,69,1.68)],
]
# A lower, skipping answer on the picked strings. Leave space between calls.
ANSWER = [
    [(0,66,.41),(.5,69,.40),(1,71,.35),(1.5,74,1.05),(3.25,73,.40)],
    [(0,71,1.18),(1.5,69,.80)],
    [(.5,66,.36),(1,69,.40),(1.5,74,1.0),(3,76,.38),(3.5,78,.41)],
    [(0,76,1.54)],
    [(0,66,.40),(.5,69,.43),(1,71,.39),(1.5,74,1.11),(3,78,.60)],
    [(0,76,.87),(1,74,.42),(1.5,71,1.23)],
    [(0,67,.41),(.5,69,.43),(1,71,.37),(1.5,74,1.22)],
    [(0,73,.85),(1,71,.37),(1.5,69,.66),(3.5,74,.42)],
]
SKY = [
    [(0,79,1.84),(2.5,78,.41),(3,74,.77)],
    [(.5,76,1.22),(2,73,.81),(3,69,.38),(3.5,76,.42)],
    [(0,78,1.78),(2.5,76,.37),(3,73,.76)],
    [(0,74,2.12),(3.5,69,.44)],
    [(0,71,1.28),(1.5,74,.36),(2,76,1.32)],
    [(0,69,1.21),(1.5,74,.36),(2,78,1.33)],
    [(0,79,.66),(.75,78,.60),(1.5,74,1.03),(3,71,.63)],
    [(0,69,.83),(1,71,.34),(1.5,73,1.28),(3.5,69,.37)],
]
RETURN = THEME[:4] + [
    [(0,74,.62),(.75,78,.49),(1.5,81,1.33),(3,78,.43),(3.5,74,.37)],
    [(0,76,1.24),(1.5,71,.73),(2.5,69,.38),(3,67,.79)],
    [(0,69,.58),(.75,71,.55),(1.5,74,1.29),(3,71,.66)],
    [(0,69,1.08),(1.5,64,1.13),(3.5,69,.36)],
]


def sea(length, rough):
    """Overlapping sets of breakers, made of wash, hiss and modulated low air."""
    bed = empty(length)
    for c in range(2):
        period = 4.6 if rough else 7.4
        n = round(length / period)
        for j in range(n):
            s = length/n
            t = clock(s*rng.uniform(1.07, 1.35))
            wash = noise(t, 38,-50, 125,-6, 240,0, 480,-4, 1200,-11, 3000,-24, 7800,-52)
            foam = noise(t, 350,-47, 1250,-6, 2200,0, 6400,-8, 13000,-46)
            mod = np.clip(.83 + .15*band(t, 3, 7) + .06*band(t, 25, 52), .2, 1.7)
            x = wash * shape(t, .48*s, .74*s) + foam*.28*shape(t, .28*s, .87*s)
            put(bed, mod*x, s*(j+rng.uniform(-.24,.12)), rng.uniform(.63,1), .82*(-1)**c, True)
    return bed


def score(running):
    bpm = 120 if running else 84
    beat = 60 / bpm
    chords = RUN if running else VERSE + BRIDGE
    melody = THEME + ANSWER + SKY + RETURN if running else THEME + SKY
    length = 4*beat*len(chords)
    dry = empty(length)
    send = empty(length)

    def play(at, x, vol, pan, space=.24, loose=.007):
        start = at*beat + rng.uniform(-loose,loose)
        gain = vol * rng.uniform(.957, 1.037)
        put(dry, x, start, gain, pan, True)
        put(send, x, start, gain*space, pan, True)

    for b, chord in enumerate(chords):
        root, strings, voices = CHORDS[chord]
        bar = 4*b
        section, j = divmod(b,8)
        open_air = running and 16 <= b < 20
        turn = j == 7
        # Each phrase has its own lead color. The pipe breathes between notes
        # while the piano carries the attacks through the first and last turns.
        for pos, m, hold in melody[b]:
            vel = (1.05 if pos in (0, 1.5) else .88) * (1 if m < 79 else .91)
            at = bar + pos
            if running:
                hand = ['piano','nylon','piano','piano'][section]
                wind = [.38, .0, .89, .65][section]
                keys = [.89,1.01,.49,.86][section]
                if section == 1 and hold > .94:
                    wind = .39
                if b == 23 and pos == 3.5:
                    keys, wind = .92, .36
            else:
                hand = 'piano'
                keys, wind = (1.0, .0) if b < 8 else (.66,.73)
                if b in (4,5,6) and hold > .62:
                    wind = .39
            play(at, string(m, hold*beat, hand, vel), .32*vel*keys, -.104, .36 if running else .55)
            if wind:
                play(at+.009, pipe(m, hold*beat), .287*vel*wind, .135, .43 if running else .59)
            if running and section == 3 and (pos == 0 or hold >= .85):
                play(at+.013, string(m-12, beat*hold, 'nylon'), .145*vel, -.35, .28)

        # The strings gradually come forward, starting just before the change.
        gain = ([.060,.046,.102,.077][section] if running else (.079 if b < 8 else .092))
        if j >= 6:
            gain *= 1.15
        for i, m in enumerate(voices):
            play(bar-.16, bow(m, 3.81*beat), gain, [-.56,.48,-.23][i], .46)
        if b in ((16,17,18,19,22,28,29,30) if running else (8,9,10,11,14)):
            play(bar-.21, bow(strings[-1], beat*3.68), gain*.66, .64, .56)

        if not running:
            play(bar, string(root, 3.52*beat, 'piano'), .255, -.08, .37)
            play(bar+.018, string(root+12, 2.52*beat, 'piano'), .096, .025, .46)
            # A cello enters under the longer replies and recedes for the pickup.
            if b in (2,3,6,8,9,10,11,14):
                play(bar+.06, bow(root, 3.36*beat),.091,-.28,.32)
            # Rolling broken chords and distant high, single-string answers.
            pattern = [(0,0),(.5,1),(1,2),(2.5,3),(3,1)]
            if j % 2:
                pattern = [(.25,0),(1,1),(1.5,3),(2,2),(2.5,1),(3,4)]
            for pos, idx in pattern:
                play(bar+pos, string(strings[idx], .79, 'nylon',.87), .133 if idx < 2 else .109, .47,.5)
            if j in (1,3,7):
                for pos, idx in [(2.23,1),(2.73,2),(3.23,4)]:
                    play(bar+pos, string(strings[idx]+12,.62,'piano',.77),.068,-.58,.71)
            continue

        # Bass skips off the kick. The last eighth often anticipates the next root.
        nxt = chords[(b+1)%len(chords)]
        fifth = {'Ac':40,'Df':45,'Ag':40,'Eg':47}.get(chord,root+7)
        if fifth > 50:
            fifth -= 12
        bass = [(0,root,1.23,1),(1.5,fifth,.42,.73),(2,root,.76,.87),(3.25,root+12,.36,.53)]
        if j % 2:
            bass = [(0,root,.88,1),(1.5,root,.82,.84),(2.75,fifth,.43,.72),(3.5,CHORDS[nxt][0],.36,.68)]
        if open_air or turn:
            bass = [(0,root,2.31,1),(2.5,fifth,.67,.77)]
        for pos,m,d,v in bass:
            play(bar+pos, string(m,d*beat,'bass'), .379*v,0,.073,.003)

        # The right hand plays through the gaps in the left-hand chops.
        pattern = [[0,2,1,3,0,2,4,1],[0,1,3,1,2,4,2,1],[0,3,1,2,0,3,4,2]][b%3]
        for n, idx in enumerate(pattern):
            if (turn and n >= 6) or (section == 1 and n in (2,4)):
                continue
            v = [.86, .68, .59, 1, .65, .77, .97, .61][n]
            delta = .022 if n%2 else 0
            play(bar+n*.5+delta, string(strings[idx], .33 if not open_air else .65, 'nylon',v),
                 v*(.146 if not open_air else .175), .48, .27)
        if not open_air:
            chops = [.5,2.5] if j%2 == 0 else [.5,1.75,2.5,3.5]
            for pos in chops:
                if turn and pos > 2:
                    break
                for i in (1,3,4):
                    play(bar+pos+i*.012, string(strings[i], .056,'nylon', .92), .09,-.59,.18)

        # Frame drum, brushed rim and two hands trading the shaker.
        kicks = [0,1.5,2.5] if j%2 else [0,2,3.5]
        if open_air or turn:
            kicks = [0] if b != 31 else [0,1.5]
        for pos in kicks:
            play(bar+pos, drum('foot',rng.uniform(.985,1.015)), .54 if pos in (0,2) else .405,0,.075,.002)
        if not open_air:
            for pos in ([1] if turn else [1,3]):
                play(bar+pos+.018,drum('rim',rng.uniform(.95,1.06)), .191,.089,.26)
            if j in (1,4,6):
                play(bar+2.73, drum('rim',1.2), .075,-.25,.21)
        for n in range(16):
            if (n%2 and (open_air or n not in (3,7,13,15))) or (turn and n > 11):
                continue
            v = [.48,.30,1,.36][n%4] * (.56 if open_air else 1)
            play(bar+.25*n + (.027 if n%2 else 0), drum('sand',rng.uniform(.7,1.18)),
                 .071*v, -.43 if n%4 else .39,.16,.009)
        if j in (3,7):
            for pos, pitch, v in [(2.5,1.36,.13),(3,.97,.17),(3.27,1.12,.095),(3.5,.79,.21)]:
                if j == 7 or pos in (3,3.5):
                    play(bar+pos,drum('tom',pitch),v,(3.18-pos)*.85,.26)
        if turn or b == 19:
            t = clock(1.95)
            brush = noise(t, 600,-39, 2300,-5, 4500,0, 12000,-26, 17000,-58)
            play(bar+2, brush*shape(t,1.1,.94)**2,.039,-.31,.55)

    dry += room(send, 2.35 if running else 3.41, True)
    dry += sea(length, running) * (.011 if running else .032)
    # Spread the two hands and reflections, leaving the mono sum intact.
    side = (dry[:,0] - dry[:,1]) * (.195 if running else .26)
    dry[:,0] += side
    dry[:,1] -= side
    if not running:
        # Two long breaths. The water is at its quietest before the pickup.
        phrase = np.arange(len(dry),dtype=float)/len(dry)
        dry *= (1 - .101*sine(2*phrase+.24) + .044*sine(4*phrase-.11))[:,None]
    return dry, dict(bpm=bpm, beats_per_bar=4, bars=len(chords), seconds=length)


# ----- Close sounds -----

DURATIONS = dict(light=.35, step=.12, jump=.3, slide=.5, hit=.45, splash=.8,
                 pop=.25, gift=.9, ready=.9, lamp=2.6, goal=1., wave=2.4, tap=.12)
# Maximum K-weighted 100 ms level, so that timing and trailing silence do
# not determine the mix of short files.
LEVELS = dict(light=-21.9, step=-30.5, jump=-23, slide=-24, hit=-13.9, splash=-18.4,
              pop=-19.7, gift=-16.9, ready=-18.8, lamp=-14.7, goal=-17.2, wave=-15, tap=-24)


def bubble(f, decay=.024, bend=.43):
    # A gas pocket rings at a rising frequency as it pulls free.
    t = clock(4.8 * decay)
    p = f * ((1+bend)*t - bend*decay*(1-fall(t,decay)))
    return shape(t,.0014,decay) * fall(t,decay) * (sine(p) + .23*sine(p*2.05+.1))


def beads(buf, at, span, count, size, gain, spread=.78):
    for _ in range(count):
        u = rng.random()
        f = size * 2**rng.uniform(-.93,1.43)
        x = bubble(f, rng.uniform(.009,.026) * (800/f)**.42, rng.uniform(.13,.62))
        put(buf,x,at + span*u,gain*(1-.78*u)*rng.uniform(.21,1),rng.uniform(-spread,spread))


def grit(buf, at, span, count, strength):
    # Clusters of tiny damped impacts. Two sides of a shoe scuff at different times.
    for _ in range(count):
        u = rng.random()
        t = clock(rng.uniform(.004,.019))
        f = rng.uniform(880,5200)
        y = (sine(f*t) + .74*sine(f*1.43*t+.17)) * rng.normal(1,.33,len(t))
        put(buf, y * shape(t,.00048,.004)*fall(t,t[-1]*.23),
            at+span*u, strength*rng.uniform(.32,1)*(1-u)**.48,rng.uniform(-.66,.66))


def pearl(note, d=.081, bright=1.):
    """Water-tuned glass, with a soft wood core and a small sparkling edge."""
    t = clock(4.7*d)
    f = hz(note)
    p = f*(t - .00052*(1-fall(t,.005)))
    y = sine(p)*fall(t,d)
    y += .32*sine(2.004*p+.13)*fall(t,d*.69)
    y += bright*(.177*sine(3.012*p+.28)*fall(t,d*.41)
                 + .151*sine(4.27*p)*fall(t,d*.23) + .078*sine(5.81*p+.27)*fall(t,d*.19))
    y += .08*band(t,2600,3800)*fall(t,.009)
    return y * shape(t,.0026,d)


def light(x, i):
    m = [74,76,78,81,83,86][i]
    put(x,pearl(m,.078+.001*i,1.25-.137*i),0,1.,.09*(-1)**i)
    put(x,bubble(hz(m)*.78,.010,.46),0,.5)
    # The edge of the droplet catches first. Give the lower notes a
    # stronger upper partial where the melody would otherwise cover them.
    put(x,pearl(m+12,.040,.52),.012,.37-.048*i,-.48*(-1)**i)
    t = clock(.106)
    partial = 3.012*hz(m)*(t - .00052*(1-fall(t,.005)))
    put(x,sine(partial+.28)*fall(t,.032)*shape(t,.004,.031),0,[.51,.51,.23,.13,.12,.08][i])
    put(x,pearl(m-12,.056,.36),.005,.34)
    x += room(x,.35)*.164


def footstep(x, i):
    t = clock(.12)
    f = [166,153,177,161][i]
    p = f*t + .87*(1-fall(t,.014))
    heel = (sine(p) + .33*sine(1.74*p)) * fall(t,.023)
    damp = band(t,330,680)*fall(t,.025)
    crunch = noise(t,230,-45,610,0,1250,-5,3400,-12,8500,-36)
    toe = [.038,.029,.043,.034][i]
    x1 = .75*heel + .45*damp + .47*crunch*(fall(t,.011)+.52*np.exp(-((t-toe)/.023)**2))
    put(x,x1*shape(t,.0018,.038),0,1,.095*(-1)**i)
    grit(x,.004,.082,62,.19)
    beads(x,toe,.047,9,670,.122,.36)


def jump(x, i):
    t = clock(.3)
    # Quick body push, coat flutter, a breath following the arc.
    u = t/.3
    f = (282 + i*23) + (268-18*i)*np.sin(np.pi*.64*u)**1.6
    p = (np.cumsum(f,dtype=float)/SR).astype('f')
    coat = band(t,610,1230)*fall(t,.049) + .32*band(t,2660,3450)*fall(t,.086)
    air = band(t,1550,2210)*(1+.26*band(t,22,77)) + .41*band(t,4220,4110)
    y = (sine(p)+.18*sine(p*2)+.085*sine(p*3))*(.92+.09*band(t,33,61))
    put(x,(.46*coat+.51*sine(164*t)*fall(t,.031))*shape(t,.003,.11),0,1)
    put(x,(.47*y+.26*air)*shape(t,.074+i*.008,.183),0,1,.13*(-1)**i)
    grit(x,0,.06,24,.19)


def slide(x):
    t = clock(.5)
    for c in (-1,1):
        y = np.zeros_like(t)
        for j, f in enumerate([3310,1880,960,455]):
            y += band(t,f,1.34*f)*np.exp(-((t-.027-.116*j)/(.113+.014*j))**2)
        flutter = .86 + .14*band(t,17,31) + .09*band(t,67,134)
        put(x, y*flutter*shape(t,.014,.22),0,.53,.67*c)
    grit(x,.002,.432,385,.42)
    put(x,drum('tom',1.12),0,.73)
    put(x,band(t,300,585)*fall(t,.15)*shape(t,.003,.13),0,.61)


def hit(x):
    # A bent, hollow hull knock and an uneven double stumble, deliberately
    # outside the pitched vocabulary of the rewards.
    for delay, pitch, gain, pan in [(0,1,1,-.08),(.092,.72,.61,.23),(.189,.57,.26,-.37)]:
        t = clock(.259)
        p = pitch*(148*t + 4.2*(1-fall(t,.041)))
        y = (sine(p)+.82*sine(1.48*p)+.56*sine(2.11*p)+.28*sine(3.72*p))*fall(t,.056)
        y += (.87*band(t,1030,1500)+.61*band(t,3510,4300))*fall(t,.017)
        # Soften the very high crack while preserving the woody double impact.
        knock = np.convolve(np.tanh(y), [.12,.23,.30,.23,.12], 'same')
        put(x,knock*shape(t,.001,.055),delay,gain,pan)
    grit(x,.046,.29,101,.32)
    x += .21*room(x,.46)


def breaker(x, big):
    length = len(x)/SR
    t = clock(length)
    for c in (-1,1):
        # First lip, collapsing middle and aerated trailing edge. Let the
        # white water arrive a little later on the far side of the listener.
        low = noise(t,40,-49,102,0,190,-1,360,-6,670,-21,1200,-55)
        mid = noise(t,160,-40,405,-3,850,0,1550,-7,2800,-23,6100,-57)
        high = noise(t,470,-46,1650,-6,3100,0,7200,-5,14500,-35)
        froth = np.maximum(.2, 1 + .24*band(t,12,24)+.15*band(t,66,120))
        if big:
            u = t - .11*c
            a = .16*fall(t,.36) + np.exp(-((u-.58)/.47)**2)
            b = np.exp(-((u-.72)/.37)**2)+.41*np.exp(-((u-1.28)/.68)**2)
            d = .8*np.exp(-((u-.82)/.27)**2)+.67*np.exp(-((u-1.38)/.55)**2)
        else:
            a = .96*fall(t,.11)+.36*np.exp(-((t-.23)/.115)**2)
            b = .69*fall(t,.16)+.57*np.exp(-((t-.106-.037*c)/.091)**2)
            d = .55*fall(t,.24)+.59*np.exp(-((t-.22-.074*c)/.165)**2)
        y = low*a + (.72*mid*b+.395*high*d)*froth
        put(x,y*shape(t,.004 if big else .0017, length*.31),0,.47,.75*c)
    if big:
        beads(x,.49,1.72,310,735,.46)
        # Give the last running sounds a little room before the crest arrives.
        x *= (.72+.28*rise(t-.35,.42))[:,None]
        # A little laughing, low-to-high answer as the water recedes.
        for at, m, d in [(1.10,62,.23),(1.42,57,.141),(1.65,59,.115),(1.83,62,.24)]:
            put(x,pipe(m,d,2.8),at,.48,.09)
            put(x,bubble(hz(m)*.82,.086,.49),at,.65,-.23)
        x += .14*room(x,1.2)
    else:
        beads(x,.012,.721,129,1160,.71)
        for at,f in [(0,225),(.064,344),(.12,510),(.26,750),(.42,670)]:
            put(x,bubble(f,.047,.86),at,.63,rng.uniform(-.34,.34))


def pop(x):
    t = clock(.25)
    put(x,bubble(415,.039,1.65),0,1)
    put(x,bubble(1210,.017,.56),.044,.42,.35)
    put(x,band(t,3900,4800)*fall(t,.012)*shape(t,.0009,.05),0,.51)
    put(x,sine(197*t)*fall(t,.028)*shape(t,.002,.03),0,.72)
    beads(x,.037,.142,12,1580,.31)


def tap(x):
    t = clock(.12)
    p = 643*t+.35*(1-fall(t,.006))
    y = (sine(p)+.61*sine(p*1.62)+.39*sine(p*2.33))*fall(t,.017)
    y += .38*band(t,2510,3800)*fall(t,.007)
    put(x,y*shape(t,.001,.023),0,1,-.09)
    put(x,bubble(330,.018,.13),.012,.46,.21)
    shell = (.45*sine(2160*t)+.32*sine(3880*t+.2))*fall(t,.019)
    put(x,shell*shape(t,.001,.027),.008,1,.12)


def gift(x):
    # A shell unwinds into a fan of tiny harp notes.
    for j,m in enumerate([62,69,74,78,83,90]):
        at = [0,.046,.097,.156,.229,.327][j]
        put(x,pearl(m,.154,.82),at,.81-.056*j,(j-2.5)*.215)
        put(x,string(m-12,.22,'nylon'),at,.44,.18)
    beads(x,0,.57,27,1430,.33)
    x += .28*room(x,.82)


def ready(x):
    # Two unhurried, rounded notes on a breathy downwards fourth.
    for at,m in [(0,76),(.248,71)]:
        put(x,pipe(m,.13,.38),at,.56,-.12)
        put(x,pearl(m-12,.123,.59),at,.81,.12)
        put(x,pearl(m+12,.067,.38),at+.009,.39,.24)
        put(x,pearl(m+19,.047,.34),at+.014,.39,-.18)
    x += .23*room(x,.75)


def goal(x):
    # A short pat-pat and a strummed sixth.
    for at,m in [(0,62),(.126,66),(.316,69)]:
        put(x,drum('rim',.81),at,.47,.28)
        put(x,string(m,.178,'nylon'),at,1.,-.26)
        put(x,pearl(m+12,.087),at,.45,.1)
    for j,m in enumerate([50,57,62,66,71]):
        put(x,string(m,.365,'piano'),.312+j*.014,.36,.42-j*.21)
    x += .24*room(x,.89)


def lamp(x):
    # Expand the pickup and first three notes of the main tune into a beacon.
    for at,m,hold in [(0,69,.19),(.197,74,.239),(.46,78,.237),(.722,76,.76),(1.48,74,.61)]:
        put(x,pearl(m,.286),at,.75,.056)
        put(x,pipe(m,hold),at,.62,-.11)
        put(x,string(m-12,hold,'piano'),at,.71,-.21)
    for j,m in enumerate([38,50,57,62,66,69,76]):
        pan = [-.04,.23,-.32,.47,-.64,.68,-.39][j]
        put(x,bow(m,1.32),.49+j*.038,.49 if j<5 else .31,pan)
        put(x,string(m,.91,'piano'),.691+j*.032,.59,pan)
    # The beam sweeps past, opening the spectrum and then dimming.
    t = clock(2.6)
    u = (t-.73)/1.19
    beam = np.zeros_like(t)
    for j,f in enumerate([690,1510,3100,6400]):
        beam += band(t,f,f*.96)*np.exp(-((u-.19*j)/.38)**2)
    beam *= shape(t,.91,.83)
    x[:,0] += .215*beam*rise(1-u,1.1)
    x[:,1] += .215*beam*rise(u+.29,1.1)
    for j,m in enumerate([81,86,88,90,93,95,98]):
        put(x,pearl(m,.152,.54),.827+.102*j,.236-.018*j,-.78+.26*j)
    x += .32*room(x,1.47)


def render(folder):
    folder.mkdir(parents=True,exist_ok=True)
    info = {}
    for j, name in enumerate(('shore','run')):
        x, info[name] = score(j == 1)
        write(folder,name,x,-18,True)
    (folder/'music.json').write_text(json.dumps(info,indent=2)+'\n', encoding='utf8')
    for name, d in DURATIONS.items():
        count = dict(light=6,step=4,jump=2).get(name,1)
        for i in range(count):
            x = empty(d)
            if count > 1:
                {'light':light,'step':footstep,'jump':jump}[name](x,i)
            elif name in ('splash','wave'):
                breaker(x,name=='wave')
            else:
                dict(slide=slide,hit=hit,pop=pop,gift=gift,ready=ready,lamp=lamp,
                     goal=goal,tap=tap)[name](x)
            write(folder,name+(str(i+1) if count>1 else ''),x,LEVELS[name])


if __name__ == '__main__':
    then = time.monotonic()
    render(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
    print(f'Tidelight rendered in {time.monotonic()-then:.2f} s')
