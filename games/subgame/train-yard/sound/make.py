"""Train Yard. Run with Python and NumPy. All time values in seconds unless noted."""
import json
import math
import sys
import wave
from pathlib import Path

import numpy as np

SR = 44100
BPM, BARS, METER = 108, 36, 4
BEAT = 60 / BPM
SECONDS = BEAT * METER * BARS
TAU = 2 * np.pi
rng = np.random.default_rng(19360418)
rand = rng.uniform


def frames(seconds):
    return round(seconds * SR)


def timebase(seconds):
    return np.arange(frames(seconds)) / SR


def hz(key):
    return 440 * 2 ** ((key - 69) / 12)


def smooth(x):
    x = np.clip(x, 0, 1)
    return x*x*(3 - 2*x)


def edges(t, attack=.002, release=.012):
    return smooth(t / attack) * smooth((t[-1]-t) / release)


def pitch(f):
    return TAU/SR * np.cumsum(f)


def air(t, centre, width):
    """Fresh band-limited turbulence. Width is the standard deviation in Hz."""
    f = np.fft.rfftfreq(len(t), 1/SR)
    spectrum = np.exp(-.5*((f-centre)/width)**2) * np.minimum(1, f/130)
    y = np.fft.irfft(spectrum * np.fft.rfft(rng.standard_normal(len(t))), len(t))
    return y / (np.std(y) + 1.e-9)


class Stage:
    def __init__(self, seconds, loop=False):
        self.a = np.zeros((frames(seconds), 2))
        self.loop = loop

    def put(self, when, sound, gain=1, pan=0):
        start = frames(when)
        length = len(self.a)
        # Constant power, pan values in [-1, 1].
        for ch, scale in enumerate((math.sqrt(1-pan), math.sqrt(1+pan))):
            i = start % length if self.loop else start
            n = min(length-i, len(sound))
            if n > 0:
                self.a[i:i+n, ch] += sound[:n] * (gain*scale)
            if self.loop and n < len(sound):
                self.a[:len(sound)-n, ch] += sound[n:] * (gain*scale)

    def room(self, wet=.2, size=1):
        """Early bounces off a low ceiling, then a dark diffuse field."""
        n = len(self.a)
        t = timebase(.64*size)
        m = 1 << (n + len(t) - 2).bit_length()
        send = np.fft.rfft(self.a.mean(axis=1), m)
        for ch in range(2):
            h = np.zeros_like(t)
            for at, amp in zip([.013, .022, .029, .037, .051, .074], [.46,-.33,.32,.24,-.2,.12]):
                h[frames((at+rand(-.002, .002))*size)] = amp
            for width, decay, amp in [(5700,.033,.46),(2100,.071,.45),(750,.088,.22)]:
                tail = air(t, 0, width)*smooth((t/size-.022)/.026)*np.exp(-t/(size*decay))
                h += tail * (amp/np.linalg.norm(tail))
            # The same wrap applies to both instrumental releases and room response.
            v = np.fft.irfft(send * np.fft.rfft(h, m), m)
            self.a[:, ch] += wet * v[:n]
            if self.loop:
                self.a[:len(t)-1, ch] += wet * v[n:n+len(t)-1]
        return self.a


def impact(f, material='maple', length=.165, force=1, sustain=1):
    """Modes of a small struck object, with a separate contact transient."""
    ratios, amps, times, noise = {
        'maple': ([1,1.63,2.78,4.16,6.3],[1,.46,.48,.29,.17],[31,22,14,9,6],3300),
        'box': ([1,1.41,2.23,3.69,5.3,8.7],[.95,.67,.55,.42,.29,.23],[50,34,27,17,14,8],1700),
        'peg': ([1,2.16,3.82,5.92],[1,.6,.28,.12],[16,9,6,5],4200),
        'brass': ([1,2.03,2.78,4.53],[1,.34,.27,.15],[90,48,32,20],5500),
        'felt': ([1,1.9,3.51],[1,.45,.12],[28,16,9],900),
    }[material]
    t = timebase(length)
    y = np.zeros_like(t)
    for i,(r,a,d) in enumerate(zip(ratios, amps, times)):
        if r*f > 15000:
            continue
        angle = TAU*r*f*(t+.00014*(1-np.exp(-t/.002))) * rand(.994,1.006)
        y += a * (force if i > 1 else 1) * np.sin(angle+rand(-.6,.6)) * np.exp(-t/(.001*d*sustain))
    y += force*.48*air(t, noise, .72*noise)*np.exp(-t/.0036)
    return y * edges(t, .0006 if material != 'felt' else .0019)


def bar(key, length=.65, bright=1, bell=False):
    """Rosewood bar or a little steel plate above a resonating box."""
    t = timebase(length)
    f = hz(key)*rand(.998,1.002)
    y = np.zeros_like(t)
    if bell:
        modes = [(1, .81,.32),(1.004, .29,.24),(2.005,.21,.17),(2.77,.27,.083),
                 (4.03,.11,.07),(5.41,.065,.035)]
    else:
        modes = [(1,.89,.16),(.997,.18,.25),(2.01,.13,.051),(3.98,.37,.033),
                 (9.37,.13,.015),(13.2,.05,.009)]
    for r,a,d in modes:
        if f*r < 14000:
            y += a * (bright if r > 1.1 else 1) * np.exp(-t/(d*(440/f)**.32))*np.sin(TAU*r*f*t)
    y += .16*bright*air(t, 1550, 1180)*np.exp(-t/.006)
    return y * edges(t, .0018, min(.09, length*.32))


def string(key, hold, bass=False, strength=1):
    """Two polarisations of a plucked string through a resonant wooden body."""
    t = timebase(hold + (.14 if bass else .1))
    f = hz(key)*rand(.998,1.002)
    pos = rand(.16,.25)
    y = np.zeros_like(t)
    phase = TAU*f*(t+.00045*(1-np.exp(-t/.028)))
    body = [(112,38,.45),(216,65,.6),(395,90,.24)] if bass else [(192,80,.48),(405,120,.34),(980,320,.19)]
    for i in range(1, 17 if bass else 13):
        fr = i*f
        g = sum(a*np.exp(-.5*((fr-c)/w)**2) for c,w,a in body) + .72
        if bass and i == 1:
            g *= .74
        amp = g*np.sin(np.pi*i*pos)*np.exp(-fr/(2000*strength))/i**1.08
        decay = (.49 if bass else .33)/(1+.103*(i-1)**1.28)
        p = i*phase*(1 + (.000045 if bass else .00008)*i*i)
        y += amp*np.exp(-t/decay)*(.78*np.sin(p)+.22*np.sin(p*1.0023+.47))
    y += strength*.094*air(t, 740 if bass else 1800, 990)*np.exp(-t/.009)
    return y * edges(t,.003 if bass else .0017,len(t)/SR-hold)


def wind(key, hold, reed=False, bend=0, accent=1):
    """Chalumeau and accordion. Small pitch and pressure fluctuations on each breath."""
    t = timebase(hold+.106)
    f = hz(key)*rand(.9975,1.0025)
    vib = np.sin(TAU*rand(4.5,5.4)*t + rand(0,6))
    wobble = np.interp(t, np.linspace(0,t[-1],9), rng.normal(0,1,9))
    drift = .0036*vib*smooth((t-.08)/.3) + .001*wobble - .012*np.exp(-t/.024)
    drift += 2**(bend*smooth(t/hold)/12)-1
    p = pitch(f*(1+drift))
    env = edges(t,.026 if reed else .019,.108)
    breath = (.91+.09*np.exp(-t/.095)+.028*wobble+.019*vib)
    y = np.zeros_like(t)
    weights = ([1,.39,.32,.2,.15,.085,.05,.04,.023,.016] if reed else
               [1,.115,.48,.064,.24,.068,.102,.038,.055,.014,.025])
    for i,amp in enumerate(weights,1):
        fr = i*f
        shape = .76 + .39*np.exp(-((fr-1230)/510)**2)
        a = amp*shape*math.exp(-(fr/3700)**2)
        tone = np.sin(i*p+.22*i)
        if reed:
            tone = .71*tone+.29*np.sin(i*p*1.005+.14*i)
        y += a*tone*(1 if i == 1 else accent*env*breath)
    y += (.041+.10*np.exp(-t/.038))*air(t,1570,890)
    return y*env*breath


def brush(long=False):
    t = timebase(.32 if long else .115)
    if long:
        sweep = np.sin(np.pi*(t/t[-1])**.62)**1.6
        y = (.44*air(t,2700,1650)+.34*air(t,1020,410))*sweep
        y += air(t,1800,1330)*np.exp(-t/.043)
        y += .54*np.sin(TAU*190*t)*np.exp(-t/.04)
    else:
        y = (air(t,6450,2270) + .35*air(t,3280,1130))*np.exp(-t/.024)
    return y*edges(t,.004)


# Each symbol gives bass root, alternate bass and a compact guitar voicing.
CHORD = {
    'F': (41,36,[57,60,62,65]), 'F/A': (45,41,[57,60,65,69]),
    'F/C': (36,41,[57,62,65,69]), 'F7': (41,36,[57,60,63,65]),
    'D7': (38,45,[54,60,62,69]), 'Dm': (38,45,[53,57,60,65]),
    'Gm': (43,38,[53,58,62,67]), 'G7': (43,38,[53,59,62,67]),
    'C': (36,43,[52,58,62,67]), 'Cs': (36,43,[53,58,60,67]),
    'Bb': (46,41,[53,58,62,67]), 'Bo': (47,41,[53,56,62,65]),
    'Am': (45,40,[55,60,64,69]),
}
CHANGES = ("""
F D7 Gm C Am Dm Gm/C F/C7
F D7 Gm C F/A F7 Bb C
Bb Bo F/C D7 Gm G7 Cs C
F D7 Gm C Am Dm Gm/C F
Bb Bo F/C7 Cs/C
""").split()
# A slash followed by 'C7' or 'C' on a minor or suspended chord
# changes harmony after beat two. F/C by itself is an inversion.
def changes(name):
    return {'Gm/C':('Gm','C'), 'F/C7':('F','C'), 'Cs/C':('Cs','C')}.get(name,(name,name))


# The head is the same three climbing notes as the station stamp.
# Start and length in eighths. A dash is a breath. An asterisk leans on the note.
HEAD = [
    '0C4:1 1F4:1 2A4:2* 5G4:1 6F4:1',
    '0A4:2 3C5:1 4A4:2 6Fs4:1',
    '0G4:3* 3D4:1 4F4:1 5G4:1 6Bb4:2',
    '1A4:1 2G4:2 4E4:2 -',
    '0C4:1 1E4:1 2G4:2* 5E4:1 6C4:1',
    '0F4:2 3A4:1 4C5:2 6A4:1',
    '0Bb4:2 2A4:1 3G4:1 5E4:1 6G4:1',
    '0F4:4* -',
]
REPLY = [
    HEAD[0], '0A4:2 3C5:1 4D5:2* 6C5:1',
    '0Bb4:3 3G4:1 4D4:2 6F4:1', '0E4:2 2G4:1 3Bb4:1 4C5:2 -',
    '1C5:1 2A4:2* 5G4:1 6F4:1', '0Eb4:2 3F4:1 4A4:3',
    '0Bb4:2* 3D5:1 4C5:2 6Bb4:1', '0G4:3 3E4:1 4C4:2 -',
]
BRIDGE = [
    '0D4:2 3F4:1 4Bb4:4*', '0Ab4:2 2F4:1 3D4:1 4B3:3',
    '1C4:1 2F4:2 4A4:3*', '0Fs4:2 3E4:1 4D4:2 -',
    '0D4:1 1G4:1 2Bb4:2 4D5:3*', '0B4:3 3A4:1 4G4:2 6D4:1',
    '0F4:2 3G4:1 4Bb4:3', '0A4:1 1G4:1 2E4:2 4C4:1 -',
]
RETURN = HEAD[:3] + ['1A4:1 2G4:2 4E4:1 5G4:1 6Bb4:1',
    '0C5:3* 3G4:1 4E4:2 6C4:1', HEAD[5], HEAD[6], '0F4:5* -']
TAG = ['0D4:1 1F4:1 2Bb4:3 -','0D4:1 1F4:1 2Ab4:3 -',
       '0C4:1 1F4:1 2A4:2* 4G4:2 6E4:1','0F4:2 2E4:2 4C4:2 -']
# Quiet answers at the end of a sung line, on the opposite side of the stage.
FILLS = {3:'6C5:1 7Bb4:1', 7:'4G4:1 5Bb4:1 6G4:1 7E4:1',
         11:'6E4:1 7G4:1',15:'5G4:1 6C5:2', 17:'6D5:1 7B4:1',
         19:'5A4:1 6C5:1 7A4:1', 23:'5G4:1 6Bb4:1 7G4:1',
         27:'0C5:1',31:'5A4:1 6C5:2',32:'5D5:1 6Bb4:1',33:'5D5:1 6B4:1'}


def notes(line):
    for token in line.split():
        if token == '-':
            continue
        name, length = token.split(':')
        k = {'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}[name[1]]
        k += 12*(1+int(name[-1])) + ('s' in name) - ('b' in name)
        yield int(name[0]), k, int(length[0]), length.endswith('*')


def yard():
    band = Stage(SECONDS, True)
    melody = HEAD + REPLY + BRIDGE + RETURN + TAG
    assert len(melody) == len(CHANGES) == BARS
    for i, (name,line) in enumerate(zip(CHANGES,melody)):
        left,right = changes(name)
        first,second = CHORD[left],CHORD[right]
        dest = CHORD[changes(CHANGES[(i+1)%BARS])[0]][0]
        swing = .596 + .012*math.sin(i*2)
        def beat(e):
            return BEAT*(4*i + e//2 + (swing if e%2 else 0))
        def at(e):
            return beat(e) + rand(-.008,.008)
        b = 16 <= i < 24
        tag = i >= 32
        big = 24 <= i < 31
        drive = .88 if tag else (1.06 if big else 1.)
        # Upright two-beat, walking up to the corner at phrase ends.
        move = i%4 == 3 or i in [5,13,18,20,21,29,34]
        other = second[0] if left != right else first[1]
        walking = [(0, first[0],1.29), (4,other,.82 if move else 1.17)]
        if move:
            approach = dest + (1 if other > dest else -1)
            walking.append((6,approach,.75))
            if b or i in [29,35]:
                walking.append((2,first[2][0]-12,.83))
                walking[0] = (0,first[0],.82)
        for e,k,d in walking:
            band.put(at(e),string(k,BEAT*d,True), (.258 if e%4==0 else .178)*rand(.93,1.04),-.04)

        # Soft down/up strokes with occasional anticipated beats.
        pattern = [(2,.39,1),(6,.4,.94)]
        if i%4 in (0,2) and not tag:
            pattern.insert(0,(0,.57,.57))
        if i%4 == 1 or big:
            pattern.append((5,.2,.48))
        if b and i%2==0:
            pattern = [(1,.52,.82),(4,.71,.77),(7,.2,.49)]
        if i == 35:
            pattern = [(0,.73,.85),(4,.55,.86),(6,.27,.63)]
        for e,d,g in pattern:
            voicing = (first if e < 4 else second)[2]
            if e%2:
                voicing = voicing[:0:-1]
            pos = at(e)+.005
            for j,k in enumerate(voicing):
                band.put(pos+j*.008,string(k,d*BEAT,False,rand(.79,1.07)),.080*g*drive*rand(.86,1.1),-.36)
        # Bellows open in the middle eight and on the last trip through the head.
        if b or big or i in [6,7,14,15,31,32,33,34]:
            for e,ch in [(0,first)] + ([(4,second)] if left!=right else []):
                d = (1.75 if left!=right else 3.42)*BEAT
                for k in ch[2][1:]:
                    v = wind(k,d,True,accent=.64)
                    v *= np.interp(np.arange(len(v))/len(v),[0,.2,.72,1],[.21,1,.76,.11])
                    band.put(at(e),v,.023 if b else .017,.39)

        # Brush wheel, a foot on a low box, and a soft rattle on the backbeat.
        for e in range(8):
            if tag and e%2 or i==35 and e>5:
                continue
            g = [.011,.007,.012,.009,.010,.008,.014,.007][e]
            band.put(at(e),brush(),g*drive*rand(.8,1.18),.27)
            if e in (0,4):
                band.put(at(e),impact(99,'felt',.19,.39,1.55),.103*drive)
            if e in (2,6):
                band.put(at(e)+.007,brush(True),.022*drive*rand(.85,1.16),-.19)
                if not tag:
                    band.put(at(e),impact(rand(580,610),'maple',.09,.52,.78),.021,.22)
        # On the way into a new section the brush runs back across
        # the head. The return has a little answer from the bass foot.
        if i in (7,15,23,31,35):
            sweep = brush(True)[::-1]
            band.put(beat(8)-.329, sweep, .031 if i != 31 else .018, -.23)
        if i in (15,23,30):
            band.put(at(7), impact(132,'felt',.143,.48,1.2),.093)
        # The mallet takes the second chorus. A quiet octave of steel
        # picks out the signposts, leaving the space between them empty.
        for e,k,d,mark in notes(line):
            pos = at(e)+.004
            hold = (beat(e+d)-beat(e))*(.81 if d==1 else .88)-.018
            # Ease off the highest sustained notes, and breathe into long notes.
            accent = (1.09 if mark else .93 if e%2==0 else .81)*rand(.96,1.045)
            if k>=74 and d>=3:
                accent *= .9
            if 8<=i<16 or tag:
                band.put(pos,bar(k,hold+.27,.88),.229*accent,-.16)
                if d>=2:
                    band.put(pos+.014,wind(k,hold,accent=.72),.069*accent,.08)
            else:
                lead = wind(k,hold,accent=accent)
                if d>=2:
                    lead *= np.interp(np.linspace(0,1,len(lead)),[0,.24,.52,.86,1],
                                      [.96,1.047,1.02,.86,.76])
                band.put(pos,lead,.139*accent,-.088)
                if big or (not b and (mark or i%4==0)):
                    band.put(pos-.006,bar(k,hold+.23,.82),(.087 if big else .065)*accent,.23)
            if mark and i not in (16,18):
                band.put(pos+.011,bar(k+12,.71,.69,True),.043,.32)
        for e,k,d,_ in notes(FILLS.get(i,'')):
            band.put(at(e),bar(k,.48,.69),.122,.31)
    return band.room(.235,1.16)


def slide(length, centre, end, width=.6):
    """A slide along a grain, with increasing pressure and fine ridges."""
    t = timebase(length)
    x = t/length
    grain = .68+.32*np.sin(TAU*(5*x+1.6*x*x))
    y = (1-x)*air(t, centre, centre*width)+x*air(t,end,end*width)
    return y*grain*np.sin(np.pi*x)**.7


def whistle(key, hold, lift, pressure=1):
    """Two pipes sharing one puff of steam."""
    t = timebase(hold+.098)
    env = edges(t,.032,.103)
    drift = np.interp(t,np.linspace(0,t[-1],14),rng.normal(0,.002,14))
    f = hz(key)*(1+drift - .084*np.exp(-t/.032) + lift*smooth(t/hold) - .047*(1-env))
    y = np.zeros_like(t)
    for ratio, amp in [(1,1),(1.497,.43)]:
        p = pitch(f*ratio)
        puff = .013*air(t, 33,18)
        y += amp*((1+puff)*np.sin(p)+.15*env*np.sin(2*p+.4)+.047*np.sin(3*p))
        y += amp*.087*air(t, hz(key)*ratio,35)
    y += .12*air(t,2050,1050)*(.6+1.9*np.exp(-t/.04))
    return y*env*(.82+.18*np.exp(-t/.13))*pressure


def controls():
    s = Stage(.12)
    s.put(0,impact(785,'maple',.117,.58,.84),.63)
    s.put(.005,impact(393,'felt',.11,.35,.81),.53)
    s.put(.014,impact(1550,'peg',.089,.36,1.12),.18,.08)
    yield 'tap', s, -24.7, .09

    s = Stage(.25)
    s.put(0,impact(293,'box',.17,.72),.62)
    # Two short trains of teeth against a blocked rack.
    for when in [0,.096]:
        for j in range(4):
            s.put(when+j*.013,impact(407-j*23,'peg',.086,.73),.5-.083*j,.08)
        t = timebase(.123)
        p = pitch(205-30*smooth(t/.092))
        s.put(when,edges(t,.003,.043)*(.6*np.sin(p)+.61*np.sin(2*p)+.48*np.sin(3*p)+.24*np.sin(5*p)),.76)
    yield 'nope',s,-19,.1

    for i,(gap,scale,hand) in enumerate([(.049,1,-1),(.055,.965,1),(.046,1.039,1)],1):
        s = Stage(.2)
        s.put(0,impact(1100*scale,'peg',.075,.88),.64,-.2*hand)
        s.put(.005,slide(gap,2600,1050),.16)
        s.put(gap,impact(631*scale,'maple',.142,.92,.91),.9,.17*hand)
        s.put(gap+.005,impact(348*scale,'felt',.125,.45),.72,.06*hand)
        s.put(gap+.027,impact(1321*scale,'peg',.083,.46),.14)
        yield 'switch'+str(i),s,-23.6,.105

    # Red seats against a padded stop. Green releases upwards with a bell.
    for name,keys in [('red',(67,60)),('green',(65,72))]:
        s = Stage(.35)
        up = name=='green'
        s.put(0,impact(875,'peg',.085,.65),.4)
        s.put(.005,bar(keys[0],.12,.72),.78)
        s.put(.057,slide(.055,1140,1710 if up else 630),.096)
        s.put(.104,bar(keys[1],.24,.81,up),.91)
        if not up:
            s.put(.108,bar(72,.18,.55),.49)
        s.put(.11,impact(658 if up else 289,'maple' if up else 'box',.18,.58),.4)
        yield name,s,(-23.1 if up else -22.3),.13

    for i,(scale,gap,side) in enumerate([(.96,.085,1),(1.025,.074,-1),(.99,.097,-1)],1):
        s = Stage(.3)
        s.put(0,impact(221*scale,'box',.236,1,1.24),.98,-.13*side)
        s.put(.009,impact(455*scale,'felt',.14,.55),.57)
        s.put(.014,slide(gap,670,1450),.104)
        s.put(gap,impact(424*scale,'maple',.182,.8),.72,.15*side)
        s.put(gap+.006,impact(1396*scale,'brass',.188,.73,.77),.41,.12*side)
        s.put(gap+.037,impact(866*scale,'peg',.083,.7),.27)
        yield 'waggon'+str(i),s,-23.1,.14

    s = Stage(.3)
    for start,k in [(0,1740),(.138,1230)]:
        s.put(start,impact(k,'peg',.089,.67,.71),.85,-.2 if start==0 else .2)
        s.put(start+.006,impact(k*.45,'brass',.144,.48,.5),.39)
        s.put(start+.02,impact(k*.68,'peg',.083,.57),.29)
    yield 'clock',s,-21.7,.105


def events():
    for i,(key,short,gap,tilt) in enumerate([(72,.128,.248,.018),(69,.16,.276,.028),(70,.122,.232,-.008)],1):
        s = Stage(.9)
        s.put(0,slide(.183,2840,1040),.245,-.16)
        s.put(.006,whistle(key,short,.02,.89),.95,-.12)
        s.put(gap,whistle(key,.745-gap,tilt),.94,.1)
        s.put(gap+.23,slide(.313,1240,3230),.103,.22)
        yield 'train'+str(i),s,-21.5,.18

    s = Stage(.8)
    for e,key in enumerate([60,65,69]):
        t = [0,.105,.192][e]
        s.put(t,bar(key,.73-t),.81,.13*(e-1))
        s.put(t+.006,bar(key+12,.74-t,.82,True),.41,.16*(1-e))
    s.put(.194,string(41,.34,True),.78)
    s.put(.204,wind(72,.265,accent=.45),.29)
    yield 'home',s,-19.8,.17

    s = Stage(.7)
    s.put(0,impact(738,'peg',.12,.69),.39)
    for t,key,d,drop in [(0,63,.124,-1.3),(.202,58,.31,-3.1)]:
        s.put(t,wind(key,d,True,drop,1.23),1)
        s.put(t+.007,wind(key+12,d,False,drop,1.1),.37,.11)
        s.put(t+.019,slide(d,1750,700),.13)
    s.put(.47,impact(188,'box',.22,.66),.53)
    yield 'wrong',s,-16.7,.14

    s = Stage(1)
    # Buffers meet. The load jumps, spills, then skitters to rest on the rug.
    for t,f,pan,amp in [(0,172,-.09,1.2),(.021,305,.14,.95),(.041,133,0,1),
                        (.123,644,.27,.7),(.178,459,-.32,.8),(.234,247,.19,.65)]:
        s.put(t,impact(f,'box',.29,1.14,1.19),amp,pan)
    s.put(.014,slide(.168,1100,530),.46)
    s.put(.117,impact(1045,'brass',.4,.92,1.43),.37,-.34)
    for f,at,pan in [(722,.266,-.42),(384,.303,.37),(1043,.375,.09)]:
        gap = rand(.137,.18)
        for j in range(7):
            s.put(at,impact(f*rand(.94,1.06),'maple',.141,.94),.92*.77**j,pan)
            at += gap
            gap *= .66
    s.put(.417,slide(.427,1410,563),.127,.31)
    yield 'crash',s,-15.6,.18

    s = Stage(.7)
    s.put(0,impact(846,'felt',.115,.42),.62)
    for j,(key,t) in enumerate([(77,0),(84,.043),(89,.086),(93,.116)]):
        s.put(t,bar(key,.686-t,.68,True),1-.12*j,(j-1.5)*.12)
    s.put(.018,slide(.376,6400,9800,.28),.052)
    yield 'star',s,-17.7,.15


def closing():
    s = Stage(2.4)
    for t,key,d in [(0,60,.116),(.155,65,.112),(.293,69,.24),(.63,67,.12),
                    (.79,65,.113),(.935,72,.264),(1.285,69,.55)]:
        s.put(t,wind(key,d),.81,-.1)
        s.put(t,bar(key,d+.38),.83,.21)
        s.put(t+.008,bar(key+12,d+.43,.79,True),.36,-.26)
    for t,ch,d in [(0,'F',.37),(.61,'C',.445),(1.265,'F',.729)]:
        root,_,keys = CHORD[ch]
        s.put(t,string(root,d,True),1.61)
        s.put(t,brush(True),.23)
        for j,key in enumerate(keys):
            s.put(t+j*.017,string(key,d),.68,-.39)
            s.put(t+.018,wind(key,d,True,accent=.68),.28,.33)
    for j,key in enumerate([72,77,81,84]):
        s.put(1.35+.073*j,bar(key,.715,.83,True),.54,.23*j-.31)
    yield 'win',s,-14.9,.25

    s = Stage(1.8)
    # The head folds back down into a warm, low F chord.
    for t,key,d in [(0,69,.21),(.255,65,.16),(.463,62,.31),(.89,60,.47)]:
        s.put(t,wind(key,d,True,-.24,.76),.91,.19)
        s.put(t,bar(key-12,d+.415,.7),.62,-.19)
        s.put(t+.016,bar(key+12,d+.35,.66,True),.57,-.09)
    for t,key in [(0,38),(.46,43),(.872,41)]:
        s.put(t,string(key,.538,True),.93)
    for j,key in enumerate([53,57,60,65]):
        s.put(.921+.042*j,string(key,.52),.64,-.28+.18*j)
    s.put(1.438,impact(436,'maple',.24,.54,1.41),.46)
    yield 'lose',s,-15.6,.18


def k_level(a):
    """Full-duration K-weighted stereo energy, without gating."""
    n = 1 << (len(a)+2047).bit_length()
    z = np.exp(-1j*TAU*np.arange(n//2+1)/n)
    h = ((1.53084123-2.65097999*z+1.16907908*z*z)/(1-1.66365511*z+.71259543*z*z)
         * (1-z)**2/(1-1.98916967*z+.98919904*z*z))
    y = np.fft.rfft(a,n,axis=0) * h[:,None]
    return -0.691 + 10*np.log10(2*np.sum(abs(y)**2)/(n*len(a)))


def write(path,a):
    # A soft knee for unusually hard strikes. Keep headroom for interpolation.
    peak = np.abs(a)>.54
    a[peak] = np.sign(a[peak])*(.54+.21*np.tanh((abs(a[peak])-.54)/.21))
    if len(a) < SR*3:
        # Suppress subsonic motion from the impacts and the soft knee.
        n = len(a) + SR//5
        f = np.fft.rfftfreq(n,1/SR)
        low = np.exp(-.5*(f/35)**2)
        rumble = np.fft.irfft(np.fft.rfft(a,n,axis=0)*low[:,None],n,axis=0)
        a -= rumble[:len(a)]*edges(timebase(len(a)/SR),.0008,.004)[:,None]
    noise = np.random.default_rng(103 + len(a))
    dither = noise.random(a.shape)-noise.random(a.shape)
    pcm = np.rint(a*32767+dither).astype('<i2')
    with wave.open(str(path),'wb') as w:
        w.setparams((2,2,SR,0,'NONE','not compressed'))
        w.writeframes(pcm.tobytes())


def main(folder):
    folder.mkdir(parents=True,exist_ok=True)
    mix = yard()
    # The score has no quiet passages below the relative loudness gate.
    # Use one gain throughout, preserving dynamics across the loop point.
    power = np.mean([10**(k_level(part)/10) for part in np.split(mix,16)])
    mix *= 10**(-18/20) / math.sqrt(power)
    write(folder/'yard.wav',mix)
    del mix
    info = dict(bpm=BPM, beats_per_bar=METER, bars=BARS, seconds=SECONDS)
    (folder/'music.json').write_text(json.dumps({'yard':info},indent=2)+'\n')
    for group in [controls,events,closing]:
        for name,scene,target,wet in group():
            a = scene.room(wet,.78)
            a *= edges(timebase(len(a)/SR), .00032, min(.065,len(a)/SR*.21))[:,None]
            a *= 10**((target-k_level(a))/20)
            write(folder/(name+'.wav'),a)


if __name__ == '__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
