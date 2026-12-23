#!/opt/homebrew/bin/python3
"""Lantern Drums / Shower. Run check.py after rendering for the played version."""
import sys
import json
from pathlib import Path
import numpy as np
import band
from band import SR, TAU, time, hz, rms, air, fade, modes, db, stereo

BPM, BARS = 150, 44
assert (60*SR) % BPM == 0
SPB = 60*SR // BPM
SEC = SPB / SR
LENGTH = BARS * 4 * SPB
SEED = 129047
SECTIONS = [(0,'Spots on the paper'),(4,'Run!'),(12,'Trays overhead'),
            (18,'Under the eaves'),(24,'Across the valley'),
            (28,'The second squall'),(36,'Over the bridge'),(40,'All at once'),(43,'One drop')]


def part():
    # Four sixteenths per group. Capitals are the foundation, lower case
    # fills out the walk. Expert decorations use + for skin and - for rim.
    spots = 'L... r... L.-. l...'
    chase = 'L.+. ..-. R... l.-.'
    knock = 'L... r.-. ..l. -.+.'
    answer = 'R.-. l... L..- ..-.'
    spray = 'R..- l... L.-. r.+-'
    skip = 'R..- ..l. +.r. ..+.'
    push = 'L.-. r..- L... b.+.'
    high = 'R..+ r... ..l. -.+.'
    beam = 'R... ..+. L... r...'
    tip = 'L... r... ..l. ..-.'
    # At the two open bars the soloist rolls across the whole roof.
    score = [
        None, None, spots, 'R..+ r... R.-. ..+.',
        chase, knock, chase, 'R... l.-. L..+ r.+-',
        chase, high, 'L.-. l... R..+ ..-.', 'R... l... +.r. -.+.',
        push, answer, skip, spray, 'l.-. L..+ r... R...', None,
        '.... L... ..-. R...', 'l... R... ..+. l...', tip, beam,
        'R... ..l. +... r..-', 'L... ..-. L... r.-.',
        'R... l.+. ..r. +.-.', answer, 'R.-. l..- ..r. ..+.', 'L..+ r... R.-. b.+.',
        chase, knock, 'B... ..-. R..- l.+.', spray,
        push, high, 'L.+. ..-. R..- l.-.', 'B... r.-+ ..l. -.+.',
        'L..- l.-. R... r.+.', 'R.+. b... L.-. +.-.',
        'l..- L... r.-. R...', None,
        '.... B.-. ..r. +.+.', 'L.+. r..+ R... r.+-',
        'L... r... B... ....', None
    ]
    assert len(score) == BARS
    notes = []
    for bar, pattern in enumerate(score):
        if pattern is None:
            continue
        assert list(map(len,pattern.split())) == [4]*4
        for step, c in enumerate(pattern.replace(' ','')):
            if c != '.':
                hand = {'+':'L','-':'R'}.get(c,c.upper())
                rank = 3 if c in '+-' else 1 if c.isupper() else 2
                notes.append(dict(beat=4*bar+step/4, hand=hand, rank=rank))
    rolls = [dict(beat=68,beats=4,rank=2),dict(beat=156,beats=4,rank=3)]
    return dict(bpm=BPM,beatsPerBar=4,bars=BARS,
                sections=[dict(bar=b,name=n) for b,n in SECTIONS],notes=notes,rolls=rolls)


# D, E, F, A and Bb are the roof's five pitches. The leading tone belongs
# to the band, and only appears on the A chord.
PITCH = dict(A=57,B=58,C=60,D=62,E=64,F=65,G=67,
             a=69,b=70,c=72,d=74,e=76,f=77,g=79,x=73)
# Bass, its reply, then the strings from low to high.
VOICING = dict(d=(38,45,50,57,62,65,69,76), b=(34,41,53,58,62,65,69,74),
               g=(43,38,50,55,58,62,69,70), a=(33,40,52,57,61,64,69,73),
               f=(41,48,53,57,60,65,69,72), c=(36,43,55,60,64,67,72,76),
               s=(45,40,52,57,62,64,69,74), t=(38,45,50,58,62,67,70,74))
CHANGES = 'dtds'+'dbgadbca'+'bgdfsa'+'dtbgsa'+'dtga'+'dbgadbca'+'bgsa'+'dad'
HOOK = ['aba d--a-','F-E-D-..','aba d--ef','e---..Ex',
        'aba d--a-','F-E-D-Fa','G-c-G-E-','Ax-e--..']
RUN = ['f-ef d-ba','G--D G-..','a-d-a-FE','F---.Fac','d-ed a-GE','E--x----']
RETURN = ['aba d--a-','F-E-D-..','aba d--ef','e--x e-a-',
          'aba d--fa','b-a-F-D-','E-G-c-eg','e--x--..']
LIFT = ['f-ef d-ba','G--D G-ab','a-de f-ed','x---e---']
TAG = ['.aba d--a','E-x- e-x-','d----...']


def deep_string(n, dur):
    """Thick wound bass string, stopped with the palm. Keep the octave
    strong so its rhythm survives on a tiny speaker."""
    t = time(dur)
    f = hz(n)*rng.normal(1,.001)
    p = TAU*f*(t+.00062*(1-np.exp(-t/.029)))
    y = 0
    for k,a in enumerate([.72,1,.43,.34,.13,.08,.11,.095,.075,.064,.038,.035],1):
        y += a*np.sin(k*p*(1+.000021*k*k)+.16*k)*np.exp(-t*(3+.65*k))
    y += .15*air(t,270,1960)*np.exp(-t/.014)
    return np.tanh(.91*y)*fade(t,.0028,min(.09,dur*.34))


def bow(n, duration, prev):
    """Small bowed lute. Hair noise, a nasal bridge and a fingertip slide."""
    t = time(duration)
    f = hz(n)
    cents = rng.normal(-3,3) + 4*air(t,2,19)
    cents += 21*np.sin(TAU*rng.uniform(5.1,6.05)*t)*np.minimum(t/.19,1)
    cents += (100*(prev-n) if prev else -81)*np.exp(-t/(.023 if prev else .043))
    p = TAU*f/SR*np.cumsum(2**(cents/1200))
    y = 0
    for k in range(1,min(26,int(7200/f))):
        gain = .64+1.18*np.exp(-((k*f-830)/360)**2)+.63*np.exp(-((k*f-2200)/490)**2)
        y += np.sin(p*k+.07*k*k)*gain/k**1.27
    y += air(t,1210,5000)*(.039+.12*np.exp(-t/.036))
    return y*(1+.054*air(t,3,31))*fade(t,.054 if prev else .089,min(.11,duration*.37))


def cane(n, open_end):
    # Two different lengths of bamboo, struck against a slat.
    t = time(.17)
    y = modes(t,hz(n),[1,1.97,3.08,4.37,6.18],[.91,.48,.33,.14,.064],
              np.array([.038,.018,.013,.009,.006])*(1 if open_end else .67),.047,.004)
    y += (.39*air(t,900,4900)+.22*air(t,3000,9600))*np.exp(-t/.0068)
    return np.tanh(y)*(.08+.92*fade(t,.00045,.036))*np.minimum(1,(t[-1]-t)/.019)


def drip(n, size=1):
    # Short splash and the upward chirrup of an air bubble, followed by
    # the pitched after-ring of the vessel under the leak.
    t = time(.86*size)
    f = hz(n)
    chirp = TAU*f*(1.03*t-.0093*(1-np.exp(-t/.021)))
    y = np.sin(chirp)*np.exp(-t/.046)+.3*np.sin(chirp*2.04)*np.exp(-t/.016)
    y += .33*air(t,800,6200)*np.exp(-t/.009)
    y += modes(t,f,[1,2.012,3.39],[.48,.122,.037],[.137*size,.081,.044],scatter=.00027)
    return y*(.035+.965*fade(t,.00088,.077))*np.minimum(1,(t[-1]-t)/.05)


class Alley:
    def __init__(self):
        # Soften the bottom strings by hand on shared attacks.
        self.skin = {n['beat'] for n in part()['notes'] if n['hand']=='L'}
        self.y = np.zeros((LENGTH,2))
        self.send = np.zeros(LENGTH)

    def play(self, beat, x, level, pan=0, wet=.16):
        i = round(beat*SPB)
        a = x[:LENGTH-i]*level
        self.y[i:i+len(a)] += stereo(a,pan)
        self.send[i:i+len(a)] += a*wet

    def pluck(self,q,n,v,dur=.86,pan=-.31,silk=False):
        x = band.pluck(n,dur*SEC,'silk' if silk else 'lute')
        if q in self.skin and n<=65:
            v *= .76
        self.play(q,x,v,pan,.225 if silk else .14)

    def melody(self,b,lines,level,player='pipe',pan=.09):
        score = ''.join(lines).replace(' ','')
        assert len(score)==8*len(lines)
        prev = None
        i = 0
        while i<len(score):
            j = i+1
            while j<len(score) and score[j]=='-':
                j+=1
            if score[i]=='.':
                prev = None
            else:
                n = PITCH[score[i]]
                end = j==len(score) or score[j]=='.'
                d = (j-i)*.5*SEC
                v = level*rng.uniform(.955,1.03)*(.91 if i%2 and j-i==1 else 1)
                if player=='bow':
                    x = bow(n,d+(.03 if end else .057),prev)
                    wet = .32
                else:
                    turn = (-2 if n%12==2 else 1) if j-i>=3 and n%12 in (2,9) else 0
                    far = player=='far'
                    x = band.pipe(n,d*(.905 if end else 1)+.024,prev,turn,far)
                    v *= (.90 if n>=74 else 1)*(.89 if far else 1)
                    wet = .55 if far else .19
                self.play(4*b+i*.5,x,v,pan,wet)
                prev = n
            i = j

    def finish(self):
        room = band.echo(self.send,1.13,190,5250)
        self.y += room[:LENGTH]
        self.y[-SR//5:] *= np.linspace(1,0,SR//5)[:,None]**2
        return self.y


def tune(s):
    # First the descending answer alone. The flute takes a whole breath
    # after the D so the drummer's double knock can be heard.
    s.melody(2,['....F-ED','E---..Ea'],.36,'bow',-.21)
    s.melody(4,HOOK,.537)
    s.melody(12,RUN,.557)
    # The far side of the street remembers Firstlight's A-D-B-A,
    # now in minor and falling into the sound of the rain.
    s.melody(19,['....a-db','a--FE-D-','D---....'],.211,'far',-.42)
    s.melody(22,['..D-E-a-','E--A....'],.23,'bow',.26)
    s.melody(24,['aba d--a-','G-F-D-..','G-ab a-GD','E--x--Ea'],.396,'bow',-.17)
    s.melody(28,RETURN,.622)
    s.melody(36,LIFT+TAG,.63)
    # A lower, sustained counterline pulls against the second squall.
    for b,phr in [(9,['D---..FD','E--G----']),(13,['D--B....','F---E-D-']),
                  (28,['D--E F-E-','D---..BA','B-D-G---','E---A-..']),
                  (32,['F---D-F-','D--F--D-','C---G-E-','A--E----']),
                  (36,['D--F--D-','B---..DG','E---F-E-','E--A----'])]:
        s.melody(b,phr,.192 if b<28 else .234,'bow',-.39)
    # High zither notes run back up the roof after a falling flute cadence.
    for b,keys in [(1,'DFa'),(5,'DFab'),(7,'Ea'),(9,'DF'),(11,'axea'),
                   (13,'DGa'),(15,'Fac'),(21,'DGa'),(25,'DGa'),(27,'Exea'),
                   (29,'DFab'),(33,'DFba'),(35,'Exea'),(37,'DGa'),(41,'axe')]:
        for i,k in enumerate(keys):
            s.pluck(b*4+4-(len(keys)-i)*.5,PITCH[k]+(12 if k.isupper() else 0),
                    .34 if b!=21 else .166,1.72,.46,True)


def backline(s):
    assert len(CHANGES)==43
    for b,key in enumerate(CHANGES):
        bass,reply,*v = VOICING[key]
        q = b*4
        roof = 18<=b<24
        sprint = 12<=b<18 or 28<=b<42
        loud = 1.14 if b>=28 else 1.06 if sprint else 1
        if b<4:
            loud = [.92,.91,.94,1.02][b]
        if 24<=b<28:
            loud = .70+.098*(b-24)
        for i in range(3 if b==42 else 4):
            at = q+i
            # The same pulse passes from bamboo to the water and back.
            if roof:
                s.play(at,cane(74 if i%2 else 69,True),.355 if i%2 else .425,-.17)
                note = [[86,81,77,76],[74,77,81,82],[81,77,76,74],
                        [82,79,74,69],[74,76,81,76],[73,76,81,85]][b-18][i]
                s.play(at,drip(note),[.49,.37,.41,.35][i],[-.4,.33,.06,-.17][i],.38)
                continue
            gain = [.83,.755,.82,.739][i]*max(.92,loud)
            s.play(at,cane(69 if not i%2 else 76,not i%2),gain,.22,.12)
            if i%2:
                for k in range(3):
                    s.play(at+k*.009,band.clap(),(.31 if sprint else .27)*loud,
                           [-.5,.18,.59][k],.21)
            if b!=42 and (sprint or i%2==0 or b<4):
                t = time(.174)
                brush = air(t,3950,9850)*np.exp(-t/(.046 if i%2 else .024))
                s.play(at+.5,brush*fade(t,.003,.041),.135*loud,-.55,.105)
        if roof:
            if b in [18,20,21,22,23]:
                s.pluck(q,bass+12,.46,3.8,-.23,True)
            for i,offset in enumerate([1.5,2.5,3.5] if b in (19,23) else [.5,2.5]):
                s.pluck(q+offset,v[[3,1,2][i]],.227,2.55,.31,True)
            continue
        if b==42:
            for p,n in [(0,38),(1,45),(2,38)]:
                s.play(q+p,deep_string(n,.73 if p==2 else .36),1.04)
                s.pluck(q+p,62 if p!=1 else 57,.52,1.4)
            for i,n in enumerate([50,57,62,69,74]):
                s.pluck(q+2+i*.009,n,.39,1.79,.27*(-1)**i,True)
            s.play(q+2,band.bronze(880,1.02),.21,.33,.21)
            break
        # Tied stabs on 1, the and of 2, and 4 under the hook.
        line = [(0,bass,1.15,1.22),(1.5,reply,.84,.78),(3,bass,.91,.78)]
        if b<3 or b in [5,9,13,15,25,29,33,37,40]:
            line = [(0,bass,1.16,1.5),(2,reply,.98,1.24)]
            if b>1:
                line.append((3.5,bass+12,.71,.43))
        if b in (17,39):
            line = [(0,bass,1.22,2.77)]
        for p,n,level,d in line:
            s.play(q+p,deep_string(n,d*SEC),level*loud*(.67 if q+p in s.skin else .85 if b>=4 else 1),.01,.06)
        # Low shamisen, plectrum brushing the skin on the way past.
        pattern = [(0,0,.72),(1.5,1,.68),(2.5,2,.45),(3,1,.59)]
        if b%2:
            pattern = [(0,1,.6),(.5,0,.46),(1,2,.57),(2,1,.61),(3.5,0,.53)]
        if sprint and b%2==0:
            pattern += [(.5,2,.43),(2,0,.55),(3.5,3,.46)]
        if b==0:
            pattern = [(0,0,.77),(1,1,.57),(2,2,.64),(3,1,.52)]
        if b in (17,39):
            pattern = [(0,1,.68),(1,2,.49),(2,3,.52),(3,4,.58)]
        for p,k,a in pattern:
            s.pluck(q+p,v[k],a*loud*(.88 if sprint else 1),.79)
        # Wide strings give the downbeats a pitched tail.
        for i,n in enumerate(v[1:4]):
            s.pluck(q+i*.013,n,(.185 if q in s.skin else .221)*loud,2.55,.41,True)
        if sprint and b not in (17,39):
            for j,k in enumerate([4,3,2] if b%2==0 else [2,3]):
                s.pluck(q+1.5+j*.5,v[k],.196,1.48,.36,True)
        if b in (3,11,17,27,35,39):
            for i,p in enumerate([2,2.5,3,3.25,3.5,3.75]):
                s.pluck(q+p,v[i],.237+.042*i,1.08,.46,True)
        if b in (4,8,12,16,24,28,32,36,40):
            s.play(q,band.bronze(880,1.18),.274,.37,.27)
        if sprint and b not in (17,39):
            for p in ([1.5,3] if b%2 else [2.5]):
                s.play(q+p,band.bronze(1078,.16,True),.171,.43,.11)


def weather(s):
    # Correlated gusts, independent sheets of spray. Scales here are bars.
    end = 42.5
    stop = int(end*4*SPB)
    t = np.arange(stop)/SR
    bars = t/(4*SEC)
    density = np.interp(bars,[0,1,2,3,4,6,10,13,17.8,18.1,23,26,28,33,38,40,end],
                        [0,.02,.09,.23,.77,.87,.63,.92,1,.44,.29,.43,1.34,.98,1.41,1.12,1.42])
    wind = np.zeros_like(t)
    for pos,w,v in [(3.38,.57,1),(7,.72,.46),(16,1,.61),(26.95,.85,.73),(33,.69,.67),(39.6,1,1)]:
        wind += v*np.exp(-((bars-pos)/w)**2)
    for pan in [-.9,.9]:
        x = air(t,960,7800)*.62+air(t,320,1820)*.79
        x *= density*(1+.14*air(t,.6,6))*.047
        x += wind*(.151*air(t,100,584)+.052*air(t,630,1670))*(1+.12*air(t,1,8))
        s.play(0,x*fade(t,.2,.048),1,pan,0)
    # Thousands of individual splashes on the awning and in the lane.
    for _ in range(4300):
        i = rng.integers(stop-SR//10)
        if rng.random()*1.35>density[i]:
            continue
        a = time(.065)
        f = rng.uniform(650,4100)
        sp = np.sin(TAU*f*(a+.00049*(1-np.exp(-a/.003))))+.78*air(a,900,8000)
        sp *= np.exp(-a/rng.uniform(.002,.009))*fade(a,.00032,.017)
        s.play(i/SPB,sp,.112*rng.uniform(.27,1),rng.uniform(-.96,.96),.09)
    for i,(beat,n) in enumerate([(0,86),(1.5,81),(3,77),(3.5,76),(4,74),
                                 (5.5,81),(7,82),(8.5,81),(10,77),(11.5,74),(12,76)]):
        s.play(beat,drip(n),.78 if i==0 else .525,[-.21,.47,-.56,.13][i%4],.29)
    # Thunder is a slowly arriving, scattered low roar. Leave the attack
    # and the low-mid impact to the player's skin stroke.
    for pos,amp in [(20.58,.191),(21.39,.114),(22.21,.075)]:
        t = time(3.9)
        rumble = air(t,34,118)+.45*air(t,81,280)+.16*air(t,200,610)*np.exp(-t/.41)
        s.play(pos*4,rumble*(1+.29*air(t,1,7))*fade(t,.18,.68)*np.exp(-t/1.38),
               amp,rng.uniform(-.46,.42),.18)
    # Little groups hurry through the stereo field together.
    for bar,direction in [(4.65,1),(11.32,-1),(16.41,1),(28.21,-1),(35.47,1)]:
        for j in range(6):
            base = rng.uniform(180,370)
            at = bar*4+rng.uniform(0,1.6)
            pan = direction*rng.uniform(-.88,.1)
            if j<3:
                for i in range(rng.integers(3,6)):
                    length = rng.uniform(.09,.164)
                    y = band.voice(base*1.17,base*.87,length,[775,1320,2650],True)
                    s.play(at,y,.168,pan,.48)
                    at += (length+.024)/SEC
                    pan += direction*.15
                    base *= .939
            else:
                y = band.voice(base*.84,base*1.57,rng.uniform(.39,.8),[715,1610,2880])
                s.play(at,y,.151,-pan,.46)
    # The band cuts off on 170. Its resonance dies away before this drip.
    s.play(173,drip(86,1.28),.83,.045,.24)
    # Rain travels across the roof slats in bursts. A handful of hard
    # drops answer the regular leak at half-beat and triplet intervals.
    for at,n in [(72.5,81),(75+2/3,74),(78.5,81),(81+1/3,77),(82.5,74),
                 (85.5,79),(89+2/3,76),(91.5,81),(93.5,76),(95.5,85)]:
        s.play(at,drip(n,.64),rng.uniform(.105,.164),rng.uniform(-.68,.68),.29)
    # A flurry of struck metal trays picks up the running rhythm in
    # the return. Choke each one, leaving the last free to vibrate.
    for b in (28,30,32,34,36,38,40):
        for i,p in enumerate([.5,1.5,2.5,3.5]):
            x = band.bronze([1320,1174.66,880,1174.66][i],.23 if i<3 else .42,True)
            s.play(b*4+p,x,[.095,.133,.084,.119][i],.54,.21)


def render():
    global rng
    rng = np.random.default_rng(SEED)
    band.rng = rng
    s = Alley()
    backline(s)
    tune(s)
    weather(s)
    return s.finish()


def main(out):
    out.mkdir(parents=True,exist_ok=True)
    y = render()
    y *= .09/rms(y)
    y *= db(-18-band.loudness(y)[0])
    print('Peak before soft knee',round(20*np.log10(np.max(abs(y))),2),'dBFS')
    y = band.knee(y,.59,.78)
    band.write(out/'shower.wav',y)
    info = dict(bpm=BPM,beatsPerBar=4,bars=BARS,seconds=LENGTH/SR,loop=False)
    for name,obj in [('music',dict(shower=info)),('shower.part',part())]:
        (out/(name+'.json')).write_text(json.dumps(obj,indent=2)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
