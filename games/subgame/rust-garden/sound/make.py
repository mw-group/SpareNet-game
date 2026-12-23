#!/opt/homebrew/bin/python3
"""Rust Garden. A small stereo instrument workshop, score and sound renderer."""
import json
from pathlib import Path
import sys
import wave

import numpy as np

SR = 44100
TAU = 2 * np.pi
SEED = 812733
rng = np.random.default_rng(SEED)
exp, sin, tanh = np.exp, np.sin, np.tanh


def clock(seconds):
    return np.arange(round(seconds * SR)) / SR


def hz(key):
    return 440. * 2 ** ((key - 69) / 12)


def ramp(x):
    x = np.clip(x, 0., 1.)
    return x*x*(3 - 2*x)


def edge(t, attack=.001, release=.008):
    return ramp(t/attack) * ramp((len(t)/SR - t)/release)


def ring(t, decay, attack=.0008):
    return exp(-t/decay) * edge(t, attack)


def sweep(t, start, finish, tau):
    # Integral of a pitch travelling exponentially from start to finish.
    return TAU * (finish*t + (start-finish)*tau*(1-exp(-t/tau)))


def phase(freq):
    return np.cumsum(freq) * (TAU/SR)


def air(t, center, width):
    # A fresh band of shaped turbulence every time. Width is in octaves.
    f = np.fft.rfftfreq(len(t), 1/SR)
    spectrum = np.exp(-.5*(np.log2(np.maximum(f, 1)/center)/width)**2)
    spectrum *= ramp((19000-f)/4000)
    a = np.fft.irfft(np.fft.rfft(rng.standard_normal(len(t))) * spectrum, len(t))
    return a / (np.std(a)+1e-10)


def modes(t, root, ratios, weights, decay, attack=.0007):
    x = np.zeros_like(t)
    for i, (ratio, w) in enumerate(zip(ratios, weights)):
        x += w * sin(TAU*root*ratio*t + .23*i) * exp(-t*(1+.33*i)/decay)
    return x*edge(t, attack)


def pan(pos):
    return np.sqrt([1-pos, 1+pos])


def stereo(d):
    return np.zeros((round(SR*d), 2), dtype=float)


def put(buf, seconds, signal, level=1., pos=0., wrap=False):
    i = round(seconds*SR)
    if wrap:
        i %= len(buf)
    if signal.ndim == 1:
        signal = signal[:, None]
    data = signal * (level*pan(pos))
    n = min(len(buf)-i, len(data))
    buf[i:i+n] += data[:n]
    if wrap and n < len(data):
        buf[:len(data)-n] += data[n:]


def weight(f):
    # ITU BS.1770 K weighting at 44.1 kHz, expressed as power gain.
    z = np.exp(-1j*TAU/SR*f)
    shelf = (1.530841230050347 - 2.650979995154729*z + 1.169079079921587*z*z) / (
        1 - 1.663655113256020*z + .712595428073225*z*z)
    high = (1-2*z+z*z) / (1 - 1.989169673629795*z + .989199035787039*z*z)
    return abs(shelf*high)**2


def level(x):
    # Ungated for short sounds. The score stays well above the relative gate.
    n = min(65536, len(x))
    w = weight(np.fft.rfftfreq(n, 1/SR))
    power = 0.
    for i in range(0, len(x), n):
        fft = np.fft.rfft(x[i:i+n], n, axis=0)
        power += np.sum(w[:, None]*abs(fft)**2)
    return -.691 + 10*np.log10(2*power/n/len(x) + 1e-15)


def master(x, target, loop=False):
    # Roll away diaphragm travel below the useful register. For the score
    # use a periodic, zero-phase filter. Taper only one-shot endpoints.
    n = len(x)
    f = np.fft.rfftfreq(n,1/SR)
    eq = f**4/np.sqrt(f**8+34.**8)
    eq *= 1-ramp((f-16200)/4850)
    if loop:
        eq *= 1+.115*ramp((f-900)/3600)-.073*exp(-((f-480)/275)**2)
    for c in (0,1):
        x[:,c] = np.fft.irfft(np.fft.rfft(x[:,c])*eq,n)
    if not loop:
        x *= edge(np.arange(n)/SR,.00045,.008)[:,None]
    x *= 10**((target-level(x))/20)
    # A soft shoulder for individual transients. Low-level detail stays linear.
    for _ in range(2):
        over = np.maximum(abs(x)-.52, 0)
        x -= np.sign(x)*(over-.235*tanh(over/.235))
        x *= 10**((target-level(x))/20)
    x *= min(1., .76/np.max(abs(x)))
    return x


def write(folder, name, mix, target):
    x = master(mix, target, name in SCORES)
    if name in SCORES:
        # Cut on a gentle part of the cymbal rather than on a steep edge.
        # Rotate both channels together by at most 0.75 ms. No samples or
        # tails are removed, so every interval and the loop period survive.
        cuts = np.arange(-33,34)
        slope = abs(x[cuts]-x[cuts-1]).max(1)
        offset = abs(x[cuts]+x[cuts-1]).max(1)*.5
        start = int(cuts[np.argmin(slope+.075*offset+.00004*abs(cuts))])
        x = np.roll(x,-start,axis=0)
    with wave.open(str(folder/(name+'.wav')), 'wb') as wav:
        wav.setparams((2, 2, SR, 0, 'NONE', 'PCM'))
        wav.writeframes(np.rint(x*32767).astype('<i2').tobytes())


def effects(folder):
    def finish(name, target, room=.075):
        # First reflections from the metal floor and a wall of panes.
        dry = buf.copy()
        for time, pos, vol in [(.0097, -.66, 1), (.0163, .65, .79), (.028, -.22, .38), (.044, .52, .26)]:
            put(buf, time, dry[:, ::-1], vol*room, pos)
        buf[:] *= edge(t, .00034, min(.035, len(t)/SR*.13))[:, None]
        write(folder, name, buf, target)

    def new(d):
        return stereo(d), clock(d)

    def add(sound, gain=1, pos=0, at=0):
        put(buf, at, sound, gain, pos)

    def debris(start, end, count, size):
        for at in sorted(rng.uniform(start, end, count)):
            u = clock(rng.uniform(.045, .15))
            p = rng.uniform(-.76, .76)
            m = modes(u, rng.uniform(430, 2150), [1, 1.52, 2.77, 3.89], [1, .53, .32, .12], rng.uniform(.012, .055))
            m += .46*air(u, 3100, .89)*ring(u, .006)
            v = size*rng.uniform(.32, 1.)*(1-.55*at/end)
            add(m, v, p, at)
            add(m, v*.41, p*.8, at+rng.uniform(.02, .06))

    buf, t = new(.18)
    add(modes(t, 620, [1, 1.5, 3.01, 4.8], [1, .61, .24, .1], .032))
    add(modes(t, 1240, [1, 2.04], [.46, .1], .041), at=.021)
    add(air(t, 2400, .95)*ring(t, .008), .27)
    finish('select', -24.6)

    for i, ratio in enumerate([1, .948, 1.04, .976], 1):
        buf, t = new(.12)
        # Soft hollow seed, then the cork of the pod snapping back.
        p = sweep(t, 940*ratio, 260*ratio, .012+rng.uniform(-.002, .002))
        add((sin(p)+.24*sin(2.01*p)+.09*sin(3*p))*ring(t, .027, .0015))
        add(air(t, 1580*ratio, .71)*ring(t, .012), .24)
        add(modes(t, 485/ratio, [1, 1.94], [.27, .11], .016), at=.024)
        finish('pea'+str(i), -25.8)

    for i, ratio in enumerate([.95, 1.07, 1], 1):
        buf, t = new(.20)
        add(sin(sweep(t, 461, 170, .02))*ring(t, .038), .42)
        for pos in [-.74, .74]:
            puff = (air(t, 1650*ratio, .89)+.41*air(t, 4750, .49))*ring(t, .061, .005)
            add(puff, .41, pos)
        for j in range(13):
            u = clock(.079)
            f = rng.uniform(710, 2340)
            add(sin(sweep(u, f, f*1.29, .027))*ring(u, .022, .005),
                .115, rng.uniform(-.84, .84), rng.uniform(.008, .12))
        finish('pollen'+str(i), -23.8)

    for i, ratio in enumerate([1.03, .94, 1], 1):
        buf, t = new(.24)
        p = sweep(t, 350*ratio, 81*ratio, .021)
        add(tanh(1.6*sin(p)+.74*sin(2*p)+.41*sin(3*p))*ring(t, .077), 1.3)
        add(air(t, 622, .94)*ring(t, .044), .48)
        add(modes(t, 422*ratio, [1,1.37,2.24], [.62,.36,.22], .043))
        for at, f, g in [(0, 720, .67), (.015, 485, .44), (.063, 317, .27)]:
            add(modes(t, f*ratio, [1, 1.72, 2.63, 4.1], [1, .65, .4, .2], .022)
                + air(t, 1650, .94)*ring(t, .008), g*1.15, at=at)
        finish('walnut'+str(i), -21.3, .12)

    for i, ratio in enumerate([1, 1.075, .946], 1):
        buf, t = new(.26)
        snap = [.071, .063, .078][i-1]
        f = np.interp(t, [0, snap*.77, snap, snap+.025, .26], [310, 784, 1720, 527, 157])
        for pos in [-.58, .58]:
            add(air(t, 1170, 1.14)*edge(t, .003)*exp(-abs(t-snap)/.045), .32, pos, .006 if pos>0 else 0)
        add(sin(phase(f*ratio)+.25*air(t, 248, .85))*edge(t, .002)*exp(-abs(t-snap)/.062), .53)
        add(air(t, 3210, .86)*ring(t, .014), .9, at=snap)
        add(sin(sweep(t, 624, 98, .025))*ring(t, .054), .56, at=snap)
        finish('vine'+str(i), -22)

    for i, ratio in enumerate([1, .923, 1.073, .957], 1):
        buf, t = new(.18)
        add(modes(t, 897*ratio, [1, 1.457, 2.31, 3.62, 4.81, 6.17],
                  [.63, .47, .55, .29, .17, .08], rng.uniform(.044, .057)))
        add(air(t, 2430*ratio, 1.04)*ring(t, .012), .51)
        add(modes(t, 376*ratio, [1, 2.06], [.59, .16], .026))
        finish('clank'+str(i), -25.7, .11)

    for i, ratio in enumerate([1, .91, 1.08, .8], 1):
        big = i == 4
        buf, t = new(1.4 if big else .6)
        # Pressure front, tearing casing, secondary combustion, bouncing bolts.
        for j, at in enumerate([0, .037, .144, .211, .395, .578] if big else [0, .046, .119]):
            at *= ratio
            size = (1.48 if big else 1)*rng.uniform(.82, 1.16)
            p = sweep(t, 218/ratio, 55*ratio, .055*size)
            growl = air(t, 141, .88)+.66*air(t, 414, .81)
            roar = tanh(.78*growl+1.1*sin(p)+.33*sin(2*p))*ring(t, .13*size)
            roar += .57*air(t, 1230, 1.08)*ring(t, .051*size)*(.72+.28*sin(153*t))
            roar += .32*air(t, 680, .7)*ring(t, .096*size)
            roar += .26*air(t, 3450, .88)*ring(t, .017)
            add(roar, 1/(1+.41*j), 0 if j==0 else rng.uniform(-.48, .48), at)
        debris(.087, 1.18 if big else .48, 35 if big else 12, .3)
        if big:
            add(modes(t, 103, [1, 1.51, 2.01, 2.73, 4.77], [1, .64, .5, .26, .18], .43), .61, at=.18)
            add(air(t, 885, 1.03)*ring(t, .35, .06), .24, at=.23)
        finish('bigboom' if big else 'boom'+str(i), -17.3 if big else -20.6, .16)

    for i, ratio in enumerate([1., .952], 1):
        buf, t = new(.22)
        # A double-toothed rising squeal, deliberately opposite to the seed.
        p = sweep(t, 407*ratio, 965*ratio, .055)
        add(tanh(1.4*sin(p+.82*sin(p*1.53))+.44*sin(2*p))*ring(t, .088)
            *(.74+.26*sin(128*t+.9)))
        add(sin(1.054*p)*ring(t, .073), .47)
        add((sin(2.04*p)+.51*sin(3.08*p))*ring(t,.049), .44)
        add(air(t, 2670, .82)*ring(t, .02), .29)
        finish('enemyshot'+str(i), -19.9)
    buf, t = new(.42)
    for at, base in [(0, 592), (.094, 411)]:
        p = sweep(t, base, base*.35, .076)
        add(tanh(1.4*sin(p)+sin(p*1.414)+.77*sin(p*.5))*ring(t, .105)*
            (.76+.24*sin(t*197)), at=at)
    add(air(t, 1230, 1.24)*ring(t, .061), .49)
    add(sin(sweep(t, 229, 68, .033))*ring(t, .106), .86)
    finish('hurt', -18.4)

    for i, ratio in enumerate([1., 1.055], 1):
        buf, t = new(.18)
        p = phase(ratio*(254+460*ramp(t/.148)))
        add((sin(p+.32*sin(2*p))+.21*sin(2*p))*edge(t, .002, .074)*exp(-3*t))
        add((sin(2.013*p)+.36*sin(3.03*p))*ring(t, .077,.006), .58)
        add(air(t, 704, 1.07)*ring(t, .042), .31)
        add(modes(t, 305, [1, 1.51, 3.67], [.57, .39, .11], .017))
        finish('jump'+str(i), -22.8)
        buf, t = new(.13)
        add(sin(sweep(t, 229*ratio, 92, .013))*ring(t, .038))
        add(air(t, 293, 1.17)*ring(t, .03), .52)
        add(air(t, 1640, 1.04)*ring(t, .014), .29, at=.015)
        add(modes(t, 438*ratio, [1, 2.7, 4.7], [.55, .19, .12], .032), at=.014)
        finish('land'+str(i), -23.8)

    buf, t = new(.8)
    spin = phase(56+41*sin(np.pi*t/.8))
    blade = phase(952+527*sin(np.pi*t/.8+.34)-569*t)
    s = tanh(1.3*sin(blade+sin(spin)*2.3)+.61*sin(blade*1.97))
    s = s*(.61+.39*sin(spin))+.44*air(t, 2370, .99)*(.65+.35*sin(spin*2))
    s += .63*sin(3*spin+.8*sin(spin))
    # Two teeth catch the guard as it starts to move.
    for at in (0,.039):
        u = t-at
        s += (sin(blade*1.32)+.58*sin(blade*2.21))*exp(-abs(u)/.032)*ramp(u/.002)
    buf[:] = (s*edge(t, .004, .14)*(.28+.72*sin(np.pi*t/.8)**2))[:, None]*np.sqrt(
        1+np.column_stack((.58-1.45*t, 1.45*t-.58)))
    finish('saw', -19.3)

    for i, ratio in enumerate([.96, 1.07], 1):
        buf, t = new(.9)
        add(modes(t, 477*ratio, [1, 1.47, 3.45, 5.1], [.85, .67, .37, .2], .051))
        for pos in [-.71, .71]:
            env = edge(t, .021, .28)*exp(-1.96*t)*(.89+.11*sin(t*69))
            add((air(t, 5130, .58)*exp(-2.5*t)+.73*air(t, 1710, .86))*env, .44, pos)
        add(sin(sweep(t, 1180*ratio, 813*ratio, .33)+.44*air(t, 77, .74))*ring(t, .27, .076), .105)
        finish('steam'+str(i), -23)

    buf, t = new(1.6)
    for at, f in [(0, 293), (.48, 348), (.96, 293)]:
        p = sweep(t, f*.73, f, .058) + .43*sin(31*t)
        add((tanh(1.46*sin(p)+.59*sin(2*p)+.41*sin(p*1.5))+.31*sin(p*2.025))*
            edge(t, .008)*ramp((.48-t)/.168), .83, at=at)
        add(air(t, 531, 1.04)*ring(t, .071), .3, at=at)
        add((sin(3*p)+.46*sin(5.012*p)+.34*sin(6*p))*ring(t,.224,.012), .62, at=at)
    add(tanh(1.6*sin(sweep(t, 51, 151, .78)))*ring(t, 1.19, .042), .4)
    finish('alarm', -18.1, .21)

    # Rewards borrow the same glass, reeds and wood as the band.
    def cue(at, voice, note, hold, gain, pos=0, fall=0.):
        s = instrument(voice, note, hold, fall)
        add(s, gain, pos, at)
        add(s, gain*.145, -pos, at+.091)
        add(s, gain*.085, pos, at+.157)

    buf, t = new(.7)
    for i, key in enumerate([62, 66, 69, 74, 78, 81]):
        cue(i*.063, 'glass', key, .19, .85, (i%2-.5)*.78)
        cue(i*.063, 'wood', key-12, .148, .79)
    cue(.31, 'reed', 74, .17, .64)
    add(air(t, 2570, .94)*ring(t, .123, .048), .074)
    finish('pickup', -18.9)
    buf, t = new(.7)
    for at, root in [(0, 67), (.186, 74)]:
        add(sin(sweep(t, 211, 85, .04))*ring(t, .071), .78, at=at)
        cue(at, 'bell', root, .26, .95, -.15)
        cue(at+.029, 'bell', root+4, .24, .57, .22)
        cue(at, 'wood', root, .18, .6)
    finish('heart', -20.1)
    buf, t = new(1)
    for at, chord in [(0, (57, 64, 69)), (.215, (57, 62, 66)), (.394, (50, 57, 66, 74))]:
        for j, key in enumerate(chord):
            cue(at+.012*j, 'bell', key, .34, .85, (j-1)*.31)
        cue(at, 'reed', chord[-1], .14 if at<.3 else .33, .65)
    finish('flag', -19.5)

    buf, t = new(3)
    for at, keys in [(0, (38, 57, 62, 65)), (.68, (43, 59, 62, 67)),
                     (1.04, (45, 57, 61, 67)), (1.37, (38, 57, 62, 66, 69))]:
        for j, key in enumerate(keys):
            cue(at, 'bass' if j==0 else 'brass', key, .25 if at<1.37 else .83,
                .76 if j==0 else .43, -.38+.18*j)
        add(drum('kick'), .56, at=at)
    for at, note, d in [(0,74,.186),(.255,81,.16),(.43,79,.08),(.52,76,.1),
                        (.68,77,.21),(.94,74,.1),(1.04,73,.25),(1.37,74,.88)]:
        cue(at, 'reed', note, d, .96)
        cue(at, 'glass', note, d, .64, .35)
    for j, note in enumerate([62, 66, 69, 74, 76, 78, 81, 86, 90]):
        cue(1.39+j*.105, 'glass', note, .42, .84-.047*j, .58*sin(j*1.42))
    add(drum('crash'), .4, at=1.37)
    finish('win', -17.5, .13)

    buf, t = new(1.9)
    for j, key in enumerate([74, 69, 70, 65, 64, 61, 50]):
        at = [0,.192,.304,.515,.73,.91,1.16][j]
        cue(at, 'reed', key, .172 if j<6 else .34, .9, fall=1.1 if j<6 else 4)
        cue(at, 'wood', key-12, .213, .74, .23)
        cue(at, 'bell', key, .26, .49, -.27)
    add(air(t, 608, 1.2)*ring(t, .15), .13)
    debris(1.18, 1.62, 5, .155)
    finish('fail', -18.8)


def instrument(voice, key, hold, fall=0.):
    # All players share the same clock, but have different attacks, pitch
    # centres, vibrato delays and resonators. Phase is always continuous.
    release = dict(wood=.087, glass=.32, bell=.37, chop=.04, bass=.041,
                   strings=.22, choir=.31, mill=.044).get(voice, .079)
    t = clock(hold+release)
    f = hz(key)
    attack = dict(strings=.056, choir=.101, reed=.009, brass=.02, flute=.015,
                  bass=.002, mill=.0025).get(voice, .0017)
    env = ramp(t/attack)*ramp((hold+release-t)/release)
    if voice in ('wood','glass','bell'):
        if voice == 'wood':
            return modes(t, f, [1, 2.015, 3.96, 6.22, 9.1], [1, .39, .48, .22, .14],
                         .087, .001)*env + .07*air(t, 1320, 1)*ring(t, .011)
        p = TAU*f*t
        if voice == 'glass':
            return env*(.72*sin(p+.55*exp(-t/.052)*sin(2.48*p))
                        +.29*sin(2.004*p)+.11*sin(4.155*p)*exp(-t/.074))*exp(-t/.21)
        return env*(sin(p+1.18*exp(-t/.14)*sin(p))+.31*sin(p*1.004)
                    +.18*sin(3.01*p)*exp(-t/.11))*exp(-t/.34)
    rate = rng.uniform(4.9, 5.9)
    vib = sin(TAU*rate*t)*ramp((t-.057)/.19)
    bend = fall*ramp((t-hold*.54)/(hold*.46+release))
    if voice in ('reed','flute','brass'):
        scoop = .47 if voice=='reed' else .8 if voice=='brass' else .22
        bend += scoop*exp(-t/.018) - .147*vib
    elif voice in ('bass','mill'):
        bend -= .55*exp(-t/.012)
    p = phase(f*2**(-bend/12))
    if voice == 'reed':
        # Pinched bell, then a softer sustained vowel.
        a = exp(-t/.074)
        q = p+(.31+.36*a)*sin(p)+.071*sin(2*p)
        x = (.82*sin(q)+.24*sin(2*p+.28)+.23*sin(3*p+.33*sin(2*p))
             +.107*sin(4*p+.47)+.066*sin(5*p)+.049*sin(6*p))
        x += .21*sin(p*1.003+.43)+.058*air(t, 2300, .84)*exp(-t/.043)
        return env*x*(.7+.3*a+.03*vib)
    if voice == 'flute':
        return env*(.86*sin(p+.23*sin(p))+.11*sin(3*p)+.052*air(t, 2110, .81))*(.85+.15*vib)
    if voice == 'brass':
        color = .37+.37*exp(-t/.14)+.15*ramp(t/.12)
        a = p+color*sin(p-.32)+.08*sin(3*p)
        x = .91*sin(a)+.43*sin(2*a)+.21*sin(3*a)+.14*sin(4*a)
        return env*(x+.34*sin(.996*p-.2)+.18*sin(2.008*p))*(.72+.28*exp(-t/.13))
    if voice == 'chop':
        a = exp(-t/.035)
        x = sin(p+.61*a*sin(p))+.51*sin(2.006*p)+.25*sin(3*p)+a*(.34*sin(5*p)+.17*sin(7.01*p))
        return env*(.83*tanh(x)+.095*air(t, 2840, 1)*a)*exp(-t/.095)
    if voice == 'bass':
        x = sin(p+.51*exp(-t/.043)*sin(2*p))+.47*sin(2*p+.14)+.23*sin(3*p+.5)
        x += .25*sin(4.006*p)*exp(-t/.068)+.12*sin(6*p)*exp(-t/.034)
        return env*(.94*tanh(1.29*x)+.057*air(t, 1400, 1.23)*exp(-t/.014))*(.64+.36*exp(-t/.125))
    if voice == 'mill':
        x = sin(p)+.73*sin(p*1.501)+.31*sin(2.003*p)+.28*sin(p*3.01)
        return env*(.68*tanh(2.34*x)+.25*sin(2*p+.53*sin(3*p)))*(.52+.48*exp(-t/.086))
    if voice == 'strings':
        x = np.zeros_like(t)
        for drift in [.994, .9985, 1.003, 1.006]:
            q = drift*p+rng.uniform(-3,3)+.53*sin(t*rate*TAU+rng.uniform(-3,3))
            x += sin(q+.61*sin(q))+.24*sin(3*q)+.11*sin(5*q)+.08*sin(7*q)
        return env*.327*x*(.81+.19*sin(4*t))
    if voice == 'choir':
        q = p+.16*vib
        x = np.zeros_like(t)
        for k in range(1, min(23, int(3500/f))):
            w = .82/k+.41*exp(-((k*f-755)/195)**2)+.21*exp(-((k*f-1170)/179)**2)
            x += w*(sin(k*q)+.56*sin(k*(q*1.005+.34))+.47*sin(k*(q*.994-.61)))
        return env*.41*x
    raise ValueError(voice)


def drum(kind):
    if kind == 'kick':
        t = clock(.314)
        p = sweep(t, 188, 55, .019)+2.61*(1-exp(-t/.0016))
        return (tanh(1.72*sin(p)+.54*sin(2*p))*ring(t,.091)
                + .21*air(t, 2290, 1.06)*ring(t, .007))
    if kind in ('snare','rim'):
        t = clock(.314)
        x = modes(t, 197, [1,1.52,2.12,3.46], [.84,.45,.23,.14], .068)
        x += .42*sin(sweep(t, 384, 169, .016))*ring(t, .069)
        if kind == 'snare':
            x += (.59*air(t, 2260, 1.12)+.31*air(t, 7600,.54))*ring(t,.066,.002)
        else:
            x += .51*air(t, 1030, .81)*ring(t,.026)
        return .95*tanh(x*1.11)
    if kind in ('low','mid','high'):
        t = clock(.358)
        f = dict(low=86,mid=121,high=158)[kind]
        p = sweep(t, f*1.6, f, .031)
        return .81*(sin(p)+.28*sin(p*1.54)+.19*sin(p*2.28))*ring(t, .115)+.21*air(t, 1470,1)*ring(t, .021)
    if kind=='pipe':
        t = clock(.228)
        return (modes(t, 539, [1,1.65,2.61,4.33,6.78], [.63,.58,.46,.24,.13], .061)
                + .4*air(t, 2570, .88)*ring(t, .029))
    dur, decay = dict(hat=(.112,.025), open=(.325,.102), crash=(1.57,.443),
                      shake=(.135,.036), hiss=(.419,.129))[kind]
    t = clock(dur)
    x = air(t, 7500, .52)+.39*air(t, 4410, .52)
    if kind in ('crash', 'hiss'):
        x += .68*air(t, 2170, .72)
    if kind=='crash':
        for k in (838, 1237, 1549, 2433, 3825):
            x += .21*sin(TAU*t*k+1.7*sin(t*163))
    return .58*x*ring(t, decay, .011 if kind in ('shake','hiss') else .0008)

# The bass note, then compact voicings for the fretting / string section.
HARMONY = {
    'd': (38, (53,57,60,64)), 'D': (38, (50,57,62,65)),
    'c': (36, (52,55,60,62)), 'e': (40, (52,55,60,64)),
    'g': (43, (53,55,59,62)), 'b': (35, (55,59,62,65)),
    'm': (43, (53,58,62,67)), 'B': (34, (53,57,58,62)),
    'f': (41, (53,57,60,64)), 'F': (33, (53,57,60,65)),
    'a': (33, (52,55,61,64)), 's': (33, (52,55,62,64)),
    'E': (39, (51,55,58,62)), 'h': (40, (52,55,58,62)),
    'p': (38, (53,58,62,65)), 'q': (38, (51,55,58,63)),
}

# Each tuple is (sixteenth offset, concert MIDI pitch, length in sixteenths).
# The little empty spaces are part of the phrasing. Answer across the bar.
HOOK = [
    [(0,74,2.6),(3,81,2.45),(6,79,1.6),(8,76,1.6),(10,77,2.7),(14,74,3.35)],
    [(2,72,2.5),(5,74,4.4),(11,69,1.45),(13,67,1.5),(15,69,.86)],
    [(0,71,2.35),(3,74,1.6),(5,79,3.6),(10,76,1.6),(12,74,2.75)],
    [(0,73,2.55),(3,69,2.4),(6,76,3.8),(12,69,1.4),(14,73,1.5)],
    [(0,74,2.6),(3,81,2.45),(6,79,1.6),(8,76,1.6),(10,77,2.7),(14,74,1.56)],
    [(0,72,2.5),(3,69,2.7),(6,72,1.5),(8,77,2.8),(11,79,1.6),(13,81,3.75)],
    [(1,79,2.7),(4,74,1.5),(6,71,2.7),(10,74,1.6),(12,76,2.8)],
    [(0,77,1.65),(2,76,2.3),(5,73,2.4),(8,69,3.1),(13,69,.8),(14,72,.8),(15,73,.8)]
]
DARK = [
    HOOK[0], [(2,70,2.6),(5,74,4.6),(11,72,1.45),(13,70,1.5),(15,69,.8)],
    [(0,67,2.35),(3,70,1.65),(5,74,3.6),(10,77,1.6),(12,79,2.65)],
    HOOK[3], HOOK[4],
    [(0,72,2.5),(3,67,2.7),(6,72,1.5),(8,76,2.7),(11,77,1.6),(13,79,3.68)],
    [(1,77,2.7),(4,74,1.5),(6,70,2.7),(10,72,1.6),(12,74,2.8)], HOOK[7]
]
# Longer lines over the relative major. The initial two notes of the hook
# now fall across the phrase backwards.
SUN = [
    [(0,81,5.55),(6,77,1.7),(8,76,2.6),(11,72,5.6)],
    [(2,67,1.6),(4,72,1.55),(6,76,3.9),(12,79,2.75)],
    [(0,79,4.5),(5,77,2.6),(8,74,2.45),(11,70,3.2)],
    [(0,69,1.6),(2,72,1.6),(4,74,4.7),(10,69,1.6),(12,65,2.8)],
    [(0,70,2.48),(3,77,3.5),(7,74,1.5),(9,72,1.5),(11,70,5.46)],
    [(2,67,2.6),(5,70,1.6),(7,74,2.7),(10,77,1.5),(12,79,2.8)],
    [(0,82,3.6),(4,79,1.7),(6,76,2.7),(10,74,2.6),(13,70,2.6)],
    [(0,69,4.6),(5,73,2.5),(8,76,4.63),(14,73,1.44)]
]
# The motor alternates groups of 3, 3 and 2 eighths with a displaced echo.
PISTON = [
    [(0,62,1.3),(3,65,1.63),(6,64,1.43),(8,62,2.5),(12,57,2.38)],
    [(0,62,1.3),(3,65,1.63),(6,67,1.43),(8,65,2.5),(13,60,2.33)],
    [(0,62,1.3),(3,65,1.63),(6,69,1.43),(8,67,1.3),(11,65,1.66),(14,62,1.4)],
    [(0,63,3.26),(4,67,1.5),(6,70,4.67),(12,67,2.67)],
    [(0,62,1.3),(3,65,1.63),(6,64,1.43),(8,62,2.5),(12,57,2.38)],
    [(0,62,1.3),(3,65,1.63),(6,69,1.43),(8,72,2.5),(13,69,2.33)],
    [(0,70,3.62),(4,67,1.5),(6,65,1.6),(8,62,2.6),(11,67,2.6),(14,70,1.6)],
    [(0,69,2.6),(3,64,2.6),(6,61,3.56),(12,57,1.5),(14,61,1.5)]
]
GIANT = [
    [(0,62,5.5),(6,69,5.3),(12,67,3.43)],
    [(0,64,3.5),(4,65,6.62),(12,62,3.6)],
    [(0,63,4.6),(6,70,5.46),(12,67,3.4)],
    [(0,64,2.7),(3,61,2.6),(6,57,7.7)],
    [(0,62,5.5),(6,69,5.3),(12,74,3.43)],
    [(0,72,3.46),(4,69,6.6),(12,65,3.4)],
    [(0,67,2.6),(3,70,2.5),(6,74,3.6),(10,77,2.6),(13,74,2.55)],
    [(0,73,5.32),(6,69,4.68),(12,64,1.7),(14,61,1.6)]
]
CANOPY = [
    [(0,65,2.56),(3,70,2.56),(6,74,4.64)],
    [(2,76,1.7),(4,74,1.7),(6,72,2.5),(10,67,2.67)],
    [(0,65,2.56),(3,69,2.56),(6,74,4.64)],
    [(2,72,1.65),(4,69,1.65),(6,65,3.7),(12,60,2.45)],
    [(0,62,2.45),(3,67,2.6),(6,70,2.7),(10,74,2.6),(13,77,2.5)],
    [(0,76,2.6),(3,74,2.6),(6,72,3.7),(11,67,2.6),(14,72,1.53)],
    [(0,74,2.6),(3,81,2.5),(6,79,1.6),(8,76,1.6),(10,77,2.65),(14,74,1.55)],
    [(0,73,5.3),(6,69,2.7),(10,64,1.53),(12,69,1.6),(14,73,1.6)]
]

# Four different ways into and out of the main strains.
IGNITION = [
    [(0,50,2.6),(3,57,1.6),(6,55,1.5),(8,52,1.55),(10,53,2.7),(14,50,1.4)],
    [(0,58,2.58),(3,62,1.42),(6,65,4.5),(12,62,2.71)],
    [(0,63,1.45),(3,67,1.52),(6,70,1.51),(9,67,1.52),(12,63,3.11)],
    [(0,61,2.51),(3,64,2.5),(6,69,4.53),(12,64,1.5),(14,61,1.62)]
]
CHASE = [
    [(0,65,1.5),(2,69,1.5),(4,72,1.5),(7,76,2.59),(10,77,4.33)],
    [(0,79,2.42),(3,76,2.54),(6,72,1.53),(9,67,1.46),(11,64,3.61)],
    [(0,67,1.5),(2,70,1.5),(4,74,1.51),(7,77,2.6),(10,79,4.34)],
    [(0,81,3.58),(4,77,1.66),(6,74,2.73),(10,72,1.64),(12,69,2.53)],
    [(0,70,1.31),(2,74,1.41),(4,77,1.41),(6,81,2.68),(9,77,1.64),(11,74,3.6)],
    [(0,79,1.38),(2,77,1.59),(4,74,1.58),(7,70,2.56),(10,67,4.5)],
    [(0,64,2.53),(3,67,1.48),(6,70,2.62),(10,74,1.62),(12,76,3.12)],
    [(0,76,1.56),(2,73,1.61),(4,69,1.56),(6,64,3.71),(12,69,1.54),(14,73,1.44)]
]
AWAKE = [
    [(0,50,6.57),(10,57,2.54),(13,55,2.54)],
    [(0,53,5.51),(6,50,2.64),(12,58,3.4)],
    [(0,55,3.3),(4,58,3.56),(8,63,3.53),(12,67,3.55)],
    [(0,64,3.58),(4,61,1.48),(6,57,3.62),(12,52,1.46),(14,57,1.5)]
]
HOME = HOOK[:5]+[
    [(0,77,2.63),(3,81,2.52),(6,84,2.42),(9,81,1.51),(11,77,2.55),(14,76,1.41)],
    [(0,79,2.73),(3,74,2.4),(6,71,1.59),(8,67,1.56),(10,71,1.63),(12,74,2.73)],
    [(0,76,2.51),(3,73,2.53),(6,69,4.4),(12,64,1.51),(14,69,1.42)]
]

# (tempo, sequence of orchestration, harmony and melody)
SCORES = {
    'garden': (147, [('spring','dcbadfga',HOOK), ('skip','dcbadfga',HOOK),
                     ('open','femDBmha',SUN), ('break','BcdFmcsa',CANOPY),
                     ('last','dcbadfga',HOME)]),
    'boiler': (160, [('start','Dpqa',IGNITION),
                     ('drive','DpDEDFma',PISTON), ('heat','DBmaDcBa',DARK),
                     ('open','femDBmha',CHASE), ('break','BcdFmcsa',CANOPY),
                     ('last','DBmaDcBa',DARK)]),
    'boss': (172.8, [('start','DpEa',AWAKE), ('stride','DBEaDfma',GIANT),
                     ('heat','DBmaDcBa',DARK), ('open','femDBmha',SUN),
                     ('last','DBEaDfma',GIANT)])
}


def hall(send, name):
    # Two different diffuse tails. Linear convolution is folded back into
    # the bar cycle, including the room excited by the very last snare hit.
    result = np.zeros_like(send)
    length = dict(garden=.64, boiler=.51, boss=1.04)[name]
    t = clock(length)
    chunk = 65536
    for channel in range(2):
        ir = (air(t, 846, 1.24)+.29*air(t, 3260, .76))*exp(-6.3*t/length)*ramp(t/.033)
        ir *= .28/np.linalg.norm(ir)
        for at, gain in [(.016,.15),(.025,.11),(.043,.095),(.066,.081)]:
            ir[int(SR*(at+rng.uniform(-.003,.003)))] += gain
        spec = np.fft.rfft(ir, 2*chunk)
        source = send[:,channel]*.73+send[:,1-channel]*.27
        for i in range(0,len(source),chunk):
            part = source[i:i+chunk]
            wet = np.fft.irfft(np.fft.rfft(part,2*chunk)*spec)[:len(part)+len(ir)-1]
            n = min(len(source)-i, len(wet))
            result[i:i+n,channel] += wet[:n]
            result[:len(wet)-n,channel] += wet[n:]
    return result


def score(name):
    bpm, sections = SCORES[name]
    bars = sum(len(chords) for _, chords, _ in sections)
    step = 15/bpm
    seconds = bars*16*step
    assert abs(round(seconds*SR)-seconds*SR) < .00001
    kit, bass, band, front, sends = [stereo(seconds) for _ in range(5)]
    duck = np.zeros(len(kit))
    hits = {d: [drum(d) for _ in range(3)] for d in
            'kick snare rim hat open shake hiss pipe high mid low crash'.split()}
    garden, boiler, boss = name=='garden', name=='boiler', name=='boss'
    swing = .114 if garden else .032
    sequence = ''.join(chords for _, chords, _ in sections)
    bar = 0

    def when(offset):
        return (bar*16+offset+(swing if offset%2==1 else 0))*step

    def hit(offset, kind, vol, pos=0.):
        sound = hits[kind][rng.integers(3)]
        at = when(offset)
        if kind == 'kick':
            t = clock(.183)
            pump = vol*edge(t, .002)*exp(-t/.062)
            i = round(at*SR) % len(duck)
            n = min(len(pump),len(duck)-i)
            duck[i:i+n] += pump[:n]
            duck[:len(pump)-n] += pump[n:]
        else:
            at += rng.uniform(-.003,.003)
        vol *= rng.uniform(.95,1.05)
        put(kit, at, sound, vol, pos, True)
        send = .08 if kind=='kick' else .55 if kind in ('low','mid','high','snare','pipe') else .27
        put(sends, at, sound, vol*send, pos, True)

    def play(offset, voice, key, dur, vol, pos=0., bus=band, late=0., fall=0.):
        sound = instrument(voice, key, dur*step, fall)
        at = when(offset)+late
        vol *= rng.uniform(.953,1.047)
        put(bus, at, sound, vol, pos, True)
        if bus is not bass:
            put(sends, at, sound, vol*(.76 if bus is front else .6), pos, True)

    for section, chords, tune in sections:
        assert len(chords)==len(tune)
        last = section=='last'
        for j, (symbol, line) in enumerate(zip(chords, tune)):
            root, keys = HARMONY[symbol]
            next_root = HARMONY[sequence[(bar+1)%bars]][0]
            fill = j==len(tune)-1
            quiet = section=='break' and j<4
            half = quiet or section in ('start','stride')
            lift = section=='open'
            winding = section=='start' and j<3
            # During the reveal the machine has to turn over twice before
            # it catches. Keep the last eighth clear at the turnaround.
            stop = (j==3 and (section in ('drive','stride') or last))
            # Drum part. Save room for the pickups in every fourth bar.
            if garden:
                kicks = [(0,6,8,11), (0,3,7,10,14), (0,6,8,14), (0,3,6,10)][j%4]
            elif boiler:
                kicks = [(0,3,6,8,10,14), (0,3,6,10,12), (0,2,6,8,11), (0,3,8,10,14)][j%4]
            else:
                kicks = [(0,3,6,8,12,14), (0,4,7,10,14), (0,3,6,8,11,14), (0,4,6,8,10)][j%4]
            if half:
                kicks = (0,6,11,14) if j%2 else (0,3,6,12)
            if lift:
                kicks = (0,4,8,12) if j%2==0 else (0,4,7,10,12)
            if winding:
                kicks = [(0,10),(0,6,12),(0,4,8,12)][j]
            for k in kicks:
                if (not fill or k<11) and (not stop or k<12):
                    hit(k, 'kick', .79 if k%4==0 else .64)
            for k in ((8,) if half else (4,12)):
                if (fill or stop) and k==12 or (winding and j==0):
                    continue
                hit(k+.038,'rim' if quiet else 'snare',.56 if quiet else .64,-.063)
                if boss or last:
                    hit(k-.084, 'rim', .32, .24)
            if not half and not fill:
                hit(9 if j%2 else 3,'snare',.129, .18)
                if j%2:
                    hit(15,'rim',.18,-.35)
            for k in range(0,16,2):
                if ((fill or stop) and k>9) or (winding and k%4):
                    break
                opened = (k==14 and j%2==0) or (lift and k%4==2)
                hit(k, 'open' if opened else 'hat', (.137 if k%4 else .096)*(.73 if quiet else 1), .39)
                if garden and not quiet:
                    hit(k+1, 'shake', .071 if k%4 else .051, -.56)
                if boiler and k in (2,10):
                    hit(k+1,'hat',.079,-.35)
            if boiler:
                for k in ((2,6,11,14) if j%2 else (3,7,10)):
                    hit(k, 'pipe', .19 if k in (6,10) else .136, .47 if k>6 else -.47)
                if j%2==0:
                    hit(12, 'hiss', .129,-.51)
            if boss or section=='drive':
                for k in ((0,6,12) if j%2==0 else (0,7,10)):
                    hit(k,'low' if k!=6 else 'mid', .46 if boss else .28, -.33 if k==0 else .27)
            if stop:
                for k,kind in [(10,'high'),(11,'mid'),(12,'low')]:
                    hit(k,kind,.54,(k-11)*.4)
                hit(12,'snare',.5)
            elif fill or j%4==3:
                pattern = [(11,'snare'),(12,'high'),(13,'mid'),(14,'low'),(15,'snare')]
                if section in ('heat','break','skip','stride'):
                    pattern = [(10,'mid'),(11,'mid'),(12,'snare'),(13.5,'snare'),(14,'low'),(15,'low')]
                if not fill:
                    pattern = [(13,'rim'),(14,'mid'),(15,'low')]
                for k, d in pattern:
                    hit(k, d, (.39 if k%2 else .54)*(.71 if not fill else 1.), (k-13)*.17)
            if j==0 or (j==4 and (lift or last or boss)):
                hit(0,'crash', .22 if not quiet else .114, -.39)
            if fill:
                swell = drum('crash')[::-1].copy()
                swell *= ramp(np.arange(len(swell))/len(swell))
                put(kit, when(16)-len(swell)/SR, swell, .15, .53, True)

            # Alternating thumb and octave, with chromatic approaches into
            # the next root. Inversions get their fifth from the upper chord.
            fifth = dict(b=43,e=48,F=48,p=46,q=46,h=46).get(symbol,root+7)
            approach = next_root+1 if root>=next_root else next_root-1
            if garden:
                line_b = [(0,root,2.5),(3,root+12,1.34),(6,fifth,1.5),(8,root,2.4),
                          (11,root+12,1.4),(14,approach,1.48)]
                if j%2:
                    line_b = [(0,root,2.7),(3,fifth,2.3),(6,root+12,1.26),(7.5,root,2.19),
                              (10,fifth,1.38),(12,root+12,1.56),(15,approach,.83)]
            else:
                line_b = [(k, root+12 if k==10 else fifth if k==6 else root, 1.36 if k!=0 else 2.26)
                          for k in (0,3,6,8,10,12)]+[(14,approach,1.56)]
                if boss and j%2:
                    line_b = [(0,root,3.38),(4,root,1.31),(6,fifth,1.46),(8,root,3.42),(12,fifth,1.45),(14,root+12,1.47)]
            if quiet or lift:
                line_b = [(0,root,4.96),(6,root+12,1.73),(8,root,2.92),(11,fifth,2.31),(14,approach,1.5)]
            if winding:
                line_b = [(k,root,3.1) for k in kicks]
            for k, key, duration in line_b:
                if (fill and k>=12) or (stop and k>12):
                    continue
                play(k,'bass',key,duration,.525 if key<=root else .44,bus=bass)
            if fill:
                play(12,'bass',root,2.38,.53,bus=bass)

            # Rhythm section: clipped offbeats, industrial fifths or massed
            # downbows. Leave gaps when a sustained line opens up.
            if garden and not quiet:
                for k in ((2,7,10,14) if j%2 else (2,6,11,14)):
                    if (fill or stop) and k>10:
                        break
                    for n,key in enumerate(keys):
                        play(k, 'chop', key, 1.04, .204 if k!=7 else .149,
                             -.53+.074*n, late=.003*n)
                for k,n in [(0,0),(3,2),(6,3),(10,1),(12,2)]:
                    play(k,'wood',keys[n]+12,1.14,.151,.47)
            if not garden and not quiet:
                for k in ((0,3,6,8,11,14) if boiler else (0,6,12)):
                    if ((fill or stop) and k>10) or (winding and k not in kicks):
                        break
                    if symbol not in ('p','q','h','b','F','e'):
                        play(k,'mill',root+12,1.46 if boiler else 2.61,.265,-.43)
                    else:
                        play(k,'chop',keys[0],1.61,.27,-.43)
                    if k in (0,6,12) and not lift:
                        play(k,'brass',keys[1],1.13 if boiler else 1.71,.21,.39)
                order = (0,2,1,3,0,2,3,1) if j%2==0 else (0,1,3,2,0,3,2,1)
                for n,idx in enumerate(order):
                    if (winding and j<2) or (stop and n>5):
                        break
                    play(2*n,'chop' if boss else 'bell',keys[idx]+(12 if n%4 in (1,3) else 0),
                         1.17 if boss else .86, .198 if boss else .108, .54 if n%2 else -.22)
            if boss or lift or quiet or last or section=='heat':
                for n,key in enumerate(keys):
                    play(0, 'choir' if boss and (n%2==0 or last) else 'strings', key,
                         10.6 if fill or stop else 14.7, .128 if boss else .108, (-.68,.56,-.35,.79)[n])
            if quiet or section=='skip' or (boiler and section=='drive'):
                for k,n in [(0,1),(3,2),(6,3),(9,2),(12,0),(14,1)]:
                    play(k,'glass' if quiet else 'wood',keys[n]+12,1.56,.163,.53 if k<7 else -.48)

            # Solo and doubles. A lower register in the engine room and
            # broad unisons for the giant distinguish the three settings.
            voice = 'reed' if garden else 'brass'
            if quiet or (garden and lift):
                voice = 'flute'
            if boiler and (section in ('drive','start') or lift):
                voice = 'reed'
            for k, key, dur in line:
                accent = 1 if dur>2 else .864
                if section=='skip' and j<4:
                    voice = 'wood'
                main = key-12 if boiler and section=='heat' else key
                play(k,voice,main,dur,.51*accent if voice!='wood' else .69, -.059, front,
                     fall=.86 if (fill and k==8 and voice=='reed') else 0.)
                if voice=='wood':
                    play(k,'glass',key,dur,.26,.19,front,.006)
                if (garden and not quiet and (last or j>=4)) or (boiler and section=='heat'):
                    play(k,'brass' if garden else 'reed',key-12 if garden else key,dur,.237,.24,front,.009)
                if (boss and section!='start') or (boiler and last):
                    second = key+12 if boss and tune is GIANT else key-12
                    play(k, 'reed' if boss else 'brass',second,dur,.247 if last else .196,.28,front,.012)
                if (k in (0,6,10) and not quiet) or lift:
                    play(k,'glass',key if key>=72 else key+12,min(1.86,dur),.153,.38,front,.004)
            if boss and last:
                # Four short, rising string strokes against the immense
                # horn notes, answered by a falling line in the other ear.
                for k,idx in [(0,0),(3,1),(6,2),(8,3),(10,2),(12,1),(14,0)]:
                    if (stop or fill) and k>=12:
                        break
                    play(k,'strings',keys[idx]+12,1.02,.208,.58 if k<8 else -.58)
                if not fill:
                    hit(2,'snare',.152,-.34)
                    hit(2.66,'snare',.183,-.23)
                    hit(3.33,'snare',.226,-.12)
            if j in (1,3,5) and not fill and not lift:
                for k,idx in [(10,1),(12,2),(14,3)]:
                    play(k, 'wood' if garden else 'brass', keys[idx], 1.13, .215, -.3)
            bar += 1

    # A dotted eighth bouncing off two panes. The lead stays near centre.
    space = hall(sends, name)
    del sends
    for repeats, gain, pos in [(1,.139,-.51),(2,.074,.56),(3,.039,-.36)]:
        space += np.roll(front[:,::-1], round(repeats*3*step*SR), axis=0)*(gain*pan(pos))
    bass *= (1-.3*duck[:,None])
    band *= (1-.18*duck[:,None])
    mix = kit + bass + band*(1.14 if garden else 1) + front*.965 + space*.72
    mix = 2.14*tanh(mix/2.14)
    # Conduct the long crescendos in dB. Join the last ramp to beat one
    # at exactly the same gain, even where a bar is a fractional frame.
    contours = {
        'garden': [(0,0),(8,.34),(12,-.42),(22,.42),(24,-1.65),(27,-1.18),(32,.56),(38,.69),(40,0)],
        'boiler': [(0,-.45),(4,.51),(12,0),(20,.32),(27,.19),(28,-1.2),(36,.39),(43,.76),(44,-.45)],
        'boss': [(0,-1.8),(2,-1.31),(4,.5),(9,.14),(12,.58),(19,.4),(20,-1.59),(23,-1.32),
                 (27,-.74),(28,.73),(32,.84),(35,1.13),(36,-1.8)]
    }
    ticks, values = np.array(contours[name]).T
    gain = np.interp(np.arange(len(mix))/len(mix)*bars,ticks,values)
    mix *= 10**(gain[:,None]/20)
    return mix, dict(bpm=bpm, beats_per_bar=4, bars=bars, seconds=len(mix)/SR)


def main(folder):
    global rng
    folder.mkdir(parents=True,exist_ok=True)
    rng = np.random.default_rng(SEED)
    effects(folder)
    info = {}
    for i, name in enumerate(SCORES):
        rng = np.random.default_rng(SEED+1+i)
        print('Rendering', name, flush=True)
        mix, info[name] = score(name)
        write(folder,name,mix,-18)
        del mix
    (folder/'music.json').write_text(json.dumps(info,indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
