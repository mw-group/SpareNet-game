#!/opt/homebrew/bin/python3
"""Rooftop Encore. All times in the charts are sixteenths, four per beat."""
from pathlib import Path
import json
import re
import subprocess
import sys
import wave

import numpy as np

SR = 44100
B = SR // 2
N = 160 * B
TAU = 2 * np.pi
FF = '/opt/homebrew/bin/ffmpeg'
rng = np.random.default_rng(928316)
sin, exp, rand = np.sin, np.exp, rng.uniform


def time(d):
    return np.arange(round(SR * d)) / SR


def hz(p):
    return 440.0 * 2**((p - 69) / 12)


def ramp(x):
    return np.clip(x, 0, 1)


def env(t, attack, hold, release):
    return ramp(t / attack) * (1 - ramp((t-hold) / release))**2


def band(y, low, high, slope=2):
    f = np.fft.rfftfreq(len(y), 1/SR)
    h = (1 + (low / np.maximum(.1, f))**(2*slope))**-.5
    h *= (1 + (f/high)**(2*slope))**-.5
    return np.fft.irfft(np.fft.rfft(y) * h, n=len(y))


def noise(t, lo, hi):
    z = band(rng.standard_normal(len(t)), lo, hi)
    return z / np.std(z)


def stereo(d):
    return np.zeros((round(SR*d), 2), dtype=float)


def add(dst, i, y, vol=1., pan=0.):
    n = min(len(y), len(dst)-i)
    if n <= 0:
        return
    if y.ndim == 1:
        v = y[:n]*vol
        dst[i:i+n, 0] += v*np.sqrt(1-pan)
        dst[i:i+n, 1] += v*np.sqrt(1+pan)
    else:
        dst[i:i+n] += y[:n]*vol


def place(dst, sec, y, vol=1., pan=0.):
    add(dst, round(SR*sec), y, vol, pan)


def room(src, length, lo=380, hi=7600, pre=.022):
    # Dense, decorrelated late reflections. Shorter decay in the treble.
    out = np.zeros_like(src)
    t = time(length)
    n = 1 << (len(src) + len(t) - 1).bit_length()
    for c in range(2):
        ir = (noise(t, lo, min(3400, hi)) + .65*noise(t, 3300, hi)*exp(-6*t/length))
        ir *= exp(-6*t/length)*ramp(t/.012)
        ir /= np.linalg.norm(ir)
        for pos, level in zip([.002, .016, .033, .051], [.32,-.21,.22,.16]):
            ir[round(SR*(pos+rand(0,.004)))] += level
        x = src[:, c]*.8 + src[:,1-c]*.2
        delay = round(pre*SR)
        conv = np.fft.irfft(np.fft.rfft(x, n)*np.fft.rfft(ir, n), n)
        out[delay:, c] = conv[:len(src)-delay]
    return out


def save(path, x):
    pcm = np.rint(32767*x).astype('<i2')
    with wave.open(str(path), 'wb') as w:
        w.setparams((2, 2, SR, 0, 'NONE', ''))
        w.writeframes(pcm.tobytes())


# Percussion. A changing pitch envelope on the two heads, a small beater,
# splintered hand claps, and loosely tuned steel for the air above them.
def kick(soft=False):
    t = time(.40)
    phase = TAU*(48*t + 61*.033*(1-exp(-t/.033)) + 1.6*(1-exp(-t/.0035)))
    body = np.tanh(1.55*(sin(phase)+.14*sin(phase*2+.45)*exp(-t/.10)))
    body *= exp(-t*10.4)*env(t,.00048,.24,.15)
    edge = (.45*sin(3.09*phase) + .32*noise(t,1800,8200))*exp(-t/.005)
    return body + edge*ramp((t+1/SR)/.00025)*(.32 if soft else 1.09)


def hands(big):
    t = time(.39)
    p = TAU*((183 if big else 209)*t + .7*(1-exp(-150*t)))
    skin = (.53*sin(p)+.28*sin(1.78*p)+.17*sin(2.27*p))*exp(-23*t)
    palm = noise(t, 740, 2380)*.52 + noise(t, 2200, 11200)*.26
    slap = np.zeros_like(t)
    for start, level in [(0,1.05),(.008,.65),(.015,.52),(.024,.8)]:
        u = np.maximum(t-start, 0)
        slap += level*exp(-u/(.009 if start < .02 else .033))*ramp(u/.00027)
    wire = (.32*noise(t, 3800, 9900)+.16*noise(t, 600, 8200))*exp(-t*(16 if big else 28))
    return (skin + palm*slap*(1 if big else .65) + wire)*env(t,.00018,.28,.10)


def metal(d, decay, soft=False):
    t = time(d)
    z = sum(sin(TAU*t*f*rand(.98,1.02)+rand(0,6)) for f in
            (3462,5203,6887,7121,8532,9625,10415,13217))
    s = noise(t, 5300, 13900)+.17*z
    return s*exp(-t/decay)*env(t,.007 if soft else .00035,d*.69,d*.30)


def drum(p, d):
    t = time(d)
    a = TAU*(hz(p)*t + 1.12*(1-exp(-65*t)))
    return (sin(a)+.25*sin(1.59*a)+.12*noise(t,800,4000)*exp(-60*t))*exp(-4*t/d)*env(t,.0004,.74*d,.25*d)


def wood(p):
    t = time(.13)
    a = TAU*(hz(p)*t + .32*(1-exp(-t*420)))
    return (sin(a)+.7*sin(2.8*a)+.4*sin(4.17*a)+.51*noise(t,1600,7100))*exp(-65*t)*env(t,.00036,.09,.03)


# The electric bass has a round core, a short fret buzz and a moving
# pickup colour. The kick gets first use of the bottom octave.
def bass(p, d, slide=0, snap=1):
    t = time(d+.043)
    f = hz(p)
    a = TAU*(f*t + f*.00075*(1-exp(-95*t)))
    if slide:
        u = ramp((t-d+.067)/.067)
        a += TAU*(hz(p+slide)-f)*.0335*u*u
    y = .89*sin(a) + .45*sin(2*a-.31) + .293*sin(3*a-.48)
    bite = sum(sin(a*h+.13*h)*(1.06/h)*exp(-1.98*h*t) for h in range(4, min(26,int(12500/f))))
    # A small pick-up resonance around 350 Hz carries the bass on a phone.
    h = int(round(350/f))
    y += .124*sin(h*a+.17*h)*exp(-4.4*t)
    y += snap*(bite+.11*noise(t,480,3200)*exp(-145*t))
    return np.tanh(1.23*y)*env(t,.002,d,.042)*(.66+.34*exp(-5*t))


def keys(p, d, chank=False):
    t = time(d+(.058 if chank else .26))
    a = TAU*hz(p)*t
    if chank:
        # Palm-muted, slightly sharp at the pick, with a moving resonant peak.
        a += .42*(1-exp(-t/.012))
        center = 1390+1230*exp(-21*t)
        y = sum(sin(a*h+.15*h)*(.68/h**.78 + .24*exp(-((h*hz(p)-center)/530)**2))
                for h in range(1, min(16,int(11700/hz(p)))))
        y += noise(t,2300,7800)*.125*exp(-t*85)
        return y*exp(-6.1*t)*env(t,.0009,d,.057)
    y = sin(a + (.33+.83*exp(-t*11))*sin(2*a+.1)) + .33*sin(2*a+.16*sin(3*a))
    y += .22*sin(3.996*a+.26)*exp(-t*4)+.11*sin(7.01*a)*exp(-t*15)
    return y*exp(-t*1.6)*env(t,.005,d,.255)


def string(p, d, bright, detune):
    t = time(d+.47)
    f = hz(p)
    a = TAU*f*(t*detune + .00013*sin(TAU*t*rand(3.4,5.7)+rand(0,6)))
    y = sum(sin(h*a+rand(0,6))*(1/h**1.18)*exp(-h*f/(2100+bright*2600))
            for h in range(1, min(15,int(12800/f))))
    return y*env(t,.145,d,.46)*(.78+.22*sin(5*t+rand(0,6)))


def reed(p, d, bend, color):
    # A continuous scoop, pressure vibrato and a bright tongue that closes
    # into a softer sustained vowel. Phases follow the integral of pitch.
    t = time(d+.115)
    f = hz(p)
    rate = rand(5.15,5.65)
    semis = bend*exp(-t/.023) + .115*sin(TAU*rate*t)*ramp((t-.08)/.17)
    a = np.cumsum((TAU*f/SR)*2**(semis/12))
    a += .04*sin(1.996*a)
    openness = exp(-t*8.7)
    y = sin(a) + .41*sin(2*a-.31) + .23*sin(3*a-.67)
    for h in range(4, min(18, int(13600/f))):
        y += sin(h*a-.18*h)*(1.16/h)*(.40+openness)*color*exp(-h*f/9800)
    y += .19*sin(a*1.004+.42) + .15*sin(.997*a-.42)
    y += .056*noise(t,1450,6400)*exp(-t/.039)
    return y*env(t,.004,d,.112)*(.78+.22*openness)


def glass(p, d, hardness=1):
    t = time(d)
    a = TAU*hz(p)*t
    y = sin(a+.34*hardness*exp(-60*t)*sin(2*a))
    for h, level in [(2.004,.39),(3.01,.24),(4.095,.13),(5.42,.09),(7.04,.08)]:
        if hz(p)*h < 15500:
            y += hardness*level*sin(h*a)*exp(-(h-1)*3*t/d)
    return y*env(t,.0012,.66*d,.33*d)*exp(-3.7*t/d)


SECTIONS = [
    (0,4,'Roof access',2,'Find the pulse with your heels and flick a wrist on four.'),
    (4,8,'Night walk',3,'Travel sideways, loose shoulders over a low hip rock.'),
    (12,4,'Switches',4,'Lock one joint at a time, then wind both elbows up.'),
    (16,8,'Over the edge',5,'Open both arms on the high notes and turn through the clap.'),
    (24,4,'Suspended',1,'Stay on one foot and pass a ripple from fingers to spine.'),
    (28,4,'Windows rising',3,'Climb out of a crouch in steps, hang before the leap.'),
    (32,7,'All the roofs',5,'Jump wide, sweep the skyline and spin into the last downbeat.'),
    (39,1,'Afterimage',1,'Plant on one and hold the silhouette through the echo.'),
]
# Bass note and close upper voicing. The low chord inversion changes
# independently of the high line.
CH = {
    'f':(30,[52,57,61,68]),  # F#m9
    'e':(28,[52,56,61,66]),  # E6/9
    'd':(38,[54,57,61,64]),  # Dmaj9
    'c':(37,[52,56,59,64]),  # C#m7
    'a':(33,[52,56,61,71]),  # Amaj9
    'i':(37,[52,57,61,64]),  # A/C#
    'b':(35,[50,54,57,61]),  # Bm9
    's':(37,[49,54,56,59]),  # C#7sus4
    'x':(37,[53,56,59,61]),  # C#7
    'u':(28,[50,57,59,66]),  # E9sus4
    'z':(30,[54,57,61,68]),  # F#m(add9)
}
CHART = 'feds fcde fabs bcdu decf dexf dibs bcdu decf dexz'.replace(' ','')
# Melody tuples are start, MIDI pitch, gate in sixteenths, optional scoop.
HOOK = [
 [(0,69,2.3),(3,73,1.6,-1),(6,73,3.2),(10,71,1.45),(12,69,3.15)],
 [(0,71,2.25),(3,76,1.65,-2),(6,73,3.3),(10,71,1.5),(12,68,2.5)],
 [(0,68,2.2),(3,71,1.5),(6,73,2.55),(9,76,1.9),(12,80,5.2,-2)],
 [(2,78,2.85,1.5),(6,76,1.5),(8,73,2.5),(12,69,1.65),(14,68,1.3)],
 [(0,69,2.3),(3,73,1.5,-1),(6,73,3.25),(10,71,1.5),(12,69,3.15)],
 [(0,71,2.2),(3,76,1.55,-2),(6,76,2.5),(9,78,1.9),(12,80,3.55,-1)],
 [(0,77,2.6),(3,73,1.6),(6,68,2.1),(9,71,1.75),(12,73,3.3,-1)],
 [(0,78,5.5,-2),(7,76,1.6),(10,73,1.45),(12,69,2.8)],
]
VERSE = [
 [(2,61,2.3),(5,64,1.1),(7,66,3.5,-1),(12,69,1.5),(14,68,1.2)],
 [(0,64,3.4),(6,61,1.5),(9,59,1.5),(12,61,2.25)],
 [(2,61,2.3),(5,64,1.2),(7,66,2.6),(10,69,1.35),(12,73,3,-1)],
 [(0,71,1.45),(3,68,1.75),(6,66,3.55)],
 [(0,69,2.2),(3,73,1.5),(6,73,2.5),(10,71,1.4),(12,69,2.7)],
 [(2,68,1.4),(4,64,3.3),(9,61,2.15),(12,64,2.8)],
 [(0,62,2.5),(3,66,1.55),(6,69,2.7),(10,71,1.45),(12,73,2.4)],
 [(0,68,3.5),(6,65,1.6),(10,61,1.1),(12,59,2)],
]


def score(directory):
    drums, kit, low, comp, pad, solo, shine, air = [stereo(80) for _ in range(8)]
    accents = []
    pump = np.ones(N)
    k = kick()
    felt = .8*k + .2*kick(True)
    note4 = ['palm flash','wide clap','heel and clap','open snap']
    # Other accents are physical cues in the arrangement, including pickups.
    moves = [
        (0,'heel'),(2,'bass octave'),(0,'keys open'),(2.5,'glass lift'),
        (.5,'low answer'),(1.5,'bass push'),(0,'high keys'),(3.5,'tom roll'),
        (0,'hook preview'),(.5,'lean back'),(1.5,'chord chop'),(3.5,'tom fall'),
        (0,'lock'),(1.5,'double lock'),(2,'rise'),(0,'suspended chord'),
        (0,'arms open'),(1.5,'bass bounce'),(0,'step down'),(.5,'high release'),
        (0,'return'),(1.5,'high answer'),(0,'turn inward'),(3.5,'drum turn'),
        (0,'lights out'),(1.5,'glass answer'),(0,'low pulse'),(2.5,'inhalation'),
        (0,'restart'),(1.5,'climb'),(2,'snare lift'),(0,'hang'),
        (0,'full leap'),(1.5,'octave push'),(0,'turn'),(.5,'high release'),
        (0,'last sweep'),(1.5,'reach'),(3.5,'spin'),(0,'freeze')
    ]
    for b, symbol in enumerate(CHART):
        root, chord = CH[symbol]
        intro, verse = b<4, 4<=b<12
        grid, bridge, lift = 12<=b<16, 24<=b<28, 28<=b<32
        end, large = b==39, 32<=b<39
        chorus = 16<=b<24 or large
        turn = b in [3,7,11,15,19,23,27,31,38]
        stop = b in [15,31,38]
        swing = .010 if verse or intro else (.001 if grid else .005)

        def at(s):
            off = swing if s%2==1 else 0
            return 4*b*B + round((s/8+off)*SR)

        def play(bus, s, y, level, pan=0):
            add(bus, at(s), y, level, pan)

        q, cue = moves[b]
        accents.append(dict(beat=4*b+q, weight=3 if b in (0,16,24,32,39) else 2, what=cue))
        if not end:
            accents.append(dict(beat=4*b+3,weight=3 if chorus or turn else 2,
                                what='catch and hold' if stop else note4[b%4]))

        # Always leave a breath before four, including in the busier choruses.
        if end:
            beats = [0]
        elif bridge:
            beats = [0,4,8,12]
        elif stop:
            beats = [0,4,8,12] if b!=38 else [0,4,8,10,12]
        else:
            beats = [0,4,8,12] + ([7] if b in [2,5,9,13,19,26,33,36] else [])
        for s in beats:
            level = 1.08 if end else (.56 if bridge else .84 if chorus else .77)
            if bridge and s in (4,8):
                level = .33
            play(drums,s,felt if bridge else k,level*(1 if s%4==0 else .52))
            a = at(s)
            t = time(.27)
            pump[a:a+len(t)] *= 1-(.67 if chorus else .58)*ramp((t+.004)/.008)*exp(-t/.084)
        if not end:
            if bridge or b<2:
                play(kit,4,wood(74),.155)
            else:
                play(kit,4,hands(False),.36 if chorus else .31,-.07)
                if verse or grid:
                    play(kit,4,wood(70),.105,.24)
            power = .394 if bridge else .572 if chorus else .51
            play(kit,12,hands(True),power)
            for pan in [-.73,.73]:
                add(kit,at(12)+int(rand(200,570)),hands(True),power*.41,pan)
            play(kit,12,wood(78),.147)
            play(shine,12,glass(85,.276,.66),.082 if bridge else .104,.13)
            play(kit,12,metal(.26,.055),.086,-.31)
            d = .18 if grid else .24 if not turn else .365
            t = time(d)
            inhale = noise(t,1750,8700)*(t/d)**2.4*ramp((d-t)/.032)
            add(air,at(12)-len(t)-330,inhale,.064 if not bridge else .041,.19)
            play(kit,10,wood(66+(b%2)*3),.11 if not bridge else .075,-.34)
            if not bridge:
                for s in range(16):
                    if s==12 or s==11 or (s>12 and stop):
                        continue
                    if s%2 and (not (large or grid or verse) or s%4==1 and b%2==0):
                        continue
                    opened = s%4==2 and (chorus or (s==6 and b>1))
                    amp = (.089 if opened else .063 if s%4==2 else .061 if s%2==0 else .026)
                    play(kit,s,metal(.22,.065) if opened else metal(.092,.014),
                         amp*rand(.87,1.12),-.32+.13*(s%3))
                    if (large or verse or b in [18,19,21,22,29,30]) and s%2:
                        play(kit,s,metal(.103,.023,True),.043 if large else .031,.61)
            else:
                play(kit,8,metal(.14,.028),.079,.42)
                play(kit,8,wood(66),.126,-.24)
                play(kit,6,wood(78),.064,-.56)
            if turn and not stop:
                for i,s in enumerate((13,14,15)):
                    play(kit,s,drum([53,49,42][i],.19),[.12,.22,.24][i],.46-.42*i)
            if b in [14,15,30,31,38]:
                for s in (range(0,11,2) if b in (14,30) else range(0,11)):
                    play(kit,s,hands(False)[:4200]*np.linspace(1,0,4200),.046+.011*s,.35*sin(s))
                if b==38:
                    for s in (14,15):
                        play(kit,s,drum(54-(s-14)*5,.18),.31,.28 if s==14 else -.28)
        if b in [4,12,16,20,24,28,32,36,39]:
            for pan in (-.72,.72):
                play(air,0,metal(1.69,.37),.049 if b in (16,32,39) else .028,pan)

        # Syncopated bass guitar answers the walking bass drum.
        if end:
            line = [(0,0,8)]
        elif bridge:
            line = [(0,0,4.9),(12,12,1.45)]
        elif stop:
            line = [(0,0,2.8),(4,0,1.25),(6,12,1.25),(8,0,1.8),(12,0,1.45)]
        elif grid:
            line = [(0,0,1.3),(2,12,.67),(3,12,.65),(6,0,1.35),(8,0,1.28),(10,7,.7),(12,12,1.2),(14,0,1)]
        elif chorus or lift:
            line = [(0,0,1.52),(2,12,1.3),(4,0,1.4),(6,0,1.53),(8,0,1.4),
                    (10,12,1.21),(12,0,1.52),(14,7,1.19)]
            if b%2:
                line[2:4] = [(5,7,.66),(6,0,1.71)]
                line[-1] = (14,12,.77)
        else:
            line = [(0,0,2.32),(3,12,.77),(6,0,1.36),(8,7,1.44),(10,12,.81),
                    (12,0,1.57),(15,7,.7)] if b%2==0 else [
                    (0,0,1.74),(2,12,1.19),(5,7,.64),(6,0,2.74),(10,7,1.16),(12,0,1.71),(14,12,1.2)]
            if b==0:
                line = [(0,0,2.5),(6,0,1.34),(8,12,1.7),(12,0,1.75)]
        for s, step, gate in line:
            glide = -4 if (s==10 and verse) or (turn and s==12) else 0
            play(low,s,bass(root+step,gate/8,glide,1.4 if step else .85),
                 (.45 if chorus else .414 if not bridge else .31)*(.70 if step else .90 if chorus and s%4 else 1))

        # Stage left and right play a different articulation of the harmony.
        if intro or bridge or end:
            rhythm = [(0,8.5),(10,.8),(12,2.4)] if not end else [(0,6)]
            if bridge:
                rhythm = [(0,5.6),(12,1.35)] if b%2==0 else [(2,3.7),(6,2),(12,1.4)]
        elif grid or stop:
            rhythm = [(0,1),(3,.7),(6,1.2),(8,.87),(10,.65),(12,1)]
        elif verse:
            rhythm = [(0,2.4),(6,2),(10,.78),(12,1.5)] if b%2==0 else [(2,1),(5,2.7),(9,1.1),(12,1.8)]
        else:
            rhythm = [(0,2.8),(6,1.65),(10,1.22),(12,2.35)]
        for s,d in rhythm:
            notes = CH['x'][1] if symbol=='s' and s>=6 else chord
            for j,p in enumerate(notes):
                add(comp,at(s)+j*rand_int(30,98),keys(p,d/8,grid or stop),
                    .091 if grid or chorus else .077, -.41+j*.16)
        if verse or chorus or grid or lift:
            for s in ([2,7,9,14] if verse else [2,5,7,14] if b%2 else [2,6,9,14]):
                if stop and s>10:
                    continue
                for j,p in enumerate(chord[1:]):
                    add(comp,at(s)+j*119,keys(p+12,.047 if s%2 else .091,True),
                        .051 if s%2 else .066,.52)
        if not grid and not stop:
            for j,p in enumerate(chord + ([chord[1]+12] if chorus else [])):
                for pan in (-.84,.84):
                    play(pad,0,string(p,1.84 if not end else .82,chorus,1+pan*rand(.002,.006)),
                         .077 if large else .054 if chorus else .031 if bridge or verse else .04,pan)

        # Foreground melody and its short, high replies.
        if chorus:
            melody = HOOK[b%8]
            if b==38:
                melody = [(0,77,2.7),(3,73,1.46),(6,68,1.45),(8,71,1.55),(10,73,1.33),(12,77,1.65,-2)]
        elif verse:
            melody = VERSE[b-4]
        elif end:
            melody = [(0,78,5.85)]
        elif grid or lift:
            cell = [[66,69,73],[68,71,76],[69,73,78],[71,76,80]][b%4]
            a,m,h = cell
            melody = [(0,a,1),(3,m,.77),(6,m,1),(8,a,.65),(10,m,.7),(12,h,1.43)]
            if lift:
                melody = [(0,a,2.3),(3,m,1.55),(6,m,2.6),(10,a,.96),(12,h,1.9)]
        else:
            melody = []
        for s,p,d,*bend in melody:
            lead = reed(p,d/8,bend[0] if bend else -.25,1.1 if chorus else .73)
            if grid:
                # A hard gate and a fifth above the pluck make the lock audible.
                t = np.arange(len(lead))/SR
                lead *= ramp((d/8+.017-t)/.039)*(.90+.29*sin(3*TAU*hz(p)*t/2))
            play(solo,s,lead,
                 .224 if chorus or end else .18 if verse else .192)
            if chorus or end:
                play(shine,s,glass(p+12,.33,.55),.044,-.18)
                if large or end:
                    play(solo,s,reed(p-12,d/8,-.5,.74),.085,-.18)
                    if s in (0,6,12):
                        harm = max(v for v in chord if v<p-2)
                        play(solo,s,reed(harm,d/8,-.4,.77),.082,.41)
        if intro or bridge or b in [5,7,11]:
            motifs = [
                [(6,73),(10,71),(12,69)],[(0,71),(6,76),(12,68)],
                [(0,69),(3,73),(6,73),(10,71),(12,69)],[(2,68),(6,66),(10,65),(12,61)]]
            for s,p in motifs[b%4]:
                if verse and s<9:
                    continue
                play(shine,s,glass(p+12 if verse else p,.77,.83),.126 if verse else .193,.31*sin(s+1))
        if grid or lift or chorus:
            arp = [0,2,1,3,2,0,1,2]
            for j,idx in enumerate(arp):
                if (stop and j>5) or (not large and not lift and j%2==0):
                    continue
                play(shine,2*j,glass(chord[idx]+12,.228),.073 if lift else .053,.65*(-1)**(j//2))
        if large and not stop:
            # A high string descant answers the final refrain in longer arcs.
            for s,p,d in [
                [(2,78,7),(10,76,4)], [(0,76,6),(9,71,5)],
                [(0,73,6),(7,76,7)], [(1,73,8),(10,69,4)],
                [(0,78,8),(9,76,5)], [(0,76,5),(6,80,4),(10,83,4)]
            ][b-32]:
                for pan in (-.77,.77):
                    play(pad,s,string(p,d/8,1.2,1+pan*.0045),.134,pan)
        if end:
            # A single distant return of the ice in the last chord, not another drum hit.
            ring = glass(85,1.89,.88)+.72*glass(78,1.89,.76)+.35*glass(81,1.89,.64)
            play(shine,0,ring,.183,.14)
            # The last landing has both weight and a fan of high metal.
            play(kit,0,drum(52,.32),.32)
            for side in (-.78,.78):
                play(kit,0,metal(1.24,.245),.072,side)
            n = round(.36*SR)
            play(air,12,ring[:n]*np.linspace(1,0,n)**2,.147,-.26)

    # Air lanes in the distance. The filtered wind swells through the stops.
    for start in (0, 16, 32, 48, 64):
        t = time(16)
        for pan in [-.89,.89]:
            w = noise(t,340,1280)+.27*noise(t,2200,5100)
            place(air,start,w*env(t,.081,14.8,1.19),.008 if start in (0,48) else .004,pan)
    for start in (1, 47.6, 53):
        t = time(3.4)
        v = sin(np.pi*t/3.4)**3
        fly = sin(TAU*np.cumsum(540-130*ramp((t-1.2)/.86))/SR)
        y = (noise(t,290,1110)+.47*fly)*v
        place(air,start,y,.018,-.81+1.62*t/3.4)
    for bar in [4,12,16,24,28,32,39]:
        d = 3.78 if bar in (16,32) else 1.49
        t = time(d)
        u = t/d
        for pan in [-.71,.71]:
            hiss = noise(t,480,5700)*(1-u) + noise(t,3100,11600)*u
            rise = sin(TAU*np.cumsum(370*2**(2*u))/SR)*.18
            y = (hiss+rise)*u**3*ramp((d-t)/.15)
            place(air,2*bar-d-(.495 if d>2 else .02),y,.069,pan)
    # Dotted-eighth repeats, separated from the dry centre. A short tiled
    # room for the kit and a longer diffuse space for the top of the roof.
    echo = np.zeros_like(solo)
    v = solo + .78*shine
    for j in (1,2,3):
        for c in (0,1):
            delay = round(SR*(.375*j+.008*c))
            echo[delay:,c] += band(v[:-delay,c],570,4900)*.247**j*(1.43 if c==j%2 else .47)
    hall = room(.29*solo+.41*shine+.13*comp+.25*pad+.26*air, 2.26, 410, 7200)
    kit += room(kit,.59,630,9300,.01)*.165
    backing = low + comp + pad
    band_mix = backing*pump[:,None] + (solo+shine+echo+hall)*(.69+.31*pump[:,None])
    # Let the last fraction of the pickup inhale come through the strings.
    # The valley straddles the seam, so sustained voices change smoothly.
    for b in range(39):
        i = (4*b+3)*B
        u = time(.116)-.101
        j = i-round(.101*SR)
        depth = .52 if 32<=b<39 else .24
        dip = ramp((u+.101)/.073)*ramp((.015-u)/.018)
        band_mix[j:j+len(u)] *= (1-depth*dip)[:,None]
    mix = drums + kit + band_mix + air*(.69+.31*pump[:,None])
    # Spread the washed reflections and the alternating guitar hands.
    # Equal and opposite changes preserve the mono mix sample for sample.
    sides = (mix[:,0]-mix[:,1])*.142
    mix[:,0] += sides
    mix[:,1] -= sides
    # Cut the send tails with the band on the breath before each refrain.
    for bar in (16,32):
        i = 4*bar*B
        u = time(.275)
        mix[i-len(u):i] *= (1-ramp(u/.24))[:,None]
    # Let the final chord decay, then leave 80 ms of digital black.
    mix[-round(.84*SR):] *= ramp((.76-time(.84))/.69)[:,None]**1.45
    master(directory/'skyline.wav',mix)
    meta = dict(bpm=120, beatsPerBar=4, bars=40)
    chart = dict(meta, sections=[dict(bar=b,bars=l,name=n,energy=e,feel=f) for b,l,n,e,f in SECTIONS],
                 accents=sorted(accents,key=lambda a:a['beat']))
    for file,data in [('music',dict(skyline=dict(meta,seconds=80,loop=False))),('skyline.map',chart)]:
        (directory/(file+'.json')).write_text(json.dumps(data,indent=2)+'\n')


def rand_int(a,b):
    return int(rng.integers(a,b))


def measure(x):
    r = subprocess.run([FF,'-hide_banner','-nostats','-f','f32le','-ar','44100','-ac','2',
        '-i','pipe:0','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],
        input=x.astype('<f4').tobytes(),capture_output=True,check=True)
    s = r.stderr.decode()
    return [float(re.findall(label+r'\s+(-?[\d.]+)',s)[-1]) for label in ('I:', 'Peak:')]


def master(path,x):
    # Gentle tape rounding ahead of the final loudness trim.
    x = 1.65*np.tanh(x/1.65)*.19
    loud, peak = measure(x)
    gain = min(-18-loud,-1.95-peak)
    print('Master before trim:',loud,peak,'gain:',round(gain,2),flush=True)
    save(path,x*10**(gain/20))


def gesture(p, q, d, dark=False):
    t = time(d)
    # Smooth, asymmetric pitch drop with an increasingly muted edge.
    u = t/d
    a = TAU*np.cumsum(hz(p+(q-p)*(1-(1-u)**1.8)))/SR
    z = sin(a+.54*sin(2*a)*exp(-5*u)) + .32*sin(2*a)*exp(-4*u) + .12*sin(3.1*a)*exp(-6*u)
    z += noise(t,560,1900 if dark else 4200)*(.16+.43*exp(-55*t))
    return z*exp(-2.8*u)*env(t,.001,.62*d,.37*d)


def audience(which):
    # Many separate, distant breath and vowel sources with different
    # fundamental trajectories. Short scatters of applause bounce off glass.
    y = stereo(2.2)
    for i in range(128):
        d = rand(.41,1.22)
        start = rand(0,.54) if i<94 else rand(.56,1.20)
        t = time(d)
        u = t/d
        f0 = rand(166,417) * (1.07 if which else 1)
        center = rand(.24,.59)
        swell = np.exp(-((u-center)/.33)**2)
        freq = f0*(1+rand(.22,.86)*swell-.13*u+.022*sin(t*rand(20,44)))
        phase = np.cumsum(TAU*freq/SR)
        f1,f2 = rand(540,930),rand(1040,1710)
        v = np.zeros_like(t)
        for h in range(1,12):
            f = f0*1.29*h
            gain = (.27*exp(-((f-f1)/245)**2)+.15*exp(-((f-f2)/301)**2)+
                    .06*exp(-((f-2850)/524)**2)+.1/h)
            v += gain*sin(h*phase+rand(0,TAU))
        v += noise(t,480,3100)*.18
        place(y,start,v*sin(np.pi*u)**1.6,rand(.47,1),rand(-.89,.89))
    for i in range(156 if which else 98):
        t = time(.113)
        clap = noise(t,930,4200)*exp(-54*t)*env(t,.002,.078,.034)
        place(y,rand(0,1.77) if i>0 else 0,clap,rand(.34,1.05),rand(-1,1))
    for pan in (-.76,.76):
        t = time(2.2)
        g = (1-exp(-11*t))*exp(-1.46*t)*ramp((2.2-t)/.48)
        if which:
            g += .38*exp(-((t-1.17)/.35)**2)
        place(y,0,noise(t,510,4710)*g,1.27,pan)
    return .57*y + .71*room(y,1.44,590,5200,.039)


def fx_level(y):
    # Approximate the ear's high shelf for short sounds. Use the loudest
    # 100 ms, including zero padding for a tap shorter than the window.
    m = SR//10
    n = 1 << (len(y)+m).bit_length()
    f = np.fft.rfftfreq(n,1/SR)
    k = (f*f/(f*f+38**2))*np.sqrt(1+1.51/(1+(1670/np.maximum(f,1))**4))
    s = np.fft.irfft(np.fft.rfft(y,n,axis=0)*k[:,None],axis=0)
    c = np.cumsum(np.sum(s*s,axis=1))
    return -.691 + 10*np.log10(np.max(c[m:]-c[:-m])/m)


def effects(directory):
    def put(name,y,target,reverb=0):
        if reverb:
            y += reverb*room(y,min(1.54,len(y)/SR),510,10200,.009)
        n = len(y)
        tail = int(min(n*.22, .31*SR))
        y[-tail:] *= np.linspace(1,0,tail)[:,None]**1.65
        y *= 10**((target-fx_level(y))/20)
        save(directory/(name+'.wav'),y)

    def touch(y,p,level=1):
        t = time(.026)
        a = TAU*hz(p)*t
        click = (sin(2.72*a)+.6*sin(4.2*a)+.76*noise(t,3400,11000))*exp(-358*t)
        place(y,0,click*ramp(t/.00021),.48*level)

    for i,p in enumerate([73,76,78,81,83,85,88,90]):
        y = stereo(.09)
        touch(y,p,.84)
        place(y,0,glass(p,.089,.82),.85)
        place(y,.004,glass(p+12,.061,.45),.23,-.17 if i%2 else .17)
        put('press'+str(i+1),y,-29+.23*i,.069)

    y = stereo(.16)
    # Two short, separated knocks for a reset. Keep the long falling
    # pitch and collapsing air exclusively for a missed strike.
    for s,p in [(0,66),(.063,59)]:
        t = time(.081)
        a = TAU*(hz(p)*t+.23*(1-exp(-t/.004)))
        tap = sin(a)+.41*sin(1.47*a)+.25*sin(2.15*a)+.25*noise(t,600,2100)
        place(y,s,tap*exp(-47*t)*env(t,.00065,.049,.03),1 if s==0 else .82,-.15 if s==0 else .16)
    put('slip',y,-26.5,.08)
    y = stereo(.4)
    place(y,0,gesture(73,42,.371,True),1)
    place(y,0,gesture(66,35,.352,True),.69,.16)
    t = time(.391)
    place(y,0,noise(t,440,2140)*env(t,.025,.14,.24),.29,-.25)
    put('miss',y,-26.1,.19)

    # The confirmation has the same C# edge as the clap on four. The
    # bright parts bloom after the attack, clearing the drum transient.
    for i,notes in enumerate([[78,85,88,93],[78,85,90,88],[78,85,93,97]]):
        y = stereo(.7)
        touch(y,76,.93)
        for j,p in enumerate(notes):
            place(y,[0,.016,.063,.125][j],glass(p,.525-.048*j,.69),[.91,.67,.39,.24][j],
                  [0,-.32,.42,-.29][j])
        t = time(.42)
        place(y,.015,noise(t,5130,11600)*env(t,.032,.071,.34),.064,.26)
        for pan in (-.67,.67):
            t = time(.59)
            halo = sin(TAU*hz(notes[1])*t*(1+.004*pan))
            halo += .68*sin(TAU*hz(notes[2])*t*(1-.002*pan))
            place(y,.029,halo*env(t,.087,.149,.43),.213,pan)
        put('perfect'+str(i+1),y,-24.9,.245)
    y = stereo(.45)
    touch(y,73)
    place(y,0,keys(73,.108),1)
    place(y,.017,glass(81,.26,.62),.61,-.16)
    put('good',y,-27,.165)
    y = stereo(.3)
    place(y,0,wood(73),.54,.09)
    place(y,0,keys(66,.025),.79)
    put('fair',y,-27.8,.073)

    for i,line in enumerate([[61,66,69,73],[66,69,73,78,81],[69,73,76,78,81,85],
                             [73,76,78,81,85,88,90,93]]):
        y = stereo(1.035)
        for j,p in enumerate(line):
            sec = .0625*j
            place(y,sec,glass(p,.572,.76),.8+.04*j,.49*sin(j*2.3))
        for j,p in enumerate([54,61,69,76,80][:i+2]):
            for pan in [-.75,.75]:
                place(y,0,string(p,.53,.6,1+pan*.006),.51,pan)
        t = time(.76)
        place(y,0,noise(t,3300,11100)*env(t,.25,.31,.44),.068+.014*i)
        if i==3:
            for j,p in enumerate([69,73,78]):
                place(y,.125+j*.125,reed(p,.184,-1,.68),.51,.24)
        put('streak'+str(i+1),y,-20.4+i*.92,.26)
    for i in range(2):
        put('cheer'+str(i+1),audience(i),-20.6+i*.34)

    y = stereo(.2)
    place(y,0,wood(85),.71)
    place(y,0,glass(85,.17,.48),.52)
    place(y,0,metal(.083,.012),.71,-.06)
    put('count',y,-23.6,.097)
    y = stereo(2.4)
    for p in [42,49,57,61,68]:
        place(y,0,keys(p,1.38),.52,rand(-.31,.31))
        for pan in [-.7,.7]:
            place(y,0,string(p+12,1.29,True,1+pan*.005),.34,pan)
    for s,p in [(0,69),(3,73),(6,73),(10,71),(12,69)]:
        place(y,s/8,glass(p+12,.804,.54),.55,.31*sin(s))
        place(y,s/8,reed(p,.26,-.45,.77),.86)
    place(y,1.5,bass(30,.449),.82)
    place(y,1.5,metal(.62,.096),.123,.45)
    put('finish',y,-18.3,.33)

    y = stereo(.6)
    for j,p in enumerate([81,85,90]):
        place(y,j*.046,glass(p,.52,.94),1,[-.26,.26,0][j])
    touch(y,76)
    put('star',y,-22.1,.28)
    y = stereo(.08)
    touch(y,69,.42)
    place(y,0,glass(69,.076,.51),.76,.08)
    put('pick',y,-30,.053)
    for name,notes,d in [('okay',[69,73],.25),('back',[73,69],.20)]:
        y = stereo(d)
        touch(y,69,.64)
        for j,p in enumerate(notes):
            place(y,.063*j,glass(p,d-.064,.66),.66+.24*j,.13-.26*j)
        put(name,y,-26.2,.127)


if __name__ == '__main__':
    dest = Path(sys.argv[1]) if len(sys.argv)>1 else Path('out')
    dest.mkdir(exist_ok=True,parents=True)
    score(dest)
    effects(dest)
