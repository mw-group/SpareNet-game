#!/opt/homebrew/bin/python3
"""Here Comes the Rain. All times in seconds except the printed parts below."""
import json
import sys
import wave
from pathlib import Path
import numpy as np

SR = 44100
TAU = 2*np.pi
rng = np.random.default_rng(712053)
U = rng.uniform
OUT = Path(sys.argv[1] if len(sys.argv)>1 else 'out')
OUT.mkdir(exist_ok=True, parents=True)

def clock(length):
    return np.arange(round(SR*length))/SR

def ramp(x):
    x = np.clip(x, 0, 1)
    return x*x*(3-2*x)

def curve(t, *points):
    return np.interp(t, points[::2], points[1::2])

def phase(f):
    return np.cumsum(f)*(TAU/SR)

def pitch(n):
    return 440*2**((n-69)/12)

def colored(t, *bands):
    """Filter a new noise excitation, normalize to unit rms."""
    z = np.fft.rfft(rng.standard_normal(len(t)))
    z *= curve(np.fft.rfftfreq(len(t),1/SR),*bands)
    y = np.fft.irfft(z,len(t))
    return y/(np.std(y)+1e-10)

def air(t, center, width=0.8):
    return colored(t,0,0,center*(1-width),0,center,1,center*(1+width),0)

def flutter(t, speed):
    return np.interp(t, np.arange(int(t[-1]*speed)+2)/speed,
                     rng.standard_normal(int(t[-1]*speed)+2))

def modes(t, f, partials, decay, attack=.001, bend=0):
    p = TAU*f*(t + bend*.013*(1-np.exp(-t/.013)))
    y = np.zeros_like(t)
    for ratio, amp, sustain in partials:
        y += amp*np.sin(p*ratio+U(-.5,.5))*np.exp(-t/(decay*sustain))
    return y*ramp(t/attack)*ramp((t[-1]-t)/.012)

def room(t, side, long):
    # Sparse reflections from the nearby boards, followed by diffuse reverberation.
    rt = 1.29 if long else .48
    y = (air(t,1100,.96) + .38*air(t,3600,.98) + .09*air(t,7000,.85))
    y *= np.exp(-6.9*t/rt)*ramp((t-.023)/.045)*ramp((t[-1]-t)/.08)
    y *= .65/np.linalg.norm(y)
    for ms, offset, amp in [(13,2,.32),(21,-3,-.22),(33,4,.21),(47,-6,.16),(68,7,-.14)]:
        y[round(SR*(ms+side*offset)*.001)] += amp
    return y

class Scene:
    def __init__(self, sec, loop=False):
        self.loop = loop
        self.n = round(SR*sec)
        self.data = np.zeros((2,self.n))

    def add(self, start, y, volume=1., pan=0.):
        pos = round(start*SR)
        if self.loop:
            pos %= self.n
        for ch, sign in enumerate((-1,1)):
            gain = volume*np.sqrt(1+sign*pan)
            n = min(len(y),self.n-pos)
            if n>0:
                self.data[ch,pos:pos+n] += gain*y[:n]
            if self.loop and n<len(y):
                self.data[ch,:len(y)-n] += gain*y[n:]

    def finish(self, name, level, space=.16, deep=False):
        # A circular convolution also folds the late room sound into bar one.
        size = self.n if self.loop else 1 << (self.n+SR-1).bit_length()
        f = np.fft.rfftfreq(size,1/SR)
        eq = curve(f,0,0,24,0,43,.65 if deep else .18,70,.96,130,1,
                   1800,1,3600,.91,7000,.84,12500,.56,17800,0)
        for j in (0,1):
            h = room(clock(1.4 if self.loop else .54),2*j-1,self.loop)
            spec = np.fft.rfft(self.data[j],size)
            spec *= eq*(1+space*np.fft.rfft(h,size))
            self.data[j] = np.fft.irfft(spec,size)[:self.n]
        if not self.loop:
            t = clock(self.n/SR)
            self.data *= ramp(t/.0016)*ramp((t[-1]-t)/min(.035,t[-1]*.15))
        x = self.data
        if not np.isfinite(x).all() or not np.any(x): raise ValueError(name)
        # Approximate K weighting and integrate both channels over the asset.
        # Use full duration for one-shots shorter than a loudness meter block.
        k = f*f/(f*f+38**2)*np.sqrt((1+2.512*(f/1682)**4)/(1+(f/1682)**4))
        def power(a):
            return sum(2*np.sum(np.abs(np.fft.rfft(row,size)*k)**2)
                       for row in a)/(size*self.n)
        target = 10**((level+.691)/10)
        x *= np.sqrt(target/power(x))
        # Make space for coincident game events. Link both channels and
        # lower the gain around short peaks, with lookahead across loop cuts.
        headroom = .397 if self.loop else min(.323,3.05*10**(level/20))
        for _ in range(2):
            if np.max(np.abs(x))<=headroom*1.02: break
            hop = 147
            n = (self.n+hop-1)//hop
            peaks = np.maximum.reduceat(np.max(np.abs(x),axis=0),np.arange(n)*hop)
            gain = headroom/np.maximum(peaks,headroom)
            # Flat at each peak, cosine transitions into and out of it.
            control = np.ones(n)
            for shift in range(-4,10):
                width = 4 if shift<0 else 10
                alpha = .5+.5*np.cos(np.pi*max(0,abs(shift)-1)/(width-1))
                control = np.minimum(control,1-alpha*(1-np.roll(gain,shift)))
            x *= np.interp(np.arange(self.n)/hop-.5,np.arange(n),control,period=n)
            x *= np.sqrt(target/power(x))
        dither = rng.random(x.shape)-rng.random(x.shape)
        pcm = np.rint(32767*x+dither).astype('<i2')
        with wave.open(str(OUT/(name+'.wav')),'wb') as w:
            w.setparams((2,2,SR,0,'NONE',''))
            w.writeframes(pcm.T.tobytes())

# Chamber instruments. The string models separate soundboard impact, string
# stretching and the two decay rates of a unison pair under a felt hammer.
def string(voice, n, dur, pressure):
    f = pitch(n+U(-.021,.021))
    bass, piano = voice=='bass', voice=='felt'
    release = .62 if piano else .19 if bass else .26
    t = clock(dur+release)
    if piano:
        amps = [1,.56,.28,.26,.16,.073,.088,.064,.03,.035,.021,.016]
        life,stretch = 1.35*(262/f)**.42, .000115*(f/300)**.52
    elif bass:
        amps = [.86,.96,.56,.23,.31,.16,.135,.084,.055,.072,.03,.024]
        life,stretch = .41,.00016
    else:
        amps = [.92,.64,.43,.19,.13,.11,.054,.031,.047]
        life,stretch = .39*(330/f)**.27,.000067
    p = TAU*f*(t + (.000014 if piano else .00024)*(1-np.exp(-t/.022)))
    y = np.zeros_like(t)
    pick = U(.16,.23)
    for k,a in enumerate(amps,1):
        if f*k>10600: break
        ph = p*(k*np.sqrt(1+stretch*(k*k-1))) + U(-.9,.9)
        amp = a*(.68+.32*abs(np.sin(pick*np.pi*k)))*pressure**(.12*k)
        # Fixed resonances of the instrument body colour different pitches.
        hz = k*f
        if bass:
            amp *= .82+.42*np.exp(-((hz-196)/53)**2)+.34*np.exp(-((hz-424)/110)**2)
        elif not piano:
            amp *= .86+.37*np.exp(-((hz-390)/80)**2)+.32*np.exp(-((hz-1170)/245)**2)
        else:
            amp *= .91+.16*np.sin(hz*.021)**2+.14*np.exp(-((hz-2080)/750)**2)
        fall = life/(1+.20*(k-1)**1.45)
        tone = np.sin(ph)
        if piano:
            # Three slightly mistuned wires beat into a softer after-ring.
            spread = .00087+.00028*np.cos(n*1.33)
            tone = (.50*tone + .29*np.sin(ph*(1+spread)+.31)
                    + .21*np.sin(ph*(1-1.32*spread)-.26))
        y += amp*tone*(.74*np.exp(-t/fall)+.26*np.exp(-t/(fall*2.35)))
    y *= ramp(t/(.008 if piano else .004))*np.exp(-7*np.maximum(0,t-dur)/release)
    a = t[:min(len(t),5000)]
    thump = modes(a,105 if bass else 194,[(1,1,1),(1.63,.65,.6),(2.44,.3,.6)],.021)
    y[:len(a)] += (.17 if piano else .28)*thump
    y[:len(a)] += (.11*air(a,1250)+.062*air(a,3400))*np.exp(-a/.012)*ramp(a/.001)
    if not piano:
        # Fingertip sliding off a wound string, followed by the finger damping it.
        rasp = air(a,1720 if bass else 3150,.94)
        y[:len(a)] += .13*rasp*ramp(a/.0015)*np.exp(-a/.016)*(1+.4*np.sin(721*a))
        y[-len(a):] += .024*rasp*ramp(a/.004)*np.exp(-a/.018)
    return y*ramp((t[-1]-t)/.013)*(.78 if bass else 1)

def mallet(voice,n,dur,v):
    glass = voice=='bell'
    f = pitch(n+U(-.018,.018))
    t = clock(dur+(.64 if glass else .16))
    parts = ([(1,1,1),(1.002,.26,1.1),(2.01,.22,.38),(3.96,.14*v,.22),
              (5.38,.07,.1),(8.2,.025,.07)] if glass else
             [(1,1,1),(2.02,.18,.42),(3.97,.32*v,.17),(8.97,.081,.093)])
    y = modes(t,f,parts,.66 if glass else .175,.004)
    y += .12*air(t,1780 if glass else 970)*np.exp(-t/.009)*ramp(t/.0018)
    return y*np.exp(-6*np.maximum(0,t-dur)/(t[-1]-dur))

def wind(voice,n,dur,v):
    reed = voice=='reed'
    t = clock(dur+.11)
    # Slow pressure variations and embouchure settling at the start of a note.
    env = ramp(t/min(.073,dur*.27))*ramp((dur+.108-t)/.15)
    env *= (.90+.043*flutter(t,6))*(1-.18*t/t[-1]+.12*np.sin(np.pi*t/t[-1]))
    vib = np.sin(TAU*U(4.6,5.4)*t+U(0,6))*ramp(t/.38)
    f = pitch(n)
    p = phase(f*(1-.019*np.exp(-t/.037)+.0046*vib+.0020*flutter(t,12)-.005*ramp((t-dur)/.095)))
    y = np.zeros_like(t)
    for k,a in enumerate([1,.16,.47,.086,.19,.053,.077,.024,.032] if reed else
                         [1,.38,.116,.042,.025]):
        h = f*(k+1)
        form = (.88+.32*np.exp(-((h-1180)/450)**2))/(1+(h/3350)**3)
        y += a*form*np.sin((k+1)*p+k*.55)*(env*v)**(.25*k)
    breath = air(t,1850,.94)*.055 + air(t,4100)*.021
    breath += .075*air(t,2.01*f,.21)*(1+.3*np.sin(p))
    y += .041*np.sin(2*p+.8)*np.sin(p)*flutter(t,23)
    return (y+breath*(.65 if reed else 1.25)*(1+1.4*np.exp(-t/.077)))*env

def play(s, voice, n, start, dur, vol, pan=0):
    v = U(.93,1.045)
    fn = (wind if voice in ('reed','flute') else
          mallet if voice in ('bell','wood') else string)
    touch = v*np.clip(.76+.33*vol,.79,1.10)
    if voice=='felt': pan += (n-63)*.007
    s.add(start,fn(voice,n,dur,touch),vol*v,pan)

def brush(s, start, length, amp, pan, sweep=False):
    t = clock(length)
    y = .64*air(t,2320,.92)+.43*air(t,5530,.83)+.21*air(t,8600)
    if sweep:
        env = np.maximum(0,np.sin(np.pi*t/t[-1]))**1.35
    else:
        env = ramp(t/.002)*np.exp(-5*t/length)
        y += 1.2*air(t,430)
    s.add(start,y*env*(1+.14*flutter(t,65)),amp,pan)

def rain(s, level):
    # Rain through a closed window, with the occasional nearer drop on the pane.
    t = clock(s.n/SR)
    for side in (-1,1):
        mist = .53*air(t,730,.95)+.32*air(t,1940,.96)+.14*air(t,4350)
        s.add(0,mist*(1+.19*np.sin(TAU*3*t/t.size*SR+side)),level,side*.91)
    for _ in range(round(t[-1]*17)):
        a = clock(.095)
        f = U(420,1700)
        y = modes(a,f,[(1,1,1),(1.57,.44,.96),(2.71,.21,.62)],U(.006,.019),.001,.04)
        s.add(U(0,t[-1]),y,level*U(.5,3.3),U(-.94,.94))

# Bass, then the close harmony. Slash chords and chromatic inner parts lead
# into one another independently of the tune. Middle C is 60.
CHORDS = {
 'F':(41,57,60,62,67), 'FM':(41,57,60,64,67),'FE':(40,57,60,64,67),
 'FC':(36,53,57,62,65), 'A':(45,55,60,64,67), 'A7':(45,55,61,64,70),
 'AE':(40,55,58,61,64), 'D':(38,53,57,60,64), 'D7':(38,54,60,64,69),
 'Db9':(38,54,60,63,69), 'F7':(41,57,60,63,67), 'F7C':(36,57,60,63,67),
 'B':(34,53,57,62,65), 'BD':(38,53,58,62,69), 'Bm':(34,53,55,61,65),
 'BmD':(37,53,55,58,65), 'G':(43,53,58,62,69), 'G7':(43,53,59,62,69),
 'C':(36,52,58,62,67), 'CB':(34,52,55,60,64), 'Cs':(36,53,58,62,67),
 'Cm':(36,51,55,58,62), 'Eo':(40,55,58,62,67), 'FA':(45,53,60,64,67)
}

ATTIC = [
 ('F',    'C5 D5 A4 - G4 F4'), ('FE',  'E4 - . G4 A4 C5'),
 ('D',    'F5 - E5 D5 - A4'), ('F7C', 'C5 - - . A4 C5'),
 ('B',    'D5 - A4 - F4 G4'), ('BmD', 'Db5 - - Bb4 G4 .'),
 ('FC D7','A4 C5 - A4 F#4 -'),('G C', 'G4 - . . D4 E4'),
 ('G',    'F4 - A4 C5 Bb4 -'),('C',   'A4 G4 - E4 - .'),
 ('A',    '. E4 G4 B4 C5 -'), ('Db9', 'Eb5 - D5 C5 A4 -'),
 ('G',    'Bb4 - - A4 G4 D4'),('Bm',  'F4 G4 - Bb4 Db5 -'),
 ('A D',  'C5 - G4 A4 - F4'), ('G C', 'D4 - . G4 - .'),
 ('FM',   'C5 D5 A4 - G4 F4'),('AE',  'E4 - . A4 Bb4 C#5'),
 ('D',    'F5 - E5 D5 A4 .'), ('Cm F7','G4 - Bb4 A4 C5 -'),
 ('B',    'D5 F5 - D5 A4 F4'),('BmD', 'G4 - Db5 - Bb4 G4'),
 ('FC C', 'A4 - F4 G4 - E4'), ('F',   'F4 - - - . .')
]
ROOF = [
 ('F',    'C5 D5 - A4 . G4 F4 -'), ('FE', 'E4 - . G4 A4 - C5 .'),
 ('D',    'F5 - E5 D5 - . . A4'), ('F7C','C5 - - . . A4 Bb4 C5'),
 ('B',    'D5 - . A4 - F4 G4 -'), ('BmD','Db5 - . Bb4 G4 - . .'),
 ('FC D7','A4 . C5 - A4 . F#4 A4'),('G C','G4 - - . . . . F4'),
 ('B',    'A4 Bb4 D5 - . F5 - D5'),('CB', 'E5 - C5 . G4 - . .'),
 ('A',    '. E4 G4 - B4 C5 - E5'), ('Db9','Eb5 - D5 C5 - . A4 -'),
 ('G',    'Bb4 - . A4 G4 . D4 F4'),('C',  'A4 G4 - . . C5 - Bb4'),
 ('F',    'A4 - - G4 F4 - . .'),   ('Cm F7','. . G4 Bb4 A4 - C5 .'),
 ('B',    'D5 - - . . A4 C5 -'),   ('Bm', 'Db5 - Bb4 - . . . G4'),
 ('A',    'C5 - - . . G4 A4 -'),   ('D7', 'F#4 - - . A4 - . .'),
 ('G',    '. . D4 F4 A4 - G4 -'),  ('C',  'E4 - . . . G4 C5 -'),
 ('FM',   'A4 - - - . . . .'),     ('AE', '. . E4 A4 Bb4 - C#5 .'),
 ('D',    'D5 . A4 F4 - . D4 F4'), ('Eo A7','G4 . Bb4 . A4 - C#5 -'),
 ('D',    'F5 E5 D5 . . A4 C5 D5'),('Cm F7','Eb5 - C5 . A4 - - .'),
 ('B',    'F5 . D5 Bb4 - . A4 F4'),('BD', 'G4 . A4 Bb4 D5 - - .'),
 ('G7',   'B4 D5 - B4 . A4 G4 .'), ('Cs C','F4 - - . E4 . . .'),
 ('F',    'C5 D5 - A4 . G4 F4 -'), ('AE', 'E4 - . A4 Bb4 . C#5 -'),
 ('D',    'F5 - E5 D5 - A4 . .'),  ('Cm F7','G4 . Bb4 - A4 C5 - .'),
 ('B',    'D5 F5 - D5 . A4 F4 .'), ('BmD','G4 - . Db5 - Bb4 G4 .'),
 ('FC C', 'A4 . C5 A4 G4 - . E4'), ('F', 'F4 - - - . . . .')
]

def midi(token):
    return 12*(int(token[-1])+1)+'C D EF G A B'.index(token[0])+{'':0,'b':-1,'#':1}[token[1:-1]]

def score(name, part, bpm, meter):
    roof = meter==4
    beat = 60/bpm
    seconds = len(part)*meter*beat
    s = Scene(seconds,True)
    rain(s,.011 if roof else .026)
    # Each line is a bar of eighth notes. A dash ties, a dot breathes.
    def pos(step):
        return (step//2+(step%2)*((.584,.613,.568,.606,.592)[group] if roof else .522))*beat
    def phrase(notes, voice, gain, pan, octave=0, behind=0):
        notes = notes.split()
        assert len(notes)==meter*2
        for i,n in enumerate(notes):
            if n in ('.','-'): continue
            j = i+1
            while j<len(notes) and notes[j]=='-': j+=1
            dur = (pos(j)-pos(i))*(.91 if voice in ('reed','flute') else .82)
            accent = (1,.88,.98,.94,1.02,.87,.92,.92)[i]
            # Lean gently on a long note and release the ends of phrases.
            if j-i>=2: accent *= 1.034
            if j==len(notes) and i>0: accent *= .91
            if voice in ('flute','reed') and j<len(notes) and notes[j]!='.':
                dur += .038
            play(s,voice,midi(n)+octave,bar+pos(i)+behind+U(-.009,.009),
                 dur,gain*accent*intensity,pan)
    for b,(changes,tune) in enumerate(part):
        bar = b*meter*beat
        group = b//8
        k = b%8
        intensity = ((.97,1.04,.76,1.07,.96) if roof else (1,.89,1.04))[group]
        intensity *= (1.,.96,1.06,.94,1.05,.99,1.01,.85)[k]
        if roof:
            if b==23: intensity *= 1.19
            if b in (14,26): intensity *= .90
            if b==24: intensity *= .94
            lead = ('wood','reed','felt','pluck','reed')[group]
            if b in (4,5,6,7,30,31,36,37,38,39): lead='felt'
            phrase(tune,lead,1.05 if lead=='wood' else .76 if lead=='reed' else .88,
                   -.15 if lead in ('wood','pluck') else .13)
            if b in (0,2,24,25,26,28,32,34):
                phrase(tune,'pluck' if b<4 else 'wood',.35,.31,0,.013)
            if b in (14,22,36,39):
                phrase(tune,'bell',.19,-.32,12,.014)
        else:
            phrase(tune,'felt' if group!=1 else 'flute',.91 if group!=1 else .76,.07)
            if b in (0,4,16,18,20,23):
                phrase(tune,'bell',.21,-.27,12,.012)
        chords = [CHORDS[h] for h in changes.split()]
        span = meter*beat/len(chords)
        for i,notes in enumerate(chords):
            base = bar+i*span
            bass = notes[0]
            quiet = roof and group==2
            # Two-feel on the roof, broad dotted halves indoors.
            play(s,'bass',bass,base+U(-.006,.009),min(span*.82,beat*(1.1 if roof else 1.94)),
                 (.70 if roof else .58)*intensity,-.045)
            if len(chords)==1 and roof and (not quiet or k in (1,5)):
                alt = bass+(7 if bass<40 else -5)
                if changes in ('FE','F7C','CB','BmD','BD','AE'): alt = bass+12
                if k%4==2: alt = bass+12
                play(s,'bass',alt,bar+2*beat+U(0,.018),.67*beat,.54*intensity,-.04)
                if k in (1,3,6) and not quiet:
                    dest = CHORDS[part[(b+1)%len(part)][0].split()[0]][0]
                    play(s,'bass',dest+(1 if dest<40 else -1),bar+3.59*beat,.32*beat,.34*intensity,-.04)
            if not roof:
                comps = [(0,1.7,.26),(2,.81,.16)] if len(chords)==1 else [(0,1.33,.25)]
            elif quiet:
                comps = [(0,2.75,.24)]
            elif len(chords)==2:
                comps = [(.59,.68,.22)] if i==0 else [(0,1,.25)]
            else:
                comps = [[(.59,.85,.23),(2.6,.66,.22)],[(1,1.17,.26),(3,.5,.19)],
                         [(0,1.38,.25),(2.59,.88,.23)],[(1,.63,.24),(2,.79,.21)]][k%4]
            for off,length,amp in comps:
                instrument = 'pluck' if roof and group in (1,2,4) else 'felt'
                for j,n in enumerate(notes[1:]):
                    if j==3 and (off>0 or k%2): continue
                    play(s,instrument,n,base+off*beat+j*U(.006,.013)+U(-.004,.004),
                         beat*length,amp*intensity,-.34+j*.046)
            if not roof and len(chords)==1:
                for j in range(3):
                    play(s,'pluck',notes[[2,3,1][j]],base+beat*(.52+.5*j)+U(0,.02),
                         beat*.72,.22*intensity,.38)
        # Small answers in gaps, sometimes across a bar line.
        replies = roof_replies if roof else attic_replies
        if b in replies:
            voice,notes,amp = replies[b]
            phrase(notes,voice,amp,.34,0,.018)
        if roof and group!=2:
            for i in (1,3):
                brush(s,bar+i*beat+U(-.008,.012),.133,.077*intensity, .29)
            if k not in (0,4,7):
                brush(s,bar+pos(5),.082,.039,-.23)
            if k in (3,7):
                brush(s,bar+beat*3.08,.44,.038,-.28,True)
            if group in (1,3) or k in (2,6):
                for i in (0,2):
                    a = clock(.18)
                    s.add(bar+i*beat,modes(a,105,[(1,1,1),(1.82,.46,.55)],.047,.004,.45),.24)
        elif roof and b==23:
            brush(s,bar+beat*2.33,.82,.039,-.32,True)
        elif not roof and group!=1:
            brush(s,bar+beat*.76,beat*1.45,.020,.32,True)
    s.finish(name,-18,.255 if roof else .35)
    return dict(bpm=bpm,beats_per_bar=meter,bars=len(part),seconds=seconds)

attic_replies = {
 1:('reed','. . C4 - E4 G4',.32),3:('reed','. . A3 C4 Eb4 -',.38),
 5:('reed','. . F4 - Db4 -',.34),7:('bell','. D5 - C5 . .',.25),
 9:('felt','. . . . D5 E5',.45),11:('felt','. . . . F#4 A4',.37),
 13:('felt','Db4 - F4 - . .',.4),15:('felt','. G4 Bb4 - C5 .',.43),
 17:('flute','C#4 - E4 - G4 -',.32),19:('flute','. Eb4 - F4 - .',.32),
 21:('flute','F4 - - Db4 - .',.34),23:('bell','. . . A4 C5 .',.32)
}
roof_replies = {
 1:('reed','. . . . . G3 A3 C4',.45),3:('reed','. . A3 C4 Eb4 - . .',.46),
 5:('wood','. . . . . F4 Db4 Bb3',.61),7:('wood','. . . D4 E4 G4 . .',.58),
 9:('bell','. . . . . E5 D5 C5',.38),11:('felt','. . . . . F#4 . D4',.44),
 14:('wood','. . . . . C4 D4 F4',.63),15:('wood','G4 . . . . . . .',.54),
 16:('flute','. . F4 - - - . .',.36),17:('flute','. . . . F4 - G4 -',.38),
 19:('flute','. . D4 - - - C4 -',.33),22:('bell','. . . . C5 D5 A4 .',.43),
 24:('reed','. . . . . . A3 D4',.42),26:('reed','. . . F4 E4 D4 - .',.4),
 27:('reed','. . . . . F4 G4 A4',.45),29:('wood','. . . . . F4 D4 Bb3',.53),
 31:('wood','. . . . . G4 E4 C4',.62),33:('wood','. . E4 . . . A3 .',.52),
 35:('wood','. . . . . . C4 Eb4',.62),37:('reed','. F4 - . . Db4 - .',.39),
 39:('wood','. . . . C4 . F4 .',.45)
}

# Foley. The same little box, brass washer and pocket of air recur at
# different sizes throughout the interface and the gutter machinery.
def knock(s,at,f,gain,pan=0,life=.034):
    a = clock(5*life)
    y = modes(a,f,[(1,1,1),(1.58,.66,.71),(2.27,.34,.58),(3.82,.21,.32)],
              life,.0014,.087)
    y += .44*air(a,1670)*np.exp(-a/.006)*ramp(a/.0007)
    s.add(at,y,gain,pan)

def brass(s,at,f,gain,pan=0,life=.095):
    a = clock(5*life)
    y = modes(a,f,[(1,1,1),(1.006,.36,.83),(1.506,.48,.71),(2.34,.19,.42),
                   (3.17,.097,.28),(4.55,.052,.14)],life,.0023)
    s.add(at,y,gain,pan)

def bubble(s,at,f,gain,pan=0,life=.023,rise=.48):
    t = clock(life*5)
    # A shrinking air cavity rises in pitch as it releases.
    p = TAU*f*(t+rise*(t-life*(1-np.exp(-t/life))))
    y = (np.sin(p)+.23*np.sin(2*p+.38)*np.exp(-t/life)
         +.14*air(t,f*1.85))*np.exp(-t/life)*ramp(t/.0018)
    s.add(at,y*ramp((t[-1]-t)/.004),gain,pan)

def spray(s,at,length,amp,pan=0,count=26,scale=1):
    t = clock(length)
    y = (air(t,1150)+.64*air(t,2960)+.34*air(t,5100))
    y *= ramp(t/.006)*np.exp(-4*t/length)*ramp((t[-1]-t)/.015)
    s.add(at,y,amp*.27,pan)
    for _ in range(count):
        u = U(0,.87)
        bubble(s,at+length*u,U(480,2190)*scale,amp*U(.24,1)*(1-u),
               pan+U(-.32,.32),U(.004,.016),U(.1,.77))

def interface():
    s = Scene(.12)
    knock(s,0,545,1,0,.019)
    knock(s,.016,327,.53,.08,.016)
    s.finish('tap',-22.7,.11)
    s = Scene(.30)
    for i,f in enumerate((403,315)):
        a = clock(.167)
        p = phase(f*(1+.09*np.exp(-a/.023)-.083*a/.167))
        y = (np.sin(p)+.55*np.sin(2*p)+.46*np.sin(3*p+.18)+.17*np.sin(5*p))
        s.add(i*.119,y*ramp(a/.012)*ramp((.166-a)/.103),.64-.13*i)
        knock(s,i*.119,f*.71,.48)
        bubble(s,i*.119+.008,f*3.2,.37,.08,.019,-.35)
    s.finish('no',-17.9,.135)
    s = Scene(.45)
    knock(s,0,165,1,0,.062)
    knock(s,.042,276,.43,-.23)
    brush(s,.007,.195,.086,-.27,True)
    knock(s,.146,446,.79,.13)
    brass(s,.164,698,.35,.18,.06)
    s.finish('build',-20,.18)
    s = Scene(.9)
    knock(s,0,232,.96,0,.048)
    for j,n in enumerate((60,65,69,74,77)):
        at = [0,.087,.157,.244,.37][j]
        knock(s,at,305+j*59,.47,.08*j-.21,.023)
        play(s,'bell',n,at+.015,.29,.53+j*.056,.13*j-.28)
    brass(s,.394,1047,.33,-.26,.147)
    s.finish('upgrade',-18.7,.23)
    s = Scene(.6)
    knock(s,0,402,.81)
    brush(s,.008,.16,.14,.15,True)
    bubble(s,.053,490,.70,0,.049,-.60)
    knock(s,.156,202,.88,-.21)
    for at,f in ((.226,1175),(.32,880),(.346,1318)):
        brass(s,at,f,.55,.20,.081)
    s.finish('sell',-20,.17)
    s = Scene(.5)
    knock(s,0,207,1,0,.048)
    a = clock(.23)
    y = air(a,880)*.23 + air(a,1940)*.16
    s.add(.031,y*ramp(a/.022)*ramp((.23-a)/.05),.49)
    for j in range(6):
        knock(s,.026+j*.024+.002*j*j,321+24*j,.49,-.36+.12*j,.017)
    knock(s,.249,165,1.22,.26,.039)
    brass(s,.252,468,.38,.21,.05)
    spray(s,.254,.24,.36,.37)
    s.finish('gate',-20,.17)

def little_sounds():
    for j,f in enumerate([329,278,366,305]):
        s = Scene(.12)
        t = clock(.12)
        cloth = (.52*air(t,690)+.37*air(t,1460)+.16*air(t,3770))
        cloth *= ramp(t/.0016)*np.exp(-t/U(.014,.019))
        y = modes(t,f,[(1,1,1),(1.61,.61,.78),(2.18,.39,.73),(3.16,.22,.33)],
                  .019,.002,.21)
        s.add(0,y+cloth,1,U(-.18,.18))
        bubble(s,U(.009,.024),U(640,860),.31,U(-.2,.2),.009,.23)
        s.finish('hit'+str(j+1),-26.2+.22*(j%2),.08)
    for j,f in enumerate([519,451,564,483]):
        s = Scene(.25)
        spray(s,0,.097,.49,0,11)
        bubble(s,.002,f*.69,1,0,.026,.56)
        bubble(s,U(.042,.063),f*1.26,.76,U(-.17,.17),.031,U(.63,.94))
        bubble(s,U(.081,.106),f*1.89,.23,.24,.014,.52)
        s.finish('dry'+str(j+1),-24.6,.132)
    for j,n in enumerate((81,84,86)):
        s = Scene(.35)
        f = pitch(n)
        knock(s,0,f*.54,.38,-.14,.022)
        brass(s,.002,f,.76,-.12,.06)
        brass(s,.06+j*.006,f*1.5,.67,.12,.077)
        brass(s,.075+j*.006,f*.75,.29,.06,.073)
        s.finish('coin'+str(j+1),-25.1,.175)

def appliances():
    for j in range(2):
        s = Scene(.60)
        a = clock(.6)
        # The steam opens out into a higher band, with flecks of fire underneath.
        env = curve(a,0,0,.012,.34,.08+j*.038,1,.21,.76,.41,.34,.599,0)
        jet = .61*air(a,683+j*89,.94)+.42*air(a,1610)+.19*air(a,3320)
        jet += ramp(a/.32)*(.30*air(a,3330+j*350)+.19*air(a,5760))
        s.add(0,jet*env*(1+.11*flutter(a,33)))
        knock(s,0,211,1.17,-.02)
        for _ in range(25):
            at = U(0,.41)
            bubble(s,at,U(570,2120),U(.21,.89),U(-.5,.5),U(.0028,.007))
        s.finish('heat'+str(j+1),-24.9,.12)
        s = Scene(.7)
        a = clock(.7)
        env = curve(a,0,0,.031,.14,.155,1,.31+j*.04,.82,.58,.14,.70,0)
        blades = phase(curve(a,0,9,.125,19+j*3,.32,16,.68,6))
        windmill = phase(curve(a,0,154,.14,238+j*26,.29,204,.70,86))
        tone = np.sin(windmill)+.36*np.sin(2*windmill+.3)
        flow = .60*air(a,310)+.49*air(a,545)+.21*air(a,1260)+.08*air(a,2780)
        y = (flow+.32*tone)*env*(.82+.26*np.sin(blades)+.105*np.sin(2*blades+.3))
        for side in (-1,1):
            s.add(0,y*(.5+side*.33*np.tanh(8*(a-.234))),1,side*.83)
        knock(s,0,338,.81)
        s.finish('blow'+str(j+1),-23.2,.14)

def weather():
    s = Scene(.8)
    # Hollow descending minor third, then the leak lands in the pail.
    spray(s,0,.36,.58,0,36,.74)
    for i,n in enumerate((77,74)):
        at = i*.166
        f = pitch(n)
        brass(s,at,f,.75,0,.126)
        bubble(s,at,f*1.22,.89,0,.066,-.47)
    knock(s,.371,196,.84,.08,.072)
    brass(s,.369,302,.62,-.1,.15)
    spray(s,.365,.40,.72,0,39,.71)
    bubble(s,.568,491,.45,.21,.035,.56)
    s.finish('wet',-17.1,.215)
    s = Scene(2.2)
    a = clock(2.2)
    for side in (-1,1):
        hiss = air(a,603,.94)*.64+air(a,1570,.93)*.38+air(a,4150)*.21
        env = curve(a,0,0,.05,.09,.72,.29,1.24,1,1.34,.06,1.49,.03,1.59,.48,2.19,0)
        s.add(0,hiss*env*(1+.09*flutter(a,18)),.46,side*.73)
    # A gathering updraft, two pitched knocks on the gutter and a curtain of rain.
    p = phase(174+108*ramp(a/1.36))
    s.add(0,(np.sin(p)+.36*np.sin(p*2.01)+.26*np.sin(p*3))*ramp(a/1.22)*ramp((1.34-a)/.17),.25)
    bubble(s,0,498,.42,0,.074,.31)
    for at,f in ((1.32,392),(1.55,523)):
        brass(s,at,f,.94,0,.18)
        knock(s,at,f/2,1.16,0,.091)
    for _ in range(66):
        at = U(1.54,2.12)
        bubble(s,at,U(400,1800),U(.12,.38)*(2.18-at)*1.5,U(-.75,.75),U(.007,.033))
    s.finish('shower',-17.5,.27)
    s = Scene(2.4)
    for at,gain,pan in [(0,.73,.08),(.082,1,-.11),(.151,.55,.15),(.44,.55,.18),
                        (.78,.4,-.32),(1.22,.29,.22),(1.51,.19,-.2)]:
        a = clock(2.4-at)
        env = (ramp(a/(.003 if at<.1 else .041))*np.exp(-a/.39)
               *(1+.21*flutter(a,18)+.1*flutter(a,53)))
        roll = .76*air(a,89,.73)+.55*air(a,166)+.66*air(a,303)+.43*air(a,521)
        roll += (.67*air(a,837)+.39*air(a,1640)+.15*air(a,3570))*np.exp(-a/.14)
        s.add(at,2.8*np.tanh(roll*env/2.8),gain,pan)
    for side in (-1,1):
        a = clock(2.4)
        s.add(0,(air(a,114)+.69*air(a,399))*ramp(a/.29)*ramp((2.37-a)/1.85),.28,.83*side)
    s.finish('thunder',-15.8,.32,True)

def cat():
    s = Scene(.6)
    t = clock(.60)
    # Voiced source through moving nasal, open and rounded vowel resonances.
    f0 = curve(t,0,414,.051,469,.126,661,.18,704,.249,673,.325,625,
               .411,506,.521,371,.60,304)
    # A little pulse instability and a short register catch at the peak.
    f0 *= (1+.007*flutter(t,62)+.004*flutter(t,370)+.008*np.sin(TAU*21*t)
           -.027*np.exp(-((t-.114)/.011)**2))
    p = phase(f0)
    jaw = ramp((t-.042)/.142)*ramp((.52-t)/.223)
    f1 = 530+708*jaw
    f2 = curve(t,0,1770,.10,2860,.197,2290,.3,1970,.495,1010,.6,840)
    y = np.zeros_like(t)
    for k in range(1,19):
        hz = k*f0
        nasal = (1-jaw)*np.exp(-((hz-535)/307)**2)
        a = (.34+.73*nasal+1.6*np.exp(-((hz-f1)/385)**2)+
             1.9*np.exp(-((hz-f2)/374)**2)+.94*np.exp(-((hz-3920)/530)**2))
        y += a/k**1.16*np.sin(k*p+.41*np.sin(k*.7))
    env = curve(t,0,0,.018,.22,.062,.48,.132,.95,.225,1,.322,.83,.41,.69,.5,.42,.596,0)
    y += (.036+.028*jaw)*air(t,3250,.92)+.045*np.sin(p*.5)*flutter(t,35)
    y += .044*air(t,1430,.81)*ramp((t-.30)/.15)
    env *= (1-.16*np.exp(-((t-.115)/.009)**2))*(.84+.24*jaw)
    s.add(0,y*env*(1+.04*flutter(t,80)))
    brush(s,.303,.255,.075,-.35,True)
    spray(s,.433,.147,.13,.25,15)
    s.finish('meow',-19.3,.14)

def endings():
    s = Scene(3.2)
    brush(s,0,.52,.09,.25,True)
    for at,notes in [(0,[34,53,57,62]),(.49,[36,52,58,62]),(.89,[41,57,60,64]),
                     (1.43,[34,53,57,62]),(1.68,[36,52,58,62]),(1.93,[41,53,57,60,62,67])]:
        play(s,'bass',notes[0],at,.51,.84)
        for i,n in enumerate(notes[1:]):
            play(s,'felt',n,at+.018*i,.58 if at<1.9 else 1,.46,-.24+i*.08)
    for at,n,d in [(0,72,.18),(.19,74,.23),(.49,69,.2),(.72,67,.15),(.89,65,.32),
                   (1.24,69,.16),(1.43,74,.19),(1.68,76,.21),(1.93,77,.82)]:
        play(s,'flute',n,at,d,.85,.18)
        play(s,'bell',n,at,d+.13,.62,-.22)
    for i,n in enumerate((69,72,74,77,81,84,89)):
        play(s,'bell',n,1.925+i*.081,.34,.41-.03*i,.48-.134*i)
    s.finish('win',-16.2,.35)
    s = Scene(2.8)
    for at,chord in [(0,'D'),(.61,'G'),(.975,'C'),(1.43,'F')]:
        for i,n in enumerate(CHORDS[chord][:4]):
            play(s,'bass' if not i else 'felt',n,at+.019*i,.56,.68 if not i else .34,-.13)
    for at,n,d in [(0,72,.14),(.19,74,.26),(.61,69,.18),(.83,67,.13),
                   (.975,64,.26),(1.43,53,.50)]:
        play(s,'reed',n,at,d,.77,.06)
        play(s,'wood',n-12,at,d,.48,.24)
    for i,(at,f) in enumerate(((1.82,311),(2.098,237),(2.39,465))):
        bubble(s,at,f*1.37,.85,(-1)**i*.23,.046,.64)
        brass(s,at+.024,f,.45,.13,.109)
        spray(s,at,.15,.24,0,12)
    s.finish('lose',-16.9,.29)

if __name__=='__main__':
    info = {'attic':score('attic',ATTIC,86.4,3),'roof':score('roof',ROOF,120,4)}
    (OUT/'music.json').write_text(json.dumps(info,indent=2)+'\n')
    interface()
    little_sounds()
    appliances()
    weather()
    cat()
    endings()
