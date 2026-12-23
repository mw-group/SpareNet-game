"""Paper Duel. Run with /opt/homebrew/bin/python3 make.py [output_directory].
All sound sources, including the room impulse, are built here.
"""
import json
from pathlib import Path
import sys
import wave
import numpy as np

SR = 44100
BPM, BARS, METER = 120, 40, 4
BEAT = 60 / BPM
LOOP = BARS * METER * BEAT
TAU = 2 * np.pi
rng = np.random.default_rng(173901)
U = rng.uniform
sin, exp = np.sin, np.exp


def samples(sec):
    return round(sec * SR)


def clock(sec):
    return np.arange(samples(sec)) / SR


def hz(key):
    return 440 * 2 ** ((key - 69) / 12)


def env(t, *points):
    return np.interp(t, points[::2], points[1::2])


def edge(t, attack=.001, release=.008):
    a = np.clip(np.minimum(t / attack, (t[-1] - t) / release), 0, 1)
    return a * a * (3 - 2 * a)


def band(f, low, high):
    return 1 / np.sqrt((1 + (low / np.maximum(f, 1)) ** 6) * (1 + (f / high) ** 6))


def noise(t, low, high, peaks=()):
    n = 1 << (len(t) - 1).bit_length()
    f = np.fft.rfftfreq(n, 1 / SR)
    color = band(f, low, high)
    for freq, width, amount in peaks:
        color *= 1 + amount / (1 + ((f - freq) / width) ** 2)
    x = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * color)[:len(t)]
    return x / np.sqrt(np.mean(x*x) + 1e-12)


def drift(t, rate):
    x = np.arange(0, t[-1] + 2/rate, 1/rate)
    return np.interp(t, x, rng.standard_normal(len(x)))


def angle(t, f0, f1, tau):
    return TAU * (f1*t + (f0-f1)*tau * (1-exp(-t/tau)))


class Mix:
    def __init__(self, duration, loop=False):
        self.x = np.zeros((samples(duration), 2))
        self.loop = loop

    def put(self, at, x, gain=1, pan=0):
        idx = samples(at)
        if self.loop:
            idx %= len(self.x)
        if idx < 0:
            x, idx = x[-idx:], 0
        if idx >= len(self.x):
            return
        n = min(len(x), len(self.x)-idx)
        theta = np.pi/4 * (1 + pan)
        for ch, level in enumerate((np.cos(theta)*gain, sin(theta)*gain)):
            self.x[idx:idx+n, ch] += level * x[:n]
            if self.loop and n < len(x):
                self.x[:len(x)-n, ch] += level * x[n:]


def room_ir(side):
    # Scattered reflections from a desk, floor and walls, then a diffuse tail.
    t = clock(.92)
    late = noise(t, 270, 4200) * exp(-t*7.6) * np.clip((t-.023)/.052, 0, 1)
    late += noise(t, 350, 7200) * .66 * exp(-t*17) * np.clip((t-.012)/.025, 0, 1)
    late *= .78 / np.linalg.norm(late)
    for delay, level in zip([7,13,19,28,37,51,68,97], [.29,-.27,.26,.22,-.18,.15,.11,-.09]):
        late[samples((delay+side*U(-2,2))*.001)] += level
    return late


ROOM = [room_ir(-1), room_ir(1)]


def space(m, wet, rolloff=15300):
    # Circular convolution on the score also carries the room across the splice.
    x = m.x
    size = len(x) if m.loop else 1 << (len(x) + len(ROOM[0]) - 1).bit_length()
    mid = x.mean(axis=1)
    f = np.fft.rfftfreq(size, 1/SR)
    filt = band(f, 41 if m.loop else 55, rolloff)
    if m.loop:
        filt *= 1 + .42*f*f/(f*f+1250**2)
    filt[0] = 0
    for ch, ir in enumerate(ROOM):
        y = np.fft.rfft(x[:, ch], size)
        send = np.fft.rfft(.36*x[:, ch] + .64*mid, size)
        y += wet * send * np.fft.rfft(ir, size)
        x[:, ch] = np.fft.irfft(y*filt, size)[:len(x)]
    return x


# A bent laminate knock. The high modes lose energy first.
def knock(m, at, gain, freq, pan=0, length=.105, hard=.5, drop=.36):
    t = clock(length)
    phase = angle(t, freq*(1+drop), freq, .0058)
    x = np.zeros_like(t)
    for r, a in [(1,1), (1.61,.53), (2.74,.39), (4.23,hard*.56), (6.11,hard*.33)]:
        x += a*sin(r*phase+U(-.65,.65))*exp(-t*(2.15+1.02*r)/length)
    x += (.18+.4*hard)*noise(t, 480, 1300+5100*hard)*exp(-t/.004)
    m.put(at, x*edge(t,.00048), gain, pan)


def ring(m, at, gain, freq, length, pan=0, alloy=0, bend=0):
    # Glass tine or steel blade. The two polarizations beat against each other.
    t = clock(length)
    phase = angle(t, freq*(1+bend), freq, .035)
    x = 0*t
    for r, a in [(1,1), (1.003,.25), (2.006+.45*alloy,.35),
                 (3.98+.74*alloy,.20+.17*alloy), (6.17+.2*alloy,.11)]:
        if r*freq < 14000:
            x += a*sin(phase*r+U(-.2,.2))*exp(-t*(2.95+r*.86)/length)
    x += .085*noise(t,1400,6200)*exp(-t/.006)
    m.put(at, x*edge(t,.0014), gain, pan)


def brush(m, at, gain, length, pan=0, tone=1, peak=.32, grit=.4, move=0):
    # Friction changes from soft cardstock rubbing to the hiss of a free edge.
    t = clock(length)
    p = t/length
    a = env(p, 0,.06, peak*.36,.43, peak,1, .65+.35*peak,.44, 1,0)
    a *= np.clip(1 + grit*(drift(t,83)+.5*drift(t,330)), .08, 2.1)
    lo = noise(t, 380*tone, 2250*tone, [(940*tone,235*tone,1.65)])
    hi = noise(t, 2100*tone, 7800*tone, [(3280*tone,480*tone,.86)])
    x = (.54*lo*(1-.51*p) + hi*(.21+.49*p))*a*edge(t,.0007,.003)
    m.put(at, x*(1-p), gain, pan-move)
    m.put(at, x*p, gain, pan+move)


def fibers(m, at, gain, length, count, pan=0, tone=1, rip=False):
    # A cloud of buckling paper cells, each a short chirping double impulse.
    t = clock(.014)
    for j in range(count):
        p = (j+U(0,1))/count
        weight = .32 + .68*sin(np.pi*p)
        if rip:
            p = p**1.32
            weight *= .73+.27*sin(p*41)
        f = U(640,3510)*tone
        ph = angle(t, f*U(.73,1.8), f, .00086)
        x = (sin(ph)+.51*sin(1.83*ph)+.28*sin(2.94*ph))*exp(-t/U(.0005,.0021))
        m.put(at+length*p, edge(t,.00012,.002)*x, gain*weight*U(.28,1.1), pan+U(-.13,.13))


def pulp(m, at, gain, length, pan=0, tone=1):
    brush(m, at, gain*.48, length, pan, tone, .13, .74)
    fibers(m, at, gain, length*.93, int(length*360)+6, pan, tone)
    for i in range(int(length*54)+1):
        mpos = length*U(0,.88)
        knock(m, at+mpos, gain*U(.15,.38), U(270,650)*tone, pan, .028, .85)


def thump(m, at, gain, length, start, end, pan=0, dirt=1.1):
    t = clock(length)
    ph = angle(t, start,end,length*.107)
    x = sin(ph)+.43*sin(2*ph+.31)+.19*sin(3.03*ph)+.14*sin(4.15*ph)
    x += .22*noise(t,110,850)*exp(-t/(length*.23))
    m.put(at, np.tanh(dirt*x)*exp(-3.7*t/length)*edge(t,.0018),gain,pan)


# The pit orchestra
def string(m, at, note, dur, gain, pan, bass=False):
    # Finger position sets comb nulls. Model the bridge and air resonances
    # separately from the pitch of the string.
    t = clock(dur + (.19 if bass else .115))
    f = hz(note+U(-.045,.045))
    pos = U(.165,.29) if bass else U(.13,.24)
    ph = angle(t,f*(1.019 if bass else 1.008),f,.034)
    ph += .0022*f*t*sin(TAU*U(4,5.5)*t)
    x = 0*t
    for h in range(1, min(17, int(6200/f))):
        r = h*(1+.000072*h*h)
        a = sin(np.pi*h*pos) / h**1.39
        body = 1 + .56/(1+((f*h-212)/56)**2) + .35/(1+((f*h-510)/130)**2)
        x += a*body*sin(r*ph+U(-.32,.32))*exp(-t*(1.72+1.05*h)*(.76 if bass else 1.18))
    x += noise(t,190,1850 if bass else 4100)*.078*exp(-t/.012)
    x *= exp(-np.maximum(0,t-dur)*(26 if bass else 40))
    m.put(at,x*edge(t,.0029,.031),gain,pan)
    knock(m,at,.096*gain,172 if bass else 361,pan,.067,.26)


def wood(m, at, note, dur, gain, pan):
    # Undercut rosewood bar, soft rubber mallet, tubular resonator.
    f = hz(note + U(-.03,.03))
    t = clock(dur+.21)
    ph = angle(t,f*1.004,f,.018)
    hardness = U(.82,1.11)
    x = sin(ph)*exp(-4.7*t) + .28*sin(ph*1.003-.3)*exp(-5.3*t)
    x += hardness*(.31*sin(3.983*ph)*exp(-17*t)+.12*sin(9.07*ph)*exp(-43*t))
    x += .12*sin(2.78*ph)*exp(-38*t) + .09*sin(5.62*ph)*exp(-60*t)
    x += .14*sin(1.99*ph)*exp(-9*t)
    x += noise(t,340,2450,[(730,180,1.5)])*.13*exp(-t/.011)
    x *= exp(-np.maximum(0,t-dur)*22)
    m.put(at, x*edge(t,.0017,.027),gain,pan)
    knock(m,at,.125*gain,330,pan,.047,.22)


def reed(m, at, note, dur, gain, pan, previous=None):
    t = clock(dur+.11)
    f = hz(note+U(-.036,.036))
    # Reed pressure affects vibrato, pitch, brightness and the breath noise.
    a = env(t,0,0,.014,.59,.042,1,dur*.72,.86,dur,.60,dur+.10,0)
    a *= 1 + .027*drift(t,27)
    vibrato = .0039*sin(TAU*U(4.65,5.5)*t)*np.minimum(1,t/.27)
    scoop = -.023 if previous is None else np.clip(hz(previous)/f-1,-.16,.16)
    ph = TAU*f/SR * np.cumsum(1+vibrato+scoop*exp(-t/.011)+.0009*drift(t,32))
    x = sin(ph)
    # The bore favours fixed bands as different notes pass through it.
    for h, g in enumerate([.11,.37,.066,.155,.048,.077,.023,.04],2):
        formant = .82+.54/(1+((h*f-1250)/355)**2)+.38/(1+((h*f-2460)/281)**2)
        x += sin(h*ph+.18*h)*g*formant*(a**(.29*h))/(1+(h*f/3000)**3)
    x += .037*noise(t,650,3650,[(1700,340,1.2)])*(.64+.36*sin(ph))
    x += .055*noise(t,310,2600)*exp(-t/.024)
    m.put(at,x*a*edge(t,.007,.055),gain,pan)

# Chart in concert pitch. Bass, alternate bass and a close string voicing.
CHORD = {
    'd':  (38,45,[53,57,62,64]), 'dc': (36,45,[53,57,62,65]),
    'd6': (38,45,[53,59,62,69]), 'df': (41,45,[50,57,62,65]),
    'b':  (35,41,[53,57,62,65]), 'bb': (34,41,[53,57,62,65]),
    'a':  (33,40,[52,55,61,64]), 'ab': (33,40,[55,58,61,64]),
    'g':  (31,38,[53,58,62,69]), 'e':  (40,46,[55,58,62,67]),
    'f':  (41,48,[52,57,60,65]), 'ce': (40,43,[52,55,60,64]),
    'eb': (39,46,[55,58,60,63]), 'D':  (38,45,[54,57,60,66]),
    'F':  (41,48,[51,57,60,65]), 'c':  (36,43,[52,58,62,67])
}
CHART = """
d dc bb ab  g df e a
d dc b bb  g ab d6 a
f ce eb D  g bb e ab
d dc b bb  g df e a
bb a d6 F  g c e ab
""".split()

# Time is in quarter notes. A little hesitation on the upbeats.
def swing(b):
    return BEAT*(b+.050*sin(np.pi*b)**2)


# The animal leaps up a fifth, noses one semitone too far, then folds back.
# (beat, key, held beats, touch)
LEAP = [(0,62,.37,1.1),(.75,69,.46,1),(1.5,70,.21,.77),(2,69,.67,1.05),(3,65,.54,.86)]
TUCK = [(.5,64,.45,.87),(1.25,62,.32,.77),(2,64,1.08,1)]
A = [
    LEAP, TUCK,
    [(0,65,.32,.94),(.75,72,.48,1),(1.5,74,.23,.81),(2,72,.62,1.04),(3,69,.47,.86)],
    [(.5,67,.33,.89),(1.25,65,.22,.68),(2,64,.91,1),(3.5,61,.25,.69)],
    [(0,62,.47,1),(.75,67,.43,1),(1.5,69,.21,.78),(2,70,.92,1.08),(3.5,69,.27,.78)],
    [(0,65,1.19,1), (1.5,64,.27,.78),(2,62,.71,1)],
    [(.5,58,.4,.83),(1,62,.31,.79),(1.5,65,.44,1),(2.5,64,.64,.84),(3.5,62,.26,.65)],
    [(0,61,1.23,1), (2,57,.44,.78)]
]
A2 = [
    LEAP, [(.5,64,.44,.94),(1.25,62,.33,.8),(2,60,.96,.93),(3.5,62,.33,.71)],
    [(0,65,1.38,1.12),(1.75,64,.19,.61),(2,62,.41,.93),(2.75,59,.53,.77)],
    [(.5,60,.33,.83),(1,62,.31,.89),(1.5,65,1.31,1.1)],
    [(0,67,.38,1),(.75,74,.48,1),(1.5,76,.25,.76),(2,74,.58,.96),(3,70,.43,.87)],
    [(.5,69,.45,.93),(1.25,67,.34,.78),(2,64,.72,1),(3,61,.39,.75)],
    [(0,62,1.52,1.08),(2,57,.47,.77),(2.75,59,.39,.72)],
    [(.5,61,.65,.86),(1.5,64,.32,.74),(2,67,.4,.95),(3,70,.45,.8)]
]
# Open the windows in the middle eight. Long breaths above a walking bass.
B = [
    [(0,69,1.65,1), (2,67,.34,.81),(2.5,65,.35,.79),(3,64,.82,.91)],
    [(.5,67,1.51,.96),(2.5,60,.73,.8)],
    [(0,63,1.47,1),(1.5,65,.27,.73),(2,67,1.18,.94),(3.5,70,.31,.74)],
    [(0,69,.63,.96),(1,66,.39,.78),(1.5,62,1.44,.91)],
    [(.5,58,.35,.85),(1,62,.32,.8),(1.5,67,1.41,1),(3,69,.62,.89)],
    [(0,70,1.36,1),(1.5,69,.37,.78),(2,65,1.25,.92)],
    [(0,67,.74,.95),(1,65,.36,.84),(1.5,64,.44,.83),(2.5,62,.85,.95)],
    [(0,61,1.67,1.04),(2,64,.41,.82)]
]
C = [
    [(0,74,.37,1),(.75,69,.39,.94),(1.5,70,.24,.76),(2,69,.74,.96),(3,65,.37,.84)],
    [(.5,64,.39,.91),(1.25,62,.33,.83),(2,61,1.02,1)],
    [(0,62,.45,1),(.75,69,.47,.98),(1.5,71,.24,.77),(2,69,.71,.94),(3,65,.39,.87)],
    [(.5,63,.45,.86),(1.25,60,.31,.75),(2,57,.72,.91),(3,60,.45,.78)],
    [(0,58,1.06,1),(1.5,62,.33,.75),(2,65,.39,.83),(2.75,69,.44,.88)],
    [(.5,67,.46,.87),(1.25,64,.31,.74),(2,62,1.1,.98)],
    [(.5,58,.51,.84),(1.25,62,.28,.72),(2,64,1.05,.97)],
    [(0,61,1.14,.98),(2,57,.47,.83)]
]


def score():
    m = Mix(LOOP, True)
    line = A+A2+B+A[:4]+[A2[4]]+A[5:]+C
    assert len(line) == len(CHART) == BARS
    for bar, name in enumerate(CHART):
        root, fifth, voicing = CHORD[name]
        following = CHORD[CHART[(bar+1)%BARS]][0]
        section, k = divmod(bar,8)
        sparse = bar in (7,15,23,31,39)
        def place(b, lag=0):
            return swing(4*bar+b)+lag+U(-.006,.006)

        # Leave a hole every eighth bar for the pickup.
        passing = following + (1 if following < root else -1)
        if section == 2:
            bassline = [(0,root,.97,1),(1,fifth,.68,.72),(2,root+12,.79,.85),(3,passing,.72,.69)]
        elif k in (1,4,6):
            bassline = [(0,root,1.16,1),(1.5,fifth,.37,.71),(2.5,root+12,.48,.79),(3.5,passing,.32,.58)]
        else:
            bassline = [(0,root,.89,1),(1.5,root+12,.33,.64),(2,fifth,.94,.86)]
            if k in (2,5):
                bassline.append((3.25,passing,.39,.66))
        if sparse:
            bassline = [(0,root,1.45,1),(2,fifth,.41,.77),(3.5,37,.31,.55)]
            if bar == 15:
                bassline[-1] = (3.5,40,.31,.58)
        for b,n,d,v in bassline:
            string(m,place(b),n,d*BEAT,.367*v,-.035,True)

        chops = ([(.5,.22,.68),(1,.42,1),(2.75,.21,.71),(3,.36,.83)] if k%2
                 else [(.5,.32,.85),(1.75,.22,.68),(2.5,.48,1)])
        if sparse:
            chops = [(1,.55,.91),(2,.23,.63)]
        if section==2 or (section==4 and k>=4):
            for j, idx in enumerate([0,2,1,3,2,1,0,2]):
                if sparse and j>4:
                    break
                string(m,place(j/2,.009),voicing[idx],.41,.21*(1-.22*(j%2)),.37)
        else:
            for b,d,v in chops:
                start = place(b,.009)
                order = voicing[::-1] if b%1 else voicing
                for j,n in enumerate(order):
                    string(m,start+.010*j,n,d*BEAT,.173*v*U(.85,1.09),.32+j*.041)

        # Brush on paper, eraser kick and two pencils of unequal length.
        for b in ([0] if sparse else [0,2 if k%2==0 else 2.5]):
            thump(m,place(b),.263 if b==0 else .195,.162,156,74)
        for b in ([1] if sparse else [1,3]):
            p = place(b,.014)
            knock(m,p,.197,402+U(-12,12),-.39,.064,.47)
            brush(m,p-.027,.084,.115,-.33,.84,.33,.24)
        for j in range(8):
            if (sparse and j>=4) or (bar<4 and j%2==0):
                continue
            brush(m,place(j*.5,-.009),U(.026,.043)*(1+.48*(j%2)),U(.042,.086),
                  .27,1.16,.21,.32)
        if k%2 and not sparse:
            for b,v in [(2.25,.083),(2.5,.128),(3.5,.098)]:
                knock(m,place(b),v,657,.49,.054,.25)
        if sparse:
            brush(m,place(2.68),.071,.59,0,.73,.76,.26,.49)
            for j in range(3):
                knock(m,place(3+j*.25),.047+.014*j,495+91*j,-.3,.065,.39)

        # Hand the phrase between two players. Keep the response in the gaps.
        use_reed = section in (1,2) or (section==3 and k>=4) or (section==4 and k<4)
        prev = None
        for b,n,d,v in line[bar]:
            p = place(b,.008 if use_reed else 0)
            if use_reed:
                reed(m,p,n,d*BEAT,.263*v,-.14,prev)
                if section==3 or (section==1 and b==0):
                    wood(m,p+.012,n,d*BEAT,.121*v,.21)
            else:
                wood(m,p,n,d*BEAT,.357*v,-.19)
                if section==3 and k<4 and b in (0,2):
                    ring(m,p+.008,.072*v,hz(n+12),.62,.24)
                if section==3 or (section==4 and k==6):
                    string(m,p+.012,n-12,d*BEAT,.24*v,.18)
            prev = n
        if section==2:
            for b,n in [(2.5,voicing[2]+12),(3.5,voicing[1]+12)]:
                wood(m,place(b),n,.15,.116,-.43)
        elif k in (1,3,5,7):
            replies = {1:[69,65],3:[64,61],5:[57,62],7:[64,61]}
            notes = replies[k] if section in (0,3) else voicing[1:3]
            if section==4 and k==7:
                notes = [57,61]
            for j,n in enumerate(notes):
                p = place(3.05+.49*j)
                if use_reed:
                    wood(m,p,n+12,.17,.134,.22)
                else:
                    ring(m,p,.137,hz(n+12),.52,.29)
    return space(m,.245)


def liquid(m, at, gain, length, freq, pan=0, rise=True):
    t = clock(length)
    ph = angle(t, freq*(.57 if rise else 1.66),freq,length*.24)
    x = sin(ph)+.22*sin(2.02*ph)+.12*sin(3*ph)
    m.put(at,(x+.10*noise(t,760,3700))*exp(-t*4/length)*edge(t,.002),gain,pan)


def finale(name):
    m = Mix({'win':2, 'lose':2, 'clear':3.4}[name])
    if name=='lose':
        # It tries to play the leap again and runs out of air.
        pulp(m,0,.55,.47,0,.76)
        pulp(m,.47,.37,.23,-.11,.91)
        thump(m,.067,.71,.44,258,67)
        for p,n,d in [(0,62,.22),(.29,57,.26),(.64,53,.33),(1.02,52,.27),(1.36,50,.41)]:
            reed(m,p,n,d,.54*(1-p*.25),-.18)
            wood(m,p+.015,n+12,.2,.29,.21)
            string(m,p,n-12,d,.38,.15)
        brush(m,1.12,.19,.59,.11,.84,.65,.33,.25)
        knock(m,1.65,.24,243,.21,.13,.2)
        return m

    # Victory turns the same minor hook into a major one. The last chord
    # lands after a little pause for the prize card.
    big = name=='clear'
    thump(m,0,.88,.31,307,92)
    pulp(m,.006,.38,.28)
    for j in range(3):
        knock(m,.02+.108*j-.014*j*j,.76/(j+1),254+59*j,j*.14,.115,.72)
    pulse = .145 if big else .132
    melody = [(0,62,1.25),(1.5,69,.94),(2.5,71,.68),(3.5,69,1.4),(5,66,1.1)]
    harmony = [(0,[38,54,57,62]),(3.5,[45,52,57,61])]
    if big:
        melody += [(6.5,67,.86),(7.5,71,.9),(8.5,74,1.6),(10.5,73,.66),
                   (11.5,71,.77),(12.5,69,1.44),(15,74,3.85)]
        harmony += [(6.5,[43,55,59,62]),(10.5,[45,55,61,64]),(15,[38,54,57,62,66])]
        for j in range(12):
            knock(m,.98+.095*j,.135+.012*j,389+19*j,(-1)**j*.3,.08,.51)
            brush(m,.98+.095*j,.075,.087,.35,1.12)
    else:
        melody += [(6.5,64,.72),(8,74,2.48)]
        harmony += [(8,[38,54,57,62,66])]
    for b,n,d in melody:
        p = .098+b*pulse
        wood(m,p,n,.14*d,.58,-.19)
        reed(m,p+.014,n,max(.10,d*pulse),.33,.16)
        ring(m,p,.24,hz(n+12),.68,-.26)
    for b,ch in harmony:
        p = .092+b*pulse
        string(m,p,ch[0],.53,.93,0,True)
        for j,n in enumerate(ch[1:]):
            string(m,p+.018*j,n,.4,.44,.32)
    end = 2.27 if big else 1.15
    brush(m,end-.21,.22,.24,.1,1.14,.6,.34,.4)
    knock(m,end,.29,436,.11,.097,.34)
    for j,n in enumerate([78,81,86,90] if big else [78,81,86]):
        ring(m,end+.081*j,.32-.036*j,hz(n),.84,.38-.21*j)
    return m


def events():
    # Gains below the mixes are targets for the loudest 100 ms, K-weighted.
    m = Mix(.12)
    knock(m,0,.74,518,-.04,.065,.35)
    brush(m,0,.26,.032,.06,1.14,.14,.25)
    knock(m,.013,.26,810,.08,.042,.2)
    yield 'tap',m,-24.6,.085

    m = Mix(.25)
    for p,f in [(0,428),(.106,333)]:
        knock(m,p,.48,f*.72,0,.089,.28)
        t = clock(.134)
        ph = angle(t,1.056*f,f*.95,.05)
        m.put(p,(sin(ph)+.39*sin(3*ph)+.25*sin(2*ph)+.11*sin(5*ph))*edge(t,.006,.075)*exp(-9*t),.55)
        brush(m,p,.13,.083,0,.71,.22)
    yield 'nope',m,-17.6,.112

    for i,(scale,p,lean) in enumerate([(1,.083,-.08),(.93,.076,.09),(1.074,.091,.03),(.98,.07,-.04)],1):
        m = Mix(.16)
        brush(m,0,.52,p+.031,lean,scale,.49,.24,.26)
        fibers(m,.008,.14,p,10,lean,scale)
        knock(m,p,.53,593*scale,.12,.057,.31)
        brush(m,p,.32,.041,lean,1.2,.15,.44)
        yield f'draw{i}',m,-23.8,.072

    for i,r in enumerate([1.045,.952],1):
        pan = .12*(-1)**i
        m = Mix(.12)
        knock(m,0,.365,407*r,pan,.049,.18)
        brush(m,.003,.38,.093,pan,1.08*r,.47,.26,.18)
        liquid(m,.029,.585,.085,1018*r,pan)
        yield f'pick{i}',m,-23.3,.087

        m = Mix(.22)
        # Flat first contact, the far corner slaps down and skids to rest.
        knock(m,0,.79,313*r,pan,.111,.42,.13)
        brush(m,0,.62,.039,pan,.84,.11,.32)
        knock(m,.012,.56,212*r,-pan,.133,.51,.14)
        brush(m,.013,.42,.118,-pan,.86,.16,.32,-.19)
        fibers(m,.006,.24,.039,10,pan,.83)
        knock(m,.072,.27,428*r,-pan,.066,.28)
        yield f'play{i}',m,-22.1,.119

        m = Mix(.4)
        for p,side in [(0,-.24),(.083/r,.21)]:
            brush(m,p,.44,.091,side,1.09*r,.57,.31,.1)
            fibers(m,p,.31,.08,24,side,r)
            knock(m,p+.049,.38,426*r,side,.063,.44)
        # A spring out of the folds, two tiny feet, and a chirrup.
        liquid(m,.155,.42,.124,hz(74),-.1)
        wood(m,.181,74,.107,.42,-.16)
        ring(m,.236,.32,hz(81),.17,.24,.08,-.044)
        for j in range(2):
            knock(m,.242+.029*j,.34-.11*j,298*r,.11,.072,.26)
        yield f'fold{i}',m,-19.9,.151

        m = Mix(.28)
        # Two nested binder clips lock open, then chime a clean fifth.
        knock(m,0,.67,352*r,0,.085,.91)
        thump(m,.003,.39,.11,367,171)
        for j,n in enumerate([74,81]):
            ring(m,.009+.046*j*r,.64-.15*j,hz(n)*(1+.1*(r-1)),.34,(-1)**j*.21,.34)
        knock(m,.051*r,.32,822*r,-pan,.049,.61)
        brush(m,.004,.22,.068,pan,.9,.17)
        yield f'block{i}',m,-19.6,.14

    m = Mix(.45)
    brush(m,0,.52,.217,-.03,1,.55,.5,.34)
    fibers(m,.004,.43,.197,65,0,.99,True)
    knock(m,.172,.83,272,0,.136,.61)
    for j,n in enumerate([69,76,86]):
        ring(m,.179+.043*j,.44-.07*j,hz(n),.36,-.27+.27*j,.12)
    yield 'crease',m,-18.4,.17

    for i,(freq,dt) in enumerate([(235,.044),(264,.038),(224,.05),(252,.041)],1):
        m = Mix(.22)
        side = (-1)**i*.12
        brush(m,0,.33,dt+.011,-side,1.08,.72,.18,.21)
        t = clock(dt+.018)
        m.put(0,noise(t,490,1600)*edge(t,dt,.015),.22,-side)
        thump(m,dt,.93,.157,2.08*freq,freq*.59,side,1.71)
        knock(m,dt,.81,1.45*freq,side,.091,.79,.76)
        brush(m,dt,.51,.053,side,.91,.08,.62)
        fibers(m,dt,.36,.043,16,side,.88)
        knock(m,dt+.018,.39,647,0,.063,.84)
        yield f'hit{i}',m,-21.9,.1

    m = Mix(.35)
    thump(m,0,1,.282,332,78,0,1.72)
    knock(m,.004,.86,186,.04,.19,.84)
    pulp(m,.006,1.09,.218,-.04,.89)
    pulp(m,.147,.44,.143,.11,.91)
    yield 'smash',m,-16.1,.128

    m = Mix(.5)
    # A splintering edge over a displaced second heartbeat.
    thump(m,0,1,.365,402,72,0,2.14)
    thump(m,.179,.93,.283,192,66,0,1.64)
    # Carry the second pulse up into the phone band.
    knock(m,.18,.55,336,0,.166,.48,.72)
    knock(m,0,.82,198,0,.212,.93,.91)
    fibers(m,0,.46,.091,39,0,.71,True)
    t = clock(.428)
    ph = angle(t,390,116,.107)
    x = sin(ph)+.67*sin(1.068*ph)+.36*sin(2.41*ph)
    x += .58*noise(t,193,2270,[(475,81,1.5)])
    m.put(.003,np.tanh(1.7*x)*edge(t,.003,.16)*exp(-5*t),.9)
    yield 'hurt',m,-15.3,.161

    m = Mix(.4)
    brush(m,0,.26,.25,0,.86,.63,.29,.34)
    for j,n in enumerate([50,57,62,69]):
        ring(m,j*.058,.48-j*.043,hz(n+12),.352,.15*(-1)**j,.41,-.028)
        knock(m,j*.058,.47,274+j*44,.08,.08,.48)
    yield 'guard',m,-18.6,.172

    m = Mix(.6)
    brush(m,0,.27,.361,0,.92,.35,.19,-.23)
    for j,n in enumerate([62,66,69,76,81]):
        p = [0,.095,.173,.242,.334][j]
        liquid(m,p,.51-.053*j,.154,hz(n),.19*(-1)**j)
        ring(m,p+.039,.29-.014*j,hz(n),.36,-.31+.15*j,.02)
    yield 'mend',m,-18.5,.198

    m = Mix(.3)
    thump(m,0,.48,.084,415,162)
    brush(m,0,.35,.206,0,1.02,.33,.57)
    for j in range(15):
        p = .006+.17*(j/15)**1.47
        liquid(m,p,.25,.038,U(410,749)*(1+j*.067),U(-.14,.14))
    liquid(m,.18,.85,.11,254,0,False)
    knock(m,.188,.44,379,0,.073,.28)
    yield 'stick',m,-18.9,.091

    m = Mix(.35)
    for p,r in [(0,1),(.156,1.12)]:
        brush(m,p,.64,.113,-.12,1.45*r,.56,.19,.25)
        fibers(m,p,.26,.092,24,0,1.25)
        knock(m,p+.067,.54,983*r,0,.051,.88)
        ring(m,p+.066,.43,1760*r,.122,.14,1)
        ring(m,p+.071,.31,2691*r,.092,-.19,.92)
    yield 'cut',m,-18.4,.112

    m = Mix(.5)
    liquid(m,0,.72,.173,711,-.05)
    liquid(m,.028,.49,.145,356,.09,False)
    for j in range(48):
        p = U(0,.387)
        liquid(m,.051+p,U(.072,.22),U(.018,.076),U(810,2450)*(1-p*1.75),U(-.33,.33))
    brush(m,.013,.28,.433,0,.68,.22,.46,.18)
    thump(m,.174,.43,.308,268,92)
    yield 'soak',m,-18.2,.137

    m = Mix(.8)
    t = clock(.796)
    for side in (-1,1):
        x = noise(t,110,490,[(295,58,1.77)])*.64
        x += noise(t,420,2700)*.29*(1+.34*drift(t,19))
        m.put(0,x*edge(t,.002,.16)*env(t,0,.11,.139,.53,.27,1,.4,.51,.47,.62,.76,.02),
              .57,side*.67)
    for j in range(9):
        p = .004+.055*j+U(0,.012)
        brush(m,p,.21,.112,-.36+j*.09,U(.69,1.1),.49,.32,.23)
        knock(m,p+.087,.129,U(210,450),-.39+.1*j,.09,.31)
    yield 'blow',m,-18,.12

    m = Mix(.45)
    for p,d in [(0,.076),(.093,.274)]:
        fibers(m,p,.76,d,int(552*d),0,1,True)
        brush(m,p,.44,d,.06,.89,.58,.73,.31)
        for j in range(int(132*d)):
            frac = j/(132*d)
            knock(m,p+d*frac**1.25,.24,337+465*frac,-.22+.44*frac,.022,.57)
    knock(m,.355,.48,547,.18,.061,.79)
    yield 'tear',m,-17.8,.097

    m = Mix(.6)
    pulp(m,0,.22,.321,0,.61)
    t = clock(.53)
    ph = angle(t,83,235,.225)
    x = sin(ph)+.5*sin(2.004*ph)+.32*sin(3*ph)+.28*sin(1.512*ph)+.31*sin(4.01*ph)+.27*sin(5.026*ph)
    # The paper buzzes under tension. Upper partials carry the rise on a phone.
    strain = (.28*sin(3*ph)+.21*sin(5*ph)+.12*sin(7.01*ph))*(1+.24*sin(16*TAU*t))
    m.put(0,(.82*np.tanh(x)+strain)*edge(t,.013,.12)*env(t,0,.2,.43,1,.53,.3),.93)
    for j in range(3):
        knock(m,j*.163,.46+.16*j,239-j*42,0,.17,.66)
    thump(m,.36,.69,.227,257,84)
    yield 'grow',m,-16.6,.14

    m = Mix(.6)
    brush(m,0,.28,.256,-.06,.88,.39,.35,.41)
    for p,n in [(0,62),(.108,69),(.206,70),(.286,69),(.391,65)]:
        wood(m,p,n,.104,.53,-.11)
        ring(m,p+.011,.18,hz(n+12),.193,.21)
    yield 'turn',m,-19.1,.181

    for name,level in [('win',-15.0),('clear',-14.2),('lose',-15.9)]:
        yield name,finale(name),level,.226


def k_power(x):
    # Frequency response of the 44.1 kHz BS.1770 shelving and high-pass stages.
    n = len(x)
    z = exp((-1j*TAU/n)*np.arange(n//2+1))
    w = (1.53084123-2.65098*z+1.16907908*z*z)/(1-1.66365511*z+.71259543*z*z)
    w *= (1-2*z+z*z)/(1-1.98916967*z+.98919904*z*z)
    return sum(np.fft.irfft(np.fft.rfft(c)*w,n)**2 for c in x.T)


def meter(x, music):
    e = k_power(x)
    if music:
        return -.691 + 10*np.log10(e.mean())
    width = samples(.1)
    y = np.cumsum(e)
    return -.691 + 10*np.log10(np.max(y[width:]-y[:-width])/width)


def finish(x, target, music=False):
    if not music:
        x *= edge(clock(len(x)/SR),.00048,min(.046,len(x)/SR*.15))[:,None]
    x *= 10**((target-meter(x,music))/20)
    # Soft knee for exceptional coincident transients, linear below the knee.
    for _ in range(2):
        above = np.abs(x)>.51
        if not np.any(above):
            break
        a = x[above]
        x[above] = np.sign(a)*(.51+.218*np.tanh((np.abs(a)-.51)/.218))
        x *= 10**((target-meter(x,music))/20)
    return x


def write(folder, name, x):
    with wave.open(str(folder/(name+'.wav')), 'wb') as w:
        w.setparams((2,2,SR,0,'NONE',''))
        for start in range(0,len(x),SR):
            y = x[start:start+SR]
            dither = rng.random(y.shape)-rng.random(y.shape)
            w.writeframes(np.rint(y*32767 + dither).astype('<i2').tobytes())


def main(folder):
    folder.mkdir(parents=True,exist_ok=True)
    write(folder,'desk',finish(score(),-18,True))
    for name,m,level,wet in events():
        # Reduce the cumulative edge of bright, repeated paper sounds.
        cutoff = {'draw':4300,'pick':4850,'cut':7500,'tear':8500}.get(name.rstrip('1234'),15300)
        write(folder,name,finish(space(m,wet,cutoff),level))
    data = dict(desk=dict(bpm=BPM,beats_per_bar=METER,bars=BARS,seconds=LOOP))
    (folder/'music.json').write_text(json.dumps(data, indent=2)+'\n')


if __name__ == '__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
