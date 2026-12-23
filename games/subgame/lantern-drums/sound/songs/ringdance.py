#!/opt/homebrew/bin/python3
"""Lantern Drums • Ringdance. Render with make.py [destination]."""
import json
from pathlib import Path
import sys
import numpy as np

import band
from band import SR, TAU, time, air, fade, hz, db, rms, combine, stereo, modes

BPM, BARS, SPB = 98, 33, 27000
assert SPB * BPM == 60 * SR and SPB % 12 == 0
Q = SPB / SR
LEN = BARS * 4 * SPB
SEED = 725149
rng = np.random.default_rng(SEED)
INFO = dict(bpm=BPM, beatsPerBar=4, bars=BARS, seconds=LEN/SR, loop=False)
SECTIONS = [(0, 'Two steps and a bow'), (4, 'Across the circle'),
            (8, 'The flute joins in'), (12, 'Room for one more'),
            (16, 'Face the tower'), (20, 'Arms up high'),
            (24, 'All hands around'), (30, 'One last turn'), (32, 'Together')]


def part():
    # Capitals are the steps for beginners, lower case adds the answering
    # strokes. + is skin, - is rim on the full chart. A three-cell group
    # is a triplet, a four-cell group is in sixteenths.
    step = 'L.-. L.-+ r.l. R.+-'
    back = 'L..+ ..r. l.-. R.l-'
    lift = 'L.r. L.-. r.+- R..+'
    call = 'L..- l.+. R.r. +.l-'
    answer = 'R.r. ..l- L..- r.+.'
    climb = 'L.+. ..r- L.-. R.l+'
    bars = [
        '.... .... .... ....', '.... l..- L.-. R.+-',
        step, 'L.l. ..r. R... ....',
        step, back, 'L..- r.+. R.l. r.+-', 'L.r. ..l+ R... r+-',
        lift, back, step, 'L.l+ r.-. R... ....',
        call, answer, 'L.r. L.+. R... ....', '.... .... .... ....',
        'L... R..- ..l. L...', 'L..+ r... R... ..l-',
        'L.r. ..l+ R.+. r..+', 'R... l.+. L... R+l-',
        climb, 'L.r. l.+- R.l. -.+.', 'R.r. ..l- L..+ R.-+',
        'L..+ r.-. L.l. R+-',
        'B.-. L.-+ r.l. R.+-', back, lift, 'L.+. r..- L.-. R.l+',
        step, 'L.-+ ..r- L.l- R.+-', 'B.r. L.+. R... ....', '.... .... .... ....',
        'B... .... .... ....',
    ]
    notes = []
    assert len(bars) == BARS
    for b, line in enumerate(bars):
        assert len(line.split()) == 4
        for q, cell in enumerate(line.split()):
            assert len(cell) in [3, 4]
            for j, key in enumerate(cell):
                if key == '.':
                    continue
                hand = {'+':'L', '-':'R'}.get(key, key.upper())
                rank = 1 if key.isupper() else 2 if key.islower() else 3
                notes.append(dict(beat=b*4+q+j/len(cell), hand=hand, rank=rank))
    return dict(bpm=BPM, beatsPerBar=4, bars=BARS, notes=notes,
                sections=[dict(bar=b,name=n) for b,n in SECTIONS],
                rolls=[dict(beat=59,beats=4,rank=2),dict(beat=123,beats=4,rank=3)])


# G major pentatonic with F sharp in the turnaround. Upper case starts at middle C, lower case one octave up.
# Two walking quarters and two tucked-in eighths leave the fourth beat
# open to the clappers. Each fourth bar turns back to pick up the dancers.
TUNE = [
    'G-A-BG..', 'D--EG-..', 'G-A-Bd..', 'A---..DE',
    'G-A-BG..', 'D--EG-AB', 'd--BAGED', 'G---..DE',
    'G-A-BG..', 'D--EG-..', 'G-A-Bd..', 'A---..AB',
    'd-B-AG..', 'B--Ad-de', 'e--dB-A-', 'G---..Bd',
    'e--dB-A-', 'G---..AB', 'd--BAG..', 'A---..Bd',
    'e--dB-d-', 'g---e-d-', 'A-dBA-FE', 'D---..DE',
    'G-A-BG..', 'D--EG-..', 'G-A-Bd..', 'A---..DE',
    'G-A-BG..', 'D--EG-AB', 'd--BAGED', 'D---....', 'G-......'
]
PITCH = dict(C=60,D=62,E=64,F=66,G=67,A=69,B=71,c=72,d=74,e=76,g=79,a=81)

# Bass, second step, step back, then the zither voicing from bottom to top.
HARM = {
    'G': (43,50,47, 55,59,62,69,74),
    'C': (48,55,52, 55,60,64,67,74),
    'D': (50,57,45, 57,62,66,69,76),
    'S': (45,52,50, 57,62,67,69,74),
    'E': (40,47,52, 55,59,64,67,74),
    'B': (47,54,50, 54,59,62,69,74),
    'A': (45,52,48, 55,60,64,69,74),
    'T': (50,55,50, 55,59,62,67,74),
}
CHANGES = 'GCGS' 'ECTG' 'GCTD' 'GBCE' 'ECBS' 'ECDT' 'GCGS' 'ECTD' 'G'


def bow(n, length, previous, scoop):
    """Small skin-bodied bowed lute. Portamento, bow changes and rosin."""
    t = time(length)
    f = hz(n)
    slow = air(t, 2, 19)
    contact = air(t, 34, 135)
    cents = 3.6*slow + rng.uniform(-4,4)
    cents += rng.uniform(14,24)*np.sin(TAU*t*rng.uniform(4.7,5.8)+.5)*np.clip((t-.09)*6,0,1)
    if previous is not None:
        cents += np.clip(previous-n,-3,3)*100*np.exp(-(t/.016)**2)
    else:
        cents -= (143 if scoop else 48)*np.exp(-(t/(.051 if scoop else .021))**1.4)
    cents -= 18*(t/length)**9
    phase = np.cumsum(2**(cents/1200))*f*TAU/SR
    force = .89+.045*slow+.025*contact+.17*np.sin(np.pi*t/length)
    y = np.zeros_like(t)
    for k in range(1, min(23,int(6900/f))):
        freq = k*f
        body = (.45 + .9*np.exp(-((freq-460)/250)**2)
                + .72*np.exp(-((freq-980)/250)**2) + .47*np.exp(-((freq-2410)/620)**2))
        weight = body*(.77+.23*np.cos(1.25*k))/k**1.12
        y += weight*np.sin(phase*k+.012*k*contact+.46*np.sin(k*1.7))*force**(1+k*.11)
    y += (.023+.076*np.exp(-t/.038))*air(t,1100,5400)*(1+.56*np.sin(phase))
    return y*fade(t, .019 if previous else .042, min(.092,.28*length))


def sing(n, length, singer, open_vowel):
    """Single member of a distant unison, changing from a hum to an open O."""
    t = time(length)
    f = hz(n)
    drift = air(t,2,12)
    cents = (singer-2)*5 + drift*6 - 92*np.exp(-t/.051) - 32*(t/length)**6
    cents += 16*np.sin(TAU*rng.uniform(4.4,5.6)*t+singer)
    phase = np.cumsum(2**(cents/1200))*TAU*f/SR
    mouth = np.minimum(t/.14,1)*np.minimum((length-t)/.19,1)
    formant = 365 + (245 if open_vowel else 116)*mouth + singer*13
    y = t*0
    for k in range(1,int(3600/f)):
        f1 = k*f
        env = .25+1.14/(1+((f1-formant)/109)**2)
        env += .79/(1+((f1-982-singer*51)/143)**2)+.4/(1+((f1-2530)/202)**2)
        y += env*np.sin(phase*k+.4)/k**1.18
    y += .017*air(t,890,3800)
    return y*(1+.048*drift)*fade(t,.079,.157)


def string(n, length, low=False):
    """Long strings of the bass koto, and their short, palm-stopped replies."""
    t = time(length)
    f = hz(n)*rng.uniform(.998,1.002)
    tau = (.38 if low else .29)
    phase = TAU*f*(t+.00053*(1-np.exp(-t/.038)))
    pick = rng.uniform(.19,.28)
    y = 0*t
    for k in range(1,min(20,int(5800/f))):
        decay = (1+.134*(k-1)**1.21)/tau
        body = 1+.56*np.exp(-((k*f-350)/128)**2)
        y += (body*np.sin(np.pi*k*pick)/k**1.31 * np.exp(-t*decay)
              * np.sin(phase*k*np.sqrt(1+.000067*k*k)+.27*k))
    y += .072*air(t,770,3700)*np.exp(-t/.009)
    return y*fade(t,.0037,min(.12,length*.34))


def sandal(beat):
    """The hollow heel and the lighter toe of a wooden sandal on the boards."""
    # Give each footfall its own repeatable grain. This also allows a
    # sample-accurate timing test by matching the transients in the master.
    held = band.rng
    band.rng = np.random.default_rng(SEED+500+beat)
    step = beat%4
    t = time(.165)
    f = [587,781,659,881][step]*band.rng.uniform(.983,1.017)
    y = modes(t,f,[1,1.89,2.71,4.35],[.79,.48,.32,.13],[.035,.019,.014,.012],.041,.005)
    y += .39*air(t,750,5030)*np.exp(-t/.008)
    y += .48*air(t,290,1060)*np.exp(-t/.029)
    band.rng = held
    return np.tanh(y)*np.minimum(.104+t/.00065,1)*fade(t+.00065,.00065,.023)


def bells():
    # One shaken bunch of suzu, with several tiny, independently moving pellets.
    t = time(.234)
    y = .69*air(t,4100,9700)*fade(t,.009,.06)*np.exp(-t/.047)
    for j in range(4):
        b = time(.18)
        z = modes(b,rng.uniform(2920,4170),[1,1.41,1.83],[1,.74,.48],[.036,.029,.034])
        combine(y,z*fade(b,.001,.032),rng.uniform(.001,.021),.23)
    return y


class Dance:
    def __init__(self):
        self.y = np.zeros((LEN,2))
        self.send = np.zeros(LEN)

    def play(self, beat, x, gain, pan=0, wet=.27, delay=0):
        i = round(beat*SPB)+round(delay*SR)
        a = x[:LEN-i]*gain
        self.y[i:i+len(a)] += stereo(a,pan)
        self.send[i:i+len(a)] += a*wet

    def pulse(self, b, level):
        q = 4*b
        fourth = b//8
        for i in range(4):
            self.play(q+i, sandal(q+i), [.714,.655,.64,.43][i]*max(level,.97),-.17,.21)
            if i == 3:
                # A close pair, then more and more people behind them.
                for k in range([3,5,6,9][fourth]):
                    self.play(q+i,band.clap(),(.368 if k<2 else .206)*level,
                              rng.uniform(-.9,.9),.47,0 if k==0 else rng.uniform(.002,.024))
            if b==31 or b in (14,15) and q+i>=59:
                continue
            if i in (0,2) or b>=8 and b not in (16,17,18,19):
                self.play(q+i+.5,bells(),.112*level,.56,.28)
        if b in (0,8,16,20,24,28):
            self.play(q,band.bronze(hz(86),1.31),.134,.46,.49)

    def footwork(self,b,level):
        q = 4*b
        a,up,back,*ch = HARM[CHANGES[b]]
        # First two steps forward, third step short, clearing the clap.
        for i,(pitch,length,gain) in enumerate([(a,1.14,.94),(up,.67,.56),(back,.84,.69)]):
            if b==31 and i>0:
                continue
            self.play(q+i,string(pitch,length*Q,True),gain*level*.93,-.04,.135)
        if b in (3,7,11,15,19,23,27,29):
            self.play(q+3.5,string(HARM[CHANGES[b+1]][0]+12,.29),.38,.03,.13)
        if b in (0,4,8,10,12,14,16,18,20,21,22,24,26,28,29,30,31):
            for j,k in enumerate([0,1,2] if b<20 else [0,1,2,4]):
                self.play(q,band.pluck(ch[k],1.53,'silk'),.238*level,-.44,.40,j*.012)
        if b==31:
            return
        # The short double stops on the offbeats lift the heels.
        pattern = [(1.5,2,.36),(2.5,0,.28)]
        if b in (1,5,9,13,17,25,29):
            pattern = [(.5,1,.29),(1.5,0,.39),(2.5,2,.29)]
        if b in (3,7,11,19,23,27):
            pattern = [(.5,0,.28),(1.5,1,.36),(2,2,.42),(2.5,3,.37)]
        if b in (14,15,30):
            pattern = [(.5,0,.26),(1.5,2,.32)]
        for p,k,g in pattern:
            self.play(q+p,band.pluck(ch[k],.39,'lute'),g*level,.43,.24)
            if b>=8 and b not in range(16,20):
                self.play(q+p,string(ch[k+1],.28),g*.58*level,.25,.26,.009)

    def line(self, b, text, instrument, volume, octave=0, pan=0):
        last = None
        for i, key in enumerate(text):
            if key in '.-':
                if key=='.':
                    last = None
                continue
            j = i+1
            while j<len(text) and text[j]=='-':
                j += 1
            end = j==len(text) or text[j]=='.'
            n = PITCH[key]+octave*12
            at = 4*b+i/2
            length = (j-i)*Q/2
            gain = volume*(.86 if i%2 else 1)*rng.uniform(.95,1.05)
            if instrument=='bow':
                x = bow(n,length+(.067 if end else .024),last,i==0)
                self.play(at,x,gain*(.39 if n>=76 else .46)/rms(x),pan,.36)
            elif instrument=='flute':
                grace = 2 if i==0 and key in 'GADd' and j-i>=3 and b%3 else 0
                x = band.pipe(n,length+(.025 if not end else .012),last,grace)
                self.play(at,x,gain*(.85 if n>=74 else 1),pan,.39)
            elif instrument=='song':
                for s in range(5):
                    x = sing(n-12 if s<4 else n,length+.068,s,key in 'GAd')
                    self.play(at,x,gain*.125/rms(x),(-1)**s*(.29+s*.115),.73,rng.uniform(.012,.046))
            elif instrument=='silk':
                self.play(at,band.pluck(n,length+.51,'silk'),gain,pan,.44)
            else:
                self.play(at,band.pluck(n,min(length+.14,.79),'lute'),gain,pan,.23)
            last = n

    def render(self):
        assert len(CHANGES)==len(TUNE)==BARS
        for b, tune in enumerate(TUNE[:-1]):
            assert len(tune)==8
            level = [1.02,.96,1,1,.82,1.04,1.08,1.08][b//4]
            self.pulse(b,level)
            self.footwork(b,level)
            if b<8:
                self.line(b,tune,'bow',.584,0,-.11)
                self.line(b,tune,'lute',.426,0,.31)
            elif b<16:
                self.line(b,tune,'flute',.415,0,.12)
                self.line(b,tune,'lute',.47,-1,-.29)
            elif b<24:
                self.line(b,tune,'bow',.54,0,-.16)
                self.line(b,tune,'silk',.36,-1,.36)
            else:
                self.line(b,tune,'flute',.413,0,.11)
                self.line(b,tune,'bow',.414,-1,-.21)
                self.line(b,tune,'lute',.395,0,.32)
        # Sing the sustained syllables and leave the fast pickups to the players.
        chorus = {5:'D--EG-..', 7:'G---....', 15:'G---....', 27:'A---....',
                  29:'D--EG-..', 30:'d--BA-..'}
        for b in (4,5,7,12,13,14,15,20,21,24,25,26,27,28,29,30,31):
            self.line(b,chorus.get(b,TUNE[b]),'song',.32 if b<24 else .45)
        for b,reply in [(1,'......DE'),(3,'...AG-..'),(5,'G---..AB'),(7,'..BAG-D.'),
                        (17,'...AG-E.'),(19,'..d-B-..'),(20,'G---A-B-'),
                        (21,'B---A-G-'),(22,'A-dBA-FE'),(23,'D---..DE')]:
            self.line(b,reply,'flute',.283 if b<20 else .305,0,.37)
        for b,reply in [(8,'G---D-..'),(9,'..D-E-G-'),(10,'G---B-..'),(11,'..D-E-F-'),
                        (12,'G---E-..'),(13,'D---F-..'),(14,'G---E-..'),(15,'..D-E-G-')]:
            self.line(b,reply,'bow',.394,-1,-.26)
        for b,reply in [(2,'......BA'),(6,'....GA..'),(9,'......DE'),(11,'....DA..'),
                        (16,'......DE'),(18,'......BA'),(23,'..DEG-A-'),
                        (24,'....D-..'),(25,'......DE'),(26,'......BA'),(27,'....DE..'),
                        (28,'..D-G-..'),(29,'G---..DE'),(31,'..DEF-..')]:
            self.line(b,reply,'silk',.297,1,-.49)
        # One clap after the roll, then the last chord has a full bar to ring.
        q = 128
        self.play(q,sandal(q),.79)
        self.play(q,string(43,2.32,True),.97,-.04)
        self.play(q,band.bronze(hz(86),2.22),.24,.39,.51)
        for i,n in enumerate((50,55,59,62,67,74,79)):
            self.play(q,band.pluck(n,2.25,'silk'),.37,(-1)**i*.46,.44,i*.006)
        self.line(32,TUNE[32],'bow',.5,-1,-.25)
        self.y += band.echo(self.send*.61,1.08,270,5600)[:LEN]
        # Let the first few dancers carry the bridge, and gather strength
        # through the rising call. Smooth dynamics never displace a beat.
        contour = [(0,0),(12,-.7),(28,-.5),(32,0),(56,.3),(61,0),(64,-2.1),
                   (75,-2.7),(79,-1.7),(83,-.7),(89,-.5),(94,-1.2),(96,.65),
                   (109,.25),(120,.94),(124,.3),(127,-1.6),(128,0)]
        events, gains = np.array(contour).T
        self.y *= np.interp(np.arange(LEN),events*SPB,db(gains))[:,None]
        self.y[-SR//2:] *= np.linspace(1,0,SR//2)[:,None]**2
        return self.y


def main(out):
    global rng
    rng = np.random.default_rng(SEED)
    band.rng = np.random.default_rng(SEED+1)
    out.mkdir(exist_ok=True,parents=True)
    y = Dance().render()
    y *= db(-18-band.loudness(y)[0])
    print('Before peak control:',band.loudness(y), 'first frame:',y[0],flush=True)
    band.write(out/'ringdance.wav',band.knee(y))
    for name,data in [('music',{'ringdance':INFO}),('ringdance.part',part())]:
        (out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
