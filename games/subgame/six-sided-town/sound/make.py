#!/opt/homebrew/bin/python3
"""Six-Sided Town • original score and foley. Run with Python and NumPy."""
import json
import re
import subprocess
import sys
import time
import wave
from pathlib import Path

import numpy as np

SR = 44100
BEAT = 60 / 72
BAR = 3 * BEAT
TAU = 2 * np.pi
FFMPEG = '/opt/homebrew/bin/ffmpeg'
rng = np.random.default_rng(613706)
u = rng.uniform


def seed_asset(name):
    # Revising one cue should never change the performance of another.
    seed = [613706, *name.encode('ascii')]
    rng.bit_generator.state = np.random.default_rng(seed).bit_generator.state


def seconds(d):
    return np.arange(round(SR*d)) / SR


def rms(x):
    return np.sqrt(np.mean(x*x) + 1.e-20)


def ease(x):
    a = np.clip(x, 0, 1)
    return a*a*(3 - 2*a)


def pitch(key):
    if isinstance(key, str):
        k = 'C D EF G A B'.index(key[0]) + 12*(int(key[-1])+1)
        key = k + key.count('#') - key.count('b')
    return 440 * 2**((key-69)/12)


def curve(t, *points):
    return np.interp(t, points[::2], points[1::2])


def noise(t, low, high, slope=0):
    """A band of stationary noise, with two soft skirts, at unit RMS."""
    n = 1 << (len(t)-1).bit_length()
    f = np.fft.rfftfreq(n, 1/SR) + .01
    band = 1/np.sqrt((1+(low/f)**6)*(1+(f/high)**8))
    z = rng.standard_normal((2, len(f)))
    x = np.fft.irfft((z[0]+1j*z[1])*band*(f/1000)**slope)[:len(t)]
    return x/rms(x)


def drift(t, hz):
    grid = np.arange(int(t[-1]*hz)+3)
    return np.interp(t*hz, grid, rng.standard_normal(len(grid)))


def fade(x, d=.015):
    n = min(len(x), round(d*SR))
    x[-n:] *= ease(np.linspace(1, 0, n)).reshape((-1,) + (1,)*(x.ndim-1))
    return x


def pan(p):
    return np.sqrt([1-p, 1+p])


def place(dst, start, x, loop=False):
    i = round(start*SR)
    if loop:
        i %= len(dst)
    n = min(len(x), len(dst)-i)
    if n > 0:
        dst[i:i+n] += x[:n]
    if loop and n < len(x):
        dst[:len(x)-n] += x[n:]


def room(x, rt, wet, loop=False):
    """Synthesize a small hall. Early wall returns precede a diffuse field.
    Only the send is mono. The two ears get different reflection paths.
    """
    t = seconds(rt*1.18)
    mono = x.mean(axis=1)
    returns = np.zeros_like(x)
    predelay = min(.024, .052*rt)
    size = 1 << (2*len(t)).bit_length()
    hop = size - len(t) + 1
    for ch in range(2):
        ir = np.zeros(len(t))
        for lo, hi, gain, duration in [(105, 780, 1, 1), (680, 3250, .91, .79),
                                        (2900, 8600, .46, .46)]:
            ir += gain*noise(t, lo, hi)*np.exp(-6.91*t/(duration*rt))
        ir *= ease((t-predelay)/(predelay*1.4))
        ir /= np.linalg.norm(ir)
        for j, dt in enumerate([.56, .94, 1.38, 1.72, 2.43, 2.97, 3.55]):
            i = round(predelay*SR*dt*u(.88, 1.12))
            ir[i:i+3] += np.array([.07,.14,.07])*(-1)**(j+ch)*u(.6,1.3)
        h = np.fft.rfft(ir, size)
        for a in range(0, len(x), hop):
            block = mono[a:a+hop]
            y = np.fft.irfft(h*np.fft.rfft(block, size))
            place(returns[:,ch], a/SR, y[:len(block)+len(t)-1], loop)
        # Calibrate each return against the source. Narrow instruments can
        # otherwise excite one particular room mode disproportionately.
        x[:,ch] += returns[:,ch] * (wet*rms(mono)/rms(returns[:,ch]))
    return x


# A note returns a mono waveform. The score sets the seat, touch, pedal
# time and relative level of each note. No stored waveforms are used.
def strings(f, hold, v, harp):
    """Felt hammer or fingertip. Model each partial of the unisons separately."""
    t = seconds(hold + (.57 if harp else .72))
    x = np.zeros_like(t)
    # Near the treble bridge the strings get shorter and stiffer.
    stiffness = .00008 + .00016*(f/440)**1.8
    if harp:
        stiffness *= .22
    pos = u(.17,.23) if harp else u(.115,.132)
    offset = (.0,) if harp else (-u(.0005,.001), u(.0005,.001))
    rate = (.78 if harp else .48)*(f/300)**.43
    attack = (.0016 if harp else .0036) * (330/f)**.29
    for k in range(1, min(21, int(13800/f)+1)):
        freq = k*f*np.sqrt(1+stiffness*(k*k-1))
        if freq > 16400:
            break
        # The bridge radiates very low fundamentals less efficiently.
        a = np.sin(np.pi*k*pos)/k**(1.49 if harp else 1.23)
        a *= (1-np.exp(-(freq/132)**2)) * u(.88,1.12)
        a *= np.exp(-(freq-f)/(1100+1450*v)) * np.exp(-.076*(k-1))
        damp = rate + .18*(k-1) + (freq/2600)**1.7
        if k == 1 or (f < 220 and k == 2):
            damp *= .82
        count = min(len(t), int(SR*8/damp))
        s = t[:count]
        # The first decay is fast, then energy leaks back from the board.
        env = .69*np.exp(-damp*s) + .31*np.exp(-s*(damp*2.9+3.8))
        phase = u(-.28,.28) if harp else u(-1,1)
        for detune in offset:
            x[:count] += a/len(offset)*env*np.sin(TAU*freq*(1+detune)*s + phase)
    x *= ease(t/attack) * np.exp(-np.maximum(0,t-hold)/(.078 if harp else .109))
    # Finger or key action and a short, pitched soundboard knock.
    s = t[:int(SR*.142)]
    body = .68*noise(s, 170, 740)+.32*noise(s, 700, 3700)
    x[:len(s)] += (.045 if harp else .032)*body*ease(s/.0013)*np.exp(-42*s)
    if not harp:
        # The hammer shank and the thin undamped lengths of the strings
        # give the very front of a soft attack a little silver edge.
        zing = np.sin(TAU*3.83*f*s) + .51*np.sin(TAU*5.24*f*s)
        x[:len(s)] += (.011*v*zing+.009*noise(s,2200,5350))*ease(s/.002)*np.exp(-30*s)
    return fade(x)


def tine(f, hold, v, wood):
    """Maple tongues and a thin brass comb over the same hollow resonator."""
    t = seconds(hold+.53)
    x = np.zeros_like(t)
    modes = ([(1,1,.27),(2.01,.19,.13),(3.86,.34,.065),(6.21,.11,.038),
              (9.4,.075,.022)] if wood else
             [(1,1,.91),(1.002,.23,.72),(2.002,.24,.49),(3.016,.085,.24),
              (4.09,.117,.20),(5.48,.082,.088),(8.8,.036,.06)])
    for r,a,d in modes:
        if f*r > 15500:
            continue
        amp = a if r < 2 else a*(.5+.56*v)
        x += amp*np.sin(TAU*f*r*t+u(-.5,.5))*np.exp(-t/d*(f/540)**.41)
    x *= ease(t/(.0019 if wood else .004))*np.exp(-np.maximum(0,t-hold)*7)
    s = t[:4000]
    x[:len(s)] += (.27 if wood else .12)*noise(s,380,2450)*ease(s/.0008)*np.exp(-63*s)
    return fade(x)


def wind(f, hold, v):
    """A small wooden flute. The jet settles in pitch before vibrato enters."""
    t = seconds(hold+.29)
    env = ease(t/u(.065,.109))*ease((hold+.23-t)/.30)
    env *= .87+.13*np.sin(np.pi*t/hold)+.034*drift(t,12)
    vibrato = np.sin(TAU*u(4.4,5.1)*t+.29*drift(t,6))*ease((t-.17)/.48)
    breath = .0023*vibrato+.00081*drift(t,13) - .009*np.exp(-27*t)
    phase = TAU*f*np.cumsum(1+breath)/SR
    x = np.sin(phase)+(.19+.13*v)*env*np.sin(2*phase+.3+.23*drift(t,7))
    x += (.14*np.sin(3*phase+2)+.058*np.sin(4*phase)+.028*np.sin(5*phase))*env**2
    air = noise(t, f*.87, f*1.33)+.51*noise(t,1550,5100)
    return fade(env*(x+air*(.034+.23*np.exp(-21*t))))


def bow(f, hold, v):
    """Several quiet bows, with independent pitch and pressure."""
    t = seconds(hold+1.25)
    x = np.zeros_like(t)
    for j in range(4):
        vib = np.sin(TAU*u(4.2,5.6)*t+.33*drift(t,6)+j)
        phase = TAU*f*np.cumsum(1+(j-1.5)*.0027+.0025*vib+.0015*drift(t,8))/SR
        y = np.zeros_like(t)
        for k in range(1, min(12, int(6600/f))):
            a = np.exp(-k*f/2480)*(.58 if k==1 and f<235 else 1)
            y += a*np.sin(k*phase+u(-3,3))/k**1.21
        x += y*(1+.096*drift(t,7))*ease(t/u(.40,.86))
    x += .028*noise(t,900,3950)
    return x*ease(t/.37)*ease((hold+1.24-t)/1.49)*(.74+.26*np.sin(np.pi*t/(hold+.8)))


class Score:
    def __init__(self, bars):
        self.audio = np.zeros((round(BAR*bars*SR),2))
        self.bars = bars
        # Take a small breath into each new four-bar phrase and recover
        # the time over its next few downbeats. Continuous at the loop.
        phase = TAU*np.arange(bars)/4
        self.timing = .029*np.cos(phase)+u(-.013,.013,bars)

    def note(self, bar, beat, key, length, v, voice='p', seat=None):
        # The beat grid is exact. A slight hesitation on the second
        # beat, and independent finger timing, keep the little waltz loose.
        at = bar*BAR + beat*BEAT + .019*np.sin(TAU*beat/3) + u(-.012,.012)
        loc = bar+beat/3
        i = int(np.floor(loc))
        at += (1-(loc-i))*self.timing[i%self.bars] + (loc-i)*self.timing[(i+1)%self.bars]
        f = pitch(key)*u(.9995,1.0005)
        hold = length*BEAT*u(.967,1.032)
        if voice in 'ph':
            y = strings(f,hold,v,voice=='h')
        elif voice in 'wm':
            y = tine(f,hold,v,voice=='w')
        elif voice == 'f':
            y = wind(f,hold,v)
        else:
            y = bow(f,hold,v)
        if seat is None:
            seat = dict(p=-.036+.14*np.log2(f/330), h=-.245, w=.24, m=.31,
                        f=.097, s=u(-.53,.53))[voice]
        level = rms(y) if voice in 'sf' else rms(y[:int(.22*SR)])
        y *= v*u(.96,1.04) * (350/f)**.21 / level
        place(self.audio, at, y[:,None]*pan(np.clip(seat,-.65,.65)), True)

    def line(self, first, voice, volume, bars):
        for i, bar in enumerate(bars):
            for event in bar:
                at, key, dur, touch = event
                self.note(first+i,at,key,dur,touch*volume,voice)

    def halo(self, bar, chord, length, level):
        for i,key in enumerate(chord.split()):
            self.note(bar, -.18+i*.083, key, length, level*u(.79,1.05),
                      's', (-.49,.39,-.21,.53)[i])

    def roll(self, bar, beat, notes, vol, gap, length, voice='h'):
        for i,key in enumerate(notes.split()):
            self.note(bar,beat+i*gap,key,max(.37,length-i*gap),
                      vol*(1 if i==0 else u(.59,.87)),voice)


# The pickup springs a fourth, folds in by a semitone, then jumps a fifth.
# Each tuple is beat (from zero), note, sounding beats and touch.
THEME = [
    [(0,'D5',1.37,1),(1.5,'C#5',.43,.73),(2,'A4',.82,.78)],
    [(.025,'E5',2.32,.96)],
    [(.02,'B4',1.37,.88),(1.5,'A4',.41,.68),(2,'F#4',.85,.69)],
    [(0,'A4',1.72,.8),(2.52,'A4',.4,.61)],
    [(0,'D5',1.38,.99),(1.5,'C#5',.45,.71),(2,'A4',.85,.76)],
    [(.01,'F#5',1.84,1.04),(1.98,'E5',.43,.74),(2.5,'D5',.42,.69)],
    [(.04,'B4',1.62,.85),(2,'A4',.74,.66)],
    [(.01,'E4',.96,.62)]
]
FIRST = ['D3 A3 F#4','C#3 A3 B3','G2 D3 F#3','F#2 D3 E4',
         'B2 F#3 D4','F#2 C#3 A3','G2 D3 E4','A2 E3 B3']


def town():
    s = Score(40)
    n = s.note
    # Front porches. Spread the three accompaniment notes differently
    # each time, sometimes letting the bass stand completely alone.
    s.line(0,'p',.97,THEME)
    for i,ch in enumerate(FIRST):
        root, middle, top = ch.split()
        n(i,-.03,root,1.18 if i==7 else 2.38,.55,'h')
        if i != 7:
            n(i,[.53,.97,.47,.11,.51,.36,1,.5][i],middle,1.59,.35)
        if i not in [3,7]:
            n(i,[1,1.52,1,.5,1,.93,1.51,1][i],top,1.29,.30,'h')
    s.line(0,'m',.39,[[],[(2,'A4',.78,.77),(2.48,'B4',.58,.65)],[],
                       [(1.49,'E5',1,.72)],[],[],[(.5,'D5',1.28,.67)]])
    # A street below answers. The C natural is the first change of light.
    s.line(8,'f',.59,[
        [(.5,'G4',.90,.78),(1.5,'F#4',.42,.63),(2,'E4',.79,.64)],
        [(.03,'C#4',1.32,.72),(1.52,'E4',.42,.76),(2,'F#4',.84,.86)],
        [(.04,'D4',1.99,.78)],[],
        [(.01,'B4',1.41,.88),(1.53,'A4',.38,.74),(2,'G4',.89,.71)],
        [(.02,'D5',1.38,.85),(1.51,'C5',.41,.68),(2,'Bb4',.92,.67)],
        [(.05,'A4',1.89,.72)]])
    for i,ch in enumerate(['E3 B3 D4','A2 G3 B3','D3 A3 F#4','C3 A3 F#4',
                           'B2 G3 D4','Bb2 G3 E4','A2 D3 F#3','A2 E3 G3']):
        s.roll(8+i,0,ch,.58 if i!=7 else .39,[.21,.51,.59,.09][i%4],
               [2.3,2.51,2.17,1.87,2.26,2.49,2.18,1.22][i],'p')
    s.line(10,'h',.66,[
        [(1.52,'F#4',.42,.78),(2,'A4',.83,.82)],
        [(0,'D5',1.25,1),(1.53,'C5',.83,.86)],[],[],
        [(1.55,'F#4',.42,.77),(2,'E4',.76,.70)],
        [(.03,'E4',.98,.65),(2.49,'C5',.48,.65)]])
    # The pavement becomes a wall. The same intervals, a minor third up.
    s.halo(15.75,'A3 C4',5.6,.138)
    s.halo(18,'F3 Bb3 D4',4.1,.13)
    s.halo(20,'G3 Bb3',5.25,.148)
    s.halo(22,'A3 D4',3.6,.122)
    s.line(16,'m',.77,[
        [(0,'F5',1.41,1),(1.5,'E5',.43,.75),(2,'C5',.85,.76)],
        [(0,'G5',1.94,.97)],
        [(.02,'D5',1.38,.91),(1.5,'C5',.46,.68),(2,'A4',.86,.69)],
        [(0,'C5',1.74,.81)],[],
        [(.05,'G5',1.25,.8),(1.49,'F5',.5,.59),(2,'D5',.82,.62)]])
    for i,ch in enumerate(['F3 C4 G4','E3 G3 C4','Bb2 F3 A3','A2 F3 G3',
                           'G2 D3 F3','Eb3 Bb3 G4','D3 A3 G4','F#3 A3 D4']):
        s.roll(i+16,.01,ch,.56,[.49,.31,.065,.50][i%4],
               1.14 if i==7 else 2.38,'p')
    s.line(17,'p',.72,[[(1.52,'E4',.5,.72),(2,'G4',.86,.76)],[],
        [(2.49,'A4',.47,.61)],
        [(0,'Bb4',.84,.88),(1,'D5',.93,.87),(2,'F5',.92,.9)],[],
        [(.51,'A4',.88,.85),(1.53,'D5',1.24,.94)],
        [(.03,'F#4',1.08,.64)]])
    # A very quiet look underneath. The lower line turns the leap upside down.
    s.line(24,'p',.67,[
        [(0,'F#4',1.37,.96),(1.54,'D4',.93,.75)],
        [(.04,'C#4',1.1,.82)],
        [(0,'E4',1.4,.86),(1.52,'A4',.87,.76)],
        [(.04,'D4',1,.77)],
        [(.49,'G4',.91,.93),(1.51,'F#4',.4,.66),(2,'E4',.88,.69)],
        [(0,'F#4',1.89,.86)],
        [(.02,'E4',1.25,.75),(1.53,'D4',.91,.68)],
        [(.01,'C#4',.91,.73),(2.5,'A4',.46,1)]])
    for i,ch in enumerate(['G2 D3 B3','G2 A3 E4','F#2 C#3 A3','B2 F#3 A3',
                           'E3 B3 D4','F#3 A3 D4','G2 D3 B3','A2 E3 G3']):
        if i in (1,3):
            n(i+24,0,ch.split()[0],1.09,.39,'h')
        else:
            s.roll(i+24,0,ch,.419 if i<4 else .49,.47 if i%2==0 else .08,1.66)
    s.line(24,'w',.31,[[],[(2.02,'A4',.55,1),(2.55,'E5',.7,.68)],[],
                         [(1.21,'B4',.44,.67)],[],[(2,'A4',.64,.82)]])
    # Home street. A low countermelody, then the opening pickup over the seam.
    s.line(32,'p',.93,THEME[:5]+[
        [(.05,'F#5',1.39,1),(1.52,'E5',.43,.71),(2,'C#5',.88,.72)],
        [(0,'D5',2.46,1)],[(2.51,'A4',.42,.67)]])
    s.line(32,'f',.36,[[(.5,'F#4',1.87,.85)],[(0,'E4',2.2,.94)],
        [(0,'D4',1.83,.81)],[],[(0,'F#4',1.87,.97)],
        [(0,'G4',1.18,.88),(1.51,'E4',1.06,.78)],[(0,'F#4',1.92,.86)]])
    for i,ch in enumerate(FIRST[:5]+['A2 E3 G3','D3 A3 F#4','A3 D4 E4']):
        if i<7:
            s.roll(32+i,0,ch,.54,.51 if i%2==0 else .12,2.39)
    s.line(33,'m',.38,[[(1.5,'A4',.46,.8),(2,'C#5',.84,.86)],[],
                       [(1.04,'D5',1,.82)],[],[],[(.57,'A5',1.84,.75)]])
    return room(s.audio,2.12,.314,True)


def sky():
    s = Score(20)
    # Seen from above. Long overlapping bow changes float past the bar lines.
    chords = [
        'G2 D3 B3 F#4','F#2 D3 A3 E4','E3 B3 G4','A2 E3 G3 D4',
        *FIRST[:5], 'F#2 C#3 E3 A3','G2 D3 A3 B3','A2 E3 G3 C#4',
        'Bb2 F3 A3 D4','C3 G3 D4 E4','D3 A3 E4 F#4','B2 F#3 A3 D4',
        'G2 D3 B3 E4','A2 E3 G3 C#4','D3 A3 E4 F#4','F#3 A3 D4']
    for i, chord in enumerate(chords):
        keys = chord.split()
        force = [.164,.149,.128,.144,.15,.132,.13,.12,.167,.186,
                 .158,.121,.207,.181,.20,.146,.172,.165,.157,.098][i]
        s.halo(i,' '.join(keys[:3]),2.75,force)
        s.note(i,-.025,keys[0],2.84,.54 if i!=19 else .32)
        if i not in (3,7,11,19):
            s.roll(i,.49,' '.join(keys[1:]),.45,.50 if i%3 else .31,2.4)
    s.line(0,'m',.79,[
        [(.06,'A4',.81,.72),(1,'D5',1.39,1),(2.52,'A5',1.31,.78)],
        [(1.49,'E5',1.15,.68)],[(0,'B4',1.21,.83),(1.55,'A4',.48,.68),
        (2.04,'F#4',.72,.67)],[(0,'E4',1.65,.64)]])
    s.line(3,'f',.65,[[(2.49,'A4',.42,.75)]]+THEME[:4])
    s.line(4,'p',.61,[[(0,'F#4',1.92,.83)],
        [(.5,'A4',.5,.57),(1,'B4',.5,.81),(1.51,'C#5',.77,.95)],
        [(1,'D4',1.7,.8)],[(1,'E4',.45,.76),(1.52,'F#4',.9,.82)]])
    s.line(8,'p',1.03,THEME[4:7]+[[(0,'C#5',1.39,.84),
        (1.5,'B4',.44,.65),(2,'A4',.78,.73)]])
    s.line(8,'m',.48,[[(.03,'D6',1.32,.82)],[(.04,'A5',1.78,.88)],
                      [(.48,'D5',1.16,.89)]])
    # A flat-six chord opens out under the tune. Fragments light up in
    # different registers and settle, leaving a ninth over the last chord.
    s.line(12,'f',.58,[
        [(0,'D5',1.44,.96),(1.54,'C5',.42,.8),(2,'A4',.86,.82)],
        [(.02,'E5',1.28,.93),(1.54,'G5',.7,.86)],
        [(.01,'F#5',1.96,1),(2,'E5',.43,.78),(2.5,'D5',.39,.79)],
        [(0,'B4',1.78,.84)],[(.5,'A4',1.39,.76),(2,'G4',.78,.69)],
        [(.05,'E4',1.69,.66)],[(0,'D4',2.11,.66)]])
    s.line(12,'p',.84,[
        [(.51,'F4',.46,.8),(1.01,'A4',1.32,.85)],
        [(.49,'G4',.47,.68),(1,'C5',.67,.87),(2.02,'D5',.74,.74)],
        [(0,'A4',1.68,.94)],[(1,'F#4',.82,.8),(2,'A4',.83,.71)],
        [(0,'D5',1.4,1),(1.51,'B4',.41,.77),(2,'A4',.91,.73)],
        [(0,'E5',1.38,.94),(1.5,'C#5',.91,.71)],
        [(.03,'D5',2.74,.99)]])
    s.roll(14,.36,'D5 F#5 A5 D6',.43,.34,2.57,'m')
    s.roll(18,.85,'A4 E5 F#5 A5',.44,.49,3.17,'m')
    return room(s.audio,3.14,.466,True)


# Foley. A small set of resonant materials ties the moving parts together.
# Each mode gives frequency ratio, amplitude and decay time in e-folds.
MAPLE = [(1,1,1),(1.57,.52,.73),(2.38,.43,.67),(3.62,.29,.44),
         (4.91,.2,.45),(6.75,.16,.23),(9.24,.11,.26)]
BOX = [(1,1,1),(1.28,.78,.8),(1.97,.59,.71),(2.71,.51,.65),
       (4.38,.39,.46),(5.1,.32,.54),(7.96,.24,.38),(12.3,.14,.25)]
PEG = [(1,1,1),(2.13,.49,.63),(3.95,.54,.46),(6.42,.3,.35),(8.32,.17,.24)]
GLASS = [(1,1,1),(1.003,.23,.82),(2,.31,.65),(2.99,.17,.47),
         (4.12,.10,.35),(5.58,.08,.25)]
HOLLOW = [(1,1,1),(1.98,.38,.77),(2.93,.66,.76),(4.9,.25,.45),(7.13,.09,.33)]


class Prop:
    def __init__(self, length):
        self.x = np.zeros((round(SR*length),2))

    def add(self, at, y, p=0):
        fade(y,.004)
        place(self.x, at, y[:,None]*pan(p))

    def knock(self, at, mat, f, amp, decay, p=0, bend=.046, attack=.0007):
        t = seconds(decay*6.5)
        y = np.zeros_like(t)
        # A flexing surface sharpens at impact, then relaxes.
        bendtime = .55*decay
        clock = t + bend*bendtime*(1-np.exp(-t/bendtime))
        for r,a,d in mat:
            if r*f > 14600:
                continue
            y += a*np.sin(TAU*f*r*clock + u(-.6,.6))*np.exp(-t/(decay*d))
        self.add(at,y*amp*ease(t/attack),p)

    def brush(self, at, dur, lo, hi, amp, p=0, rise=.04, rough=0):
        t = seconds(dur)
        env = ease(t/(dur*rise))*ease((dur-t)/(dur*(1-rise)))**2
        if rough:
            env *= np.exp(rough*np.clip(drift(t,145),-1.8,1.8))
        self.add(at,amp*noise(t,lo,hi)*env,p)

    def light(self, at, key, amp, decay, p=0):
        self.knock(at,GLASS,pitch(key),amp,decay,p,.002,.006)
        self.brush(at,.044,1070,4400,.085*amp,p)

    def finish(self, wet=.13, rt=.27):
        room(self.x,rt,wet)
        # A causal DC blocker removes pressure bias from short impacts.
        # Convolve with the exponential response with enough zero padding
        # to keep the release from leaking back into the attack.
        tail = seconds(.075)
        kernel = np.exp(-TAU*43*tail)
        kernel /= -kernel.sum()
        kernel[0] += 1
        n = 1 << (len(kernel)+len(self.x)).bit_length()
        h = np.fft.rfft(kernel,n)
        for j in range(2):
            self.x[:,j] = np.fft.irfft(np.fft.rfft(self.x[:,j],n)*h)[:len(self.x)]
        return fade(self.x, min(.055,len(self.x)/SR*.13))


def tap():
    a = Prop(.12)
    a.knock(0,PEG,1020,.7,.012)
    a.brush(0,.026,1450,5800,.32)
    a.knock(.009,MAPLE,675,.8,.017)
    a.knock(.018,PEG,1480,.33,.017,bend=-.024)
    return a.finish(.09,.11)


def step(i):
    a = Prop(.12)
    p = (-1)**i*.083
    f = [421,385,408,395][i]
    toe = [.031,.026,.035,.029][i]
    a.brush(0,.062,510,2600,.46,p,.079,.34)
    a.knock(0,BOX,f,.86,.011,p)
    a.knock(.003,MAPLE,f*2.04,.36,.008,p)
    a.knock(toe,BOX,f*.74,u(.48,.64),.012,p)
    a.brush(toe-.007,.067,850,u(2180,3120),.24,p,.18,.47)
    return a.finish(.12,.145)


def push(i):
    a = Prop(.35)
    f = [193,182,198,187][i]
    stop = [.246,.226,.254,.238][i]
    a.knock(0,BOX,f,.89,.031)
    a.brush(0,.079,680,3260,.21,.02,.036,.36)
    t = seconds(stop+.024)
    # Sliding friction is a series of tiny stick-slip releases, faster
    # in the middle of the stroke. Two strips of the box touch the floor.
    for p in (-.20,.20):
        speed = np.sin(np.pi*t/t[-1])
        phase = TAU*np.cumsum((38+88*speed)*(1+.16*drift(t,39)))/SR
        grain = (.82+.18*np.cos(phase))*(1+.22*drift(t,170))
        x = noise(t,234,653)+.73*noise(t,650,1700)+.29*noise(t,1620,4480)
        a.add(.008,.26*x*grain*speed**.58,p)
    for at in np.sort(u(.035,stop,11)):
        a.knock(at,BOX,f*u(1.32,1.67),u(.045,.16),.009,u(-.2,.2))
    a.knock(stop,BOX,f*.91,.85,.027,.06)
    a.brush(stop,.05,380,1930,.22)
    return a.finish(.115,.21)


def bump(i):
    a = Prop(.25)
    f = [342,359,336][i]
    gap = [.092,.087,.099][i]
    for at,base,vol,d in [(0,f,1,.029),(gap,f*.681,.82,.035)]:
        a.knock(at,HOLLOW,base,vol,d,bend=.19,attack=.0017)
        a.knock(at,MAPLE,base*1.53,.28,.012)
        a.brush(at,.038,360,1870,.18*vol)
    return a.finish(.105,.18)


def over(i):
    a = Prop(.6)
    sign = [1,-1,1][i]
    a.knock(0,MAPLE,[482,458,475][i],.39,.023)
    # A quarter turn: moving bands of air pass each other. A little
    # run of harmonics is exposed as the weight rolls to the new face.
    t = seconds(.50)
    for j in range(3):
        start = j*.036
        air = noise(t,260+285*j,910+740*j)
        swell = np.sin(np.pi*t/t[-1])**(2+j*.45)
        a.add(start,air*swell*(.117-.019*j),sign*(j-1)*.46)
    # Each octave spills into the next. The high partials vanish as
    # the lower ones take over, like light moving round a curved rim.
    root = pitch(['A3','D4','A3'][i])
    speed = [1,.94,1.064][i]
    for j,r in enumerate([1,1.5,2,3]):
        at = [.019,.062,.125,.178][j]*speed
        t = seconds(.385)
        v = t/t[-1]
        hz = root*r*(1-.18*np.exp(-v*6.4)+.008*np.sin(TAU*v))
        phase = TAU*np.cumsum(hz)/SR
        y = np.sin(phase)+.226*np.sin(phase*2)+.093*np.sin(phase*4.06)
        env = ease(v/.24)*ease((1-v)/.86)**2
        a.add(at, y*env*[.245,.28,.285,.185][j],sign*(j-1.5)*.33)
    a.brush(.128,.342,2350,5040,.037,sign*.28,.39,.11)
    a.knock(.329,BOX,283,.23,.034,.08)
    return a.finish(.21,.47)


def slide():
    a = Prop(.90)
    a.knock(0,BOX,215,.71,.026)
    a.brush(0,.13,890,5500,.23,0,.03,.32)
    t = seconds(.808)
    v = t/t[-1]
    friction = curve(v,0,0,.06,.69,.26,.91,.68,.64,.92,.42,1,0)
    for j in range(3):
        x = noise(t,820+1250*j,2200+1510*j)
        a.add(.008,x*(.18-.034*j)*friction*(1+.14*drift(t,211)),(j-1)*.33)
    # A singing runner. Slight wandering of its two contact points.
    for f,p in ((1197,-.28),(1790,.29)):
        hz = f*(1+.28*np.sin(2.85*v)+.009*drift(t,68))
        y = np.sin(TAU*np.cumsum(hz)/SR)
        a.add(.009,.154*y*friction*(1+.23*drift(t,17)),p)
    for at in u(.084,.762,19):
        a.knock(at,PEG,u(1750,3060),u(.04,.13),.012,u(-.4,.4))
    a.knock(.786,BOX,236,.9,.026)
    a.knock(.803,PEG,892,.39,.017)
    a.brush(.782,.08,1040,3950,.26,.11,.06,.23)
    return a.finish(.138,.24)


def splash():
    a = Prop(1)
    a.knock(0,BOX,161,.74,.056,bend=.32,attack=.002)
    a.knock(.023,HOLLOW,254,.65,.051,bend=-.38)
    # The cavity collapses, throwing out a crown of droplets.
    for p in (-.38,.38):
        a.brush(0,.32,245,1140,.31,p,.21,.24)
        a.brush(.022,.49,1120,3900,.23,p,.28,.45)
        a.brush(.057,.38,3200,7140,.095,p,.25,.40)
    for _ in range(83):
        at = .077+.737*rng.beta(1.2,2.03)
        p = u(-.65,.65)
        f = u(530,2730)
        a.knock(at,GLASS,f,u(.055,.21),u(.009,.028),p,-.29,.001)
        a.brush(at,.043,1850,6200,u(.019,.059),p,.064,.25)
    for at,f,amp in [(.17,425,.51),(.29,610,.43),(.46,501,.32),
                     (.611,782,.29),(.715,1130,.21)]:
        a.knock(at,HOLLOW,f,amp,.033,u(-.3,.3),-.36,.003)
    a.knock(.486,BOX,201,.41,.039)
    a.light(.555,'A5',.18,.127,.33)
    a.light(.67,'D6',.14,.093,-.25)
    return a.finish(.156,.47)


def gate(opening):
    a = Prop(.8 if opening else .6)
    stop = .463 if opening else .338
    a.knock(0,MAPLE,565 if opening else 456,.64,.023)
    a.brush(0,.076,980,3900,.21)
    a.knock(.039,PEG,1170 if opening else 822,.38,.017)
    # Ratchet teeth, slowing on the way up, accelerating as the gate falls.
    for j in range(7):
        v = j/6
        h = v if opening else 1-v
        at = .071+(stop-.092)*(.54*v+.46*(v*v if opening else 1-(1-v)**2))
        a.knock(at,MAPLE,365+265*h,u(.19,.32),.018,.23*h)
        a.brush(at,.044,790,2400,.104)
    a.brush(.032,stop,316,1160,.118,-.14,.43,.23)
    a.knock(stop,BOX,283 if opening else 184,.65 if opening else 1,.036)
    a.knock(stop+.034,PEG,732 if opening else 495,.46,.021)
    if opening:
        a.light(.338,'A4',.33,.143,-.16)
        a.light(.49,'E5',.36,.112,.18)
    else:
        a.knock(stop+.086,BOX,231,.38,.024)
    return a.finish(.15,.34)


def undo():
    a = Prop(.35)
    a.brush(0,.072,1120,2710,.11)
    a.knock(0,PEG,855,.21,.012)
    # Build the receding stroke forward, then run it back into the latch.
    b = Prop(.254)
    b.knock(0,MAPLE,390,.64,.044,.075)
    b.knock(.012,GLASS,571,.39,.085,-.17,.18,.003)
    b.knock(.082,GLASS,866,.245,.069,.23,.09,.005)
    b.brush(0,.25,510,2280,.24,.04,.041,.19)
    a.x[:len(b.x)] += fade(b.x)[::-1]
    a.knock(.25,PEG,663,.53,.016)
    return a.finish(.105,.12)


def delivery(win):
    a = Prop(3.2 if win else 1.4)
    a.knock(0,BOX,214,.51,.038)
    a.brush(0,.122,440,1950,.154,0,.05,.27)
    a.knock(.044,MAPLE,529,.46,.033)
    # The doorbell outlines the first leap of the tune. The last delivery
    # lets the whole phrase blossom, with windows answering across the town.
    def play(at,key,amp,d,p,voice='h'):
        f = pitch(key)
        y = strings(f,d,.75,voice=='h') if voice!='m' else tine(f,d,.73,False)
        a.add(at,amp*y/rms(y[:int(.21*SR)]),p)
    if not win:
        play(.051,'D4',.143,.63,-.14)
        play(.135,'A4',.202,.31,.19,'m')
        play(.343,'D5',.221,.65,-.13,'m')
        play(.371,'F#4',.158,.66,.22)
        play(.633,'A5',.141,.42,.29,'m')
        a.light(.724,'E6',.109,.162,-.29)
    else:
        for j,k in enumerate('G2 D3 B3'.split()):
            play(.016+.064*j,k,.192-j*.025,1.04,-.34+j*.23,'p')
        for at,key,d,touch in [(.061,'A4',.38,.208),(.26,'D5',.40,.274),
                               (.635,'C#5',.16,.189),(.801,'A4',.26,.192),
                               (1.045,'E5',.46,.26),(1.526,'D5',1.0,.264)]:
            play(at,key,touch,d,.09,'m')
        for at,key in [(.642,'A2'),(.745,'G3'),(.858,'C#4'),(1.038,'B4'),
                       (1.46,'D3'),(1.54,'A3'),(1.615,'F#4'),(1.71,'A4')]:
            play(at,key,.17,.62 if at<1.4 else 1,-.27,'p')
        for j,key in enumerate('D5 E5 F#5 A5 D6'.split()):
            a.light(1.62+j*.118,key,.213-.018*j,.308,(-1)**j*.49)
        for j,key in enumerate(['D4','A4','F#4']):
            a.add(1.20,bow(pitch(key),.76,.5)*.049,(j-1)*.4)
    return a.finish(.25,.94 if win else .61)


def measure(x):
    # Short effects cannot fill an EBU gating block. Repeat the complete
    # event for the meter only, so its own length determines the average.
    if len(x) < SR*.4:
        x = np.tile(x,(int(np.ceil(2*SR/len(x))),1))
    r = subprocess.run([FFMPEG,'-hide_banner','-nostats','-f','f32le',
                        '-ar',str(SR),'-ac','2','-i','pipe:0','-af',
                        'ebur128=peak=true:framelog=verbose','-f','null','-'],
                       input=x.astype('<f4').tobytes(),stderr=subprocess.PIPE,check=True)
    log = r.stderr.decode()
    return (float(re.findall(r'I:\s*(-?[.\d]+) LUFS',log)[-1]),
            float(re.findall(r'Peak:\s*(-?[.\d]+) dBFS',log)[-1]))


def headroom(x, loop):
    """Linked lookahead gain for overlaying a cue on the score at unity.
    Use adjacent maxima so both endpoints of every gain ramp are safe.
    Include the other side of the splice in the attack and release.
    """
    hop = SR//300
    peaks = np.max(np.abs(x).reshape(-1,hop*2),axis=1)
    ceiling = .466 if loop else .483
    if peaks.max() <= ceiling:
        return
    peak = np.pad(peaks,(32,4),mode='wrap' if loop else 'constant')
    excess = np.maximum(0,np.log(np.maximum(peak/ceiling,1)))
    gain = np.zeros(len(peaks)+1)
    for i in range(-32,4):
        weight = np.exp(-max(0,-i-1)/7 - max(i,0)/1.25)
        gain = np.maximum(gain,excess[32+i:33+i+len(peaks)]*weight)
    amps = np.exp(-gain)
    frac = ease(np.arange(hop)/hop)
    ramps = amps[:-1,None] + np.diff(amps)[:,None]*frac
    x *= ramps.reshape(-1,1)


def save(folder, name, x, target):
    x *= .093/rms(x)
    loud, _ = measure(x)
    x *= 10**((target-loud)/20)
    # Only brief peaks require gain reduction. Restore lost average energy
    # with a second pass, leaving the ceiling unchanged.
    loop = name in ('town','sky')
    before = rms(x)
    headroom(x,loop)
    ratio = before/rms(x)
    if ratio > 1.001:
        x *= ratio
        headroom(x,loop)
    # One LSB of triangular dither, tapered at exact silence.
    x *= 32768
    x += (rng.random(x.shape)-rng.random(x.shape))*np.minimum(1,np.abs(x))
    with wave.open(str(folder/(name+'.wav')),'wb') as out:
        out.setparams((2,2,SR,len(x),'NONE','not compressed'))
        out.writeframes(np.rint(x).astype('<i2').tobytes())


def main(folder):
    start = time.monotonic()
    folder.mkdir(parents=True,exist_ok=True)
    metadata = {}
    for name, score in [('town',town),('sky',sky)]:
        seed_asset(name)
        x = score()
        save(folder,name,x,-18)
        metadata[name] = dict(bpm=72,beats_per_bar=3,bars=round(len(x)/(BAR*SR)),
                              seconds=len(x)/SR)
        del x
    (folder/'music.json').write_text(json.dumps(metadata,indent=2)+'\n')
    for base,count,func,level in [('step',4,step,-27),('over',3,over,-24),
                                  ('push',4,push,-24),('bump',3,bump,-21)]:
        for i in range(count):
            seed_asset(base+str(i+1))
            save(folder,base+str(i+1),func(i),level)
    for key,func,lev in [('tap',tap,-25),('slide',slide,-20),
                         ('splash',splash,-17.5),('open',lambda:gate(True),-19),
                         ('shut',lambda:gate(False),-19.5),
                         ('home',lambda:delivery(False),-16.8),('undo',undo,-23),
                         ('win',lambda:delivery(True),-15.9)]:
        seed_asset(key)
        save(folder,key,func(),lev)
    print(f'Rendered 24 WAVs in {time.monotonic()-start:.2f} s')


if __name__ == '__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
