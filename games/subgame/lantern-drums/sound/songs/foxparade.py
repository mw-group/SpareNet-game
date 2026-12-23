#!/opt/homebrew/bin/python3
"""Fox Parade, for Lantern Drums. Run from the folder containing band.py."""
import sys
sys.dont_write_bytecode = True
import json
from pathlib import Path
import numpy as np
import band
from band import SR, TAU, time, air, fade, hz, combine, stereo, modes, rms, db

SEED = 1205731
BPM, BARS, Q = 105, 33, 25200
assert Q*BPM == 60*SR and Q % 12 == 0
SEC = Q/SR
FRAMES = 4*BARS*Q
INFO = dict(bpm=BPM, beatsPerBar=4, bars=BARS)
SECTIONS = [(0,'From the cedar gate'), (2,'Nine tails'), (10,'Across the bridge'),
            (14,'Every head turns'), (18,'The bridge answers'), (22,'Masks of gold'),
            (30,'Between the trees'), (32,'One last step')]

# Four columns per beat. Upper case is the skeleton, lower case the second
# player level. + and - are extra skin and rim notes for the full part.
def part():
    fox   = 'L..- r.l. L.-. ..r+'
    ear   = 'R.+. l.r- L..+ r.-+'
    heel  = 'L.-+ ..r. R.l. l..-'
    tail  = 'L.-. r.+. R..+ l.r-'
    arch  = 'L.+. r..+ R.l. ..l-'
    skip  = 'R..+ ..l- L.-+ r.l-'
    turn  = 'L..- r... R... ....'
    gold  = 'B..- r.l. L.-. l.r+'
    bars = [
        None, '.... .... L.+. r..-',
        fox, ear, fox, 'R.+. l.r. L..- r.+-',
        heel, tail, 'L.-. r.l- R... ....', None,
        arch, skip, arch, 'R..+ l.-. L.r. l.+-',
        turn, 'L... .... R..- ..l.',
        'L... ..r. L... ..-.', 'R.+. ..l- L..+ r.+-',
        arch, skip, 'L.-+ r.l- R... ....', None,
        gold, ear, 'L.-+ r.l. L.-. ..r+', 'R.+. l.r. B..- r.+-',
        'L.-+ ..r+ R.l. r.+-', 'L.-. r.+. R.l. -+r-',
        gold, ear, 'L..- r... R.+. ..l.',
        'R... ..r. L... ....', 'B... .... .... ....']
    assert len(bars)==BARS
    notes = []
    for b,bar in enumerate(bars):
        if not bar:
            continue
        seq = bar.replace(' ','')
        assert len(seq)==16
        for i,c in enumerate(seq):
            if c != '.':
                hand = {'+':'L','-':'R'}.get(c,c.upper())
                rank = 3 if c in '+-' else 1 if c.isupper() else 2
                notes.append(dict(beat=b*4+i/4, hand=hand, rank=rank))
    return dict(**INFO, sections=[dict(bar=i,name=n) for i,n in SECTIONS],
                notes=notes, rolls=[dict(beat=35,beats=4,rank=2),
                                    dict(beat=83,beats=4,rank=3)])


# T is B flat, X is E flat. A "d" is the D above middle C by a ninth.
PITCH = dict(C=60,D=62,X=63,E=64,F=65,G=67,A=69,T=70)
PITCH.update({k.lower():n+12 for k,n in PITCH.items()})
# Each token occupies an eighth. Rests break the breath, dashes prolong a pitch.
# The A to D call from the first evening flees back down through two flat seconds.
SONG = [
    '......A-', '.dTA....',
    'A-.dTAG.', 'X-D-..GX', 'A-.dTA.d', 'x-d--.TA',
    'G-.ATG.X', 'D-XG.A-T', 'A-.dTAX-', 'D.......',
    'T--d.cTG', 'A---FD..', 'G-ATd-f-', 'e---c-A-',
    'T.A.....', '...X.D..', '....DXD-', '..G-X-DX',
    'T--d.cTG', 'A-.cdf-e', 'd-TA.GAT', 'A----..G',
    'A-.dTAG.', 'X-D-..GX', 'A-.dTA.d', 'x-d--.TA',
    'G-ATd-x-', 'd--G.A-T', 'A-.dTAX-', 'D---..GX',
    'A-.dTA..', 'G.X.D...', '........']
# Additional koto phrases, mostly where the flute runs out of air.
ANSWERS = [
    '...A..D.', '....X.D.', '...A...d', '..G.dX..', '...d..TA', '..T..G..',
    '...G..TX', '...D..GX', '..A...G.', 'dxTA.G..',
    '...F..d.', '....A.cd', '..D..T..', '...c.A.G', '....T.A.', 'X.D.....',
    'A.dT....', 'DX..G.X.', '..F..d..', '...F..A.', '..G.d..T', 'Adcedc..',
    '.DA...dT', '..G.dX..', '.DA..dTA', '..T.G..X', '...G.T..', '..GT.dGX',
    '..A.d.TG', '....TA..', '......DX', '........', '........']
assert len(SONG)==len(ANSWERS)==BARS and all(len(s)==8 for s in SONG+ANSWERS)

# Low string, second foot, then the three open strings of the accompaniment.
VOICES = dict(D=(38,45,50,57,62), X=(39,46,51,58,67), G=(43,50,55,58,62),
              H=(38,43,50,55,58), T=(46,41,53,62,65), F=(41,48,53,57,60),
              A=(45,40,52,57,60), S=(45,52,52,57,64), U=(38,45,50,57,67))
HARMONY = 'DU'+'DHDXGHDH'+'TFGA'+'UDHD'+'TFGS'+'DHDXGHDH'+'DHD'
assert len(HARMONY)==BARS

def smooth(x):
    u = np.clip(x,0,1)
    return u*u*(3-2*u)


def flute(notes, power):
    """One continuous air column for a slurred group. Preserve phase through
    finger changes and let the upper partials bloom with blowing pressure."""
    dur = sum(d for _,d,_ in notes)
    t = time(dur)
    u = t/dur
    start = 0
    midi = np.full_like(t, float(notes[0][0]))
    pressure = .88+.12*np.sin(np.pi*u)-.14*u**5
    vibrato = 0*t
    for j,(key,d,accent) in enumerate(notes):
        a = t-start
        if j:
            interval = key-notes[j-1][0]
            midi += interval*smooth((a+.009)/(.023+.002*abs(interval)))
            pressure -= (.15 if interval else .38)*np.exp(-((a+.004)/.013)**2)
        # A short upper finger flick on the long calls, then a lip bend.
        if d>.46 and key in (69,74,62) and accent and .66<power<1.08:
            midi += .96*(smooth((a-.047)/.013)-smooth((a-.089)/.015))
        pressure += (.12 if accent else .054)*np.exp(-((a-.053)/.046)**2)
        if d>.8:
            # Sustain the top of a long note, then bow down into the release.
            pressure += .115*np.exp(-((a-.61*d)/(.23*d))**2)
            midi -= .24*np.exp(-((a-.93*d)/(.083*d))**2)
        vibrato += smooth((a-.106)/.19)*smooth((d-a)/.05)
        start += d
    midi += rng.normal(0,.022)+.035*air(t,2,14)
    midi += .147*vibrato*np.sin(TAU*(rng.uniform(4.5,5.35)*t+.31*t*t))
    midi -= rng.uniform(.37,1.18)*np.exp(-t/.031)+.39*u**14
    p = TAU/SR*np.cumsum(hz(midi))
    pressure += .025*air(t,3,28)+.027*np.sin(31*t)
    edge = pressure*(.52+.44*power)
    tone = np.sin(p)+.34*edge**2*np.sin(2*p+.64)+.16*edge**3*np.sin(3*p+1.2)
    tone += .078*edge**3*np.sin(4*p+1.8)+.043*edge**4*np.sin(5*p+1.04)
    jet = .079*air(t,540,1810)+.042*air(t,2000,7300)
    jet *= 1+.54*np.sin(p-.7)+1.55*np.exp(-t/.057)+.42*u**5
    return (tone+jet)*pressure*fade(t,.042,min(dur*.29,.106))


def strings(n, beats, kind, press=False):
    """Long bass koto and a shorter, sharply struck three-string lute.
    Model string dispersion, plectrum position, body and bridge rattle."""
    bass, lute = kind=='low', kind=='bachi'
    t = time(beats*SEC)
    f = hz(n)*rng.normal(1,.0014)
    pick = rng.uniform(.108,.158) if lute else rng.uniform(.18,.25)
    bend = (.018 if lute else .009)*np.exp(-t/.043)
    if press:
        bend += .058*smooth((t-.145)/.096)*smooth((.46-t)/.11)
    phi = (t+np.cumsum(bend)/SR)*TAU*f
    y = np.zeros_like(t)
    for k in range(1,min(29,int(9000/f))):
        r = k*np.sqrt(1+k*k*(.000026 if bass else .000065))
        body = 1+.46*np.exp(-((r*f-(241 if bass else 493))/128)**2)
        a = body*np.sin(np.pi*k*pick)/k**(.85 if lute else 1.19)
        tau = (.36 if bass else .172 if lute else .62)/(1+.106*(k-1)**1.11)
        y += a*np.sin(phi*r+.15*k)*np.exp(-t/tau)
    y += (.072 if bass else .11 if lute else .117)*air(t,710,4300)*np.exp(-t/.009)
    if lute:
        y += .115*air(t,1760,7390)*np.maximum(0,np.tanh(6*y))*np.exp(-t/.072)
        y += modes(t,357,[1,1.51,2.94],[.34,.22,.14],[.034,.023,.012])
    return y*fade(t,.001,min(.117,t[-1]*.26))


def reed(n, length):
    """One free reed of the mouth organ, entering on a shared breath."""
    t = time(SEC*length)
    env = smooth(t/.38)*smooth((t[-1]-t)/.4)*(.86+.14*np.sin(np.pi*t/t[-1]))
    f = hz(n)*rng.normal(1,.0023)
    phase = TAU*f*(t+.000072*np.sin(28*t)+.00042*np.exp(-8*t))
    y = sum(np.sin(k*phase+.47*k)*a for k,a in enumerate(
        [0,.75,.37,.48,.24,.18,.137,.078,.044,.023]) if k*f<6000)
    return (y*(1+.051*air(t,1,17))+.074*air(t,880,4800))*env


def foot(i):
    # A pair of hard wooden soles with hollow undersides. Two contact points.
    t = time(.162)
    f = [556,852,635,852][i]*rng.normal(1,.009)
    y = modes(t,f,[1,1.91,2.74,4.49,6.18],[.83,.58,.51,.27,.14],
              [.031,.021,.014,.011,.005],.034,.004)
    y += .41*air(t,1550,7200)*np.exp(-t/.005)
    combine(y,band.wood(f*1.21,.082,.6),rng.uniform(.009,.016),.42)
    return np.tanh(y)*np.minimum(.09+t/.00036,1)*smooth((t[-1]-t)/.021)


def suzu():
    # A quick shake of several tiny metal pellets, each in its own shell.
    t = time(.255)
    y = air(t,3400,9200)*np.exp(-t/.038)
    for k in range(6):
        f = rng.choice([1760,2349,2637,3520])*rng.uniform(.967,1.035)
        x = modes(t,f,[1,1.53,2.14],[.77,.49,.32],[.049,.035,.024])
        combine(y,x*fade(t,.0008,.025),rng.uniform(.0,.048),rng.uniform(.37,.79))
    return y*fade(t,.003,.041)


def bell(n, length):
    t = time(length)
    y = modes(t,hz(n),[1,1.003,1.51,2.013,2.65,3.96,5.16,6.27],
              [.83,.55,.17,.34,.097,.14,.063,.04],
              length*np.array([.245,.217,.124,.17,.11,.088,.065,.046]))
    y += .104*air(t,1650,5400)*np.exp(-t/.009)
    return y*fade(t,.0014,.112)


# Apparent distance along the path. The foot pulse stays audible at the turns.
DYNAMICS = [.71,.68, .78,.8,.84,.82,.89,.87,.88,.71,
            .94,.89,.94,.99, .81,.58,.55,.65, .88,.95,1,.95,
            1.09,1.04,1.1,1.05,1.08,1.04,1.09,.92, .72,.55,.67]
assert len(DYNAMICS)==BARS

class Parade:
    def __init__(self):
        self.mix = np.zeros((FRAMES,2))
        self.send = np.zeros(FRAMES)

    def play(self,q,x,v,pan=0,wet=.24):
        pos = round(q*Q)
        assert 0<=pos<FRAMES and abs(pos-q*Q)<.00001
        a = DYNAMICS[int(q//4)]
        gain = v*a
        end = min(FRAMES,pos+len(x))
        self.mix[pos:end] += stereo(x[:end-pos],pan)*gain
        self.send[pos:end] += x[:end-pos]*gain*wet*(2.03-a)

    def pluck(self,q,n,d,v,kind='silk',press=False):
        pan,wet = dict(low=(.015,.104),bachi=(.37,.207),silk=(-.41,.35))[kind]
        self.play(q,strings(n,d,kind,press),v*rng.uniform(.948,1.048),pan,wet)

    def wind(self,bar,score,level,side=0,second=False):
        phrase = []
        i = 0
        while i<len(score):
            j = i+1
            while j<len(score) and score[j]=='-':
                j += 1
            if score[i]!='.':
                if not phrase:
                    q = bar*4+i/2
                phrase.append((PITCH[score[i]],(j-i)*SEC/2,i%4==0))
                if j==len(score) or score[j]=='.':
                    a = DYNAMICS[int(q//4)]
                    pan = side if second else np.interp(q,[0,35,83,112,128],[-.47,-.21,.09,.16,.5])
                    wet = .34 if second else .246+.6*max(0,.99-a)
                    call = flute(phrase,a)
                    # Lean into the call and withdraw on the last echo.
                    if q>=120 or q<6:
                        call *= np.linspace(.93,.65,len(call))
                        wet += .14
                    self.play(q,call,level*rng.uniform(.95,1.03),pan,wet)
                    phrase = []
            i = j

    def walk(self,b):
        q = 4*b
        still = 14<=b<=17
        full = 22<=b<30
        drive = full or 10<=b<14 or 18<=b<21
        for i in range(4):
            v = [.595,.455,.524,.44][i]
            if b<2:
                v *= 1.35
            if still:
                v *= 1.09 if b==14 and i<2 else .92
            sole = foot(i)
            if q+i==0:
                self.first_step = sole
            self.play(q+i,sole,v,(-1)**i*.14,.158)
            if (drive and (full or i!=2)) or (not still and b<31 and i in (1,3)):
                self.play(q+i+.5,suzu(),.087 if i%2 else .052,.55,.19)
        if b in (0,2,6,10,14,18,22,26,28,30):
            self.play(q,bell(81 if b not in (6,10,14,18,26) else 86,1.61),
                      .203 if b in (0,22) else .12,-.37,.46)
        if b in (5,9,13,17,21,25,29):
            for i,p in enumerate([2.5,3,3.5,3.75] if b in (13,21,25) else [2.5,3.5]):
                self.play(q+p,band.wood(1070+109*i,.094,.45),.21+i*.044,.33,.19)
        root,fifth,*triad = VOICES[HARMONY[b]]
        if still:
            if b==14:
                for i,n in enumerate([46,45]):
                    self.pluck(q+i,n,.51,1.27,'low')
                    self.pluck(q+i,n+12,.42,.59,'bachi')
            elif b==15:
                self.pluck(q+2,38,1.03,.77,'low')
            else:
                self.pluck(q,root,2.45,1.23,'low')
            return
        self.pluck(q,root,1.66 if drive else 1.92,1.45 if b<2 else 1.09,'low')
        if b not in (9,21):
            self.pluck(q+2,fifth if b%4!=1 else root+12,1.24,.944,'low')
        if b==0:
            self.pluck(q+1,50,.49,.83,'low')
        if drive or b in (1,5,7):
            self.pluck(q+3.5,VOICES[HARMONY[b+1]][0]+12,.44,.67,'low')
        if b in (9,21,31):
            return
        # Plectrum plays across the feet in groups of three, three and two.
        pattern = [(0,0,.43),(1.5,2,.443),(3,1,.38)]
        if b%2:
            pattern = [(.5,1,.32),(1.5,0,.39),(2.5,2,.36),(3,1,.396)]
        if drive:
            pattern += [(2,0,.414),(3.5,2,.293)]
        for p,k,v in pattern:
            self.pluck(q+p,triad[k],.72,v,'bachi')
        if full or b in (0,4,8,10,12,18,20):
            for n in triad:
                self.pluck(q,n,2.71,.219 if full else .174)

    def score(self):
        for b in range(32):
            self.walk(b)
            for i,n in enumerate(ANSWERS[b]):
                if n!='.':
                    a = .443 if b in (1,9,14,15,16,21) else .329
                    press = (b,i) in [(1,6),(14,6),(16,0),(24,2),(29,5)]
                    # Stop a string with the left hand just before its
                    # chromatic neighbour is sounded on the next string.
                    hold = 1.65
                    for j,m in enumerate(ANSWERS[b][i+1:i+4],1):
                        if m!='.' and abs(PITCH[n]-PITCH[m])==1:
                            hold = j*.5
                            break
                    self.pluck(4*b+i/2,PITCH[n],hold,a,'silk',press)
        self.wind(0,''.join(SONG),.49)
        for b,s in [(10,'F--...D.'),(12,'D---..G-'),(19,'F-..A-G-'),
                    (22,'D-.AG.D.'),(24,'D-.GGD..'),(25,'G---....'),
                    (26,'D-.GTD..'),(28,'D-.AGDG-')]:
            self.wind(b,s,.177,-.48,True)
        # The mouth organ is first heard through the trees. It opens up in
        # the bridge and recedes on a held open fifth after the passing band.
        for b,span,pitches,level in [
                (0,7,[57,62,69],.053),(4,5,[57,62,69],.052),
                (6,4,[55,62,67],.057),(8,4,[57,62],.062),
                (10,4,[53,58,62,69],.069),(11,4,[53,60,65],.076),
                (12,4,[55,62,69],.077),(13,4,[52,57,60,67],.064),
                (16,8,[50,57,62],.054),(18,4,[53,58,62,69],.075),
                (19,4,[53,60,65],.079),(20,4,[55,62,67,70],.076),
                (21,4,[52,57,64],.086),(22,7,[50,57,62],.057),
                (24,4,[57,62,69],.086),(25,4,[51,58,67],.079),
                (26,4,[55,62,67],.094),(27,4,[50,55,62],.083),
                (28,7,[50,57,62,69],.072),(30,6,[57,62],.052)]:
            for i,n in enumerate(pitches):
                self.play(b*4,reed(n,span),level,(-1)**i*.49,.47)
        for b,d in [(0,5),(13,6),(29,3)]:
            combine(self.mix,band.night(4*d*SEC),4*b*SEC,.013)
        # The very first walker looks back once more at the gate.
        self.play(128,self.first_step,.95,.23,.29)
        self.play(128,bell(74,2.23),.374,.33,.58)
        self.pluck(128,38,3.92,1.36,'low')
        for n in (50,57,62,69):
            self.pluck(128,n,3.88,.32)
        self.mix += band.echo(self.send*.68,1.32,264,4380)[:FRAMES]
        self.mix[-SR//2:] *= smooth(np.linspace(1,0,SR//2))[:,None]
        return self.mix


def main(out):
    global rng
    rng = band.rng = np.random.default_rng(SEED)
    out.mkdir(exist_ok=True,parents=True)
    x = Parade().score()
    x *= .1/rms(x)
    x *= db(-18-band.loudness(x)[0])
    print('Before peak control', round(20*np.log10(abs(x).max()),2), 'dBFS')
    y = band.knee(x,.58,.757)
    band.write(out/'foxparade.wav',y)
    meta = dict(foxparade=dict(**INFO,seconds=FRAMES/SR,loop=False))
    for name,obj in [('music',meta),('foxparade.part',part())]:
        (out/(name+'.json')).write_text(json.dumps(obj,indent=2)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]) if len(sys.argv)>1 else Path('out'))
