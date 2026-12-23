#!/opt/homebrew/bin/python3
"""Spider Solitaire. Render the score and all the foley from first principles."""
import json
import sys
import wave
from pathlib import Path

import numpy as np

SR = 44100
BPM, METER, BARS = 64, 4, 32
BEAT = 60 / BPM
LOOP = BEAT * METER * BARS
TAU = np.pi * 2
SEED = 321198
rng = np.random.default_rng(SEED)
F = np.float32


def frames(sec):
    return round(sec * SR)


def timeline(sec):
    return np.arange(frames(sec), dtype=F) / SR


def blank(sec):
    return np.zeros((frames(sec), 2), F)


def db(x):
    return 20 * np.log10(np.maximum(x, 1.e-12))


def gain(x):
    return 10 ** (x / 20)


def ramp(x):
    s = np.clip(x, 0, 1)
    return s*s*(3 - 2*s)


def noise(n):
    return rng.standard_normal(n, dtype=F)


def curve(n, points):
    return np.interp(np.fft.rfftfreq(n, 1/SR), *zip(*points)).astype(F)


def shade(x, points):
    return np.fft.irfft(np.fft.rfft(x) * curve(len(x), points), len(x))


def texture(n, points):
    x = shade(noise(n), points)
    return x / (np.std(x) + 1e-8)


def put(bus, at, sound, vol=1., pan=0., wrap=False):
    """Mono voices are panned before entering the shared room."""
    start = frames(at)
    if wrap:
        start %= len(bus)
    assert start >= 0
    size = min(len(bus)-start, len(sound))
    if size <= 0:
        return
    if sound.ndim == 1:
        sound = sound[:, None] * np.sqrt(np.array([1-pan, 1+pan], F))
    bus[start:start+size] += vol * sound[:size]
    if wrap and size < len(sound):
        bus[:len(sound)-size] += vol * sound[size:]


def convolve(x, h, loop):
    """Overlap-add with circular return of the entire reverb tail for the score."""
    n = 1 << (2*len(h)-1).bit_length()
    step = n - len(h) + 1
    y = np.zeros(len(x) + n, F)
    kernel = np.fft.rfft(h, n)
    for pos in range(0, len(x), step):
        y[pos:pos+n] += np.fft.irfft(np.fft.rfft(x[pos:pos+step], n)*kernel, n)
    if loop:
        m = min(n, len(x))
        y[:m] += y[len(x):len(x)+m]
    return y[:len(x)]


def room(bus, level, long=False, loop=False):
    # Independent left and right wall paths, then an increasingly diffuse field.
    t = timeline(2.65 if long else .093)
    result = bus.copy()
    for c in range(2):
        h = np.zeros_like(t)
        for delay, amount in zip([.009, .016, .021, .033, .048, .061],
                                 [1., -.67, .56, -.52, .44, .36]):
            i = frames((delay+rng.uniform(-.002,.002)) * (1 if long else .36))
            h[i] = amount
        h = shade(h, [(0,0),(160,1),(2000,.86),(7500,.25),(15000,0)])
        h /= np.linalg.norm(h)
        late = np.zeros_like(t)
        for band, decay, strength in [
            ([(0,0),(95,.4),(230,1),(550,.68),(1400,0)], 2.12, .72),
            ([(300,0),(810,1),(2100,.76),(5000,0)], 1.68, .57),
            ([(1900,0),(4300,1),(8000,.45),(14000,0)], .95, .27)]:
            tail = texture(len(t), band) * np.exp(-6.91*t/(decay if long else decay*.042))
            tail *= ramp((t-.014)/.046 if long else (t-.003)/.006)
            late += tail * (strength/np.linalg.norm(tail))
        h = (.61*h + late) if long else (.85*h + .55*late)
        send = .7*bus[:,c] + .3*bus[:,1-c]
        result[:,c] += level*convolve(send, h, loop)
    return result


def loudness(x, block, hop):
    # BS.1770 K-weighting at 44.1 kHz. Evaluate both biquads in the frequency domain.
    f = np.arange(len(x)//2+1) * (1./len(x))
    z = np.exp(-2j*np.pi*f)
    h = (1.53084123-2.65097999*z+1.16907908*z*z)/(1-1.66365511*z+.71259543*z*z)
    h *= (1-2*z+z*z)/(1-1.98916967*z+.98919904*z*z)
    w = np.abs(h).astype(F)
    del f, z, h
    p = sum(np.fft.irfft(np.fft.rfft(ch)*w, len(x))**2 for ch in x.T)
    s = np.cumsum(np.r_[0., p], dtype=np.float64)
    q = (s[block::hop]-s[:-block:hop])/block
    return -.691 + .5*db(q.mean()), -.691 + .5*db(q.max())


def write(folder, name, x, target, music=False):
    if music:
        reference, _ = loudness(x, frames(.4), frames(.1))
    else:
        # Include the quiet space behind a card, but also control the short attack.
        x *= ramp(np.arange(len(x), dtype=F)[:,None]/12)
        fade = min(round(len(x)*.16), frames(.1))
        x[-fade:] *= ramp(np.arange(fade, dtype=F)[::-1,None]/fade)
        avg, high = loudness(x, frames(.06), frames(.005))
        reference = .65*avg + .35*high
    x *= gain(target-reference)
    # Smooth headroom for the very tips of paper impacts.
    edge = gain(-4.5)
    room_left = gain(-2.05) - edge
    mask = np.abs(x) > edge
    v = x[mask]
    x[mask] = np.sign(v)*(edge+room_left*np.tanh((np.abs(v)-edge)/room_left))
    print(f'{name:10s} {len(x)/SR:7.3f}s   peak {db(np.max(np.abs(x))):6.2f} dBFS'
          f'   softened {mask.sum()/x.size:.5%}', flush=True)
    # TPDF dither is only added at the final word-length conversion.
    with wave.open(str(folder / (name+'.wav')), 'wb') as out:
        out.setparams((2, 2, SR, 0, 'NONE', ''))
        for i in range(0, len(x), SR):
            y = x[i:i+SR] * 32768
            y += rng.random(y.shape, dtype=F) - rng.random(y.shape, dtype=F)
            out.writeframesraw(np.rint(y).astype('<i2').tobytes())


def pitch(midi):
    return 440 * 2**((midi-69)/12)


def piano(key, hold, touch, muted=False):
    """Felt upright. Each string has a prompt and an aftersound component."""
    freq = pitch(key) * 2**((key-60)**3 * .00000019)
    t = timeline(hold + (.21 if muted else .78))
    k = key - 60
    strike = .128 + .009*np.sin(3.9*key) + rng.uniform(-.003,.003)
    stiffness = .000105*2**(k/18) + .00008*2**(-k/10)
    # Slow beating between strings, with a slightly different unison on each key.
    split = .00087 + .00028*np.sin(key*1.7)
    a = np.zeros_like(t)
    u = TAU*freq*t
    for j in range(1, min(24, int(10400/freq))+1):
        f = j*freq
        # Strike position, bridge admittance and hammer hardness shape the partials.
        amp = (np.sin(np.pi*strike*j)/.4) * j**(-1.24+.11*touch)
        amp *= (1+.12*np.sin(f*.035)+.08*np.cos(f*.011))
        amp /= 1 + (f/(990+1850*touch))**2
        if j == 1:
            amp *= min(1., .68+freq/425)
        stretch = j*np.sqrt(1+stiffness*(j*j-1))
        phi = rng.uniform(-.22,.22)
        decay = (.51+.00225*freq+.27*(j-1)**.82) * (2.65 if muted else 1)
        angle = u*F(stretch)
        strings = np.sin(angle+phi) + .58*np.sin(angle*F(1+split)+phi-.09*j)
        if key > 44:
            strings += .43*np.sin(angle*F(1-split*.83)+phi+.06*j)
        a += F(amp)*strings*np.exp(-t*F(decay))
    a *= (.67+.33*np.exp(-t*(6+freq*.012))) * ramp(t/(.003+1.22/freq))
    # Hammer felt on wire, little wooden action noise and the dampers returning.
    n = frames(.094)
    knock = texture(n, [(0,0),(84,.4),(220,1),(510,.42),(1350,.15),(3900,.04),(7200,0)])
    a[:n] += knock*.20*np.exp(-t[:n]*68)*ramp(t[:n]/.002)
    release = np.maximum(t-hold, 0)
    a *= np.exp(-release*(39 if muted else 10))*ramp((t[-1]-t)/.047)
    return a * F(touch**1.28 * 2**(-k/93))


def bow(key, length, energy):
    """Soft, non-solo low strings. Each bow grows and recedes at its own rate."""
    t = timeline(length)
    f = pitch(key)
    a = np.zeros_like(t)
    for voice in range(3):
        rate = rng.uniform(4.25,5.1)
        drift = np.interp(t, np.linspace(0,length,int(length*4)),
                          rng.uniform(-.0017,.0017,int(length*4))).astype(F)
        vib = np.sin(TAU*rate*t + .26*np.sin(5*t) + voice) * .0024*ramp(t/.85)
        phase = np.cumsum((1+drift+vib+.0019*(voice-1))*(TAU*f/SR),
                          dtype=np.float64).astype(F)
        body = np.zeros_like(t)
        for j in range(1,13):
            aj = (1+.24*np.sin(.031*j*f))/(j**1.04 * (1+(j*f/1430)**2))
            body += F(aj)*np.sin(phase*j+rng.uniform(0,TAU))
        a += body*(1 + .13*np.sin(t*3.5+2*voice))
    a += .06*texture(len(t), [(0,0),(220,.2),(720,1),(2400,.5),(6800,0)])
    return energy*a*ramp(t/min(1.28,length*.41))*ramp((length-t)/min(1.59,length*.46))


# Lamplight. Each bar has bass, inner voices, and a separately phrased right hand.
# The five-note idea A E D | C A first hangs on the ninth, then finds its way home.
# Melody entries are (beat from zero, MIDI note, held beats, touch in hundredths).
SCORE = [
    # A. Down the stairs, D minor to the dominant
    (38, (45,53,60,64), [(.47,69,.84,72),(1.54,76,.79,75),(2.47,74,1.76,81)]),
    (36, (48,52,57,65), [(.51,72,1.11,69),(1.96,69,1.44,65),(3.52,67,.42,48)]),
    (34, (41,50,57,60), [(.02,65,1.29,64),(1.51,72,.8,71),(2.53,74,1.26,69)]),
    (33, (48,53,57,60), [(.04,72,1.43,67),(1.56,69,1.13,59),(3,64,.42,48),(3.52,65,.46,54)]),
    (31, (43,50,53,58), [(0,62,1.26,60),(1.54,69,.76,70),(2.48,67,1.53,71)]),
    (41, (45,50,57,60), [(.47,65,1.02,64),(1.53,64,.47,56),(2.02,62,1.65,59)]),
    (40, (46,50,55,62), [(.94,67,.83,61),(2,74,.86,71),(3.04,70,.93,63)]),
    (33, (45,52,55,61), [(.01,69,1.3,65),(1.53,67,.47,56),(2.05,64,.91,56),(3.09,61,.65,46)]),

    # A'. A later entrance, a higher answer, and a turn towards the relative major
    (38, (45,53,60,64), [(0,62,1.22,58),(1.51,69,.88,66),(2.51,76,.85,72),(3.53,74,1.18,77)]),
    (36, (43,52,57,60), [(1.02,72,1.2,65),(2.55,69,1.21,61)]),
    (34, (41,50,57,60), [(.01,65,.98,63),(1.02,69,.43,55),(1.53,72,1.3,71),(3.02,77,1.41,76)]),
    (36, (43,50,58,64), [(.54,76,.84,69),(1.56,74,.47,60),(2.05,72,1.81,64)]),
    (41, (48,52,57,60), [(.52,69,.83,56),(1.54,67,.87,62),(2.57,65,1.46,68)]),
    (40, (46,50,55,61), [(.46,67,.85,56),(1.54,70,.47,62),(2.04,69,.87,63),(3.07,64,.82,52)]),
    (38, (45,50,53,60), [(.01,65,1.35,67),(1.53,64,.47,53),(2,62,1.92,59)]),
    (36, (43,51,58,57), [(.54,67,.82,57),(1.5,63,.48,53),(2.07,65,.82,56),(3.52,60,.4,46)]),

    # B. The inner part comes forward and the top part takes a longer breath
    (34, (41,50,53,57), [(0,62,1.82,64),(2,65,.44,57),(2.52,69,1.71,71)]),
    (34, (48,52,55,62), [(.53,67,.79,61),(1.53,64,.54,60),(2.57,62,.44,53),(3.05,60,.93,54)]),
    (33, (40,48,55,59), [(0,64,1.33,62),(1.54,71,.81,68),(2.55,69,1.74,72)]),
    (38, (45,48,55,54), [(.5,67,.94,64),(1.57,66,1.29,64),(3.01,69,.82,65)]),
    (31, (43,50,53,58), [(.01,70,1.27,72),(1.51,74,.94,74),(2.54,81,1.23,72)]),
    (36, (43,50,58,64), [(.04,79,1.25,70),(1.51,76,.44,61),(2.02,74,.84,62),(3.03,72,1.11,65)]),
    (41, (48,52,57,60), [(.51,69,.97,61),(1.56,67,.83,57),(2.57,65,1.45,62)]),
    (33, (45,52,55,61), [(.5,64,1.18,56),(2.04,62,.81,52),(3.06,61,.88,53)]),

    # A''. The old question, first lower and then in the light again
    (38, (45,53,57,60), [(.48,57,.97,61),(1.53,64,.83,65),(2.47,62,1.81,68)]),
    (36, (43,52,55,65), [(.5,60,1.27,63),(2.04,57,1.33,57),(3.53,60,.39,52)]),
    (34, (41,50,57,60), [(.01,62,1.27,60),(1.56,65,.88,60),(2.56,69,1.18,67)]),
    (33, (48,53,57,64), [(.06,72,1.8,68),(2.05,69,.96,60),(3.05,67,.9,56)]),
    (31, (43,50,53,58), [(.01,65,1.21,62),(1.49,72,.87,67),(2.49,70,1.63,69)]),
    (36, (43,50,58,60), [(.49,69,1.23,64),(2.03,67,1.02,58),(3.09,64,.81,52)]),
    (33, (48,53,57,60), [(.01,65,1.82,62),(2.51,60,.79,49),(3.56,64,.42,47)]),
    (33, (45,52,55,57), [(.05,62,1.67,55),(2.03,61,1.06,49),(3.39,64,1.02,55)]),
]

# Individual left-hand gestures. Grouped notes are rolled from the bottom.
PATTERNS = [
    [(.52,'0'),(1,'12'),(2.04,'3'),(3.54,'1')],
    [(.54,'1'),(1.05,'23'),(2.52,'0'),(3.06,'2')],
    [(.48,'0'),(1.03,'1'),(1.55,'2'),(2.96,'13')],
    [(.56,'12'),(1.98,'0'),(2.59,'13')],
    [(.51,'0'),(1.51,'12'),(2.5,'3'),(3.54,'0')],
    [(.04,'0'),(1.02,'12'),(2.55,'1'),(3.06,'3')],
    [(.52,'0'),(1.05,'12'),(2.45,'3'),(3.08,'1')],
    [(.55,'01'),(1.54,'2'),(3.04,'3')],
]
GESTURE = [0,1,2,3,4,1,5,7, 3,0,4,6,2,6,1,6, 2,5,0,6,4,3,1,7, 3,5,2,1,0,6,3,7]
DYNAMICS = [.96,.93,.99,.93, 1,.92,.95,.87, .97,.94,1.02,.98, .96,.93,.93,.87,
            .94,.94,.97,.99, 1.06,1.03,.98,.9, .9,.88,.94,.98, 1,.96,.93,.94]


def lamplight():
    bed = blank(LOOP)
    assert len(SCORE) == BARS
    # A tiny shared ebb in the pulse, periodic over one complete chorus.
    def seconds(b):
        return b*BEAT+.039*np.sin(TAU*b/16)+.018*np.sin(TAU*b/4-.7)

    def play(b, key, beats, velocity, pan):
        start = seconds(b) + rng.normal(0,.009)
        note = piano(key, seconds(b+beats)-seconds(b), velocity*rng.uniform(.965,1.035))
        put(bed, start, note, 1, pan+.07*np.sin(key*3.52), True)

    for i,(bass, chord, line) in enumerate(SCORE):
        b, dyn = i*4, DYNAMICS[i]
        split = i in (13,15,19)
        play(b-.013, bass, 1.87 if split else 3.79, (.395 if i==0 else .46)*dyn, -.23)
        if split:
            play(b+1.99, {13:33,15:41,19:42}[i], 1.91, .425*dyn, -.18)
        for pos, keys in PATTERNS[GESTURE[i]]:
            for ix, idx in enumerate(keys):
                key = chord[int(idx)]
                if any(k == key and abs(pos-on)<.42 for on,k,_,_ in line):
                    continue
                stop = 1.94 if split and pos < 2 else 3.99
                dur = max(.29, min(stop-pos, rng.uniform(1.41,2.65)))
                play(b+pos+ix*.029, key, dur, dyn*(.344+.042*(idx=='1')), -.105)
        for pos,key,dur,touch in line:
            play(b+pos,key,dur,touch*.01*dyn, .11+.006*(key-65))

    # A low countermelody, with open space at the beginning of each return.
    for bar,offset,key,beats in [
        (1,1,53,4.4),(2,1,50,5.9),(3,2.5,48,2.6),(4,1,46,3.4),(5,.1,45,4.1),
        (6,0,43,5.3),(7,1,40,3.1),(9,0,52,4.2),(10,0,53,4.6),(11,0,55,4.4),
        (12,0,57,4.4),(13,0,55,4.5),(14,0,53,4.4),(15,0,51,4.1),
        (16,0,50,4.3),(17,0,52,4.2),(18,0,48,4.6),(19,0,50,3.6),(19,2,54,2.4),
        (20,0,55,4.6),(21,0,52,4.5),(22,0,53,4.6),(23,0,52,3.9),
        (26,1,53,5.7),(27,2,52,2.5),(28,0,50,5.8),(29,1.5,48,4.6),
        (30,2,45,8.1)]:
        put(bed, seconds(4*bar+offset)-.27, bow(key,beats*BEAT,.124), 1, .24, True)

    bed = room(bed,.115,True,True)
    t = timeline(LOOP)
    # Distant rain behind glass. All slow fluctuations close on whole cycles.
    rain = [(0,0),(110,.1),(380,1),(1000,.61),(3200,.23),(6200,.073),(11000,0)]
    breeze = .011*(1+.13*np.sin(TAU*5*t/LOOP)+.10*np.cos(TAU*13*t/LOOP))
    common = texture(len(t),rain)
    for c in range(2):
        bed[:,c] += breeze*(.55*common + .82*texture(len(t),rain))
        bed[:,c] = shade(bed[:,c], [(0,0),(32,0),(65,.79),(115,.91),(230,.9),
                                     (420,1),(950,1.1),(2400,1.05),(7800,.78),(16000,0)])
    return bed


# Friction on felt, the much drier coated stock, and the leading edge.
CLOTH = [(0,0),(120,.17),(390,.85),(820,1),(1550,.53),(3300,.17),(7000,.025),(9700,0)]
STOCK = [(0,0),(190,.12),(510,.52),(1050,.96),(1780,.76),(2600,1),
         (3900,.64),(6400,.39),(9400,.16),(15000,0)]
EDGE = [(0,0),(510,.09),(1540,.42),(3100,1),(5100,.73),(6900,.57),(11000,.22),(16900,0)]
BODY = [(0,0),(90,.24),(240,.92),(440,1),(850,.41),(1700,.1),(4100,0)]


def rub(length, start=.25, end=.55, hard=.4, bend=0.):
    """A moving friction patch. Contact area and speed vary independently."""
    t = timeline(length)
    n = len(t)
    s = t / t[-1]
    env = np.sin(np.pi*s.clip(0,1)).clip(0)**.68
    env *= np.interp(s,[0,start,(start+end)/2,end,1],[.21,.94,1,.89,.19])
    pressure = np.interp(s, np.linspace(0,1,round(length*170)+3),
                         rng.uniform(.45,1.31,round(length*170)+3))
    dry = np.clip(hard+bend*(s-.5),0,1)
    x = texture(n,CLOTH)*(1-dry) + texture(n,STOCK)*dry
    # Slightly raised fibres give an uneven train of short scratches.
    flecks = np.zeros(n,F)
    for _ in range(round(length*410)):
        i = rng.integers(n-110)
        flecks[i:i+110] += rng.uniform(.35,1.47)*np.hanning(110)
    x += texture(n,EDGE)*flecks*(.08+.29*dry)
    return x*env*pressure.astype(F)


def flex(scale, bright=.58, curl=0.):
    """Impulse response of flexing stock, including two corners hitting apart."""
    t = timeline(.073)
    a = np.zeros_like(t)
    for mode, weight, decay in [(243,.72,.012),(438,1.,.0091),(697,.87,.0076),
                                 (1010,.62,.0062),(1490,.53,.0059),(2160,.46,.0041),
                                 (2880,.4,.0033),(4320,.21,.0027)]:
        freq = mode*scale*rng.uniform(.89,1.11)
        phase = TAU*freq*(t+curl*.005*(1-np.exp(-t/.005)))
        a += np.sin(phase+rng.uniform(-.5,.5))*np.exp(-t/decay)*weight
    a += texture(len(t),BODY)*.69*np.exp(-t/.012)
    a += texture(len(t),STOCK)*(.44+bright)*np.exp(-t/.0085)
    a += texture(len(t),EDGE)*bright*np.exp(-t/.0039)
    a *= ramp(t/.00056)*ramp((t[-1]-t)/.008)
    return a


def knock(freq, decay, bite=.23):
    # Damped wood through the baize, with a soft fingertip attack.
    t = timeline(min(.14,decay*7))
    a = texture(len(t),CLOTH)*np.exp(-t/.006)*(.49+bite)
    a += texture(len(t),STOCK)*bite*np.exp(-t/.0035)
    for k, weight in [(1,1),(1.52,.65),(2.29,.41),(3.81,.21)]:
        a += weight*np.sin(TAU*k*freq*t)*np.exp(-t*(.66+.36*k)/decay)
    return a*ramp(t/.0013)*ramp((t[-1]-t)/.011)


def land(bus, at, strength, pan, weight=1., quick=False):
    # Heel, flat, then the faint chatter of the still-free edge.
    delay = rng.uniform(.0034,.0076) / weight
    scale = rng.uniform(.92,1.09)/weight**.7
    put(bus, at, flex(1.34*scale,.66,.13), strength*.34, pan)
    put(bus, at+delay, flex(.88*scale,.29,-.15), strength, pan)
    put(bus, at+delay*1.41, knock(184*scale,.012,.08), strength*.45, pan)
    put(bus, at+delay+rng.uniform(.009,.017), flex(1.21*scale,.55), .21*strength, pan)
    if not quick:
        put(bus, at+delay, rub(.073,.09,.36,.53,-.61), strength*.18, pan)


def card(action, i):
    pan = rng.uniform(-.095,.095)
    if action == 'lift':
        a = blank(.12)
        offset = [.039,.049,.035][i]
        put(a, 0, knock(345,.007,.18), .21, pan)
        put(a, .001, rub(.087,.18,.61,.32,.57), .61, pan)
        put(a, offset, flex([1.31,1.16,1.44][i],.64,-.31), .37, pan+.08)
        put(a, offset+.007, rub(.063,.1,.38,.65,.15), .28, pan+.15)
    elif action == 'place':
        a = blank(.16)
        offset = [.014,.009,.018,.012][i]
        put(a, 0, rub(.045,.13,.31,.58,-.35), .35, pan-.06)
        put(a, 0, flex(1.36,.49), .17, pan)
        land(a, offset, 1, pan, [1.,1.12,.93,1.06][i])
        # The fingertips mute the sharpest edge as the card goes down.
        a = 3.7*np.tanh(a/3.7)
        put(a, offset+.023, rub(.108,.09,.23,.24,-.46), .089, pan)
    elif action == 'flip':
        a = blank(.2)
        apex = [.062,.073,.056][i]
        put(a, 0, flex(1.23,.52,-.27), .42, -.14)
        put(a, .002, rub(.124,.15,.77,.51,.81), .37, -.08)
        put(a, apex, flex(.99,.93,-.43), .73, .03)
        put(a, apex+.008, flex(1.52,.79,-.14), .41, .09)
        put(a, apex+.01, rub(.093,.2,.49,.59,-.73), .34, .14)
        land(a, apex+.055, .69, .14, 1.02)
    return a


def distribute(count):
    row = count == 10
    a = blank(.8 if row else 1.5)
    for i in range(count):
        col = i%10
        pan = -.41+.82*col/9
        at = i*(.074 if row else .02614)
        if i:
            at += rng.uniform(-.0015,.0015)
        volume = rng.uniform(.81,1.06) * (1.12 if not col else 1.)
        put(a, at, flex(1.53,.83,-.19), volume*.26, -.28)
        put(a, at+.001, rub(.065 if row else .038,.15,.47,.64,-.65), volume*.36, pan/2)
        land(a, at+(.028 if row else .009), volume, pan, rng.uniform(.89,1.1), True)
    return a


def complete():
    a = blank(1.6)
    # Thirteen cards fan in, speeding up as the gap closes.
    for i in range(13):
        s = i/12
        at = .89*(1.41*s-.41*s*s)
        pan = -.41+.51*s
        put(a, at, rub(.09,.21,.68,.63,.41), .27+.12*s, pan)
        put(a, at, flex(1.46-.31*s,.30), .081, pan)
        land(a, at+.03, .64+.28*s, pan, .87+.24*s, True)
    # One weighty packet moves away and comes to rest.
    put(a, .77, rub(.49,.27,.75,.39,-.54), .39, .11)
    put(a, .97, rub(.36,.3,.64,.24,-.43), .48, .31)
    land(a, 1.235, .81, .36, 1.48)
    put(a, 1.244, knock(152,.039,.05), .8, .36)
    for at,key,amp in [(.29,57,.26),(.64,64,.27),(.97,74,.38),(1.25,50,.31)]:
        put(a, at, piano(key,.32,.58,True), amp, .15*at)
    return a


def controls():
    a = blank(.1)
    put(a, 0, knock(524,.009,.34))
    put(a, .011, knock(757,.006,.21), .41)
    yield 'tap',a,-28.4

    a = blank(.2)
    put(a, 0, knock(336,.017,.04), 1., -.06)
    put(a, .086, knock(253,.021,.02), .85, .06)
    put(a, .005, rub(.162,.11,.65,.1,-.2), .107)
    yield 'nope',a,-25.9

    a = blank(.25)
    put(a, 0, flex(1.14,.4), .22,.21)
    put(a, .001, rub(.164,.12,.51,.51,.6), .5,.19)
    put(a, .063, rub(.162,.32,.78,.42,-.82), .49,-.11)
    land(a, .17,.58,-.22,1.09)
    yield 'undo',a,-24

    a = blank(.5)
    put(a, 0, knock(479,.014,.09), .44,-.14)
    put(a, .004, piano(69,.125,.54,True), .67,-.14)
    put(a, .133, knock(623,.012,.11), .24,.09)
    put(a, .136, piano(76,.19,.51,True), .8,.09)
    yield 'hint',a,-23


def solved():
    # Re-harmonize the question as a quiet F6/9, still leaving D in the light.
    a = blank(3.5)
    for at,key,hold,v in [
        (0,41,2.6,.39),(.042,48,2.53,.30),(.071,57,2.44,.32),(.116,69,.57,.51),
        (.49,76,.42,.59),(.88,74,.55,.62),(1.21,60,1.51,.45),(1.46,72,.53,.68),
        (1.85,53,1.09,.43),(1.9,60,1.04,.38),(1.95,67,1.,.42),(2.,69,.98,.59)]:
        put(a, at, piano(key,hold,v), 1, (key-60)*.011)
    for key in [45,53,60]:
        put(a, .07, bow(key,3.23,.154), 1, .13)
    put(a, 0, rub(.74,.09,.34,.44,-.62), .083, -.1)
    # Let the resolution ring a little longer than the question.
    a *= np.interp(timeline(3.5),[0,.18,.6,1.55,2,2.56,3.15,3.5],
                   [.86,.84,1,1.15,.94,1.38,1.48,1.])[:,None]
    return room(a,.105,True)


def main(folder):
    global rng
    folder.mkdir(exist_ok=True, parents=True)
    rng = np.random.default_rng(SEED)
    write(folder,'lamplight',lamplight(),-18,True)
    meta = {'lamplight':dict(bpm=BPM, beats_per_bar=METER, bars=BARS, seconds=LOOP)}
    (folder/'music.json').write_text(json.dumps(meta,indent=2)+'\n', encoding='utf-8')
    rng = np.random.default_rng(SEED+1)
    for action,count,level in [('lift',3,-26.3),('place',4,-25.9),('flip',3,-23.5)]:
        for i in range(count):
            write(folder,action+str(i+1),room(card(action,i),.145),level)
    for name,x,target in controls():
        write(folder,name,room(x,.14),target)
    write(folder,'row',room(distribute(10),.17),-21)
    write(folder,'deal',room(distribute(54),.185),-20)
    write(folder,'suit',room(complete(),.19),-17.55)
    write(folder,'win',solved(),-17.35)


if __name__ == '__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
