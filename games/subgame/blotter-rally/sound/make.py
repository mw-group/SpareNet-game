#!/opt/homebrew/bin/python3
"""Blotter Rally. Run with an optional destination directory."""
import sys
import json
import wave
from functools import lru_cache
from pathlib import Path
import numpy as np

SR = 44100
TAU = 2*np.pi
rng = np.random.default_rng(271828)
U = rng.uniform
sin, exp = np.sin, np.exp
grid = np.arange(SR*8)/SR
MUSIC = {n:dict(bpm=b, beats_per_bar=4, bars=k, seconds=k*240/b)
         for n,b,k in [('drawer',128,32), ('morning',144,48),
                       ('journey',156,52), ('midnight',132,44)]}

def frames(sec):
    return round(SR*sec)

def time(sec):
    return grid[:frames(sec)]

def hz(m):
    return 440*2**((m-69)/12)

def ramp(t, length):
    r = np.clip(t/length,0,1)
    return r*r*(3-2*r)

def curve(t, *values):
    return np.interp(t,np.linspace(0,t[-1],len(values)),values)

def phase(f):
    return TAU/SR*np.cumsum(f)

def noise(t, center, width, power=2):
    # A random cloud of resonances. The DFT also gives periodic friction beds.
    n = len(t)
    f = np.fft.rfftfreq(n,1/SR)
    a = 1/(1+((f-center)/width)**2)**(power/2)
    a[0] = 0
    x = np.fft.irfft(a*(rng.normal(size=len(a))+1j*rng.normal(size=len(a))),n)
    return x / np.std(x)

def mix(buf, start, sound, vol, pan=0, wrap=False):
    i = frames(start)
    n = len(buf)
    gain = vol*np.sqrt([1-pan,1+pan])
    if wrap:
        i %= n
        if i+len(sound)>n:
            mix(buf,0,sound[n-i:],vol,pan)
    if i < 0:
        sound = sound[-i:]
        i = 0
    if i >= n:
        return
    end = min(i+len(sound),n)
    for ch in (0,1):
        buf[i:end,ch] += sound[:end-i]*gain[ch]

def room(buf, wet):
    # Short, off-axis reflections and a diffuse tail. Circular for the score.
    out = buf.copy()
    for ch in (0,1):
        direct = buf[:,ch]
        for delay,amount in [(.007,.32),(.019,.24),(.033,-.17),(.051,.14)]:
            out[:,ch] += wet*amount*np.roll(direct,frames(delay*U(.86,1.15)))
        late = direct*.62 + buf[:,1-ch]*.38
        for d in (.0437,.0623,.0831,.1172,.1553):
            late = late + rng.choice([-1,1])*.69*np.roll(late,frames(d*U(.94,1.06)))
        out[:,ch] += wet*.14*np.roll(late,frames(.038))
    return out

# Instruments. A different pair of beat frequencies, pick position and
# initial pitch transient for each of four attacks on the same key.
@lru_cache(maxsize=650)
def instrument(kind,m,gate,touch):
    f = hz(m+U(-.039,.039))
    if kind in ('reed','fife','horn','mute'):
        t = time(gate+.16)
        bend = {'reed':.028,'fife':.018,'horn':.051,'mute':.073}[kind]
        v = sin(TAU*U(4.6,5.7)*t+U(0,6))*ramp(t,.28)
        p = phase(f*(1-bend*exp(-t/.023)+.005*v+.0016*sin(17*t)))
        a = ramp(t,U(.013,.027)) * exp(-np.maximum(0,t-gate)/.031)
        body = (.78+.23*exp(-t/.09)+.05*v)*(1-.13*ramp(t,gate))
        if kind=='reed':
            x = sin(p)+.14*sin(2*p+.45)+.34*sin(3*p+.15*v)+.095*sin(5*p)*a
        elif kind=='fife':
            x = sin(p+.14*sin(p+.3*v))+.19*sin(2*p)+.068*sin(3*p)
        else:
            bright = ramp(t,.038)*(.47+.53*exp(-t/.18))
            if kind=='mute':
                bright *= .85+.42*sin(12*t-.6)
            x = sin(p)+bright*(.63*sin(2*p-.7)+.39*sin(3*p-1.4)+.21*sin(4*p-2.1)
                               +.11*sin(5*p-3)+.066*sin(6*p-3.6))
        air = noise(t,1850 if kind=='fife' else 1050,850)
        x = (x*body+(.021+.057*exp(-t/.051))*air)*a
    elif kind in ('wood','tin','box','felt'):
        # Ratio, level and ring time of each tine, bar or piano string.
        spec = {
          'wood':[(1,1,.18),(2,.20,.08),(3.96,.48,.044),(8.35,.19,.019)],
          'tin': [(1,1,.43),(2.012,.24,.24),(2.74,.26,.095),(5.41,.13,.05),(6.8,.06,.036)],
          'box': [(1,1,.29),(1.004,.29,.26),(2.005,.32,.12),(5.08,.34,.04),(7.12,.19,.013)],
          'felt':[(1,1,.53),(.997,.34,.39),(2,.5,.26),(3.002,.29,.21),(4.01,.16,.095),(6.02,.12,.06)]
        }[kind]
        t = time(min(gate+.63,spec[0][2]*6))
        p = TAU*f*t
        x = np.zeros_like(t)
        for ratio,level,decay in spec:
            if ratio*f<12500:
                x += level*sin(ratio*p+U(-.35,.35))*exp(-t/(decay*U(.92,1.1)))
        x += .14*noise(t,2020,1450)*exp(-t/.008)
        x *= ramp(t,.0022)*exp(-np.maximum(t-gate,0)/(.105 if kind!='tin' else .19))
    else:
        # Gut bass, pizzicato and the treble strings of the cigar-box guitar.
        bass = kind=='bass'
        t = time(gate+.24)
        p = TAU*f*(t-.00074*exp(-t/.021))
        x = np.zeros_like(t)
        pick = U(.18,.31)
        for h in range(1,10):
            level = sin(h*pick*np.pi)/(h**(.84 if bass else .88))
            decay = (.55 if bass else .31)/(1+.23*h)
            x += level*sin(p*h*(1+.00009*h*h)+.13*h)*exp(-t/decay)
        x += .09*noise(t,620 if bass else 1950,930)*exp(-t/.013)
        x *= ramp(t,.004)*exp(-np.maximum(t-gate,0)/.036)
        if bass:
            x = np.tanh(1.55*x)
    x *= ramp(t[-1]-t,.019)
    return x

@lru_cache(None)
def drum(kind,variant):
    t = time(.34)
    if kind=='thud':
        x = sin(TAU*(91*t-.96*exp(-t/.013)))+.25*sin(TAU*181*t)
        x = x*exp(-t/.069)+.13*noise(t,990,970)*exp(-t/.013)
    elif kind=='brush':
        x = (.69*noise(t,1560,1210)+.31*noise(t,3830,1680))*curve(t,0,1,.56,.32,.13,0)
    elif kind in ('zip','tick'):
        x = (noise(t,4720,1390)*.68+noise(t,2810,820)*.42)
        x *= ramp(t,.008 if kind=='zip' else .002)*exp(-t/(.053 if kind=='zip' else .022))
    elif kind=='snap':
        x = (.56*noise(t,1600,1330)+.19*noise(t,4120,1300))*exp(-t/.06)
        x += (sin(1530*t)+.5*sin(2390*t))*exp(-t/.036)
        x += .18*np.roll(x,frames(.012))
    else:
        f = U(720,790) if kind=='rim' else U(415,440)
        x = (sin(TAU*f*t)+.51*sin(TAU*f*1.68*t)+.39*sin(TAU*2.81*f*t))*exp(-t/.027)
        x += .26*noise(t,2230,1600)*exp(-t/.013)
    return x*ramp(t,.0013)*ramp(t[-1]-t,.035)

# Lead notation uses eighth notes. C is middle C, c is the next octave,
# commas lower by an octave, _ ties, . breathes, and | divides bars.
def pitch(s):
    return 60+[0,2,4,5,7,9,11]['CDEFGAB'.index(s[0].upper())]+12*s[0].islower() + s.count('#')-s.count('b') + (s[0]=='b')-12*s.count(',')

def bars(text):
    return [v.strip() for v in text.strip().split('|')]

def readbar(s):
    cells=[]
    for c in s.replace(' ',''):
        if c in '#,' or c=='b' and cells and cells[-1] in 'ABCDEFGacdefg':
            cells[-1]+=c
        else:
            cells.append(c)
    assert len(cells)==8,(s,cells)
    return cells

# Bass root and the three upper voices. Chord changes are played with
# inversions so that the little guitar rarely jumps.
CHORDS = {
 'F':(41,57,60,65), 'F6':(41,57,62,65), 'FA':(45,57,60,65),
 'Gm':(43,58,62,65),'G':(43,59,62,65),'C':(36,58,60,64),
 'Cs':(36,58,62,65),'C9':(36,58,62,64),'CE':(40,58,60,64),
 'Dm':(38,57,60,65),'D':(38,57,60,66),'Bb':(46,58,62,65),
 'Bb6':(46,55,62,65),'Bbm':(46,58,61,65),'Am':(45,55,60,64),
 'A':(45,55,61,64),'AC':(37,57,61,64),'Eb':(39,55,58,63),
 'E':(40,56,59,62),'Bdim':(47,56,62,65),'FC':(36,57,60,65),
 'Fm':(41,56,60,63),'Fm6':(41,56,60,62),'Ab':(44,55,60,63),
 'Db':(37,56,60,65),'Gdim':(43,58,61,65),'Cm':(36,55,58,63),
 'Bb7':(46,56,62,65),'F7':(41,57,60,63),'Gb':(42,58,61,66),
 'Eb7':(39,55,58,61),'C7b':(36,58,61,64),'AbC':(36,56,60,63)
}

# The hook climbs C-D-F-A, hesitates, then folds back on itself.
HOOK = 'CDF_A.GF|D.C_..CD|F_GAFD.F|E_C_..CD'
TAIL = 'F.A_cd.c|A_GF..DF|G.DEG.E_|F___..CD'
SUN = 'CDF_A.GF|D.C_..CD|F_GAFD.F|E_C.G.AB'  # B natural leads into C
HAR = 'F6 Dm Bb C'
SUN2 = 'FA Bb Gm/C F'
# Each section specifies its own orchestration, accompaniment intensity
# (0, 1, 2, 3), and an optional second, answering line.
def score(name,section):
    if name=='drawer':
        section('box',0,HAR+' '+SUN2,HOOK+'|'+TAIL,
                '........|....A,G,..|........|....G,E,..|........|....Bb,A,..|........|..C.....','wood')
        section('reed',1,'F6 Dm Gm C Am D Gm/C F7',
                'CDF_A.GF|D.C_..A, C|D.F_G.BbA|G_E_..EG|A.cBA.GE|F#_D_..F#A|Bb.AG.ECD|F__.A.c.',
                '....c...|..A.F...|........|....DE..|........|....A...|........|...C....','box')
        section('felt',2,'Bb Bdim FA D Gm G Cs C',
                'd__cBb.F.|D.F_Ab.Bb.|c__AG.FC|D_F#A_c..|Bb_DF_A.G|B_DG_B.A|G_F.D_Bb, .|C_..C.DE',
                '......DF|......FD|........|......F#A|........|........|........|..G,.....','fife')
        section('box',1,'F Dm Bb C Am/D Gm FC/C C',
                'F_CDF_AG|D.C_..CD|F_GAFD.F|E_C..G.A|c.A.F#.AD|Bb_D.G.FD|C_FA.GE.|C_..G,E,G,.','....A...|..F...A.|........|..G.....|........|........|........|...G....','reed')
    elif name=='morning':
        section('reed',2,HAR+' '+SUN2,HOOK+'|'+TAIL,
                '........|....AF..|........|...G_E..|........|....BbA..|........|..A.F...','box')
        section('wood',3,'F6 Dm Gm C FA D Gm/C F7',SUN+'|c_Ac_f.e|d_cA..F#A|Bb.AG.ECD|F__A.c..',
                '..A_C_..|....F...|..D_F...|G_......|....A...|....D...|........|..C..A..','reed')
        section('fife',2,'Bb FA Gm Dm Bb F G C',
                'd.d_c.BbA|c_A.F_C.|Bb.Bb_AGF.|A_F.D_A, C|D.FBb_d.c|A_cFA_G.|B_GD_B,A, B,|C_..G.AB',
                '........|......AC|........|......F.|........|......C.|........|..DE....','wood')
        section('felt',1,'Dm AC Dm G Gm Dm Gm/A A',
                'd_A.FD..|E.C#_..EA|d_AF.DFA|B_G_..DG|Bb_D.F_GA|F_ED..A,C|D.GFEC#..|A,_..C#DEA',
                '......A.|....GE..|........|....B...|........|....D...|......G.|..E.....','mute')
        section('reed',3,'Dm C Bb FA Gm Dm Gm C',
                'd.d_c.AF|G_E.C_DE|F.F_G.BbA|c_A.F_CA,|D.FBb_d.c|A_FD_A,F.|G_BbAG.FD|E__G.CD E',
                '........|....G_..|........|....A...|........|......A.|........|..C.....','tin')
        section('box',3,'F6 Dm Bb C FA Bb Gm/C C',HOOK+'|F.A_cd.c|A_GF..DF|G.DEG.BbA|G_EC..G,E,',
                'CDF_A.GF|D.C.....|.D..Bb,A,.D|C_..E...|F.A.F...|..D.F...|..Bb,..E..|C...G...','reed')
    elif name=='journey':
        section('horn',2,'F Bb Gm Cs/C','F_..A.C.|Bb__AF.D.|G.D_Bb.D_|C___C.DE')
        section('horn',3,'F6 Dm Bb C FA Bb Gm/C F',
                'C.DF_A.G|F_D.C_..|D.FG_Bb.A|G__EC.DE|F.A_c.fd|c_Bb.A.FD|G.D_E.GE|F___..AC',
                '........|......FA|........|........|........|........|........|....FC..','wood')
        section('reed',2,'Dm Bb F C Dm Bb G C',
                'd__AFA.d|Bb__AGF.D|A.C_FA.c|G__E..A,C|D_FA_d.e|f_d_c.BbA|B_GDG.AB|c___..GE',
                '........|....DF..|........|....E...|........|........|........|..GE....','box')
        section('fife',2,'F Dm Gm C Am D Gm/C F7',
                'C.DF_A.G|F_D.C_..|D.FG_Bb.A|G__EC.DE|A.c_e.dc|d_AF#..DA|Bb.AG.ECD|F__EF.AC',
                'F_..C...|......FA|D_..F...|..C.....|........|....F#...|........|..C.....','horn')
        section('box',1,'Bb Bbm FA D Gm Dm G C',
                'D_FBbd.Bb.|Db_FBbdb.Ab.|C_FA_c.A|F#_A_d..c|Bb_GD_F.G|A_FD_A,D.|G__AB.DG|E___G.AB',
                '....F_..|....F_..|....A_..|........|........|........|..D...B, .|..C.....','reed')
        section('horn',3,'Dm Bb F C Dm Bb Gm Cs/C',
                'd__AFA.d|Bb__AGF.D|A.C_FA.c|G__E..A,C|D_FA_d.e|f_d_c.BbA|G_DFG.BbA|G___ECDE',
                '........|......DF|........|....GE..|........|........|........|..D.....','fife')
        section('reed',3,'F6 Dm Bb C FA Bb Gm/C C',
                'C.DF_A.G|F_D.C_..|D.FG_Bb.A|G__EC.DE|F.A_c.fd|c_Bb.A.FD|G.D_E.GE|C_..G,E,G,. ',
                'C.DF....|....A.C.|D.FG....|....E...|F.A_..A.|F_D.....|..Bb,.C...|..G_....','horn')
    else:
        section('wood',0,'Fm6 Bb7 Fm6 C7b','C..D.F..|Ab.G.F.D.|C..D.F..|E.C..G,E,.')
        section('mute',2,'Fm6 Bb7 Fm6 C7b Fm Ab Gdim/C Fm',
                'CD F_Ab.GF|D.C_..CD|F_GAbF.D.|E_C..G,E, .|F,.Ab,C_Eb.F|Ab_c.Bb.AbG|F.Db.EGC.|F_..G.AbA',
                '........|....AbF..|........|...G....|........|........|........|..C.....','wood')
        section('wood',2,'Fm6 Bb7 Fm C7b Fm Bb7 Gdim/C F7',
                'CDF_Ab.GF|D.C_..CD|F_GAbF.Eb.|E_C..GE.|F.Ab_c.EbF|D_Bb, ..CDF|Bb.FDb.EC.|F__A.c..',
                '..C_F...|....D...|........|....C...|........|....F...|........|..A.....','mute')
        section('reed',3,'Bbm Eb7 Ab Db Gdim C7b Fm C',
                'Bb_DbF_Ab.G|Eb_Db.Bb, .DbEb|G_Abc_Eb.G|F_Db...CAb,|Bb, .DbF_Bb.Ab|G_E.Db_C.|Ab,_CF_Ab.G|E_C..G,E,. ',
                '........|....G...|........|....Ab...|........|........|........|...E....','box')
        section('felt',1,'Fm Cm Db C7b Fm Bb7 Gdim C7b',
                'c..Ab.F..|G.EbC_...|F..Db.Ab, ..|G,.Bb,Db_...|C.EbF_Ab.c|Bb_GFD.Bb, .|Db_F.Ab.GF|E__CG,E,G,. ',
                '......C.|.....G..|......F.|.....E..|........|........|........|..G.....','wood')
        section('mute',3,'Fm6 Bb7 Fm C7b Db Bb7 Gdim/C C7b',
                'CDF_Ab.GF|D.C_..CD|F_GAbF.D.|E_C..GE.|F.Ab_c.dbAb|D_Bb, ..CDF|Bb.FDb.EGC|C_..G,E,G,. ',
                'CDF_....|....F...|..C.....|....G...|..F_....|....D...|........|..E.....','box')

def music(name):
    meta = MUSIC[name]
    beat = 60/meta['bpm']
    buf = np.zeros((frames(meta['seconds']),2))
    menu,day,atlas,night = (name==x for x in MUSIC)
    swing = [.593,.534,.654,.616][list(MUSIC).index(name)]
    # All parts share the same swung grid. Pull the backbeat behind it.
    def at(b):
        u = b%1
        return beat*(np.floor(b)+np.interp(u,[0,.5,1],[0,swing,1]))
    def play(pos,k,m,beats,amp,pan):
        dur = max(.055,at(pos+beats)-at(pos))
        sample = instrument(k,m,round(dur*40)/40,int(rng.integers(4)))
        mix(buf,at(pos)+U(-.005,.005),sample,amp*U(.93,1.05),pan,True)
    def kit(b,k,amp,pan=0):
        mix(buf,at(b)+U(-.006,.006),drum(k,int(rng.integers(5))),amp*U(.91,1.09),pan,True)
    sections = []
    score(name,lambda *s: sections.append(s))
    chords = [c for s in sections for c in s[2].split()]
    assert len(chords)==meta['bars']
    bar = 0
    for lead,level,harmony,tune,*reply in sections:
        changes = harmony.split()
        for answer,(k,line) in enumerate([(lead,tune)]+([(reply[1],reply[0])] if reply else [])):
            assert len(bars(line))==len(changes)
            for j,notes in enumerate(bars(line)):
                ns = readbar(notes)
                for u,key in enumerate(ns):
                    if key in '._': continue
                    n = 1
                    while u+n<8 and ns[u+n]=='_': n+=1
                    pos = (bar+j)*4+u*.5
                    m = pitch(key)
                    strength = (1,.83,.91,.81,.97,.82,.94,.86)[u]
                    strength *= (1,.94,.98,.88,1.04,.96,1.07,.92)[j]
                    length = (.91 if n==1 else .96)*n*.5
                    if u+n==8 or ns[u+n]=='.': length*=.81
                    elif k in ('reed','fife','horn','mute') and abs(pitch(ns[u+n])-m)<=2:
                        length = n*.5
                    vol = dict(tin=.81,felt=.74,wood=1.16,box=.86,reed=.92,horn=.91,fife=.86,mute=.95)[k]
                    vol *= .51 if answer else 1
                    play(pos,k,m,length,vol*strength,.37 if answer else -.09)
                    # A tinkling octave only at phrase heads and on long notes.
                    if not answer and level>=2 and (n>2 or (not u and j%2==0)):
                        play(pos+.012,'tin' if not night else 'box',m+12,.28,.185,.19)
                    if not answer and atlas and level==3 and n>=2:
                        play(pos,'pluck',m-12,.45*n,.42,-.3)
                    if not answer and j==4 and u==0 and k in ('reed','horn','mute'):
                        # A crushed grace note on the way into the second phrase.
                        play(pos-.145,k,m-2,.102,.35,-.08)
        for j,chord in enumerate(changes):
            b = (bar+j)*4
            first,*rest = chord.split('/')
            root,*tri = CHORDS[first]
            other,*upper = CHORDS[rest[0]] if rest else CHORDS[first]
            nxt = CHORDS[chords[(bar+j+1)%len(chords)].split('/')[0]][0]
            end = j==len(changes)-1
            fill = end or j==3
            hush = (not level and j<2) or (end and level==1)
            push = [.73,.86,.96,1.04][level]
            fifth = root+(6 if first in ('Bdim','Gdim') else 7)
            if fifth>52: fifth-=12
            approach = nxt+(1 if other>=nxt else -1)
            if menu:
                line = [(0,root,1.08),(2,other if rest else fifth,.74)]
                if level and j%2: line.append((3.5,approach,.38))
            elif night:
                line = [(0,root,.73),(1.5,fifth,.44),(2,other if rest else root+12,.72)]
                if level>1: line.append((3 if j%2 else 3.5,approach,.49))
                if level==1: line = [(0,root,1),(2.5,fifth,.46)]
                if bar==20:  # walk through the relative major
                    third = root+(3 if first in ('Bbm','Gdim','Fm') else 4)
                    line = [(0,root,.93),(1,third,.84),(2,fifth,.86),(3,approach,.82)]
            elif atlas:
                line = [(0,root,.84),(2,other if rest else fifth,.82)]
                if level>=2:
                    line += [(1.5,root+12,.31),(3,approach,.65)]
            else:
                line = [(0,root,.84),(1.5,fifth,.38),(2,other if rest else root+12,.72)]
                if level>=2: line += [(3,approach if j%2 else fifth,.59)]
                if level==3 and not j%2: line += [(3.5,approach,.36)]
            for p,m,dur in line:
                if hush and (p>0 or menu and not j): continue
                play(b+p,'bass',m,dur,(.87 if p%2==0 else .66)*push,0)
                play(b+p,'pluck',m+12,dur*.74,.29*push,.05)
            times = ([1,3] if menu else [.5,1.5,2.5,3.5] if day else
                     [1,3,3.5] if atlas else [.5,2,3.5] if j%2 else [1,2.5])
            if level<=1: times = [1,3] if not night else [.5,2.5]
            if level==3 and day and j%2: times = [.5,1.75,2.5]
            if night and bar==20: times = [1.5,3] if j%2 else [0,2.5]
            if hush: times = [1.5]
            if fill: times = [p for p in times if p<3]
            for p in times:
                stack = upper if p>=2 else tri
                for ix,m in enumerate(stack):
                    if ix==1 and p==3.5: continue
                    k = 'felt' if night or menu else 'pluck'
                    play(b+p+.014*ix,k,m,.36 if level>=2 else .55,
                         (.235 if k=='felt' else .405)*push*(.76 if p%2<1 else 1),-.41+.06*ix)
            if level and (j%2==0 or level==3) and not hush:
                # Arpeggiated counter-rhythm on the opposite side.
                for u,ix in enumerate([0,1,2,1] if j%4<2 else [2,0,1,0]):
                    if (u==2 and level<3) or (u==3 and (fill or rest)): continue
                    play(b+u+(.5 if atlas or menu else .0),'wood' if night or menu else 'felt',
                         (tri if u<2 else upper)[ix]+(12 if atlas else 0),.34,
                         (.255 if night or menu else .17)*push,.48)
            # A pair of soft, sustained pipes behind two exposed passages.
            if (atlas and bar==28 or day and bar==24) and not end and not rest:
                play(b+.04,'reed',tri[0]-12,3.55,.225,-.35)
                play(b+.09,'fife',tri[1],3.36,.159,.41)
            if hush:
                kit(b+.5,'rim',.12,.35)
                kit(b+1.5,'tick',.085,-.38)
            else:
                for u in range(8):
                    if (menu or level==1) and u%2==0: continue
                    if end and u>5: continue
                    kit(b+u*.5,'zip' if (u%4==3 or menu) else 'tick',
                        (.191 if u%2 else .116)*push, .34 if u%2 else .23)
                for p in ([0,2,2.75] if day and level==3 and j%2 else
                          [0,1.5,2.5] if night and not j%2 else [0,2]):
                    kit(b+p,'thud',(.64 if p%2==0 else .43)*push)
                for p in (1,3):
                    if fill and p==3: continue
                    kit(b+p+.022,'rim' if menu or night else 'snap',(.34 if menu else .45)*push,-.19)
                    if night or menu: kit(b+p-.23,'brush',.12*push,-.31)
                    if atlas or level==3: kit(b+p+.034,'block',.23,-.12)
                if level>=2 and not fill:
                    if atlas:
                        kit(b+2.5,'snap',.15,.21)
                        kit(b+2.75,'snap',.13,.12)
                    else: kit(b+2.75,'block',.19,.31)
            if fill:
                accents = ([3,3.5,3.75] if end else [3,3.5])
                if night: accents = [2.75,3.5] if end else [3.5]
                if atlas and end: accents = [2.5,3,3.25,3.5,3.75]
                if day and end and level==3: accents = [2.75,3,3.5]
                for u,p in enumerate(accents):
                    kind = ('block','rim','snap','snap','snap')[u]
                    if menu: kind = ('rim','block','tick')[u]
                    kit(b+p,kind,(.36-.045*u)*push,-.3+u*.16)
                if end: kit(b+3.45,'brush',.21,.23)
                if menu and end and bar<24:
                    for u in range(5):
                        kit(b+2.03+u*.13,'rim',.08+.022*u,.39)
        bar += len(changes)
    instrument.cache_clear()
    return room(buf,.51 if not night else .61)

# Level is full-cue K-weighted stereo power. It includes the spaces between
# gestures, so a very short tap carries much less energy than a fanfare.
CUES = {
    'tap':(.12,-23),'motor':(2,-27),'skid':(2,-26),'rough':(2,-25),
    'count':(.30,-18),'go':(.70,-14.8),'hop':(.18,-22),
    'land1':(.25,-22),'land2':(.25,-22),
    'charge1':(.25,-21.5),'charge2':(.28,-20.4),'charge3':(.32,-19.4),
    'burst':(.6,-21.8),'bump1':(.2,-22),'bump2':(.2,-22),'bump3':(.2,-22),
    'wall1':(.3,-19),'wall2':(.3,-19),'parcel':(.4,-19),'got':(.35,-19),
    'eraser':(.5,-20),'plane':(.6,-20),'note':(.35,-19.5),'ink':(.45,-19.5),
    'band':(.55,-19),'clip':(.5,-19),'bubble':(.4,-18.8),'pop':(.35,-18),
    'key':(.9,-16.5),'hit':(.6,-16.7),'score':(.35,-18.6),'pass':(.35,-21),
    'lap':(.7,-16.5),'last':(.9,-15.4),'win':(2.4,-13.8),
    'done':(1.6,-14.6),'join':(.5,-17)
}

def drive(name):
    t = time(2)
    def wander(band):
        return np.tanh(noise(t,0,band,4))
    if name=='motor':
        # Random speed ripple and two soft lobes on the cam. The mean
        # number of turns is integral, including the subharmonic.
        fm = 6*wander(15)+2.7*wander(41)
        p = phase(114+fm-fm.mean())
        a = .83+.09*wander(12)+.08*sin(.5*p)
        mono = a*(.45*sin(p)+.49*sin(2*p+.43)+.29*sin(3*p+.9)
                  +.16*sin(4*p)+.108*sin(6*p+.78)+.067*sin(7*p+.31))
        mono += (.82+.18*sin(p))*(.13*noise(t,337,128)+.169*noise(t,831,273))
        side = .038*noise(t,570,315)
    elif name=='skid':
        # Two slightly unstable bands of rubber friction and paper hiss.
        mono = (.57+.08*wander(10))*noise(t,1170,180,3)
        mono += (.47+.09*wander(13))*noise(t,764,123,3)
        mono += .24*noise(t,2330,1150)+.16*noise(t,465,145)
        side = .13*noise(t,1770,940)
    else:
        a = .86+.09*wander(32)+.12*wander(84)
        mono = a*(noise(t,204,122)+.55*noise(t,426,177)+.33*noise(t,825,390))
        side = .19*noise(t,560,315)
        # Even out chance clumps in the felt without disturbing the join.
        f = np.fft.rfftfreq(len(t),1/SR)
        local = np.fft.irfft(np.fft.rfft(mono**2)*exp(-.5*(TAU*.024*f)**2))
        mono *= (local.mean()/local)**.32
    return np.column_stack([mono+side,mono-side])

def effect(name):
    if name in ('motor','skid','rough'):
        return drive(name)
    duration = CUES[name][0]
    out = np.zeros((frames(duration),2))
    def add(s,x,v,p=0):
        mix(out,s,x,v,p)
    def voice(s,k,m,d,v=1,p=0):
        add(s,instrument(k,m,d,int(rng.integers(4))),v,p)
    def ping(s,f,v=1,d=.11,p=0,material='wood'):
        # Short modal impacts, each with its own distribution of overtones.
        modes = {'wood':[(1,1),(1.69,.47),(2.82,.27),(4.3,.18)],
                 'brass':[(1,.77),(1.48,.52),(2.54,.3),(3.56,.13)],
                 'pulp':[(1,1),(1.21,.65),(2.6,.25),(4.13,.12)]}[material]
        t = time(d)
        x = sum(a*sin(TAU*f*r*t)*exp(-t*(3+r)/d) for r,a in modes)
        x += .16*noise(t,1750,1450)*exp(-t/.006)
        add(s,x*ramp(t,.0011)*ramp(t[-1]-t,.012),v,p)
    def slide(s,d,notes,v=1,p=0,env=(1,.68,.15,0),color=.28,flutter=0):
        # Frequency in Hz. Formant shift and delayed overtones give the
        # rubber a little "ow" at the point of maximum strain.
        t = time(d)
        a = curve(t,*env)
        q = phase(curve(t,*notes)*(1+flutter*sin(TAU*19*t)))
        x = sin(q+color*a*sin(q))+.29*color*sin(3*q+.3)
        add(s,x*a*ramp(t,.0023)*ramp(t[-1]-t,.009),v,p)
    def rub(s,d,f,width,v,p=0,env=(1,.42,.21,0),grain=0):
        t = time(d)
        x = noise(t,f,width)*curve(t,*env)
        if grain: x *= 1+grain*np.tanh(noise(t,0,51,4))
        add(s,x*ramp(t,.0017)*ramp(t[-1]-t,.01),v,p)
    def crumbs(s,d,n,v,f=2200,p=0):
        # Tear a paper edge into individual, irregular fibres.
        for at in sorted(U(.0,1,n)):
            rub(s+at*d,U(.008,.036),f*U(.62,1.5),f*.56,v*U(.42,1)*(1-.6*at),p+U(-.24,.24))
    def tune(k,events,v=1,p=0):
        for s,m,d,a in events: voice(s,k,m,d,v*a,p)
    def thump(s,v,p=0):
        slide(s,.12,[292,149,116,109],v,p,(1,.48,.08,0),.52)
        rub(s,.052,880,810,.29*v,p)
    if name=='tap':
        ping(0,820,.75,.058,-.08)
        ping(.014,552,.48,.082,.09,'pulp')
    elif name=='count':
        ping(0,421,.78,.11)
        voice(0,'wood',72,.13,.82)
        slide(.014,.215,[495,523,523,512],.45,env=(.3,1,.88,.08,0))
    elif name=='go':
        thump(0,1)
        tune('horn',[(0,72,.11,1),(.114,77,.34,1)])
        voice(.112,'tin',81,.26,.57,.31)
        voice(.119,'reed',69,.28,.71,-.23)
        rub(.02,.62,2710,1630,.21,.16,(.08,1,.53,.19,0))
        crumbs(.13,.35,24,.18)
    elif name=='hop':
        ping(0,383,.46,.053)
        slide(.003,.162,[252,324,576,642],.93,env=(.81,1,.56,0),color=.36)
        rub(.012,.132,1100,730,.135)
    elif name.startswith('land'):
        size = 1 if name=='land1' else .91
        rub(0,.22,890,810,.34,grain=.4)
        for i,(s,h) in enumerate([(0,341),(.011,410),(.046,371),(.061,451)]):
            p = (-1)**i*.24
            ping(s/size,h*size,.72 if i%2==0 else .37,.087,p,'pulp')
            if not i%2: thump(s/size,.85,p)
        ping(.126/size,510*size,.21,.091,.08)
    elif name.startswith('charge'):
        tier = int(name[-1])
        key = (65,69,72)[tier-1]
        ping(0,611,.31,.056)
        slide(0,.09,[hz(key-5),hz(key-2),hz(key)],.41)
        voice(.027,'box',key,.126,1)
        voice(.058,'tin',key+12,.084,.29,.22)
        if tier>1: voice(.096,'wood',key+7,.073,.52,-.23)
        if tier==3: voice(.149,'tin',key+12,.105,.48,.19)
    elif name=='burst':
        ping(0,544,.43,.074)
        slide(0,.391,[213,340,479,510,547],.73,env=(.35,1,.61,.15,0),color=.73)
        for i in range(3):
            rub(.065*i,.44,799+755*i,510+210*i,.45/(1+.38*i),.22*(i-1),(.19,1,.69,.27,.08,0),.17)
        crumbs(.015,.19,13,.13,1650)
    elif name.startswith('bump'):
        i = int(name[-1])-1
        f = (351,305,388)[i]
        thump(0,.57)
        slide(0,.176,[f*1.3,f*.66,f*.72,f*1.06,f*1.18],1,
              env=(1,.84,.62,.31,0),color=.72)
        ping(.021+.007*i,467+i*43,.34,.07,.12,'pulp')
    elif name.startswith('wall'):
        size = 1 if name=='wall1' else .86
        # A pencil rocks back onto successive faces of its hexagonal shaft.
        thump(0,.52)
        for s,f,a,p in [(0,809,1,-.16),(.069,1153,.72,.16),(.149,728,.59,.13),
                        (.196,759,.36,.07),(.229,742,.23,.02)]:
            ping(s/size**.5,f*size,a,.118,p)
        slide(.045,.228,[416,260,409,374],.49,color=.55)
        rub(.014,.169,1900,910,.19,.22,grain=.38)
    elif name=='parcel':
        rub(0,.283,1980,1420,.63,-.11,(.33,1,.38,.91,.06,0),.82)
        crumbs(.001,.242,37,.61,2920)
        ping(.18,610,.65,.12,.2,'pulp')
        slide(.209,.171,[350,578,797],.75,.16,color=.53)
    elif name=='got':
        tune('box',[(0,69,.074,.85),(.058,74,.084,.95),(.123,81,.132,1)])
        voice(.126,'tin',77,.102,.51,-.23)
    elif name=='eraser':
        ping(0,390,.76,.074)
        slide(.008,.185,[449,717,572,332],.72,-.17,color=.59)
        for i in range(3):
            s = .154+i*.084
            rub(s,.151,987-105*i,352,.47,.13,grain=.57)
            slide(s,.114,[555-55*i,402-57*i,423-52*i],.55,.16,flutter=.09)
    elif name=='plane':
        crumbs(0,.098,11,.39)
        rub(0,.55,2300,1260,.28,-.19,(.63,.36,1,.68,.21,0))
        rub(.096,.48,1020,447,.38,.33,(.0,.26,1,.35,0))
        slide(.012,.532,[419,558,739,967,830,713],.46,.09,(.13,.46,.51,1,.27,0),.13)
    elif name=='note':
        rub(0,.099,1620,1380,.63)
        ping(0,283,1,.106,-.19,'pulp')
        crumbs(.009,.092,14,.46)
        rub(.081,.226,2330,1240,.21,.19,(.51,.22,.64,.09,0),.68)
        slide(.089,.201,[545,412,598,739,808],.59,.11,(.2,.51,1,.28,0),.52,.04)
    elif name=='ink':
        slide(0,.111,[764,385,240],.44,env=(.21,1,.69,0))
        slide(.073,.226,[161,198,397,630],1,env=(.68,1,.46,.04,0),color=.65)
        rub(.081,.347,526,375,.31,grain=.47)
        for i in range(7):
            f = U(390,960)
            slide(.12+i*.033,.069,[f,f*1.7],.33-i*.03,U(-.38,.38))
    elif name=='band':
        slide(0,.268,[239,257,385,519,592],.76,-.19,(.29,.59,.91,.96,0),.69,.027)
        rub(.011,.215,910,510,.16,-.12,grain=.61)
        ping(.238,513,.61,.079)
        slide(.236,.306,[696,230,379,182,310,213,269],1,.1,color=.91)
        rub(.231,.29,1620,1370,.25,.23)
    elif name=='clip':
        ping(0,1086,1,.23,-.17,'brass')
        ping(.053,1617,.71,.24,.11,'brass')
        for i in range(5): ping(.113+.031*i,632+i*97,.28,.048,.18)
        slide(.127,.36,[221,407,512,613],.77,env=(.24,.79,1,.29,0),color=.61)
        rub(.113,.36,1410,721,.18,.18,(0,1,.4,0))
    elif name=='bubble':
        rub(0,.39,2560,1310,.18,grain=.7)
        for i,f in enumerate([340,578,485,764,932]):
            slide(.059*i,.144,[f*.69,f,f*1.4],.83,(-1)**i*.2,(.23,1,.42,0),.36)
    elif name=='pop':
        rub(0,.157,2010,1440,.58)
        slide(0,.137,[910,271,160,129],1.32,color=.66)
        crumbs(.017,.138,14,.41,3110)
        for s,f in [(.087,1010),(.173,786),(.22,1342)]:
            slide(s,.088,[f,.51*f,.37*f],.49,U(-.37,.37))
    elif name=='key':
        for off,step,n in [(0,.042,6),(.309,.034,7)]:
            rub(off,.229,819,515,.26,grain=.76)
            for i in range(n):
                ping(off+i*step,709+39*i,.57+.14*(i%2),.058,.14,'brass')
                ping(off+i*step+.014,481,.48,.041,-.16)
            slide(off,.248,[247,321,389],.36,-.13,flutter=.024)
        ping(.56,1024,.9,.263,.1,'brass')
        tune('horn',[(.556,65,.09,.76),(.657,72,.154,1)])
        voice(.66,'box',77,.17,.81,.24)
    elif name=='hit':
        # A decelerating top, with a tiny impact on each turn.
        thump(0,.98)
        t = time(.559)
        turns = TAU*(11.5*t-7*t*t)
        p = phase(525-529*t+108*sin(turns))
        add(.0,sin(p+.61*sin(p))*(.75+.25*sin(turns))*curve(t,1,1,.93,.81,.36,0)*ramp(t,.002),1)
        for i,s in enumerate([0,.083,.181,.301,.468]):
            ping(s,701-71*i,.59,.096,(-1)**i*.26)
            rub(s,.106,1430-112*i,868,.31)
    elif name=='score':
        tune('mute',[(0,74,.069,1),(.12,70,.098,.9)])
        ping(0,713,.39,.063)
        voice(.126,'wood',58,.104,.61,.14)
    elif name=='pass':
        rub(0,.332,1490,775,.28,env=(.36,1,.24,0))
        slide(.012,.254,[392,493,684,698],.87,env=(.27,.51,1,.16,0),color=.19)
        voice(.099,'wood',77,.107,.62,.16)
    elif name in ('lap','last'):
        last = name=='last'
        ns = [72,74,77,81,79,84] if last else [72,74,77,81]
        times = [0,.092,.184,.337,.462,.559] if last else [0,.09,.188,.334]
        for i,(s,m) in enumerate(zip(times,ns)):
            voice(s,'box',m,.19 if m==ns[-1] else .072,1,.17)
            voice(s,'horn' if last else 'wood',m-12,.169 if m==ns[-1] else .067,.84,-.12)
        ping(.556 if last else .331,1047 if last else 880,.34,.29,.25,'brass')
        if last:
            for s in [0,.046,.092,.14,.46,.51,.56]:
                add(s,drum('snap',1),.29)
    elif name in ('win','done'):
        win = name=='win'
        unit = .126 if win else .127
        # An entire pit band fits in the matchbox at the finish line.
        ns = ([(0,60),(1,62),(2,65),(4,69),(6,67),(7,65),(8,70),(10,67),(11,64),
               (12,65),(13,69),(14,72),(15,77)] if win else
              [(0,69),(2.5,67),(3.5,65),(4.5,62),(5.5,60),(7,64),(8,65),(9,60)])
        for i,(u,m) in enumerate(ns):
            d = .28 if i==len(ns)-1 else (.165 if ns[i+1][0]-u>1 else .088)
            if win:
                voice(u*unit,'horn',m,d,.91,-.11)
                voice(u*unit,'box',m+12,d,.57,.25)
            else:
                # A lone comic scoop. The rest of the band comes in late.
                voice(u*unit,'mute' if u<5 else 'reed',m,d,.83,-.11)
                if u>0: voice(u*unit,'wood',m+12,d,.46,.25)
        changes = [(0,'F'),(4,'Dm'),(8,'Bb'),(10,'C'),(12,'F'),(15,'F6')] if win else [(2.5,'F6'),(4.5,'Gm'),(6,'C'),(8,'F6')]
        for u,ch in changes:
            root,*notes = CHORDS[ch]
            voice(u*unit,'bass',root,.225,.86)
            for j,m in enumerate(notes):
                voice(u*unit+j*.009,'felt',m,.27,.51,-.37+.27*j)
            if win: add(u*unit,drum('thud',0),.58)
        for u in ([2,6,9,10,11,13,14,15] if win else [2,6,9]):
            add(u*unit,drum('snap',u%5),.44,.16)
        if win:
            rub(1.485,.875,1840,1370,.24,.11,(.03,.29,.56,1,.81,.21,0),.42)
            crumbs(1.53,.73,69,.23)
            for i,m in enumerate([65,69,72,77,81,84]):
                f = hz(m)
                slide(1.72+U(0,.15),.494,[f*.78,f,f*1.005,f*.99],.19,U(-.56,.56),(.09,1,.7,0),.46,.009)
        else:
            slide(0,.279,[358,440,440,437,361],.67,-.13,(.52,1,.76,.51,0),.51)
            ping(.049,883,.48,.124,.24)
            slide(1.237,.276,[299,380,577],.53,.16,(.78,1,.29,0),.48)
            ping(1.423,680,.58,.158,.2)
    elif name=='join':
        ping(0,536,.62,.092,-.16)
        tune('reed',[(.012,65,.119,1),(.187,74,.165,.95)])
        voice(.19,'box',69,.202,.77,.26)
        voice(.212,'box',77,.158,.46,-.17)
    else:
        raise KeyError(name)
    # The desk reflection stays inside the cue. Never wrap a one-shot.
    for ch in (0,1):
        n = frames(.009+.004*ch)
        out[n:,ch] += .117*out[:-n,1-ch]
    t = time(duration)
    env = (ramp(t,.0012)*ramp(t[-1]-t,min(.05,duration*.125)))[:,None]
    # Remove residual DC under the envelope so both end samples stay zero.
    out -= (out*env).sum(axis=0)/env.sum()
    return out*env

@lru_cache(None)
def weighting(n):
    # Magnitude squared of the two BS.1770 K-weighting biquads at 44.1 kHz.
    z = exp(-1j*TAU*np.fft.rfftfreq(n))
    shelf = (1.53084123-2.650979995*z+1.16907908*z*z)/(1-1.66365511*z+.71259543*z*z)
    hp = (1-z)**2/(1-1.98916967*z+.98919904*z*z)
    return abs(shelf*hp)**2

def level(x):
    # Average power on overlapping, smoothly tapered blocks.
    n = 8192
    blocks = np.lib.stride_tricks.sliding_window_view(np.pad(x,((n//2,n),(0,0))),n,axis=0)[::n//2]
    w = sin(np.pi*np.arange(n)/n)
    power = abs(np.fft.rfft(blocks*w))**2
    return -.691+10*np.log10(np.sum(power*weighting(n))*2/(n*len(x)))

def master(x,target):
    x = x-np.mean(x,axis=0)
    x *= 10**((target-level(x))/20)
    # Round just the tips of the hardest knocks. Unity slope at the knee.
    a = np.abs(x)
    return np.sign(x)*np.where(a>.57,.57+.215*np.tanh((a-.57)/.215),a)

def main(folder):
    folder.mkdir(exist_ok=True,parents=True)
    for name in list(MUSIC)+list(CUES):
        if name in MUSIC:
            x = master(music(name),-18)
        else:
            x = master(effect(name),CUES[name][1])
        data = np.rint(x*32768).astype('<i2')
        with wave.open(str(folder/(name+'.wav')),'wb') as f:
            f.setparams((2,2,SR,len(data),'NONE','not compressed'))
            f.writeframes(data.tobytes())
        print(name,flush=True)
    (folder/'music.json').write_text(json.dumps(MUSIC,indent=2)+'\n')

if __name__=='__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
