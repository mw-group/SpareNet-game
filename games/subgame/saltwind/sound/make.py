"""Saltwind • Return address. Run with /opt/homebrew/bin/python3 make.py [folder]."""
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import time
import wave

import numpy as np

SR = 44100
TAU = math.tau
FFMPEG = '/opt/homebrew/bin/ffmpeg'
SEED = 786523
rng = np.random.default_rng(SEED)
SCORE = dict(club=dict(bpm=90, beats_per_bar=4, bars=24, seconds=64),
             sky=dict(bpm=67.2, beats_per_bar=4, bars=28, seconds=100))


def clock(seconds):
    return np.arange(round(seconds * SR)) / SR


def sin(cycles):
    return np.sin(TAU * cycles)


def hz(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def curve(t, *xy):
    return np.interp(t, xy[::2], xy[1::2])


def smooth(x):
    u = np.clip(x, 0, 1)
    return u * u * (3 - 2 * u)


def env(t, attack, decay):
    return smooth(t / attack) * np.exp(-t / decay)


def gate(t, attack, release):
    return smooth(t / attack) * smooth((len(t) / SR - t) / release)


def phase(f):
    return np.cumsum(f) / SR


def rms(x):
    return np.sqrt(np.mean(x*x) + 1e-24)


def noise(t, *shape, loop=False):
    """Random phases and amplitudes under a piecewise linear spectral envelope."""
    n = len(t) if loop else 1 << (len(t)-1).bit_length()
    z = np.fft.rfft(rng.standard_normal(n))
    z *= curve(np.fft.rfftfreq(n, 1 / SR), *shape)
    z[0] = 0
    x = np.fft.irfft(z, n)[:len(t)]
    return x / rms(x)


def band(t, lo, hi):
    return noise(t, 0,0, lo*.55,0, lo,1, hi,.88, min(22050,hi*1.7),0)


def mix_at(a, x, start, loop):
    n = len(a)
    if loop:
        start %= n
        left = min(len(x), n-start)
        a[start:start+left] += x[:left]
        if left < len(x):
            a[:len(x)-left] += x[left:]
    else:
        if start < 0:
            x = x[-start:]
            start = 0
        size = min(n-start, len(x))
        if size > 0:
            a[start:start+size] += x[:size]


def convolve(x, ir, loop):
    # Fold the tail into the first bar. All delays and reflections wrap too.
    d = 1 << (len(ir).bit_length()+1)
    h = np.fft.rfft(ir, d)
    y = np.zeros(len(x))
    block = d-len(ir)+1
    for i in range(0, len(x), block):
        w = x[i:i+block]
        z = np.fft.irfft(np.fft.rfft(w,d)*h, d)
        mix_at(y, z[:len(w)+len(ir)-1], i, loop)
    return y


class Room:
    def __init__(self, seconds, loop=False):
        self.dry = np.zeros((round(SR*seconds), 2))
        self.send = np.zeros(len(self.dry))
        self.loop = loop

    def add(self, x, at=0, vol=1, pan=0, wet=.2):
        start = round(at*SR)
        y = x*vol
        for i, side in enumerate((-1, 1)):
            mix_at(self.dry[:,i], y*np.sqrt(1+side*pan), start, self.loop)
        if wet:
            mix_at(self.send, y*wet, start, self.loop)

    def render(self, rt):
        # Two independent room responses. Short wood reflections, a diffuse
        # middle and a darker late field with a longer decay at low frequencies.
        t = clock(rt*1.12)
        for c in range(2):
            ir = np.zeros(len(t))
            for d, a in ((.013,.32),(.022,-.25),(.031,.23),(.048,.16),(.071,-.12)):
                ir[round((d+rng.uniform(-.003,.003))*SR)] = a
            for lo, hi, duration, gain in ((165,2600,1,.68),(2300,7200,.59,.49)):
                x = band(t,lo,hi) * env(np.maximum(0,t-.026), .029, duration*rt/6.91)
                # The instrument sends sit in the densest part of these bands.
                # Keep the direct melody in front of its late field.
                ir += (.51 if self.loop else .83)*gain*x / np.linalg.norm(x)
            self.dry[:,c] += convolve(self.send, ir, self.loop)
        return self.dry


# The keyboard has two strings, a felt knock and a small, slightly
# inharmonic tine. The guitar has a displaced pluck point and wound basses.
def string(kind, note, length, touch):
    bass, piano = kind=='bass', kind=='keys'
    f = hz(note+rng.normal(0,.014))
    t = clock(length + (.28 if piano else .14))
    attack = .009 if bass else .0045 if piano else .0028
    release = .26 if piano else .126
    bend = .14 if bass else .045 if piano else .092
    p = f * (t + bend*.0031*(1-np.exp(-27*t)))
    p += .00013*f*sin(t*4.65)*smooth((t-.18)*2) * (not piano)
    if piano:
        strengths = [1,.49,.285,.149,.111,.096,.061,.045,.032,.021,.013]
        stretch, decay = .00016, 2.65
    elif bass:
        strengths = [.82,1,.51,.29,.16,.18,.098,.13,.06,.035,.025,.018]
        stretch, decay = .00007, 1.37
    else:
        strengths = [1,.81,.51,.38,.25,.21,.18,.135,.09,.088,.074,.045,.042,.03,.02,.018]
        stretch, decay = .000038, 1.82
    y = np.zeros_like(t)
    pick = rng.uniform(.145,.243)
    detune = rng.uniform(.0011,.0027)
    for k, a in enumerate(strengths, 1):
        if f*k > 13500:
            break
        if not (bass or piano):
            a *= (.13+abs(sin(k*pick/2))) * (1.28 if k==1 else 1)
            a *= 1+.27*np.exp(-((k*f-204)/45)**2)+.12*np.exp(-((k*f-463)/58)**2)
        a *= (1+.18*(touch-1)*min(4,k-1)) * rng.uniform(.94,1.06)
        q = k*p*np.sqrt(1+stretch*k*k) + rng.uniform(-.11,.11)
        tone = sin(q)
        if piano:
            tone = .66*tone+.34*sin(q+detune*f*k*t+.062)
        rate = (1+.156*(k-1)**1.34)*((f/260)**.22)/decay
        y += a*tone * (.72*np.exp(-t*rate)+.28*np.exp(-t*rate*5.4))
    y *= gate(t, attack, release)
    u = t[:round(.105*SR)]
    y[:len(u)] += (.108*band(u,135,610)+(.018 if piano else .056)*band(u,1150,5100))*env(u,.0017,.014)
    if piano:
        # A short duplex string ring above the hammer and the dampers
        # falling back onto the soundboard as the key comes up.
        y[:len(u)] += touch*(.064*sin(5.046*f*u)+.041*sin(7.18*f*u))*env(u,.0013,.021)
        y[-len(u):] += .016*band(u,180,830)*env(u,.006,.015)
    elif not bass:
        # Quiet fret motion, with a spectral notch at the bridge.
        y[:len(u)] += .034*band(u,2370,6900)*env(u,.006,.019)
    return y*touch*(.79 if bass else 1 if piano else 1.06)


def reed(note, length, touch, scoop=.18):
    # Air at the lip, a hollow bore and a late, hand-shaped vibrato.
    t = clock(length+.24)
    f = hz(note)
    arc = sin(.5*t/t[-1])
    breath = gate(t,rng.uniform(.048,.087),.235) * (.75+.245*arc+.054*sin(2.2*t)+.028*sin(6.1*t))
    vib = (sin(t*rng.uniform(4.72,5.24)+.08*sin(t*2.14))*.085*smooth((t-.14)/.48))
    pitch = vib + .016*band(t,8,23) - scoop*np.exp(-t*32) - .092*smooth((t-length)/.19) + .018*sin(t*1.68)
    p = phase(f*2**(pitch/12))
    y = sin(p)+(.25+.14*breath)*sin(2*p+.12)+.215*sin(3*p+.26)+.065*sin(4*p)+.046*sin(5*p)
    y += (.046+.031*(1-arc))*band(t, f*1.14, f*4.2)*(.82+.3*sin(p))
    y += .028*band(t,3170,5710)*(.7+.33*sin(p))
    y += .047*arc*sin(6*p+.16)
    y += .19*band(t,540,4100)*np.exp(-27*t)
    return y*breath*touch


def bow(note, length, rise):
    t = clock(length+.75)
    y = np.zeros_like(t)
    f = hz(note)
    for i in (-1,0,1):
        rate = rng.uniform(4.1,5.2)
        q = phase(f*(1+i*.003+.0027*sin(t*rate+sin(t*.47)*.22)+.0018*sin(t*.51+i*.21)))
        q += rng.random()
        y += sin(q)+.38*sin(2*q)+.226*sin(3*q)+.11*sin(4*q)+.052*sin(5*q)+.029*sin(7*q)
    y += .056*band(t,420,2600)
    return y*.57*gate(t,rise,1.12)*(.89+.11*sin(t*.43))


# Bass, plus close fingerings from the A string upwards. The top two
# voices often stay put over the changing bass.
CHORDS = {
    'D': (38,[54,57,59,64]), 'F/c': (37,[52,57,61,66]),
    'Bm': (35,[54,57,61,62]), 'As': (33,[52,55,59,62]),
    'A': (33,[52,55,59,61]), 'G': (31,[50,57,59,66]),
    'D/f': (30,[50,57,62,64]), 'Em': (40,[52,55,59,66]),
    'Fm': (30,[52,57,61,68]), 'B/d': (38,[54,57,59,61]),
    'G/bb': (34,[52,55,58,62]), 'F/a': (34,[52,54,61,66]),
    'Am': (33,[52,55,60,64]), 'D7': (38,[54,57,60,64]),
    'Gm': (31,[52,55,58,62]), 'D/a': (33,[54,57,62,64]),

    'Dend': (38,[50,54,59,64])
}
A = ['D','F/c','Bm','As A','G','D/f','Em','As A']
B = ['Bm','Fm','G','D/f','Em','B/d','G/bb','As A']
HOME = ['D','F/a','Bm','Am D7','G','Gm','D/a A','Dend']
# Each gesture is (beat, MIDI key, held beats, touch). Rests are part
# of the tune, especially the breath after the rising fifth.
LETTER = [
    [(0,69,.72,.86),(.78,76,1.04,1.04),(2,74,.54,.81),(2.72,78,1.34,1)],
    [(.41,76,.85,.86),(1.55,73,.52,.8),(2.24,69,1.26,.78)],
    [(.45,66,.46,.74),(1,69,.61,.86),(1.73,73,.8,.98),(2.63,71,1.44,.83)],
    [(1,64,1.45,.69)],
    [(0,71,.68,.85),(.77,78,.88,1),(1.8,76,.68,.79),(2.65,74,1.44,.92)],
    [(.46,69,.75,.88),(1.55,66,.46,.8),(2.17,64,1.14,.72)],
    [(.23,67,.67,.77),(1,71,.58,.87),(1.72,78,.93,1),(2.87,76,.93,.91)],
    [(.29,74,.63,.78),(1.12,71,.74,.77),(2.16,73,1.12,.84)]
]
OVERLOOK = [
    [(.5,78,.76,.87),(1.36,81,1.57,1),(3.22,78,.57,.76)],
    [(0,76,1.75,.86),(2.1,73,.97,.74)],
    [(.75,71,.54,.84),(1.4,74,.46,.87),(2.05,78,1.73,.95)],
    [(.2,76,.71,.81),(1,74,1.72,.88)],
    [(0,67,.72,.74),(.8,74,1.09,.88),(2,73,.46,.77),(2.64,71,1.6,.84)],
    [(.54,69,1.15,.78),(2,66,1.05,.71)],
    [(.2,64,.51,.77),(.82,67,.84,.81),(1.8,70,.68,.85),(2.64,74,1.72,.96)],
    [(.57,73,.89,.78),(1.7,71,.53,.76),(2.45,69,.98,.73)]
]
RETURN = LETTER[:1]+[
    [(.41,76,.85,.86),(1.55,73,.52,.8),(2.24,70,1.26,.78)],
    [(0,71,.72,.87),(.78,78,1.08,.96),(2,76,.53,.8),(2.72,74,1.3,.89)],
    [(.42,72,.64,.78),(1.18,69,.62,.72),(2,66,1.17,.84),(3.36,69,.47,.7)],
    [(0,71,.68,.86),(.78,78,.88,1.03),(1.81,76,.7,.85),(2.68,74,1.2,.95)],
    [(.19,70,.93,.85),(1.42,67,1.25,.74)],
    [(0,69,.64,.78),(.78,76,.97,.99),(2,73,.83,.85),(3.07,69,.54,.77)],
    [(0,74,2.7,.91)]
]


def brush(room, at, weight, pan, kind):
    t = clock(.38)
    if kind=='foot':
        x = (sin(78*t-.65*np.exp(-75*t))+.27*sin(154*t))*env(t,.004,.061)
        x += .087*band(t,100,450)*env(t,.003,.027)
    elif kind=='rim':
        x = (.52*sin(416*t)+.49*sin(930*t)+.29*sin(1253*t))*env(t,.001,.021)
        x += .45*band(t,800,4500)*env(t,.001,.013)
    elif kind=='swish':
        x = (.53*band(t,510,1900)+.6*band(t,2000,5700))*gate(t,.097,.254)
    else:
        x = (band(t,4200,9200)+.26*band(t,1100,3800))*env(t,.009,.039)
    room.add(x, at, weight, pan, .25)


def music(name):
    sky = name=='sky'
    score = SCORE[name]
    beat = 60/score['bpm']
    room = Room(score['seconds'], True)
    if sky:
        harmony = ['D','G','D/f','As']+A+B+HOME
    else:
        harmony = A+B+HOME

    # Lean into the bridge and sit back at the two cadences. This shifts
    # the entire ensemble together without changing the number of frames.
    def at(bar, b):
        pos = (bar*4+b) % (4*len(harmony))
        return pos*beat + (.024 if sky else .035)*sin(pos/16)*sin(pos/(4*len(harmony)))

    def play(kind, bar, b, note, length, power, pan, wet, touch=.9):
        jitter = rng.normal(0,.006 if kind=='bass' else .009)
        x = (reed(note, length*beat, touch) if kind=='reed' else
             string(kind, note, length*beat, touch))
        room.add(x, at(bar,b)+jitter, power*rng.uniform(.96,1.04),pan,wet)

    for i, symbols in enumerate(harmony):
        parts = symbols.split()
        for j, sym in enumerate(parts):
            root, v = CHORDS[sym]
            start, span = j*2, 4/len(parts)
            if sky:
                # The bass leaves the middle distance completely open for four bars.
                if i not in (1,3,13,14,15,16,27):
                    play('bass',i,start+.023,root,span*.89,.235,0,.19,.77)
                for k in (0,1,3):
                    if k==1 and i%4==3:
                        continue
                    pitch = v[k]-(12 if k==0 and v[k]>=52 else 0)
                    x = bow(pitch, span*beat, rng.uniform(.61,1.41))
                    room.add(x, at(i,start)-.36,.087 if 11<=i<=18 else .063,[-.53,.46,0,.24][k],.66)
                # Alternating finger and hammer, with empty beats between them.
                pattern = [[(0,1),(.73,2),(2.5,3)],[(.54,0),(1.48,3)],
                           [(0,0),(1,2),(1.72,3),(3.4,1)],[(.26,1),(2,2)]][i%4]
                if i in (6,10,15,22,25):
                    pattern = [(0,0)]
                for pos,k in pattern:
                    if pos < span:
                        play('nylon' if i%3!=1 else 'keys',i,start+pos,v[k],
                             min(span-pos+.18,2.36),.218,-.34,.61,rng.uniform(.65,.93))
                if i%4 in (0,2):
                    play('keys',i,start,root+12,span*.97,.21,.21,.51,.73)
            else:
                play('bass',i,start,root,span*.42 if span==4 else 1.54,.36,-.04,.13,.91)
                if span==4 and i!=23:
                    other = root+(7 if root<38 else -5)
                    if sym in ('F/c','D/f','B/d','G/bb'):
                        other = v[0]-12
                    play('bass',i,2.06,other,1.14,.288,-.04,.14,.81)
                    if i%4==2:
                        target = CHORDS[harmony[i+1].split()[0]][0]
                        play('bass',i,3.48,target+1,.39,.215,0,.17,.71)
                # Thumb and brushed upstrokes, sometimes anticipating beat four.
                pat = [(0,[0,1,2],.77),(.83,[3,2],.51),(1.61,[1,2,3],.62),
                       (2.51,[0,1],.47),(3.04,[3,2,1],.57)]
                if i%3==1 or 8<=i<12:
                    pat = [(.06,[0,1,2,3],1.29),(1.56,[2,1],.54),(2.1,[0],1.42),(2.83,[1,3],.79)]
                if i in (3,7,15):
                    pat = [(0,[0,1],1.35),(.56,[3],.53),(1.08,[2],.84)]
                if i in (12,13,14):
                    pat = [(0,[0,1],1.8),(.58,[2],1.21),(1.45,[3],1.5),
                           (2.59,[1,2],.63),(3.47,[0],.45)]
                if i in (18,20,21):
                    pat = [(0,[0,1,2],.93),(1.12,[2,3],.38),(1.62,[1],.36),
                           (2.08,[0,2],.46),(2.69,[1,3],1.12)]
                if i==23:
                    pat = [(0,[0,1,2,3],2.7),(2.68,[1],.73),(3.27,[2],.65)]
                for pos, keys, dur in pat:
                    if pos>=span:
                        continue
                    for order,k in enumerate(keys):
                        play('nylon',i,start+pos+order*.021,v[k],min(span-pos,dur),.206,-.38,.28,
                             rng.uniform(.7,.91) if pos else .95)
                for k in (0,2):
                    play('keys',i,start+.064+k*.024,v[k],span*.67,.147,.39,.3,.74)
        if not sky and i!=23:
            if i in (7,15,21):
                brush(room,at(i,3.22),.033,.28,'swish')
                brush(room,at(i,3.6),.036,-.14,'rim')
            for k in range(4):
                when = at(i,k)
                if k%2==0:
                    brush(room,when,.159 if not k else .112,.01,'foot')
                else:
                    if i not in (12,13,14,15):
                        brush(room,when+.016,.064,.24,'rim')
                    brush(room,when-.072,.025,.34,'swish')
                if 12<=i<15:
                    continue
                for offset,vol in ((.026,.019),(.557,.029)):
                    if not (k==3 and i%4==3):
                        brush(room,when+offset*beat+rng.normal(0,.01),vol*rng.uniform(.76,1.15),-.24,'sand')

    def line(first, phrases, kind, gain, wet, delay=0, transpose=0):
        for i,bar in enumerate(phrases):
            for b,n,d,a in bar:
                play(kind, first+i, b+delay, n+transpose, d, gain, .105 if kind=='reed' else -.065, wet, a)

    if sky:
        line(0,[[(.38,69,1.9,.77),(2.65,76,2.14,.82)],[],[(.1,74,2.36,.69)]],'keys',.35,.74)
        line(4,LETTER[:4],'reed',.29,.64)
        # The plane banks out of the theme. Guitar echoes just the opening fifth.
        line(7,[[(2.04,57,.66,.67),(2.83,64,1.27,.76)]],'nylon',.236,.61)
        line(8,LETTER[4:],'keys',.429,.62)
        line(12,[[],[(1,61,1.5,.7)],[(.32,62,2,.8),(2.63,69,2.26,.77)]],'nylon',.285,.74)
        line(16,OVERLOOK[4:],'keys',.356,.73)
        line(20,RETURN[:3],'keys',.414,.62)
        line(23,RETURN[3:],'reed',.274,.68)
        line(27,[[(.21,66,1.84,.63),(1.56,69,1.92,.59)]],'keys',.25,.75)
    else:
        line(0,LETTER,'keys',.564,.32)
        line(3,[[(2.05,64,.46,.65),(2.68,66,.44,.72),(3.28,69,.5,.82)]],'reed',.25,.36)
        line(8,OVERLOOK,'reed',.401,.39)
        # A low piano answer in the two breaths of the middle eight.
        line(9,[[(2.79,61,.53,.63),(3.51,64,.42,.75)],
                [(0,66,1.26,.71)]],'keys',.299,.31)
        line(13,[[(2.78,62,.46,.69),(3.36,61,.5,.62)],
                 [(0,58,1.4,.74)]],'keys',.274,.33)
        line(16,RETURN,'keys',.55,.33)
        line(20,RETURN[4:],'reed',.184,.43,.052,-12)
        for i,n in ((1,64),(5,62),(9,69),(11,66),(13,62),(21,62)):
            play('nylon',i,3.47,n,.54,.24,.37,.28)
    return room.render(3.25 if sky else 1.49)


def measure(x):
    # Use the same reference meter for the score and the true peak guard.
    run = subprocess.run([FFMPEG, '-hide_banner','-nostats','-f','f32le','-ar',str(SR),
                          '-ac','2','-i','pipe:0','-af','ebur128=peak=true:framelog=verbose',
                          '-f','null','-'],input=x.astype('<f4').tobytes(),
                         stderr=subprocess.PIPE,check=True)
    summary = run.stderr.decode().split('Summary:')[-1]
    return [float(re.search(tag + r':\s+([-\d.]+)',summary)[1]) for tag in ('I','Peak')]


def momentary(x):
    # Maximum 400 ms K-weighted loudness, with silence to complete short cues.
    size = 1 << (len(x)+2048-1).bit_length()
    z = np.exp(-1j*TAU*np.fft.rfftfreq(size))
    h = ((1.53084123-2.650979995*z+1.169079079*z*z)/(1-1.663655113*z+.712595429*z*z)
         *(1-2*z+z*z)/(1-1.989169673*z+.989199036*z*z))
    y = np.fft.irfft(np.fft.rfft(x, size, axis=0)*h[:,None],size,axis=0)
    s = np.cumsum(np.sum(y*y,axis=1))
    w = round(.4*SR)
    return -.691+10*np.log10((s[-1] if len(s)<=w else np.max(s[w:]-s[:-w]))/w)


def export(folder, name, x, target):
    music_file = name in SCORE
    if not music_file:
        # Keep the slowest part of the prop run-down and the asymmetric
        # reed waveshaper from spending headroom on inaudible pressure.
        n = len(x)
        f = np.fft.rfftfreq(n, 1/SR)
        shelf = smooth((f-12)/27)
        x = np.fft.irfft(np.fft.rfft(x,axis=0)*shelf[:,None],n,axis=0)
    if name not in ('engine','wind','rain') and not music_file:
        t = np.arange(len(x))/SR
        x *= gate(t,.00085,min(.087,t[-1]*.16))[:,None]
    # Catch the tip of transients smoothly, well before quantization.
    level = measure(x)[0] if music_file else momentary(x)
    x *= 10**((target-level)/20)
    x = .87*np.tanh(x/.87)
    lu, peak = measure(x)
    level = lu if music_file else momentary(x)
    metric = 'LUFS-I' if music_file else 'LUFS-M'
    trim = min(target-level, -1.95-peak)
    x *= 10**(trim/20)
    q = np.round(x*32767 + rng.random(x.shape)-rng.random(x.shape)).astype('<i2')
    with wave.open(str(folder/(name+'.wav')), 'wb') as out:
        out.setparams((2,2,SR,0,'NONE',''))
        out.writeframes(q.tobytes())
    print(f'{name:9} {level+trim:6.1f} {metric}   {peak+trim:5.1f} dBTP   trim {trim:+4.1f}',flush=True)


def cabin():
    t = clock(2)
    def flutter():
        return noise(t,0,0,2,.22,6,1,11,.21,20,0,loop=True)
    # 2340 rpm, 4 cylinders, two ignitions and two blade passes per turn.
    # Tiny angular errors and cycle-to-cycle changes are themselves periodic.
    crank = 39*t + .007*flutter()+.0016*noise(t,0,0,15,1,35,0,loop=True)
    firing = 2*crank
    block = np.zeros(len(t))
    for k,a in enumerate([.79,.63,.55,.42,.29,.243,.134,.113,.084,.061,.032,.026,.015],1):
        block += a*sin(firing*k+.039*k**1.48)* (1+(.024+.004*k)*flutter())
    block += .2*sin(crank) + .145*sin(crank*3+.32)+.082*sin(crank*5+.21)
    block += .076*sin(3.5*crank+.22)+.055*sin(crank*5.5)
    block = 1.48*np.tanh(block*.83)
    block += .12*sin(firing-.25)+.09*sin(2*firing+.13)
    # Midrange induction rasp and vibration of the cabin skin carry
    # the blade rate on small speakers even without its fundamental.
    skin = noise(t,0,0,251,0,415,1,538,.92,920,.27,1550,0,loop=True)
    block += .283*skin*(1+.48*sin(firing+.15)+.19*sin(crank*4))
    def rush():
        blades = noise(t,0,0,51,.09,123,1,340,.52,590,.33,1200,.12,3100,0,loop=True)
        valve = noise(t,0,0,435,.1,780,1,1230,.48,3200,.1,4600,0,loop=True)
        return (.294*blades*(1+.32*sin(firing+.16)) +
                .118*valve*(1+.36*sin(firing-.28)+.13*sin(4*firing)))
    block += rush()*.72
    return np.column_stack([block+.73*rush() for _ in range(2)])


def weather(rain):
    t = clock(4)
    def layer():
        if not rain:
            # Pressure on the windscreen and the finer hiss at a window seal.
            air = noise(t,0,0,38,.07,88,.86,175,1,310,.71,630,.375,
                        1300,.163,2850,.07,5100,.018,9400,0,loop=True)
            seal = noise(t,0,0,420,.024,830,.49,1430,1,3500,.41,8100,0,loop=True)
            eddy = noise(t,0,0,1,.23,4,1,12,0,loop=True)
            return air*(1+.043*eddy)+.16*seal*(1-.062*eddy)
        mist = noise(t,0,0,310,.13,920,.85,2000,.78,5300,.53,9700,.22,14600,0,loop=True)
        cover = noise(t,0,0,190,.58,470,1,980,.6,1650,0,loop=True)
        x = .32*mist+.27*cover
        # Many quiet impacts on perspex. No one drop marks the beat of the loop.
        u = clock(.047)
        for i in range(24):
            f = rng.uniform(660,3850)
            d = rng.uniform(.0014,.0044)
            hit = (sin(f*u+.16*(1-np.exp(-u*1250)))+.47*sin(1.79*f*u))*env(u,.00031,d)
            hit += .85*band(u,1500,7100)*env(u,.0002,.0012)
            for start in rng.integers(0,len(t),size=152):
                mix_at(x,hit*rng.uniform(.135,.81),int(start),True)
        return x
    center = layer()*(.67 if rain else 1.17)
    return np.column_stack([center+layer() for _ in range(2)])


def knock(r, at, amp, f, seconds, pan=0, hardness=.5):
    t = clock(seconds)
    y = np.zeros_like(t)
    for k,a,d in ((1,1,.22),(1.61,.51,.16),(2.68,.33,.135),(4.17,.27,.064),(6.37,.16,.083)):
        y += a*sin(t*f*k-.052*np.exp(-t*320))*env(t,.00063,d*seconds)
    y += hardness*band(t,410,6100)*env(t,.00045,.037*seconds)
    y += .39*band(t,100,980)*env(t,.001,.096*seconds)
    r.add(y*gate(t,.0007,.013),at,amp,pan,.165)


def spray(r, at, length, amp, lo, hi, attack, decay, pan=0, wet=.17):
    t = clock(length)
    x = band(t,lo,hi)*env(t,attack,decay)*gate(t,.0007,min(.08,length*.28))
    r.add(x,at,amp,pan,wet)


def radio(second):
    r = Room(.35)
    t = clock(.35)
    cut = .237 if second else .267
    shutter = curve(t,0,.45,.006,1,.028,.86,.056,.51,cut-.02,.37,cut,1,cut+.019,.77,.337,0)
    carrier = (band(t,380,2850)+.34*band(t,2100,4290))
    flutter = np.clip(1+.54*band(t,50,200),.28,1.55)
    # Band limited, unintelligible hint of voiced air under the squelch.
    f = curve(t,0,137,.079,155,.164,128,cut,109) * (1.16 if second else 1)
    p = phase(f+1.6*sin(t*17))
    voice = np.zeros_like(t)
    for k in range(3,18):
        a = np.exp(-((k*f-(572+121*sin(4*t)))/167)**2)
        a += .56*np.exp(-((k*f-(1324-283*sin(4*t)))/234)**2)
        voice += a*sin(k*p+.18)
    gate_v = curve(t,.03,0,.058,.85,.089,1,.139,.17,.17,.83,cut,.16,cut+.01,0)
    x = .43*carrier*shutter*flutter + .69*voice*gate_v
    r.add(np.tanh(x*1.33),0,.93,-.12,.024)
    for pos in (0,.017,cut,cut+.034):
        spray(r,pos,.039,1.16,650,3320,.0006,.005)
    return r.render(.17)


def flaps():
    r = Room(.7)
    knock(r,0,.59,248,.105,-.14)
    t = clock(.56)
    speed = curve(t,0,0,.078,.94,.16,1,.48,.9,.56,.16)
    motor = phase(115+speed*156+2.7*sin(21*t))
    x = .42*sin(motor)+.28*sin(motor*2)+.13*sin(motor*4)+.092*sin(motor*7)
    x += .33*band(t,276,1440)+.21*band(t,1180,3400)
    x *= .83+.15*sin(motor/8)+.072*sin(motor/3)
    r.add(x*gate(t,.055,.058),.024,.76,-.08)
    for pos in (.113,.184,.253,.319,.386,.46,.537):
        knock(r,pos,.173,318,.047,.19,.63)
    knock(r,.564,.69,152,.136,.12)
    knock(r,.596,.42,324,.095,-.12)
    return r.render(.39)


def stall():
    # A continuous, rasping suction reed. Its sharp onset and slightly
    # unstable pitch separate it from the pitched confirmation sounds.
    r = Room(.5)
    t = clock(.5)
    f = 918 - 216*np.exp(-t*93) + 9*sin(32*t)+3.6*band(t,18,65)-122*smooth((t-.429)/.07)
    p = phase(f)
    x = np.tanh(1.69*(sin(p)+.5*sin(2*p+.17)+.24*sin(3*p+.25)+.08*sin(4*p)))
    x *= .87+.083*sin(t*32)+.052*band(t,41,170)
    x += .085*band(t,1100,4150)
    r.add(x*gate(t,.014,.046),0,1,0,.13)
    return r.render(.34)


def tire(second):
    r = Room(.45)
    t = clock(.287)
    v = 1.093 if second else .976
    # Rubber first locks, then spins up and releases the grit.
    f = curve(t,0,470,.043,1124,.107,911,.183,576,.283,359)
    p = phase(v*f*(1+.021*band(t,26,113)+.015*sin(46*t)))
    x = (sin(p)+.35*sin(2*p+.14)+.22*sin(3*p))*(1+.25*band(t,26,194))
    x += .59*band(t,890,3140)
    r.add(x*env(t,.029,.091)*gate(t,.003,.074),.008,.71,.17 if second else -.14)
    knock(r,0,.82,118 if second else 106,.22,0,.24)
    knock(r,.095 if second else .132,.39,143,.21,.21,.13)
    spray(r,.013,.431,.58,81,554,.049,.146)
    spray(r,.006,.291,.258,1350,4500,.014,.061,-.25)
    return r.render(.43)


def thump():
    r = Room(.55)
    t = clock(.55)
    p = phase(53+112*np.exp(-38*t))
    r.add((sin(p)+.42*sin(2*p))*env(t,.004,.106),0,1.21)
    knock(r,0,1,132,.35,.12,.32)
    knock(r,.047,.56,209,.21,-.25)
    knock(r,.176,.45,122,.29,-.23,.27)
    spray(r,0,.35,.65,74,525,.007,.088)
    # Undercarriage transmitting the jolt into the dash.
    knock(r,.012,.59,379,.173,-.14,.29)
    spray(r,.028,.22,.34,265,970,.007,.065,.14)
    for at in (.027,.088,.124,.226,.262):
        knock(r,at,.19,417,.085,.34,.83)
    return r.render(.57)


def stop():
    r = Room(1.3)
    t = clock(1.09)
    f = curve(t,0,57,.216,49,.42,35,.63,21,.88,11,1.09,3)
    p = phase(f+.71*sin(t*6))
    body = (sin(p)+.71*sin(p*2)+.48*sin(p*3)+.39*sin(p*5)+.27*sin(p*7))
    body += (.51*band(t,80,540)+.17*band(t,370,1240))*(1+.55*sin(p))
    body += .33*band(t,335,875)*(1+.51*sin(p))
    # The alternator descends through the last few turns of the prop.
    body += .41*sin(p*10+.12)*(1+.39*sin(p))
    r.add(np.tanh(body)*gate(t,.014,.43),0,.95)
    for at,amp in ((.29,.32),(.49,.41),(.641,.57),(.735,.42),(.877,.38)):
        knock(r,at,amp,122,.185,.17,.13)
    knock(r,.992,.83,221,.2,-.14)
    knock(r,1.056,.38,352,.14,.07)
    spray(r,.736,.539,.172,350,2050,.079,.161)
    return r.render(.52)


def delivery(chute):
    r = Room(.6)
    if chute:
        # Ripcord and the first fold of fabric pulling taut.
        spray(r,0,.082,.41,1020,5200,.0012,.015,-.16)
        knock(r,.003,.302,519,.061,-.16,.62)
        spray(r,0,.243,.51,680,4890,.154,.45,.26)
        for c in (-.57,.57):
            spray(r,.108,.492,.89,105,721,.049,.144,c)
            spray(r,.12,.465,.38,1350,4900,.019,.091,c)
        t = clock(.43)
        r.add(sin(phase(76+149*np.exp(-t*21)))*env(t,.009,.1),.138,1.16)
        for at in (.237,.286,.353,.382,.461):
            spray(r,at,.078,.373,570,2980,.003,.014,rng.uniform(-.65,.65))
        for at in (.107,.129,.147,.161,.222,.291,.374):
            knock(r,at,.43,175 if at<.21 else 281,.106,rng.uniform(-.5,.5),.87)
    else:
        for f in (1238,1891):
            t = clock(.132)
            r.add(sin(f*t)*env(t,.001,.023),0,.51,.25,.08)
        knock(r,0,.83,451,.132,.23)
        knock(r,.051,1,181,.163,-.18)
        t = clock(.51)
        f = 805*np.exp(-2.92*t)
        p = phase(f)
        x = (.84+.34*band(t,43,123))*sin(p)+.23*sin(p*2)
        x += .51*band(t,390,2130)+.48*band(t,119,440)
        r.add(x*env(t,.072,.127)*gate(t,.004,.15),.065,.88,-.11)
    return r.render(.58)


def balloon():
    r = Room(1)
    t = clock(.853)
    p = phase(284+195*np.exp(-t*11)*sin(t*5.4-.19)+39*np.exp(-t*2.8))
    x = sin(p)+.36*sin(p*2.19)+.19*sin(p*3.38)+.16*sin(p*.5)
    r.add(x*env(t,.009,.175),0,1,.08,.39)
    spray(r,0,.278,.54,410,2190,.006,.052)
    for at, f in ((.154,577),(.342,822)):
        t = clock(.42)
        r.add(sin(f*t+.31*np.exp(-t*146))*env(t,.006,.078),at,.32,-.26,.55)
    return r.render(.95)


def splash():
    r = Room(1.4)
    knock(r,0,.8,96,.29,.03,.11)
    for side in (-.61,.61):
        spray(r,0,.85,.91,67,358,.025,.177,side)
        spray(r,.034,1.05,.71,270,1510,.089,.196,side)
        spray(r,.076,1.23,.337,1480,7100,.137,.276,side)
        spray(r,.529,.812,.24,161,840,.116,.23,side)
    # A cloud of pitching air bubbles and the return of spray to the sea.
    for i in range(251):
        at = .045+rng.power(1.23)*1.18
        f = np.exp(rng.uniform(np.log(347),np.log(3380)))
        t = clock(.082)
        p = phase(f*(1+.43*smooth(t/.034)))
        x = (.86*sin(p)+.54*band(t,620,5500))*env(t,.0016,.011)
        r.add(x,at,rng.uniform(.08,.36)*(1-.55*at),rng.uniform(-.76,.76),.064)
    return r.render(.7)


def crash():
    r = Room(1.1)
    knock(r,0,1.16,121,.51,.12,.81)
    knock(r,.023,.93,371,.39,-.17,.91)
    knock(r,.32,.84,175,.32,.26,.81)
    t = clock(.881)
    friction = np.clip(.76+.5*band(t,14,59),.16,1.37)
    path = curve(t,0,.84,.06,1,.21,.26,.337,.99,.47,.52,.59,.67,.874,0)
    x = .5*band(t,212,1482)+.32*band(t,1380,6650)
    for f in (513,781,1730,2574):
        p = phase(f*(1+.048*sin(t*5.9)+.019*band(t,33,105)-.22*t))
        x += .235*sin(p)
    r.add(np.tanh(x*1.44)*friction*path*gate(t,.001,.01),.005,.99,-.12)
    # Bent aluminium ringing after the last scrape.
    t = clock(.66)
    p = phase(1387-346*t+22*sin(23*t))
    r.add((sin(p)+.45*sin(p*2.13))*env(t,.008,.131),.356,.487,.32,.38)
    for i in range(23):
        at = rng.uniform(.009,.812)
        knock(r,at,rng.uniform(.21,.65)*(1-at),rng.uniform(217,762),
              rng.uniform(.036,.144),rng.uniform(-.5,.5),.98)
    return r.render(.91)


def boom():
    r = Room(3.2)
    knock(r,0,1.38,119,.47,.11,.8)
    spray(r,0,.347,1.61,364,4300,.003,.065,-.14)
    t = clock(2.17)
    p = phase(39+89*np.exp(-t*12)+4.1*sin(t*5)*np.exp(-4*t))
    r.add((sin(p)+.43*sin(2*p)+.32*sin(3*p))*env(t,.014,.39),0,1.45,0,.34)
    for side in (-.58,.58):
        for at,dur,gain,lo,hi,rise,tau in (
             (0,1.23,1.09,80,552,.024,.27),(.081,1.42,.56,395,1870,.041,.207),
             (.196,2.92,1.02,43,208,.112,.58),(.521,2.65,.47,127,520,.17,.56),
             (.668,2.49,.126,530,3400,.086,.577)):
            spray(r,at,dur,gain,lo,hi,rise,tau,side,.39)
    for at in (.029,.068,.151,.249,.363,.671,.885,1.13,1.52):
        knock(r,at,.73*np.exp(-at*2.1),rng.uniform(154,525),.21,.35*sin(at*2),.73)
    return np.tanh(r.render(1.85)*.196)


def bell(r, at, n, amp, pan, decay, shine):
    # Short celesta-like metal bars. Slightly stretched upper modes and
    # a soft wooden core connect the notifications to the club instruments.
    t = clock(decay*6)
    f = hz(n)
    x = np.zeros_like(t)
    for k,a,d in ((1,1,1),(2.004,.41,.72),(3.014,.22,.36),(4.32,.16,.21),(6.51,.088,.16)):
        if k*f<13900:
            x += (1 if k==1 else shine)*a*sin(f*t*k)*env(t,.003,decay*d)
    x += .26*sin(f*t*.5)*env(t,.004,decay*.48)
    r.add(x,at,amp,pan,.39)


def badge(name):
    r = Room(dict(tap=.12,ring=.9,step=1.2,star=.9,win=2.6,oh=1.2)[name])
    if name=='tap':
        knock(r,0,.86,378,.096,.07,.38)
        knock(r,.016,.39,642,.079,-.08,.32)
        return r.render(.16)
    if name=='ring':
        spray(r,0,.36,.151,1120,5200,.038,.055,.11)
        bell(r,0,81,.83,-.1,.095,.72)
        bell(r,.087,88,.67,.17,.14,.54)
    if name=='star':
        for i,n in enumerate((86,93,98,102)):
            bell(r,.051*i,n,.84-.13*i,.245*sin(i/4),.12,1.18)
        spray(r,0,.228,.095,3900,11000,.012,.061)
    if name=='step':
        knock(r,0,.37,297,.152)
        for at,n in ((0,66),(.135,69),(.294,74)):
            r.add(string('nylon',n,.43,.92),at,.67,-.12,.31)
            bell(r,at+.015,n+12,.32,.16,.133,.62)
    if name=='win':
        # A compressed version of the address on the first four bars.
        for at, n, d in ((0,69,.19),(.204,76,.26),(.522,74,.14),(.712,78,.41),
                         (1.177,76,.16),(1.412,81,.18),(1.649,74,.77)):
            r.add(string('keys',n,d,1),at,.87,-.12,.41)
            bell(r,at,n+12,.32,.21,.151,.87)
        for at,ns in ((0,[38,54,59,64]),(.7,[31,55,59,62]),(1.15,[33,55,61,64]),(1.64,[38,54,57,64,69])):
            for i,n in enumerate(ns):
                r.add(string('nylon' if i else 'bass',n,.56,.93),at+i*.015,.37,.17,.3)
        r.add(reed(78,.588,.79),1.65,.37,-.18,.51)
    if name=='oh':
        for at,n in ((0,71),(.232,67),(.493,66)):
            r.add(string('keys',n,.53,.89),at,.91,-.06,.35)
        r.add(string('nylon',47,.68,.81),.002,.52,.12)
        r.add(reed(62,.41,.88,-.81),.491,.53,.12,.36)
    return r.render(.95 if name=='win' else .66)


# Targets for short events are peak momentary LUFS. A short touch should
# have much less energy than one second of sustained mechanical sound.
EFFECTS = {
    'tap':(-27,None), 'engine':(-23,cabin), 'wind':(-26,lambda:weather(False)),
    'rain':(-25,lambda:weather(True)), 'radio1':(-24,lambda:radio(False)),
    'radio2':(-24,lambda:radio(True)), 'ring':(-24,None), 'flaps':(-23,flaps),
    'stall':(-17,stall),'chirp1':(-21,lambda:tire(False)), 'chirp2':(-21,lambda:tire(True)),
    'thump':(-19,thump),'step':(-21,None),'stop':(-21,stop),'drop':(-21,lambda:delivery(False)),
    'chute':(-21,lambda:delivery(True)),'balloon':(-21,balloon),
    'splash':(-18,splash),'crash':(-16,crash),'boom':(-15,boom),'star':(-21,None),
    'win':(-16,None),'oh':(-20,None)
}


def main(folder):
    global rng
    start = time.perf_counter()
    folder.mkdir(exist_ok=True,parents=True)
    for number, name in enumerate([*SCORE,*EFFECTS]):
        rng = np.random.default_rng(SEED+number)
        if name in SCORE:
            x, target = music(name), -18
        else:
            target, render = EFFECTS[name]
            x = render() if render else badge(name)
        export(folder,name,x,target)
    (folder/'music.json').write_text(json.dumps(SCORE,indent=2)+'\n')
    print(f'Complete in {time.perf_counter()-start:.2f} seconds')


if __name__=='__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
