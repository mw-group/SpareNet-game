#!/opt/homebrew/bin/python3
"""Bathhouse Rally • The Last Bottle of Milk. All sources generated here."""
import sys
import wave
import json
import time
from pathlib import Path
from functools import lru_cache
import numpy as np

SR = 44100
TAU = np.pi * 2
SEED = 187917
rng = np.random.default_rng(SEED)
sin, exp = np.sin, np.exp
u = lambda a,b: rng.uniform(a,b)
db = lambda x: 10.**(x/20.)
hz = lambda n: 440*2**((n-69)/12)
frames = lambda s: int(round(s*SR))
clock = lambda s: np.arange(frames(s))/SR
stereo = lambda s: np.zeros((frames(s),2))
rise = lambda t,a: np.sin(np.clip(t/a,0,1)*np.pi*.5)**2
def taper(y, sec=.012):
    n = min(len(y),frames(sec))
    y[-n:] *= rise(np.arange(n)[::-1],n)
    return y

def add(buf, when, y, gain=1., pan=0., wrap=False):
    i = frames(when)
    if wrap:
        i %= len(buf)
    elif i < 0:
        y, i = y[-i:], 0
    if i >= len(buf) or len(y)==0:
        return
    pos = gain*np.sqrt([1-pan,1+pan])
    a = y[:,None]*pos if y.ndim==1 else y*pos
    n = min(len(a),len(buf)-i)
    buf[i:i+n] += a[:n]
    if wrap and n<len(a):
        buf[:len(a)-n] += a[n:]

# All noise is shaped at the source. The band edges are half power points.
def band(n,lo,hi):
    f = np.fft.rfftfreq(n,1/SR)
    w = np.fft.rfft(rng.normal(size=n))
    w *= ((1+(lo/(f+1))**6)*(1+(f/hi)**8))**-.5
    a = np.fft.irfft(w,n=n)
    return a/np.std(a)

def sweep(t,f0,f1,width,rate=1.):
    # A moving noisy resonance, made by translating quadrature noise.
    ph = TAU*(f0*t+(f1-f0)*t*(t/t[-1])**rate/(rate+1))
    return sin(ph)*band(len(t),0,width)+np.cos(ph)*band(len(t),0,width)

def room(seconds, bright, size=1.):
    # Painted plaster, cedar beams and diffuse, high-frequency-absorbing wood.
    t = clock(seconds)
    ir = np.empty((len(t),2))
    for c in range(2):
        y = band(len(t),180,bright)*exp(-7*t/seconds)
        y += .6*band(len(t),700,7000)*exp(-15*t/seconds)
        y *= rise(t-.011*size,.021*size)
        y *= (.54 if seconds>.3 else .71)/np.linalg.norm(y)
        for delay,amp in zip([.007,.012,.017,.023,.031,.038,.053],
                             [.52,-.41,.34,.29,-.26,.22,-.18]):
            i = frames((delay+u(-.002,.002))*size)
            y[i:i+4] += amp*.74*np.array([.23,.5,.47,.28])
        ir[:,c] = y
    return ir

def wet(x,ir,wrap):
    n = 1 << (len(x)+len(ir)-2).bit_length()
    y = np.empty_like(x)
    for c in (0,1):
        sig = .69*x[:,c]+.31*x[:,1-c]
        tail = np.fft.irfft(np.fft.rfft(sig,n)*np.fft.rfft(ir[:,c],n))
        y[:,c] = tail[:len(x)]
        if wrap:
            y[:len(ir),c] += tail[len(x):len(x)+len(ir)]
    return y

def peak(x):
    return np.max(np.abs(x))

def write(path,name,x):
    a = np.clip(np.rint(x*32767),-32767,32767).astype('<i2')
    with wave.open(str(path/(name+'.wav')),'wb') as file:
        file.setparams((2,2,SR,0,'NONE',''))
        file.writeframes(a.tobytes())

# Impact modes are (frequency, initial amplitude, time to 1/e in milliseconds).
# The very short initial pitch relaxation models unloading the ball.
def knock(sec,modes,scale=1,drop=.07,atk=.00038,spread=.017):
    t = clock(sec)
    y = np.zeros(len(t))
    for f,a,d in modes:
        v = f*scale*u(1-spread,1+spread)
        phase = TAU*v*(t+.004*drop*(1-exp(-t/.004)))+u(-1.8,1.8)
        y += a*u(.89,1.11)*sin(phase)*exp(-t*(1000/d))
    return taper(y*rise(t,atk))

def puff(sec,lo,hi,attack,decay):
    t = clock(sec)
    return taper(band(len(t),lo,hi)*rise(t,attack)*exp(-t/decay))

def ball(board=False,pitch=1,cut=1):
    t = clock(.128)
    if board:
        modes = [(327,.21,18),(577,.26,11),(912,.11,7),(1690,.64,9),
                 (2240,.91,12),(3460,.37,6),(4880,.36,4),(7010,.11,2.4)]
    else:
        modes = [(398,.28,17),(612,.47,11),(982,1,17),(1280,.49,10),
                 (1920,.29,6),(2710,.36,5),(4350,.42,4),(6390,.18,2)]
    a = knock(t.size/SR,modes,pitch,.046 if board else .095,.00022)
    a += .43*puff(.128,1100,7800,.00018,.0021)
    a += .24*puff(.128,300,2600,.00029,.007)
    a *= exp(-t*35*(1/cut-1))
    return np.tanh(a*.91)

def air(sec,low,top,at):
    t = clock(sec)
    x = sweep(t,top,low,low*.78)+.38*band(len(t),180,3700)
    return x*rise(t,at)*rise(sec-t,sec-at)

def clap():
    t = clock(.147)
    y = np.zeros(len(t))
    for delay,g in [(0,1),(u(.002,.006),.81),(u(.007,.013),.5)]:
        a = t-delay
        y += g*band(len(t),u(380,740),u(2000,4700))*rise(a,.00055)*exp(-a/u(.007,.015))
    y += knock(.147,[(640,.52,7),(1085,.56,10),(1630,.41,6)],u(.77,1.24))
    return np.tanh(y*.62)

def laugh(base,length,smile):
    # Aspirated onset, a voiced vowel and breath. Move the jaw on every pulse.
    t = clock(length)
    p = t/length
    f = base*(1+.28*sin(p*4.75-.4)-.12*p+.018*sin(57*t))
    phase = TAU*np.cumsum(f*(1+.007*band(len(t),10,94)))/SR
    jaw = sin(np.pi*p)**.78
    scale = (base/224)**.28
    v1 = scale*(450+310*jaw)
    v2 = scale*(1270+smile*390+150*jaw)
    v3 = scale*(2450+smile*290)
    y = np.zeros(len(t))
    for k in range(1,int(4500/base)+1):
        q = f*k
        a = (.21+1.35*exp(-((q-v1)/155)**2)+1.21*exp(-((q-v2)/205)**2)
             +.76*exp(-((q-v3)/330)**2))/(k**1.03)
        y += a*sin(phase*k+.16*k)
    y *= rise(p-.09,.21)*rise(1-p,.48)
    y += (.24*band(len(t),740,3100)+.16*band(len(t),410,1120))*exp(-3.3*p)
    return y*jaw

def crowd(x,start=0,gain=1):
    for j,(pitch,offset,pan,speed,count) in enumerate([
        (201,.069,-.38,.196,4),(333,.137,.34,.156,5),
        (265,.307,-.13,.174,4),(147,.253,.51,.219,4)]):
        at = start+offset
        for k in range(count):
            laugh_note = laugh(pitch*u(.91,1.07)*(1+.10*sin(1.76*k+j)-.048*k),speed*u(.73,.95),j%2)
            add(x,at,laugh_note,gain*.94*(1-.13*k),pan)
            at += speed*u(.93,1.13)
    for j in range(6):
        at = start+(.0 if j==0 else u(.01,.32))
        pan = u(-.73,.73)
        while at < start+1.17:
            add(x,at,clap(),gain*u(.36,.69)*min(1,(start+1.38-at)*2.4),pan)
            at += u(.186,.31)

def effects(path):
    short = room(.21,3900,.63)
    hall = room(.72,3200)
    def save(name,x,level,send=.09,drive=1.14):
        x += send*wet(x,short if len(x)<SR*.6 else hall,False)
        x = np.tanh(x*(drive/peak(x)))
        x *= db(level)/peak(x)
        x[:12] *= rise(np.arange(12),11)[:,None]
        n = min(len(x)//7,frames(.068))
        x[-n:] *= rise(np.arange(n)[::-1],n)[:,None]
        write(path,name,x)
    x = stereo(.12)
    add(x,0,knock(.12,[(741,.76,12),(1490,.93,15),(3190,.25,6)],drop=-.14))
    add(x,.01,.29*puff(.095,630,6200,.0007,.005))
    save('tap',x,-16)
    for i,r in enumerate([1,.955,1.063,1.024],1):
        x = stereo(.16)
        add(x,0,ball(False,r,u(.9,1.14)))
        save('hit'+str(i),x,-9.45,.11)
        x = stereo(.14)
        add(x,0,ball(True,2-r,u(.9,1.14)))
        save('bounce'+str(i),x,-10.45,.076,1.31)
        x = stereo(.14)
        add(x,0,puff(.14,410,2350,.004,.031),.38)
        for a,g in [(0,.74),(u(.029,.052),1.)]:
            add(x,a,knock(.098,[(178,.67,17),(327,.8,12),(740,.34,9),(1460,.24,5)],u(.86,1.09)),g)
        save('step'+str(i),x,-23,.14)
    for i,r in enumerate([.94,1.035,.99],1):
        x = stereo(.22)
        add(x,0,ball(False,r,.82),1.15)
        t = clock(.176)
        hiss = sweep(t,3900*r,1070*r,930,.6)*.49+.35*band(len(t),2640,7500)
        add(x,.001,hiss*rise(t,.009)*exp(-t/.037)*(1+.15*sin(595*t)),.75)
        add(x,.009,air(.143,530,1670,.031),.083)
        save('brush'+str(i),x,-10.6,.092,1.71)
    for i,side in enumerate([1,-1],1):
        x = stereo(.45)
        add(x,0,ball(False,1.08+side*.04),1.65)
        add(x,.001,knock(.24,[(172,.78,47),(308,.57,28),(667,.75,18),(1770,.43,13),(3360,.5,8)],1+.06*side,.42))
        add(x,.002,puff(.18,760,5100,.0005,.011),.76)
        add(x,.008,air(.224,210,1750,.026),.31,side*.32)
        add(x,.044,air(.27,145,660,.012),.18,-side*.24)
        save('smash'+str(i),x,-2.35,.235,1.91 if i==1 else 1.63)
        x = stereo(.35)
        add(x,0,puff(.184,640,3900,.002,.034),.48)
        add(x,0,knock(.23,[(249,.7,38),(513,.82,31),(741,.32,23),(1160,.27,22)],1+.08*side,.25))
        for a in [.012,.032,.065,.102]:
            add(x,a,puff(.09,300,2460,.002,.012),.31*(1-6*a))
        add(x,.187+side*.025,ball(True,.87,.63),.51)
        save('net'+str(i),x,-10.6,.12,1.25 if i==1 else 1.73)
        x = stereo(.9)
        for j,a in enumerate([0,.278,.474,.611,.707,.774,.821,.854]):
            add(x,a*(.96+.04*side),ball(True,u(.83,.91),.86),1.06*.734**j,side*(a-.19))
            add(x,a*(.96+.04*side),knock(.13,[(195,.6,25),(394,.58,19),(638,.18,10)],u(.93,1.12)),.79*.738**j,side*(a-.19))
        save('floor'+str(i),x,-10.1,.16,1.45)
    x = stereo(.3)
    add(x,0,ball(True,1.12))
    add(x,.016,knock(.264,[(1330,.6,25),(3120,.72,34),(4670,.34,8)],drop=-.19),.77,.26)
    save('edge',x,-6.7,.19)
    x = stereo(.25)
    add(x,0,air(.246,191,1200,.086),.57,-.31)
    add(x,.014,air(.205,470,2490,.063),.42,.32)
    add(x,0,puff(.11,380,2100,.003,.028),.089)
    save('whoosh',x,-12.7,.09)
    x = stereo(.35)
    add(x,0,knock(.114,[(371,.52,13),(970,.3,6),(2380,.32,4)],drop=.15))
    t = clock(.35)
    add(x,0,(sweep(t,480,2430,405,.65)+.35*band(len(t),1600,4800))*rise(t,.045)*rise(.35-t,.29),.136)
    save('toss',x,-16.3,.12)
    for i,note in enumerate([86,90,88],1):
        x = stereo(.4)
        for d,k,g,p in [(0,note,1,-.14),(.057,note+7,.52,.27)]:
            add(x,d,knock(.35,[(hz(k),1,67),(2.007*hz(k),.47,48),(3.94*hz(k),.18,32)],drop=-.07,atk=.013,spread=.0014),g,p)
        save('perfect'+str(i),x,-18.4,.23)
    x = stereo(1.4)
    crowd(x)
    save('rally',x,-5.4,.4,1.6)
    cues(save)

# A small pit band. String and tine attacks are reusable, but the wind players
# get a new breath, pitch contour and articulation for each note.
@lru_cache(maxsize=384)
def string(kind,midi,touch):
    # Partial strengths, fundamental decay time, increasing damping with
    # harmonic number, attack time, and stiffness of the string or tine.
    amps,decay,damping,attack,inh = {
        'bass': ([1,.74,.39,.21,.15,.13,.055,.063,.04],.66,.37,.008,.000074),
        'lute': ([1,.58,.23,.28,.23,.065,.13,.077,.063,.072,.026,.03],.52,.24,.004,.00013),
        'silk': ([1,.68,.45,.19,.08,.24,.15,.085,.11,.07,.042],.71,.26,.003,.00024),
        'keys': ([1,.38,.105,.037,.026],1.17,.89,.018,.00011),
        'bell': ([1,.16,.06],.88,.25,.009,.00006),
        'felt': ([1,.41,.21,.18,.09,.047,.055,.031],.85,.4,.009,.000095)
    }[kind]
    f = hz(midi)
    decay *= (220/f)**.16 if kind!='bass' else 1
    t = clock(min(3.3,5*decay))
    y = np.zeros_like(t)
    bend = {'silk':.041,'bass':.017,'lute':.014}.get(kind,.003)
    ph = TAU*f*(t+.021*bend*(1-exp(-t/.021)))
    if kind=='silk':
        ph += .002*f*rise(t-.12,.21)*sin(TAU*5.2*t)
    for i,a in enumerate(amps,1):
        r = [1,3.993,9.87][i-1] if kind=='bell' else i*np.sqrt(1+inh*(i*i-1))
        if f*r>11500:
            continue
        vol = a*(1+touch*.061*(i-1))/(1+(f*r/4600)**2)
        if kind in ('lute','silk','bass'):
            vol *= .86+.25*sin(i*(.76+.24*touch))
        tone = sin(ph*r+u(-.6,.6))
        if kind in ('felt','silk'):
            tone = .72*tone+.31*sin(ph*r*(1.0018+.00045*touch)+.3)
        y += vol*tone*exp(-t*(1+(i-1)*damping)/decay)
    if kind=='keys':
        y += .105*sin(ph*6.95)*exp(-t/.118)
        y *= 1+.058*sin(t*TAU*4.4)
    if kind=='bell':
        y *= 1+.11*sin(t*TAU*3.65)
        y += .23*sin(ph*1.003)*exp(-t/.31)
    y *= rise(t,attack)
    length = .117
    n = frames(length)
    y[:n] += puff(length,360,3400,attack*.46,.015)*(
        .104 if kind in ('silk','lute') else .052 if kind in ('bass','felt') else .016)
    return taper(y,.09)

def wind(kind,midi,sec,scoop):
    t = clock(sec+.09)
    f = hz(midi)
    vib = sin(TAU*u(4.7,5.72)*t+u(0,3)+.28*sin(17*t))
    breath = .92+.054*vib+.039*band(len(t),1,10)
    emb = (1+scoop*exp(-t/.033)+.0054*vib*rise(t-.043,.22)
           +.0014*band(len(t),1,17)-.015*rise(t-sec+.039,.118))
    ph = TAU*f*np.cumsum(emb)/SR
    reed = kind=='reed'
    amps = [1,.53,.35,.22,.16,.104,.072,.05,.036,.025] if reed else [1,.31,.115,.078,.034,.018]
    y = np.zeros_like(t)
    for i,a in enumerate(amps,1):
        formant = .72+.49*np.exp(-((f*i-1150)/620)**2)
        y += a*formant*sin(i*ph+.35*i**1.5)*(.66+.34*rise(t,.032+i*.004))
    if reed:
        y += .19*sin(ph*.996)+.078*sin(ph*1.992)
    noise = .74*band(len(t),620,3200)+.38*band(len(t),2800,7000)
    y *= rise(t,.021 if reed else .037)
    y += noise*(.024 if reed else .066)*(.69+.6*sin(ph)+1.41*exp(-t/.047))
    return y*breath*rise(t,.007)*rise(t[-1]-t,.107)*(.82+.18*exp(-t/.081))

def note(kind,midi,dur,bend=None):
    if kind in ('reed','flute'):
        return wind(kind,midi,dur,u(-.046,-.009) if bend is None else bend)
    if kind=='pad':
        t = clock(dur+.46)
        ph = TAU*hz(midi)*t
        y = .5*sin(ph+sin(t*4)*.28)+.37*sin(ph*1.003)+.33*sin(ph*.996+.8)
        y += .22*sin(2*ph)+.114*sin(3.004*ph)+.04*band(len(t),230,1360)
        return y*rise(t,.31)*rise(t[-1]-t,.57)
    rel = {'bass':.066,'keys':.23,'bell':.52,'silk':.19}.get(kind,.104)
    return taper(string(kind,midi,int(rng.integers(-1,2)))[:frames(dur+rel)].copy(),rel)

def drum(kind):
    if kind=='skin':
        return knock(.35,[(86,1,73),(142,.51,51),(204,.25,35),(425,.106,23)],u(.98,1.04),.68,.004)
    if kind=='rim':
        return knock(.173,[(346,.72,22),(580,.45,15),(940,.17,10)],u(.93,1.06),.24,.003)+.34*puff(.173,730,2800,.002,.019)
    if kind=='sand':
        return puff(.142,3800,8400,u(.009,.024),u(.025,.043))
    if kind=='brush':
        return puff(.33,1100,5100,.018,.058)+.56*puff(.33,380,1560,.008,.045)
    return air(.38,880,4400,.233)

def cues(save):
    # Melodic punctuation shares the title's sixth chord and little upturn.
    for name,seconds,level,score in [
        ('point',.8,-6.1,[(0,66),(.094,69),(.189,71),(.32,78)]),
        ('lost',.7,-8.2,[(0,69),(.147,66),(.284,64)]),
        ('win',3,-2.65,[(0,66),(.23,69),(.352,71),(.60,69),(.798,76),
                       (.954,78),(1.23,81),(1.374,83),(1.695,81)]),
        ('end',2.2,-3.75,[(0,69),(.215,66),(.35,64),(.612,62),(.97,59),
                          (1.147,62),(1.391,64)])]:
        x = stereo(seconds)
        short = seconds<1
        up = name in ('point','win')
        for i,(at,m) in enumerate(score):
            dur = score[i+1][0]-at if i<len(score)-1 else (seconds-at)*.63
            add(x,at,note('silk' if up else 'lute',m,dur*1.54),.74,-.19)
            add(x,at+.009,note('bell' if up else 'keys',m+(12 if short and not up else 0),dur),.44,.31)
            if not short:
                add(x,at+.004,note('reed' if up else 'flute',m,min(.62,dur*.76)),.64,.12)
        if short:
            at = score[-1][0]
            for m in ([50,57,66,71] if up else [50,57,62]):
                add(x,at,note('felt',m,.303),.31)
        else:
            block = ([(0,[38,57,62,66]),(.60,[43,59,62,67]),(.954,[45,55,61,64]),
                      (1.23,[45,55,59,64]),(1.695,[38,57,62,66,71])] if up else
                     [(0,[43,59,62,66]),(.612,[45,55,59,64]),(.97,[38,57,62,66,71])])
            for at,chord in block:
                add(x,at,note('bass',chord[0],.31),.82)
                for i,m in enumerate(chord[1:]):
                    add(x,at+i*.016,note('felt',m,.47),.55,(-1)**i*.42)
                add(x,at,drum('skin'),.49)
            if up:
                crowd(x,1.63,.62)
                add(x,1.36,drum('swish'),.174)
            else:
                add(x,1.63,note('bell',81,.24),.33,.44)
        # Let the buttons of the phrase lift before the room dies away.
        x *= rise(seconds-clock(seconds),.18 if short else .47)[:,None]
        save(name,x,level,.23 if short else .32,1.34)
    x = stereo(1.2)
    for at,m in [(0,47),(.269,47),(.71,54)]:
        add(x,at,drum('skin'),1.06)
        add(x,at,note('felt',m,.34),.86)
        add(x,at,note('silk',m+12,.19),.59,.21)
    t = clock(.94)
    add(x,0,sweep(t,270,1560,380)*rise(t,.74)*rise(.94-t,.26),.23,-.2)
    for m in [61,64,66,73]:
        add(x,.018,note('pad',m,.51),.31,u(-.36,.36))
    add(x,.713,note('bell',78,.236),.64)
    save('match',x,-4.2,.25,1.46)

# The charts use D major key signature, capital D = D4, lower case d = D5.
# Each cell lasts an eighth note. '-' ties, '.' leaves air, '/' splits a cell.
# F# A B (hold) A, then a skip down to E is the house call.
def pitch(token):
    n = {'C':1,'D':2,'E':4,'F':6,'G':7,'A':9,'B':11}[token[0].upper()]
    return 60+n+12*(token[0].islower()-token.count(','))+token.count('#')-token.count('=')

# The bass can move independently of these four-note right-hand voicings.
changes = {
    'D': (38,[54,57,59,64]), 'D/F': (42,[54,57,62,64]),
    'D/A': (45,[54,59,62,64]), 'D7':(38,[54,60,64,69]),
    'B': (47,[54,57,62,66]), 'B7':(47,[57,61,63,66]),
    'B/A': (45,[54,57,59,62]), 'Bm9':(35,[50,54,57,61]),
    'E': (40,[55,59,62,66]), 'E7': (40,[56,59,62,66]),
    'F': (42,[52,57,61,66]), 'F7': (42,[52,58,61,66]),
    'G': (43,[54,59,62,69]), 'Gm':(43,[52,58,62,67]),
    'Em7': (40,[52,55,59,62]),
    'A': (45,[55,59,61,64]), 'As': (45,[55,59,62,64]),
    'A/C': (37,[55,57,61,64]), 'Am': (45,[55,60,64,69]),
    'C': (36,[52,55,59,62]),
    'Fs': (42,[52,59,61,66])
}

lobby = [
    ('D',    'F . A B - A . E'),
    ('B',    'F - - E D - . A,'),
    ('G',    'B, D . F - E D .'),
    ('As A', 'E - - . . A, D E'),
    ('D',    'F . A B - A . d'),
    ('F7',   'c - A# . F - . E'),
    ('G Gm', 'D - B, D - A#, D .'),
    ('As A', 'A, - - . . A B c'),
    ('F',    'e - - c A . F .'),
    ('B7',   'D# - F A - F D# .'),
    ('Em7',  'G - - F E . D B,'),
    ('As A', 'D - E - . . . A'),
    ('Am D7','c= - B A . F A c='),
    ('G Gm', 'B - A . A# - G .'),
    ('D/A B','F - . A E - D -'),
    ('E A',  'B, D E . . A, D/E F'),
    ('D',    'F . A B - A . E'),
    ('B',    'F - - E D - . A,'),
    ('E',    'B, D . F - G/F E .'),
    ('A',    'E - - . . A B c'),
    ('G',    'd . A B - A . F'),
    ('D/F B','E F - D B, - . D'),
    ('Em7 A','G - F . E . A, C'),
    ('D A',  'D - - . . . . .')
]
warm = [
    ('D',    'F . A B - A . E'),
    ('B',    'F - . E D - . .'),
    ('E',    '. B, D . F - E D'),
    ('A',    'E - - . . . . .'),
    ('F',    'A . F E - . C E'),
    ('B7',   'F - . A - F D# .'),
    ('Em7 A','E - G . F E - C'),
    ('D',    'D - - - . . . .'),
    ('G',    '. . B d - B . A'),
    ('D/F',  'A - . F . E D .'),
    ('Em7',  'G . F E - D . B,'),
    ('As A', 'D - E - - . . .'),
    ('F B',  'F - A . B - . A'),
    ('E7',   'G# - . E - . F E'),
    ('G Gm', 'D - . B, A#, - D .'),
    ('As A', 'E - - . . . . .'),
    ('B',    'D . F A - F . D'),
    ('F',    'C - - . . C E .'),
    ('G',    'D - B, . A, - . B,'),
    ('D',    'F - - . . . . .'),
    ('Am D7','E . G A - . c= .'),
    ('G',    'B - A . G - . .'),
    ('E7',   '. G# A B - . F .'),
    ('As A', 'E - - - . . . .'),
    ('D',    'F . A B - A . E'),
    ('B',    'F - - E D - . A,'),
    ('E',    'B, D . F - G F .'),
    ('A',    'E - - . . . . .'),
    ('G',    'B - A . . F A .'),
    ('D/F B','F - . E D - . .'),
    ('Em7 A','G - F . E - . C'),
    ('D D7', 'D - - . . . . .'),
    ('G',    '. . B, D - E . F'),
    ('Gm',   'G - . D - A#, . .'),
    ('D/A B','A, - D . F - E D'),
    ('E A',  'B, - - . . . . .')
]
deep = [
    ('Bm9',  'F . A B - - A .'),
    ('B/A',  'E - F - - . . .'),
    ('G',    '. D - B, . F - E'),
    ('Fs F7','C - - - . . . .'),
    ('B',    '. . D F - A F .'),
    ('D/A',  'E - - D . A, . .'),
    ('Em7',  'B, - D . G - F .'),
    ('Fs F7','E - - . C - . .'),
    ('G',    'B - - A . F . .'),
    ('A',    '. E - . C E - .'),
    ('F',    'A - - F - E . C'),
    ('B',    'D - - - . . . .'),
    ('G',    'B, - D E - D . F'),
    ('Em7',  'G - - . E . D .'),
    ('Fs',   '. F - B, - - . C'),
    ('F7',   'A#, - - . . . . .'),
    ('Bm9',  'F . A B - A . E'),
    ('A/C',  'F - - E C - . .'),
    ('D',    'D . E F - . A .'),
    ('D7',   'c= - - A . . . .'),
    ('G',    'B - F . D - . .'),
    ('C',    'E - G . B - A .'),
    ('Em7',  'G - - . F E . D'),
    ('Fs F7','C - - - . . . .'),
    ('B',    '. D F A - F . E'),
    ('B/A',  'D - - . . . . .'),
    ('G',    'B, - D . F - . A'),
    ('D/F',  'E - - D - . . .'),
    ('Em7',  'G . F E - D . B,'),
    ('Bm9',  'F - - D . C B, .'),
    ('G',    '. D - A, B, - . .'),
    ('Fs F7','C - - - . . . .')
]

tracks = dict(lobby=(115.2,lobby),warm=(108,warm),deep=(96,deep))
# Answers, including a different turnaround for each return to the theme.
answers = {
 'lobby': {1:'. . . . . F A B',3:'. . E F A . . .',5:'. . . . . F C .',
           7:'. . D E F . . .',9:'. . . . . . B, C',11:'. . . . F E D .',
           13:'. . . D . . . D',15:'. . . B, C . . .',17:'. . . . . F A B',
           19:'. . E F A . . .',21:'. . . . . . B, D',23:'. . A, D F . E/C A,'},
 'warm': {1:'. . . . . . A F',3:'. . . C E - A .',5:'. . . . . . . B,',
          7:'. . . A, D F . A',9:'. . . . . . . D',11:'. . . . . E C A,',
          13:'B, . . . B, . . .',15:'. . . A, C E . F',17:'. . A . . . . F',
          19:'. . . F E D . A,',21:'. . . . . B, D .',23:'. . . . A G E C',
          25:'. . . . . F A .',27:'. . . E F A . E',29:'. . . . . . A F',
          31:'. . . A, D E F .',33:'. . . . . . D .',35:'. . . C E . A, .'},
 'deep': {1:'. . . . . B, D F',3:'. . . . E . C .',5:'. . . . . . F E',
          7:'. . . . . . A#, C',9:'A, . . . . . . C',11:'. . . . A, D F .',
          13:'. . . D . . . B,',15:'. . . C . F . A#',17:'. . . . . . A E',
          19:'. . . . F . E D',21:'. . . E . . . C=',23:'. . . . B, . A#, .',
          25:'. . . F E . C .',27:'. . . . . F A .',29:'. . . . . . . F,',
          31:'. . . . E . C .'}
}

def line(text):
    cells = text.split()
    assert len(cells)==8,text
    for j,cell in enumerate(cells):
        if cell in ('.','-'):
            continue
        group = cell.split('/')
        for k,key in enumerate(group):
            length = 1/len(group)
            if k==len(group)-1:
                for after in cells[j+1:]:
                    if after!='-':
                        break
                    length += 1
            yield j+k/len(group),pitch(key),length

def render(name):
    bpm,chart = tracks[name]
    seconds = len(chart)*240/bpm
    beat = 60/bpm
    title,night = name=='lobby',name=='deep'
    swing = .087 if title else .024 if night else .058
    mix = stereo(seconds)
    send = np.zeros_like(mix)

    # Timing is in eighth notes within this bar, with a slight lilt.
    def start(j):
        return beat*(4*bar+.5*j+swing*(1-abs(j%2-1)))
    def put(y,at,g,p,amount):
        add(mix,at,y,g,p,True)
        add(send,at,y,g*amount,p,True)
    def play(j,kind,m,d,g,p,amount=.21,shift=0,bend=None,echo=0):
        at = start(j)+shift+u(-.007,.008)
        y = note(kind,m,start(j+d)-start(j),bend)
        g *= u(.923,1.067)
        put(y,at,g,p,amount)
        if echo:
            put(y,at+beat*.75,g*echo,-p-.25,.54)
            put(y,at+beat*1.5,g*echo*.52,.47,.6)
    def rhythm(j,sound,g,p=0):
        put(drum(sound),start(j)+u(-.01,.01),g*u(.89,1.11),p,.17)
    for bar,(symbols,tune) in enumerate(chart):
        part = bar//8
        last = bar==len(chart)-1
        stop = last or bar%8==7
        chords = symbols.split()
        bass,voicing = changes[chords[0]]
        second,v2 = changes[chords[-1]]
        nxt = changes[chart[(bar+1)%len(chart)][0].split()[0]][0]
        two = len(chords)==2
        quiet = (night and part in (0,3)) or (name=='warm' and part in (2,4))
        # Each player takes a chorus and yields the gaps to another chair.
        if title:
            lead,level = [('reed',.72),('silk',.92),('reed',.75)][part]
            reply = 'lute' if part!=1 else 'flute'
        elif night:
            lead,level = [('bell',.61),('flute',.62),('silk',.55),('flute',.56)][part]
            reply = 'bell' if part in (1,3) else 'lute'
        else:
            lead,level = [('lute',.71),('flute',.67),('keys',.69),('lute',.67),('flute',.62)][part]
            reply = 'flute' if part in (0,3) else 'silk'
        # Breath across a phrase, and a softer second half of each answer.
        arc = [1.04,.94,1.02,.93,1.09,1.01,.94,.88][bar%8]
        phrase = list(line(tune))
        for index,(j,m,d) in enumerate(phrase):
            vol = level*arc*(1.1 if j==0 or d>=2 else .85 if j%2 else .97)
            length = (.78 if d<=1 else .91) if lead in ('flute','reed') else 1.09
            if lead=='bell':
                length = 1.36
            bend = -.092 if j==3 and m==71 else None
            if index and lead in ('flute','reed'):
                prev,old,span = phrase[index-1]
                if prev+span==j and abs(old-m)<5:
                    bend = (old-m)*.017
                    vol *= .94
            play(j,lead,m,d*length,vol,.09,.38 if night else .21,
                 .013 if not title else .004,bend,
                 .183 if night else .062)
            if title and (part==2 or (part==0 and bar%4==0)):
                play(j,'lute',m-12,d*.83,.31,-.31)
            if title and part==1 and d>1:
                play(j,'reed',m-12,d*.86,.37,.21)
            if name=='warm' and part==3 and d>=2:
                play(j,'flute',m,d*.88,.29,.27,.36,.02)
        if bar in answers[name]:
            for j,m,d in line(answers[name][bar]):
                play(j,reply,m,d*(1.51 if night else .84),.428 if title else .316,
                     -.39,.38,.014,echo=.12 if night else 0)

        # Two struck bottle harmonics call back at the end of the phrase.
        # In the night variation the answer comes from across the courtyard.
        if title and bar in (3,11,19,23):
            for j,m in [(3.28,76),(4.54,81 if bar!=23 else 78)]:
                play(j,'bell',m,.75,.166,-.54,.31)
        if night and bar in (7,15,23,31):
            play(4.5,'bell',73,1.45,.119,.51,.49,echo=.33)
        if name=='warm' and part==2 and bar%2==0:
            for j,i in [(1,0),(2.5,1),(4,2),(6.5,3)]:
                play(j,'lute',(voicing if j<4 else v2)[i],1.41,.176,-.42,.26)

        # The bass plays short anticipations and remembers the next downbeat.
        fifth = bass+7 if bass<42 else bass-5
        if '/' in chords[0]:
            fifth = voicing[1]-12
        if night:
            bottom = [(0,bass,4.9,.65)]
            if two or bar%2==0:
                bottom.append((4.07 if two else 5,second if two else fifth,2.2,.47))
            if bar%4==3 and not last:
                bottom.append((7,nxt-1,.68,.32))
        else:
            bottom = [(0,bass,2.18,.69),(4 if two or bar%3 else 3.52,second if two else fifth,1.87,.56)]
            if bar%4 in (1,3) and not last:
                bottom.append((6 if bar%4==1 else 7,nxt+(1 if nxt<bass else -1),.81,.43))
            elif title and bar%4==2:
                bottom.append((6,second,1.11,.45))
            if quiet and bar%2:
                bottom = bottom[:1]
        for j,m,d,g in bottom:
            play(j,'bass',m,d,g,0,.077)

        # Comping patterns. Reverse the strum on the upbeats and let the
        # highest voice walk out of the chord on the sparse bars.
        if night:
            comp = [[(0,4,.32),(5,2,.19)],[(1,5,.29)],[(0,5,.31)],[(1,2,.26)]][bar%4]
        elif title:
            comp = [[(0,1.12,.33),(3,1.25,.29),(6,1,.26)],
                    [(1,1,.24),(3,1.8,.31),(6,1,.27)],
                    [(0,1.33,.3),(3,.87,.23),(5,1.8,.29)],
                    [(1,1.61,.27),(4,1.18,.31)]][bar%4]
        else:
            comp = [[(0,2.3,.27),(5,1.55,.23)],[(1,1.81,.27),(4,2.67,.24)],
                    [(0,1.61,.27),(3,1.7,.22),(6,1.3,.24)],[(1,2.8,.29),(5,1.68,.21)]][bar%4]
        if two:
            comp = [(0,3.22 if night else 1.81,.29),(4,2.48 if night else 1.64,.28)]
        if quiet and not two:
            comp = [(0,5.1,.285)]
        for j,d,g in comp:
            notes = voicing if j<4 else v2
            inst = 'felt' if title or (part==2 and not night) else 'keys'
            for i,m in enumerate(notes[::-1] if j%2 else notes):
                play(j,inst,m,d,g,-.29+i*.078,.24,i*(.021 if quiet else .009))
        if (night or part in (1,3)) and bar%4!=3:
            for i in [0,2]:
                play(0,'pad',voicing[i],3.8 if two else 6.4,.147 if night else .092,
                     -.47 if i==0 else .53,.43)
        if night or (not title and part!=1):
            for j,k in ([(3,1),(6,3)] if not bar%2 else [(2,0),(5,2),(7,1)]):
                if stop and j>4:
                    break
                m = (voicing if j<4 else v2)[k]
                play(j,'lute' if night else 'felt',m,1.77,.179 if night else .199,.48,.36,.02)
        elif not stop:
            for j in ([2,5] if bar%2 else [1,4,7]):
                play(j,'lute',(voicing if j<4 else v2)[1],.77,.195,.39,.16,.017)

        # The match arrangements use brushes and soft membrane sounds, with
        # no sticks, rim clicks or sharp attacks in the table's register.
        if title or not quiet or bar%2==0:
            rhythm(0,'skin',.45 if title else .325)
        if not stop and not quiet:
            rhythm(4 if bar%2 else 5,'skin',.29)
        if title:
            for j in ([2,6] if not stop else [2]):
                rhythm(j,'rim',.226,.32)
                rhythm(j+.04,'brush',.133,.19)
        elif not quiet:
            rhythm(2.04 if not night else 3,'brush',.077,-.31)
            if not stop:
                rhythm(6.06,'brush',.082,-.28)
        for j in range(8):
            if (quiet and j not in (1,5)) or (night and j%2==0) or (stop and j>=5):
                continue
            rhythm(j,'sand',(.085 if title else .055 if night else .079)*(.63 if j%2==0 else 1),.39)
        if stop:
            rhythm(6.58,'swish',.082 if title else .039,-.16)
            if title:
                rhythm(6,'skin',.27)
                rhythm(7.33,'rim',.136,.27)
    # Slow, pitched air at scene changes. Each swell straddles a bar line.
    if night or title:
        for bar in range(0,len(chart),8):
            span = beat*(5 if night else 2)
            t = clock(span)
            left = sweep(t,1250,430,385)
            right = sweep(t,945,520,335)
            env = rise(t,.53*span)*rise(span-t,.47*span)
            put(left*env,start(0)-span*.54,.022,-.64,.42)
            put(right*env,start(0)-span*.48,.021,.58,.42)
    ir = room(2.25 if night else 1.13 if title else 1.47,3050 if night else 4010,1.42 if night else 1)
    mix += wet(send,ir,True)
    return master(mix,title),dict(bpm=bpm,beats_per_bar=4,bars=len(chart),seconds=seconds)

def master(x,title):
    # Periodic EQ and linked, smooth gain control. Apply the same gain curve
    # on both channels to keep the ensemble in place across the seam.
    n = len(x)
    f = np.fft.rfftfreq(n,1/SR)
    eq = (1+(48/(f+1.e-6))**6)**-.5
    eq *= db(-1.3*exp(-((f-200)/102)**2))
    eq *= db((-1.5 if title else -3.7)*exp(-(np.log((f+1)/2000)/.84)**2))
    for c in (0,1):
        x[:,c] = np.fft.irfft(np.fft.rfft(x[:,c])*eq,n=n)
    blocks = np.mean(x.reshape(-1,441,2)**2,axis=(1,2))
    kernel = np.hanning(39)
    power = np.convolve(np.pad(blocks,19,mode='wrap'),kernel/kernel.sum(),'valid')
    gain = (np.mean(power)/(.15*np.mean(power)+power))**.24
    x *= np.interp(np.arange(n)/441-.5,np.arange(len(gain)),gain,period=len(gain))[:,None]
    # BS.1770 K weighting for 44.1 kHz, via the filter magnitude response.
    z = np.exp(-1j*TAU*f/SR)
    k = abs((1.53084123-2.65097999*z+1.16907908*z*z)/(1-1.66365511*z+.71259543*z*z)
            *(1-z)**2/(1-1.98916967*z+.98919904*z*z))
    power = 0
    for c in (0,1):
        power += 2*np.sum(abs(np.fft.rfft(x[:,c])*k)**2)/n**2
    x *= db(-18.12+.691)/np.sqrt(power)
    # A soft knee catches only the most exuberant chord attacks.
    hot = abs(x) > .54
    x[hot] = np.sign(x[hot])*(.54+.23*np.tanh((abs(x[hot])-.54)/.23))
    return x

def main(path):
    global rng
    start = time.monotonic()
    path.mkdir(exist_ok=True,parents=True)
    rng = np.random.default_rng(SEED)
    string.cache_clear()
    effects(path)
    print('34 effects',round(time.monotonic()-start,2),'s',flush=True)
    info = {}
    for j,name in enumerate(tracks):
        rng = np.random.default_rng(SEED+100+j)
        string.cache_clear()
        x,info[name] = render(name)
        write(path,name,x)
        print(name,round(time.monotonic()-start,2),'s elapsed',flush=True)
    (path/'music.json').write_text(json.dumps(info,indent=2)+'\n')

if __name__=='__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
