#!/opt/homebrew/bin/python3
"""Sumlight • The Keeper's Book. Original score and Foley, entirely synthesized."""
import json
import math
from pathlib import Path
import sys
import time
import wave
import numpy as np

SR = 44100
TAU = 2 * math.pi
SEED = 761023
rng = np.random.default_rng(SEED)
sin, exp = np.sin, np.exp
rand = lambda a, b: rng.uniform(a, b)


def clock(seconds):
    return np.arange(round(SR * seconds), dtype='f') / SR


def ramp(x):
    return np.clip(x, 0., 1.)


def ease(x):
    u = ramp(x)
    return u*u*(3-2*u)


def envelope(t, attack, decay, power=1):
    return ease(t/attack) * exp(-t/decay) * ramp(1-t/(len(t)/SR))**power


def noise(t, low, high, resonance=0):
    """Gaussian excitation through smooth spectral skirts. Extend before trimming."""
    n = 1 << (len(t)+128).bit_length()
    f = np.fft.rfftfreq(n, 1/SR).astype('f')
    filt = (1 - exp(-(f/low)**2)) * exp(-(f/high)**2)
    if resonance:
        filt *= 1 + 3*exp(-((f-resonance)/(.18*resonance))**2)
    a = np.fft.irfft(np.fft.rfft(rng.standard_normal(n, dtype='f'))*filt)[:len(t)]
    return a / max(a.std(), .00001)


def stereo(p):
    return math.sqrt(1-p), math.sqrt(1+p)


def add(buf, sound, at, pan=0., gain=1., loop=False):
    n = len(buf)
    j = round(at*SR)
    if loop:
        j %= n
    l, r = stereo(pan)
    start = 0
    while start < len(sound) and j < n:
        count = min(len(sound)-start, n-j)
        s = sound[start:start+count]
        buf[j:j+count, 0] += s * (gain*l)
        buf[j:j+count, 1] += s * (gain*r)
        start += count
        j = 0 if loop else n


def room(mix, send, size, width, loop, echo=0):
    """Two diffuse returns with discrete wall reflections and a darker late field."""
    n = len(mix)
    length = n if loop else 1 << (n+round(size*SR)).bit_length()
    mono = send.mean(axis=1)
    x = np.fft.rfft(mono, length)
    reflections = []
    for ch in range(2):
        t = clock(size)
        y = np.zeros(length, 'f')
        for band, limit, level in [(4100, .49, .46), (2250, .82, .76), (900, 1.15, .66)]:
            tail = noise(t, 245, band)*exp(-6.9*t/(size*limit))*ease((t-.017)/.046)
            y[:len(t)] += level * tail / np.linalg.norm(tail)
        for ms, gain in [(16,.38), (28,.32), (42,-.24), (61,.22), (89,-.15)]:
            y[round((ms+rand(-3, 3))*SR*.001)] += gain
        if echo:
            for k in range(1, 5):
                pos = round(SR*echo*k)
                y[pos:pos+9] += np.hanning(9)*(.26 if k%2 == ch else .15)*(.52**k)
        reflections.append(np.fft.irfft(x*np.fft.rfft(y), length)[:n])
    # Keep some of each reflection in the middle on a single phone speaker.
    for ch in range(2):
        mix[:,ch] += width*(.77*reflections[ch]+.23*reflections[1-ch])


def weighted(x, block):
    """Approximate BS.1770 using the K filter energy response on overlapping windows."""
    n = 16384 if block > .2 else 4096
    w = np.hanning(n).astype('f')**.5
    z = np.exp(-1j*TAU*np.fft.rfftfreq(n))
    h = (1.53084123-2.65097999*z+1.16907908*z*z)/(1-1.66365511*z+.71259543*z*z)
    h *= (1-2*z+z*z)/(1-1.98916967*z+.98919904*z*z)
    filt = np.abs(h).astype('f')**2
    pad = np.pad(x, ((n//2,n//2),(0,0)))
    a = np.lib.stride_tricks.sliding_window_view(pad, n, axis=0)[::n//2]
    powers = (abs(np.fft.rfft(a*w))**2*filt).sum(axis=(1,2))*4/n**2
    if block < .2:
        power = np.convolve(powers, [.25,.5,.25], 'same').max()
    else:
        power = powers[powers > powers.mean()*.1].mean()
    return -.691+10*math.log10(max(1.e-12, power))


def save(path, x, target, music=False):
    if not music:
        x *= ease((len(x)-1-np.arange(len(x), dtype='f'))/(SR*min(.045, len(x)/SR*.18)))[:,None]
    block = .4 if music else .09
    x *= 10**((target-weighted(x, block))/20)
    # Transparent below the knee. Leave room for reconstruction between samples.
    if np.max(abs(x)) > .62:
        def round_peaks(a):
            over = np.maximum(abs(a)-.54, 0.)
            return np.where(over>0, np.sign(a)*(.54+.23*np.tanh(over/.23)), a)
        x = round_peaks(x)
        x *= 10**((target-weighted(x, block))/20)
        x = round_peaks(x)
    dither = rng.random(x.shape, dtype='f') - rng.random(x.shape, dtype='f')
    pcm = np.rint(32767*x + dither).astype('<i2')
    if not music:
        pcm[0] = pcm[-1] = 0
    with wave.open(str(path), 'wb') as f:
        f.setparams((2, 2, SR, 0, 'NONE', 'PCM'))
        f.writeframes(pcm.tobytes())


# Score notation: capitals raise a note by a semitone. A digit gives the octave.
def pitch(name):
    if not isinstance(name, str):
        return name
    return (int(name[1])+1)*12+'c d ef g a b'.index(name[0].lower())+int(name[0].isupper())


def hz(m):
    return 440*2**((pitch(m)-69)/12)


# Decay time, attack, string stiffness, relative modal gains, soundboard noise.
PLUCK = {
    'felt': (1.12,.006,.00032,[1,.57,.23,.125,.05,.067,.043,.016,.014],.073),
    'harp': (.85,.003,.00013,[1,.5,.145,.034,.124,.055,.014,.043],.071),
    'pizz': (.28,.005,.00048,[1,.78,.49,.25,.11,.08,.084,.043],.132),
    'bass': (.55,.009,.00018,[.9,1,.64,.28,.18,.063,.05,.055],.089),
    'wood': (.215,.003,.0,[1,.24,.071,.039],.075),
    'bell': (.78,.002,.0,[1,.19,.14,.078,.049,.018],.022),
    'brass': (.49,.003,.0,[1,.32,.192,.074,.093,.032],.036),
}
WIND = {
    # Harmonic content, attack, release, vibrato in cents, air.
    'reed': ([1,.13,.48,.059,.17,.029,.066,.022,.035],.043,.115,10,.028),
    'pipe': ([1,.25,.088,.035,.01],.061,.14,15,.046),
    'horn': ([.75,.93,.59,.35,.18,.082,.034,.02],.077,.17,8,.018),
    'bow': ([.83,.68,.42,.32,.27,.16,.11,.075,.058,.045],.118,.285,15,.043),
    'veil': ([1,.51,.32,.18,.115,.082,.05],.29,.53,9,.026),
    'choir': ([1,.41,.275,.086,.035],.18,.41,12,.021),
}


def string_note(kind, f, dur, touch):
    decay, attack, stiff, partials, air = PLUCK[kind]
    decay *= (330/f)**.28 * rand(.94,1.06)
    release = min(decay, .08 if kind in ('bass','pizz') else .36)
    t = clock(min(dur+release*1.8, decay*5))
    phase = t * (TAU*f)
    a = np.zeros_like(t)
    if kind in ('wood','brass','bell'):
        ratios = {'wood':[1,3.988,9.16,12.6], 'bell':[1,2.006,3.016,5.42,6.83,8.9],
                  'brass':[1,2.01,2.74,4.08,5.38,6.76]}[kind]
    else:
        ratios = [k*math.sqrt(1+stiff*(k*k-1)) for k in range(1, len(partials)+1)]
        phase += (.22 if kind == 'bass' else .076)*(1-exp(-55*t))
    for i, (ratio, vol) in enumerate(zip(ratios, partials)):
        if f*ratio > 13400:
            break
        g = vol*math.exp(-.5*(ratio*f/4380)**2)*touch**(.42*min(i,3))
        modal = sin(phase*ratio+rand(-.7,.7))
        if i < 3 and kind in ('felt','harp','bell'):
            modal = .68*modal+.34*sin(phase*(ratio*1.0018)+rand(-.25,.25))
        a += g*modal*exp(-t*((1+i*.65)/decay))
    m = min(len(t),round(.098*SR))
    a[:m] += air*noise(t[:m],130,4950 if kind in ('harp','bell','brass') else 2250,460)*exp(-t[:m]*55)
    if kind in ('felt','bass','pizz'):
        a[:m] += .21*sin(t[:m]*(TAU*rand(99,125)))*exp(-t[:m]*35)
    return a*ease(t/attack)*ease((len(t)/SR-t)/release)


def wind_note(kind, f, dur, touch, lean):
    levels, attack, release, depth, air = WIND[kind]
    attack = min(attack*rand(.85,1.13),dur*.45)
    t = clock(dur+release)
    swell = ease(t/attack)*ease((t[-1]-t)/(release+dur*.09))
    swell *= .85 + .15*sin(t*(math.pi*1.3/dur)) + .021*sin(t*32)
    vib = depth*ease(t/.31)*sin(t*rand(28,35)+rand(0,TAU)+.25*sin(t*10))
    cents = vib + lean*exp(-t/.039) + 3*sin(t*rand(5,9))
    phi = TAU*f*(t+np.cumsum(cents, dtype='f')*(math.log(2)/(1200*SR)))
    a = np.zeros_like(t)
    ensemble = kind in ('veil','bow','choir')
    for k, vol in enumerate(levels,1):
        if k*f > 9000:
            break
        g = vol*math.exp(-.5*(k*f/(1900 if ensemble else 2850))**2)
        theta = phi*k+rand(0,TAU)
        wavelet = sin(theta)
        if ensemble:
            wavelet = .68*wavelet+.48*sin(theta+rand(0,TAU)+t*(TAU*k*f*.0031)+.4*k*sin(t*8))
        a += g * touch**(.33*min(k-1,4))*wavelet*(.65+.35*swell if k>1 else 1.)
    breath = noise(t, 330, 5340, min(2600,f*3.4))
    a += air*breath*(1+1.25*exp(-t*17)+.22*sin(t*19))
    if not ensemble:
        a *= 1+.062*sin((t/dur)*TAU-.91)
    return a*swell


# Root and four upper voices. The bass moves independently through inversions.
CHORDS = {
    'D':'d2 a3 d4 F4 a4', 'D9':'d2 a3 e4 F4 a4', 'D6':'d2 b3 d4 F4 a4',
    'D/F':'F2 a3 d4 F4 a4', 'D/A':'a2 a3 d4 F4 a4', 'DM':'d2 a3 C4 F4 a4',
    'G':'g2 b3 d4 g4 b4', 'G9':'g2 a3 d4 g4 b4', 'GM':'g2 b3 d4 F4 a4',
    'G/B':'b2 b3 d4 g4 b4', 'G/D':'d2 b3 d4 g4 b4', 'Gm':'g2 A3 d4 g4 a4',
    'A':'a2 a3 C4 e4 a4','A7':'a2 g3 C4 e4 a4','As':'a2 a3 d4 e4 a4',
    'A/C':'C2 a3 C4 e4 a4', 'A6':'a2 a3 C4 F4 a4', 'A/G':'g2 a3 C4 e4 a4',
    'Bm':'b2 b3 d4 F4 b4', 'B9':'b2 a3 C4 d4 F4','Bm/A':'a2 b3 d4 F4 b4',
    'B7':'b2 a3 D4 F4 b4','Em':'e2 b3 d4 g4 b4','Em9':'e2 b3 d4 F4 g4',
    'E':'e2 b3 e4 G4 b4','E/G':'G2 b3 d4 e4 G4','Em/G':'g2 b3 e4 g4 b4',
    'F':'F2 A3 C4 F4 a4','F7':'F2 A3 C4 e4 F4','Fm':'F2 a3 C4 F4 a4',
    'Fs':'F2 b3 C4 e4 F4','C':'c2 g3 c4 e4 g4','C9':'c2 g3 d4 e4 g4',
    'C/E':'e2 g3 c4 e4 g4','Am':'a2 a3 c4 e4 a4', 'Am7':'a2 g3 c4 e4 a4',
    'Bm/F':'F2 b3 d4 F4 b4','Em/B':'b2 b3 e4 g4 b4','D7':'d2 a3 c4 F4 a4',
}

# Each line is four bars. Durations are counted in eighths. A dash holds space.
# The first two bars of "Foot of the tower" supply the lamp's musical signature.
SCORE = {
'title': (75,4, 2.6,.265, """
D9 GM Bm As
D/F G Em A
Bm Fm G D/A
Em9 A7 D6 As
""", """
d42 a4 b43 F42 | e43 d4 d42 - a3 | b32 d42 F4 a42 F4 | e44 -2 e4 F4
a43 b4 a4 F4 e42 | d42 b33 - d4 e4 | g42 F4 e42 b3 d42 | C45 - a3 C4
d43 F4 b42 a42 | C52 a43 F4 e42 | b42 a4 g42 F4 e4 d4 | F44 -2 a4 F4
e42 b4 a43 g42 | F43 e4 C42 e42 | d45 - a3 b3 | e43 d4 C42 -2
""", "reed reed felt felt pipe pipe pipe pipe bow bow pipe pipe reed reed felt bell"),
'floor0': (80,4, 1.56,.187, """
D6 D/F G A
D GM Em A7
Bm Fm G D/F
Em Gm D/A A7
D6 G9 D/F As
""", """
-2 d4 F4 a42 - F4 | e4 F42 - d42 a32 | b33 d4 g42 F4 e4 | C43 -3 a32
d42 a4 b42 - F42 | e43 d4 d42 -2 | - b3 e42 g42 e4 d4 | C42 a33 -3
-2 F4 b4 a4 F4 d42 | C42 a32 -4 | b32 d4 g42 b4 a4 g4 | F43 e4 d42 -2
g42 F4 e42 d4 b32 | -2 d42 g4 d4 A32 | a33 d4 F42 - d4 | e44 -4
a42 F4 d43 -2 | - d4 e4 g42 F4 e42 | d43 a3 b32 d42 | e42 -2 a32 -2
""", "wood wood reed reed reed reed wood wood felt felt pipe pipe reed reed reed wood wood wood felt wood"),
'floor1': (60,3, 3.55,.342, """
B9 GM D9 As
Em9 Bm/F G F7
Bm Bm/A GM D/F
C9 Em As A
GM Fm Em9 Fs
""", """
-3 F42 a4 | b44 -2 | a43 F4 e42 | d43 -3
- b32 e43 | F43 d4 b32 | g43 F4 e4 d4 | C44 -2
b32 F4 g43 | d42 C43 b3 | a32 d4 F43 | e44 d42
c43 g4 a42 | b43 g4 e42 | d43 e4 a32 | C44 -2
-2 b42 a4 F4 | C53 a4 F42 | e42 - d4 b32 | C43 -3
""", "felt felt pipe pipe harp harp pipe pipe reed reed reed reed bell bell bow bow pipe pipe felt felt"),
'floor2': (96,4, 1.92,.214, """
G D/F Em D
G9 A6 Bm D7
G D/F E As
A G/B D/A A7
D9 GM Fm Bm
Em D/F G D7
""", """
g42 d5 e53 b42 | a43 g4 F42 d42 | e42 g4 b42 g4 F4 e4 | d43 -3 a42
b43 a4 g42 d42 | C42 e4 F43 - e4 | d42 b32 - d4 F42 | a43 F4 c42 -2
-2 b3 d4 g42 a4 b4 | a42 F4 d42 -2 d4 | e43 b4 G42 e42 | d42 e43 -3
-2 e4 a4 C52 b4 a4 | g42 d5 b43 g42 | F43 a4 d52 a42 | e43 -2 g4 F4 e4
d42 a4 b43 F42 | e43 d4 b32 -2 | a32 C4 F42 e4 C42 | d45 -3
b42 g4 e43 d4 e4 | F42 a4 F4 d42 a32 | b33 d4 g42 b42 | a42 F4 e4 d42 -2
""", "pipe pipe wood wood reed reed reed reed harp harp harp harp pipe pipe pipe pipe reed reed bell bell pipe pipe wood wood"),
'floor3': (96,4, 2.12,.215, """
Bm Bm/A G F7
Bm D/A E/G G
Em Bm/F G Fs
D9 A/C G/B A
Bm G D/F Em
C9 G/B Fs F7
""", """
b32 F4 g43 d42 | C43 b3 b32 -2 | -2 d4 e4 g4 F4 d42 | C43 -3 A32
b33 d4 F42 b42 | a43 F4 d42 -2 | e42 b4 G43 e42 | d44 -4
-2 b3 e4 g42 F4 e4 | d43 F4 b32 - d4 | g42 a4 b42 a4 F42 | e42 C43 -3
d42 a4 b43 F42 | e43 d4 C42 a32 | b32 d42 g4 F4 e4 d4 | e45 -3
-2 d4 F4 b42 F4 d4 | g43 F4 d42 b32 | a33 d4 F4 a4 F42 | e44 -2 d4 e4
g42 c52 b4 g4 e42 | d42 g4 F43 d42 | C42 e4 F42 e4 C42 | A34 -4
""", "horn horn brass brass reed reed horn horn pizz pizz bow bow pipe pipe pipe pipe harp harp reed reed horn horn horn horn"),
'floor4': (64,4, 4.38,.362, """
GM A/G Fm B9
Em9 D/F G9 As
Bm Fm G D9
Em Gm D/A A
""", """
-2 d43 a4 b42 | a44 - e43 | F45 e4 C42 | d44 -4
b32 F4 g43 d42 | e43 d4 a33 - | b33 d4 g42 b42 | a45 -3
d52 C5 b43 F42 | a44 -2 e42 | g43 F4 d42 b32 | a35 -3
e42 b4 d53 b42 | A44 g42 d42 | F43 e4 d44 | e44 -4
""", "pipe pipe pipe pipe bow bow bow bow bell bell reed reed pipe pipe pipe pipe"),
'boss': (115.2,4, 1.79,.194, """
Bm G D/F F7
Bm A G F7
Em Bm/F G A
D9 GM Em A7
Bm G E Fs
G D/F Em F7
""", """
b32 F4 g42 d4 b32 | - d4 g4 b42 g4 d42 | a32 d4 F42 a4 F4 d4 | C42 - A3 C4 e4 F42
b42 F4 b4 d52 b42 | C52 a42 e4 a42 - | g4 a4 b42 d52 g42 | F42 e4 C42 - A32
- b3 e4 g4 b42 g42 | F4 d4 b32 -2 d4 F4 | g43 a4 b4 d52 b4 | C52 e52 -2 e42
d42 a4 b43 F42 | e43 d4 d42 b32 | e4 F4 g42 b42 g4 e4 | C43 e4 a42 -2
-2 b4 d5 F52 d52 | b4 g4 d42 -2 g42 | G42 b4 e52 b4 G42 | F43 e4 C42 -2
g42 b4 d52 b4 g42 | F4 a4 d52 a42 F42 | e42 b4 g4 e4 d4 b32 | A32 C4 e4 F42 -2
""", "horn horn reed reed pipe pipe pipe pipe reed reed reed reed horn horn horn horn wood wood reed reed pipe pipe horn horn"),
'ending': (72,3, 2.96,.297, """
D6 GM D/F As
Bm Fm G D/F
Em A7 D D7
GM A/G Fm B7
Em9 A7 D6 D9
""", """
d42 a4 b42 F4 | e43 d4 d42 | - a3 d4 F42 a4 | e44 -2
b32 d4 F42 b4 | a43 F4 e42 | g42 F4 e4 d42 | a34 -2
b32 e4 g42 b4 | a43 e4 C42 | d44 - a3 | c43 d4 F42
g42 d5 e52 b4 | a43 g4 e42 | F42 a4 C52 a4 | b43 F4 D42
e42 b4 a42 g4 | F43 e4 C42 | d45 - | -6
""", "felt felt felt felt reed reed reed reed bow bow bow bow pipe pipe pipe pipe reed reed felt bell"),
}

# Second voices answer across the gaps, and meet the tune in thirds at cadences.
ANSWERS = {
'title': [('bell',.31,0,'-2 a5 b53 F52|e53 d5'), ('harp',.43,3,'-2 a3 d4 e42'),
          ('bow',.31,4,'d33 F3 a34|b34 d44|b33 a3 g32 b32|a35'),
          ('felt',.48,8,'-2 d4 F4 a42 d42|-2 C42 e42 a32|-2 g3 b3 d42 g42|d43 e4 F4 a4 d52'),
          ('pipe',.35,14,'-2 a42 b43 F4|e44')],
'floor0': [('pizz',.58,1,'-3 F3 a32 d42'),('bell',.32,5,'-4 b4 d5 g52'),('reed',.42,9,'-3 a3 C4 e4 F42'),
           ('felt',.46,12,'b34 g34|A34 d44|d44 a34|C42 e4 g4 a42 C42'),
           ('pizz',.52,16,'-4 b32 a32|g32 d42 -2 b32')],
'floor1': [('bell',.32,3,'-2 e53 a4|b43'),('felt',.49,6,'-3 b32 g3|F33 A3 C42'),
           ('pipe',.3,11,'-2 F44|g44 e42|d43 b33'),('harp',.41,15,'-2 a4 e5 C52|d54')],
'floor2': [('pizz',.48,3,'-2 F3 a3 d42 F42'),('pipe',.35,6,'-3 F4 b42 d52|c53 a4 F42'),
           ('wood',.59,11,'-3 a3 d4 e4 a42'),('reed',.34,13,'b32 d42 g42 d42|a33 d4 F42 d42|C44'),
           ('pipe',.35,19,'-2 F4 a4 b43 F4|e43 d4 b32'),('bell',.38,23,'-4 a42 c52')],
'floor3': [('brass',.36,1,'-4 b3 d4 F42'),('horn',.36,3,'-3 C4 e4 C4 A32|b34'),
           ('reed',.47,7,'-3 g3 b3 d4 g42|e43 d4 b32 g32|F33 b3 d42 F42'),
           ('felt',.5,15,'-3 C4 e4 a4 C52|d53'), ('bow',.38,18,'d34 a34|b32 g34 b32|c44 g34|b34 d44|C45')],
'floor4': [('felt',.48,1,'-2 C42 e42 a32|a33 C4 F42 a42|-2 d42 F43 a4'),
           ('bell',.28,7,'-3 e5 a43 e5'),('pipe',.39,8,'F44 d44|C45 e43|d44 -4|-4 F43 e4'),
           ('harp',.38,14,'-3 d4 a4 d52 F5|e54 C52 a42')],
'boss': [('wood',.59,0,'-4 F42 b32|d42 b32'),('horn',.36,4,'d42 b3 d4 F44|e42 C42 a32 C42|d44 g44|A34'),
         ('pipe',.45,9,'-3 F4 b42 d52|b42 d52 g42 b42|a44'),
         ('bell',.46,12,'d52 a5 b53 F52|e53 d5 d52'),('horn',.47,16,'b33 d4 F42 b32|g32 b3 d4 g42 d42'),
         ('reed',.53,23,'-4 A3 C4 e4 F4')],
'ending': [('bell',.24,1,'-3 b4 d52|a44'),('felt',.48,7,'-3 d4 F4 a4|g43 e43|C43 a33'),
           ('bow',.29,12,'b33 d43|C43 a33|a33 C43|b34'), ('wood',.36,19,'- b3 a33')],
}

# Performed dynamics, stereo seating and room sends.
SEAT = {'reed':(.82,-.11,.94), 'pipe':(.97,.16,1.24), 'bow':(.87,-.21,1.17),
        'horn':(.76,.09,1.), 'choir':(.75,.12,1.47), 'veil':(.74,-.12,1.28),
        'pizz':(1.06,.24,.73),'felt':(1.05,-.13,.91),'harp':(1.04,.27,1.04),
        'wood':(1.35,-.24,.71),'bell':(.76,.22,1.31),'bass':(.89,-.02,.36),
        'brass':(.86,-.29,.97)}
DYNAMICS = {
    'title':[.9,1,1.09,.88], 'floor0':[.91,1,.84,1.04,.89],
    'floor1':[.79,.93,1.04,.91,.8], 'floor2':[.95,.94,.9,1.,.94,.93],
    'floor3':[.97,1.02,.81,.94,1.08,.93], 'floor4':[.83,.96,1.02,.9],
    'boss':[1,1.08,.95,1.1,.84,1.09], 'ending':[.86,.94,.99,1.08,.78]
}


def drum(kind):
    if kind in ('skin','kettle'):
        t = clock(.49)
        f = (108 if kind=='skin' else 83)*rand(.95,1.05)
        p = TAU*f*(t+.004*(1-exp(-95*t)))
        x = sin(p)+.55*sin(1.61*p)*exp(-t*10)+.43*sin(2.14*p)*exp(-t*16)
        x += .27*noise(t,120,1260)*exp(-t*40)
        return x*envelope(t,.003,.138)
    t = clock(.13)
    if kind == 'brush':
        return noise(t,2400,7100)*envelope(t,.022,.051)
    f = {'gear':1160,'rim':518,'anvil':775,'heel':251}[kind]*rand(.96,1.04)
    p = t*(f*TAU)
    x = sin(p)+.57*sin(p*2.48)+.27*sin(p*3.73)+.52*noise(t,310,4100,f)
    return x*envelope(t,.0016,.043 if kind=='anvil' else .019)


def music(name):
    bpm, beats, size, wet, chords, tune, leads = SCORE[name]
    b = 60/bpm
    harmony = [list(map(pitch,CHORDS[c].split())) for c in chords.split()]
    bars = len(harmony)
    seconds = beats*bars*b
    buf = np.zeros((round(seconds*SR),2),'f')
    send = np.zeros_like(buf)
    sw = {'floor0':.058,'floor2':.038,'boss':.049,'floor3':.022}.get(name,0)
    def when(i,u):
        # Offset the offbeats, breathe at phrase endings and let players disagree slightly.
        return (i*beats+u*.5+(sw if u%2==1 else 0))*b + rand(-.009,.009) + .012*math.sin(1.57*i+u*.19)

    def put(i,u,inst,m,dur,g,pan=None,lean=-10):
        amp, pos, space = SEAT[inst]
        if pan is None:
            pan = pos
        touch = rand(.86,1.07)
        f = hz(m)*2**(rand(-3.6,3.6)/1200)
        if inst in PLUCK:
            x = string_note(inst,f,dur*b*.5,touch)
        else:
            x = wind_note(inst,f,dur*b*.5,touch,lean)
        a = amp*g*touch*DYNAMICS[name][i//4]
        at = when(i,u)
        add(buf,x,at,pan+rand(-.042,.042),a,True)
        add(send,x,at,pan,a*space,True)

    def line(start, notes, instruments, amp, response=False):
        prev = None
        for j,bar in enumerate(notes.strip().replace('\n','|').split('|')):
            i = start+j
            inst = instruments[j] if isinstance(instruments,list) else instruments
            u = 0
            for symbol in bar.split():
                if symbol.startswith('-'):
                    u += int(symbol[1:] or 1)
                    prev = None
                    continue
                m = pitch(symbol[:2])
                d = int(symbol[2:] or 1)
                accent = 1 if u==0 else (.84 if d==1 else .94)
                if i%4==3 and u>=beats:
                    accent *= .87
                # Bring out the top of each phrase and lean into the large leaps.
                lean = -14 if prev is None else np.clip((prev-m)*6,-47,31)
                ratio = (.78 if d==1 else .93) if inst in WIND else 1.31
                if name=='boss' and inst in WIND:
                    ratio *= .84
                g = amp*accent*(1+.011*(m-66))
                put(i,u,inst,m,d*ratio,g,(-.33 if SEAT[inst][1]>0 else .34) if response else None,lean)
                prev = m
                u += d
            assert u<=beats*2 and (response or u==beats*2), (name,i,bar,u)

    line(0,tune,leads.split(),.78 if name!='floor4' else .69)
    for inst,g,i,notes in ANSWERS[name]:
        line(i,notes,inst,g,True)

    for i,h in enumerate(harmony):
        part, k = divmod(i,4)
        root = h[0]
        low = root-12 if root>=45 else root
        def pattern(inst, entries, level, dur, pan, shift=0):
            for u,j in entries:
                m = h[abs(j)]+shift+(-12 if j<0 else 0)
                put(i,u,inst,m,dur,level*(.82 if u%2 else 1.),pan)

        def pad(level, inst='veil', order=(1,2,3), hold=None):
            for j,v in enumerate(order):
                put(i,j*.071,inst,h[v],hold or beats*2-.35,level*(1-.073*j),(-.49,.41,-.23,.34)[j])

        def beat(kind,times,level,pan=0):
            for u in times:
                x = drum(kind)
                a = level*rand(.84,1.09)*(1 if u%2==0 else .73)
                at = when(i,u)
                add(buf,x,at,pan,a,True)
                add(send,x,at,pan,a*.64,True)

        def bass(u,dur,g=.53,offset=0,inst='bass'):
            put(i,u,inst,low+offset,dur,g)

        if name=='title':
            bass(0,6,.49,0,'felt')
            if part!=0 or k>=2:
                pad([.205,.258,.31,.23][part])
            seq = [[(0,-2),(1,1),(2,2),(4,3),(7,2)],[(0,1),(2,2),(3,3),(5,4)],
                   [(0,1),(1,2),(4,3),(6,2)],[(0,1),(2,3),(3,4),(5,3),(6,2)]][k]
            pattern('harp',seq,.364,3.6,.32)
            if 4<=i<14:
                bass(4,2,.32,12,'pizz')
                beat('brush',[3,7] if k!=3 else [3],.045,.36)
            if i in (0,7,12,15):
                put(i,6,'bell',h[3]+12,3,.175,-.43)
        elif name=='floor0':
            bass(0,3.4)
            if k!=3 or part==1:
                put(i,4,'pizz',h[1]-12,2.6,.43,-.08)
            if part in (1,3):
                pad(.185,order=(1,3))
            elif k==3 or part==2:
                put(i,.32,'veil',h[1],7.7,.163,-.28)
                put(i,.45,'veil',h[3],7.7,.112,.29)
            if part!=2:
                seq = [[(2,1),(2.07,3),(5,2),(6,3)],[(2,2),(2.1,3),(6,1)],
                       [(1,1),(2,2),(5,3),(6,2)],[(2,1),(2.1,3)]][k]
                pattern('felt',seq,.283,1.95,.33)
            else:
                pattern('harp',[(0,1),(1,2),(3,3),(6,2)],.31,3,-.29)
            if i not in (3,8,9,15,19):
                beat('heel',[0,4],.111,-.2)
                beat('brush',[2,6] if k!=2 else [2,5,6],.059,.32)
            if i in (2,7,11,17):
                pattern('wood',[(5,2),(7,1)],.28,1.5,.38)
        elif name=='floor1':
            if i not in (3,7,15,19):
                bass(0,5.9,.392,0,'bow' if part==2 else 'felt')
            pad(.21 if part!=2 else .254,'choir' if part in (0,3) else 'veil',(1,2,3))
            pattern('harp',[[(0,1),(2,2),(3,3)],[(1,2),(4,1)],
                            [(0,1),(1,3),(4,2)],[(0,2),(3,3)]][k],.32,3.8,-.36)
            if i in (0,2,5,9,10,14,18):
                put(i,rand(2.7,3.3),'bell',h[2]+12,4,.182,.49)
        elif name=='floor2':
            bass(0,3,.498)
            if k!=3:
                put(i,4,'pizz',h[1]-12,2.5,.39)
            if part in (1,4,5):
                pad(.18,order=(1,2,3))
            elif part==2 or k==3:
                pad(.129,order=(1,3))
            if part==2:
                pattern('felt',[(0,1),(0.1,3),(4,2)],.29,3.8,.34)
            else:
                seq = [[(0,1),(1,2),(3,3),(4,2),(6,4)],[(0,1),(2,3),(3,2),(5,1),(6,2)],
                       [(0,1),(1,2),(2,3),(4,4),(7,3)],[(0,2),(2,1),(3,3),(6,2)]][k]
                pattern('harp',seq,.292,2.5,-.29)
            if k in (1,2) and part!=2:
                pattern('brass',[(2,3),(6,2)],.173,1.7,.43,12)
            if k!=3:
                beat('gear',[2,6],.065,.35)
                beat('rim',[0,4],.071,-.33)
                beat('brush',[1,5,7] if k==2 else [3,7],.038,.25)
        elif name=='floor3':
            bass(0,3.8,.641)
            if part!=3:
                bass(3,1,.36,12)
                bass(4,2.5,.478)
                if k==2:
                    bass(7,1,.32,12)
            pad(.238 if part!=2 else .17,'veil',(1,3))
            seq = [(0,1),(2,2),(3,1),(6,3)] if k%2==0 else [(0,2),(3,3),(5,2)]
            pattern('pizz' if part!=3 else 'felt',seq,.326,2.2,.26)
            if part!=3 or k==3:
                beat('kettle',[0,4] if k!=3 else [0,3,6],.39)
                beat('anvil',[2] if k==1 else [2,6],.091,-.33)
                beat('brush',[3,7],.081,.38)
            if k==3 and part in (1,2,4):
                pattern('brass',[(4,3),(5,2),(7,1)],.283,2.5,-.24)
        elif name=='floor4':
            if k!=3 or part==2:
                bass(0,7.8,.343,0,'bow')
            pad([.232,.279,.31,.239][part],'veil',(1,2,3,4) if part==2 else (1,2,3))
            if part in (1,3):
                put(i,.4,'choir',h[1]-12,7,.253,.16)
            seq = [[(0,1),(2,3),(5,4)],[(1,1),(4,2)],[(0,1),(1,2),(6,3)],[(0,2),(2,3)]][k]
            pattern('felt' if part!=2 else 'harp',seq,.32,5,-.37)
            if i in (0,3,5,11,13,15):
                put(i,rand(1,4),'bell',h[3]+12,5,.141,.53)
        elif name=='boss':
            bass(0,2.5,.665)
            if part!=4 or k>1:
                bass(3,1.4,.44,12,'pizz')
                bass(4,2.1,.55)
                if k in (0,2):
                    bass(6,1.45,.42,12,'pizz')
                seq = [(2,1),(2.05,3),(5,2),(7,1)] if k%2==0 else [(1,2),(3,1),(6,2),(6.03,3)]
                pattern('pizz',seq,.404,1.54,-.27)
                beat('skin',[0,3,4] if k!=3 else [0,4,6,7],.351)
                beat('rim',[2,6],.162,.32)
                beat('brush',[1,3,5,7] if k==2 else [2,5,6],.093,-.34)
            else:
                pattern('harp',[(1,1),(2,2),(3,3),(4,4)],.39,2.5,.3)
            if part in (1,3,5):
                pad(.242,'bow',(1,2,3),5.2 if k==3 else 7)
            if k==3:
                beat('kettle',[0,4],.335)
                pattern('brass',[(2,3),(4,2)],.29,1.8,.4)
        else:
            bass(0,5.5,.46,0,'felt')
            if i not in (0,1,18,19):
                pad(.24 if part!=3 else .31, 'choir' if part==2 else 'veil')
            seq = [[(0,1),(1,2),(2,3),(4,2)],[(0,1),(2,2),(3,3)],
                   [(0,1),(1,2),(3,3),(5,4)],[(0,1),(2,3),(4,2)]][k]
            pattern('harp',seq if i<19 else [(0,1),(1,2),(2,3)],.31,3.7,.31)
            if i in (5,9,10,14,16,18):
                put(i,2,'bell',h[2]+12,4,.205,-.38)
    room(buf,send,size,wet,True,b*.75 if name=='floor1' else 0)
    return buf, dict(bpm=bpm, beats_per_bar=beats, bars=bars, seconds=round(seconds,10))


def render_music(out):
    global rng
    folder = out/'music'
    folder.mkdir(parents=True, exist_ok=True)
    meta = {}
    for i,name in enumerate(SCORE):
        rng = np.random.default_rng(SEED+i)
        start = time.monotonic()
        x, meta[name] = music(name)
        save(folder/(name+'.wav'),x,-18,True)
        print(f'{name:10} {time.monotonic()-start:5.2f}s',flush=True)
    (out/'music.json').write_text(json.dumps(meta,indent=2)+'\n')


# Effect cues. The third number sets the foreground level of a single occurrence.
# Keep room for simultaneous arrivals and for the almost continuous walk cycle.
CUES = {
    'swing':(3,.2,-26), 'throw':(3,.2,-25.7), 'hit':(3,.18,-23.3),
    'clink':(1,.3,-22), 'pop':(3,.4,-22.8), 'spawn':(2,.35,-26.1),
    'split':(1,.35,-20.3), 'shoot':(2,.25,-20.1), 'land':(1,.5,-18.8),
    'ouch':(1,.35,-18.6), 'dodge':(1,.25,-23.6), 'step':(4,.1,-32),
    'jump':(1,.35,-22.2), 'pot':(2,.4,-21.6), 'spark':(3,.3,-25.3),
    'heal':(1,.7,-19.8), 'light':(1,.6,-20.6), 'right':(1,1.1,-17.7),
    'wrong':(1,.7,-19.8), 'open':(1,.5,-21), 'prize':(1,1.6,-16.1),
    'break':(1,.8,-18.5), 'beam':(1,.9,-16.6), 'write':(1,.9,-19.3),
    'clear':(1,1.,-19.5), 'door':(1,.5,-22.2), 'boss':(1,1.4,-16.7),
    'bossDown':(1,1.6,-16.2), 'fall':(1,1.4,-19), 'win':(1,2.4,-15.6),
    'tap':(1,.12,-26), 'move':(1,.08,-32)
}

# Contact resonances. The same clay, latch, timber and glass recur across rooms.
MATERIAL = {
    'plank':[(1,1),(1.72,.62),(2.57,.51),(3.94,.28),(5.23,.14)],
    'clay':[(1,1),(1.48,.71),(2.24,.5),(3.46,.33),(4.78,.18)],
    'key':[(1,1),(2.37,.41),(3.95,.29),(5.52,.22),(6.14,.09)],
    'glass':[(1,1),(2.003,.33),(3.01,.17),(4.97,.114),(6.53,.042)],
    'skin':[(1,1),(1.56,.48),(2.09,.35),(2.55,.17),(3.19,.14)]
}


def effect(name, i, duration):
    buf = np.zeros((round(duration*SR),2),'f')
    wet = .105
    def layer(x,at,g,p):
        add(buf,x,at,p,g)

    def slide(at,d,freq,g,p=0,attack=.003,decay=.62,harm=.24,flutter=0):
        t = clock(d)
        f = np.interp(t,np.linspace(0,d,len(freq)),freq).astype('f')
        if flutter:
            f *= 1+flutter*sin(t*TAU*rand(9,16))+.012*sin(t*195.)
        phase = np.cumsum(f,dtype='f')*(TAU/SR)
        y = sin(phase)+harm*(sin(phase*2+.21)+.46*sin(phase*3+.45))
        layer(y*envelope(t,attack,d*decay,.78),at,g,p)

    def air(at,d,bands,g,p=0,peak=.26,grit=0):
        # Overlapping bands trace the moving filter of cloth, paper, wind or flame.
        t = clock(d)
        u = t/d
        s = np.zeros_like(t)
        for j,f in enumerate(bands):
            weight = ease(1-abs(u*(len(bands)-1)-j))
            s += noise(t,.56*f,min(13700,f*1.39),f)*weight
        env = ease(u/peak)*ease((1-u)/(1-peak))
        if grit:
            env *= 1+grit*(.6*sin(t*419)+.4*sin(t*173+.5*sin(101*t)))
        layer(s*env,at,g,p)

    def strike(at,d,f,kind,g,p=0,soft=.002):
        t = clock(d)
        y = np.zeros_like(t)
        for j,(ratio,v) in enumerate(MATERIAL[kind]):
            if f*ratio<14000:
                phase = TAU*f*ratio*t
                partial = sin(phase+rand(-.3,.3))
                if kind=='glass' and j<2:
                    partial = .66*partial+.34*sin(phase*1.00175)
                y += v*partial*exp(-t*(3+.86*j)/d)
        y += (.036 if kind=='glass' else .18)*noise(t,290,min(7400,4.7*f))*exp(-t*98)
        layer(y*ease(t/soft)*ramp(1-t/d)**.55,at,g,p)

    def drop(at,d,f,g,p=0):
        # Small bubbles rise in pitch just as they collapse.
        slide(at,d,[f*.67,f,f*1.23,f*1.31,f*1.36],g,p,.002,.33,.19)
        air(at,d*.39,[f*1.6,3*f],.109*g,p,.1)

    def glint(at,d,m,g,p=0):
        strike(at,d,hz(m),'glass',g,p,.004)

    def chime(sequence,d,g):
        for j,(at,m) in enumerate(sequence):
            glint(at,min(duration-at+.04,d),m,g*(.91 if j%2 else 1),.28*math.sin(j*4))

    def kindle(at,g):
        air(at,.272,[310,610,1270,2350],.26*g,0,.23,.35)
        slide(at,.167,[204,326,441,438],.52*g,0,.005,.7,.31)
        for j in range(5):
            drop(at+rand(.015,.14),rand(.034,.087),rand(950,2380),.044*g,rand(-.55,.55))

    def latch(at,g):
        strike(at,.077,610,'key',.48*g,.16)
        strike(at+.032,.119,307,'plank',.84*g,-.12)
        air(at,.082,[1760,3410,850],.23*g,.15,.12,.52)

    def thump(at,d,g,f=102):
        slide(at,d,[f*2.22,f*1.11,f,f*.94,f*.85,f*.81],g,0,.0024,.32,.55)
        strike(at+.004,d*.71,f*1.64,'skin',g*.63)
        air(at,d*.62,[740,356,157],.33*g,0,.08,.2)

    def shower(at,span,count,g,base):
        for j in range(count):
            u = (j+rand(.12,.89))/count
            drop(at+span*u,rand(.052,.129),base*rand(.52,1.9),g*rand(.45,1)*(1-.8*u),rand(-.73,.73))

    if name=='swing':
        f = [517,428,582][i]
        air(0,.19,[f*2.45,f*1.54,f*.68],.63,-.14,.33)
        air(.024,.168,[f*3.22,f*.88],.29,.25,.42)
        slide(.006,.154,[f*1.57,f*1.26,f*.74,f*.58],.328,0,.049,.83,.1)
        strike(0,.04,261,'plank',.105)
    elif name=='throw':
        f = [972,1145,1029][i]
        strike(0,.047,f*.54,'plank',.418,-.13)
        air(.001,.172,[1460,2770,3960],.365,.16,.278)
        slide(.014,.161,[f*.64,f*1.17,f*1.29,f*1.39],.354,.1,.021,.49,.09)
        air(.069,.125,[2910,1770],.18,-.24,.205,.34)
    elif name=='hit':
        f = [182,161,199][i]
        thump(0,.161,.747,f*.76)
        drop(.008,.118,f*2.13,.598,.13)
        air(.002,.082,[1890,740,312],.251,-.1,.095,.6)
        drop(rand(.035,.057),.07,f*3.59,.163,-.26)
    elif name=='clink':
        strike(0,.302,1215,'key',.724)
        strike(.009,.184,809,'clay',.55,-.19)
        strike(.036,.102,381,'plank',.42,.11)
        air(0,.081,[1290,3090],.16,0,.083)
    elif name=='pop':
        f = [442,392,477][i]
        drop(0,.183,f,.91)
        slide(.006,.153,[f*1.62,f*.56,f*.46,f*.45],.62,0,.002,.28,.31)
        air(.006,.116,[1664,2880,1080],.218,0,.131,.44)
        shower(.044,.203,7,.31,823)
        glint(.092,.273,[74,71,76][i],.255,.23)
    elif name=='spawn':
        f = [228,265][i]
        drop(0,.063,f*1.99,.275,-.16)
        air(0,.308,[172,358,506,762],.248,0,.33,.52)
        slide(0,.329,[f*.47,f*.69,f*.84,f*1.31,f*1.49],.65,0,.053,1.18,.45,.067)
        # A second air pocket crests high enough to carry over the busy low register.
        top = [1320,1568][i]
        slide(.099,.203,[top*.67,top*.93,top,top*1.02],.491,.13,.021,1.48,.068)
        for j in range(3):
            drop(.009+j*.082,.136,f*(1.4+j*.57),.414,rand(-.32,.32))
    elif name=='split':
        thump(0,.15,.57,138)
        air(0,.17,[651,1980,4060],.2,0,.17)
        for at,p,f in [(.05,-.48,514),(.131,.48,773)]:
            drop(at,.188,f,.83,p)
            drop(at+.055,.136,f*1.61,.29,p)
    elif name=='shoot':
        f = [551,587][i]
        strike(0,.061,352,'plank',.64)
        air(0,.081,[3720,2190,981],.212,.15,.089,.37)
        # The quill bends and snaps back. A lower whistle follows the projectile.
        slide(.001,.066,[f*.65,f*.72,f*1.08],.52,0,.004,.77,.45)
        slide(.057,.193,[f*1.25,f*1.31,f,f*.75,f*.62],.89,0,.008,1.54,.39,.031)
        air(.047,.155,[1480,735],.092,-.18,.19)
    elif name=='land':
        thump(0,.49,1.21,73)
        strike(.012,.312,181,'plank',.518)
        air(0,.291,[620,383,194],.342,0,.1,.3)
        for side in (-1,1):
            air(.044,.423,[180,580,1380],.29,side*.56,.28)
            drop(.09+side*.035,.214,rand(215,293),.335,side*.33)
        shower(.083,.29,9,.173,595)
    elif name=='ouch':
        thump(0,.171,.46,168)
        # Two soft, bent reed-like syllables, quite distinct from the lock's reply.
        slide(0,.16,[614,656,586,481],.736,0,.009,1.3,.4,.047)
        slide(.129,.218,[427,437,390,327,322],.696,0,.011,.98,.35)
        air(.006,.226,[1330,720,443],.133,0,.137)
    elif name=='dodge':
        air(0,.061,[1860,2730,1190],.237,-.21,.069,.73)
        for at,p,g in [(0,-.3,.56),(.081,.24,.417)]:
            air(at,.167,[490,1430,2070,694],g,p,.27,.48)
            air(at,.149,[216,440,194],g*.66,p,.24)
        strike(.155,.09,208,'plank',.243)
    elif name=='step':
        f = [187,218,199,177][i]
        strike(0,.084,f,'plank',.63,-.105 if i%2 else .105,.0036)
        air(0,.094,[301,734,378],.446,0,.124,.44)
        air(rand(.016,.026),.065,[840,1820],.168,0,.23,.46)
    elif name=='jump':
        air(0,.222,[580,1300,2109],.327,-.15,.34)
        slide(0,.22,[232,294,436,479,430],.62,0,.01,.81,.15)
        strike(.211,.166,212,'plank',.84)
        strike(.232,.097,427,'plank',.36,.24)
        drop(.238,.112,724,.26,-.35)
    elif name=='pot':
        f = [629,558][i]
        strike(0,.238,f,'clay',.84)
        air(.003,.131,[1264,3421,783],.36,0,.072,.73)
        for j in range(11):
            u = j/11
            strike(.033+.249*u*u,rand(.068,.157),f*rand(1.21,3.17),'clay',
                   rand(.16,.417)*(1-.65*u),rand(-.52,.52))
        drop(.095,.19,455,.298)
    elif name=='spark':
        f = [83,81,86][i]
        glint(0,.268,f,.686)
        glint(.078,.202,f+12,.278,.26)
        drop(.005,.099,hz(f)*.86,.176,-.21)
        air(0,.128,[1700,3406],.085,0,.177)
    elif name=='heal':
        for at in (0,.116):
            thump(at,.218,.36,149)
        chime([(0,62),(.121,66),(.228,69),(.305,74)],.46,.483)
        slide(.018,.63,[290,294,294,294],.49,0,.16,1.39,.321)
        air(.024,.612,[226,860,1604],.119,0,.38)
    elif name=='light':
        kindle(0,1.)
        glint(.006,.568,74,.72)
        glint(.102,.469,81,.425,.16)
        glint(.174,.396,83,.218,-.17)
        wet = .187
    elif name=='right':
        kindle(0,.58)
        chime([(0,74),(.094,81),(.164,83),(.283,78),(.363,76),(.461,86)],.651,.63)
        latch(.414,.48)
        glint(.461,.661,74,.828)
        glint(.469,.651,69,.481,-.29)
        air(.203,.718,[690,2570,960],.121,.27,.35)
        wet = .219
    elif name=='wrong':
        # A dimming flame, a pause and an open upward question with no hard stop.
        air(0,.239,[1299,617,228],.212,-.186,.113)
        slide(0,.25,[495,462,439,440],.664,0,.007,.612,.238)
        strike(.053,.195,293,'plank',.247,-.22)
        glint(.293,.374,71,.671,.134)
        drop(.304,.182,592,.241,.223)
    elif name=='open':
        latch(0,.796)
        for j in range(3):
            strike(.079+j*.044,.085,461+97*j,'key',.334,-.12)
        air(.039,.22,[904,391,1370],.147,0,.3,.77)
        glint(.208,.31,69,.414)
        glint(.282,.26,76,.329)
    elif name=='prize':
        latch(0,.674)
        air(.013,.604,[409,720,2812],.143,0,.39,.38)
        kindle(.119,.685)
        chime([(.103,62),(.182,69),(.26,71),(.338,74),(.432,78),(.573,81),(.731,86)],.841,.511)
        for j,m in enumerate([50,57,66,74,81]):
            glint(.712+j*.018,.912,m,.588-j*.057,(j-2)*.177)
        shower(.716,.56,11,.127,1588)
        wet = .22
    elif name=='break':
        strike(0,.27,1215,'key',.674)
        air(.013,.264,[1390,3740,761],.263,0,.198,.66)
        for j in range(8):
            strike(.062+j*.039,.182,rand(644,2150),'key',rand(.18,.363),rand(-.59,.59))
        for at,p,f in [(.235,-.28,341),(.394,.34,259),(.518,.12,183)]:
            strike(at,.248,f,'clay',.481,p)
            thump(at,.173,.32,f*.41)
        glint(.382,.428,81,.356)
    elif name=='beam':
        kindle(0,.789)
        for j,f in enumerate([294,440,588]):
            slide(.008,.53,[f*.93,f,f*1.4,f*2,f*2.01],.51,j*.3-.3,.099,1.36,.186)
        air(0,.63,[575,1820,3440,814],.228,.05,.54)
        thump(.365,.432,.842,97)
        chime([(.371,74),(.404,81),(.44,86)],.547,.563)
        wet = .191
    elif name=='write':
        strike(0,.052,736,'plank',.214)
        slide(0,.484,[146,182,256,291,294],.582,0,.024,1.36,.36)
        for j,(at,d) in enumerate([(.093,.147),(.254,.1),(.387,.212),(.617,.079)]):
            p = (j-1.5)*.21
            air(at,d,[1590,3400,1860],.244,p,.174,.89)
            slide(at,d,[672,913,787,633] if j%2 else [599,767,1112],.232,p,.014,.947,.27,.087)
            strike(at,.055,392,'plank',.294,p)
        glint(.652,.262,76,.62)
    elif name=='clear':
        air(0,.724,[347,616,1740,2270],.194,0,.344)
        for j,m in enumerate([57,64,69,74]):
            glint(j*.021,.88,m,.477,(j-1.5)*.253)
        for p in (-.46,.46):
            air(.09,.72,[243,638,2473],.123,p,.39,.17)
        strike(0,.193,219,'plank',.449)
        glint(.412,.579,78,.348)
        wet = .241
    elif name=='door':
        latch(0,.627)
        air(.022,.362,[270,794,438],.162,0,.235,.58)
        for f in [209,342]:
            slide(.053,.312,[f,f*1.2,f*1.16,f*.91],.287,-.115,.051,1,.452,.089)
        strike(.311,.186,147,'plank',.683)
        thump(.332,.178,.477,94)
    elif name=='boss':
        for at,f in [(0,98),(.289,123)]:
            thump(at,.468,.812,f)
            strike(at,.383,f*1.4,'skin',.75)
        slide(.021,.732,[145,148,162,221,219],.559,0,.071,1.41,.57,.029)
        air(.047,.787,[250,487,294],.163,0,.379,.51)
        drop(.694,.288,327,.732,-.22)
        drop(.892,.386,498,.744,.24)
        glint(.928,.471,71,.411)
        wet = .217
    elif name=='bossDown':
        thump(0,.521,.882,91)
        slide(0,.636,[339,289,181,148,119],.68,0,.009,.671,.373,.038)
        air(.03,1.42,[408,935,2525,1028],.232,0,.266,.3)
        shower(.053,1.259,47,.438,791)
        chime([(.283,59),(.392,66),(.513,71),(.679,74),(.861,81)],.96,.48)
        glint(.706,.91,62,.566)
        wet = .269
    elif name=='fall':
        air(0,.512,[1478,730,248],.229,0,.104,.601)
        slide(0,.574,[493,438,339,296,291],.529,0,.02,.78,.238)
        glint(.129,.529,66,.348)
        glint(.393,.57,62,.571)
        glint(.852,.544,69,.442,.194)
        glint(.969,.42,74,.311,-.172)
        wet = .229
    elif name=='win':
        kindle(0,.891)
        thump(.021,.661,.643,73)
        air(.042,1.76,[270,736,1528,2780,629],.215,0,.33,.36)
        chime([(0,62),(.16,69),(.248,71),(.508,66),(.709,64),(.854,74)],.811,.646)
        for j,m in enumerate([50,57,62,66,69,74,81,86]):
            at = .847+.054*j
            glint(at,2.47-at,m,.692-j*.055,(-1)**j*j*.082)
        shower(.645,1.222,26,.184,1439)
        wet = .294
    elif name=='tap':
        strike(0,.103,379,'plank',.665)
        air(0,.082,[1260,1970,613],.238,0,.11,.33)
        strike(.036,.068,755,'plank',.331)
    elif name=='move':
        air(0,.075,[861,1960],.358,0,.175)
        strike(.002,.068,588,'plank',.46)
    else:
        raise KeyError(name)
    # Short reflections keep the quick gestures close and the celebrations spacious.
    room(buf,buf,min(1.42,.127+.83*duration),wet,False)
    return buf


def render_effects(out):
    global rng
    folder = out/'sfx'
    folder.mkdir(parents=True,exist_ok=True)
    count = 0
    for j,(name,(variants,dur,level)) in enumerate(CUES.items()):
        for i in range(variants):
            rng = np.random.default_rng(SEED+100+j*5+i)
            stem = name+str(i+1) if variants>1 else name
            sound = effect(name,i,dur)
            save(folder/(stem+'.wav'),sound,level)
            count += 1
    print(f'{count} effects',flush=True)


if __name__=='__main__':
    start_time = time.monotonic()
    destination = Path(sys.argv[1] if len(sys.argv)>1 else 'out')
    render_music(destination)
    render_effects(destination)
    print(f'Total render time {time.monotonic()-start_time:.2f}s')
