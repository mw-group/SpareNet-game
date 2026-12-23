#!/opt/homebrew/bin/python3
"""Dew Dye. Run with Python and NumPy. All times outside the score are seconds."""
import json
import sys
import wave
from pathlib import Path
import numpy as np

SR = 44100
BPM, BARS, METER = 102.4, 32, 4
BEAT = 60 / BPM
LENGTH = BEAT * METER * BARS
TAU = 2 * np.pi
SEED = 368522
rng = np.random.default_rng(SEED)
rand = rng.uniform
exp, sin = np.exp, np.sin


def time(d):
    return np.arange(round(d * SR)) / SR


def hz(n):
    return 440 * 2 ** ((n - 69) / 12)


def db(x):
    return 10 ** (x / 20)


def phase(f):
    return (TAU / SR) * np.cumsum(f)


def ramp(a):
    return .5 - .5 * np.cos(np.pi * np.clip(a, 0, 1))


def gate(t, attack, release):
    return ramp(t / attack) * ramp((t[-1] - t) / release)


def noise(t, lo, hi):
    # Smooth skirts keep transients localized even in very short noise bursts.
    n = len(t)
    f = np.fft.rfftfreq(n, 1 / SR)
    curve = (1 - exp(-(f / lo)**2)) * exp(-(f / hi)**2)
    x = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * curve, n)
    return x / (x.std() + 1e-10)


def flicker(t, step):
    knots = np.arange(0, t[-1] + step, step)
    return np.interp(t, knots, rng.standard_normal(len(knots)))


def mix(bus, x, at, gain=1., pan=0.):
    # A circular buffer for the music, a one-shot buffer for everything else.
    i = round(at * SR)
    y = (gain * x)[:, None] * np.sqrt([1 - pan, 1 + pan])
    if len(bus) == round(LENGTH * SR):
        i %= len(bus)
        cut = min(len(bus) - i, len(x))
        bus[i:i+cut] += y[:cut]
        bus[:len(x)-cut] += y[cut:]
    else:
        n = min(len(bus)-i, len(x))
        if n > 0:
            bus[i:i+n] += y[:n]


def blank(d):
    return np.zeros((round(SR * d), 2))


def room(bus, size, level, loop=False):
    # A handful of leaf-like reflections and a diffuse, rapidly darkening tail.
    t = time(size)
    n = len(bus) if loop else 1 << (len(bus) + len(t) - 1).bit_length()
    wet = np.zeros_like(bus)
    for ch in range(2):
        src = .68 * bus[:, ch] + .32 * bus[:, 1-ch]
        ir = (noise(t, 180, 4600) * exp(-9*t/size) +
              .48 * noise(t, 220, 1800) * exp(-5.8*t/size))
        ir *= ramp((t-.013)/.028) * ramp((t[-1]-t)/.02)
        ir /= np.linalg.norm(ir)
        for j, gain in enumerate([.5, -.31, .34, .26, -.2]):
            k = int(SR * (.009 + .008*j + rand(0,.006)))
            ir[k] += gain
        wet[:, ch] = np.fft.irfft(np.fft.rfft(src, n)*np.fft.rfft(ir, n), n)[:len(bus)]
    return bus + level * wet


def flute(n, d, vel, bend=0):
    # A soft wooden fipple. Pressure controls register, breath and vibrato.
    t = time(d + .095)
    waver = sin(TAU * rand(4.65,5.45) * t + rand(0,6))
    trem = waver * ramp((t-.072)/.23)
    flutter = flicker(t, .018)
    cents = (rand(-4,3) - 24*exp(-t/.024) + 11*trem + 2.4*flutter
             - 13*ramp((t-d+.02)/.105) + bend*100*exp(-t/.036))
    p = phase(hz(n) * 2**(cents/1200))
    breath = noise(t, 950, 4900)
    p += .015*breath
    wind = (1 + .045*trem + .025*flutter + .13*exp(-((t-.058)/.048)**2))
    tone = (sin(p) + (.135 + .103*vel)*sin(2*p+.6) + (.114+.085*exp(-t/.095))*sin(3*p+.2)
            + .054*sin(4*p+1) + .035*sin(5*p) + .019*sin(7*p))
    air = breath * (.047+.104*exp(-t/.042)) + .05*noise(t, 500, 1800)
    # Let long notes bloom, then lift the fingers before the next breath.
    wind *= 1 + .086*sin(np.pi*t/t[-1]) - .12*ramp((t-.12)/.57)
    articulation = .029 if d<.3 else (.052 if d>.7 else .042)
    return vel*(wind*tone*gate(t,articulation,.124) + air*gate(t,.017,.145))


def string(n, d, vel, bass=False):
    # Two polarizations of a plucked string, partials damped at different rates.
    f = hz(n) * 2**(rand(-3,3)/1200)
    t = time(d + .14)
    p = TAU*f*(t + (.00083 if bass else .00023)*(1-exp(-t/.024)))
    contact = rand(.175,.265) if bass else rand(.129,.215)
    x = np.zeros_like(t)
    for h in range(1, min(17, int(7300/f))):
        freq = f*h
        body = 1 + .4*exp(-((freq-195)/80)**2) + .28*exp(-((freq-510)/90)**2)
        weight = sin(np.pi*h*contact)/sin(np.pi*contact)/h**(1.48 if bass else 1.54)
        decay = (2.6 if bass else 2.15) + h*.46 + freq/850
        q = p*h*(1 + (.000055 if bass else .000023)*h*h)
        x += body*weight*exp(-decay*t)*(sin(q)+.33*sin(q*1.0022+.55))
    finger = noise(t, 330 if bass else 650, 1600 if bass else 4000)
    x += (.094 if bass else .185) * finger * exp(-t/.012)
    return vel*x*gate(t, .0045 if bass else .002, .142)


def keys(n, d, vel, felt=False):
    # The same little struck instrument with either a felt or a rubber beater.
    t = time(d + .12)
    p = TAU*hz(n)*t
    modes = ([(1,1,1.45),(2.003,.28,3),(3.012,.107,4),(5.04,.052,7),(7.13,.048,13)]
             if felt else [(1,1,3.14),(2.002,.17,5),(3.97,.307,10),(6.77,.149,20),(9.39,.057,31)])
    x = np.zeros_like(t)
    for ratio, a, rate in modes:
        q = ratio*p
        x += a*exp(-t*rate)*(sin(q)+.39*sin(q*1.003+rand(-.6,.6)))
    x += noise(t,500,3400)*.105*exp(-t/.012)
    return vel*x*gate(t,.009 if felt else .0028,.12)


def brush(kind):
    t = time(.26)
    if kind == 'heel':
        p = TAU*(94*t-.31*exp(-t/.006))
        x = (sin(p)+.32*sin(2*p))*exp(-19*t) + noise(t,100,850)*.27*exp(-50*t)
    elif kind == 'tick':
        x = (.47*sin(2180*t)+.25*sin(4029*t)+.24*sin(6990*t))*exp(-63*t)
        x += noise(t, 650,4300)*exp(-39*t)*.44
    elif kind == 'swish':
        return gate(t, .082, .171)*noise(t,1250,6200)*.26
    else:
        x = noise(t, 3900,10000)*exp(-34*t)*(1+.3*flicker(t,.002))
        return x*gate(t,.017,.04)
    return x*gate(t,.002,.04)


# Bass, alternate bass and the four strings, low to high.
chords = {
    'D': (38,45, [54,59,64,69]), 'G': (31,38,[54,59,62,69]),
    'F#m': (42,37,[52,57,61,68]), 'Bm': (35,42,[50,57,61,66]),
    'Em': (40,35,[52,55,62,66]), 'A': (33,40,[55,59,61,66]),
    'As': (33,40,[55,59,62,64]), 'Dmaj': (38,45,[54,57,61,64]),
    'F#7': (42,37,[52,58,61,66]), 'D7': (33,38,[54,60,64,69]),
    'D/F#': (30,38,[50,57,62,64]), 'Gm': (31,38,[52,58,62,69]),
    'B7': (35,42,[51,57,59,66]),
}
chart = """D G F#m Bm Em A Dmaj As
           D G F#m B7 Em A D D7
           G F#7 Bm D7 G D/F# Em A
           D G F#m Bm Em Gm D As""".split()

# Durations here are in eighth notes. Each entry is position, pitch, length.
# The little hop F# A E D changes voice on every return.
hook = [(0,66,1),(1,69,1.65),(3,76,1),(4,74,3.1)]
answer = [(0,71,2.5),(3,69,1),(4,66,1.45),(6,64,1.6)]
line = [
    hook, answer,
    [(1,64,1),(2,69,1.7),(4,73,1),(5,71,1),(6,69,1.4)],
    [(0,66,3.9),(5,62,1),(6,64,1),(7,66,.9)],
    [(0,67,1),(1,71,1.7),(3,78,1),(4,76,2.7)],
    [(0,73,2.5),(3,71,.92),(4,69,2.2),(7,64,.9)],
    [(0,66,4.8)], [(3,64,.94),(4,67,1),(5,66,1.8),(7,64,.83)],
    hook, [(0,71,2.6),(3,69,1),(4,66,2.5)],
    [(1,64,1),(2,69,1.7),(4,73,1),(5,71,1),(6,69,1.5)],
    [(0,68,2.7),(3,66,.9),(4,63,2.6)],
    [(0,64,1),(1,67,1.6),(3,74,.9),(4,71,2.6)],
    [(0,69,1.7),(2,67,.92),(3,66,.9),(4,64,1.7),(6,61,1.75)],
    [(0,62,4.7),(6,66,1.5)], [(0,69,2.5),(3,72,1),(4,76,2.8)],
    [(0,74,3.6),(4,71,1.8),(6,69,1.5)],
    [(0,70,2.9),(3,73,1),(4,76,2.2),(7,73,.82)],
    [(0,74,4.2),(5,71,1.12),(7,69,.86)],
    [(0,72,3),(3,69,1),(4,66,2.6)],
    [(1,67,1),(2,69,1.8),(4,71,1.7),(6,74,1.7)],
    [(0,76,2.4),(3,74,1),(4,69,2.6)],
    [(0,67,1),(1,71,1.6),(3,78,.9),(4,76,2.85)],
    [(0,73,2.7),(3,71,.95),(4,69,1.55),(6,64,1.5)],
    hook, answer,
    [(1,64,1),(2,69,1.7),(4,73,1),(5,71,1),(6,76,1.8)],
    [(0,74,3.6),(5,73,1),(6,71,1.6)],
    [(0,67,1),(1,71,1.65),(3,78,.9),(4,76,2.85)],
    [(0,74,2.5),(3,70,1),(4,67,1.75),(6,64,1.5)],
    [(0,66,2.5),(3,64,1),(4,62,3.1)],
    [(3,59,.9),(4,62,1.45),(6,64,1.38)]
]


def swell(n, duration):
    # Slowly opening inner voices, like a small harmonium behind the guitar.
    t = time(duration)
    reed = np.zeros_like(t)
    for tuning in [-.003, .004]:
        p = phase(hz(n)*(1+tuning+.0015*flicker(t,.09))) + rand(0,TAU)
        reed += sin(p)+.38*sin(2*p+.2)+.24*sin(3*p)+.14*sin(4*p+.8)+.068*sin(6*p)
    return reed*gate(t,.47,.53)*(1+.064*sin(19*t))


def music():
    bus = blank(LENGTH)
    solo = blank(LENGTH)
    beat = blank(LENGTH)
    for b, chord in enumerate(chart):
        root, alt, notes = chords[chord]
        def pos(s):
            return (b*4 + .5*s + (.060 if s%2 else 0))*BEAT
        lively = 8 <= b < 16 or 20 <= b < 29
        quiet = b < 2 or b in (6,7,16,17,30,31)
        # The bass sometimes walks into a chord from a diatonic neighbour.
        walk = {3:38,5:37,7:37,11:39,13:37,15:33,17:37,19:33,21:38,23:37,27:38,29:40}
        low = [(0, root, 1.72, 1)]
        if b != 31:
            low.append((4, alt if b%4 != 2 else root, .91 if b in walk else 1.41, .72))
        if b in walk:
            low.append((7,walk[b],.37,.49))
        for s,n,d,v in low:
            mix(bus,string(n,d*BEAT,v,True),pos(s)+rand(.002,.014),.258,-.025)

        # Thumb and fingers, occasionally brushing two adjacent strings.
        patterns = [
            [(0,'01'),(1,'2'),(3,'13'),(4,'0'),(6,'12')],
            [(0,'02'),(2,'1'),(3,'23'),(5,'0'),(6,'2'),(7,'1')],
            [(0,'0'),(1,'12'),(3,'3'),(4,'01'),(6,'2')],
            [(0,'012'),(2,'3'),(3,'2'),(5,'01'),(6,'13')],
        ]
        shape = patterns[(b+(b//8))%4]
        if quiet:
            shape = [(0,'01'),(2,'2'),(3,'3'),(5,'1'),(6,'2')]
        if b == 31:
            shape = [(0,'0123'),(3,'1'),(6,'02')]
        for s, fingers in shape:
            at = pos(s) + rand(-.011,.01)
            for i,k in enumerate(fingers):
                n = notes[int(k)]
                length = min((8-s)*.5*BEAT,rand(.32,.74))
                v = rand(.78,1.02)*(.78 if s in (2,5,7) else 1)
                mix(bus,string(n,length,v),at+.011*i,.133,-.34+.055*int(k))

        for s in ([0,5] if lively else [0]):
            for i,n in enumerate(notes[1:]):
                at = pos(s)+.014*i+rand(.002,.012)
                mix(bus,keys(n,min(1.45,(8-s)*.26),1,True),at,
                    (.060 if s else .082)*(.77 if quiet else 1),.42-.06*i)

        # One long breath under the middle eight, returning for the last cadence.
        if 16 <= b <= 23 or 27 <= b <= 29:
            for j,n in enumerate(notes[:3]):
                mix(bus,swell(n,4*BEAT+.19),pos(0)-.085,.026,[-.56,.49,.3][j])

        # Leave gaps in the accompaniment, particularly under the first phrase.
        if not quiet:
            for s in ([0,4,7] if lively and b%2 else [0,4]):
                mix(beat,brush('heel'),pos(s),.16 if s!=7 else .071)
            for s in ([2,6] if lively else [6]):
                mix(beat,brush('tick'),pos(s)+.017,.098,.18)
            mix(beat,brush('swish'),pos(2)-.08,.078,-.38)
        if 2 <= b < 30:
            for s in range(8):
                if (not lively and s%2==0) or (quiet and s!=3): continue
                at = pos(s)+rand(-.021,-.004)
                mix(beat,brush('grain'),at,[.031,.046,.036,.066,.025,.05,.03,.059][s],.36)

        wood = 8 <= b <= 14 or b in (6,7,30,31)
        for j,(s,n,d) in enumerate(line[b]):
            at = pos(s)+rand(-.009,.009)
            v = rand(.93,1.02)*(.84 if d<=1 else 1)*(.9 if n>=74 else 1)
            # Shape each four-bar phrase and taper the answering notes.
            v *= [1,.93,.96,.86,1.04,.94,.91,.84][b%8]
            if wood:
                mix(solo,keys(n,d*.29+.22,v),at,.355,.08)
            else:
                slide = -.65 if s==0 and b in (0,4,16,20,24,28) else 0
                mix(solo,flute(n,d*.281,v,slide),at,.232,-.055)
                if (b>=24 and (j<2 or d>=2.5)) or (b<6 and j==0):
                    mix(solo,keys(n,.49,v),at+.006,.118,.24)
        # Short replies fill rests rather than shadowing every note.
        fills = {
            1:[(6,71),(7,74)], 3:[(3,69),(4,73)], 5:[(6,73)],
            6:[(5,69),(6,73),(7,76)], 9:[(5,74),(6,76)],
            11:[(5,71),(6,69),(7,66)],14:[(3,69),(4,71)],
            16:[(3,66),(5,62),(7,59)],18:[(2,66),(3,69),(4,71)],
            19:[(6,69),(7,72)],21:[(5,66),(6,69),(7,74)],
            25:[(6,71),(7,74)],27:[(3,66),(4,69)],30:[(5,69),(6,66)]
        }
        for s,n in fills.get(b,[]):
            if wood:
                mix(solo,flute(n,.39 if s==fills[b][-1][0] else .212,1),pos(s),.137,-.23)
            else:
                mix(solo,keys(n,.53,1),pos(s),.133,.37)
    return room(bus,1.21,.14,True) + room(solo,1.62,.218,True) + beat


def weighted(x):
    # BS.1770 K weighting in the frequency domain at 44.1 kHz.
    z = exp((-2j*np.pi/len(x))*np.arange(len(x)//2+1))
    k = ((1.53084123005 - 2.65097999515*z + 1.16907907992*z*z) /
         (1 - 1.66365511326*z + .71259542807*z*z) *
         (1-z)**2 / (1 - 1.98916967363*z + .98919903579*z*z))
    return np.fft.irfft(np.fft.rfft(x,axis=0)*k[:,None],len(x),axis=0)


def level(x):
    return -.691 + 10*np.log10(np.sum(x*x)/len(x))


def write(path, name, x, target):
    # Circular filtering also preserves the music tail across the loop point.
    f = np.fft.rfftfreq(len(x),1/SR)
    eq = (1-exp(-(f/49)**4))*exp(-(f/15200)**6)
    if name == 'morning':
        eq *= db(3.3*f**2/(f**2+1550**2) - 1.24*exp(-((f-425)/280)**2))
    x = np.fft.irfft(np.fft.rfft(x,axis=0)*eq[:,None], len(x), axis=0)
    if name != 'morning':
        x *= gate(time(len(x)/SR), .00048, min(.026,len(x)/SR*.10))[:,None]
    x *= db(target-level(weighted(x)))
    # Round the very tips of transients without changing quieter material.
    over = np.maximum(abs(x)-.51,0)
    x = np.sign(x)*(np.minimum(abs(x),.51)+.267*np.tanh(over/.267))
    x += (rng.random(x.shape)-rng.random(x.shape))/32768
    with wave.open(str(path/(name+'.wav')),'wb') as w:
        w.setparams((2,2,SR,0,'NONE',''))
        w.writeframes(np.rint(x*32768).astype('<i2').tobytes())


def render(folder):
    rng.bit_generator.state = np.random.default_rng(SEED).bit_generator.state
    folder.mkdir(exist_ok=True, parents=True)
    write(folder, 'morning', music(), -18)
    meta = dict(tempo=BPM, bpm=BPM, beats_per_bar=METER, bars=BARS, seconds=LENGTH)
    (folder/'music.json').write_text(json.dumps({'morning':meta},indent=2)+'\n')
    rng.bit_generator.state = np.random.default_rng(SEED+1).bit_generator.state
    for name, sound, target in effects():
        write(folder, name, sound, target)


# Short sounds use the same tuning and resonances as the score. Sweeps are
# integrated as instantaneous frequencies to keep the phase continuous.
def bead(dest, at, f, vol, pan=0, life=.092, rise=.78, crisp=1):
    t = time(life)
    u = t/life
    p = phase(f*(1 + rise*(1-exp(-u*4.4)) + .055*sin(11*u)*exp(-u*4)))
    lip = noise(t,1200,5800)
    x = (sin(p + .2*exp(-28*u)*lip) + .32*exp(-5*u)*sin(2.025*p+.4)
         + .18*exp(-11*u)*sin(3.8*p) + crisp*.21*lip*exp(-22*u))
    x *= gate(t,.00095,.017)*exp(-4.35*u)
    mix(dest,x,at,vol,pan)


def sweep(dest, at, d, pitches, vol, pan=0, attack=.005, tilt=1., air=.04, reed=0):
    t = time(d)
    f = np.interp(t, np.linspace(0,d,len(pitches)), pitches)
    p = phase(f * (1+.003*flicker(t,.006)))
    x = sin(p+.17*sin(p*1.99)*exp(-22*t))
    x += .24*sin(2*p+.43) + .115*sin(3*p+.7) + .051*sin(4*p)
    if reed:
        # The ladybug's little voice. The mouth opens from a hum to a vowel
        # and closes again. Move the formants independently of the pitch.
        opening = sin(np.pi*t/d)**1.35
        formant = 610 + 365*opening
        second = 1730 - 290*opening
        buzz = np.zeros_like(t)
        for h in range(2,9):
            partial = h*f
            a = (.42*exp(-((partial-formant)/304)**2)
                 + .19*exp(-((partial-second)/385)**2)
                 + .065*exp(-((partial-2810)/530)**2))
            buzz += a*sin(h*p+.36*h)
        x += reed*buzz*(.7+.3*opening)
        x *= 1 + .042*flicker(t,.017) + .052*sin(TAU*5.4*t)*opening
    x += air*noise(t,650,4700)
    mix(dest,x*gate(t,attack,d*.49)*exp(-tilt*t/d),at,vol,pan)


def sparkle(dest, at, d, note, vol, pan=0, start=1.):
    t = time(d)
    p = TAU*hz(note)*(t + .033*(start-1)*(1-exp(-t/.033)))
    x = np.zeros_like(t)
    for r,a,k in [(1,1,3.75),(1.005,.41,4.8),(2.008,.27,6),(3.06,.15,10),(4.19,.09,14)]:
        if hz(note)*r < 14000:
            x += a*sin(r*p)*exp(-k*t/d)
    mix(dest,x*gate(t,.003,.038),at,vol,pan)


def airbrush(dest, at, d, lo, hi, vol, attack=.002, pan=0):
    t = time(d)
    x = noise(t,lo,hi)*gate(t,attack,d-attack)
    mix(dest,x,at,vol,pan)


def wings(dest, at, d):
    t = time(d)
    u = t/d
    beats = phase(68+58*u+5*sin(43*t))
    p = phase(279 + 314*u + 32*sin(beats) + 7*flicker(t,.006))
    flutter = (.55+.45*sin(beats))**2
    wing = (.64*sin(p)+.38*sin(2*p)+.2*sin(3*p)+noise(t,800,4700)*.49)*flutter
    wing *= gate(t,.044,.13)
    mix(dest,wing*(1-u),at,.37,-.32)
    mix(dest,wing*u,at,.36,.68)


def effects():
    x = blank(.12)
    mix(x,brush('tick')[:len(x)],0,.61)
    sweep(x,0,.063,[730,565,530],.64,tilt=3)
    airbrush(x,.003,.022,2300,7500,.083)
    yield 'tap',room(x,.19,.085),-27

    x = blank(.25)
    for at, pitch, v in [(0,349,.8),(.105,262,1)]:
        sweep(x,at,.102 if not at else .143,[pitch*1.09,pitch,pitch*.99,pitch*.91],
              v,reed=1.18,attack=.008,tilt=.72)
        airbrush(x,at,.026,220,1800,.17)
    yield 'nope',room(x,.25,.084),-21.5

    for i, (f, k) in enumerate([(330,1),(357,.94),(312,1.04)],1):
        x = blank(.25)
        bead(x,0,f*1.19,.53,life=.059,rise=-.43)
        sweep(x,.004,.221*k,[f,f*.81,f*1.13,f*1.79,f*2.62,f*3.05,f*3.28],
              .77,attack=.012,air=.09,tilt=1.13)
        airbrush(x,0,.173,1600,5700,.146,.053)
        bead(x,.067*k,f*2.1,.124,.27,life=.065,rise=1.3)
        yield 'shoot'+str(i),room(x,.29,.119),-25.5

    for i, f in enumerate([452,485,425],1):
        x = blank(.15)
        # A short tack as the contact patch spreads, then suction below it.
        bead(x,0,f*1.36,1,life=.099,rise=-.54,crisp=.72)
        bead(x,.004,f*3.73,.36,-.12,life=.049,rise=-.27,crisp=.52)
        bead(x,.016+i*.002,f*1.89,.41,.16,life=.069,rise=-.22)
        airbrush(x,0,.049,550,2500,.132)
        yield 'stick'+str(i),room(x,.21,.096),-26.1

    for i,f in enumerate([673,746],1):
        x = blank(.12)
        sweep(x,0,.108,[f*1.48,f*.84,f,f*1.18,f*1.19],.96,attack=.0014,tilt=2.4)
        sweep(x,0,.066,[f*3.24,f*2.1,f*2.65],.26,tilt=3.7)
        airbrush(x,0,.016,1700,7200,.21)
        yield 'bounce'+str(i),room(x,.24,.09),-25

    for i, (low,high) in enumerate([(74,78),(76,81)],1):
        x = blank(.4)
        bead(x,0,475, .76,life=.136,rise=.43)
        f,g = hz(low),hz(high)
        sweep(x,.009,.313,[f*.65,f*.68,f*.93,f,f,f],.55,-.32,.08,.29)
        sweep(x,.019,.307,[g*1.58,g*1.39,g*1.09,g,g,g],.42,.32,.072,.28)
        # A fine trail of eddies, from opposite sides towards the centre.
        for j in range(6):
            bead(x,.056+j*.018,(1.2+j*.21)*f,.116,(-1)**j*(.55-.09*j),
                 life=.060,rise=.41,crisp=.21)
        airbrush(x,.021,.282,2600,8000,.038,.107)
        for j,n in enumerate([low+12,high+12,low+19]):
            sparkle(x,.14+j*.039,.244-j*.036,n,.245-.041*j,(-1)**j*.39,.95)
        yield 'dye'+str(i),room(x,.41,.184),-23

    for i,n in enumerate([66,68,70,72],1):
        x = blank(.18)
        f = hz(n)
        bead(x,0,f,1,life=.118,rise=.91,crisp=.65)
        bead(x,.006,f*.69,.417,-.09,life=.077,rise=.51)
        bead(x,.023+rand(-.002,.002),f*2.24,.221,.19,life=.058,rise=.68)
        airbrush(x,0,.028,1560,6500,.093)
        yield 'pop'+str(i),room(x,.19,.093),-26

    x = blank(.7)
    mix(x,brush('tick'),0,.68)
    sweep(x,0,.47,[1530,1410,1030,690,467,255],.365,tilt=.33,air=.153)
    airbrush(x,0,.53,840,6000,.093,.28)
    for j,n in enumerate([86,81,78,76,74,71,69,66,64,62,57]):
        at = .018 + .058*j - .00165*j*j
        bead(x,at,hz(n),.46+.038*j,rand(-.59,.59),.123,.4)
    for j in range(17):
        at = rand(.433,.601)
        bead(x,at,rand(260,1350),rand(.14,.48),rand(-.78,.78),rand(.053,.113),.7)
    airbrush(x,.414,.18,220,2100,.183,.014)
    sweep(x,.427,.206,[293,202,156,123],.82,tilt=2)
    for j,n in enumerate([74,81,86]):
        sparkle(x,.462+j*.042,.235-j*.045,n,.47-j*.047,.32*j-.3)
    yield 'fall',room(x,.48,.15),-17.9

    x = blank(.6)
    bead(x,0,393,.63,life=.106)
    sweep(x,0,.244,[377,314,351,382,438,445,432],.65,attack=.022,reed=.6,tilt=.27)
    sweep(x,.206,.144,[408,441,480,464],.77,-.1,.012,.32,reed=.38)
    sweep(x,.326,.212,[545,659,692,600,589,621],.72,.1,.009,.39,reed=.4)
    wings(x,.197,.389)
    sparkle(x,.428,.171,86,.17,.48)
    yield 'wake',room(x,.383,.159),-19.7

    x = blank(.2)
    for at,p,notes in [(0,-.45,[890,511,383]),(.081,.45,[414,651,986])]:
        airbrush(x,at,.108,1400,4200,.161,.031,p)
        sweep(x,at,.11,notes,.54,p,.004,1.8)
    yield 'swap',room(x,.206,.083),-24

    x = blank(.7)
    bead(x,0,672,.41,life=.094)
    for i,n in enumerate([78,81,86,90]):
        sparkle(x,[0,.052,.114,.217][i],[.65,.61,.562,.454][i],n,
                [.48,.36,.62,.18][i],[-.14,.19,0,.38][i])
    airbrush(x,.018,.35,5100,11000,.039,.104)
    yield 'star',room(x,.625,.221),-19.7

    # A double-time reprise with a spread D6/9 ending.
    x = blank(2.4)
    for at, chord in [(0,[50,57,62,66]),(.626,[43,55,59,66]),(1.172,[38,57,62,66,71,76])]:
        for j,n in enumerate(chord):
            mix(x,string(n,.524 if at<1 else .96,1,j==0),at+j*.019,.29,rand(-.34,.34))
    for at,n,d in [(0,66,.144),(.158,69,.188),(.385,76,.112),(.505,74,.232),
                   (.786,71,.134),(.949,69,.15),(1.174,74,.69)]:
        mix(x,keys(n,d+.16,1),at,.54,.13)
        mix(x,flute(n,d,1,-.7),at,.61,-.127)
    for j,n in enumerate([78,81,83,88,90,93]):
        sparkle(x,1.24+.072*j,.73,n,.26-.02*j,(-1)**j*.4)
    airbrush(x,.937,.623,2200,8900,.076,.259)
    yield 'win',room(x,.817,.21),-17.2

    x = blank(1.8)
    for at,n in [(0,69),(.207,66),(.478,64),(.892,59),(1.224,62)]:
        mix(x,keys(n,.504,1,True),at,.38,.2)
    mix(x,string(35,1.15,1,True),0,.26,-.12)
    sweep(x,.123,1.23,[244,263,329,373,369,348,296,248,234,199],
          .67,-.14,.197,.32,.087,.82)
    # A quiet exhalation catches once before the last drop.
    airbrush(x,.584,1.05,390,2430,.112,.397)
    airbrush(x,1.18,.372,840,3120,.044,.061,.17)
    bead(x,1.298,392,.28,.13,.18,-.35)
    yield 'lose',room(x,.684,.18),-19.45


if __name__ == '__main__':
    render(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
