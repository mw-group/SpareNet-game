#!/opt/homebrew/bin/python3
"""Skyfire • Lantern Drums. Run beside the original band's band.py."""
from pathlib import Path
import json
import sys
import numpy as np
import band
from band import (SR, TAU, air, time, modes, rms, fade, hz, db, stereo, combine,
                  pipe, wood, bronze, shime, clap, voice, pluck)

BPM, BARS, SEED = 168, 60, 561304
STEP = SR*60//BPM
assert STEP*BPM == SR*60
Q = STEP/SR
LENGTH = BARS*4*STEP
INFO = dict(bpm=BPM, beatsPerBar=4, bars=BARS, seconds=LENGTH/SR, loop=False)
SECTIONS = [(0,'Touch the fuse'), (4,'Looking up'), (8,'The sky opens'),
            (16,'Boats racing'), (24,'Reflections'), (32,'Gold willow'),
            (38,'One more!'), (40,'Firstlight'), (48,'Skyfire'), (56,'Across the river')]


def part():
    # Four groups per bar, one per quarter. Each group divides it into two
    # or three. Capitals are the children's line, small letters the middle
    # line, and + - * the extra left, right and unison notes respectively.
    lift = 'L- .l .- r.'       # spaced, then a push into the next bar
    spark = 'L. r. r+ .-'
    flash = 'L. r+ .+ r-'
    clapback = 'R. l. L- +-.'
    arch = 'L+ r. R+ .-'
    run = 'R+ l. r. +-+'
    answer = 'L. .- R. l-'
    bow = 'R. l- .+ r.'
    bars = [
        None, None, lift, 'L. r. R+ .-',
        lift, 'R. l- L. ..', None, 'L. .. R. ..',
        # First flower. Down, answer on the rim, lean into the syncopation.
        arch, flash, arch, 'L. l. R. -+-',
        lift, spark, 'R. l- L- r.', 'L. b. +-+ ..',
        # The two boats. The rim starts the second exchange.
        bow, clapback, 'L+ r. .- l.', run,
        'R. l- L+ .-', 'L. b. R. -+-', answer, 'R+ r. L. -+-',
        # A displaced return, then leave a whole beat for the fall.
        arch, flash, lift, clapback,
        'L. b+ l. r-', 'R+ l. r. -+-', 'L+ r. R+ l.', 'L. .- R. ..',
        # Listen to the koto through the falling sparks.
        'L. .. r. ..', 'L. .. .+ r.', 'R. .+ l. ..', 'L. .. r. .-',
        'L. .. R. .+', 'L. r. .+ r.', 'R. l. L. ..', None,
        # Firstlight. The extra strokes answer the old flute melody.
        'B. r. l- .+', answer, 'L- r. .+ r.', 'R. l. L- +-.',
        'B. r. .- l+', spark, 'R. l- L- r.', 'L. r. b. +-',
        # Glorious return, now with the full double stops.
        'B. l. R+ .-', flash, 'L- .l .+ b.', clapback,
        'B. r+ l. r-', 'R+ l. L. ..', None, 'B. .. r. -+-',
        'L. r. r+ .-', 'L. b. R. ..', 'B. .. .. ..', None
    ]
    assert len(bars)==BARS
    notes = []
    for b, line in enumerate(bars):
        if not line:
            continue
        assert len(line.split())==4
        for j, group in enumerate(line.split()):
            assert len(group) in [2,3]
            for i, key in enumerate(group):
                if key != '.':
                    hand = {'+':'L','-':'R','*':'B'}.get(key,key.upper())
                    rank = 3 if key in '+-*' else 1 if key.isupper() else 2
                    notes.append(dict(beat=4*b+j+i/len(group), hand=hand, rank=rank))
    rolls = [dict(beat=4*b-1, beats=4, rank=r) for b,r in [(6,2),(39,3),(54,2)]]
    return dict(bpm=BPM, beatsPerBar=4, bars=BARS, notes=notes, rolls=rolls,
                sections=[dict(bar=b,name=n) for b,n in SECTIONS])


# Roots, alternate bass, then open strings from bottom to top.
CHORD = dict(band.CHORDS, C=(49,45,57,61,64,69,76), H=(42,49,54,57,61,66,69),
             X=(42,49,54,58,61,64,70))
CHANGES = ('BGDABGAA' 'DCBGFGEA' 'BGDABGEX' 'GAHBGESD' 'GFEBGSEA'
           'DGBSFGAD' 'DCBGFGAB' 'GAD')
KEYS = dict(b=59, D=62, C=61, E=64, F=66, G=67, A=69, B=71, c=73,
            d=74, e=76, f=78, g=79, a=81, h=83, X=70)

# The long-short call, leaping back up a fifth in the reply. The ties
# across beat three keep the dancers pulling against the straight bass.
CALL = ['f--ed-A-', 'e-A-e-f-', 'd--BA-FB', '---.BAde']
OPEN = ['B-B-..FB', 'd--B..AB', 'd-e-f--d', 'e-..A-..',
        'B-d-f--e', 'd-B-GBd-', 'e----...', '........']
BLOOM = CALL + ['f--ed-A-', 'g-f-edB-', 'G-ABe-dB', 'A---..FA']
RACE = ['....FBdB', 'G--.B-d-', '....Adfe', 'e-C-..FA',
        'B-FB-d-f', 'g--fedB-', 'G-B-e-dB', 'X---....']
MIRROR = ['g--fe-B-', 'a-e-a-g-', 'f--ec-Ac', 'd---BAF-',
          'G-Bd-e-g', 'f-e-d-B-', 'A-d-e-dB', 'd----...']
WILLOW = ['........','....f-ed','A--B....','..Fd-B--','........','....A-B-',
          'G-ABd-e-', 'e---..FA']
CROWN = CALL[:3] + ['---.BAde','f--ed-ef','g-B-g-fe','e-dea--g','f---..de',
                    'g-f-edB-', 'A-cea-..', 'd-------']
THEME = OPEN+BLOOM+RACE+MIRROR+WILLOW+band.INVITE+CROWN
assert len(THEME)==len(CHANGES)==59 and all(len(s)==8 for s in THEME)
assert THEME[40:48]==band.INVITE


def horn(n, seconds, prev, muted):
    """Small brass choir. A lip scoop and changing bell spectrum with pressure."""
    t = time(seconds)
    u = t/seconds
    breath = air(t,2,24)
    rise = .024 if prev is not None else .046
    env = fade(t,rise,min(.104, seconds*.24))
    strength = (.83+.17*np.sin(np.pi*(u+.14))+.022*breath)*env
    cents = rng.normal(0,4) + 2*breath + 9*np.sin(TAU*5.35*t)*np.minimum(1,t*2)
    cents += (-49 if prev is None else 68*(prev-n))*np.exp(-t/(rise*.47))
    phase = np.cumsum(TAU*hz(n)/SR * 2**(cents/1200))
    y = t*0
    for k in range(1, min(20,int(7100/hz(n)))):
        bell = .57+1.2*np.exp(-((k*hz(n)-860)/540)**2)
        rolloff = .92 if muted else .73
        y += (bell/k**rolloff * np.sin(k*phase+.53*k+.07*k*k)
              * strength**(1+k*(.34 if muted else .19)))
    y += .044*air(t,460,2600)*env*(1+np.exp(-t/.07))
    return y


def reed(n, seconds):
    """Slowly breathed free reeds, in close fifths above the strings."""
    t = time(seconds)
    airspeed = air(t,2,9)
    phase = TAU*hz(n)/SR*np.cumsum(1+rng.normal(0,.002)+.0015*airspeed)
    return (np.sin(phase)+.34*np.sin(2*phase+.33)+.25*np.sin(3*phase)
            +.087*np.sin(5*phase)+.058*air(t,800,3550)) * (
        1+.036*airspeed)*fade(t,.21,.23)*(.78+.22*np.sin(np.pi*t/seconds))


def cymbal(sec, closed=False):
    # Two small, thin brass plates. Bands of hiss ring on after contact.
    t = time(sec)
    y = air(t,3600,11800)*np.exp(-t*8/sec)
    y += .55*air(t,1250,6200)*np.exp(-t*6/sec)
    for f in [1720,2140,3600,4930,6250]:
        y += .15*modes(t,f,[1,1.009,1.41],[1,.68,.42],np.array([.27,.19,.12])*sec,
                       scatter=.023)
    return y*fade(t,.001 if closed else .004,.025)


def bouquet(s, beat, scale, gold=False):
    """A paper shell breaking across the river, points of fire drifting apart."""
    sec = 6.5 if gold else 1.95
    t = time(sec)
    for side in [-1,1]:
        flash = air(t,450,6750)*np.exp(-t/.043)+.76*air(t,160,1290)*np.exp(-t/.17)
        bloom = air(t,56,245)*np.exp(-t/.45)
        y = .56*flash + .35*bloom*(1-np.exp(-t/.038))
        y += .064*air(t,2400,8800)*np.exp(-t/(sec*.33))*np.minimum(1,t/.14)
        s.hit(beat,y*fade(t,.001,.25),scale,side*.69,.57)
    for _ in range(232 if gold else 86):
        u = rng.power(1.08 if gold else .75)
        t = time(rng.uniform(.022,.146))
        freq = rng.uniform(2900,7200)*(1-.38*u)
        crack = air(t,freq*.72,freq*1.6)
        crack += .64*np.sin(TAU*freq*(t-1.26*t*t))
        y = crack*fade(t,.001,.012)*np.exp(-7*t/t[-1])
        drift = rng.uniform(.059,.217)*(1-.64*u)
        if gold:
            # A long, descending spray. Narrow beating partials survive
            # after each grain of noise, like the wires of a small bell.
            p = TAU*freq*(.71*t-.18*t*t)
            y += (.38*np.sin(p)+.28*np.sin(p*1.006))*fade(t,.003,.017)*np.exp(-t/.039)
            # Leave a clear window for the soft wood pulse.
            phase = (.065+u*sec)/Q
            drift *= (1.12+.61*u)*(1-.58*np.exp(-((phase-round(phase))/.175)**2))
        s.hit(beat+(.065+u*sec)/Q,y,scale*drift,rng.uniform(-1,1)*np.sqrt(u),.42)


def rocket(s, start, beats, level):
    t = time(beats*Q)
    u = t/t[-1]
    p = np.cumsum(TAU/SR*(474+1174*u**1.65+9*air(t,2,19)))
    hiss = air(t,920,5750)*(.66+.18*np.sin(p))+.46*air(t,185,1460)
    y = hiss + .39*np.sin(p)+.12*np.sin(2*p)
    s.hit(start,y*fade(t,.043,.18)*(.62+.38*u),level,-.32,.43)


def shout(s, beat, power, long=False):
    # A consonant at the front of the group's rising vowel.
    for j in range(7):
        f = rng.uniform(167,313)
        d = rng.uniform(.31,.43) if long else rng.uniform(.165,.24)
        v = voice(f, f*(1.21 if long else .93),d,[805,1430,2690])
        t = time(d)
        v += air(t,670,4410)*.22*np.exp(-t/.032)*fade(t,.002,.02)
        s.hit(beat+rng.uniform(0,.05),v,power*rng.uniform(.68,1.1),rng.uniform(-.85,.85),.47)


def cheer(s):
    # Three rows of voices at different distances, applause spreading out.
    for i in range(36):
        f = rng.uniform(166,399)
        start = rng.uniform(.033,.64)
        d = rng.uniform(.59,1.56)
        y = voice(f*.89,f*rng.uniform(1.13,1.59),d,
                  [rng.uniform(450,820),rng.uniform(1020,1700),2700])
        s.hit(232+start/Q,y,.102,rng.uniform(-.94,.94),.55)
    for side in [-1,1]:
        t = time(2.49)
        y = (.75*air(t,400,1280)+.56*air(t,1020,4990))
        s.hit(232,y*fade(t,.32,1.49),.063,side*.65,.48)
    for _ in range(22):
        pan = rng.uniform(-1,1)
        for d in np.arange(rng.uniform(.14,.54),2.38,rng.uniform(.166,.312)):
            s.hit(232+(d+rng.uniform(-.033,.033))/Q,clap(),
                  .135*min(1,(2.38-d)*1.23),pan,.37)


class River:
    def __init__(self):
        self.audio = np.zeros((LENGTH,2))
        self.send = np.zeros(LENGTH)

    def hit(self, beat, y, level, pan=0, wet=.21):
        i = round(beat*STEP)
        n = min(len(y),LENGTH-i)
        if n<=0:
            return
        z = y[:n]*level
        self.audio[i:i+n] += stereo(z,pan)
        self.send[i:i+n] += z*wet*.59

    def pick(self, beat, n, beats, level, kind='silk', pan=-.43):
        self.hit(beat,pluck(n,Q*beats,kind),level,pan,
                 dict(bass=.11,lute=.25,silk=.43)[kind])

    def line(self, bar, music, instrument, level, pan, transpose=0, far=False):
        text = ''.join(music)
        i = 0
        prev = None
        while i<len(text):
            j = i+1
            while j<len(text) and text[j]=='-':
                j += 1
            if text[i]=='.':
                prev = None
            else:
                n = KEYS[text[i]]+transpose
                stop = j==len(text) or text[j]=='.'
                sec = (j-i)*Q/2
                amp = level*rng.uniform(.95,1.045)*(.88 if i%2 else 1)
                sec = sec*.94 if stop else sec+.033
                if instrument=='flute':
                    turn = -2 if j-i>=3 and i%16==0 and n in [66,71,76,78,81] else 0
                    y = pipe(n,sec,prev,turn,far)
                    amp *= .82 if n>=78 else .93 if n>=74 else 1
                else:
                    y = horn(n,sec,prev,far)
                self.hit(bar*4+i*.5,y,amp,pan,.59 if far else .29)
                prev = n
            i = j

    def finish(self):
        # Reflections from both river banks. Keep the pulse in front of the wash.
        self.audio += band.echo(self.send,1.32,205,4850)[:LENGTH]
        for delay, level, pan in [(.134,.22,-.69),(.256,.16,.73)]:
            combine(self.audio, stereo(self.send,pan),delay,level)
        self.audio[-SR//2:] *= np.linspace(1,0,SR//2)[:,None]**2
        return self.audio


def dance(s):
    for b, chord in enumerate(CHANGES):
        q = 4*b
        root, fifth, *top = CHORD[chord]
        soft = 32<=b<38
        boat = 16<=b<24
        full = b>=40
        last = b==58
        runup = b in [6,39,54]
        for k in range(1 if last else 4):
            pos = q+k
            exposed = soft or b==7 or pos==231
            if exposed:
                # Count the hanging beat too, with just the back of a stick.
                strength = [.67,.54,.63,.57][k]
                if b==7:
                    strength = [.65,.56,.53,.48][k]
                s.hit(pos,wood(825 if k%2 else 694,.128,.82),strength,-.13,.19)
                continue
            power = (1.29 if b<2 else 1.07 if full else 1)
            if runup or b==38:
                power *= .75+.15*k
            s.hit(pos,shime(k%2),power*[1.23,.83,1.01,.85][k],-.21,.16)
            s.hit(pos,wood(1070,.093,.63),power*(.405 if k%2==0 else .35),.38,.16)
            if k%2 or last:
                for j in range(5 if full or b<2 else 3):
                    s.hit(pos+j*.0042,clap(),.258,rng.uniform(-.81,.81),.26)
            if last or pos in [62,126,230] or runup:
                continue
            # Chappa close on the upbeats. Pull them out under the plucked solo.
            if not boat or k%2:
                s.hit(pos+.5,cymbal(.156,True),.105 if k%2 else .078,.56,.17)
            if (k==2 and b%2==0) or (full and k==0):
                s.hit(pos+.5,bronze(971,.177,True),.149,.42,.23)
        if last:
            break
        if soft or b==7:
            if soft:
                s.pick(q,root,3.73,.51,'silk',-.09)
                for i,n in enumerate(top[:3]):
                    s.hit(q,reed(n,4.29*Q),.051,[-.58,.28,.64][i],.46)
            continue
        # The bass is plucked, leaving the large skin and its transient free.
        # Approaches and octave kicks change at the ends of phrases.
        gain = 1.38 if full or b<2 else 1.26
        s.pick(q,root,1.64,gain,'bass',0)
        s.pick(q+2,fifth if chord not in 'CF' else root,1.22,gain*.83,'bass',0)
        if b not in (6,15,31,39,54,57):
            if boat or full or b%2==0:
                s.pick(q+1.5,root+12,.46,.68,'bass',.03)
            # Walk into inversions by step. Save the raised leading note
            # (A sharp) for the approach from F sharp seven.
            approach = dict(D=45,C=50,B=46 if chord=='X' else 45,G=45,
                            F=43,H=45,A=43,E=50,S=47,X=40)
            s.pick(q+3.5,approach[CHANGES[b+1]],.51,.607,'bass',0)
        # The right-side shamisen plays short cross accents. The other
        # answers the flute with ringing notes on the left.
        if boat:
            pat = ([0,1,1.5,2.5,3] if b%2==0 else [0,.5,1.5,2])
        elif runup:
            pat = [0,1,2]
        elif b in [15,31,57]:
            pat = [0,1.5,2]
        else:
            pat = [[0,1.5,3],[0,.5,2,2.5],[0,1.5,2.5,3],[0,1,1.5,2.5,3.5]][b%4]
        for j,p in enumerate(pat):
            k = [0,2,1,3,2][j]
            comp = .71 if boat else .85 if full else 1
            s.pick(q+p,top[k],.74,comp*(.56 if p%1==0 else .456),'lute',.43)
            if p in (0,1.5,3):
                s.pick(q+p+.018,top[k+1],.65,.33*comp,'lute',.32)
        if not boat or b%2==0:
            for j,n in enumerate(top[:3]):
                s.pick(q+.028*j,n,2.61,.281)
        if b in (8,12,24,28,40,44,48,50,52,55,56) or b==0:
            s.hit(q,cymbal(1.21),.222,.57,.32)
            s.hit(q,bronze(hz(86),1.48),.178,-.48,.43)
        if b in (15,19,23,27,43,47,51,55):
            for j in range(3):
                s.hit(q+3+j/3,shime(False),.193+j*.052,-.36,.19)
        if full and b!=57:
            for i in range(3):
                s.pick(q+1.5+i*.5,top[[1,3,2][i]],1.36,.213 if b<48 else .27)
    # Final unison. Two full bars of river reflections and audience.
    s.pick(232,50,5,1.58,'bass',0)
    s.hit(232,bronze(hz(86),2.43),.29,.39,.52)
    s.hit(232,cymbal(2.03),.248,-.51,.43)
    for j,n in enumerate([50,57,62,66,69,74,78,81]):
        s.pick(232+.009*j,n,5.72,.48,'silk',(-1)**j*.49)


def tunes(s):
    # Hand the lead back and forth, only doubling it at the peaks.
    s.line(0,OPEN,'horn',.423,-.18)
    s.line(2,OPEN[2:],'flute',.309,.26)
    s.line(8,BLOOM,'flute',.51,.12)
    s.line(8,BLOOM[:3],'horn',.31,-.35,-12)
    s.line(12,['A--Fd-F-','B-A-GBG-','E-GBG-EB','E---....'],'horn',.26,-.34)
    s.line(16,RACE,'flute',.463,.21)
    s.line(24,MIRROR,'horn',.395,-.22,-12)
    s.line(24,MIRROR,'flute',.481,.19)
    s.line(32,WILLOW[:6],'flute',.168,.37,0,True)
    s.line(38,WILLOW[6:],'horn',.35,-.25)
    s.line(39,['......FA']+band.INVITE,'flute',.604,.13)
    s.line(40,band.INVITE,'horn',.313,-.37,-12)
    s.line(48,CROWN,'flute',.572,.14)
    s.line(48,CROWN,'horn',.35,-.32,-12)
    # Long answering lines for the second desk.
    for b, text in [(0,'F---..DF D-----.. A---F-A- A-..E-..'),
                    (10,'....F-AB B---..GF'), (14,'....G-B- c---....'),
                    (20,'F---B-A- B---..G- E---G--- F---....'),
                    (26,'A---A-.. B---..F- G---..B- B---G--- E---E-G- F---....'),
                    (40,'F---D-F- G---B-.. F---D-B- A---G-..'),
                    (44,'A---F-A- G---B-d- c-B-A-GE F---..FA'),
                    (48,'A---F-A- A---c-A- B---F-D- G---..GB'),
                    (52,'A---A-d- B---G--- A---c-e- d---..BA B-A-GBG- E-A-c-.. F-------')]:
        s.line(b,text.split(),'horn',.221 if b>=40 else .179,.48,0,True)
    # Koto calls over the river. Short plectrum doubles in the boat race.
    for bar, line in [(1,'....GBd-'),(3,'....eABd'),(9,'..ecA---'),(11,'dBA-G-..'),
                      (15,'..Ac-e--'),(16,'B-FBd-..'),(17,'....dBGB'),
                      (18,'A-FAd-..'),(19,'....ecAe'),(20,'..B-d-B-'),
                      (21,'....d-BG'),(22,'E-GBe-..'),(23,'F-Xce-cX'),
                      (27,'..d-B-FA'),(31,'....d-ef'),(32,'a--g---e'),
                      (33,'f--d-A--'),(34,'B--G-E--'),(35,'F--D-b--'),
                      (36,'D-G-B--d'),(37,'e---d-BA'),(41,'....BGAB'),
                      (43,'....A-de'),(47,'..d-F-Ad'),(51,'dBGB..de')]:
        for i,key in enumerate(line):
            if key in '.-':
                continue
            n = KEYS[key]
            p = bar*4+i*.5
            if 16<=bar<=23:
                s.pick(p,n-12,.96,.72,'lute',-.35)
                s.pick(p,n,1.55,.49,'silk',-.54)
            else:
                s.pick(p,n,3.53 if 32<=bar<38 else 1.76,
                       .351 if 32<=bar<38 else .421,'silk',-.49)
    # Sweep up into the next phrase in triplets.
    for end in (24,40,48,56):
        for i,n in enumerate(([54,58,61,64,66,70] if end==24 else [57,62,64,69,74,76])):
            s.pick(4*end-2+i/3,n,1.5,.26+.037*i,'silk',-.6+.17*i)


def render():
    global rng
    rng = band.rng = np.random.default_rng(SEED)
    s = River()
    dance(s)
    tunes(s)
    for b in (1,3,11,15,19,23,38,43,47,51,55,57):
        shout(s,4*b+(1 if b==57 else 3),.204 if b<38 else .238,b in (15,23,47))
    rocket(s,22,8.38,.21)
    rocket(s,122,5.84,.145)
    for b,power in [(8,.58),(24,.36),(32,.29),(40,.4),(48,.48),(52,.34),(56,.42),(58,.56)]:
        bouquet(s,4*b,power,b==32)
    cheer(s)
    y = s.finish()
    # Catch the breath before the burst. The last wood tap is left exposed.
    y[30*STEP:32*STEP] *= np.interp(np.arange(2*STEP)/STEP,
                                    [0,.78,1.12,1.36,1.99,2],
                                    [1,.68,.69,.018,.018,1])[:,None]
    return y


def main(out):
    out.mkdir(exist_ok=True,parents=True)
    y = render()
    y *= .09/rms(y)
    y *= db(-18-band.loudness(y)[0])
    print('Pre-master peak %.2f dB, %.4f%% in knee' %
          (20*np.log10(abs(y).max()), 100*np.mean(abs(y)>.56)))
    band.write(out/'skyfire.wav',band.knee(y))
    for name,data in [('skyfire.part',part()), ('music',dict(skyfire=INFO))]:
        (out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
