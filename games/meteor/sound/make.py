#!/opt/homebrew/bin/python3
"""Star Catcher. Render the score and the game cues from oscillators and noise."""
from pathlib import Path
import json
import math
import re
import subprocess
import sys
import time
import wave

import numpy as np

SR = 44100
TAU = math.tau
FF = '/opt/homebrew/bin/ffmpeg'
SEED = 769011
rng = np.random.default_rng(SEED)
uniform = lambda a,b: rng.uniform(a,b)
frames = lambda s: round(SR*s)
hz = lambda n: 440*2**((n-69)/12)
db = lambda x: 10**(x/20)
axis = lambda length: np.arange(frames(length))/SR
sin = lambda cycles: np.sin(TAU*cycles)


def ramp(x):
    y = np.clip(x, 0, 1)
    return y*y*(3-2*y)


def window(t, attack, release):
    return ramp(t/attack)*ramp((t[-1]-t)/release)


def air(t, *bands):
    """Unit RMS noise shaped by a bank of Gaussian resonances (center, width, gain)."""
    n = len(t)
    m = 1 << (n-1).bit_length()
    f = np.fft.rfftfreq(m, 1/SR)
    shape = sum(g*np.exp(-0.5*((f-c)/w)**2) for c,w,g in bands)
    shape *= np.minimum(f/80, 1)
    x = np.fft.irfft(shape*np.fft.rfft(rng.standard_normal(m)))[:n]
    return x / (np.std(x)+1e-9)


def blur(t, rate):
    a = np.arange(0,t[-1]+2/rate,1/rate)
    return np.interp(t, a, rng.normal(size=len(a)))


def sweep(t, points):
    return np.cumsum(np.interp(t,*zip(*points)))/SR


def add_at(buf, sound, i, loop):
    if loop:
        i %= len(buf)
        cut = min(len(sound),len(buf)-i)
        buf[i:i+cut] += sound[:cut]
        if cut < len(sound):
            buf[:len(sound)-cut] += sound[cut:]
    else:
        n = min(len(sound),len(buf)-i)
        if n>0:
            buf[i:i+n] += sound[:n]


def space(x, length, loop):
    # Diffuse wooden room. Early side reflections, then progressively darker air.
    # Every convolution block that overhangs the loop folds back onto beat one.
    t = axis(length)
    result = np.zeros_like(x)
    size = 1 << (len(t)-1).bit_length()
    for k in (0,1):
        ir = np.zeros_like(t)
        for band,decay,weight in [((490,480,1),6.6,1),((1690,990,1),8,.94),
                                  ((4500,1850,1),13,.64)]:
            ir += weight*air(t,band)*np.exp(-decay*t/length)
        ir *= ramp((t-.012*min(1,length)) / min(.035,length*.12))
        # The coloured tail concentrates power around the melody. Limit its
        # contribution there so that a mono fold keeps the attack in front.
        ir *= .37 / np.linalg.norm(ir)
        for ms,g in zip((13,21,32,48,61),(.247,-.19,.153,.118,-.09)):
            ir[frames((ms+uniform(-3,3))*.001*min(1,length*2))] += g
        filt = np.fft.rfft(ir, 2*size)
        source = .73*x[:,k]+.27*x[:,1-k]
        for i in range(0,len(x),size):
            block = source[i:i+size]
            wet = np.fft.irfft(filt*np.fft.rfft(block,2*size))[:len(block)+len(ir)-1]
            add_at(result[:,k],wet,i,loop)
    middle = result.mean(axis=1,keepdims=True)
    return middle+.77*(result-middle)


class Stage:
    def __init__(self, seconds, loop=False):
        self.mix = np.zeros((frames(seconds),2))
        self.send = np.zeros_like(self.mix)
        self.loop = loop
        self.length = seconds

    def put(self, start, sound, level, pan=0, wet=.25):
        p = (np.clip(pan,-1,1)+1)*math.pi/4
        stereo = np.column_stack((sound*np.cos(p),sound*np.sin(p)))*level
        add_at(self.mix,stereo,frames(start),self.loop)
        add_at(self.send,stereo*wet,frames(start),self.loop)

    def finish(self, length):
        y = self.mix + space(self.send, length, self.loop)
        if not self.loop:
            y *= window(axis(self.length),.001,min(.08,self.length*.19))[:,None]
        return y


# Each struck string has its own two slightly misaligned polarizations.
# Tuple fields are initial partials, decay time, stiffness, unison drift,
# hammer contact time, and the amplitude of the unpitched part of the attack.
STRINGS = {
 'felt': ([1,.58,.34,.19,.13,.105,.08,.054,.045,.03,.024,.019], .63,.00014,.00095,.006,.074),
 'harp': ([1,.53,.32,.11,.06,.12,.067,.04,.045,.025], .41,.000065,.00046,.004,.068),
 'pizz': ([1,.71,.39,.29,.13,.17,.13,.07,.065,.055,.024], .151,.00028,.00051,.003,.125),
 'bass': ([.9,1,.55,.42,.29,.18,.13,.078,.085,.051,.04,.02], .32,.00014,.0006,.007,.091),
 'box': ([1,.32,.07,.025], .39,.0012,.0016,.003,.061),
 'wood': ([1,.13,.046], .188,.0001,.00067,.004,.135),
}


def pluck(kind, pitch, gate, force=1):
    amplitudes, decay, stiff, split, hit, tap = STRINGS[kind]
    f = hz(pitch+uniform(-.022,.022))
    decay *= (min(1.18,(310/f)**.3) if kind!='bass' else 1)*uniform(.93,1.07)
    damp = .095 if kind in ('pizz','bass','wood') else .24
    t = axis(min(gate+damp,6*decay))
    out = np.zeros_like(t)
    bend = {'bass':.013,'pizz':.017,'harp':.005}.get(kind,.0016)
    phase = f*(t+bend*.022*(1-np.exp(-t/.022)))
    position = uniform(.12,.21)
    for i,g in enumerate(amplitudes,1):
        partial = i*(1+stiff*(i*i-1))**.5
        if kind=='wood': partial = (1,3.97,9.21)[i-1]
        if kind=='box': partial = (1,2.006,4.09,5.48)[i-1]
        if partial*f>14500: break
        gain = g*(.4+.6*abs(math.sin(math.pi*position*i)) if i>1 else 1)
        gain *= min(1.15,force)**(.25*(i-1))*uniform(.9,1.1)
        if kind=='bass' and i==2: gain = .97
        p = phase*partial + uniform(-.09,.09)
        tone = sin(p)
        if i<=3:
            tone = .68*tone+.32*sin(p+split*f*partial*t)
        out += gain*tone*np.exp(-t*(1+.32*(i-1)**1.22)/decay)
    # A wooden cavity still rings briefly after the fundamental takes over.
    if kind=='wood':
        out += (.18*sin(1.998*phase)+.082*sin(2.987*phase))*np.exp(-t/.072)
    th = t[:frames(.085)]
    out[:len(th)] += tap*air(th,(480,270,1),(1840,920,.41),(4600,1800,.13))*np.exp(-th/.014)
    return out*window(t,hit,min(damp,t[-1]*.45))


def bow_or_breath(kind, pitch, gate):
    # Airstream and bow pressure modulate the upper partials faster than the core.
    f = hz(pitch)
    string = kind in ('silk','spicc')
    attack = min(gate*.46,{'silk':.23,'spicc':.029,'reed':.042,'flute':.066,'horn':.084}[kind])
    release = min(gate*.55,.26 if kind=='silk' else .108)
    t = axis(gate+release)
    vib = sin(t*uniform(4.7,5.5)+.051*blur(t,3)+rng.random())*ramp((t-.09)/.31)
    drift = .00135*blur(t,8) + vib*(.0045 if kind=='flute' else .003)
    p = np.cumsum(f*(1+drift-uniform(.007,.023)*np.exp(-t/.028)))/SR
    breath = 1+.045*blur(t,13)+.038*vib
    swell = .73+.27*sin(.5*t/t[-1])
    if kind=='spicc': swell = np.exp(-t/.116)
    if string:
        # Independently drifting desks in a small string section.
        body = np.zeros_like(t)
        for offset in (-.0036,0,.0042):
            q = p*(1+offset)+f*.00024*blur(t,6)+rng.random()
            # Band-limited bowed string with a broad bridge resonance.
            for i in range(1,min(16,int(11800/f))):
                weight = (1+.9*math.exp(-((i*f-2300)/850)**2))/i**1.37
                body += .56*weight*sin(i*q+.23*i)*((breath*ramp(t/attack)) if i>2 else 1)
        noise = .052*air(t,(700,400,.65),(3400,1700,.42))
    else:
        if kind=='reed':
            partials = [1,.17,.43,.09,.14,.07,.055,.023,.015]
        elif kind=='horn':
            partials = [.84,.69,.39,.23,.14,.077,.041,.02,.011]
        else:
            partials = [1,.32,.094,.047,.016,.009]
        body = sin(p)*partials[0]
        for i,g in enumerate(partials[1:],2):
            body += g*uniform(.93,1.07)*sin(i*p+.2*i)*ramp(t/(attack*1.25))*breath
        noise = (.081 if kind=='flute' else .037)*air(t,(f*1.5,f*.57,1),(3100,1100,.36))
    return (body*breath+noise*(1+2*np.exp(-t/.045)))*swell*window(t,attack,release)


def note(kind,pitch,gate,v=1):
    if kind in STRINGS:
        return pluck(kind,pitch,gate,v)
    return bow_or_breath(kind,pitch,gate)


def knock(f, length, decay, rough=.34, bend=.42):
    t = axis(length)
    p = f*(t+bend*.021*(1-np.exp(-t/.021)))
    sound = sin(p)+.35*sin(1.91*p)*np.exp(-t/.042)+.16*sin(p*3.16)
    sound += rough*air(t,(f*1.4,f*.68,1),(f*4,f*1.5,.33))
    return sound*np.exp(-t/decay)*window(t,.0027,length*.24)


def brush(length, high=1, grit=.45):
    t = axis(length)
    grains = .72+grit*blur(t,205)
    return air(t,(2600*high,1000*high,.66),(5600*high,1740*high,1))*grains*window(t,.009,length*.58)*np.exp(-t/(length*.45))

# Concert pitch in D major. Lowercase d is middle D. l m n are the three
# pickup notes below it. An entry is beat, note, and optional held length.
SCALE = dict(zip("lmndefgabcDEFGAB", [57,59,61,62,64,66,67,69,71,73,74,76,78,79,81,83]))
# Bass, then the four notes under the right hand, low to high.
CHORDS = {
 'D':(38,54,57,62,66), 'D6':(38,54,59,62,69),'D9':(38,52,57,62,66),
 'Df':(42,54,57,62,64), 'Da':(45,54,57,62,66),
 'G':(43,55,59,62,69), 'G7':(43,54,59,62,67),'Gb':(47,55,59,62,67),
 'Bm':(47,54,57,62,66), 'Bm9':(47,54,57,61,62),
 'Em':(40,55,59,62,64),'E9':(40,56,59,62,66),
 'A':(45,52,57,61,64),'As':(45,52,57,62,67),'Ac':(37,52,57,61,69),
 'F':(42,52,57,61,66),'B7':(47,54,57,63,66),
 'Gm':(43,55,58,62,64),'C':(48,52,55,59,62)
}

# Four-bar sentences. The first three notes look up, the next two tumble back.
LOOK = [
 ('D', '0f .5a 1D:1.28 2.5c 3a:.82'),
 ('G7','0b .5a 1f .5e 2d:1.34'),
 ('Df','0f .5a 1D:.72 2E:.36 2.5D 3a:.82'),
 ('As A','0g .5f 1d:.78 2e:1.36'),
]
ANSWER = [
 ('Bm','0f .5a 1D:1.33 2.5F 3E:.84'),
 ('G','0D:.8 1b:.35 1.5a:1.15 3f .5b'),
 ('Em A','0g .5f 1e:.8 2n .5e 3l:.78'),
 ('D6','0d:2.35'),
]
# In this score a leading dot after an integer beat is its offbeat.
TURN = [
 ('G','0b:1.38 1.5a 2g .5a 3b:.74'),
 ('D9','0a:.76 1f .5e 2d:.84 3l .5d'),
 ('Em','0e .5g 1b:.86 2D:.73 3b .5g'),
 ('As A','0a:1.5 2e:.96 3e'),
]
HOME = [
 ('Bm','0f .5a 1D:1.27 2.5E 3F:.83'),
 ('G Gm','0E .5D 1b:.86 2g:.76 3e:.72'),
 ('Da A','0f:.82 1a .5f 2e:.84 3n .5e'),
 ('D9 A','0d:1.9 3l .5e'),
]
SKIP = [
 ('D6','0f .5a 1D:.8 2a .5f 3d .5e'),
 ('G','0g:.7 1b .5a 2g:1.1 3.5e'),
 ('F','0f .5a 1c:.91 2.5a 3e .5f'),
 ('Bm','0d:.82 1m:1.28 3m .5d'),
 ('Em','0e:.76 1g .5e 2b:.76 3g .5b'),
 ('Df','0a:1.22 1.5f 2d:.72 3a .5b'),
 ('G','0D:1.14 1.5b 2g .5a 3b:.8'),
 ('As A','0a:.7 1g .5d 2e:1.15'),
]
MEADOW = [
 ('Bm9','0b:1.69 2.5a 3f:.7'),
 ('F','0e:1.15 1.5f 2a:1.76'),
 ('G7','0b:.87 1D:.65 2a:1.46'),
 ('D Ac','0f:1.22 1.5e 2n:1.55'),
 ('Bm','0d .5f 1a:1.81 3.5f'),
 ('E9','0e .5f 1b:1.97'),
 ('Em','0g:.78 1b .5a 2g:.86 3e .5g'),
 ('As A','0a:1.74 2.5e 3a:.72'),
]
LIGHTS = [
 ('G7',''), ('Df','2a .5f 3e .5d'), ('Em','0g:1.35 2b:1.2'),
 ('Bm','0f:2.38'), ('G',''), ('D9','2d .5e 3f .5a'),
 ('Em','0b:1.32 1.5g 2e:1.3'), ('As A','0d:.81 1e:1.64 3l .5d')
]
CALL = [
 ('D','0d:.71 1l .5d 2f:1.35'), ('G','0g:.81 1d .5g 2b:.81 3a .5g'),
 ('Bm','0f .5a 1D:.76 2f .5a 3D:.76'),
 ('As A','0E:1.25 1.5D 2c:.8 3a .5e')
]
CLIMB = [
 ('G','0b:1.24 1.5a 2g .5a 3b .5D'),
 ('A','0E:.71 1c .5a 2e:.84 3e .5a'),
 ('F','0c:1.32 1.5a 2f .5a 3c .5E'),
 ('Bm','0F:.78 1E .5D 2b:1.28 3.5a'),
 ('Em','0g .5b 1E:.77 2D .5b 3g .5e'),
 ('Df','0f .5a 1D:.77 2a:1.34'),
 ('G','0b:.78 1a .5g 2D:.78 3b .5g'),
 ('As A','0a:1.36 1.5D 2c:.75 3a .5e')
]
# name: tempo, swing fraction, score, and one soloist per four bars
SCORES = {
 'title':(80,.54,LOOK+ANSWER+TURN+HOME, 'felt felt reed felt'),
 'night':(100,.573,LOOK+ANSWER+SKIP+MEADOW+LIGHTS+LOOK+HOME,
          'wood reed harp wood reed flute felt harp reed wood'),
 'shower':(120,.528,CALL+LOOK+ANSWER+CLIMB+MEADOW+LOOK+HOME,
           'horn reed flute horn reed horn flute flute horn')
}
POS = dict(felt=-.13,harp=.34,pizz=-.44,bass=-.055,box=.2,wood=-.23,
           reed=-.14,flute=.14,horn=-.27,silk=.22,spicc=.33)


def parse(line):
    previous = -1
    whole = 0
    for token in line.split():
        timecode,key,length = re.fullmatch(r'([\d.]+)([a-zA-Z])(?::([\d.]+))?',token).groups()
        if timecode.startswith('.'):
            pos = whole+float(timecode)
        else:
            pos = float(timecode)
            whole = int(pos)
        assert pos>previous and pos<4, line
        previous = pos
        yield pos,SCALE[key],float(length or .418)


def music(name):
    tempo,swing,score,parts = SCORES[name]
    beat = 60/tempo
    st = Stage(beat*4*len(score),True)
    title,night,brave = (name==i for i in ('title','night','shower'))
    for bar,(changes,line) in enumerate(score):
        section, j = divmod(bar,4)
        kind = parts.split()[section]
        chords = [CHORDS[c] for c in changes.split()]
        chord = lambda b: chords[-1 if b>=2 else 0]
        drive = ([.84,.92,1.02,.91] if title else
                 [.89,.99,.91,1,.86,.97,.72,.85,1,.92] if night else
                 [.93,1,.98,1.06,1.02,.83,.93,1.09,1])[section]
        quiet = (night and section in (6,7)) or (brave and section==5)
        def at(b):
            fraction = b%1
            lilt = 2*min(fraction,1-fraction)*(swing-.5)
            return (4*bar+b+lilt)*beat
        def play(inst,b,n,g,vol,pan=None,wet=.29,delay=0):
            vel = uniform(.92,1.065)
            pos = POS[inst] if pan is None else pan
            start = at(b)+delay+uniform(-.009,.009)
            dur = (at(b+g)-at(b))*uniform(.975,1.02)
            st.put(start,note(inst,n,dur,vel),drive*vel*vol,pos,wet)

        # Melodic breathing, downbeats, and a tiny agogic delay on long notes.
        solo = dict(felt=.99,reed=.60,wood=1.19,harp=1.02,flute=.63,horn=.63)[kind]
        for b,n,g in parse(line):
            accent = (1 if b%1==0 else .79)*(1.07 if g>.6 else 1)
            if kind=='horn': n -= 12
            play(kind,b,n,g,solo*accent,delay=.012 if g>.74 else .002)
            if (b==1 and j in (0,2) and n>=73) or (title and bar==4 and b==3):
                play('box',b,n+12,.86,.139,.41,.64,.018)
            if brave and section>=7 and b%1==0:
                play('felt',b,n+(12 if kind=='horn' else -12),.61,.38,-.06)
            if title and bar>=12 and g>.61:
                play('flute',b,n,g,.28,.16,.47)
        # Replies in the rests. The interlude passes the tune from hand to hand.
        if bar in ([1,3,7,11,15] if title else [1,3,7,15,19,21,23,27,31,33,35,39] if night else [5,7,11,17,23,31,35]):
            phrase = ('2.5l 3n .5e' if chords[-1]==CHORDS['A'] else
                      '2a .5b 3D:.85' if j==3 else '2.5d 3g .5b')
            if chords[-1]==CHORDS['Ac']: phrase='2.5e 3n .5l'
            if chords[-1]==CHORDS['E9']: phrase='2.5b 3f .5e'
            if chords[-1]==CHORDS['Df']: phrase='2.5a 3f .5d'
            if j==3 and bar==len(score)-1: phrase='2e .5n'
            for b,n,g in parse(phrase):
                play('harp' if kind!='harp' else 'felt',b,n+12,g,.299,.38,.46)
        if night and section in (6,7) and j==0:
            for b,n,g in parse('0f .5a 1D:1.3 2.5b 3g:.85'):
                play('box',b,n,g,.57,-.3,.55)
        # Bass walks to the inversion at the next bar line.
        for b in ([0] if title or quiet else [0,2]):
            root = chord(b)[0]
            if b==2 and len(chords)==1:
                root += 7 if root<=43 else -5
            play('bass',b,root,1.68 if b==0 else .89,.70 if b==0 else .51,wet=.17)
        if len(chords)>1 and (title or quiet):
            play('bass',2,chord(2)[0],1.35,.51)
        if not title and not quiet and (j==3 or (brave and j==1)):
            target = CHORDS[score[(bar+1)%len(score)][0].split()[0]][0]
            play('bass',3.5,target+(2 if target%12 in (2,7,9) else -2),.43,.42)
        if title:
            # Broken chords, across the bar rather than a repeated block.
            shapes = [[(0,1),(.5,2),(1.5,3),(2,2),(3,1),(3.5,3)],
                      [(0,1),(1,2),(1.5,3),(2,1),(2.5,2),(3.5,4)],
                      [(0,1),(.5,3),(1,2),(2,1),(2.5,2),(3.5,3)],
                      [(0,1),(.5,2),(1,3),(2,1),(2.5,2)]]
            for b,k in shapes[j]:
                play('harp',b,chord(b)[k],1.66,.38 if k==1 else .29,.32)
            if bar in (0,4,8,12):
                play('felt',0,chord(0)[0]+12,2.6,.48,-.31)
        else:
            # Short answering chords on the back foot and an independent thumb.
            pattern = [(.5,1),(1.5,2),(2,1),(3,3),(3.5,2)] if j%2==0 else [(0,1),(1,2),(1.5,3),(2.5,1),(3,2)]
            if quiet: pattern = [(0,1),(1,2),(1.5,3),(2,1),(3,2)]
            for b,k in pattern:
                play('felt' if kind=='harp' else 'harp',b,chord(b)[k],.85,.31,.35)
            if not quiet:
                back = [1,3] if not brave else [.5,1,2.5,3]
                for b in back:
                    for k in (2,4):
                        play('spicc' if brave else 'pizz',b,chord(b)[k],.38,
                             (.29 if brave else .265)*(.69 if b%1 else 1),-.41,delay=.009*(k-2))
            if brave and not quiet:
                for b in ([0,1.5,2,3.5] if j!=3 else [0,1.5,2,2.5,3]):
                    play('pizz',b,chord(b)[0]+12,.47,.43,.19)
        # A low, sustained pair of voices connects the phrases.
        if (title and bar>=4) or (night and section in (1,4,5,6,8,9)) or brave:
            for i,c in enumerate(chords):
                for k,pan in [(1,-.45),(3,.49)]:
                    play('silk',i*2,c[k],4/len(chords)-.18,.147 if not brave else .187,pan,.43)
        if not title:
            for b in ([0] if quiet else [0,2]):
                st.put(at(b),knock(86,.26,.061,.22),drive*(.38 if brave else .26),0,.13)
            if not quiet:
                for b in (1,3):
                    st.put(at(b)+.014,brush(.206,.64),drive*(.147 if brave else .104),-.33,.17)
                    st.put(at(b)+.009,knock(191,.105,.021,.68,.18),drive*.193,-.27)
                for i in range(8):
                    if i==0 and j==3: continue
                    st.put(at(i/2)+uniform(-.011,.011),brush(uniform(.072,.113),.96),
                           drive*(.077 if i%2 else .032),.47,.14)
                if brave and j==3:
                    for i in range(4):
                        st.put(at(3+i*.25),knock(123-i*9,.19,.049,.48),.18+.051*i,-.12+i*.09)
    return st.finish(1.52 if title else 1.07)

def measure(x):
    # R128's shortest window is 400 ms. Pad short sounds only in the meter.
    if len(x)<frames(.4):
        x = np.pad(x,((0,frames(.4)-len(x)),(0,0)))
    raw = (x/8).astype('<f4').tobytes()
    log = subprocess.run([FF,'-hide_banner','-nostats','-f','f32le','-ar',str(SR),
                          '-ac','2','-i','pipe:0','-af','ebur128=peak=true','-f','null','-'],
                         input=raw,stderr=subprocess.PIPE,check=True).stderr.decode()
    integrated = float(re.findall(r'I:\s*(-?[\d.]+) LUFS',log)[-1])
    momentary = max(map(float,re.findall(r'M:\s*(-?[\d.]+)',log)))
    peak = float(re.findall(r'Peak:\s*(-?[\d.]+) dBFS',log)[-1])
    return np.array([integrated,momentary,peak])+20*np.log10(8)


def export(folder,name,x,target,track=False):
    lufs,short,peak = measure(x)
    gain = target-(lufs if track else short)
    y = x*db(gain)
    if peak+gain>-1.96:
        # Only round the tallest attack excursions. Preserve the lower dynamics.
        excess = np.maximum(0,np.abs(y)-.57)
        y += np.sign(y)*(.206*np.tanh(excess/.206)-excess)
    y = y*32767+rng.random(y.shape)-rng.random(y.shape)
    with wave.open(str(folder/(name+'.wav')),'wb') as wav:
        wav.setparams((2,2,SR,len(y),'NONE',''))
        wav.writeframes(np.rint(y).astype('<i2').tobytes())


def score_files(folder):
    info = {}
    for name,(tempo,_,chart,_) in SCORES.items():
        x = music(name)
        info[name] = dict(bpm=tempo,beats_per_bar=4,bars=len(chart),seconds=len(x)/SR)
        export(folder,name,x,-18,True)
        print(name,flush=True)
    (folder/'music.json').write_text(json.dumps(info,indent=2)+'\n')


# Small props use decaying resonances, flexing membranes and moving air.
def chime(n, length, decay, color=1, attack=.004):
    t = axis(length)
    phase = hz(n)*(t+.000105*(1-np.exp(-t/.009)))
    sound = np.zeros_like(t)
    for ratio,g,d in [(1,1,1),(2.002,.36,.68),(3.006,.17,.46),(4.13,.091,.25),
                      (5.47,.047,.17),(6.04,.03,.23)]:
        if hz(n)*ratio>13200: continue
        p = phase*ratio
        sound += (1 if ratio==1 else color)*g*np.exp(-t/(decay*d))*(
                  .73*sin(p)+.27*sin(p*1.0028))
    return sound*window(t,attack,length*.27)


def bend(length, points, decay, tone=.25, attack=.004):
    t = axis(length)
    p = sweep(t,points)
    y = sin(p)+tone*(sin(2*p+.13)+.42*sin(3*p))*np.exp(-t/(decay*.56))
    return y*window(t,attack,length*.32)*np.exp(-t/decay)


def puff(length, center, width, peak, ragged=.12):
    t = axis(length)
    x = air(t,(center,width,1),(center*2.6,width*1.6,.18))
    return x*window(t,peak,length-peak)*(1+ragged*blur(t,102))


def wicker(st,start,amount,scale=1):
    for i,(delay,f,a) in enumerate([(0,386,.64),(.009,711,.33),(.016,497,.29),(.029,928,.13)]):
        st.put(start+delay,knock(f*scale,.067,.014,.51,.12),amount*a,(-1)**i*.14)
    st.put(start,brush(.062,.45),amount*.33,-.09)


def spark(st,start,n,volume,length=.31,pan=0,wet=.38):
    st.put(start,chime(n,length,length*.36),volume,pan,wet)


def debris(st,start,span,count,scale,gain,hardness=.5):
    for i in range(count):
        u = (i+rng.random())/count
        at = start+span*u
        f = scale*uniform(.7,2.5)*(1+u)
        length = uniform(.032,.104)
        st.put(at,knock(f,length,length*.23,hardness,.21),
               gain*uniform(.51,1.15)*(1-.75*u),uniform(-.62,.62),.16)


def ground(st,k,big=False):
    factor = ([1,.898,1.094] if not big else [1,.88])[k]
    low = 109 if not big else 71
    st.put(0,knock(low*factor,.51 if big else .28,.119 if big else .069,.47,.82),1,0,.16)
    # The dirt and a brief upper resonance carry the impact on small speakers.
    body = [236,255,189][k] if not big else 212
    st.put(.007,knock(body*factor,.22,.044,.64,.32),.51,-.1,.22)
    st.put(0,puff(.236,301,187,.021,.38),.32,.08,.14)
    st.put(.004,brush(.132,.32),[.31,.29,.23][k],-.21)
    debris(st,.024,.166,8,349*factor,.19 if k!=2 else .15)
    if big:
        st.put(.042,puff(.58,142,78,.104,.54),.49,.14,.28)
        for j,offset in enumerate([.067,.141,.234,.363,.51]):
            when = offset*uniform(.86,1.13)
            st.put(when,knock(uniform(109,185),.221,.066,.7,.61),.69-j*.115,(-1)**j*.4)
            st.put(when,brush(.129,.46),.24-j*.041,(-1)**j*.37)
        debris(st,.102,.606,29,245,.35,.84)


# Duration in seconds, maximum 400 ms loudness in LUFS.
CUES = {
 'tap':(.12,-28),'nope':(.25,-22.5),
 'catch1':(.3,-25),'catch2':(.3,-25),'catch3':(.3,-25),
 'comet':(.45,-21),'link1':(.6,-28),'link2':(.6,-28),
 'heart':(.7,-20),'gift':(.6,-21),'gift-end':(.4,-25.5),
 'dash1':(.28,-26),'dash2':(.28,-26),'through':(.35,-21),
 'land1':(.35,-28),'land2':(.35,-28),'land3':(.35,-28),
 'land-big1':(.8,-20.5),'land-big2':(.8,-20.5),
 'fire':(.6,-22),'ice':(.5,-22),'hurt':(.5,-18.4),'block':(.4,-21),
 'warn':(.9,-18.5),'drop1':(.25,-28),'drop2':(.25,-28),
 'win':(3.2,-17.6),'lose':(2.2,-19.6),'best':(1.2,-17.6)
}


def cue(name):
    length,_ = CUES[name]
    st = Stage(length)
    k = int(name[-1])-1 if name[-1].isdigit() else 0
    event = name.rstrip('123')
    def put(at,x,g,pan=0,wet=.24):
        st.put(at,x,g,pan,wet)
    if event=='tap':
        put(0,knock(277,.097,.019,.24,.69),1)
        put(0,puff(.071,978,601,.006),.23)
        put(.019,knock(448,.061,.016,.54,.18),.187)
    elif event=='nope':
        for i,f in enumerate([384,302]):
            put(i*.096,bend(.136,[(0,f*1.08),(.073,f*.9)],.063,.43),1-i*.14)
            put(i*.096,knock(f*.57,.111,.036),.46)
    elif event=='catch':
        # The chain transposes the entire object. Keep a fixed root and vary
        # the weave, contact point and delay of the little reflected glint.
        wicker(st,0,[.53,.43,.58][k],[1,1.13,.93][k])
        put([.003,.005,.008][k],chime(74,.276,[.092,.105,.098][k],
                                      [1.12,1.21,1.06][k]),.91,-.042,.24)
        put(0,bend(.093,[(0,217),(.026,296),(.061,292)],.036,.2),.47)
        # The octave flashes after the attack. Stagger it differently on each hit.
        put([.034,.051,.044][k],chime(86,.21,.071,.79,.009),[.33,.31,.38][k],.22)
        put([.081,.092,.062][k],chime(93,.16,.051,.46,.013),[.142,.125,.163][k],-.24,.42)
    elif event=='comet':
        put(0,bend(.227,[(0,384),(.067,660),(.14,1210),(.22,1770)],.139,.19,.011),.49)
        put(0,puff(.31,1900,816,.084),.122,-.18)
        for j,n in enumerate([81,86,90,93]):
            spark(st,.058*j,n,.69,.254,j*.21-.32)
    elif event=='link':
        put(0,puff(.428,2378,1457,.127),.042,-.21,.65)
        for j,n in enumerate(([81,90] if not k else [83,90])):
            put(j*.116,chime(n,.484,.184,.55,.025),.64-.13*j,.36*(-1)**j,.91)
        put(.185,chime(98,.35,.105,.3,.034),.091,0,.9)
    elif event=='heart':
        for j,at in enumerate([0,.184]):
            put(at,knock(157-j*13,.25,.087,.103,.34),.79)
            put(at,bend(.229,[(0,275),(.06,330+j*58),(.15,330+j*62)],.128),.48)
        for j,n in enumerate([66,69,74]):
            put(.089+j*.143,note('flute',n,.206),.62,.16*j-.16,.52)
            spark(st,.089+j*.143,n+12,.24,.334)
    elif event=='gift':
        for i,n in enumerate([71,76,81,86]):
            f = hz(n)
            start = [0,.082,.152,.235][i]
            put(start,bend(.131,[(0,f*.46),(.036,f),(.072,f*1.13)],.053,.23),.88-i*.085)
            put(start,brush(.064,.67),.16)
            spark(st,start+.031,n,.51,.302,(-1)**i*.27)
    elif event=='gift-end':
        for j,n in enumerate([81,76,71]):
            put(j*.086,chime(n,.213,.064,.45,.012),.84-.14*j,0,.27)
        put(0,puff(.34,1150,620,.057),.135)
    elif event=='dash':
        side = (1,-1)[k]
        put(0,brush(.084,.52,.53),.26,-side*.25)
        for i,(delay,f,peak,gain) in enumerate([(0,542,.054,.61),(.008,1130,.075,.38),
                         (.028,292,.082,.79),(.065,197,.055,.68),(.097,622,.032,.26)]):
            put(delay,puff(.18,f*(1-.13*k),f*.53,peak,.21),gain,side*(i-2)*.24,.11)
        put(.027,brush(.139,.84,.71),.37,-side*.25)
        for j in range(3):
            put(.099+j*.042,puff(.072,1040,620,.012,.61),.25-.042*j,side*.37)
    elif event=='through':
        put(0,puff(.279,585,358,.044),.22,0)
        put(0,knock(197,.136,.041),.78)
        put(.014,bend(.206,[(0,251),(.051,400),(.139,635),(.19,575)],.116,.42),.93)
        put(.13,note('pizz',74,.14),.97,.22)
        spark(st,.154,81,.37,.172)
    elif event in ('land','land-big'):
        ground(st,k,event=='land-big')
    elif event=='fire':
        ground(st,0)
        put(0,puff(.591,481,252,.159,.41),.63,-.11)
        put(.021,puff(.504,1543,732,.139,.62),.236,.24)
        for i in range(31):
            start=uniform(.081,.55)
            put(start,brush(uniform(.016,.055),uniform(.4,1),.93),
                uniform(.18,.58)*(1-.78*start),uniform(-.51,.51))
            put(start,knock(uniform(610,1600),.034,.006,.49,.2),.17,uniform(-.35,.35))
    elif event=='ice':
        put(0,knock(175,.203,.044,.58,.43),1)
        for i,n in enumerate([88,95,100,93]):
            put(i*.019,chime(n,.21,.05,1.23),.46-.058*i,.38*(-1)**i)
        t = axis(.416)
        p = sweep(t,[(0,1776),(.081,2392),(.24,1633),(.408,932)])
        scrape = (.24+np.abs(blur(t,69))*.46)*(sin(p+.07*blur(t,473))+air(t,(3020,1210,1)))
        put(.047,scrape*window(t,.042,.237),.194,.29)
        debris(st,.096,.29,15,774,.114)
    elif event=='hurt':
        wicker(st,0,.86,.83)
        put(0,knock(169,.223,.058,.41,.51),.83)
        # Startled double take on a loose basket hoop.
        put(.013,bend(.194,[(0,337),(.042,571),(.084,562),(.18,297)],.151,.49),.78)
        put(.144,bend(.32,[(0,350),(.136,201),(.208,226),(.31,189)],.173,.56),.85)
        wicker(st,.156,.35,1.17)
    elif event=='block':
        put(0,knock(251,.176,.036,.29,.47),.69)
        put(0,puff(.16,853,450,.024,.47),.28)
        put(.068,bend(.228,[(0,482),(.05,235),(.14,689)],.162,.39),1)
        put(.163,brush(.18,.55),.39)
        debris(st,.198,.115,6,612,.16)
    elif event=='warn':
        # A repeated lookout call with a longer third note and a gathering roll.
        for j,n in enumerate([69,69,76]):
            at = j*.193
            put(at,note('reed',n,.102 if j<2 else .327),.89,0,.29)
            put(at,note('horn',n-12,.116 if j<2 else .308),.71,-.19)
            put(at,knock(339,.093,.025,.45),.43)
        for j in range(8):
            put(.026+j*.056,knock(119+j*4,.113,.031,.51),.18+.038*j,.25)
    elif event=='drop':
        f = [537,481][k]
        put(0,bend(.22,[(0,f),(.066,f*.86),(.174,f*.46)],.078,.09,.009),.39)
        put(0,puff(.23,1227,615,.057),.18,.08)
        put(.122,knock(234,.096,.023,.35,.16),.23)
    else:
        ending(st,event)
    return st.finish(.83 if event in ('win','lose','link','best') else .35)


def ending(st,event):
    def play(at,kind,n,dur,gain,pan=0):
        st.put(at,note(kind,n,dur),gain,pan,.41)
    if event=='win':
        # One continuous gesture: drawing the lines, the signature leap, bloom.
        for i,n in enumerate([62,66,69,71,74,76,78,81,83,86]):
            at = .105*i-.0026*i*i
            spark(st,at,n,.57,.65,i*.109-.5,.58)
            play(at,'harp',n-12,.51,.48,.34-i*.081)
        for at,ns in [(0,[43,55,59,62]),(.432,[45,52,57,61]),(.88,[47,54,57,62]),
                      (1.335,[43,55,59,62]),(1.78,[38,54,57,64,66])]:
            for j,n in enumerate(ns):
                play(at+.015*j,'felt',n,.85,.66 if j==0 else .39,-.34+.15*j)
                play(at,'silk',n+12 if j==0 else n,.49 if at<1.7 else .92,.27,-.42+.2*j)
        for at,n,dur in [(.87,66,.18),(1.095,69,.19),(1.32,74,.35),(1.77,78,.75)]:
            play(at,'flute',n,dur,.74)
            spark(st,at,n+12,.46,.92,.16,.61)
        for j,n in enumerate([69,74,78,81,86,90,93,98]):
            spark(st,1.8+j*.064,n,.42-j*.035,.854,.52*(-1)**j,.62)
        st.put(1.12,puff(1.62,3542,1771,.65),.078,.14,.51)
    elif event=='lose':
        st.put(0,knock(133,.46,.097,.48),.94)
        st.put(.006,brush(.24,.4),.33)
        for at,n,g in [(0,69,.21),(.283,66,.181),(.54,62,.42),(1.18,64,.186),(1.44,66,.59)]:
            play(at,'reed' if at<1 else 'felt',n,g,.68)
        for at,n in [(.01,47),(.43,54),(.524,59),(1.16,43),(1.25,55),(1.42,62)]:
            play(at,'harp',n,.73,.5,-.29)
        spark(st,1.517,81,.23,.622,.29)
    elif event=='best':
        for i,n in enumerate([66,69,74,78,81]):
            at = [0,.137,.274,.546,.683][i]
            play(at,'horn',n-12,.118 if i!=4 else .32,.79,-.18)
            play(at,'pizz',n,.25,.76,.25)
            spark(st,at,n+12,.38,.411,.29*(-1)**i)
        play(.685,'felt',50,.46,.85)


def main():
    start = time.monotonic()
    folder = Path(sys.argv[1] if len(sys.argv)>1 else 'out')
    folder.mkdir(parents=True,exist_ok=True)
    score_files(folder)
    for name,(_,target) in CUES.items():
        export(folder,name,cue(name),target)
    print(f'{len(CUES)} effects and {len(SCORES)} loops rendered in {time.monotonic()-start:.2f} s')


if __name__=='__main__':
    main()
