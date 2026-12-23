#!/opt/homebrew/bin/python3
"""Riverlight, a waltz for the lantern crossing. Run with the original band.py."""
from pathlib import Path
import sys
import json
import numpy as np
import band
from band import SR, TAU, time, db, hz, fade, air, modes, stereo, rms

SEED = 742901
BPM, BARS = 84, 40
Q = 60 * SR // BPM
assert Q * BPM == 60 * SR and Q % 12 == 0
BEAT = Q / SR
FRAMES = Q * 3 * BARS
METER = dict(bpm=BPM, beatsPerBar=3, bars=BARS)
SECTIONS = [(0, "Push off"), (2, "A light in each hand"), (10, "Across the water"),
            (18, "Under the bridge"), (24, "A hundred lights"),
            (32, "The far bank"), (38, "Around the bend")]


def part():
    # Each group spans a quarter. 4 places are straight, 3 are triplets.
    # Capitals carry the simple line, lowercase fills in the eighths.
    # + and - are the soft skin and edge notes between those accents.
    oar = 'L..+ -.r. R.l-'
    wake = 'L.r. r..+ R+l-'
    lean = 'L.r- L.-. +.r+'
    lift = 'R.+- ..l- L.r.'
    fan = 'L.r- l+- R-+'
    reach = 'L.r. +.r+ L.-.'
    bank = 'R.l- l.+. L.r+'
    chart = [
        '.... .... ....', '.... L..+ r.l.',
        oar, wake, lean, 'R.l. l..- L-r+',
        oar, 'L.r- r.+. R-+', 'L.r+ R... ....', '.... .... ....',
        'L.r+ R.-. r+l.', lift, reach, 'R.l+ l.-. R+-',
        fan, 'L.r+ -.l- R..+', bank, 'L.r. R..- l+-',
        'L... ..r. R.+.', 'L..- l... R.l-', 'L.r. ..r. L..-', 'R+l. -.l. R.-+',
        'L.r+ R... ....', '.... .... ....',
        'L.r+ R.+. r-l+', fan, 'L.r+ r.l- L.r+', 'R.l- l+- R+-',
        'B..- l.r+ R.l.', 'L.r- +.r+ L.r-', 'R.l+ l.r. L.+-', 'L.r+ R.l. r+-',
        'B..+ -.r. R.l+', wake, lean, 'R.l- l.+. L.r.',
        'L..+ ..r. R.l.', 'L.r. r... L..-', 'R.+. ..l. R...', 'L... .... ....'
    ]
    assert len(chart) == BARS
    notes = []
    for bar, phrase in enumerate(chart):
        assert len(phrase.split()) == 3
        for i, group in enumerate(phrase.split()):
            assert len(group) in (3, 4)
            for j, sign in enumerate(group):
                if sign == '.':
                    continue
                rank = 3 if sign in '+-' else 1 if sign.isupper() else 2
                hand = {'+':'L', '-':'R'}.get(sign, sign.upper())
                notes.append(dict(beat=bar*3+i+j/len(group), hand=hand, rank=rank))
    return dict(**METER, sections=[dict(bar=b, name=n) for b,n in SECTIONS], notes=notes,
                rolls=[dict(beat=26, beats=3, rank=2), dict(beat=68, beats=3, rank=3)])


# The low courses of a bass koto and the notes available to the two picking hands.
# At the far bank the returning B hangs over C, then the third of C falls to E flat.
VOICINGS = {
    'G': (43,50,55,59,62,69,71,74), 'D/A': (45,50,57,62,64,69,74,76),
    'D/F#': (42,50,57,62,66,69,74,78), 'Em': (40,47,55,59,64,67,71,74),
    'C': (36,48,55,60,64,67,74,76), 'G/B': (47,50,55,59,62,67,71,74),
    'Am': (45,52,55,60,64,69,72,76), 'Ds': (38,50,57,62,67,69,74,76),
    'D': (38,50,57,62,66,69,74,78), 'Bm': (47,54,57,62,66,71,74,78),
    'F': (41,48,57,60,64,69,72,77), 'C/E': (40,48,55,60,64,67,72,76),
    'G/D': (38,50,55,59,62,67,71,74), 'Cm': (36,48,55,60,63,69,72,75)
}
SCORE = ('G D/A | G D/F# Em C G/B Am Ds D | Em Bm C G/B Am Em C D | '
         'F C/E G/D Em Am D | G D/F# Em C G/B Am Ds D | '
         'C Bm Am G/B C Cm Ds G').replace('|','').split()
assert len(SCORE) == BARS

# Breath marks are dots. Ties can cross the bar line. F is F sharp, N is F natural.
KEY = dict(g=55,a=57,b=59,C=60,D=62,E=64,N=65,F=66,G=67,A=69,B=71,
           c=72,d=74,e=76,f=78,h=79)
THEME = 'B---AG d---BA G--DE- ---.DE B---AG A--GE. D----E F-A-..'
ANSWER = 'B---AG d---Be d--BG- A-G-.. C---DE B--AG- A-G-E- D---..'
BRIDGE = 'c--ANE G--ED- B---AG E---.. C-D-E- A---DE'
CREST = 'B---AG d---Be h---ed e--dB. B---AG c--BA. A-G-D- F-A-DE'
FAREWELL = 'B---AG d---BA G--ED. B---AG A-G-E- G---.. D--F-A G--...'


def smooth(x):
    u = np.clip(x, 0, 1)
    return u*u*(3-2*u)


def solo(line, bowed=False, shift=0):
    """One continuous air column or bow per phrase. Change fingers without
    re-attacking the envelope. The pitch swing grows into the longer notes."""
    notes = [(i, KEY[s]+shift) for i,s in enumerate(line) if s != '-']
    length = len(line)*BEAT/2
    t = time(length)
    end = t[-1]-t
    pitch = np.full_like(t, float(notes[0][1]))
    energy = np.ones_like(t)
    depth = np.zeros_like(t)
    tongue = t*0
    for j,(i,n) in enumerate(notes):
        a = i*BEAT/2
        z = (notes[j+1][0]*BEAT/2 if j+1<len(notes) else length)
        u = t-a
        bend = .083 if bowed else .028
        if j:
            jump = n-notes[j-1][1]
            pitch += jump*smooth(u/bend+.38)
            contact = np.exp(-(u/(.028 if bowed else .019))**2)
            energy -= (.19 if bowed else (.52 if jump==0 else .3))*contact
            tongue += contact
        # Carry through the leap, then give back a little air on the descent.
        change = -0.14 if j and notes[j-1][1]>n else .035
        energy += change*smooth(u/.047)*smooth((z-t)/.07)
        if z-a > .85:
            # Soft finger dip, only on the returning B at the top of the hook.
            if n-shift == 71 and not bowed:
                pitch -= rng.uniform(1.35,1.92)*np.exp(-((u-.093)/.026)**4)
            depth += smooth((u-.18)/.41)*smooth((z-t)/.15)
            energy += .15*np.exp(-((u-.56)/(min(.66,(z-a)/2)))**2)
        energy += (.036 if i%2==0 else -.105)*smooth(u/.02)*smooth((z-t)/.06)
    vibrato = TAU*np.cumsum(rng.uniform(4.6,5.25)+.25*air(t,.5,2))/SR
    # A slow lift of the chin on sustained notes, relaxing before the next.
    pitch += depth*(.053*np.sin(t*5.4)+(.172 if bowed else .139)*np.sin(vibrato))
    pitch += air(t,1.5,12)*.026
    pitch -= (.34 if bowed else .69)*np.exp(-t/.047)+.32*np.exp(-end/.067)
    f = hz(pitch)
    phase = TAU*np.cumsum(f)/SR
    energy *= (1+.025*air(t,2,24)+.048*depth*np.sin(vibrato+.81))
    energy *= smooth(t/(.102 if bowed else .054))*smooth(end/.17)
    # Swell across several notes rather than resetting at each attack.
    energy *= (.93+.095*np.sin(t*2.45-.6)+.032*np.sin(t*3.3))
    energy *= (.86+.14*smooth(t/.36))*(.65+.35*smooth(end/.54))
    if bowed:
        # Bridge and soundbox colour the moving string, including its bow noise.
        y = t*0
        for k in range(1,15):
            freq = f*k
            wood = .63+.57*np.exp(-((freq-460)/190)**2)+.36*np.exp(-((freq-1260)/370)**2)
            brightness = 1+(energy-1)*min(.54,k*.078)
            y += brightness*(wood/k**1.12)*np.sin(k*phase+.66*k**1.32)*np.exp(-(freq/3700)**2)
        y += .038*air(t,950,4900)+.032*air(t,240,1150)
        return y*energy
    pressure = energy*(1-.1*smooth((pitch-70)/6))
    y = np.sin(phase) + .41*pressure*np.sin(2*phase+.36)
    y += (.19*np.sin(3*phase-.8)+.093*np.sin(4*phase)+.047*np.sin(5*phase+1))*pressure**2
    jet = air(t,450,1630)*.095 + air(t,1500,6100)*.058
    y += jet*(1+.55*np.sin(phase)+.82*tongue+2.1*np.exp(-t/.062))
    return y*pressure


def course(n, length, bass=False, press=0):
    """A round pluck on a thick string or a bright nail on a high one.
    The two transverse polarisations decay at different rates."""
    t = time(length)
    f = hz(n)*rng.normal(1,.0013)
    p = rng.uniform(.203,.28) if bass else rng.uniform(.108,.198)
    clock = TAU*f*(t+.00053*(1-np.exp(-t/.058)))
    if press:
        clock += TAU*f/SR*np.cumsum((2**(press/12)-1)*smooth((t-.24)/.13)*smooth((.79-t)/.25))
    y = t*0
    for k in range(1, min(19,int(9000/f))):
        phase = clock*k*np.sqrt(1+k*k*(.000061 if bass else .000034))
        a = np.sin(np.pi*p*k)/k**(1.37 if bass else 1.04)
        rate = (1+.117*(k-1)**1.31)/(.51 if bass else .65)
        body = 1+.35*np.exp(-((k*f-490)/165)**2)
        y += a*body*(np.sin(phase+.24*k)*np.exp(-t*rate)
                      +.32*np.sin(phase*1.0021+.45*k)*np.exp(-t*rate*.62))
    y += (.076 if bass else .14)*air(t,730,4830)*np.exp(-t/.011)
    y += modes(t,212 if bass else 357,[1,1.68,3.13],[.14,.09,.05],[.043,.03,.01])
    return y*fade(t,.002,min(.12,length*.23))


def cane_tip():
    # Short, high contact noise shared by the two hollow bamboo clappers.
    # Its fixed waveform is also an acoustic timing reference for check.py.
    gen = np.random.default_rng(708)
    t = time(.009)
    x = np.diff(gen.normal(size=len(t)+1))
    x = np.convolve(x,[.25,.5,.25],mode='same')
    x *= (.052+.948*smooth(t/.00036))*np.exp(-t/.00165)*smooth((t[-1]-t)/.001)
    return x/rms(x)


def bamboo(i, tip):
    t = time(.145)
    f = [610,914,813][i]*rng.normal(1,.012)
    x = modes(t,f,[1,1.89,3.14,4.81],[.87,.45,.34,.17],[.029,.016,.012,.006],.043,.004)
    x += .48*air(t,1300,6500)*np.exp(-t/.009)
    x = np.tanh(x)*(.017+.983*smooth(t/.00044))*smooth((t[-1]-t)/.016)
    x[:len(tip)] += .136*tip
    return x


def brush():
    t = time(.194)
    return air(t,3450,9750)*np.exp(-t/.042)*fade(t,.014,.07)


def water_room(x):
    # Early returns off the landing, then a wider, dark tail from across the river.
    # Normalise the diffuse field per frequency band to preserve a clear centre.
    t = time(2.29)
    out = np.zeros((len(x),2))
    size = 262144
    step = size-len(t)
    for c in range(2):
        h = np.zeros_like(t)
        for lo,hi,tau,gain in [(130,4700,.31,.62),(165,1700,.46,.49)]:
            e = air(t,lo,hi)*np.exp(-t/tau)*smooth((t-.032)/.076)
            h += gain*e/np.linalg.norm(e)*np.sqrt((hi-lo)/(SR*.5))
        for d,k in [(.021,.33),(.047,-.27),(.083,.21),(.151,.15)]:
            h[round((d+rng.uniform(-.006,.006))*SR)] += k
        spec = np.fft.rfft(h,size)
        for i in range(0,len(x),step):
            block = out[i:i+size,c]
            block += np.fft.irfft(np.fft.rfft(x[i:i+step],size)*spec)[:len(block)]
    return out


class River:
    def __init__(self):
        self.main = np.zeros((FRAMES,2))
        self.hills = np.zeros(FRAMES)

    def play(self,beat,x,amp,pan=0,wet=.32):
        at = round(beat*Q)
        assert 0 <= at < FRAMES
        end = min(FRAMES,at+len(x))
        self.main[at:end] += stereo(x[:end-at],pan)*amp
        self.hills[at:end] += x[:end-at]*(amp*wet)

    def pick(self,q,n,beats,v,pan=-.38,bass=False,press=0):
        x = course(n,beats*BEAT,bass,press)
        if q%1 == .5:
            # Play between the beats with the pad of the finger.
            x *= .71+.29*smooth(time(beats*BEAT)/.032)
        if bass:
            # Let the player's skin speak before the string's low resonance.
            x *= .64+.36*smooth(time(beats*BEAT)/.068)
        self.play(q,x,v,pan,.18 if bass else .48)

    def sing(self,bar,line,v,pan=.09,bow=False,shift=0,wet=.48):
        words = line.replace(' ','')
        assert len(words)%6 == 0
        i = 0
        while i<len(words):
            if words[i]=='.':
                i += 1
                continue
            j = words.find('.',i)
            j = len(words) if j<0 else j
            self.play(3*bar+i/2,solo(words[i:j],bow,shift),v,pan,wet)
            i = j

    def finish(self):
        # Gradually draw the players back from the landing. Let the earlier
        # notes continue to reflect even as the new ones grow more distant.
        arc = np.interp(np.arange(FRAMES)/(3*Q),
                        [0,7,13,17,18,21,24,26,28,31,32,35,37,39,40],
                        [1,1.01,1.06,1,.90,.92,1.04,1.12,1.1,1.05,.98,.95,.85,.76,.67])
        self.main *= arc[:,None]
        # Reflections spread as the banks open up beyond the bridge.
        room = water_room(self.hills*np.sqrt(arc))
        width = np.interp(np.arange(FRAMES)/(3*Q),[0,18,22,25,30,34,40],
                          [1.06,1.03,1,1.44,1.41,1.16,1.1])
        side = (room[:,0]-room[:,1])*.5*(width-1)
        room[:,0] += side
        room[:,1] -= side
        self.main += room
        self.main[-SR//2:] *= smooth(np.linspace(1,0,SR//2))[:,None]
        return self.main


def pulse(s):
    tip = cane_tip()
    for b,chord in enumerate(SCORE):
        q = b*3
        root, low, *upper = VOICINGS[chord]
        crest = 24<=b<32
        shade = 18<=b<22
        strength = np.interp(b,[0,1,2,8,10,16,18,21,23,24,28,31,32,36,38,39],
                             [1.19,1.12,.94,1.02,1,.97,.74,.78,1.06,1.2,1.26,1.15,1,.86,.76,.95])
        for i in range(3 if b!=39 else 1):
            stick = [.465,.375,.406][i]*(.6+.4*strength)
            if b>=36:
                stick *= [1.05,1.1,1.23,1][b-36]
            s.play(q+i,bamboo(i,tip),stick,-.12,.24)
            if b!=39 and (i==2 or (not shade and b<36 and (i==0 or crest))):
                s.play(q+i+.5,brush(),(.067 if i==2 else .043)*strength,.54,.35)
        s.pick(q,root,2.95 if b==39 else 2.66,.86*strength,.025,True)
        s.pick(q,low,2.87 if b==39 else 1.86,.32*strength,.21)
        if b==39:
            for j,n in enumerate([55,59,62,69,74,79]):
                s.pick(q+j*.009,n,2.89,.245 if j<3 else .16,(-1)**j*.47)
            break
        # The short second beat rocks against a longer, open third.
        s.pick(q+1,upper[0],.73,.356*strength,.33)
        s.pick(q+2,upper[1],1.25,.316*strength,.33)
        if crest or b in [0,1,7,8,12,14,16,22,23,33]:
            s.pick(q+2,low,1,.41*strength,.02,True)
        if not shade and b!=38:
            s.pick(q+.5,upper[1 if b%2 else 0],1.83,.242*strength)
        if b in (9,23,31,38):
            s.pick(q+1.5,66,1.39,.31)
            s.pick(q+2.5,69,1.22,.235)
        elif b in (3,5,7,11,13,15,17,19,21,27,29,33,35,37):
            for i,k in enumerate(([2,4,3] if b%4==1 else [3,2,1])):
                s.pick(q+1.5+i*.5,upper[k],1.62,[.31,.23,.29][i]*strength)
        elif b not in [0,18,20,36]:
            s.pick(q+1.5,upper[2],1.89,.30*strength,press=.27 if b in [4,14,26] else 0)
        if crest:
            # A second plectrum, high and to the right, opens the stereo field.
            for i,k in enumerate([1,2,3,4,3,2]):
                s.pick(q+i*.5,upper[k],1.44,(.19 if i%2 else .12),.78)
        if b in [0,2,10,18,24,26,28,32,37]:
            n = {0:79,2:74,10:76,18:72,24:74,26:83,28:79,32:76,37:79}[b]
            s.play(q,band.bronze(hz(n),2.17),.165 if b in [0,24] else .091,.54,.72)


def riverlight():
    s = River()
    pulse(s)
    # The first two bars teach the turn before the flute sings it.
    for q,n,v,d in [(0,71,.59,2.33),(2,69,.45,.76),(2.5,67,.4,.72),(3,74,.58,2.76)]:
        s.pick(q,n,d,v,press=.38 if q==3 else 0)
    s.sing(1,'....DE '+THEME,.403)
    s.sing(10,ANSWER,.417,-.21,True,-12)
    s.sing(18,BRIDGE,.289,.24,False,0,.67)
    s.sing(24,CREST,.472)
    s.sing(32,FAREWELL,.349,wet=.58)
    # Answers pass between the far side of the stage and the near side.
    s.sing(4,'..B-d- c---.. D---E- C---..',.167,-.31,True,-12)
    s.sing(8,'A---G- F---..',.171,-.31,True,-12)
    s.sing(11,'..F-A- G---ED ----..',.203,.35,False,0,.71)
    s.sing(15,'..E-G- c---BA A-....',.186,.35,False,0,.71)
    s.sing(20,'D--EG- B---AG E---.. D---FA',.214,-.41,True,-12)
    s.sing(24,'G---DE F---.. B--AG- G---E- D---DE E---G- G---E- D---..',
           .243,-.49,True,-12)
    s.sing(26,'B---AG G--E.. G---D- E----. D---..',.164,.41,True,0,.58)
    s.sing(32,'G----E F---D- E---.. D---..',.157,-.27,True,-12)
    # Harmonics surface in windows left by the wind player.
    for b,mel in [(5,[76,74]), (9,[74,76,78]), (13,[74,71]), (17,[69,74]),
                  (18,[72,69]), (21,[71,67,64]), (31,[78,76]),
                  (37,[75,72,69])]:
        for i,n in enumerate(mel):
            s.pick(b*3+3-(len(mel)-i)*.5,n,1.73,.294,-.56)
    # A single distant answer from Firstlight, spanning the second roll.
    for i,n in [(0,69),(1,74),(1.5,71),(2,69),(3,66)]:
        s.pick(68+i,n+12,1.42,.262,.51)
    return s.finish()


def main(out):
    global rng
    rng = band.rng = np.random.default_rng(SEED)
    out.mkdir(exist_ok=True,parents=True)
    x = riverlight()
    x *= .1/rms(x)
    x *= db(-18-band.loudness(x)[0])
    print('Pre-master peak %.2f dBFS' % (20*np.log10(np.max(abs(x)))))
    band.write(out/'riverlight.wav',band.knee(x))
    for name,data in [('music', {'riverlight':dict(**METER,seconds=FRAMES/SR,loop=False)}),
                      ('riverlight.part',part())]:
        (out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')


if __name__ == '__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
