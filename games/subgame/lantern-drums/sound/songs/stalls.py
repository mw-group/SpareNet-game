#!/opt/homebrew/bin/python3
"""Lantern Drums / Stalls. Score, synthesis and mix for a single performance."""
import json
from pathlib import Path
import sys
import numpy as np
import band
from band import SR, TAU, air, db, fade, hz, modes, rms, time

SEED = 572181
BPM = 112.5
Q = 23520                  # Exact integer sample period, divisible by 3 and 4.
D = Q / SR
BARS = 35
SIZE = 4 * BARS * Q
assert Q * BPM == SR * 60
rng = np.random.default_rng(SEED)


def part():
    # Each word is a quarter. Uppercase is the skeleton, lowercase the
    # second player level. + and - are the expert's extra skin and rim.
    chop = 'L..- ..r. L.-. r..+'  # scrape into the double cut
    flip = 'R.l. l..+ R... ..l-'
    hook = 'L.-. r... R..+ ..l-'
    catch = 'R... ..l- L.+. r.-.'
    kick = 'L..+ r.-. L..- b...'
    lift = 'R.+- l... L.r. ..r+'
    toss = 'L.+. ..r- R.+. l..-'
    snap = 'L.-+ r... L..- ..r+'
    over = 'R..+ l.-. R.+- ..l.'
    score = [
        None, '.... .... L.-. r..-',
        chop, flip, hook, catch,
        chop, flip, kick, 'R.+. l..- L... ..r-',
        # The easy part steps over to the backbeat, then waits for the new call.
        lift, 'L.+. ..r- r.+. L..-', 'r.+- R... l.-. L..+',
        'l..- r.+. R... l.+-',
        # Leave a hole after each new cry. Play back the cook's figure.
        'L... ..r. L..- ..r+', 'R.+. l.+. R... l..-',
        'R... r..+ L.-. ..l-', 'L..- ..r+ R..+ l.-.',
        'L... ..l. R... ..r.', 'R... l... L... r...',
        'R..- l.+- L... ....', None,
        'R..+ l.-. L..- b...', over, hook, catch,
        snap, over, toss, 'B... ..r- L.r. r.+-',
        'L..+ r.l. R..+ ..l-', 'R.+- l.l. B... ....',
        None, 'L..- r.+. R... ....',
        'B... .... .... ....'
    ]
    assert len(score)==BARS
    notes = []
    for bar, line in enumerate(score):
        if line is None:
            continue
        cells = line.replace(' ', '')
        assert len(cells)==16
        for i, c in enumerate(cells):
            if c!='.':
                hand = {'+':'L', '-':'R'}.get(c,c.upper())
                rank = 3 if c in '+-' else (1 if c.isupper() else 2)
                notes.append(dict(beat=bar*4+i/4,hand=hand,rank=rank))
    # Bowl player's tumbling triplets, answered on the other side.
    for beat,hand in [(74+1/3,'R'),(74+2/3,'L'),(76+2/3,'R'),
                      (77+1/3,'L'),(77+2/3,'R'),(79+1/3,'R'),(79+2/3,'L')]:
        notes.append(dict(beat=beat, hand=hand, rank=3))
    sections = [(0,'Hot oil'),(2,'Two cuts and a flip'),(10,'Up in the air'),
                (14,'The chopping board'),(16,'Twin blades'),(18,'Bowls'),
                (20,'Three orders at once'),(22,'Two cuts, double portions'),
                (30,'Last order'),(34,'Served!')]
    return dict(bpm=BPM, beatsPerBar=4, bars=BARS,
                sections=[dict(bar=b,name=n) for b,n in sections],
                notes=sorted(notes,key=lambda note:note['beat']),
                rolls=[dict(beat=83,beats=4,rank=2),dict(beat=127,beats=4,rank=3)])


def shaped(t, rise, fall):
    return np.minimum(1, .016+t/rise)*np.minimum(1, (t[-1]-t)/fall)**2


def gut(n, length, scoop=0):
    """Stopped double bass. A fat second partial and a rattling fingerboard."""
    t = time(length)
    f = hz(n)*rng.normal(1,.0013)
    p = TAU*f*(t+.0012*(1-np.exp(-t/.018)))
    p += TAU*f*.034*(2**(scoop/12)-1)*(1-np.exp(-t/.034))
    x = 0*t
    point = rng.uniform(.19,.235)
    for k in range(1,15):
        a = np.sin(np.pi*k*point)/k**.97
        body = 1+.85*np.exp(-((f*k-184)/103)**2)
        x += a*body*np.sin(p*k*(1+.00004*k*k)+k*.13)*np.exp(-t*(1.77+.61*k))
    x += .078*air(t,460,2500)*np.exp(-t/.015)
    x += .14*modes(t,185,[1,2.32,5],[1,.6,.38],[.038,.021,.009])
    return np.tanh(1.36*x)*shaped(t,.0018,min(.083,length*.36))


def brass(n, beats, lip=0, open_end=False):
    """Sliding cup mute. Move the spectral peak as the bell is uncovered."""
    t = time(beats*D)
    u = t/(beats*D)
    f = hz(n)*rng.normal(1,.0025)
    cents = -38*np.exp(-t/.016)+lip*100*np.exp(-t/.042)
    cents += 12*np.sin(t*32)*np.minimum(1,t*3)+air(t,4,23)*4
    cents -= (176 if open_end else 31)*u**7
    p = TAU*f*np.cumsum(2**(cents/1200))/SR
    puff = np.minimum(1,t/.022)*(.89+.04*air(t,6,32)-.24*u**3)
    bell = (1-np.exp(-t/.049))*(1-.88*u**(2 if open_end else .8))
    x = 0*t
    for k in range(1,min(28,int(6200/f))):
        form = np.exp(-((k*f-540-840*bell)/430)**2)
        x += (.68+1.4*form)*k**(-.94)*np.sin(k*p+.23*k)*puff**(.14*k)
    x += air(t,440,3900)*(.035+.127*np.exp(-t/.017))
    return x*fade(t,.012,min(.067,.34*t[-1]))


def board(kind):
    # Solid counter, end grain and hollow bamboo chopping block.
    f = [213, 618, 844][kind]*rng.uniform(.978,1.016)
    t = time(.185)
    x = modes(t,f,[1,1.53,2.45,3.72,5.5,7.2],[1,.61,.53,.34,.27,.13],
              [.033,.022,.023,.016,.012,.007],.085,.006)
    x += (.56*air(t,426,3210)+.33*air(t,2000,7900))*np.exp(-t/.0078)
    if kind==0:
        # Damp the counter's low resonances to clear the skin's 180-360 Hz modes.
        x -= .44*np.convolve(x,np.hanning(73)/36,'same')
    return np.tanh(x)*np.minimum(1,.073+t/.00032)*np.minimum(1,(t[-1]-t)/.025)


def steel(kind, ring=.22):
    # Spatula, small thin blade, rolled edge of a steel bowl, porcelain.
    f = [782,1095,555,878][kind]*rng.uniform(.991,1.01)
    t = time(ring)
    ratios = [[1,1.81,2.72,3.16,4.8,5.42,8.7],
              [1,1.43,2.26,2.86,3.55,4.49,6.7],
              [1,1.012,1.76,2.91,4.21,5.6,7.8],
              [1,1.006,1.66,2.78,3.14,4.71,6.25]][kind]
    x = modes(t,f,ratios,[.66,.41,.42,.53,.33,.24,.22],
              ring*np.array([.178,.149,.123,.16,.123,.087,.082]))
    x += .54*air(t,1800,9200)*np.exp(-t/.012)
    x += .32*air(t,370,2100)*np.exp(-t/.008)
    return x*shaped(t,.00032,.02)


def fry(length, scrape=False):
    """A sliding blade chatters. Water hitting oil makes little pops."""
    t = time(length)
    if scrape:
        teeth = np.maximum(0,np.sin(TAU*(57*t+103*t**2))+.5*air(t,30,220))
        x = air(t,1760,7600)*(.47+.32*teeth)+.44*air(t,800,2600)
        for f in [932,1650,3080]:
            x += .21*np.sin(TAU*f*(t+.44*t*t))*teeth
    else:
        x = .31*air(t,2850,10900)+.115*air(t,800,3300)
        for j in range(int(length*195)):
            v = time(rng.uniform(.002,.018))
            a = np.sin(TAU*rng.uniform(1400,7100)*(v+12*v*v))+.65*rng.normal(size=len(v))
            band.combine(x,a*np.exp(-v*7/v[-1]),rng.uniform(0,length),rng.uniform(.17,2.4))
    return x*fade(t,.018 if scrape else .055,.36*length)


def call(who, sound, beats, contour):
    """Three projected street cries. Source and moving vocal tract are independent."""
    t = time(beats*D)
    u = t/t[-1]
    base = [147,267,196][who]
    tract = [.94,1.12,1.01][who]
    vowels = {'a':[785,1270,2660],'i':[347,2180,3030],'o':[515,908,2640],
              'e':[536,1830,2580],'u':[382,1160,2360]}
    pitch = np.interp(u,[0,.17,.57,1],contour)
    f = base*2**(pitch/12)*(1+.009*air(t,5,38)+.009*np.sin(t*37))
    phase = TAU/SR*np.cumsum(f*(1+.023*rng.normal(size=len(t))))
    start, end = [np.array(vowels[k]) for k in sound[-2:]]
    morph = np.clip((u-.38)*2.17,0,1)
    res = tract*(1+.054*np.sin(np.pi*u))
    centers = [res*(v+(w-v)*morph) for v,w in zip(start,end)]
    x = 0*t
    for k in range(1,int(5300/base)):
        a = .21
        for fc,bw,g in zip(centers,[105,133,214],[3.3,2.56,1.67]):
            a = a+g/(1+((k*f-fc)/bw)**2)
        x += a*k**(-.94)*np.sin(k*phase+.11*k)
    hiss = air(t,790,4900)
    x = x*(1+.115*air(t,17,99))+.048*hiss
    if who==0:
        x *= 1+.146*np.sin(phase*.5)
    onset = {'s':.064,'h':.032,'y':.016,'o':.008,'a':.009}[sound[0]]
    x *= np.clip((t-onset*.64)/.019,0,1)
    x += (.39*air(t,4010,9400) if sound[0]=='s' else .18*hiss)*np.exp(-(t/onset)**2)
    return np.tanh(1.32*x)*fade(t,.005,min(t[-1]*.42,.079))*(1-.35*u**3)


class Lane:
    def __init__(self):
        self.mix = np.zeros((SIZE,2))
        self.send = np.zeros(SIZE)
        self.energy = {}

    def play(self, beat, x, level, pan=0, room=.18, group='band'):
        # Level is the RMS during the opening 100 ms. Preserve the natural
        # crest factor of each instrument, including the two contacts of a blade.
        i = round(beat*Q)
        assert abs(i-beat*Q) < .00001 and i+len(x)<=SIZE
        x = x*(level/rms(x[:SR//10]))
        self.mix[i:i+len(x)] += band.stereo(x,pan)
        self.send[i:i+len(x)] += room*x
        self.energy[group] = self.energy.get(group,0)+np.sum(x*x)

    def finish(self):
        self.mix += band.echo(self.send, .84, 220, 5460)[:SIZE]
        self.mix[-SR//4:] *= np.linspace(1,0,SR//4)[:,None]**2
        print('Direct energy by family (dB)',{k:round(float(10*np.log10(v/SIZE)),2)
                                               for k,v in self.energy.items()},flush=True)
        return self.mix


# A Mixolydian. The strings often leave the third to the horn's sliding blue note.
CHORDS = {'A':(33,52,57,61,67), 'D':(38,54,57,60,64), 'G':(31,50,55,59,64),
          'E':(40,52,56,62,66), 'C':(36,52,55,60,64)}
CHANGES = 'AE'+'AADAGDAE'+'CDGE'+'AADDAE'+'DE'+'AADAGDAA'+'CDGE'+'A'
assert len(CHANGES)==BARS


def rhythm(s,b):
    q = 4*b
    root,*voicing = CHORDS[CHANGES[b]]
    solo = 14<=b<20
    peak = 20<=b<=21 or 26<=b<=32
    cutoff = 3 if b==33 else 4
    # Downstrokes on a hollow counter. Answer on two and four with
    # a spatula laid flat, then the palms of the crowd slightly behind it.
    for j in range(cutoff):
        a = (1.07 if peak else 1)*(.86 if solo else 1)
        s.play(q+j,board(0),[.070,.05,.063,.048][j]*a,-.12,.12,'foot')
        if j%2:
            s.play(q+j,steel(0,.169),.031*a,.25,.14,'iron')
            for k in range(2 if solo else (5 if peak else 4)):
                x = band.clap()
                x = np.pad(x,(round(SR*rng.uniform(.0005,.009)),0))
                s.play(q+j,x,(.025 if solo else .03)*rng.uniform(.87,1.1),
                       rng.uniform(-.69,.69),.31,'palms')
        if j+.5<cutoff and (not solo or j%2==0):
            t = time(.121 if j%2 else .185)
            x = air(t,3790,10100)*np.exp(-t/(.03 if j%2 else .051))*fade(t,.005,.032)
            s.play(q+j+.5,x,(.012 if j%2 else .016)*a,.46,.11,'brush')
    # Long-short octave skips, the occasional dead stop, then a pickup
    # from a semitone below the next root. Offbeats never move the pulse.
    fifth = root+7 if root<38 else root-5
    nxt = CHORDS[CHANGES[b+1]][0]
    if solo:
        line = [(0,root,.82,1),(2,fifth,.49,.79),(2.75,root+12,.33,.59)]
    elif b in (1,5,9,13,21,29,31):
        line = [(0,root,.76,1),(1,fifth,.36,.79),(1.5,root+12,.43,.84),
                (2,root,.69,.98),(3.25,nxt-1,.68,.71)]
    elif b in (10,11,12,30,32):
        line = [(0,root,1.17,1),(1.5,root+7,.48,.8),(2,root+12,.49,.85),
                (2.75,fifth,.43,.74),(3.5,nxt-1,.47,.77)]
    else:
        line = [(0,root,.84,1),(.75,root+12,.27,.61),(1.5,fifth,.45,.85),
                (2,root,.67,.97),(2.75,root+12,.41,.78),(3.5,fifth,.39,.73)]
    if b==33:
        line = [(0,root,.42,1),(.75,root,.48,.75),(1.5,fifth,.34,.72),(2,root,.66,1)]
    for pos,n,d,v in line:
        s.play(q+pos,gut(n,d*D,-3 if pos==2.75 else 0),(.107 if solo else .117)*v,
               .01,.075,'bass')
    if solo:
        return
    # Choked offbeat strums. The drum can answer in the open spaces.
    hits = [(.5,1),(2.5,.85)] if b%2==0 else [(.5,.88),(1.75,.73),(3,1)]
    if b in (10,11,12,20,21,30,31,32):
        hits = [(.75,.81),(1.5,.94),(2.75,.87),(3.5,.92)]
    if b==33:
        hits = [(0,1),(.75,.88),(1.5,.79),(2,1)]
    for p,v in hits:
        for k,n in enumerate(voicing[1:] if p>=2 else voicing[:3]):
            x = band.pluck(n,D*(.31+.061*k),'lute')
            x = np.pad(x,(int(k*.0031*SR),0))
            s.play(q+p,x,.026*v,-.38,.19,'chop')
    if b in (0,2,6,10,12,20,22,26,30,32):
        for k,n in enumerate(voicing[:3]):
            s.play(q,band.pluck(n,D*(1.1+.15*k),'silk'),.022,.48,.32,'silk')


# The hook's two stabs and long scoop come back at a different height.
# Tuples are beat within bar, MIDI note, sounding quarters, slide in semitones.
A = [(0,64,.32,0),(.75,64,.36,0),(1.5,67,.81,-2),(2.75,64,.32,0),(3,61,.46,-1)]
B = [(.5,57,.46,0),(1.25,59,.22,0),(1.5,61,.74,-1)]
C = [(0,66,.32,0),(.75,66,.33,0),(1.5,69,.88,-2),(2.75,66,.25,0),(3,64,.49,0)]
BRIDGE = [
    [(0,67,1.12,-2),(1.5,64,.43,0),(2,60,.6,0),(3.5,64,.41,0)],
    [(0,66,.6,0),(.75,69,.38,0),(1.5,72,.64,-1),(2.5,69,.65,0)],
    [(0,71,1.15,-2),(1.5,67,.41,0),(2,64,.64,0),(3,62,.47,0)],
    [(.5,59,.38,0),(1,62,.29,0),(1.75,64,.75,-2)]]
HOOK = [A,B,C,[(.5,64,.35,0),(1,61,.39,-1),(1.75,57,.84,0)],
        [(p,n-2,d,l) for p,n,d,l in A],
        [(.5,57,.44,0),(1.25,60,.23,0),(1.5,62,.77,0),(3,66,.39,0)],
        A,[(0,59,.43,0),(.75,62,.38,0),(1.5,64,.76,0)]]


def tune(s):
    lines = {0:A[:3],1:HOOK[-1][:2],20:C[:3],21:HOOK[-1],
             33:[(0,64,.34,0),(.75,62,.35,0),(1.5,59,.33,0),(2,56,.61,0)]}
    for i,line in enumerate(HOOK):
        lines[2+i] = lines[22+i] = line
    lines[29] = [(.5,69,.43,0),(1,67,.38,0),(1.75,64,.9,0),(3,61,.49,0)]
    for i,line in enumerate(BRIDGE):
        lines[10+i] = line
        if i<3:
            lines[30+i] = line
    for b,line in sorted(lines.items()):
        # Pass the lead from muted brass to bachi, then have them meet.
        lift = 10<=b<14 or 30<=b<33
        for p,n,d,slide in line:
            v = (.82 if d<.4 else 1)*rng.uniform(.96,1.05)
            if lift:
                s.play(4*b+p,band.pipe(n,d*D+.01,None,
                       2 if d>1 else 0),.063*v,-.07,.31,'flute')
            if b<=1 or b%2==0 or b>=20 or lift:
                amp = .033 if lift else (.067 if b<22 else .058)
                s.play(4*b+p,brass(n-12 if lift else n,d,slide,d>.67 and p>=1.5),
                       amp*v,.24,.245,'brass')
            if not lift:
                s.play(4*b+p,band.pluck(n,D*min(d+.16,.91),'lute'),
                       (.039 if b%2==0 else .059)*v,-.26,.22,'lute')
            if b>=22 and not lift and (d>.45 or p==0):
                s.play(4*b+p,band.pluck(n+12,.46,'silk'),.032*v,.48,.34,'silk')
    # A little family resemblance: the first evening's leap and turn,
    # now an answer in A, tucked into the empty end of the lead's phrase.
    for b in (3,23):
        for p,n,d in [(2.5,64,.43),(3,69,.25),(3.25,66,.25),(3.5,64,.49)]:
            s.play(4*b+p,band.pipe(n+12,D*d),.036,-.36,.41,'flute')
    for b in (5,9,13,21,25,29,32):
        for j,n in enumerate({'E':[59,62,64,68],'G':[62,64,67,71],
                              'A':[57,61,64,69]}[CHANGES[b]]):
            s.play(4*b+2.75+.25*j,band.pluck(n,.38,'silk'),.03,.43,.32,'silk')


def cooks(s):
    pans = [-.54,.52,.05]
    def yell(q,who,word,d,pitches,v=1):
        s.play(q,call(who,word,d,pitches),.063*v,pans[who]*.71,.37,'cries')

    def show(q,who,v):
        if who==0:
            yell(q,0,'hoo',.51,[-2,4,3,-5],v)
            yell(q+1.5,0,'hoa',.67,[1,7,6,0],v)
            pattern = [(0,1),(.75,.73),(1.5,1),(2.5,.8),(2.75,.56),(3.5,.68)]
            for p,a in pattern:
                s.play(q+p,board(1 if p%1==0 else 2),.078*a*v,pans[0],.23,'block')
        elif who==1:
            yell(q+.5,1,'yaa',.45,[-2,4,5,2],v)
            yell(q+2,1,'hai',.69,[2,6,3,-4],v)
            for j,p in enumerate([0,.25,.75,1.5,1.75,2,3,3.25]):
                s.play(q+p,steel(j%2,.28 if j%2 else .17),
                       (.048 if j%2 else .037)*v,pans[1],.19,'knives')
            s.play(q+2.5,fry(.2,True),.032*v,.6,.21,'knives')
        else:
            yell(q,2,'saa',.81,[-4,2,4,2],v)
            yell(q+1+2/3,2,'hei',.66,[2,7,5,-2],v)
            for j,k in enumerate([0,2,3,4,5,8,10]):
                s.play(q+k/3,steel(2,.44 if j%2 else .23),
                       (.051 if j%2 else .043)*v,-.18,.22,'bowl')
    for i in range(3):
        q = 56+i*8
        show(q,i,1)
        # One last interjection, then leave the reply to the drum.
        yell(q+4.5,i,['haa','yoa','hoo'][i],.56,[0,5,2,-4],.87)
        s.play(q+7.5,fry(.217,True),.024,pans[i],.17,'knives')
    for i in range(3):
        show(80,i,.69)
    for q in (6.5,38.5,86.5,118.5,133.5):
        for i in range(3):
            yell(q,i,'hai',.58,[0,5,4,-3],.59)
    for b in [0,3,7,11,13,17,19,21,23,27,31]:
        q = b*4
        for k in range(2):
            s.play(q+2 if b!=0 else .5,fry(.93 if b!=0 else 1.43),
                   .011 if b!=0 else .017,[-.74,.74][k],.13,'oil')
        if b<14 or b>=21:
            s.play(q+3.5,fry(.214,True),.021,-.57,.16,'knives')
    for b in [0,1,4,6,8,12,22,24,26,28,30,32]:
        for j,p in enumerate([1.5,1.75,3.5] if b%4==0 else [.75,2.75]):
            s.play(b*4+p,steel(j%2),.024 if j!=1 else .017,.58,.2,'knives')
    for b in (1,12,25):
        x = band.crowd(1.28,True)
        for k in range(2):
            s.play(b*4,x[:,k]*fade(time(1.28),.025,.21),.006,[-.76,.76][k],.14,'street')


def lift_off(s):
    # Pressure rising under the lid, pulled away just short of the next one.
    for q,length,pan in [(7,1,-.52),(54.5,1.5,.46),(86,2,-.48),(130.5,1.5,.41)]:
        t = time(D*length)
        u = t/t[-1]
        airjet = .65*air(t,1480,5350)+.35*air(t,580,2240)
        airjet *= 1+.08*air(t,9,37)
        airjet += .12*np.sin(TAU*(798*t+163*t**2)+.27*air(t,4,51))
        # Set the steam's level at its crest rather than its quiet entrance.
        env = np.sin(np.pi*u**2)**1.25
        s.play(q,airjet*env,.024*rms((airjet*env)[:SR//10])/rms(airjet),pan,.26,'steam')

    # The lower horn slips in on the reprise. Its short harmonies lengthen
    # into the last order, then break off to expose the plate.
    for b,line in [(22,[(1.5,61,.72),(3,57,.4)]),
                   (24,[(1.5,62,.72),(3,60,.4)]),
                   (26,[(0,59,.34),(.75,59,.32),(1.5,59,.77)]),
                   (28,[(0,57,.36),(.75,57,.29),(1.5,61,.77),(3,57,.42)]),
                   (29,[(.5,61,.45),(1,61,.37),(1.75,57,.87),(3,52,.52)]),
                   (33,[(0,56,.34),(.75,56,.32),(1.5,52,.31),(2,50,.61)])]:
        for p,n,d in line:
            s.play(4*b+p,brass(n,d,-1 if d>.5 else 0),.033,-.38,.27,'brass')


def serve(s):
    # Leave the last quarter before the downbeat bare. Plate, wood, two
    # diminishing bounces and the open strings ringing above the counter.
    q = 136
    s.play(q,board(0),.134,0,.28,'foot')
    s.play(q,gut(33,1.32),.148,0,.12,'bass')
    s.play(q,steel(3,1.7),.078,.12,.44,'plate')
    s.play(q,steel(2,.48),.052,-.27,.31,'plate')
    for delay,vol in [(.031,.035),(.067,.014)]:
        y = np.pad(steel(3,.27),(round(delay*SR),0))
        s.play(q,y,vol,.22,.28,'plate')
    for j,n in enumerate([52,57,61,64,69,76]):
        s.play(q,band.pluck(n,1.87,'silk'),.037,(-1)**j*.45,.33,'silk')


def main(out):
    global rng
    rng = band.rng = np.random.default_rng(SEED)
    out.mkdir(parents=True,exist_ok=True)
    s = Lane()
    for b in range(34):
        rhythm(s,b)
    tune(s)
    cooks(s)
    serve(s)
    lift_off(s)
    y = s.finish()
    y *= db(-18-band.loudness(y)[0])
    print('Peak before mastering', round(float(20*np.log10(abs(y).max())),2))
    band.write(out/'stalls.wav',band.knee(y))
    info = dict(bpm=BPM,beatsPerBar=4,bars=BARS,seconds=SIZE/SR,loop=False)
    for name,obj in [('music',{'stalls':info}),('stalls.part',part())]:
        (out/(name+'.json')).write_text(json.dumps(obj,indent=2)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
