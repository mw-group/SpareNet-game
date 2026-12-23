"""Midnight Yatai. Run with Python and NumPy, optionally passing an output directory."""
import json
import math
from pathlib import Path
import sys
import wave
import numpy as np

SR = 44100
TAU = 2 * np.pi
BPM, METER, BARS = 96, 4, 32
BEAT = 60 / BPM
LENGTH = BARS * METER * BEAT
SEED = 130724
R = np.random.default_rng(SEED)


def hz(note):
    return 440 * 2 ** ((note - 69) / 12)


def timebase(seconds):
    return np.arange(max(1, round(seconds * SR))) / SR


def ease(t, duration):
    return .5 - .5 * np.cos(np.pi * np.clip(t / duration, 0, 1))


def env(t, attack=.001, release=.008):
    return ease(t, attack) * ease(t[-1] - t, release)


def colored(t, low, high, slope=2):
    # Smooth spectral edges give the contacts a finite bandwidth, without ringing.
    f = np.fft.rfftfreq(len(t), 1 / SR)
    y = np.fft.rfft(R.standard_normal(len(t)))
    y /= np.sqrt((1 + (low / (f + .001)) ** (2*slope)) * (1 + (f / high) ** (2*slope)))
    y[0] = 0
    x = np.fft.irfft(y, len(t))
    return x / (x.std() + 1e-9)


def track(seconds):
    return np.zeros((round(seconds * SR), 2))


def add(bus, start, x, gain=1., pan=0.):
    # The long bus is a circle, including pickups, releases and late echoes.
    i = round(start * SR)
    loop = len(bus) == round(LENGTH * SR)
    if loop:
        i %= len(bus)
    g = gain * np.sqrt([1 - pan, 1 + pan])
    lo, hi = max(0, -i), min(len(x), len(bus)-i)
    if hi > lo:
        bus[i+lo:i+hi] += x[lo:hi, None] * g
    if loop and hi < len(x):
        bus[:len(x)-hi] += x[hi:, None] * g


def room(x, rt, amount, loop=False):
    # Two unequal roomsides, a handful of specular reflections and a dark diffuse tail.
    t = timebase(rt)
    n = len(x) if loop else 1 << (len(x)+len(t)-1).bit_length()
    dry = x.copy()
    for side in range(2):
        ir = (colored(t, 280, 4900) * np.exp(-9*t/rt)
              + .55*colored(t, 190, 1550) * np.exp(-6*t/rt)) * ease(t-.016, .028)
        ir /= np.linalg.norm(ir)
        for delay, amp in zip([.009, .015, .024, .037, .051], [.44, -.31, .32, .23, -.19]):
            ir[round((delay + R.uniform(-.002, .002))*SR)] += amp
        send = .77*dry[:, side] + .23*dry[:, 1-side]
        wet = np.fft.irfft(np.fft.rfft(send, n) * np.fft.rfft(ir, n), n)
        x[:, side] += wet[:len(x)] * amount * .29
    return x


def string(f, length, v, bend=0, bass=False):
    # Displaced string with pick position, bridge colour, and slightly stiff upper modes.
    t = timebase(length + (.14 if bass else .24))
    u = R.uniform(.13, .23)
    phase = f*TAU*(t + (.00058 if bass else .00017)*(1-np.exp(-t/.016))
                   + .00010*np.sin(TAU*4.8*t)*ease(t-.12, .33)
                   - bend*.0045*(1-np.exp(-t/.078)))
    y = np.zeros_like(t)
    for k in range(1, 14 if bass else 11):
        a = np.sin(np.pi*k*u) / (np.sin(np.pi*u)*k**(1.39 if bass else 1.32))
        a *= np.exp(-(k-1)*(.205-.12*v))
        if bass and k == 2:
            a *= 1.13
        rate = (1.45 if bass else 1.37) + .52*k + .029*k*k
        ph = phase*k*(1 + (.000014 if bass else .000052)*k*k)
        partial = np.sin(ph)
        if not bass:
            partial = .76*partial + .26*np.sin(ph*1.0022+.32*k)
        y += a*partial*np.exp(-rate*t)
    # Short sympathetic buzz at the nut, then only the free string.
    if not bass:
        contact = np.maximum(.0, np.sin(phase+.43)-.71)
        y += .52*(contact-.047)*np.exp(-13*t)
        # Slightly roll off the hard leading edge of the high strings.
        y *= (1 - .19*np.clip((f-295)/224,0,1)*np.exp(-t*7.4))
    y += .14*colored(t, 420 if bass else 1100, 2500 if bass else 4800)*np.exp(-t*85)
    return y*env(t, .003, .14 if bass else .24)


def tine(f, length, v):
    t = timebase(length+.24)
    p = TAU*f*t
    # Reed-like tine pickup, hammer and the two rates of decay of the fork.
    strike = (.28+.58*v)*np.sin(2.003*p)*np.exp(-t*7)
    y = (np.sin(p+strike) + .20*np.sin(p*1.0029+.52))*np.exp(-1.25*t)
    y += .27*np.sin(2*p+.2)*np.exp(-2.9*t) + .125*v*np.sin(3.995*p)*np.exp(-5*t)
    y += v*.079*np.sin(5.93*p)*np.exp(-18*t) + .063*colored(t, 400, 2100)*np.exp(-72*t)
    return y*env(t, .005, .24)


def reed(f, length, v, bend=0):
    t = timebase(length+.085)
    # Bellows, a scoop into the pitch and delayed finger vibrato.
    air = colored(t, 350, 3400)
    pressure = colored(t, 2, 18)
    vib = np.sin(TAU*R.uniform(4.7, 5.35)*t)*ease(t-.085, .26)
    pitch = 1 - (.009+.047*bend)*np.exp(-t/.043) + .0055*vib + .00094*pressure
    pitch -= .007*ease(t-length+.025, .11)
    p = np.cumsum(pitch)*TAU*f/SR
    y = np.sin(p) + .27*np.sin(2*p+.39) + .33*np.sin(3*p+.64)
    y += v*(.11*np.sin(4*p+1) + .136*np.sin(5*p+1.2) + .043*np.sin(7*p+1.5))
    # Upper harmonics open as the air builds. A little key noise marks the tongue.
    y += (.096*np.sin(6*p+.88)+.07*np.sin(9*p+1.45))*ease(t,.061)*np.exp(-3.2*t)
    # Reshape the long notes once the initial pressure has settled.
    swell = np.sin(np.pi*np.minimum(t/length,1))**2
    y *= (1 + .038*pressure + .044*vib) * ease(t, .046) * (.91+.16*swell)
    y += (.048+.115*np.exp(-28*t))*air
    return y*env(t, .015, min(.126, length*.6))*(1-.16*ease(t, .4))


def mallet(f, length, v):
    t = timebase(length+.29)
    p = TAU*f*t
    y = np.sin(p) + .21*np.sin(p*1.003+.3)
    y += (.31*np.sin(p*3.98)+.143*np.sin(p*6.23))*v*np.exp(-t*11)
    y += .21*np.sin(2.014*p)*np.exp(-t*4.4)
    y += .1*colored(t, 880, 3500)*np.exp(-t*120)
    return y*(1+.06*np.sin(31*t))*np.exp(-2.7*t)*env(t, .0025, .29)


def voice(bus, pos, kind, note, length, gain, pan, bend=0, v=.8):
    f = hz(note + R.normal(0, .032))
    if kind == 's':
        x = string(f, length, v, bend)
    elif kind == 'b':
        x = string(f, length, v, bend, True)
    elif kind == 'r':
        x = reed(f, length, v, bend)
    elif kind == 'p':
        x = tine(f, length, v)
    else:
        x = mallet(f, length, v)
    add(bus, pos, x, gain, pan)


def puff(bus, pos, length, low, high, gain, pan, attack, decay):
    t = timebase(length)
    y = colored(t, low, high)*env(t, attack, min(length*.27, .06))*np.exp(-t/decay)
    add(bus, pos, y, gain, pan)


def knock(bus, pos, f, decay, gain, pan=0, material='wood'):
    # Ratios and damping of the modes differ for wood, pottery, glass and metal.
    modes = {
        'wood': [(1,1,1), (1.54,.5,.57), (2.37,.48,.43), (3.92,.27,.24), (5.14,.17,.17)],
        'cup': [(1,1,1), (1.012,.37,.72), (2.68,.36,.56), (4.38,.19,.27), (6.11,.13,.18)],
        'ice': [(1,1,1), (1.39,.71,.68), (1.91,.43,.52), (2.81,.27,.46), (3.78,.31,.33)],
        'pot': [(1,1,1), (1.022,.57,.86), (1.79,.65,.71), (2.53,.32,.52), (3.37,.37,.41), (5.24,.25,.26), (8.8,.14,.16)]
    }
    t = timebase(decay*5)
    y = np.zeros_like(t)
    for ratio, a, d in modes[material]:
        if ratio*f < 16600:
            y += a*np.sin(TAU*f*ratio*t+R.uniform(-.6,.6))*np.exp(-t/(d*decay))
    y += .19*colored(t, 740, 5700)*np.exp(-t/.003)
    add(bus, pos, y*env(t, .00068, .004), gain, pan)


# Root plus close inner voicings, numbered in semitones from MIDI C-1.
CHORDS = {
    'D': (38,[54,57,59,64]), 'DM': (38,[54,57,61,64]),
    'Bm': (35,[50,54,57,61]), 'Em': (40,[55,59,62,66]),
    'A': (33,[49,55,59,66]), 'As': (33,[52,55,59,62]),
    'Fm': (42,[52,57,61,66]), 'B7': (35,[51,57,60,66]), 'B': (35,[51,57,61,66]),
    'Am': (33,[52,55,60,64]), 'D7': (38,[54,60,64,69]),
    'G': (31,[54,57,59,62]), 'Gm': (31,[52,55,58,62]),
    'F7': (30,[52,58,61,67]), 'F': (30,[52,58,61,68]), 'Fa': (33,[52,54,57,61]),
    'Df': (42,[50,57,61,66]), 'E7': (40,[50,56,59,66]),
}
SCORE = [
    'D','Bm','Em','As A','Fm','B7','Em A','D A',
    'DM','Bm','Em','As A','Am D7','G','Gm','D F7',
    'Bm','Fa','G','Df','Em','F','Bm E7','Em A',
    'D','Bm','Em','As A','Fm B','Em A','D','As A'
]


def swing(b):
    return BEAT*(b + .073*(1 - abs(2*(b % 1)-1)))


def rhythm(bus):
    # Downbeat, delayed offbeat and the occasional anticipation of the next bar.
    patterns = [
        [(0,1.22,1),(1.5,.48,.67),(3,.6,.77)],
        [(.5,.86,.89),(2,.45,.81),(3.5,.34,.51)],
        [(0,.62,.97),(1.5,1.26,.84)],
        [(0,1.28,.94),(2,.64,.83),(3.5,.3,.68)]
    ]
    for bar, words in enumerate(SCORE):
        harmony = words.split()
        base = 4*bar
        def at(b):
            return swing(base+b) + R.normal(.007, .008)
        def chord(b):
            return CHORDS[harmony[int(b>=2 and len(harmony)==2)]]
        def bass(b, note, duration, vel, bend=0):
            voice(bus, at(b), 'b', note, duration*BEAT, .235*vel, -.035, bend)
        pattern = patterns[3 if len(harmony)==2 else (bar+bar//8)%3]
        if bar in (7,15,23,31):
            pattern = [(0,1.35,.92),(2,.89,.7)]
        if 16 <= bar <= 19:
            pattern = [(0,2.1,.95),(2.5,.91,.69)]
        for b,d,v in pattern:
            chord_time = at(b)
            notes = chord(b)[1]
            if v < .72:
                notes = notes[1:]
            for j,n in enumerate(notes):
                voice(bus, chord_time+.012*j+R.normal(0,.003),'p',n,d*BEAT,
                      .092*v*R.uniform(.87,1.07), -.43+.068*j, v=v)
        root = chord(0)[0]
        bass(0,root,1.77 if bar%4 else 1.35,1, .39 if bar%4==0 else 0)
        nextroot = CHORDS[SCORE[(bar+1)%BARS].split()[0]][0]
        fifth = root+7 if root<37 else root-5
        if words in ('Fa','Df'):
            fifth = 37 if words=='Fa' else 38
        if bar in [0,8,18,24,30]:
            bass(1.5, root+12,.41,.5)
        if bar != 31:
            bass(2, chord(2)[0] if len(harmony)==2 else fifth,
                 .82 if bar%2 else 1.3, .84)
        if bar%2 or bar in [6,12,22,28]:
            approach = nextroot + (1 if nextroot<root else -1)
            if bar in (7,23,31):
                approach = 33
            bass(3.5 if bar%4!=1 else 3, approach, .4 if bar%4!=1 else .71, .59)
        for b in range(4):
            if bar in (15,23,31) and b>1:
                continue
            pos = at(b)
            light = .57 if 16<=bar<20 or bar==30 else 1
            if b%2 == 0:
                t = timebase(.29)
                foot = np.sin(TAU*(63*t+1.2*(1-np.exp(-46*t)))) + .21*np.sin(TAU*132*t)
                add(bus,pos,foot*np.exp(-17*t)*env(t,.003,.025),.212*light*(1-.17*b))
                puff(bus,pos,.072,200,1200,.031*light,.03,.002,.015)
            else:
                puff(bus,pos,.32,530,4300,.033*light,.32,.011,.084)
                knock(bus,pos, 405+R.normal(0,15),.022,.061*light,.25)
                if bar%4==2 or 8<=bar<16:
                    knock(bus,pos+.008, 808,.015,.023*light,.34)
            # Circling wire brush and the heel of the brush on swung eighths.
            puff(bus,pos-.145,.39,930,5200,.018*light,-.24,.159,.48)
            puff(bus,at(b+.5),.14,3800,8900,.014*light*R.uniform(.62,1.2),-.31,.004,.042)
        if bar%8==7:
            puff(bus,at(2.75),.81,710,6350,.023,.36,.43,.78)
        if bar in (8,20,24):
            puff(bus,at(0),1.8,3300,10100,.015,.26,.023,.42)

# Each phrase is a list of (beat from bar line, pitch, gate in beats, accent, scoop).
# The last two pickup notes are heard across the loop point.
HOOK = [(0,66,1.24,1), (1.5,69,.42,.82), (2,71,.84,1,.78),
        (3,69,.43,.87), (3.5,64,1.25,.84), (5,66,.7,.77), (6,62,1.12,.91)]
REPLY = [(0,64,.84,.92), (1,66,.45,.69), (1.5,67,1.34,.94,.48),
         (3,71,.41,.71), (3.5,69,1.67,1), (5.5,64,.39,.66), (6,61,.96,.79)]


def melody(bus):
    def line(bar, kind, notes, level=1, pan=None):
        amp, place = {'r':(.167,.102),'s':(.296,.235),'m':(.161,-.38),'p':(.196,-.12)}[kind]
        for b,n,d,v,*bend in notes:
            pos = swing(4*bar+b)+R.normal(.018 if kind=='r' else .009,.007)
            gate = swing(b+d)-swing(b)
            voice(bus,pos,kind,n,gate,amp*v*level*R.uniform(.95,1.04),
                  place if pan is None else pan,bend[0] if bend else 0, v)
    line(0,'s',HOOK)
    line(2,'s',REPLY)
    line(4,'s',[(0,66,1.24,1),(1.5,69,.41,.78),(2,73,1.28,.99,.87),
                (3.5,71,.42,.72),(4,69,1,.91),(5,66,.75,.78),(6,63,1,.82,.5)])
    line(6,'s',[(0,64,1,.88),(1,67,.44,.76),(1.5,66,.81,.86),
                (2.5,64,.42,.76),(3,61,.71,.71),(4,62,1.58,1)])
    line(1,'m',[(3,78,.44,.78),(3.5,76,.5,.7)],.74)
    line(3,'m',[(3,69,.44,.84),(3.5,73,.5,.74)],.73)
    line(5,'m',[(3,78,.4,.62),(3.5,75,.42,.7)],.68)
    line(7,'m',[(1.5,66,.36,.87),(2,71,.52,.94),(2.5,69,.75,.8)],.89)
    line(7,'r',[(3,57,.45,.63),(3.5,62,.41,.74)])
    line(8,'r',HOOK)
    line(10,'r',REPLY[:5]+[(5.5,71,.41,.74),(6,73,1,.87,.43)])
    line(12,'r',[(0,72,1.31,.92,.43),(1.5,71,.43,.83),(2,69,.92,.87),
                 (3,66,.77,.78),(4,67,2.21,1,.6),(6.5,69,.36,.71),(7,71,.81,.84)])
    line(14,'r',[(0,70,1.29,1,.4),(1.5,67,.44,.77),(2,64,1.08,.92),
                 (3.5,62,.4,.76),(4,66,1.33,.98),(5.5,64,.35,.68),(6,61,.91,.8)])
    line(9,'s',[(2.5,69,.32,.82),(3,73,.45,.9),(3.5,74,.71,.89,.5)],.64,-.32)
    line(11,'s',[(2.5,64,.36,.83),(3,66,.47,.85),(3.5,69,.71,.77)],.62,-.29)
    line(13,'s',[(1,59,.48,.81),(1.5,62,.44,.93),(2,66,1.07,.87,.44)],.76,-.34)
    line(15,'s',[(2,54,.4,.77),(2.5,58,.42,.78),(3,61,.41,.9),(3.5,64,.36,.93)])
    # Middle eight. A longer breath and a climbing response.
    line(16,'r',[(0,62,2.15,.92,.48),(2.5,61,.41,.73),(3,59,.71,.81),
                 (4,61,1.45,.9),(5.5,57,.9,.72)],.94)
    line(17,'s',[(2,61,.44,.76),(2.5,66,.45,.79),(3,69,.77,.9,.68),
                 (4,71,1.52,1,.54),(5.5,69,.45,.79),(6,67,.78,.91),
                 (7,62,.84,.78),(8,66,1.38,.98),(9.5,64,.42,.78),(10,62,.84,.82)])
    line(19,'r',[(3,59,.46,.7),(3.5,62,.42,.78),(4,64,1.28,.97,.63),
                 (5.5,66,.43,.74),(6,67,1.54,.98),(8,66,.93,.88),
                 (9,64,.45,.68),(9.5,61,.43,.77),(10,58,1.14,.89)])
    line(22,'r',[(0,59,.87,.89),(1,62,.43,.75),(1.5,66,1.19,.91,.52),
                 (3,68,.79,.72),(4,67,1,.9),(5,66,.42,.74),(5.5,64,1.15,.84)])
    line(21,'m',[(2.5,73,.47,.74),(3,76,.47,.86),(3.5,78,.84,.89)],.89)
    line(23,'s',[(3,57,.47,.84),(3.5,62,.44,.91)])
    line(24,'s',HOOK)
    line(24,'r',[(0,62,1.25,.84),(1.5,66,.39,.7),(2,69,.79,.8),
                 (3,66,.4,.74),(3.5,61,1.13,.73),(5,62,.71,.72),(6,59,1.03,.73)],.73,-.14)
    line(26,'r',REPLY[:5]+[(5.5,71,.44,.76),(6,73,.72,.83),(7,76,.79,.94,.48)])
    line(28,'s',[(0,73,1.25,1,.71),(1.5,69,.42,.84),(2,71,.72,.96),
                 (3,69,.43,.81),(3.5,66,.45,.72),(4,67,1.3,.92,.48),
                 (5.5,66,.43,.81),(6,64,.87,.9),(7,61,.72,.71),(8,62,2.4,1)])
    line(30,'m',[(.5,66,.45,.89),(1,69,.4,.84),(1.5,71,1.2,.94),
                 (3,69,.72,.8),(4,64,1.24,.83)],.89)
    line(31,'s',[(3,57,.46,.77),(3.5,62,.41,.88)])
    # A quiet left-hand catch from the neighbouring string on three of the scoops.
    # Use the same motion as a loose rake into the last tonic.
    for bar,beat,grace in [(4,2,71),(17,3,66),(28,0,71),(30,0,57)]:
        voice(bus,swing(4*bar+beat)-.064,'s',grace,.046,.106,.28,.18)
    # The stall falls quiet twice. Just the upper partials answer the last note.
    line(16,'m',[(1.5,73,.36,.69),(2,78,1.31,.76)],.54,.39)
    line(31,'s',[(.5,71,.44,.68),(1,69,.87,.7)],.5,-.41)


def night():
    bus = track(LENGTH)
    rhythm(bus)
    melody(bus)
    room(bus, 1.06, .49, True)
    # Rain directly on the awning, out beyond the players.
    for i in range(40):
        puff(bus, i*2-.5, 3.25, 600, 6200, .005, (-1)**i*.69, .87, 9)
    for _ in range(328):
        pos = R.uniform(0,LENGTH)
        pan = R.uniform(-.89,.89)
        puff(bus,pos,.064,1800,7300,R.uniform(.003,.012),pan,.001,.009)
        knock(bus,pos,R.uniform(740,2350),.012,R.uniform(.001,.008),pan,'cup')
    # A broad cut through the low mids leaves space for the harmony and pot sounds.
    # Equalize on the loop grid so filter memory also crosses the bar line.
    f = np.fft.rfftfreq(len(bus),1/SR)
    eq = 1 - .119*np.exp(-.5*((f-338)/126)**2) + .29*f*f/(f*f+1150**2)
    eq *= f*f / np.sqrt(f**4+34**4)
    for side in range(2):
        bus[:,side] = np.fft.irfft(np.fft.rfft(bus[:,side])*eq)
    return bus


def glide(bus, start, length, f0, f1, gain, pan=0, attack=.002, life=.39, edge=.2):
    # Exponentially relaxing pressure inside a drop, or a pitch fall in a drum.
    t = timebase(length)
    tau = length*.24
    p = TAU*(f1*t + (f0-f1)*tau*(1-np.exp(-t/tau)))
    y = np.sin(p) + edge*(np.sin(2*p+.41)+.41*np.sin(3*p+.3))
    add(bus,start,y*np.exp(-t/(life*length))*env(t,attack,length*.23),gain,pan)


def bubble(bus, start, f, gain, pan, scale=1):
    d = R.uniform(.045,.089)*scale
    glide(bus,start,d,f*.64,f*1.23,gain,pan,.0016,.29,.28)
    puff(bus,start,d*.56,650,4900,gain*.18,pan,.0006,.006)


def fry(bus, start, length, gain, count, pan=0):
    puff(bus,start,length,1900,8400,.21*gain,pan,.012,length*.44)
    for _ in range(count):
        b = R.random()
        p = pan+R.uniform(-.43,.43)
        f = R.uniform(1400,6500)
        puff(bus,start + b*length,R.uniform(.006,.031),f*.66,f*1.4,
             gain*R.uniform(.21,.89)*(1-b)**.6,p,.00039,.0045)


def fan(bus, start, notes, spacing, gain, length, kind='m', width=.34):
    for j,n in enumerate(notes):
        a = (j+1)/len(notes)
        voice(bus,start+j*spacing,kind,n,length,gain*(.66+.34*a),
              width*(2*a-1),.22 if kind=='s' else 0)


def controls():
    b = track(.12)
    knock(b,0,712,.019,.46)
    knock(b,.004,1395,.018,.24,.09,'cup')
    glide(b,.001,.075,390,219,.56,0,.003)
    yield 'tap',b,-24.8
    b = track(.25)
    for i,f in enumerate([415,302]):
        start = i*.103
        glide(b,start,.142,f*1.09,f*.79,.76,0,.006,.56,.72)
        knock(b,start,f*.64,.024,.56,-.06)
        puff(b,start,.09,280,1550,.126,.04,.003,.044)
    yield 'nope',b,-18.1
    for i,ratio in enumerate([1,1.078,.942]):
        b = track(.18)
        p = [-.29,.3,-.24][i]
        glide(b,0,.119,320*ratio,655*ratio,.39,p,.008,.44)
        puff(b,0,.128,970,5500,.17,p,.031,.091)
        glide(b,.054,.115,840*ratio,357*ratio,.61,-p,.009,.34)
        puff(b,.051,.11,610,3260,.14,-p,.021,.069)
        knock(b,.084+i*.004,521/ratio,.015,.34,-p)
        yield 'swap'+str(i+1),b,-23.8
    for i,f in enumerate([301,342,282,323]):
        b = track(.12)
        glide(b,0,.092,1.21*f,.69*f,.68,0,.0028,.26,.24)
        knock(b,.001,f*1.68,.012,.25,.08)
        puff(b,0,.059,560,2780,.164,-.11,.001,.014)
        puff(b,.019+i*.002,.049,350,1450,.098,.14,.002,.015)
        yield 'land'+str(i+1),b,-28
    for i,ratio in enumerate([1,.96,1.053]):
        b = track(.18)
        p = [-.22,.18,.23][i]
        glide(b,0,.098,608*ratio,1380*ratio,.31,p,.007,.45,.092)
        puff(b,0,.13,1520,5900,.094,-p,.029,.081)
        knock(b,.053+i*.004,1320*ratio,.025,.28,-p,'cup')
        yield 'collect'+str(i+1),b,-25.8


def matches():
    for i,n in enumerate([62,64,66,69,71,74]):
        b = track([.45,.45,.45,.5,.5,.6][i])
        f = hz(n)
        glide(b,0,.142,275+17*i,126+7*i,.54)
        for j,t in enumerate([0,.047,.099]):
            p = (j-1)*.19
            knock(b,t,f*[1.5,2.0,2.02][j],.018,.43,p)
            bubble(b,t+.005,f*[1.26,1.62,1.96][j],.85,p,1.24)
        voice(b,.096,'s',n,.24,.67 if i<4 else .89,.05,.36)
        knock(b,.104,f*2,.081,.4,-.04,'cup')
        fry(b,.035,.289+i*.017,.335,17+i*4)
        for j in range(3+i):
            bubble(b,R.uniform(.117,.244),R.uniform(770,2030),.181,R.uniform(-.36,.36),.52)
        if i>=2:
            voice(b,.15,'m',n+12,.19,.165+.013*i,.24)
        if i>=4:
            voice(b,.043,'s',n-12,.17,.279,-.24)
            knock(b,.117,f,.115,.21,.17,'cup')
            knock(b,.181,2*f,.055,.23,.27,'cup')
        if i==5:
            fan(b,.168,[78,81,86],.041,.39,.21)
            puff(b,.128,.382,2100,7800,.082,-.26,.07,.18)
        yield 'match'+str(i+1),b,[-20.9,-20.4,-19.8,-19,-18,-16.4][i]


def specials():
    b = track(.6)
    knock(b,0,435,.036,.62)
    glide(b,.021,.25,316,1175,.27,-.18,.016,.45,.18)
    fan(b,.009,[62,69,76,83],.062,.5,.22,'m')
    for j,n in enumerate([74,81,88,95]):
        knock(b,.016+.062*j,hz(n),.087,.26,.23*(-1)**j,'cup')
    puff(b,0,.428,1800,7600,.077,-.14,.185,.37)
    yield 'special',b,-19

    b = track(.5)
    knock(b,0,377,.041,.89,-.39)
    glide(b,0,.22,480,1390,.28,-.28,.003,.37,.42)
    for j in range(8):
        p = -.65+.18*j
        t = .036+j*.028
        puff(b,t,.102,1050+j*187,7600,.127,p,.023,.061)
        knock(b,t,1180-87*j,.012,.39,p)
    puff(b,.018,.29,330,2200,.291,.03,.089,.193)
    glide(b,.072,.262,2300,465,.34,.33,.044,.54,.23)
    knock(b,.249,279,.044,.68,.48)
    knock(b,.256,816,.049,.36,.42,'cup')
    yield 'skewer',b,-17.7

    b = track(.8)
    glide(b,0,.449,213,70,.72,0,.002,.37,.45)
    puff(b,0,.54,104,748,.39,0,.033,.22)
    for j in range(5):
        puff(b,.043*j,.402,435+j*215,1260+j*880,.119,(-1)**j*.41,.092,.18)
    fry(b,.062,.706,.37,83)
    for _ in range(12):
        t = R.uniform(.145,.68)
        knock(b,t,R.uniform(370,1400),.009,.24*(1-t),R.uniform(-.56,.56))
    yield 'ember',b,-16.1

    b = track(1.2)
    knock(b,0,185,.197,.65,0,'pot')
    glide(b,0,.4,211,95,.66,0,.003,.4,.38)
    for j in range(22):
        t = .051+.46*(j/22)**.66
        bubble(b,t,320+R.uniform(0,64*j+80),.57, .51*np.sin(j*1.41))
    puff(b,.034,.613,320,4200,.28,-.04,.42,.72)
    knock(b,.49,294,.15,.51,.11,'pot')
    glide(b,.48,.48,260,105,1,0,.003,.35,.47)
    fan(b,.49,[50,57,62,66,71,76,81],.038,.56,.49,'s')
    fan(b,.55,[74,78,81,86],.057,.31,.35)
    fry(b,.49,.665,.3,52)
    yield 'pot',b,-15.2

    for i in range(2):
        b = track(.4)
        puff(b,0,.109,2400,11400,.34,0,.001,.025)
        knock(b,0,[1180,1370][i],.037,.56,0,'ice')
        for j in range(13):
            t = .014+.239*R.random()**1.77
            p = R.uniform(-.51,.51)
            knock(b,t,R.uniform(1760,4700),R.uniform(.013,.043),.36*(1-t*3),p,'ice')
            puff(b,t,.024,3100,9700,.19*(1-t*3),p,.0005,.005)
        bubble(b,.112,661+120*i,.44,-.12,1.26)
        bubble(b,.221,956+120*i,.29,.18)
        yield 'ice'+str(i+1),b,-19.5
    for i in range(2):
        b = track(.35)
        knock(b,0,261-32*i,.044,.74)
        glide(b,.003,.167,209,98,.82)
        for j in range(9):
            t = .181*(j/9)**1.54 * R.uniform(.86,1.12)
            p = R.uniform(-.43,.43)
            knock(b,t,R.uniform(340,890),.014,.51,p)
            puff(b,t,.074,700,4800,.36,p,.00066,.013)
        for j in range(3):
            knock(b,.18+.042*j,R.uniform(300,570),.017,.27-.066*j,.29*(-1)**j)
        yield 'crate'+str(i+1),b,-18.4

    b = track(.8)
    for j in range(3):
        t = j*.209
        p = (j-1)*.42
        puff(b,t,.237,680,4860,.22,p,.049,.147)
        for k in range(6):
            knock(b,t+.023*k,R.uniform(340,760),.015,.32,p-.057*k*(-1)**j)
        glide(b,t,.203,712-134*j,334+181*j,.24,-p,.021,.42)
    knock(b,.63,318,.028,.64)
    knock(b,.649,538,.025,.52,-.14)
    yield 'shuffle',b,-19


def rewards():
    b = track(.7)
    knock(b,0,632,.024,.51,-.16)
    fan(b,0,[66,69,71],.107,.61,.31,'s')
    knock(b,.217,hz(83),.123,.27,.14,'cup')
    voice(b,.224,'p',62,.26,.34,-.14)
    knock(b,.245,741,.041,.29,-.23,'cup')
    yield 'goal',b,-18.7
    b = track(1.2)
    puff(b,0,.214,380,2500,.161,-.23,.032,.187)
    knock(b,0,352,.037,.59,-.13)
    knock(b,.142,292,.064,.83,.12)
    knock(b,.15,883,.096,.38,.14,'cup')
    fan(b,.161,[50,57,61,66],.022,.42,.59,'p')
    for t,n,d in [(.172,66,.18),(.36,69,.121),(.499,71,.24),(.766,69,.24)]:
        voice(b,t,'r',n,d,.39,.07,.62)
    fan(b,.72,[74,78,81],.039,.29,.257)
    fry(b,.023,.534,.139,17)
    knock(b,.177,746,.086,.23,-.29,'cup')
    voice(b,.505,'s',83,.221,.186,.27)
    yield 'serve',b,-16.3
    for i,n in enumerate([74,78,81]):
        b = track(.9 if i==2 else .7)
        knock(b,0,hz(n)/2,.047,.51)
        voice(b,0,'m',n,.59,.77,.02)
        knock(b,.009,hz(n)*2,.114,.434,-.17,'cup')
        knock(b,.038,hz(n)*1.5,.093,.197,.19,'cup')
        puff(b,.007,.318,4100,9400,.067,.14,.033,.141)
        for j in range(5+2*i):
            knock(b,.058+j*.038,hz(n)*[3,4,6,4][j%4],.042,.141,
                  .4*np.sin(2*j),'cup')
        if i==2:
            fan(b,.158,[74,78,81,86],.053,.23,.42)
        yield 'star'+str(i+1),b,-18.7+i*.96

    b = track(2.8)
    # Curtain call. Compress the pickup and answer the hook with a tonic sixth.
    for t,n,d in [(0,66,.31),(.35,69,.13),(.51,71,.32),(.85,69,.146),
                  (1.03,76,.252),(1.34,73,.213),(1.65,74,.66)]:
        voice(b,t,'s',n,d,.65,.16,.39)
        voice(b,t+.007,'r',n-12,d,.328,-.09,.36)
    for t,notes in [(0,[43,54,59,62]),(.84,[45,55,61,66]),(1.64,[38,54,57,59,64])]:
        voice(b,t,'b',notes[0],.61,.53,0)
        fan(b,t+.005,notes[1:],.016,.29,.55,'p')
        knock(b,t,473,.023,.21,-.24)
    puff(b,1.31,.96,1900,8100,.068,-.22,.31,.67)
    fan(b,1.673,[74,78,81,83,86],.084,.29,.493)
    yield 'win',b,-15.4
    b = track(1.9)
    fan(b,0,[52,55,59,62],.021,.26,.58,'p')
    fan(b,.794,[50,54,57,64],.027,.27,.73,'p')
    for t,n,d in [(0,67,.24),(.283,66,.169),(.491,64,.29),(.819,61,.32),(1.21,62,.36)]:
        voice(b,t,'r',n,d,.34,.08,-.31)
        voice(b,t,'s',n-12,d,.23,-.24)
    knock(b,0,370,.041,.32)
    voice(b,1.391,'m',69,.291,.29,-.23)
    for t,n in [(0,79),(.49,76),(1.21,74)]:
        knock(b,t,hz(n),.084,.254,-.14,'cup')
    yield 'lose',b,-17.3


def k_power(x):
    # BS.1770 weighting for 44.1 kHz. No gating needed for these one-shots.
    n = 1 << (len(x)+4095).bit_length()
    z = np.exp(-1j*TAU*np.fft.rfftfreq(n))
    h = (1.53084123005-2.65097999515*z+1.16907907992*z*z)/(1-1.66365511326*z+.71259542807*z*z)
    h *= (1-z)**2/(1-1.98916967363*z+.98919903579*z*z)
    return np.sum(np.fft.irfft(np.fft.rfft(x,n,axis=0)*h[:,None],n,axis=0)[:len(x)]**2,axis=1)


def master(x, target=None):
    if target is None:
        # Fixed album gain for the scored loop, calibrated using FFmpeg EBU R128.
        x *= .671
    else:
        room(x,.34 if len(x)<.4*SR else .67,.33)
        length = len(x)/SR
        x *= env(timebase(length),.0003,min(.062,length*.163))[:,None]
        energy = k_power(x)
        w = min(len(x),round(.12*SR))
        acc = np.cumsum(np.r_[0.,energy])
        loud = np.max(acc[w:]-acc[:-w])/w
        x *= 10**((target+.691)/20) / math.sqrt(loud)
    # Soft shoulder only on larger peaks.
    excess = np.maximum(abs(x)-.43,0)
    return x + np.sign(x)*(.34*np.tanh(excess/.34)-excess)


def write(folder, name, x):
    with wave.open(str(folder/(name+'.wav')), 'wb') as out:
        out.setparams((2,2,SR,0,'NONE','not compressed'))
        # TPDF dither at the last conversion.
        raw = np.rint(x*32768 + R.random(x.shape) - R.random(x.shape)).astype('<i2')
        out.writeframes(raw.tobytes())


def main(folder):
    R.bit_generator.state = np.random.default_rng(SEED).bit_generator.state
    folder.mkdir(parents=True,exist_ok=True)
    write(folder,'night',master(night()))
    meta = {'night':dict(bpm=BPM, beats_per_bar=METER, bars=BARS, seconds=LENGTH)}
    (folder/'music.json').write_text(json.dumps(meta,indent=2)+'\n',encoding='utf8')
    # Each family has its own independent deterministic random stream.
    for index,group in enumerate([controls,matches,specials,rewards]):
        R.bit_generator.state = np.random.default_rng(4400+index).bit_generator.state
        for name,b,target in group():
            write(folder,name,master(b,target))


if __name__ == '__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
