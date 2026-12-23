"""Mochi Toss. All excitation, instruments and rooms are synthesized here."""
from pathlib import Path
import json
import re
import subprocess
import sys
import time
import wave
import numpy as np

SR = 44100
FF = '/opt/homebrew/bin/ffmpeg'
TAU = 2 * np.pi
rng = np.random.default_rng(28719)
u = rng.uniform


def frames(seconds):
    return round(SR * seconds)


def clock(seconds):
    return np.arange(frames(seconds)) / SR


def hz(note):
    return 440 * 2 ** ((note - 69) / 12)


def ramp(x):
    return .5 - .5 * np.cos(np.pi * np.clip(x, 0, 1))


def gate(t, attack, release):
    return ramp(t / attack) * ramp((t[-1] - t) / release)


def path(t, points):
    x, y = zip(*points)
    return np.interp(t, x, y)


def phase(freq):
    return (TAU / SR) * np.cumsum(freq)


def noise(t, *bands):
    """Shape a fresh noise burst with Gaussian resonances (center, width, gain)."""
    f = np.fft.rfftfreq(len(t), 1/SR)
    color = sum(a * np.exp(-.5*((f-c)/w)**2) for c,w,a in bands)
    color *= f / np.hypot(f, 100)
    y = np.fft.irfft(np.fft.rfft(rng.standard_normal(len(t))) * color, len(t))
    return y / (np.std(y) + 1e-10)


def add(buf, at, y, gain=1., pan=0., loop=False):
    i = frames(at)
    if y.ndim == 1:
        y = y[:, None] * (gain * np.sqrt([1-pan, 1+pan]))
    else:
        y = gain*y
    if loop:
        i %= len(buf)
        n = min(len(y), len(buf)-i)
        buf[i:i+n] += y[:n]
        if n < len(y):
            buf[:len(y)-n] += y[n:]
    else:
        n = min(len(y), len(buf)-i)
        if n > 0:
            buf[i:i+n] += y[:n]


def room(buf, tail, mix, loop=False):
    # Direct reflections plus two diffuse, progressively darker decay fields.
    # Block convolution keeps memory use independent of the length of the tune.
    mono = buf.mean(axis=1)
    t = clock(tail)
    n = 1 << (len(t)*2-1).bit_length()
    step = n - len(t) + 1
    for ch in range(2):
        early = noise(t, (1700, 2100, 1)) * np.exp(-11*t/tail)
        late = noise(t, (610, 690, 1)) * np.exp(-6.8*t/tail)
        ir = (early + .84*late) * ramp((t-min(.021,tail*.12))/(tail*.09))
        ir /= np.linalg.norm(ir)
        for ms, g in [(11,.36),(19,-.29),(27,.33),(43,-.23),(61,.17)]:
            ir[frames(.001*ms*u(.8,1.2))] += g
        spec = np.fft.rfft(ir, n)
        for i in range(0,len(buf),step):
            y = np.fft.irfft(spec*np.fft.rfft(mono[i:i+step], n), n)*mix
            stop = min(len(buf)-i, n)
            buf[i:i+stop,ch] += y[:stop]
            if loop and stop < n:
                buf[:n-stop,ch] += y[stop:]


def lufs(y):
    args = [FF,'-hide_banner','-nostats','-f','f32le','-ar',str(SR),'-ac','2',
            '-i','pipe:0','-af','ebur128=framelog=verbose','-f','null','-']
    log = subprocess.run(args, input=y.astype('<f4').tobytes(), capture_output=True,
                         check=True).stderr.decode()
    return float(re.findall(r'I:\s+([-\d.]+) LUFS', log)[-1])


def hot(y):
    # Loudest 100 ms, emphasizing mids. A fixed window also counts the
    # short duration of a tap against its perceived level.
    f = np.fft.rfftfreq(len(y), 1/SR)
    weight = f*f/(f*f+38**2) * np.sqrt((1680**4+2.51*f**4)/(1680**4+f**4))
    a = np.fft.irfft(np.fft.rfft(y,axis=0)*weight[:,None], len(y), axis=0)
    s = np.r_[0,np.cumsum((a*a).sum(axis=1))]
    w = SR//10
    return 10*np.log10(max(s[w:]-s[:-w])/w) - .691


def save(folder, name, buf, target, music=False):
    if not music:
        room(buf, min(len(buf)/SR*.46+.046,.36), .073)
        buf *= gate(np.arange(len(buf))/SR, .00065, min(.025,len(buf)/SR*.15))[:,None]
    buf *= 10**((target - (lufs(buf) if music else hot(buf))) / 20)
    # Transparent soft knee on occasional coincident transients.
    top = .53
    high = np.abs(buf) > top
    buf[high] = np.sign(buf[high])*(top + .265*np.tanh((np.abs(buf[high])-top)/.265))
    if music:
        buf *= 10**((target-lufs(buf))/20)
    # Triangular dither, except at the two silent endpoints of one-shots.
    d = u(-.5,.5,buf.shape) + u(-.5,.5,buf.shape)
    if not music:
        d[[0,-1]] = 0
    pcm = np.rint(buf*32767+d).astype('<i2')
    with wave.open(str(folder/(name+'.wav')), 'wb') as w:
        w.setparams((2,2,SR,0,'NONE',''))
        w.writeframes(pcm.tobytes())


# --- Acoustic voices -----------------------------------------------------
def modes(t, f, ratios, levels, times, bend=0, drift=.016, attack=.001):
    # Fractional frequency change shared across the modes as tension relaxes.
    p = TAU*f*(t+bend*drift*(1-np.exp(-t/drift)))
    y = np.zeros_like(t)
    for r,a,d in zip(ratios,levels,times):
        y += a*np.sin(r*p)*np.exp(-t/d)
    return y*gate(t,attack,min(.025,t[-1]*.18))


def knock(f, length=.21, hard=1):
    t = clock(length)
    a = modes(t, f, [1,1.52,2.34,3.72,5.17,7.38],
              [1,.36,.52*hard,.22*hard,.15*hard,.09*hard],
              np.array([.17,.105,.096,.063,.04,.032])*length, .026, .006)
    grain = noise(t,(760,300,1),(1920,700,.6),(3700,1300,.25))
    return a + hard*.22*grain*np.exp(-t/.008)*gate(t,.0008,.012)


def mallet(f, hold, glass=False):
    t = clock(hold + (.98 if glass else .26))
    if glass:
        a = modes(t,f,[1,2.006,3.01,4.17,5.46,6.8],
                  [.85,.23,.09,.095,.07,.035],[.63,.43,.23,.31,.15,.09],attack=.004)
        a += .19*np.sin(TAU*(f+1.28)*t)*np.exp(-t/.5)*gate(t,.006,.07)
    else:
        a = modes(t,f,[1,2.008,3.96,5.66,9.07],
                  [1,.20,.31,.14,.053],[.29,.14,.079,.041,.018],.012,.012,.002)
    a *= ramp((t[-1]-t)/(.88 if glass else .23))
    a += .18*knock_part(t, f*.68)
    return a


def knock_part(t, f):
    return (np.sin(TAU*f*t)+.5*noise(t,(1100,550,1),(3000,1100,.4))) * (
        np.exp(-t/.009)*gate(t,.001,.01))


def string(f, hold, kind):
    # Pluck position creates harmonic notches. Each mode has its own
    # dissipation and soundboard gain. Felt hammers excite two unison courses.
    bass, felt = kind=='bass', kind=='felt'
    tail = .64 if felt else .19 if bass else .24
    t = clock(hold+tail)
    pos = u(.118,.19) if not bass else u(.19,.29)
    tau = (.52 if bass else .91 if felt else .44)*(285/f)**.22
    bend = (.0018 if felt else .012)*.027*(1-np.exp(-t/.027))
    p = TAU*f*(t+bend)
    y = np.zeros_like(t)
    for k in range(1,min(15 if bass else 11,int(12600/f)+1)):
        board = .85+.23*np.sin(k*f*.018)+.17*np.sin(k*f*.007)
        amp = np.sin(np.pi*pos*k)/np.sin(np.pi*pos) / k**(1.78 if felt else 1.34)
        if bass and k==2:
            amp += .35
        q = p*k*(1+.000058*k*k)
        mode = np.sin(q)
        if felt:
            mode = .62*mode+.38*np.sin(q*1.00148)
        y += board*amp*mode*np.exp(-t*(1+.118*(k-1)**1.6)/tau)
    y *= gate(t,.007 if felt else .003,tail)
    y += (.08 if felt else .17)*knock_part(t,220 if bass else 423)
    return y


def wind(f, hold, scoop=0, slur=False):
    t = clock(hold+.10)
    v = np.sin(TAU*u(4.5,5.25)*t + u(0,2))
    pitch = 1 + scoop*np.exp(-t/.028) + .004*v*ramp(t/.32) - .006*ramp((t-hold)/.09)
    pitch += .0013*np.sin(17*t+.9) + .0009*np.sin(32*t)
    p = phase(f*pitch)
    breath = noise(t,(f,65,1),(f*2,140,.55),(2800,850,.19),(5200,1600,.12))
    pressure = .81+.21*np.sin(np.pi*(t/t[-1])**.73)-.047*v
    color = pressure**3 + .26*np.exp(-t/.104)
    core = np.sin(p)+color*(.31*np.sin(2*p+.3)+.21*np.sin(3*p+.6)
            + .081*np.sin(4*p)+.064*np.sin(5*p+.9)+.027*np.sin(6*p))
    tongue = .038 if slur else .16
    return (core*gate(t,.026 if slur else .059,.095) + breath*(.065+tongue*np.exp(-t/.03))
            *gate(t,.012,.099)) * pressure


def bow(f, hold):
    t = clock(hold+.58)
    y = np.zeros_like(t)
    for shift in (-.0038,.0027):
        p = phase(f*(1+shift+.0025*np.sin(TAU*t*u(4.1,5.1)+u(0,6))))
        for k in range(1,6):
            y += .48*k**-1.52*np.sin(k*p+u(0,5))
    return y*gate(t,.42,.58)


def brush(length):
    t = clock(length)
    return noise(t,(3700,1470,1),(6900,1700,.5))*gate(t,.012,length*.84)*np.exp(-t/length)

# --- Score ---------------------------------------------------------------
# Bass and upper voicing, low to high. Middle C = 60.
chords = {
 'D':(38,54,57,62,64), 'D6':(38,54,59,62,69), 'D/F':(42,50,57,62,64),
 'F#m':(42,52,57,61,64), 'G':(43,54,59,62,69), 'A':(45,55,57,61,64),
 'As':(45,55,59,62,64), 'B7':(35,51,57,59,66), 'Em':(40,52,55,59,62),
 'Bm':(35,54,57,62,64), 'F#7':(42,52,58,61,66), 'E9':(40,52,56,62,66),
 'A/C':(37,52,57,61,64), 'Am':(45,55,60,64,67), 'D7':(38,54,60,62,69),
 'Gm':(43,52,58,62,67), 'Bm/A':(45,54,59,62,66), 'G6':(43,52,57,59,62),
 'A6':(45,54,57,61,64), 'C':(36,52,55,59,64)
}
# One line per bar. Beat, pitch and length in quarter notes.
hop = [(0,66,.41),(.5,69,.34),(1,76,1.29),(2.5,74,.46),(3,71,.66)]
dusk_lines = [
 hop,
 [(0,69,1.44),(2,64,.44),(2.5,66,.39),(3,69,.41),(3.5,73,.41)],
 [(0,71,.42),(.5,74,.29),(1,78,1.15),(2.5,76,.35),(3,74,.64)],
 [(0,76,1.1),(1.5,73,.8),(3,69,.36),(3.5,67,.33)],
 hop,
 [(0,69,.83),(1,66,.38),(1.5,63,1.11),(3,66,.62)],
 [(0,67,.44),(.5,71,.73),(1.5,69,.27),(2,64,.96),(3.5,61,.32)],
 [(0,62,1.77),(2.5,66,.34),(3,69,.32),(3.5,73,.31)],
 [(0,74,1.35),(1.5,71,.34),(2,67,.8),(3,71,.85)],
 [(0,73,1.18),(1.5,69,.36),(2,64,1.42)],
 [(.5,66,.35),(1,69,.7),(2,73,.39),(2.5,76,.38),(3,78,1.34)],
 [(.5,74,1.07),(2,71,.77),(3,69,.34),(3.5,66,.35)],
 [(0,67,.8),(1,71,.43),(1.5,74,.36),(2,81,1.36),(3.5,79,.38)],
 [(0,78,1.42),(1.5,76,.32),(2,73,.76),(3,70,.78)],
 [(0,71,.88),(1,74,.78),(2,76,.82),(3,80,.43),(3.5,78,.37)],
 [(0,76,.92),(1,74,.72),(2,73,.49),(2.5,69,.6)],
 hop,
 [(0,69,1.23),(1.5,64,.39),(2,66,.47),(2.5,69,.33),(3,73,.7)],
 [(0,71,.39),(.5,74,.29),(1,78,1.34),(2.5,76,.36),(3,74,.45),(3.5,71,.35)],
 [(0,69,.96),(1,66,.35),(1.5,64,1.24)],
 [(0,67,.46),(.5,71,.32),(1,78,.79),(2,76,.42),(2.5,74,.35),(3,71,.88)],
 [(0,69,1.27),(1.5,66,.39),(2,63,.88),(3,66,.67)],
 [(0,67,.46),(.5,71,.77),(1.5,69,.34),(2,64,.86),(3,61,.64)],
 [(0,62,1.83),(2.5,57,.32),(3,62,.4),(3.5,64,.36)]
]
waltz = [(0,66,.38),(.5,69,.36),(1,76,.86),(2,74,.39),(2.5,71,.31)]
moon_lines = [
 waltz,
 [(0,69,1.6),(2,66,.53)],
 [(0,67,.43),(.5,71,.33),(1,78,.91),(2,76,.38),(2.5,74,.31)],
 [(0,69,1.87)],
 [(.5,67,.36),(1,71,.72),(2,74,.74)],
 [(0,73,.81),(1,69,.4),(1.5,66,.89)],
 [(0,64,.9),(1,67,.44),(1.5,71,.83)],
 [(0,70,1.33),(1.5,66,.32),(2,64,.61)],
 waltz,
 [(0,69,1.14),(1.5,66,.37),(2,69,.4),(2.5,73,.35)],
 [(0,71,.39),(.5,74,.33),(1,78,.83),(2,76,.4),(2.5,74,.36)],
 [(0,76,1.46),(1.5,73,.89)],
 waltz,
 [(0,69,.82),(1,66,.44),(1.5,63,.83),(2.5,66,.31)],
 [(0,67,.43),(.5,71,.35),(1,69,.72),(2,61,.71)],
 [(0,62,1.9),(2.5,66,.3)],
 [(0,71,1.34),(1.5,74,.38),(2,81,1.32)],
 [(.5,78,1.2),(2,76,.74)],
 [(0,74,.96),(1,71,.42),(1.5,67,.87)],
 [(0,69,1.52),(2,73,.75)],
 [(0,72,1.2),(1.5,69,.37),(2,67,.82)],
 [(0,66,.48),(.5,69,.37),(1,72,.68),(2,76,.37),(2.5,74,.31)],
 [(0,71,1.68),(2,69,.77)],
 [(0,70,1.68),(2,67,.54)],
 waltz,
 [(0,70,1.2),(1.5,73,.38),(2,76,.71)],
 [(0,74,.49),(.5,78,.37),(1,83,.94),(2,81,.39),(2.5,78,.34)],
 [(0,76,1.56),(2,73,.57)],
 [(0,71,.44),(.5,74,.33),(1,78,1.3),(2.5,76,.34)],
 [(0,74,1.25),(1.5,69,.34),(2,66,.63)],
 [(0,67,1.1),(1.5,64,.39),(2,62,.58)],
 [(0,61,1.6),(2,58,.34),(2.5,61,.35)]
]
scores = {
 'dusk':(87.5,4,dusk_lines,
   'D F#m G As:A D/F B7 Em:A D6 Em A F#m Bm G F#7 Bm:E9 Em:A D A/C Bm F#m G D/F:B7 Em:A D6'),
 'moon':(84,3,moon_lines,
   'Bm Bm/A G D/F Em F#m Em F#7 D A/C G A D/F B7 Em:A D6 G D/F Em As:A Am D7 G Gm D F#7 Bm A6 G D/F Em F#7')
}


def score(name):
    tempo, meter, melody, changes = scores[name]
    bars = len(melody)
    moon = name=='moon'
    beat = 60/tempo
    assert len(changes.split()) == bars
    length = frames(beat*meter*bars)
    assert length == frames(beat)*meter*bars
    buf = np.zeros((length,2))
    swing = .013 if moon else .074

    def play(inst, b, note, dur, vol, pan=0, delay=0, link=0):
        f = hz(note+u(-.036,.036))
        hold = dur*beat
        if inst=='wind':
            bend = np.clip(-.014*link,-.085,.063) if link else u(-.048,-.009)
            y = wind(f,hold,bend,link!=0)
        elif inst=='bow':
            y = bow(f,hold)
        elif inst in ('bell','wood'):
            y = mallet(f,hold,inst=='bell')
        else:
            y = string(f,hold,inst)
        put(b,y,vol,pan,delay)

    def put(b,y,vol,pan,delay=0):
        # The players lean forward together, easing back into the cadence.
        pulse = (bar*meter+b)/(8*meter)
        drift = (.054 if moon else .034)*np.sin(TAU*pulse)
        start = (bar*meter+b+swing*(b%1==.5))*beat+delay+drift+u(-.009,.009)
        vol *= [.94,.94,1.06,.91,.98,1.025,1.065,.84][bar%8]
        add(buf,start,y,vol*u(.94,1.06),pan+u(-.04,.04),True)

    for bar, symbol in enumerate(changes.split()):
        one, *two = symbol.split(':')
        a = chords[one]
        z = chords[two[0]] if two else a
        cadence = bar%8==7
        # The two players trade the tune. Spotlight the skip, play the
        # following pair more lightly, give sustained notes space to bloom.
        if moon:
            lead = ['felt','wind','wind','felt'][bar//8]
        else:
            lead = ['wood','wind','pluck'][bar//8]
        for j,(b,n,d) in enumerate(melody[bar]):
            weight = 1. if d>.58 or b==0 else .76 if b%1==0 else .67
            g = dict(felt=.443,wood=.54,wind=.279,pluck=.42)[lead]
            link = 0
            if j:
                old,prev,sustain = melody[bar][j-1]
                if b-old-sustain < .21:
                    link = n-prev
            if lead=='wind' and j+1<len(melody[bar]):
                gap = melody[bar][j+1][0]-b
                if gap-d < .21:
                    d = gap-.054
            stress = 1.09 if b==1 and d>=.75 else .94 if j and b>=meter-1 else 1
            play(lead,b,n,d,g*weight*stress,-.09,.012 if d>.72 else 0,link)
            if (bar%4==0 and j==2) or (moon and bar in (2,10,18,26,28) and j==2):
                play('bell',b,n+12,.5,.084,.32,.022)
            if lead=='pluck' and (d>.6 or bar==16):
                play('wood',b,n,d,.21,.13,.014)
            if moon and lead=='felt' and (d>.6 or bar in (0,24)):
                play('bell',b,n,d,.18,.16,.019)
        play('bass',0,a[0],1.48 if moon else 1.17,.267 if moon else .316,0,-.005)
        if two:
            play('bass',2,z[0],.81,.254,0)
        elif not moon and not cadence:
            play('bass',2 if bar%3 else 2.5,a[0]+(12 if bar%3 else 7),.67,.202)
        if moon:
            # Rock back and forth between harp and felt keys.
            for b,k in [[(.5,1),(1,3),(2,2),(2.5,4)],
                        [(.5,2),(1,4),(1.5,3),(2,1)],
                        [(0,1),(1,2),(1.5,3),(2,4)],
                        [(.5,1),(1,3),(2,2)]][bar%4]:
                if cadence and b>1: continue
                play('pluck',b,(z if b>=2 else a)[k],.77,.139 if b%1 else .18,-.45)
            if bar not in (0,7,15,24,30,31):
                for k in (1,2,3):
                    play('felt',1,a[k],.76,.102,.36,.021*(k-1))
            if bar in range(4,28) and not two:
                for k in (1,3):
                    play('bow',-.08,a[k],2.86,.086, .55 if k==1 else -.47)
            if bar in (3,11,15,19,27):
                for b,k in [(1.5,4),(2,3),(2.5,2)]:
                    play('bell',b,z[k]+12,.44,.106,.45)
            if bar in (7,23,31):
                # Let the last overtone hang into the next downbeat.
                play('bell',1.5,a[3]+12,.86,.112,.37)
            if bar in (12,24,28):
                play('pluck',.90,melody[bar][2][1]-2,.073,.176,.12)
            if 8<=bar<16 or 20<=bar<24:
                put(0,knock(187,.24,.36),.12,.12)
                put(2,brush(.21),.026,.33)
        else:
            patterns = [[(.5,1),(1,3),(1.5,2),(2.5,4),(3,2)],
                        [(0,1),(1,2),(1.5,4),(2,3),(3.5,2)],
                        [(.5,2),(1,3),(2,1),(2.5,2),(3,4)],
                        [(0,1),(.5,3),(1,2),(2.5,1),(3,3)]]
            for b,k in patterns[bar%4]:
                if cadence and b>=2: continue
                play('felt' if bar>=16 else 'pluck', b, (z if b>=2 else a)[k],.71,
                     .175 if b%1 else .202,-.38)
            for b in ([1] if cadence else [1,3]):
                for k in [1,2,3]:
                    play('felt',b,(a if b==1 else z)[k],.49,.106,.4,.014*k)
            if bar in (1,3,9,11,15,17,19):
                for b,k in [(1.5,4),(2,3),(2.5,2)]:
                    play('wood' if bar>=8 else 'bell',b,a[k]+12,.37,.128,.43)
            if bar in (2,6,10,14,18,22):
                put(3.42,brush(.217),.049,.32)
                put(3.75,knock(462,.119,.51),.078,.21)
            if bar in (4,16,20):
                play('pluck',.88,melody[bar][2][1]-2,.089,.204,.16)
            # The mortar, the pestle, and a basket of rice.
            for b in ([0] if cadence else [0,2.5]):
                put(b,knock(128,.28,.24),.212 if b==0 else .128,-.08)
            for b in ([1] if cadence else [1,3]):
                put(b,knock(377 if b==1 else 326,.14,.64),.097,.28,.016)
            for b in np.arange(.5,2 if cadence else 4,.5):
                if b%1 or bar%8 in (2,5,6):
                    put(b,brush(u(.073,.124)),.032 if b%1 else .018,-.34)
    room(buf,2.65 if moon else 1.61,.245 if moon else .164,True)
    return buf,dict(tempo=tempo,beats_per_bar=meter,bars=bars,seconds=length/SR)

# --- Foley ---------------------------------------------------------------
def blank(seconds):
    return np.zeros((frames(seconds),2))


def rubber(seconds, curve, attack=.002, decay=.08, bite=.39):
    # Elastic body. Phase modulation concentrates the buzz at the impact.
    t = clock(seconds)
    p = phase(path(t,curve))
    y = np.sin(p+bite*np.sin(2.04*p)*np.exp(-t/.029))
    y += bite*(np.sin(2*p+.16)+.52*np.sin(3*p)+.32*np.sin(4.13*p))
    return y*gate(t,attack,seconds*.29)*np.exp(-t/decay)


def pop(f, length, ratio=1.83):
    return rubber(length,[(0,f),(.22*length,f*1.14),(.74*length,f*ratio),
                          (length,f*ratio*.97)],.0016,length*.44,.27)


def splat(buf, at, size, power, recoil):
    add(buf,at,rubber(.216,[(0,368*size),(.009,186*size),(.049,105*size),
                             (.12,128*size),(.2,91*size)],decay=.059),power)
    t = clock(.105)
    skin = noise(t,(410,215,1),(1220,380,.5),(2820,1050,.25))
    add(buf,at,skin*gate(t,.0012,.067)*np.exp(-t/.028),.61*power)
    # The thin outer layer wrinkles into a higher, short-lived resonance.
    add(buf,at+.009,rubber(.094,[(0,882*size),(.021,476*size),(.09,373*size)],
                            .003,.034,.54),power*.41,-.09)
    for i in range(10):
        dt = u(.004,.079)
        add(buf,at+dt,pop(u(460,1420)*size,u(.008,.033),u(.74,1.58)),
            power*u(.06,.18),u(-.42,.42))
    # The dough sticks, pulls taut and springs back against the surface.
    add(buf,at+recoil,pop(288*size,.108,1.92),power*.54,.08)
    add(buf,at+recoil+.049,pop(557*size,.071,1.38),power*.23,-.14)


def breeze(length, up=False):
    t = clock(length)
    env = gate(t,.21*length,length*.72)
    fine = noise(t,(1350,645,1),(3650,1540,.16))
    low = noise(t,(340,221,1))
    x = t/length if not up else 1-t/length
    return env*(low*(.55+x)+fine*(1-x)**2)


def groan(version):
    # Stick-slip motion excites the same timber repeatedly. Tiny changes
    # of period give a strained pitched rasp that breaks into separate ticks.
    dur = [.51,.47,.55][version]
    buf = blank(dur)
    curve = [[(0,84),(.32,152),(.6,122),(.76,68),(1,37)],
             [(0,73),(.27,96),(.52,172),(.83,106),(1,44)],
             [(0,107),(.23,141),(.47,111),(.69,156),(1,41)]][version]
    t = clock(dur)
    p = phase(np.interp(t/dur,*zip(*curve)))
    tension = (.46+.43*np.sin(TAU*t*3.25+.4)**2)*gate(t,.004,.094)
    add(buf,0,tension*(np.sin(2*p)+.47*np.sin(3*p)+.29*np.sin(5*p)),.22)
    add(buf,0,tension*noise(t,(500,165,1),(1350,420,.39)),.075)
    add(buf,0,knock(276,.114,.49),.44)
    tick = 0.
    while tick<dur-.036:
        rate = np.interp(tick/dur,*zip(*curve))
        grain = modes(clock(.048),u(485,524),[1,1.64,2.71,4.41],
                      [1,.44,.26,.17],[.009,.007,.004,.003],attack=.00065)
        add(buf,tick,grain,(.17+tension[frames(tick)])*u(.41,.88),.1)
        tick += u(.89,1.11)/rate
    add(buf,dur-.106,knock(204,.1,.7),.56,-.14)
    return buf


def effects():
    buf = blank(.2)
    add(buf,0,knock(510,.099,.54),.58)
    add(buf,.019,pop(733,.093,1.19),.48)
    add(buf,.016,mallet(440,.035)[:frames(.16)]*gate(clock(.16),.001,.112),.24)
    yield 'select',buf,-21.5
    for i,f in enumerate((701,643),1):
        buf = blank(.10)
        add(buf,0,knock(f,.075,.33),.78)
        add(buf,.004,brush(.053),.043)
        yield 'move'+str(i),buf,-27
    for i,s in enumerate((.94,1.065),1):
        buf = blank(.4)
        add(buf,0,pop(174*s,.076,1.67),.84)
        add(buf,.012,pop(537*s,.033,1.41),.23)
        add(buf,.008,rubber(.341,[(0,246*s),(.061,184*s),(.244,85*s),
                                   (.34,68*s)],.038,.147,.55),.93)
        add(buf,.005,breeze(.367),.415,-.2)
        add(buf,.06,breeze(.32),.296,.34)
        yield 'throw'+str(i),buf,-18
    for i,(size,back) in enumerate([(1,.09),(.91,.109),(1.09,.072),(.97,.122)],1):
        buf = blank(.30)
        splat(buf,0,size,1,back)
        yield 'stick'+str(i),buf,-15.8
    buf = blank(.8)
    add(buf,0,pop(208,.128,1.94),.66)
    for i in range(9):
        add(buf,.022+i*.021,pop(u(315,750),u(.017,.062)),.17,u(-.45,.45))
    for at,f in [(0,293.66),(.11,440),(.213,587.33)]:
        add(buf,at,mallet(f,.12),.38,.18-at)
    add(buf,.226,knock(243,.29,.46),.82)
    add(buf,.232,knock(381,.23,.58),.48,.13)
    add(buf,.236,mallet(880,.15,True),.155,-.17)
    yield 'glue',buf,-16.5
    for i in range(3):
        yield 'creak'+str(i+1),groan(i),-17
    for i,f in enumerate((328,355,311),1):
        buf = blank(.18)
        add(buf,0,knock(f,.163,u(.63,.87)),1)
        add(buf,.003,rubber(.121,[(0,221),(.019,143),(.115,117)],decay=.031),.7)
        add(buf,.026,knock(f*.79,.081,.41),.17,.19)
        yield 'bump'+str(i),buf,-22
    buf = blank(.8)
    for at,n in [(0,57),(.128,62),(.236,69)]:
        add(buf,at,mallet(hz(n),.205),.6)
        add(buf,at,knock(hz(n)*.75,.126,.57),.52)
    add(buf,.234,wind(hz(74),.33,-.115),.36)
    for j,at in enumerate([.32,.425,.512,.583,.64,.689]):
        add(buf,at,knock(248-j*6,.086,.57),.34-j*.039,j*.084-.2)
    yield 'go',buf,-15
    buf = blank(1.)
    for at,n in [(0,76),(.128,81),(.274,78)]:
        add(buf,at,mallet(hz(n),.21,True),.42,at*1.6-.25)
        add(buf,at,string(hz(n-12),.236,'felt'),.56)
    add(buf,.222,brush(.507),.041,-.12)
    yield 'hint',buf,-17
    buf = blank(.30)
    add(buf,0,pop(374,.042,.85),.29)
    add(buf,0,pop(612,.19,2.17)[::-1],.39)
    add(buf,0,breeze(.216,True)[::-1],.23)
    add(buf,.083,rubber(.179,[(0,196),(.091,355),(.178,712)],.071,.22),.75)
    add(buf,.201,knock(424,.091,.46),.53)
    yield 'undo',buf,-18.7
    buf = blank(2.8)
    splat(buf,0,.91,1.03,.063)
    add(buf,.008,knock(177,.304,.78),.72)
    # Two corners of the lid touch in close succession, then the latch.
    add(buf,.27,brush(.135),.112)
    for at,f,amp in [(.375,235,.88),(.39,369,.84),(.488,716,.49)]:
        add(buf,at,knock(f,.238,.96),amp,-.11 if f==235 else .12)
    for at,n,d in [(.57,66,.145),(.75,69,.134),(.93,76,.31),
                   (1.296,74,.17),(1.49,71,.24),(1.79,74,.61)]:
        add(buf,at,mallet(hz(n),d),.48,-.09)
        add(buf,at,wind(hz(n),d,-.045),.27,.13)
    for at,ch in [(.56,'D6'),(1.27,'As'),(1.79,'D6')]:
        for k,n in enumerate(chords[ch]):
            add(buf,at+k*.027,string(hz(n),.59,'pluck'),.41 if k==0 else .255,(k-2)*.18)
    for at,n in [(1.82,78),(1.94,81),(2.05,86)]:
        add(buf,at,mallet(hz(n),.26,True),.135,.28)
    yield 'win',buf,-13.3
    buf = blank(1.6)
    add(buf,0,knock(355,.127,.74),.62)
    add(buf,.043,breeze(.703),.154)
    t = clock(.735)
    f = path(t,[(0,551),(.091,697),(.19,641),(.48,369),(.73,134)])
    p = phase(f*(1+.013*np.sin(45*t)))
    add(buf,0,gate(t,.018,.135)*(.7-.39*t)*(np.sin(p)+.27*np.sin(2*p)+
        .11*np.sin(3*p)+.074*noise(t,(1500,610,1))),.81)
    add(buf,.817,knock(165,.236,.62),.84)
    add(buf,.817,rubber(.259,[(0,167),(.038,91),(.24,82)],decay=.063,bite=.56),.75)
    for at,n,d in [(.852,50,.102),(1.052,49,.321)]:
        add(buf,at,string(hz(n),d,'bass'),.41)
        add(buf,at,wind(hz(n+12),d,.065),.52)
    add(buf,1.312,knock(446,.141,.47),.26,.34)
    yield 'fail',buf,-13.8


def main():
    folder = Path(sys.argv[1] if len(sys.argv)>1 else 'out')
    folder.mkdir(parents=True,exist_ok=True)
    start = time.perf_counter()
    metadata = {}
    for name in scores:
        y,metadata[name] = score(name)
        save(folder,name,y,-18.45 if name=='moon' else -17.85,True)
    (folder/'music.json').write_text(json.dumps(metadata,indent=2)+'\n')
    count = 2
    for name,y,level in effects():
        save(folder,name,y,level)
        count += 1
    print(f'{count} WAVs in {time.perf_counter()-start:.2f} seconds')


if __name__=='__main__':
    main()
