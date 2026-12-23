#!/opt/homebrew/bin/python3
"""Render the Klondike score and effects. Usage: python3 make.py [out]"""
from pathlib import Path
import json
import sys
import wave
import numpy as np

SR = 44100
BPM, METER, BARS = 70, 4, 32
BEAT = 60 / BPM
LOOP = BARS * METER * BEAT
SEED = 712094
TAU = 2 * np.pi
rng = np.random.default_rng(SEED)


def frames(s):
    return round(s * SR)


def time(s):
    return np.arange(frames(s)) / SR


def stereo(s):
    return np.zeros((frames(s), 2))


def smooth(x):
    a = np.clip(x, 0, 1)
    return a * a * (3 - 2 * a)


def rms(x):
    return np.sqrt(np.mean(x*x) + 1e-24)


def db(x):
    return 20 * np.log10(np.maximum(x, 1e-12))


def gain(d):
    return 10 ** (d / 20)


def mix(buf, x, when, level=1., pan=0., wrap=False):
    i = frames(when)
    if x.ndim == 1:
        x = x[:, None] * np.sqrt([1-pan, 1+pan])
    if wrap:
        i %= len(buf)
        k = min(len(x), len(buf)-i)
        buf[i:i+k] += x[:k] * level
        if k < len(x):
            buf[:len(x)-k] += x[k:] * level
    elif i < len(buf):
        k = min(len(x), len(buf)-i)
        buf[i:i+k] += x[:k] * level


def room(x, tail, early, late, loop=False):
    # A direct path, finite wall reflections and a diffuse, darkening decay.
    # Circular convolution in the score carries even the room over the bar line.
    n = len(x) if loop else 1 << (len(x)+frames(tail)).bit_length()
    mono = np.fft.rfft(x.mean(axis=1), n)
    t = time(tail)
    for ch in range(2):
        ir = t * 0
        for ms, a in [(4,.58), (9,-.51), (14,.41), (22,.36), (31,-.29), (43,.22)]:
            k = frames(ms * rng.uniform(.81,1.18) * .001)
            ir[k:k+3] += np.array([.24,.52,.24]) * a * early
        diffuse = rng.normal(size=len(t))
        diffuse = np.convolve(diffuse, np.hanning(17), 'same')
        diffuse *= smooth((t-.013)/.032)*np.exp(-6.5*t/tail)*smooth((tail-t)*20)
        ir += late * diffuse / np.linalg.norm(diffuse)
        x[:,ch] += np.fft.irfft(mono * np.fft.rfft(ir, n), n)[:len(x)]
    return x


def texture(n, bands, scratch=0):
    # Bumps on adjacent surfaces have uneven spacing, height and density.
    excitation = rng.normal(size=n)
    if scratch:
        excitation *= 1 + scratch * (rng.random(n) < .046) * rng.exponential(4,n)
        # A grain of felt yields under pressure. Keep the irregular spacing
        # but avoid individual fibres producing a needle-like peak.
        excitation = 4.8*np.tanh(excitation/4.8)
    f = np.fft.rfftfreq(n, 1/SR)
    shape = np.zeros_like(f)
    for centre, width, amount in bands:
        shape += amount * np.exp(-.5*((f-centre)/width)**2)
    shape *= f**2/(f**2+170**2)
    y = np.fft.irfft(np.fft.rfft(excitation) * shape, n)
    return y / rms(y)


def rub(dur, height=1., peak=.4, grain=.55, sweep=.45):
    t = time(dur)
    u = t/dur
    # Vary the pressure and the speed independently over a single stroke.
    pressure = np.interp(u, np.linspace(0,1,int(10+dur*160)),
                         rng.uniform(.52,1.28,int(10+dur*160)))
    env = smooth(u/peak)**.52 * smooth((1-u)/(1-peak))**.72
    low = texture(len(t), [(670*height,305,1),(1450*height,530,.52),
                           (2770*height,950,.27)], grain)
    hi = texture(len(t), [(1920*height,550,.9),(3650*height,940,.69),
                          (6100*height,1510,.32),(8500,2050,.09)], grain)
    colour = .43 + sweep*(u-.45)
    return pressure * env * (low*(1-colour) + hi*colour)


def flex(pitch=1., hard=.6, bend=-.25, damp=1.):
    # Several short, inharmonic bending modes. The sheet loses free area
    # as it lands. A second, much quicker collapse gives the papery crack.
    t = time(.085*damp)
    y = t*0
    for f, amp, decay in [(310,.44,12),(540,.50,8),(865,.35,6.5),
                          (1390,.32,5.4),(2050,.22,3.7),(3180,.16,2.6)]:
        for _ in range(3):
            freq = pitch * f * rng.uniform(.86,1.15)
            ph = freq*(t + bend*(t+.006*np.expm1(-t/.006)))
            y += amp * rng.uniform(.68,1.16) * np.sin(TAU*ph+rng.uniform(-1.9,1.9)) * np.exp(
                -t / (decay * .001 * damp * rng.uniform(.72,1.3)))
    air = texture(len(t), [(1150,590,.68),(2450,950,1),(4600,1350,.68),
                           (7500,2250,.27)], .31)
    y += hard * air * (1.35*np.exp(-t/.003)+.38*np.exp(-t/.010))
    y *= smooth(t/.00065)*smooth((t[-1]-t)/.009)
    return y / rms(y[:frames(.012)])


def knock(pitch, length=.065, skin=.22):
    t = time(length)
    y = t*0
    for mode, vol, ring in [(1,1,4.5),(1.52,.47,6),(2.68,.41,8),(4.17,.31,10)]:
        y += vol*np.sin(TAU*mode*pitch*(t-.16*t*t/length))*np.exp(-ring*t/length)
    y += skin * texture(len(t), [(830,450,1),(2150,1050,.6)])*np.exp(-150*t)
    return y * smooth(t/.0013) * smooth((t[-1]-t)/.012)


def presence(x, amount):
    # A short, linear-phase difference of two smoothing filters. Emphasize
    # the contact near 2-3 kHz where it can be heard over the lower strings.
    def low(n):
        w = np.hanning(n)
        return np.convolve(x,w/w.sum(),'same')
    return x + amount*(low(13)-low(43))


def land(x, start, p, pan, v=1., edge=.012, cloth=.6):
    # First corner, broad face, then a very small rebound and cloth creep.
    mix(x,flex(1.22*p,.85,-.29,.63),start,.44*v,pan-.02)
    mix(x,rub(.065,p*.83,.21,.22,-.38),start,.33*v,pan)
    mix(x,flex(.95*p,.74-.35*cloth,-.28),start+edge,.86*v,pan)
    mix(x,knock(215*p,.095),start+edge+.001,v*(.46+.63*cloth),pan)
    mix(x,flex(.78*p,.35,-.18,.62),start+edge*2.13,.18*v,pan+.02)


def paper():
    x = stereo(.10)
    mix(x, knock(607,.067,.21),0)
    mix(x, flex(1.15,.31,-.22,.43),.004,.14)
    yield 'tap', x, -24
    for i, (p, pos) in enumerate([(1.,.047),(.92,.054),(1.11,.041)],1):
        x = stereo(.12)
        mix(x, knock(285*p,.054),0,.26)
        mix(x, rub(.088,p*.87,.38,.26,.51),0,.83,-.054)
        mix(x, flex(1.01*p,.38,.43,.65),pos,.19,.08)
        mix(x, rub(.055,1.1*p,.14,.35,-.19),pos,.19,.12)
        yield 'lift'+str(i),x,-27
    for i,(p, edge, cloth) in enumerate([(1.,.011,.75),(.92,.014,.94),
                                       (1.08,.008,.31),(.98,.016,.4)],1):
        x = stereo(.16)
        land(x,0,p,rng.uniform(-.085,.085),1,edge,cloth)
        yield 'place'+str(i),x,-23.4
    for i,(p, release, end) in enumerate([(1.,.038,.131),(.94,.032,.126),
                                         (1.06,.043,.139)],1):
        x = stereo(.20)
        mix(x, rub(.074,p,.32),0,.39,-.15)
        mix(x, flex(.94*p,.64,.54,.92),.002,.47,-.16)
        mix(x, flex(1.46*p,.81,-.44,.82),release,.88,-.08)
        mix(x, rub(.092,p*1.19,.42,.14,-.55),release-.01,.27,.04)
        land(x,end,p,.18,.76,.008,.61)
        yield 'flip'+str(i),x,-22.1
    for i,(p, stop) in enumerate([(.95,.094),(1.05,.098),(.99,.089)],1):
        x = stereo(.18)
        mix(x, flex(.84*p,.34,.16,.61),0,.48,.15)
        mix(x, rub(stop,p,.56,.59,.48),0,.65,.11)
        mix(x, rub(.055,p*1.12,.48,.48,-.17),stop-.045,.44,-.05)
        mix(x, flex(1.21*p,.79,-.4),stop,1.03,-.14)
        mix(x, knock(324*p),stop+.007,.79,-.14)
        yield 'draw'+str(i),x,-22.8
    x = stereo(.6)
    mix(x, rub(.285,.79,.42,.82),0,.62,.12)
    for j in range(12):
        u = j/11
        mix(x,flex(.89+.35*u,.66,-.4,.7),.272*u**.83,
            rng.uniform(.13,.42),.21-.38*u)
    mix(x, rub(.158,.94,.42,.32,-.64),.24,.43,-.1)
    for j in range(4):
        land(x,.389+.014*j,.97-j*.067,.03,.58,.006,.4)
    mix(x,knock(161,.134),.439,1.66)
    yield 'recycle',x,-19.6
    x = stereo(.20)
    # A covered double knock, sinking away from the player.
    mix(x,presence(knock(425,.092,.26),1.65),0)
    mix(x,presence(knock(310,.110,.24),2.65),.079,.94)
    mix(x,rub(.132,.64,.48,.21,-.4),.004,.14)
    yield 'nope',x,-24.4
    x = stereo(.25)
    mix(x,flex(.84,.35,-.21,.63),0,.32,.21)
    mix(x,rub(.213,.76,.72,.47,-.59),0,.7,.09)
    mix(x,rub(.114,.92,.77,.53,-.43),.071,.32,-.12)
    land(x,.174,.82,-.22,.55,.008)
    yield 'undo',x,-23.2
    x = stereo(1.5)
    for j in range(28):
        at = j*.0514 + (rng.uniform(-.002,.002) if j else 0)
        p = rng.uniform(.85,1.14)
        pan = .32*((j%7)/3-1)
        v = rng.uniform(.78,1.04) * (1.2 if j%7==0 else 1.)
        mix(x, rub(.041,p,.26,.58),at,.56*v,pan*.61)
        land(x,at+.016,p,pan,v,rng.uniform(.005,.011),.55)
    yield 'deal',x,-17.1


# Strings. The two vibrating directions of a plucked string transfer energy
# to the bridge at different rates. Piano unisons drift apart on the decay.
def string(kind, note, hold, touch=.8):
    key = kind == 'felt'
    bass = kind == 'bass'
    f0 = 440*2**((note-69+rng.normal(0,.013))/12)
    release = .32 if bass else (.70 if key else .38)
    t = time(hold+release)
    pitch = rng.uniform(.001,.003) if key else rng.uniform(.003,.009)
    travel = t - pitch*.054*np.exp(-t/.054)
    if not key:
        travel += (.000025 if bass else .000014)*np.sin(29*t+rng.random()*TAU)*smooth(t/.32)
    pos = rng.uniform(.111,.139) if key else rng.uniform(.172,.241)
    stiff = (.00014 if key else .000048)*(f0/280)**.42
    decay = (1.25 if key else .82)*(260/f0)**.31
    if bass:
        decay = .78
    spread = rng.uniform(.00068,.00153) if key else rng.uniform(.0009,.0027)
    y = t*0
    power = 0
    for h in range(1,19 if bass else 15):
        freq = f0*h*np.sqrt(1+stiff*(h*h-1))
        if freq>7900:
            break
        if key:
            # Softer hammers stay in contact with the string longer.
            a = np.sin(np.pi*pos*h)*np.exp(-freq/(1190+1550*touch)) / h**1.13
            a *= (1,.94,.83,.93)[(h-1)%4]
        else:
            a = np.sin(np.pi*pos*h)*np.exp(-freq/(1610+1440*touch)) / h**1.29
            if bass and h == 1:
                a *= .65
        # Broad bridge and body resonances, with a weakly coupled second string.
        a *= (.84 + .33*np.exp(-((freq-197)/55)**2) +
              .18*np.exp(-((freq-405)/95)**2) + .61*np.exp(-((freq-1100)/440)**2)
              + .34*np.exp(-((freq-2130)/610)**2))
        a *= rng.uniform(.91,1.09)
        phase = rng.uniform(-.48,.48) + (0 if key else np.pi/2)
        rate = (1 + (.28 if key else .47)*(h-1)**.81 + (freq/3600)**2)/decay
        omega = TAU*freq
        main = np.sin(omega*travel + phase)
        if h <= 6 and not bass:
            other = np.sin(omega*(1+spread)*travel + phase + rng.uniform(-.7,.7))
            main = .68*main*np.exp(-.56*rate*t) + .32*other
            rate *= .69
        y += a*main*np.exp(-rate*t)
        power += a*a
    attack = .008 if key else (.012 if bass else .0038)
    y *= smooth(t/attack) / np.sqrt(power)
    # The soft thunk is heard through the case rather than the string.
    width = .094 if key else .063
    q = time(width)
    hiss = texture(len(q), [(380,190,.94),(1100,650,.33 if key else .6),
                            (2750,1140,.08 if key else .32)], .18)
    thump = knock(rng.uniform(134,219),width,.12)
    y[:len(q)] += (.095 if key else .079)*(
        thump + hiss*smooth(q/.002)*np.exp(-q/(.019 if key else .009)))
    y *= np.exp(-np.maximum(t-hold,0)*5.2/release)*smooth((t[-1]-t)/.049)
    return y * touch * (min(1.25,(320/f0)**.23) if not bass else 1)


def rewards():
    x = stereo(.45)
    land(x,0,1.08,-.03,.64,.009)
    mix(x,string('nylon',62,.19,.84),.018,.70,.055)
    mix(x,string('nylon',74,.135,.53),.021,.41,-.045)
    yield 'home',x,-20.9
    x = stereo(.5)
    mix(x,knock(410,.083),0,.62)
    mix(x,string('felt',69,.169,.84),.005,.8,-.09)
    mix(x,presence(string('nylon',74,.24,.78),.88),.141,.91,.11)
    yield 'hint',x,-21.1
    x = stereo(3.5)
    land(x,0,1.,0,.43)
    # An upbeat and the same four notes as the first two bars, in miniature.
    for s, n, v in [(0,50,.54),(.042,57,.46),(.09,62,.41),(.155,66,.91),
                    (.486,69,.94),(1.02,64,.77),(1.41,62,.84),
                    (1.45,54,.35),(1.53,59,.36),(1.63,57,.39)]:
        mix(x,string('felt',n,1.43 if s<1 else 1.21,v),s,v*.84+.26,(n-59)*.012)
    for j,n in enumerate([38,45,54,57,62,64,69,74]):
        mix(x,string('nylon',n,1.34,.62-.036*j),1.37+.067*j,.87,.18-j*.047)
    yield 'win',x,-14.1


# Each row gives the bass, four fretted pitches from low to high, and
# the lead line as (eighth-note offset, MIDI note, length in eighths).
# The open A and E strings tie together the moving inner parts.
SCORE = [
# D6/9         A/C#           Bm7            F#m7/A
(38,(54,57,59,64),[(1,66,2.6),(4,69,3.6)]),
(37,(52,57,59,64),[(0,64,2.7),(3,62,2.3),(6,61,1.6)]),
(35,(50,54,57,62),[(0,59,4.4),(5,62,1.5),(7,66,2.7)]),
(33,(52,54,57,61),[(3,64,3.6)]),
# Gmaj9, D/F#, Em9, A7sus
(43,(50,54,57,59),[(1,62,2.5),(4,66,2.5),(7,64,1.6)]),
(42,(50,57,62,64),[(1,62,2.6),(4,57,3.4)]),
(40,(50,55,59,66),[(0,59,2.8),(3,62,2.3),(6,57,1.8)]),
(33,(52,55,57,62),[(0,61,3.7),(6,57,1.6)]),
# Second statement. A little more light, then a seventh leading to G.
(38,(54,57,61,64),[(1,66,2.4),(4,69,2.2),(7,73,1.8)]),
(37,(52,54,57,61),[(1,71,1.6),(3,69,3.6)]),
(35,(50,54,57,61),[(0,66,2.7),(3,64,1.6),(5,62,2.9)]),
(38,(54,57,60,64),[(1,64,2.6),(4,60,3.4)]),
(43,(50,54,57,59),[(0,59,2.9),(3,62,1.6),(5,69,2.9)]),
(42,(50,57,62,64),[(0,66,3.1),(4,64,2.8)]),
(40,(50,55,59,64),[(0,62,2.8),(3,59,1.5),(5,61,2.7)]),
(38,(50,54,57,59),[(0,62,5.8)]),
# The guitar takes the tune. The piano moves to widely spaced voicings.
(43,(50,54,59,62),[(0,59,1.7),(2,62,2.5),(5,66,2.1),(7,69,2.7)]),
(42,(49,52,57,61),[(3,68,1.4),(5,64,2.6)]),
(40,(50,55,59,64),[(0,66,2.6),(3,64,1.4),(5,62,2.5)]),
(33,(49,55,59,64),[(0,61,3.4),(5,57,1.6),(7,61,1.8)]),
(38,(54,57,61,64),[(1,62,2.6),(4,69,3.8)]),
(36,(52,55,59,64),[(1,67,2.6),(4,64,2.3),(7,62,1.6)]),
(35,(50,55,59,62),[(1,59,3),(5,57,1.7)]),
(33,(52,55,57,62),[(0,55,2.5),(3,57,3.2)]),
# Return. Let the last two bars breathe into the first one.
(38,(54,57,59,64),[(1,66,2.7),(4,69,3.4)]),
(37,(52,57,59,64),[(0,64,2.6),(3,62,2.4),(6,61,1.6)]),
(35,(50,54,57,62),[(0,59,2.8),(3,62,1.7),(5,66,2.5),(7,69,2.3)]),
(33,(52,54,57,61),[(2,64,3.5),(6,61,1.6)]),
(43,(50,54,57,59),[(0,62,2.7),(3,66,1.6),(5,64,2.6)]),
(42,(50,57,62,64),[(0,62,3.2),(4,57,2.9)]),
(40,(50,55,59,64),[(1,59,2.6),(4,57,2.7)]),
(33,(52,55,57,62),[(0,62,4.8)]),
]

PICK = (
    ((0,0),(2,2),(3,1),(5,3),(7,1)),
    ((0,0),(1,1),(3,3),(4,2),(6,1)),
    ((0,0),(2,1),(2,3),(5,2),(6,1)),
    ((0,1),(2,0),(4,2),(5,3),(7,1)),
    ((0,0),(1,2),(3,1),(6,3)),
    ((0,0),(2,2),(4,1),(4,3),(7,2)),
)
# Small answering figures in the space left by the right hand.
FILLS = {3:[(0,57),(2,61),(6,59)],7:[(3,52),(4,55)],
         9:[(4,57),(6,61),(7,64)], 11:[(6,57),(7,54)],
         15:[(3,57),(5,64),(6,62)],17:[(0,73),(2,69)],
         19:[(3,64),(5,67)],21:[(0,71),(3,67)],
         23:[(4,61),(6,64),(7,69)],27:[(3,57),(5,54)],
         30:[(6,55)],31:[(4,61),(6,57)]}


def evening():
    x = stereo(LOOP)

    def play(kind, off, note, length, v, side):
        # Rubato is a periodic displacement of the grid. The downbeat
        # after bar 32 is still exactly 128 beats from the beginning.
        e = 8*bar + off
        pos = e*BEAT/2 + .038*np.sin(TAU*e/32) + .013*np.sin(TAU*e/16)
        pos += .028*(off%2 == 1) + rng.normal(0,.008)
        tone = string(kind,note,length*BEAT/2,v*rng.uniform(.94,1.06))
        mix(x,tone,pos,1.,side+rng.uniform(-.03,.03),True)

    for bar,(root,chord,line) in enumerate(SCORE):
        bridge = 16 <= bar < 24
        dyn = [1.,.95,1.04,.89,.99,.97,.94,.88,
               1.04,1.01,1.02,1.01,1.06,.99,.93,.87,
               .97,.96,1.,.98,1.04,.99,.96,.89,
               1.04,.99,1.06,1.,.98,.94,.91,.86][bar]
        # A second, lighter bass stroke, sometimes a walk into the next bar.
        second = {0:45,2:42,4:50,6:47,8:45,10:42,11:45,12:50,14:33,
                  16:50,18:47,19:45,20:45,22:43,24:45,26:42,28:50,30:35}
        play('bass',0,root,3.8 if bar in second else 6.6,.50*dyn,0)
        if bar in second:
            play('bass',4 if bar!=30 else 5,second[bar],2.8,.38*dyn,0)
        if bridge:
            for j,n in enumerate(chord):
                play('felt',.04*j,n,4.8,.29*dyn,.10+.044*j)
            for j in (1,3):
                play('felt',5+.045*j,chord[j],2.45,.21*dyn,.14)
        else:
            pattern = PICK[[0,1,2,4,3,0,5,4,2,3,0,5,1,4,2,5,
                            0,0,0,0,0,0,0,0,0,3,2,1,0,5,4,2][bar]]
            for off,j in pattern:
                note = chord[j]
                if bar in (7,31) and off>=4 and j==3:
                    note = 61
                if bar==14 and off>=4:
                    note = (49,55,57,64)[j]
                play('nylon',off+.033*j*(off in (2,4)),note,min(3.7,8.5-off),
                     (.39 if off==0 else .31 if off%2==0 else .246)*dyn,-.24)
            if bar%2==0 or bar in (3,11,15,31):
                # When the tune lands on beat one, let the thumb have that
                # beat alone underneath it. The piano answers on the offbeat.
                delayed = line[0][0]==0
                for j in (0,2):
                    play('felt',(1 if delayed else 0)+.042*j,chord[j],
                         5.3,.184*dyn,.11)
        for off,note,d in line:
            play('nylon' if bridge else 'felt',off,note,d+.17,
                 dyn*(.69 if d>2.4 else .54) * (.95 if bridge else 1),
                 -.12 if bridge else .105+.009*(note-63))
        for off,note in FILLS.get(bar,[]):
            play('felt' if bridge else 'nylon',off,note,2.25,.339*dyn,
                 .24 if bridge else -.28)
    return room(x,1.65,.178,.124,True)


def weight(x):
    # BS.1770 K weighting at 44.1 kHz. A short zero extension isolates
    # the two ends on one-shot sounds.
    n = len(x) if len(x)>SR*8 else 1 << (len(x)+4096).bit_length()
    z = np.exp((-2j*np.pi/n)*np.arange(n//2+1))
    h = (1.53084123-2.65097999*z+1.16907908*z*z)/(1-1.66365511*z+.71259543*z*z)
    h *= (1-z)**2/(1-1.98916967*z+.98919904*z*z)
    return np.stack([np.fft.irfft(np.fft.rfft(c,n)*h,n)[:len(x)] for c in x.T],1)


def level(x, music=False):
    # Compare the most audible 100 ms of each gesture, including short taps.
    k = weight(x)
    energy = (k*k).sum(axis=1)
    if music:
        mean = energy.mean()
    else:
        cs = np.cumsum(np.r_[0.,energy])
        mean = (cs[4410:]-cs[:-4410]).max()/4410
    return -.691 + db(np.sqrt(mean))


def write(folder,name,x,target):
    music = name=='evening'
    if not music:
        big = name in ('home','hint','win')
        room(x,.72 if big else .11,.16 if big else .115,.12 if big else .068)
        fade = {'win':.56,'hint':.095,'home':.09}.get(name,.012)
        x[-frames(fade):] *= smooth(1-time(fade)/fade)[:,None]
        x[:12] *= smooth(np.arange(12)/11)[:,None]
    x *= gain(target-level(x,music))
    # Round only the tallest corners of a transient. Preserve the harmonic
    # content of quiet decays and the full dynamics of the melody.
    ceiling = .76 if music or name in ('deal','win') else .49
    knee = ceiling*.50
    linear = np.clip(x,-knee,knee)
    x = linear + knee*np.tanh((x-linear)/knee)
    data = np.rint(x*32767).astype('<i2')
    with wave.open(str(folder/(name+'.wav')), 'wb') as file:
        file.setparams((2,2,SR,0,'NONE','not compressed'))
        file.writeframes(data.tobytes())


def main(folder):
    global rng
    folder.mkdir(exist_ok=True,parents=True)
    rng = np.random.default_rng(SEED)
    for event in paper():
        write(folder,*event)
    rng = np.random.default_rng(SEED+1)
    for event in rewards():
        write(folder,*event)
    rng = np.random.default_rng(SEED+2)
    write(folder,'evening',evening(),-18)
    info = dict(bpm=BPM,beats_per_bar=METER,bars=BARS,seconds=LOOP)
    (folder/'music.json').write_text(json.dumps(dict(evening=info),indent=2)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
