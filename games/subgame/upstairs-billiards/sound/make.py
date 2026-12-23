"""Upstairs Billiards. Run with Python and NumPy, optionally passing a directory."""
from pathlib import Path
import json
import re
import subprocess
import sys
import wave

import numpy as np

SR = 44100
TAU = 2*np.pi
SEED = 482017
rng = np.random.default_rng(SEED)
music = {
    'title': dict(bpm=75, beats_per_bar=4, bars=20, seconds=64),
    'room': dict(bpm=64, beats_per_bar=4, bars=32, seconds=120),
}


def db(x):
    return 10**(x/20)


def nsec(seconds):
    return int(round(SR*seconds))


def times(seconds):
    return np.arange(nsec(seconds))/SR


def rms(x):
    return np.sqrt(np.mean(x*x)+1.e-20)


def fade(x, attack=.0003, release=.006):
    for y, duration in ((x, attack), (x[::-1], release)):
        n = min(len(y), nsec(duration))
        if n:
            y[:n] *= .5-.5*np.cos(np.linspace(0, np.pi, n))
    return x


def colored(seconds, low, high, shape=3, generator=None):
    # Band-limited, unit RMS, with no seams if played periodically.
    gen = rng if generator is None else generator
    size = nsec(seconds)
    f = np.fft.rfftfreq(size, 1/SR)
    gain = 1/np.sqrt((1+(low/(f+.01))**(shape*2))*(1+(f/high)**(shape*2)))
    g = np.fft.irfft(np.fft.rfft(gen.standard_normal(size))*gain, size)
    return g/rms(g)


class Track:
    def __init__(self, seconds, loop=False):
        self.a = np.zeros((nsec(seconds), 2))
        self.loop = loop

    def put(self, at, x, level=1, pan=0):
        start = nsec(at)
        if self.loop:
            start %= len(self.a)
        length = min(len(x), len(self.a)-start)
        if length <= 0:
            return
        for side, sign in enumerate((-1, 1)):
            gain = level*np.sqrt(1+sign*pan)
            self.a[start:start+length, side] += x[:length]*gain
            if self.loop and length < len(x):
                self.a[:len(x)-length, side] += x[length:]*gain


def room_ir(score, side):
    # A close wall, ceiling, far wall and soft scattered returns from the room.
    gen = np.random.default_rng(965+side)
    t = times(1.38 if score else .34)
    ir = np.zeros_like(t)
    for ms, off, vol in [(3.4,.27,.45), (5.7,-.39,-.34), (8.6,.52,.26),
                         (11.5,-.16,.23), (15.1,.6,-.19), (21.6,-.53,.14)]:
        i = nsec((ms+off*(2*side-1))*(.0016 if score else .001))
        ir[i:i+5] += vol*np.array([.12,.28,.32,.19,.09])
    for cutoff, rt, amount in [(5800,.46,.26), (2550,1.24,.48), (1100,1.53,.23)]:
        z = colored(len(t)/SR, 185, cutoff, 2, gen)
        z *= np.exp(-6.91*t/(rt if score else rt*.245))*np.minimum(1, t/.026)**2
        ir += z*(amount/np.linalg.norm(z))
    return ir


IRS = {kind: [room_ir(kind, i) for i in (0, 1)] for kind in (True, False)}


def space(track, wet):
    # Overlap-add convolution. Fold the room decay back onto bar one.
    a = track.a
    src = a.mean(axis=1)
    for ch, h in enumerate(IRS[track.loop]):
        size = 1 << (len(h)*2-1).bit_length()
        block = size-len(h)+1
        H = wet*np.fft.rfft(h, size)
        for i in range(0, len(src), block):
            dry = src[i:i+block]
            y = np.fft.irfft(H*np.fft.rfft(dry, size))[:len(dry)+len(h)-1]
            n = min(len(y), len(a)-i)
            a[i:i+n, ch] += y[:n]
            if track.loop and n < len(y):
                a[:len(y)-n, ch] += y[n:]


def save(folder, name, a):
    with wave.open(str(folder/(name+'.wav')), 'wb') as w:
        w.setparams((2, 2, SR, 0, 'NONE', 'uncompressed'))
        w.writeframes(np.rint(a*32767).astype('<i2').tobytes())


def modes(t, bank, jitter=.025):
    # Each mode is specified by frequency, relative radiation and decay in ms.
    x = np.zeros_like(t)
    for f, amp, decay in bank:
        k = TAU*f*rng.uniform(1-jitter, 1+jitter)
        x += (amp*rng.uniform(.91,1.09)*np.sin(k*t+rng.uniform(-.25,.25))
              *np.exp(-t*1000/(decay*rng.uniform(.9,1.12))))
    return x


def contact(t, ms):
    # Rate of change of the compression force in a short elastic collision.
    u = np.minimum(1, t/(ms*.001))
    return np.sin(TAU*u)*np.sqrt(np.sin(np.pi*u).clip(0))*1.35


def sphere(w):
    # The first wave is the pressure pulse of contact. The two faces and
    # the cloth immediately below them radiate slightly delayed copies.
    t = times(.069)
    width = (.455-.267*w)*rng.uniform(.966,1.034)
    x = contact(t,width)
    for ms, gain, stretch in [(.116,-.46,1.13),(.31,.57,1.32),
                              (.51,-.32,1.63),(.86,.26,1.77)]:
        u = np.maximum(0,t-.001*ms*rng.uniform(.957,1.043))
        x += gain*contact(u,width*stretch)

    x *= .74+.47*w

    # Dense, overlapping bands with staggered phases. The high end dies
    # almost immediately. The slower recoil gains mass with impact speed.
    def packet(bank, delay, rise, weight):
        u = np.maximum(0,t-delay)
        body = np.zeros_like(t)
        for index,(f, level, ms) in enumerate(bank):
            phase = TAU*f*rng.uniform(.974,1.026)*u+2.54*index+rng.uniform(-.56,.56)
            body += level*np.sin(phase)*np.exp(-1000*u/ms)
        body *= 1-np.exp(-u/rise)
        return body*weight/np.linalg.norm(body)*np.sqrt(SR*.001)

    x += packet([(1810,.56,1.68),(2320,.91,1.49),(2740,1,1.44),
                 (3310,.97,1.31),(3970,.73,1.28),(4910,.42+.69*w,1.05),
                 (5850,.25+.62*w,.94),(7240,.19+.49*w,.77),(9270,.11+.29*w,.57)],
                .00008,.00016,.30+.83*w)
    x += packet([(529,.41,3.2),(725,.76,3.05),(974,.97,2.96),
                 (1310,1,2.72),(1575,.89,2.41),(2040,.74,2.26),
                 (2520,.56,2.11),(3080,.32,1.9)],
                .00027,.00042,.73-.06*w)
    x += packet([(321,.49,5.7),(459,.83,5.1),(613,1,4.65),
                 (817,.86,4.36),(1080,.78,4.1),(1480,.57,3.52)],
                .00119,.00091,.31+.56*w*w)
    # A single short return off the bed, followed by the wooden room.
    i = nsec(rng.uniform(.00146,.00179))
    x[i:] += .27*np.convolve(x[:-i],[.19,.54,.27])[:-2]
    return fade(x,.000035)


def timber(power, scale=1):
    t = times(.167)
    x = modes(t*scale, [(122,.17,34), (206,.58,21), (332,.32,14),
                         (486,.33,10), (740,.16,8), (1070,.14*power,6),
                         (1630,.1*power,4)])
    x += .16*colored(.167, 100, 850+1050*power)*np.exp(-t/.009)
    return fade(x, .00165-.001*power)


def tip(w):
    t = times(.13)
    z = modes(t, [(307,.16,14), (629,.23,9), (1020,.25,5), (1810,.47,4.9),
                  (2723,.23*w,3.1), (3720,.12+.19*w,2.6), (5960,.15*w,1.3)])
    z += .57*contact(t, .98-.55*w)
    z += colored(.13, 460, 2900+4000*w)*(.16+.06*w)*np.exp(-t/.0026)
    z[:nsec(.069)] += sphere(w)*(.09+.28*w)
    u = np.maximum(t-.00044,0)
    z += (.21+w*w*.44)*np.sin(TAU*1375*u)*np.exp(-u/.0042)
    z += .29*w*colored(.13,850,3910)*np.exp(-u/.0049)*np.minimum(u/.00081,1)
    return fade(z, .00011)


def rail(w):
    t = times(.157)
    rubber = modes(t, [(155,.14,15), (284,.5,11), (419,.41,7), (563,.31,6),
                       (945,.2*w,4), (1580,.09*w,3)], .043)
    rubber += .35*contact(t, 4.5-2.2*w)
    rubber += colored(.157, 210, 730+w*1200)*.21*np.exp(-t/.006)
    x = fade(rubber, .0014-.00085*w)
    i = nsec(.0027)
    x[i:] += (.23+.28*w)*timber(w)[:len(x)-i]
    return x


def brush(length, lo, hi, rough=0):
    t = times(length)
    x = colored(length, lo, hi, 2)
    # Two scales of surface irregularity riding on the hand's gesture.
    for rate, depth in ((48, .33), (470, .21)):
        env = rng.normal(0, depth*rough, int(length*rate)+2)
        x *= np.interp(t*rate, np.arange(len(env)), 1+env).clip(.03, 2.5)
    return fade(x, min(.013,length*.21), length*.4)


def knock(factor=1):
    t = times(.086)
    x = modes(t*factor, [(530,.3,9),(934,.45,7),(1520,.29,4),
                         (2160,.2,3),(3750,.07,2)], .014)
    x += .1*colored(.086, 350, 4200)*np.exp(-t/.004)
    return fade(x, .00036)


def leather(w):
    t = times(.167)
    x = modes(t, [(134,.45,23), (218,.39,16), (392,.26,11), (720,.18,7),
                  (1200,.16*w,6)], .05)
    x += colored(.167, 175, 1300+1400*w, 2)*.3*np.exp(-t/.011)
    return fade(x, .0009)


def pocket(s, w, side):
    # The mouth of the pocket catches the ball. There is no hard contact
    # until it has slid down the hide and met the balls underneath.
    s.put(0, leather(w), .64+.55*w, side)
    s.put(.009, brush(.119, 255, 1660, 1.3), .058, side)
    s.put(.018, timber(w,1.29), .12+.21*w, side)
    drop = rng.uniform(.112,.136) if w>.5 else rng.uniform(.169,.196)
    s.put(drop-.091, brush(.12, 125, 920, 1.1), .037, side)
    # Contact transfers across the resting balls, then one smaller bounce.
    for delay, v in [(0,1),(.009,.57),(.027,.32),(.079,.36),(.118,.16)]:
        at = drop+delay*rng.uniform(.89,1.12)
        z = sphere((.39+.48*w)*v)
        s.put(at, z, (.86+.32*w)*v, side*.73+rng.uniform(-.06,.06))
    s.put(drop+.002, leather(.3), .54, side*.72)
    s.put(drop+.058, leather(.18), .21, side*.75)
    s.put(drop+.019, brush(.21, 115, 810, 1.3), .031, side)


def table_sounds(emit):
    for i in (1, 2):
        s = Track(.5)
        for j, (start, dur, amount) in enumerate([(0,.153,1),(.137,.138,.7),(.28,.194,.91)]):
            d = dur*rng.uniform(.91,1.06)
            t = times(d)
            p = np.sin(np.pi*t/d)
            grain = brush(d, 1190, 5250, 1.4)*(.36+.64*p)
            grain += .3*brush(d, 430, 1190, 1)
            grain += .16*brush(d, 3400, 4100, 1.5)*p
            s.put(start, grain, amount, (-1)**j*.09)
        emit('chalk'+str(i), s, -12, .25)
        s = Track(.18)
        s.put(0, timber(.17,1.41), .76)
        s.put(.001, leather(.2), .33)
        s.put(.026, timber(.07,1.52), .14)
        s.put(.039, brush(.112,440,1740,1.5), .019)
        emit('place'+str(i), s, -11, .32)
    specs = {
        'ball': [(3,.10,-6.5), (4,.12,-3.9), (3,.16,-2.72)],
        'cue': [(2,.14,-6.7), (3,.16,-4), (2,.22,-2.78)],
        'cushion': [(2,.16,-7.4), None, (3,.22,-2.65)],
        'pocket': [(2,.55,-6.4), None, (3,.55,-2.55)]
    }
    wet = dict(ball=.159, cue=.22, cushion=.25, pocket=.236)
    for obj, row in specs.items():
        for label, w, spec in zip(('soft','mid','hard'), (.08,.53,1.), row):
            if spec is None:
                continue
            count, secs, peak = spec
            for i in range(count):
                s = Track(secs)
                pan = rng.uniform(-.085,.085)
                if obj == 'ball':
                    s.put(0, sphere(w), 1, pan)
                if obj == 'cue':
                    s.put(0, tip(w), 1, pan)
                    s.put(.0005, brush(.069+.107*w,640,2800, .65), .009+.025*w*w,-.1)
                if obj == 'cushion':
                    s.put(0, rail(w), 1, pan)
                    s.put(.005, brush(.06, 180, 940), .016, pan)
                if obj == 'pocket':
                    pocket(s, w, pan*2)
                emit(obj+'-'+label+str(i+1), s, peak+rng.uniform(-.12,.12), wet[obj])
    s = Track(1)
    s.put(0, sphere(1), 1.68)
    s.put(.002, timber(1,1.18), .61)
    for start, stop, count, level in [(.001,.018,12,.59),(.018,.083,10,.52),
                                      (.088,.267,8,.4),(.28,.66,6,.25),(.69,.884,3,.14)]:
        for j in range(count):
            at = start+(stop-start)*(j+rng.uniform(.02,.95))/count
            p = rng.uniform(-1,1)*(.12+.56*min(1,at*3))
            s.put(at,sphere(min(1,level*1.6)), level*rng.uniform(.58,1.1),p)
    for at, pan in [(.194,-.47),(.318,.53),(.463,-.21),(.72,.35)]:
        s.put(at, rail(.83-at*.68), .29-.22*at, pan)
    s.put(.022, brush(.937, 90, 670, 1), .038)
    emit('break', s, -2.38, .29)
    s = Track(1.2)
    s.put(0, timber(.6,1.9), .39)
    s.put(.008, brush(.73, 115,1060,1.18), .072)
    for start, count, width in [(.024,7,.233),(.32,9,.124),(.551,12,.084),(.737,5,.039)]:
        for _ in range(count):
            s.put(start+rng.random()*width, sphere(rng.uniform(.09,.48)),
                  rng.uniform(.22,.52), rng.uniform(-.28,.28))
    s.put(.834, brush(.209, 720,2700,1.1), .044)
    s.put(.991, knock(.61), .41,.25)
    s.put(1.031, timber(.49,2), .25,.25)
    emit('rack', s, -5.4, .32)


def note(kind, midi, hold, v=.7, slide=0):
    # Oscillators run through the release, even across the loop boundary.
    attack, release = {'bass':(.007,.18), 'box':(.005,.26), 'keys':(.009,.39),
                       'glass':(.002,.21)}[kind]
    t = times(hold+release)
    f = 440*2**((midi-69+rng.normal(0,.018))/12)
    phase = t + slide*.058*.047*(1-np.exp(-t/.047))
    phase += .00016*(1-np.exp(-t/.031))
    if kind == 'box':
        phase += .000092*np.sin(TAU*5.16*t)*np.minimum(1, t*t*4)
    phase *= TAU*f
    if kind == 'keys':
        # Dark amplified reeds. Small pickup asymmetry, hammer and tine transients.
        x = np.sin(phase)*np.exp(-t*(.65+f/1750))
        x += (.14+.19*v)*np.sin(phase*2.001+.28)*np.exp(-t*2.13)
        x += .099*v*np.sin(phase*3.004+.4)*np.exp(-t*3.8)
        x += (.052+.099*v*v)*np.sin(phase*5.97)*np.exp(-t*8.2)
        x += .045*np.sin(phase*1.005)*np.exp(-t*1.03)
        x = np.tanh(x*(.82+v*.41))
        x *= 1+.039*np.cos(TAU*3.74*t)
        noise = .043
    elif kind == 'glass':
        x = modes(t, [(f,1,240),(2.006*f,.35,108),(3.99*f,.15,67),
                       (5.23*f,.09,49)], .001)
        noise = .035
    else:
        # Plucked string. Moving the finger along the string changes the comb
        # of overtones. The bridge emphasizes bands in the wooden sound box.
        bass = kind == 'bass'
        point = rng.uniform(.206,.281) if bass else rng.uniform(.16,.226)
        x = np.zeros_like(t)
        for h in range(1, 14 if bass else 11):
            band = h*f
            if bass:
                body = .53+.91*np.exp(-((band-152)/100)**2)+.47*np.exp(-((band-385)/153)**2)
                rate = .88+.16*h+.00091*band
            else:
                body = .83+.39*np.exp(-((band-545)/211)**2)
                rate = 1.11+.16*h+.00079*band
            amp = body*np.sin(np.pi*h*point)/(h**(1.48-.24*v)*np.sin(np.pi*point))
            x += amp*np.sin(h*(1+.000044*h*h)*phase+.14*h)*np.exp(-rate*t)
        x = np.tanh(x*.96)
        noise = .126 if bass else .087
    size = min(.082, hold)
    x[:nsec(size)] += noise*colored(size, 170 if kind=='bass' else 620,
                                   1100 if kind=='bass' else 3400,2)*np.exp(-times(size)/.014)
    return v*fade(x, attack, release)


def murmur(s, start, length, f, pan, level):
    # Voiced hum with a closed mouth opening briefly into an "oh".
    t = times(length)
    p = t/length
    pitch = np.interp(p, [0,.14,.36,.58,.83,1], [.94,.98,1.19,1.16,1,.9])
    phase = np.cumsum(TAU*f/SR*(pitch+.009*np.sin(31*t)+rng.normal(0,.016,len(t))))
    vowel = np.sin(np.pi*p)**2
    x = np.zeros_like(t)
    for i in range(1,22):
        freq = i*f*pitch
        resonance = (.75*np.exp(-((freq-255-162*vowel)/109)**2)
                     +.44*vowel*np.exp(-((freq-936)/149)**2)
                     +.19*np.exp(-((freq-2350)/210)**2))
        x += (.15+resonance)*np.sin(phase*i)/i**.87
    x += .023*colored(length,320,1620)
    s.put(start, x*np.sin(np.pi*p)**1.15, level, pan)


def applause(s, start, duration, count):
    for at in np.sort(rng.uniform(0,duration,count)):
        t = times(.104)
        x = .57*colored(.104,660,1850,2)+.35*colored(.104,1980,5830,2)
        x *= np.exp(-t/rng.uniform(.005,.012))
        x += modes(t, [(810,.49,6),(1180,.35,4)], .25)
        s.put(start+at, fade(x,.0008), .078*(1-.65*at/duration),rng.uniform(-.66,.66))


def signals(emit):
    s = Track(.12)
    s.put(0, knock(1.16))
    s.put(.022, knock(.89),.18)
    emit('tap',s,-15.2,.24)
    s = Track(.25)
    s.put(0, knock(.93))
    s.put(.094, knock(.72), .84)
    s.put(.096, leather(.25), .31)
    emit('nope',s,-8.6,.28)
    s = Track(.2)
    # Two small catches of the escapement. The second has almost no body.
    t = times(.109)
    catch = modes(t, [(1140,.4,4),(2433,.32,7),(3862,.17,11),(5704,.09,4)],.01)
    s.put(0, fade(catch,.00023))
    s.put(.057,knock(1.63),.26)
    s.put(.002,brush(.051,1500,4890),.014)
    emit('late',s,-15.6,.3)
    s = Track(.3)
    s.put(0,knock(.86),.87)
    s.put(.026, note('glass',74,.091),.55)
    emit('call',s,-15.4,.31)
    s = Track(.7)
    s.put(0, timber(.6,1.7),.56,-.18)
    s.put(.049,knock(.7),.45,-.16)
    s.put(.09,brush(.454,170,1400,1.2),.033,-.2)
    for at,key,v in [(.061,81,.31),(.125,86,.26),(.226,81,.18),(.36,86,.1)]:
        s.put(at,note('glass',key,.14),v,-.24)
    emit('join',s,-13.5,.25)
    s = Track(.7)
    # A small answering turn of the title tune, played on muted strings.
    for at,k,g in [(0,62,.54),(.088,65,.47),(.194,67,.65)]:
        s.put(at,note('box',k,.132 if k!=67 else .244,.59),g,.08)
    s.put(.196,note('keys',58,.184,.54),.46,-.13)
    emit('good',s,-16,.32)
    s = Track(.8)
    pocket(s,.55,-.08)
    s.put(.286,note('box',55,.14,.69,-.42),.21)
    s.put(.456,note('box',49,.13,.7,.8),.21)
    emit('scratch',s,-3.8,.24)

    def play(kind, at, keys, hold, gain, pan=0, delay=.012):
        for j,k in enumerate(keys):
            s.put(at+j*delay,note(kind,k,hold,.73),gain,pan)

    s = Track(.7)
    play('keys',0,[57,63],.129,.57)
    play('keys',.222,[53,62],.224,.53)
    s.put(0,knock(.6),.25)
    emit('foul',s,-12.7,.34)
    s = Track(.6)
    play('box',0,[62],.124,.95)
    play('keys',.141,[58,67],.193,.46,.06,.018)
    emit('turn',s,-16.4,.38)
    for i,k in enumerate([74,77,79]):
        s = Track(.35)
        play('glass',0,[k],.131,.93)
        play('keys',0,[k-12],.106,.225)
        emit('star'+str(i+1),s,-18.7+i*.68,.22)
    s = Track(1.6)
    play('box',0,[55,62,65,67],.42,.41,-.17,.083)
    play('glass',.411,[74,77,79],.354,.4,.19,.119)
    play('keys',.825,[58,65,69,74],.45,.36)
    emit('solved',s,-14.1,.47)
    s = Track(2)
    play('bass',0,[39],.421,.54)
    play('keys',0,[55,62,65],.37,.45,-.17)
    play('box',.015,[67,72],.32,.79,.15,.24)
    play('bass',.667,[34],.79,.6)
    play('keys',.677,[53,60,62,67],.81,.49,-.17,.03)
    play('box',.688,[70],.92,.74,.13)
    applause(s,.764,.736,7)
    emit('frame',s,-13,.48)
    s = Track(2.2)
    play('bass',0,[39],.59,.59)
    play('keys',0,[54,58,62],.51,.44)
    for t,k,d in [(0,65,.34),(.4,63,.25),(.87,62,.78)]:
        play('box',t,[k],d,.8,.18)
    play('bass',.862,[34],.83,.61)
    play('keys',.883,[53,57,60],.813,.43,-.16,.043)
    emit('lose',s,-15.2,.49)
    s = Track(3.2)
    for at,b,ch in [(0,36,[51,58,62]),(.765,41,[51,57,62]),(1.578,34,[53,60,62,67])]:
        play('bass',at,[b],.7,.59)
        play('keys',at,ch,.64,.43,-.23,.02)
    for at,k,d in [(0,62,.19),(.241,65,.13),(.396,67,.31),(.794,72,.39),
                   (1.202,69,.26),(1.571,70,.94)]:
        play('box',at,[k],d,.85,.13)
    play('glass',1.72,[74,77,82],.49,.27,.24,.079)
    applause(s,1.358,1.52,25)
    murmur(s,1.47,.81,143,-.41,.26)
    murmur(s,1.65,.62,208,.5,.18)
    emit('win',s,-12,.56)


# Bass and close right-hand voicings. Keep the thirds and sevenths moving
# by small steps and leave the centre of the instrument clear for the tune.
CHORDS = {
    'B6': (34,[53,55,60,62]), 'BM': (34,[53,57,60,62]),
    'B/D':(38,[53,55,58,62]), 'B7':(34,[50,56,60,67]),
    'D/A':(33,[54,60,63,69]), 'D7':(38,[54,60,63,69]),
    'Gm':(31,[53,57,58,62]), 'Gm/F':(41,[53,58,62,69]),
    'G7':(43,[53,59,64,69]), 'Ga':(43,[53,59,63,68]),
    'Cm':(36,[51,55,58,62]), 'Cm/F':(41,[51,55,58,62]),
    'F7':(41,[51,57,62,67]), 'Fa':(41,[51,57,61,66]),
    'Dm':(38,[53,57,60,64]), 'Fm':(41,[51,55,56,60]),
    'E':(39,[55,58,62,65]), 'Em':(39,[54,58,60,65]),
    'Am5':(33,[55,60,63,69]), 'C7':(36,[52,58,62,67]),
    'Ab':(32,[51,55,58,60]), 'Db':(37,[53,56,60,63]),
    'Gb7':(42,[52,58,63,68]), 'B/F':(41,[53,58,62,67])
}

A = ['B6','D/A','Gm','G7','Cm','F7','Dm Ga','Cm F7']
RETURN = ['BM','Fm B7','E','Em','Dm Ga','Cm F7','B6','Cm F7']
TITLE = ['B/D','D/A','Gm','Cm/F F7']+A+RETURN
ROOM = A+['BM','Am5 D7','Gm','Gm/F','E','C7','Cm','Cm/F F7']+[
    'Fm','B7','E','Em','Db','Gb7','Cm','Cm/F Fa']+RETURN

# Beat offsets in quarters. The pickup D F G reaches across the bar to C.
HEAD = [
    (-.99,62,.45),(-.43,65,.31),(.03,67,1.21),(1.6,72,.79),(2.65,70,.83),
    (4.04,69,1.28),(5.62,66,.32),(6.01,62,.84),
    (7.59,65,.34),(8.05,67,1.65),(10.64,62,.36),(11.05,58,.58),
    (12.54,59,.39),(13.03,62,.48),(13.66,64,.79),(14.61,67,.68),
    (16.02,63,1.21),(17.6,62,.36),(18.01,60,1.29),
    (20.59,57,.36),(21,60,.49),(21.65,62,1.18),
    (23.63,65,.41),(24.09,69,.96),(25.6,67,.31),(26.03,65,.8),
    (27.56,63,.35),(28.04,62,1.15),(29.63,60,.82)]
LAST = [
    (-.97,62,.42),(-.42,65,.29),(.03,67,1.26),(1.59,72,.86),(2.61,70,1.13),
    (4.55,68,.35),(4.99,67,.49),(5.62,65,.32),(6.02,62,1.29),
    (7.62,63,.32),(8.03,67,1.39),(9.68,70,.37),(10.1,74,1.36),
    (12.03,72,.81),(13.59,70,.35),(14.03,66,1.14),
    (15.62,65,.35),(16.04,69,1.28),(17.65,67,.32),(18.03,65,1.1),
    (19.62,63,.31),(20.04,62,.81),(21.54,60,.46),(22.17,57,.7),
    (23.63,60,.34),(24.04,58,2.01)]


def rain(s, quiet):
    # Filtered window wash, very distant passing tyres and random little drops.
    duration = len(s.a)//SR
    for side in (-.77,.77):
        for i in range(duration//8):
            l = 12
            x = .6*colored(l, 116, 547, 2)+.46*colored(l, 690, 4160, 2)
            s.put(8*i-2,fade(x,2,2),.008 if quiet else .006,side)
    for at in ([8,42,88,111] if quiet else [9,49]):
        t = times(7)
        s.put(at, colored(7,166,980,2)*np.sin(np.pi*t/7)**3,.013,.28)
    for at in rng.uniform(0,duration,int(duration*3.7)):
        t = times(.073)
        f = rng.uniform(970,3790)
        drop = (.39*colored(.073,690,4800,2)+np.sin(TAU*f*t*(1+2.2*t)))
        drop *= np.exp(-t/rng.uniform(.002,.009))
        s.put(at,fade(drop,.001),rng.uniform(.006,.029),rng.uniform(-.86,.86))


def score(name):
    quiet = name=='room'
    meta = music[name]
    beat = 60/meta['bpm']
    s = Track(meta['seconds'], True)
    rain(s, quiet)
    def struck(pos, kind, pitch, length, level, v=.73, pan=0, slide=0):
        at = pos*beat+rng.normal(0,.006)
        s.put(at,note(kind,pitch,length*beat,v*rng.uniform(.94,1.06),slide),level,pan)

    def chord(at, keys, length, level, roll=.021):
        for j,k in enumerate(keys):
            struck(at+j*roll,'keys',k,length*rng.uniform(.86,1.04),
                   level,.63 if quiet else .72,-.31+.009*(k-56))

    def tune(start, line, kind='box', gain=1):
        for j,(b,p,d) in enumerate(line):
            v = .67+.096*min(1,d)-.055*(d<.4)+.052*np.cos(j*1.35)
            slide = -.43 if kind=='box' and d>.9 and j%3==2 else 0
            struck(4*start+b,kind,p,d,gain,v,.19 if kind=='box' else -.09,slide)

    # Left-hand movement before a few of the larger changes of position.
    for b in ([1.59, 46.7, 82.09, 110.1] if quiet else [9.6,17.6,33.6,49.59,58.1]):
        t = times(.124)
        y = brush(.124,1170,2560,1.34)
        y += .6*np.sin(TAU*(892*t+4200*t*t))*np.sin(np.pi*t/.124)**2
        s.put(b*beat-.124, y, .016 if quiet else .022, .18)
    seq = ROOM if quiet else TITLE
    for bar, changes in enumerate(seq):
        entry = bar*4
        for j,key in enumerate(changes.split()):
            at = entry+j*2
            bass, keys = CHORDS[key]
            span = 2 if ' ' in changes else 4
            if quiet:
                # Pairs of players sit out. At the end of a phrase only
                # the window and the decaying strings may be left sounding.
                if bar not in (3,7,11,15,19,22,27,31) or j:
                    struck(at,'bass',bass,1.43 if span==2 else 1.91,.57,.66)
                if bar not in (2,10,16,21,28) or j:
                    lag = [.58,.06,.09,1.06,.07,.62,.03,.18][bar%8] if span==4 else .07
                    chord(at+lag, keys[1:] if bar%3==1 else keys,
                          min(span-0.49, [1.33,2.14,.96,1.42][bar%4]),.298,
                          [.043,.017,.096,.031][bar%4])
                if bar in (4,12,18,26):
                    struck(at+2.58,'bass',bass+7,.73,.44,.62)
                if bar in (2,10,16,21) and j==0:
                    for z, k in enumerate(keys[1:]):
                        struck(at+.62+.46*z,'box',k,1.17,.36,.62,.23)
            else:
                intro = bar<3
                if bar>0:
                    struck(at,'bass',bass,1.35 if span==2 else 1.77,.65)
                if not intro and span==4 and bar not in (9,15,18):
                    b = bass+7 if bass<39 else bass-5
                    if key=='D/A':
                        b = 38
                    struck(at+2.04,'bass',b,.72,.48,.61)
                if bar in (3,7,11,17) and j==len(changes.split())-1:
                    goal = seq[bar+1].split()[0]
                    struck(entry+3.56,'bass',CHORDS[goal][0]-1,.37,.39,.66)
                lag = .06 if j or intro else [.02,.56,.03,.07][bar%4]
                chord(at+lag,keys,1.32 if span==2 else 1.67,.344,.085 if intro else .02)
                if span==4 and not intro and bar%4!=2:
                    chord(at+2.61,keys[1:],.48,.219,.014)
        if not quiet and 3<=bar<19:
            for pos, amp in [(0,.019),(1,.032),(2,.017),(3,.029)]:
                s.put((entry+pos+.021)*beat,brush(.217, 980,5760, .67),amp,.33)
            sw = times(.6)
            s.put((entry+2.44)*beat,brush(.6,650,3520)*np.sin(np.pi*sw/.6)**2,.028,.28)
        elif quiet and bar in (4,8,12,18,24,26,29):
            s.put((entry+1.26)*beat, brush(.66,560,3600,.8),.019,.39)

    if not quiet:
        tune(0,[(.31,53,.61),(1.03,58,.44),(1.64,60,.34),(2.09,62,1.3),
                (4.54,63,.44),(5.13,62,.69),(6.03,57,.35),(6.54,54,.68),
                (8.04,55,1.77)],'box',.83)
        tune(4,HEAD)
        tune(12,LAST)
        tune(19,[(.07,63,.39),(.62,62,.66),(1.59,60,1.39)],'keys',.54)
    else:
        tune(0,HEAD[:6]+[(6,62,1.2),(8.11,55,1.72)],'box',.78)
        tune(4,[(.56,63,1.12),(2.08,62,.52),(2.68,60,1.3),
                (5.03,57,.46),(5.64,60,.38),(6.09,62,1.04)],'keys',.65)
        tune(6,[(.62,65,.38),(1.12,69,.73),(2.07,67,.67),(4.04,63,1.2)],'box',.7)
        tune(8,[(.07,62,1.6),(2.56,60,.34),(3.03,58,.77),(5.02,57,.52),
                (6.03,54,1.38),(8.08,55,1.92)],'keys',.69)
        tune(11,[(1.64,58,.32),(2.09,62,.52),(2.68,65,.91),
                 (4.11,67,1.83),(7.62,62,.34),(8.03,64,.95),(9.55,67,.78),
                 (10.64,62,.54),(12.09,60,1.73)],'box',.75)
        tune(16,[(2.67,65,.37),(3.09,67,.83),(4.14,68,1.29),(6.65,65,.42),
                 (7.22,62,.63),(8.11,63,1.48),(10.6,67,1.02),(12.16,66,1.88)],'keys',.71)
        tune(20,[(.07,65,1.04),(1.61,68,.41),(2.07,72,1.34),
                 (4.11,70,1.12),(6.66,68,.38),(7.17,66,.76),(8.12,67,1.45),
                 (9.66,63,.51),(10.27,60,1.12)],'box',.72)
        tune(24,LAST[:5]+[(5.03,68,.43),(5.67,67,.33),(6.06,65,1.03),
                           (8.19,63,1.73)],'keys',.66)
        tune(27,[(1.62,60,.39),(2.1,63,1.06),(4.1,65,1.24),(5.61,67,.43),
                 (6.13,65,.79),(7.61,63,.38),(8.08,62,.82),(9.6,60,.92),
                 (12.03,58,1.83)],'box',.74)
    space(s,.35 if quiet else .31)
    # Soft tape-like headroom on the mix bus, no resetting dynamics at bar one.
    a = np.tanh(.91*s.a)
    a *= db(-20.6 if quiet else -20.3)/rms(a)
    a = np.tanh(a/.79)*.79
    # Measure the finished arrangement, including the rain and all the rests.
    # FFmpeg is a meter only. No processing or generated audio comes from it.
    scan = subprocess.run(['/opt/homebrew/bin/ffmpeg','-nostats','-hide_banner',
        '-f','f32le','-ar',str(SR),'-ac','2','-i','pipe:0',
        '-af','ebur128=framelog=verbose','-f','null','-'],
        input=a.astype('<f4').tobytes(), capture_output=True,check=True)
    measured = float(re.findall(rb'\bI:\s+([-\d.]+) LUFS',scan.stderr)[-1])
    target = -33 if quiet else -18
    return a*min(db(target-measured),.76/np.max(abs(a)))


# Match the short-term energy of each class in the phone passband.
# Keep several dB between gestures even at the extremes of each set.
PHONE = {'ball-soft':-23.4, 'ball-mid':-19.6, 'ball-hard':-16.1,
         'cue-soft':-22.9, 'cue-mid':-19, 'cue-hard':-15.6,
         'cushion-soft':-22.2, 'cushion-hard':-16.7, 'chalk':-30.5,
         'pocket-soft':-21.1, 'pocket-hard':-16.2, 'place':-26,
         'break':-13.6, 'rack':-21, 'scratch':-18.6}


def balance(a, name, peak):
    family = name.rstrip('1234')
    ceiling = db(peak)
    if family not in PHONE:
        return a*ceiling/np.max(np.abs(a))
    f = np.fft.rfftfreq(len(a),1/SR)
    h = 1/np.sqrt((1+(300/(f+.01))**6)*(1+(f/6600)**6))
    target = db(PHONE[family]+rng.uniform(-.2,.2))
    def level(x):
        y = np.fft.irfft(np.fft.rfft(x.mean(axis=1))*h,len(x))
        energy = np.cumsum(np.r_[0.,y*y])
        n = SR//20
        return np.sqrt(np.max(energy[n:]-energy[:-n])/n)
    # Round the tallest peaks at four times the sample rate, then filter
    # out harmonics above the output bandwidth before decimation.
    n = len(a)
    spectrum = np.fft.rfft(a,axis=0)
    if n%2==0:
        spectrum[-1] *= .5
    source = np.fft.irfft(spectrum,4*n,axis=0)*4
    cutoff = .5+.5*np.cos(np.pi*np.clip((f-16500)/(SR/2-16500),0,1))
    gain = target/level(a)
    # A short look-ahead envelope takes stress off the saturator. Scale
    # the stereo pair together so a loud contact stays in the same place.
    width = 33
    env = np.max(abs(a),axis=1)
    local = np.lib.stride_tricks.sliding_window_view(np.pad(env,width//2),width).max(axis=1)
    window = np.hanning(width)
    local = np.convolve(local,window/window.sum(),'same')
    reduction = np.maximum(1,local*gain/ceiling*1.4)**.62
    source /= np.interp(np.arange(n*4)*.25,np.arange(n),reduction)[:,None]
    for _ in range(5):
        u = source*(gain/ceiling)
        v = np.clip(u,-.64,.64)
        y = v+.36*np.tanh((u-v)/.36)
        band = np.fft.rfft(y,axis=0)[:len(f)]*cutoff[:,None]
        b = np.fft.irfft(band,n,axis=0)*(ceiling/4)
        gain *= target/level(b)
    for ch in b.T:
        fade(ch,.000045,.001)
    return b


def main(folder):
    global rng
    folder.mkdir(exist_ok=True,parents=True)

    def emit(name,s,peak,wet):
        space(s,wet)
        for ch in s.a.T:
            fade(ch,.000068,min(.055,len(ch)/SR*.21))
        save(folder,name,balance(s.a,name,peak))

    rng = np.random.default_rng(SEED)
    table_sounds(emit)
    rng = np.random.default_rng(SEED+1)
    signals(emit)
    for i,name in enumerate(music):
        rng = np.random.default_rng(SEED+2+i)
        save(folder,name,score(name))
    (folder/'music.json').write_text(json.dumps(music,indent=2)+'\n')


if __name__ == '__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
