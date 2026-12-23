#!/opt/homebrew/bin/python3
"""The Tailor Above the Clouds. Render with make.py [directory]."""
import json
import sys
import time
import wave
from pathlib import Path

import numpy as np

SR = 44100
BPM = 72
BEAT = 60 / BPM
TAU = 2 * np.pi
SEED = 281706
rand = np.random.default_rng(SEED)
U = rand.uniform


def clock(seconds):
    return np.arange(round(seconds * SR)) / SR


def rms(x):
    return np.sqrt(np.mean(x*x) + 1e-20)


def rise(t, seconds):
    u = np.clip(t / seconds, 0, 1)
    return u*u*(3-2*u)


def soften(x, start, end):
    t = np.arange(len(x)) / SR
    return x * (rise(t, start)*rise(t[::-1], end)).reshape((-1,)+(1,)*(x.ndim-1))


def hz(name):
    return 440*2**((12*(int(name[-1])-4) + dict(C=-9,D=-7,E=-5,F=-4,G=-2,A=0,B=2)[name[0]]
                     + name.count('#') - name.count('b')) / 12)


def bands(n, *peaks):
    """Fresh filtered noise. Each peak is (centre Hz, bandwidth in octaves, weight)."""
    x = rand.standard_normal(n)
    k = np.fft.rfftfreq(n, 1/SR)
    logf = np.log2(np.maximum(1,k))
    shape = sum(a*np.exp(-2.77*((logf-np.log2(f))/width)**2) for f,width,a in peaks)
    shape[0] = 0
    y = np.fft.irfft(np.fft.rfft(x)*shape, n)
    return y / rms(y)


def wander(t, rate):
    return np.interp(t, np.arange(int(t[-1]*rate)+2)/rate,
                     rand.standard_normal(int(t[-1]*rate)+2))


def put(bus, sec, x, pan=0):
    """Pan with constant power. Circular addressing also handles early pickups."""
    i = round(sec*SR) % len(bus)
    p = (pan+1)*np.pi/4
    if x.ndim == 1:
        x = np.column_stack((x*np.cos(p),x*np.sin(p)))
    n = min(len(x), len(bus)-i)
    bus[i:i+n] += x[:n]
    if n < len(x):
        bus[:len(x)-n] += x[n:]


def room(x, size, wet, circular=False):
    """Two sets of wood reflections, then increasingly dense, darker diffusion."""
    t = clock(2.15*size)
    mono = x.sum(axis=1)*.55
    block = 1 << (len(t)*2-1).bit_length()
    step = block-len(t)+1
    irs = []
    for channel in range(2):
        ir = np.zeros_like(t)
        for a, s in enumerate([.012,.021,.026,.037,.044,.051,.065,.079,.093,.12]):
            pos = round((s + U(-.0028,.0028))*size*SR)
            ir[pos] = (.65**(a/4)) * (-1 if a in (2,4,5,7) else 1)
        ir *= .21
        # Smooth out individual high partials in the tail.
        density = rise(t,.065*size)*rise(t[::-1],.15*size)
        for fc, rt, power in [(810,1.92,.51),(1850,1.57,.50),(4810,.91,.24)]:
            h = bands(len(t), (fc,2.3,1))*density*np.exp(-6.91*t/(rt*size))
            ir += power*h/np.linalg.norm(h)
        # Rein in room modes with a smoothed correction curve.
        power = abs(np.fft.rfft(ir,block))**2
        width = round(22*block/SR)
        mean = np.convolve(np.pad(power,width,mode='reflect'),
                           np.full(width*2+1,1/(width*2+1)),mode='valid')
        eq = (1+mean/4)**(-.33)
        # Restore finite support before overlap-add so no pre-echo is
        # moved to a block edge by the circular FFT.
        ir = np.fft.irfft(np.fft.rfft(ir,block)*eq,block)[:len(t)]
        irs.append(np.fft.rfft(soften(ir,.002,.012),block))
    y = np.zeros((len(x)+block,2))
    for i in range(0,len(x),step):
        f = np.fft.rfft(mono[i:i+step],block)
        for c in range(2):
            y[i:i+block,c] += np.fft.irfft(f*irs[c],block)
    if circular:
        y[:len(t)] += y[len(x):len(x)+len(t)]
    return x + wet*y[:len(x)]


# Instruments. Each strike excites a new set of modes and contact noises.
def strings(f, dur, strength, kind):
    keys = kind == 'felt'
    bass = kind == 'bass'
    release = .43 if keys else .24
    t = clock(dur+release)
    out = np.zeros_like(t)
    # Hammer hardness, position of the finger on the string and bridge losses.
    pos = U(.123,.143) if keys else U(.126,.212)
    stiffness = (.00016 if keys else .000065)*(f/330)**.6
    detune = U(-1.5,1.5)
    decay = (1.65 if keys else .84 if bass else .97)*(260/f)**.33
    contact = (.0045 if keys else .0028)*U(.83,1.18)
    bright = (5.45 if keys else 6.3)*(strength+.65)
    for k in range(1, min(22, int(9000/f))+1):
        freq = f*k*np.sqrt(1+stiffness*(k*k-1))*2**(detune/1200)
        a = np.sin(k*np.pi*pos)/np.sin(np.pi*pos)
        a *= U(.85,1.13) * k**(-1.02 if keys else -1.37)
        a *= np.exp(-(k-1)/bright) / (1+(freq/(3650 if keys else 4350))**2)
        if bass:
            a *= (.84 if k == 1 else 1.18)
        if not keys:
            a *= 1+.32*np.exp(-((freq-195)/42)**2)+.19*np.exp(-((freq-400)/100)**2)
        phase = U(-.35,.35) + (0 if keys else np.pi/2)
        loss = (1+.21*(k-1)**1.09)*U(.92,1.12)/decay
        if keys:
            # Two slightly unequal unisons and fast/slow soundboard coupling.
            osc = .62*np.sin(TAU*freq*t+phase)+.38*np.sin(TAU*freq*U(1.0005,1.00168)*t+phase)
            env = .68*np.exp(-loss*t)+.32*np.exp(-loss*4.1*t)
        else:
            osc = np.sin(TAU*freq*(t+.00032*(1-np.exp(-t/.044)))+phase)
            env = np.exp(-loss*t)
        out += a*osc*env
    # Fingertip, hammer felt and action; no fixed recording hidden under notes.
    q = clock(.14)
    if keys:
        noise = bands(len(q),(360,1.75,1),(1080,1.5,.38),(3400,1.35,.265))
        out[:len(q)] += .14*noise*np.exp(-q/.029)
    else:
        noise = bands(len(q),(740,2.4,.82),(3400,1.43,.52),(6800,1,.09))
        out[:len(q)] += .109*noise*np.exp(-q/.017)+.142*np.sin(TAU*103*q)*np.exp(-q/.031)
    if keys:
        # A faint undamped segment beyond the bridge. Both its pitch and the
        # felt contact vary with register, without another pitched attack.
        duplex = 6.093*f
        out += (.039*np.sin(TAU*duplex*t)+.022*np.sin(TAU*duplex*1.492*t))*np.exp(-t/.175)
        r = round(dur*SR)
        out[r:r+len(q)] += noise[::-1]*.021*rise(q,.008)*np.exp(-q/.035)
    elif bass:
        # The short hollow knock of the fingerboard and the air mode inside
        # the bass have fixed resonances regardless of where the string stops.
        out[:len(q)] += .078*np.sin(TAU*85*q)*np.exp(-q/.033)
        out[:len(q)] += .068*np.sin(TAU*612*q)*np.exp(-q/.021)
    out *= np.exp(-np.maximum(t-dur,0)*6/release)
    return soften(out,contact,release*.49)*strength


def singing(f, dur, strength, kind, slur):
    """Air jet and bow have different harmonic spectra, articulation and vibrato."""
    wind = kind == 'flute'
    tail = .14 if wind else .31
    t = clock(dur+tail)
    att = (.044 if slur else .079) if wind else (.145 if slur else .249)
    att = min(dur*.57,att*U(.84,1.22))
    swell = U(.32,.71)
    arch = np.interp(t,[0,dur*swell,dur,dur+tail],[.79,1.07,.72,.48])
    env = rise(t,att)*arch*rise(t[::-1],tail+dur*(.05 if slur else .145))
    y = np.zeros_like(t)
    for player in range(1 if wind else 3):
        wobble = np.sin(TAU*(U(4.68,5.48)*t+.042*wander(t,3))+U(0,TAU))
        cents = U(-2,2) + wander(t,5)*2.2 + (6 if wind else 12)*wobble*rise(t,.38)
        cents -= U(7,19)*np.exp(-t/.058)
        if not wind:
            cents += (player-1)*4
        if wind:
            # The pressure tapers with the pitch, with less scoop on a slur.
            cents += 13*(arch-1) + (6 if slur else 0)*np.exp(-t/.058)
            cents -= 12*rise(t-dur,.14)
        phi = np.cumsum(TAU*f/SR*2**(cents/1200))
        breath = arch+.026*wander(t,13)+.028*wobble*rise(t,.3)
        for k in range(1,7 if wind else min(30,int(7800/f))):
            if wind:
                a = [0,.9,.345,.17,.081,.041,.022][k]
                if k>1:
                    a *= 1+.29*np.exp(-t/.056)+.11*np.sin(t*TAU*3+k)
            else:
                freq = f*k
                body = .65+.66*np.exp(-((freq-475)/175)**2)+.95*np.exp(-((freq-2550)/730)**2)
                a = .45*body/k**1.01/(1+(freq/4450)**3)
            y += a*U(.8,1.15)*breath**min(k,3)*np.sin(k*phi+U(0,TAU))
    noise = bands(len(t),(f*1.02,.36,1),(f*2,.32,.41),(2050,1.6,.31),(5200,1.2,.12))
    if wind:
        # Turbulence follows the oscillating jet, with a little unpitched air
        # leading the tone on tongued entries.
        y += noise*(.084+.032*np.sin(phi)+(.095 if slur else .19)*np.exp(-t/att))
        env = np.sqrt(env)
        env *= rise(t[::-1],.053)
    else:
        y += noise*(.038+.032*np.exp(-t/att))
    return strength*y*env


# Bass and individually voiced inner strings, low to high. The top string is
# sometimes left unplayed, particularly under the first statement of the tune.
VOICES = {
    'G':'G2 D3 B3 D4 E4', 'G9':'G2 D3 A3 B3 F#4', 'CE':'E2 C3 G3 B3 D4',
    'GD':'D2 B2 G3 B3 D4', 'AD':'D2 A2 G3 C4 E4', 'D':'D2 A2 F#3 C4 E4',
    'Bm':'B2 F#3 A3 D4 F#4', 'Em':'E2 B2 G3 B3 D4', 'Am':'A2 E3 G3 C4 E4',
    'C':'C3 E3 G3 B3 D4', 'Cm':'C3 Eb3 G3 A3 D4', 'GB':'B2 D3 G3 A3 D4',
    'A':'A2 E3 G3 B3 C#4', 'F':'F2 C3 A3 C4 E4', 'DF':'F#2 D3 A3 D4 E4',
    'B':'B2 F#3 A3 C4 D#4', 'EC':'C#3 E3 G3 B3 E4', 'E':'E2 B2 G#3 D4 F#4',
    'AC':'C3 E3 A3 C4 G4', 'G7':'G2 D3 F3 B3 D4', 'Bb':'Bb2 F3 A3 D4 F4',
    'Dm':'D2 A2 F3 A3 C4', 'FD':'D2 A2 F#3 A3 D4'
}
# Attack in half-beats, note, length in half-beats. + accents, - lights.
# Notes can be tied over the next bar. A dash alone is a bar of listening.
SHOP = [
    ('G', '1D4:1 2G4:1.52 3.5B4:1 4.5A4:2.3'),
    ('CE','1E4:2.7 4D4:1.4-'),
    ('GB','0B3:1.6 2D4:1 3F#4:1 4G4:2.2'),
    ('AD','1A4:2.75 4.5E4:1-'),
    ('Bm','0D4:1.1 1F#4:1 2B4:2 4A4:1 5F#4:1-'),
    ('Em','0G4:3.45 4D4:1-'),
    ('Am','1C4:1 2E4:1.7 4B3:1-'),
    ('D','0A3:3.3'),
    # Let the high strings of the guitar answer, with plenty of room after.
    ('G9','-'), ('CE','3G3:1 4B3:2'),
    ('F','0C4:1.7 2A3:2.6 5G3:1-'), ('AD','0D4:3.2'),
    ('C','1G4:1 2B4:1.6 4D5:2.7'), ('Bm','1A4:2 3F#4:1 4D4:1.5'),
    ('Am','1E4:2 3G4:1 4B4:2.6'), ('B','1A4:1.6 3F#4:1 4D#4:1.3'),
    ('Em','0E4:3.5 4B3:1 5D4:1-'), ('A','0E4:1.6 2C#4:2.9'),
    ('AC','0C4:1.5 2B3:1 3A3:1 4G3:1.5'), ('D','1A3:3.25'),
    ('G','1D4:1 2G4:1.6 3.5B4:1 4.5A4:2.2'), ('CE','1E4:3.4'),
    ('GB','2D4:1 3G4:1 4A4:1 5B4:1'), ('E','0G#4:3.5 4E4:1.4-'),
    ('Am','1C5:2 3B4:1 4A4:2.1'), ('Cm','1G4:2.6 4Eb4:1.7'),
    ('GD','0D4:2 2B3:1.5 4G3:1-'), ('AD','0A3:3'),
    ('Em','-'), ('Bm','-'), ('C','2B3:1 3D4:1 4E4:2.5-'),
    ('Cm','1Eb4:2.8 4D4:1.1-'), ('GB','0B3:3 4D4:1'),
    ('Am','0E4:2 2C4:1 3B3:1 4G3:1.4'), ('AD','0A3:2.5'), ('FD','-')
]
OUT = [
    ('C','1D4:1 2G4:1.5 3.5B4:1 4.5A4:2.4'), ('GB','1E4:2.85 4D4:1 5G4:1-'),
    ('Am','0C5:1.65 2B4:1 3A4:1 4E4:1.6'), ('D','0F#4:2.5 3D4:1 4A4:1.75'),
    ('G','0B4:3 3G4:1 4D5:2.9+'), ('DF','1A4:1.75 3F#4:1 4A4:2'),
    ('Em','0G4:3.5 4E4:1 5G4:1'), ('G7','0B4:2 2A4:1 3G4:1 4F4:1.7'),
    ('C','0E4:2.2 3G4:1 4B4:2.7'), ('Cm','1A4:1.7 3G4:1 4Eb4:1.6'),
    ('GB','0D4:1 1G4:1 2B4:1.6 4A4:2.6'), ('E','1G#4:2 3B4:1 4D5:1.6'),
    ('Am','0E5:3.45+ 4D5:1 5C5:1-'), ('D','0A4:2.6 3F#4:1 4D4:1.7'),
    ('G9','1D4:1 2G4:1.5 3.5B4:1 4.5A4:2.3'), ('CE','1E4:2.7 4D4:1.6'),
    ('F','0C5:2 2A4:1 3G4:1 4E4:1.75'), ('AD','0D4:2 2E4:1 3G4:1 4A4:2'),
    ('Bm','0B4:2 2D5:3.7+'), ('Em','0G4:2.5 3B4:1 4A4:1 5G4:1'),
    ('Am','0E4:2 2G4:1 3A4:1 4B4:1.75'), ('D','0A4:3.25 4F#4:1.6'),
    ('G','0G4:4.3'), ('G7','3D4:1- 4F4:1.65-')
]

# The right hand changes the weave under each phrase. A group at a single
# position is rolled from thumb to fingers, not struck all at once.
PICK = [
    '0:1 1:2 2:3 4:2', '0:12 2.5:3 4:2 5:1', '0:1 2:23 3:4 5:2',
    '0:12 3:3 4:4', '0:1 1:3 2:2 3:4 4.5:3', '0:1 2:24 4:3 5:2',
    '0:123 4:2', '1:2 2:4 3:3 4:2 5:1', '0:1 1:2 2:34 4:12 5:3',
    '0:12 1:3 2:4 3:2 4:34 5:1', '0:1234', '0:1 2:3 3:2 4:13'
]
# Independent replies, including the cello descending under the flute.
ANSWERS = [
    (3,'felt','1D3:3 2F#3:2-'),
    (7,'gut','3D4:1 4F#4:1 5A4:1'),
    (8,'gut','0B4:2.7+ 3A4:1 4D4:2'), (9,'gut','0E4:3'),
    (10,'bow','0A3:4'),(11,'bow','0G3:3 3F#3:3'),
    (12,'bow','0E3:5.8'),(13,'bow','0D3:4 4F#3:2'), (14,'bow','0G3:5.5'),
    (15,'bow','0F#3:4 4A3:2'), (16,'bow','0B3:4 4G3:2'), (17,'bow','0E3:4.5'),
    (18,'bow','0E3:3 3G3:2.8'),(19,'bow','0F#3:4.6'),
    (21,'flute','3G4:1 4B4:2'),(22,'flute','0A4:1.65 2G4:3.25'),
    (24,'bow','0E3:4 4A3:2'),(25,'bow','0C4:4 4A3:2'), (26,'bow','0G3:4.6'),
    (28,'felt','1B3:1 2E4:1.5 3.5G4:1 4.5F#4:2.4'),
    (29,'felt','1D4:2 3B3:2'),(34,'gut','3E4:1 4D4:2'),(35,'gut','0A3:3')
]
SKY = [
    (1,'felt','2B3:2 4G3:1'), (3,'felt','0A3:1 1D4:2'),
    (4,'felt','1D4:1 2G4:2 4B4:2'), (5,'felt','1F#4:2 4E4:2'),
    (6,'felt','1G3:1 2B3:1 3D4:1 4G4:2'),(7,'felt','0F4:2 2D4:2'),
    (10,'flute','0B4:1.8 2D5:3'),(11,'flute','0B4:3 4G#4:2'),
    (12,'flute','0A4:3.3 4G4:2'),(13,'flute','0F#4:3.6'),
    (14,'felt','0B3:2 3D4:2'),(15,'felt','2G4:1 3E4:1 4D4:2'),
    (16,'felt','0A3:2 2C4:2 4G3:2'),(17,'felt','2C4:2 4D4:2'),
    (18,'felt','1D4:1 2F#4:1 3B4:1 4A4:2'),(19,'felt','0E4:4.4'),
    (20,'felt','1C4:1 2E4:2 4G4:1.8'),(21,'felt','1C4:1 2D4:3'),
    (22,'felt','1D4:1 2G4:1.5 3.5B4:1 4.5A4:2.3'),(23,'felt','1G4:2.4')
]


def music(open_air):
    score = OUT if open_air else SHOP
    track = np.zeros((round(len(score)*3*BEAT*SR),2))
    dynamics = ([.81,.9,1,.94,.93,1.04,1.12,.82] if open_air else
                [.88,.92,.83,.74,.95,1,.77,.9,1,.76,.82,.7])
    patterns = ([8,4,9,3,5,8,4,2,1,3,8,5,9,6,0,4,9,8,5,4,9,1,2,6] if open_air else
                [0,3,1,6,4,0,5,6,1,11,3,10,2,4,5,0,4,1,7,6,11,3,1,4,5,3,0,6,1,3,2,6,4,0,3,10])

    def play(bar, step, note, length, voice, level, pan, slur=False):
        # A slight lean into beat two and a relaxed last eighth.
        offset = .012*np.sin(step*np.pi/3)+.015*np.sin(step*np.pi/2)**2
        when = (bar*3+step/2)*BEAT + offset + U(-.012,.012)
        gain = level*U(.94,1.06)*dynamics[int(bar)//3]
        freq = hz(note)
        dur = length*BEAT/2
        if voice in ('flute','bow'):
            x = singing(freq,dur,gain,voice,slur)
        else:
            x = strings(freq,dur,gain,voice)
        put(track,when,x,pan+U(-.036,.036))

    def phrase(bar, line, voice, level, pan):
        last = -1
        for item in line.split():
            if item == '-':
                continue
            pitch, length = item.split(':')
            i = next(i for i,c in enumerate(pitch) if c.isalpha())
            at = float(pitch[:i])
            n = float(length.rstrip('+-'))
            weight = 1.12 if length.endswith('+') else .73 if length.endswith('-') else 1
            if voice == 'felt':
                n += .38
            play(bar,at,pitch[i:],n,voice,level*weight*(.89 if n <= 1.45 else 1),pan,last >= at-.18)
            last = at+n

    for bar,(chord,line) in enumerate(score):
        v = VOICES[chord].split()
        wind = bar in (range(0,8) if open_air else range(12,18)) or (open_air and 14 <= bar <= 22)
        phrase(bar,line,'flute' if wind else 'felt',.522 if wind else .7,.17 if wind else .07)
        play(bar,0,v[0],U(3.8,5.6),'bass',.53,-.04)
        if bar in ([1,3,6,10,12,15,17,19,20] if open_air else [4,13,16,22,26,32]):
            play(bar,4,v[1],1.6,'bass',.30,-.04)
        for pluck in PICK[patterns[bar]].split():
            step,group = pluck.split(':')
            for j,index in enumerate(group):
                i = int(index)
                step0 = float(step)+j*U(.035,.067)
                level = [.0,.37,.323,.29,.256][i]
                if wind:
                    level *= .813 if open_air else .91
                if len(group)>1:
                    level *= .86
                if not open_air and bar in (7,8,9,34,35):
                    level *= .68
                play(bar,step0,v[i],min(6.2-step0,U(2.6,4.6)),'gut',level,-.32)
        if open_air:
            # Divisi, with the middle part resting under the piano break.
            play(bar,0,v[1],5.94,'bow',.315,.39)
            if bar not in (0,1,8,9,14,23):
                play(bar,.35,v[2],5.46,'bow',.23,-.47)
            if bar in (4,5,6,7,12,16,17,18,19,20,21,22):
                play(bar,1.55,v[3],4.36,'bow',.205,.52)
        # A quiet trace of a change of position on the fingerboard.
        if bar in (2,6,8,12,14,16,20,24,30,33):
            t = clock(.125)
            x = bands(len(t),(1040,1.35,1),(2980,1.7,.55))
            put(track,3*bar*BEAT-.156,soften(x,.065,.06)*.012,-.36)
    for bar,voice,line in SKY if open_air else ANSWERS:
        level,pan = {'bow':(.345,.35),'gut':(.53,-.32),'felt':(.36 if open_air else .51,.04),
                     'flute':(.225,.24)}[voice]
        phrase(bar,line,voice,level,pan)
    if not open_air:
        # Leave one open guitar string vibrating under the next downbeat.
        play(35,4,'D4',3.25,'gut',.225,-.23)
    loop = room(track,1.24 if open_air else .91,.324 if open_air else .214,True)
    # Begin close to a joint zero crossing just before the first attack.
    # Rotate the entire performance and the room together, without fades.
    search = round(.033*SR)
    edge = np.max(abs(loop[-search:]),axis=1)
    start = np.argmin(np.maximum(edge[:-1],edge[1:]))+1
    return np.roll(loop,search-start,axis=0)


def weighted(x):
    """BS.1770 K weighting at 44.1 kHz, measured in the frequency domain."""
    # Power of the two biquads from the bilinear transform.
    n = 65536
    z = np.exp(-1j*TAU*np.arange(n//2+1)/n)
    h = ((1.53084123-2.650979995*z+1.16907908*z*z)/(1-1.66365511*z+.71259543*z*z)
         * (1-2*z+z*z)/(1-1.98916967*z+.98919904*z*z))
    p = 0
    # Use overlapping, power-complementary windows.
    w = np.sin(np.pi*np.arange(n)/n)
    for i in range(-n//2,len(x),n//2):
        a,b = max(0,i),min(len(x),i+n)
        fx = np.fft.rfft(x[a:b].T*w[a-i:b-i], n)
        p += np.sum(np.abs(fx*h)**2)
    return -.691+10*np.log10(2*p/n/len(x))


def master(x, target):
    x = x * 10**((target-weighted(x))/20)
    # A linked smooth lookahead trim. The guard either side is circular so
    # a transient straddling bar one is treated just like any other.
    stride = 147
    assert len(x)%stride == 0
    peaks = np.max(np.abs(x).reshape(-1,stride*2),axis=1)
    ceiling = np.minimum(1,.744/np.maximum(.001,peaks))
    gain = ceiling.copy()
    for k in range(-10,32):
        gain = np.minimum(gain, np.roll(ceiling,k)
                          + max(abs(k)-2,0)*(.026 if k>0 else .105))
    curve = (np.roll(gain,1)+2*gain+np.roll(gain,-1))*.25
    return x*np.interp(np.arange(len(x)),(np.arange(len(curve))+.5)*stride,curve,
                       period=len(x))[:,None]


def save(path,name,x,target):
    y = master(x,target)
    dither = rand.random(y.shape)-rand.random(y.shape)
    pcm = np.rint(y*32767+dither).astype('<i2')
    with wave.open(str(path/(name+'.wav')),'wb') as w:
        w.setparams((2,2,SR,len(y),'NONE',''))
        w.writeframes(pcm.tobytes())
    print('%-8s %6.2f seconds    %6.2f dBFS peak' % (name,len(y)/SR,20*np.log10(abs(y).max())),flush=True)


def score_to(path):
    meta = {}
    for name,score in [('shop',SHOP),('out',OUT)]:
        x = music(name=='out')
        meta[name] = dict(bpm=BPM,beats_per_bar=3,bars=len(score),seconds=len(x)/SR)
        save(path,name,x,-18)
    (path/'music.json').write_text(json.dumps(meta,indent=2)+'\n')


# Close foley. Contacts drive damped object modes. For longer motions the
# low folds and the high surface fibres move at different rates.
WOOD = [(1,1,1),(1.58,.64,.72),(2.31,.49,.65),(3.86,.3,.3),(5.1,.21,.24),(7.23,.11,.21)]
SOFT = [(1,1,1),(1.47,.66,1),(2.04,.51,.86),(2.75,.23,.77),(4.67,.14,.6)]
GOLD = [(1,1,1),(2.01,.45,.7),(2.72,.19,.61),(4.12,.1,.35),(5.43,.07,.34)]
BELL = [(.503,.32,.8),(1,1,1),(1.009,.31,.84),(1.48,.25,.76),(2.008,.43,.57),
        (2.67,.23,.43),(3.91,.17,.32),(5.27,.09,.27),(6.76,.075,.15)]


class Scene:
    def __init__(self,duration):
        self.x = np.zeros((round(duration*SR),2))

    def add(self,at,x,pan=0):
        count = len(self.x)-round(at*SR)
        if count>0:
            put(self.x,at,x[:count],pan if np.isscalar(pan) else pan[:count])

    def object(self,at,f,vol,decay,modes=WOOD,pan=0,attack=.0012,bend=-.03):
        t = clock(min(decay*7, len(self.x)/SR-at))
        phase = TAU*f*(t+bend*(t+.019*(np.exp(-t/.019)-1)))
        y = sum(a*np.sin(r*phase+U(-.32,.32))*np.exp(-t/(decay*d))
                for r,a,d in modes if r*f < 14000)
        self.add(at,vol*soften(y,attack,.004),pan)

    def rub(self,at,dur,vol,color,peak=.3,pan=0,grain=.23,drift=0):
        # A moving spectral focus as tension builds, then relaxes.
        t = clock(dur)
        u = t/dur
        env = rise(u,peak)*rise(1-u,1-peak)
        env = env**.63*np.clip(1+grain*wander(t,65)+.16*wander(t,212),.12,2)
        lo = bands(len(t),(color*.66,1.56,1),(color*.35,1.45,.68))
        hi = bands(len(t),(color*1.34,1.65,1),(color*2.57,1.31,.27))
        mix = np.clip(.24+.29*env+drift*(u-.5),.025,.9)
        self.add(at,vol*env*(lo*(1-mix)+hi*mix),pan+.24*(u-.5))

    def hit(self,at,vol,color,decay=.008,pan=0):
        t = clock(decay*6)
        x = bands(len(t),(color,1.9,1),(color*.39,1.6,.72))
        self.add(at,vol*x*np.exp(-t/decay)*rise(t,min(.0008,decay*.26)),pan)

    def fold(self,at,vol,pan=0):
        # A low puff of trapped air and the two sides of the fold meeting.
        self.rub(at,.087,vol*.62,384,.34,pan,.16,-.53)
        self.rub(at+.009,.059,vol*.32,1650,.27,pan,.19,-.42)
        self.object(at+.013,287,vol*.42,.017,SOFT,pan,.005,-.24)

    def pad(self,at,vol,f,pan=0):
        self.object(at,f,vol,.021,SOFT,pan,.003,-.245)
        self.hit(at,vol*.49,1370,.011,pan)
        self.hit(at+.006,vol*.49,410,.023,pan)

    def snap(self,at,vol,f,pan=0):
        self.object(at,f,vol,.031,WOOD,pan)
        self.hit(at,vol*.69,2680,.007,pan)
        self.object(at+.002,f*.525,vol*.58,.042,WOOD,pan)

    def note(self,at,note,vol,decay,pan=0):
        # A fingertip on a short brass string, with sympathetic vibration.
        self.object(at,hz(note),vol,decay,[(1,1,1),(2.002,.43,.72),(3.012,.2,.46),
                    (4.03,.12,.27),(6.1,.051,.21)],pan,.009,0)
        self.object(at+.008,hz(note)*1.003,vol*.28,decay*.88,GOLD,-pan,.022,0)
        self.hit(at,.056*vol,2160,.021,pan)

    def finish(self,wet=.089):
        x = room(self.x,.29,wet)
        return soften(x,.00068,min(len(x)/SR*.145,.083))


def frequent():
    a = Scene(.1)
    a.pad(0,.78,315)
    a.rub(0,.071,.167,1820,.22)
    yield 'tap',a.finish(),-27
    for i,(f,g,delay) in enumerate([(1220,.095,.142),(1085,.078,.121),(1380,.106,.154),(1155,.085,.149)]):
        a = Scene(.35)
        a.hit(0,.091,860,.021)
        a.rub(0,.194,.37,f,.23,-.08,.16,.58)
        a.rub(g,.247,.35,f*.72,.4,.06,.21,-.55)
        a.rub(delay-.027,.152,.227,338,.32)
        a.fold(delay,.465,.062)
        a.fold(delay+.063,.184,.14)
        yield 'cloth'+str(i+1),a.finish(),-26.5+.23*(i%2)
    for i,(f,end,fold) in enumerate([(840,.302,.092),(925,.318,.074),(774,.288,.109)]):
        a = Scene(.45)
        a.rub(0,.135,.41,f,.29,.08)
        a.hit(0,.14,650,.018)
        a.rub(fold,.241,.314,1440,.59,-.09,.24,.6)
        a.rub(.191,.219,.277,675,.35,.02)
        a.fold(end-.052,.33)
        a.pad(end,.94,f*.36)
        a.object(end+.022,630,.304,.031,WOOD,.08,.003)
        a.rub(end+.014,.101,.19,968,.28,.12)
        yield 'wear'+str(i+1),a.finish(),-24.8
    a = Scene(.3)
    a.rub(0,.187,.436,1130,.4,-.13,.23,.48)
    a.hit(0,.09,1100)
    a.snap(.118,.58,536,.12)
    a.object(.137,1755,.157,.065,GOLD,.11,bend=0)
    a.snap(.187,.37,398,.2)
    yield 'off',a.finish(),-23.6
    for i,(f,bend) in enumerate([(345,.11),(311,-.125),(371,-.067)]):
        a = Scene(.2)
        a.object(0,f,.58,.054,SOFT,0,.012,bend)
        a.rub(0,.139,.16,755,.34)
        a.rub(.047,.139,.106,1524,.25)
        yield 'word'+str(i+1),a.finish(.044),-29.4


def glad():
    a = Scene(.8)
    a.rub(0,.282,.118,1060,.21)
    a.note(0,'B4',.66,.137,-.15)
    a.note(.108,'E5',.49,.175,.16)
    a.note(.131,'G4',.49,.143,.04)
    a.note(.143,'B5',.125,.118,.21)
    a.add(.075,singing(hz('E4'),.352,.194,'flute',True),-.13)
    return a.finish(.28)


def lift():
    a = Scene(1.8)
    a.rub(0,1.01,.18,549,.26,-.18,.41)
    a.hit(0,.3,820,.07)
    # Braided rope slipping over an eccentric wooden pulley, slowing down.
    for i in range(29):
        at = .012+.018*i+.00049*i*i
        a.hit(at,U(.087,.216),U(970,2060),U(.006,.016),-.24)
        if i%6==0:
            a.object(at,231+U(-26,26),.284,.052,WOOD,-.26)
    for at,f,dur in [(.045,372,.21),(.346,334,.193),(.658,418,.294)]:
        t = clock(dur)
        tension = .93+.102*np.sin(t/dur*4.7)+.012*wander(t,71)
        phi = TAU*f*np.cumsum(tension)/SR
        y = (.18*np.sin(phi)+.104*np.sin(2*phi)+.062*np.sin(3*phi)+.039*np.sin(5*phi))
        grip = np.clip(.61+.48*wander(t,86),.07,1.28)
        y = y*grip+.081*bands(len(t),(f,.6,1),(f*3,1.7,.6))
        a.add(at,soften(y,.048,.079),-.17)
    a.snap(.887,.83,241,.11)
    a.pad(.91,1.1,171)
    a.snap(1.003,.41,387,.22)
    a.rub(.89,.29,.27,722,.48)
    for at,f,v,p in [(1.047,1180,.36,.24),(1.239,1322,.29,.12)]:
        a.hit(at,.22,3840)
        a.object(at,f,v,.159,BELL,p,.002,0)
    return a.finish(.199)


def photo():
    a = Scene(.7)
    a.snap(0,.72,486,-.15)
    a.object(.013,1860,.138,.033,GOLD,-.16)
    a.rub(.016,.154,.28,2210,.42,-.1,.44)
    for i in range(8):
        a.hit(.024+.011*i,.27,3170,.005,-.1)
    a.snap(.117,.76,842,.094)
    a.snap(.133,1,319,.14)
    a.pad(.141,.83,212)
    a.object(.149,2306,.123,.089,BELL,.19,bend=0)
    a.snap(.223,.34,515,.1)
    a.rub(.192,.272,.182,672,.48)
    a.note(.188,'D5',.196,.129,.06)
    return a.finish(.19)


def button():
    a = Scene(.5)
    a.hit(0,.15,2640)
    a.rub(0,.121,.26,1960,.51,-.05,.31,.67)
    a.pad(.075,.35,396)
    a.object(.081,987.77,.44,.092,GOLD,.08,.002,0)
    a.hit(.081,.37,5100,.005,.08)
    a.object(.133,988.85,.212,.083,GOLD,-.07,.002,0)
    a.note(.089,'B4',.242,.096)
    return a.finish(.159)


def gift():
    a = Scene(1.6)
    a.rub(0,.276,.265,1518,.41,-.09,.31,.65)
    a.hit(0,.17,1260,.016)
    a.object(.164,597,.47,.061,WOOD,-.16,.001,-.42)
    a.hit(.167,.36,4100)
    a.pad(.242,.52,275)
    # Two folds of stiff paper and small independent buckles along the creases.
    for at,d,p in [(.265,.324,-.21),(.526,.363,.24)]:
        a.rub(at,d,.249,2090,.36,p,.48,-.32)
        for _ in range(29):
            start = at+d*U(.04,.88)
            a.hit(start,U(.06,.26),U(1990,5400),U(.0018,.009),p+U(-.15,.15))
            a.object(start,U(465,980),U(.068,.147),.009,SOFT,p)
    a.rub(.688,.484,.252,896,.41)
    a.rub(.806,.393,.178,464,.49)
    for j,(n,at,lvl) in enumerate([('D4',.704,.56),('G4',.803,.55),('B4',.947,.463),
                                 ('A4',1.056,.32),('E5',1.193,.29)]):
        a.note(at,n,lvl,.163,(j-2)*.14)
    return a.finish(.231)


def effects_to(path):
    # Keep the foley independent of orchestration edits.
    rand.bit_generator.state = np.random.default_rng(SEED+1).bit_generator.state
    for name,x,target in frequent():
        save(path,name,x,target)
    for fn,target in [(glad,-19.6),(lift,-18.2),(photo,-18.8),(button,-21),(gift,-18.3)]:
        rand.bit_generator.state = np.random.default_rng(SEED+sum(map(ord,fn.__name__))).bit_generator.state
        save(path,fn.__name__,fn(),target)


if __name__ == '__main__':
    start = time.monotonic()
    folder = Path(sys.argv[1] if len(sys.argv)>1 else 'out')
    folder.mkdir(exist_ok=True,parents=True)
    score_to(folder)
    effects_to(folder)
    print('Rendered in %.1f seconds' % (time.monotonic()-start))
