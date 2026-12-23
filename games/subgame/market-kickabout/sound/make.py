"""Market Kickabout • original score, foley and mix. Run with Python and NumPy."""
import sys
import json
import time
import wave
import re
import subprocess
from pathlib import Path
from functools import lru_cache
import numpy as np

SR = 44100
TAU = 2*np.pi
seed = 401723
rng = np.random.default_rng(seed)
U = lambda a,b: rng.uniform(a,b)
db = lambda d: 10**(d/20)
frames = lambda s: round(SR*s)
hz = lambda key: 440*2**((key-69)/12)
sin = np.sin
exp = np.exp

def axis(seconds):
    return np.arange(frames(seconds))/SR

def rms(x):
    return np.sqrt(np.mean(x*x) + 1e-18)

def env(t, *points):
    return np.interp(t, points[::2], points[1::2])

def rise(t, a):
    return 1-exp(-t/a)

def release(t, seconds):
    return np.minimum(1, (t[-1]-t)/seconds)**2

def osc(freq):
    return sin(TAU/SR*np.cumsum(freq))

def noise(t, lo, hi, slope=4):
    # Filter a fresh excitation with smooth spectral shoulders.
    n = len(t)
    f = np.fft.rfftfreq(n, 1/SR)
    shape = 1/np.sqrt((1+(lo/(f+1))**(slope*2))*(1+(f/hi)**(slope*2)))
    shape[0] = 0
    a = np.fft.irfft(np.fft.rfft(rng.standard_normal(n))*shape, n)
    return a/rms(a)

def jitter(t, rate=50):
    n = max(3, int(rate*t[-1])+2)
    return np.interp(t, np.linspace(0,t[-1],n), rng.standard_normal(n))

def buf(dur):
    return np.zeros((frames(dur),2))

def add(dst, x, sec=0, gain=1, pan=0, loop=False):
    # Equal power pan. Fold releases, anticipations and tails into the cycle.
    pos = frames(sec)
    if x.ndim==1:
        x = x[:,None] * np.sqrt([1-pan,1+pan])
    if loop:
        pos %= len(dst)
        while len(x):
            n = min(len(dst)-pos,len(x))
            dst[pos:pos+n] += x[:n]*gain
            pos, x = 0, x[n:]
    else:
        if pos<0:
            x, pos = x[-pos:], 0
        if pos<len(dst):
            dst[pos:pos+len(x)] += x[:len(dst)-pos]*gain

def hall(y, send, wrap=False):
    # Direct sound has already been panned. The two walls, floor and roof
    # return different early clusters, then a diffuse, progressively darker wash.
    reflection = np.random.default_rng(147)
    src = y.mean(axis=1)
    n = len(y) if wrap else 1 << (len(y)+frames(.82)-1).bit_length()
    x = np.fft.rfft(src,n)
    t = axis(.81)
    for c in range(2):
        ir = np.zeros(len(t))
        for delay,gain in zip([.009,.017,.022,.034,.049,.067,.093,.125],
                              [.28,-.37,.32,.36,-.21,.24,-.16,.135]):
            i = frames(delay+U(-.002,.002))
            ir[i:i+4] = np.array([.19,.4,.29,.12])*gain
        for size,decay,delay,gain in [(4,.077,.026,.34),(19,.132,.038,.33)]:
            z = np.convolve(reflection.standard_normal(len(t)), np.hanning(size),'same')
            z *= exp(-t/decay)*np.clip((t-delay)/.045,0,1)*release(t,.09)
            ir += z*gain/np.linalg.norm(z)
        y[:,c] += send*np.fft.irfft(x*np.fft.rfft(ir,n),n)[:len(y)]
    return y

def loudness(y):
    command = ['/opt/homebrew/bin/ffmpeg','-nostats','-hide_banner','-f','f32le',
               '-ar',str(SR),'-ac','2','-i','pipe:0','-af','ebur128','-f','null','-']
    log = subprocess.run(command,input=y.astype('<f4').tobytes(),
                         stderr=subprocess.PIPE,check=True).stderr.decode()
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',log)[-1])

def finish(name, y, level, cap, space=.45, loop=False, music=False):
    if space:
        hall(y,space,loop)
    if not loop:
        # AC couple the microphone. Zero padding keeps the filter tail out
        # of the attack. One mild pole leaves the low boot resonance intact.
        size = 1 << (len(y)+frames(.1)-1).bit_length()
        z = exp(-2j*np.pi*np.fft.rfftfreq(size))
        hp = (1-z)/(1-exp(-TAU*32/SR)*z)
        for c in range(2):
            y[:,c] = np.fft.irfft(np.fft.rfft(y[:,c],size)*hp,size)[:len(y)]
        n = min(len(y)//5, frames(.046))
        y[-n:] *= (.5+.5*np.cos(np.linspace(0,np.pi,n)))[:,None]
        y[:10] *= np.linspace(0,1,10)[:,None]
    y -= y.mean(axis=0) if loop else 0
    if music:
        # Broad shelving EQ, periodic just like the performance. Make room
        # under the tune for the attack of the ball.
        f = np.fft.rfftfreq(len(y),1/SR)
        eq = (1-.17/(1+(f/164)**4))*(1+.62/(1+(3100/(f+1))**3))
        for c in range(2):
            y[:,c] = np.fft.irfft(np.fft.rfft(y[:,c])*eq,len(y))
        y *= db(level-loudness(y))
        y = .865*np.tanh(y/.865)
        y *= db(level-loudness(y))
    else:
        # Fast energy for transients, slower for the beds and result cues.
        w = min(len(y),frames(.06 if len(y)<SR else .3))
        e = np.cumsum(np.sum(y*y,axis=1))
        high = np.sqrt(np.max(e[w:]-e[:-w])/(2*w))
        y *= db(level)/high
        ceiling = db(cap)
        y = ceiling*np.tanh(y/ceiling)
    y *= min(1, db(-2.15)/np.max(np.abs(y)))
    # Triangular dither at 16 bits. Pin one-shot endpoints to digital zero.
    z = np.rint(y*32767+rng.random(y.shape)-rng.random(y.shape)).astype('<i2')
    if not loop:
        z[0] = z[-1] = 0
    with wave.open(str(out/(name+'.wav')),'wb') as w:
        w.setparams((2,2,SR,0,'NONE','NONE'))
        w.writeframes(z.tobytes())

# Material models. Decay constants below are amplitude e-folding times.
def modes(t, spec, tune=1, bend=0, attack=.00042):
    # Decreasing tension in the skin after the initial compression.
    phase_time = TAU*tune*(t+bend*.008*rise(t,.008))
    x = sum(a*sin(phase_time*f+U(-.8,.8))*exp(-t/tau) for f,a,tau in spec)
    return x*rise(t,attack)*release(t,.006)

def brush(t,lo,hi,tau,a=.001):
    return noise(t,lo,hi)*rise(t,a)*exp(-t/tau)*release(t,.005)

def ball(t,k=1,power=1,cloth=.5):
    # Cavity pressure, wall modes, large contact patch, granular boot edge.
    s = U(.96,1.05)*k
    p = power
    skin = [(119,1,.031*p),(189,.72,.024*p),(287,.51,.02*p),
            (421,.39,.015*p),(593,.24,.019*p),(967,.16,.012*p),
            (1348,.11,.009*p)]
    x = modes(t,skin,s,.39*p)
    x += .53*brush(t,110,610,.019*p,.0019)
    x += (.63-.26*cloth)*brush(t,530,2500-800*cloth,.009*p,.00023)
    x += (.37-.24*cloth)*brush(t,1800,6500,.004,.00011)
    x += .22*brush(t,320,1500,.024*p,.004)
    return x

def squeak(t,f,delta):
    # Uneven stick-slip as the sole breaks contact.
    sweep = f+delta*sin(np.pi*np.minimum(1,t/t[-1]))+33*jitter(t,220)
    ph = TAU/SR*np.cumsum(sweep)
    return (sin(ph)+.3*sin(2*ph)+.48*noise(t,f*.7,f*1.55))*sin(np.pi*t/t[-1])**1.6

def spray(y, start, dur, amp, count, pan=0):
    for i in range(count):
        a = U(0,1)
        t = axis(U(.004,.021))
        f = U(1450,4600)
        x = .6*brush(t,1300,7300,.0024,.00023)+osc(f*(1+.45*rise(t,.003)))*exp(-t/.0028)*rise(t,.0004)
        add(y,x,start+dur*a,amp*U(.35,1)*(1-.58*a),pan+U(-.25,.25))

def wood(t, tune=1):
    return modes(t,[(243,1,.029),(402,.85,.033),(638,.59,.019),
                    (1137,.47,.024),(1772,.28,.013),(3151,.13,.008)],tune,.047)+.42*brush(t,350,4100,.007,.00019)

def metal(t,tune=1,decay=1):
    spec = [(381,.58,.084),(604,.83,.145),(974,.73,.124),(1511,.44,.09),
            (2027,.38,.058),(2786,.36,.061),(3390,.21,.051),(4546,.12,.032)]
    z = [(f*U(.986,1.014),amp,tau*decay) for f,amp,tau in spec]
    return modes(t,z,tune)+.37*brush(t,850,7600,.005,.00016)

def thud(t, freq):
    return modes(t,[(freq,1,.036),(freq*1.57,.59,.031),(freq*3.2,.23,.026)],1,.46,.0019)+.39*brush(t,85,435,.022)

def impacts():
    # level in dB RMS over the loudest 60 ms, then the soft ceiling.
    for label,num,dur,lev,cap in [
        ('tap',1,.12,-24,-10),('pass',3,.16,-20,-7),('lob',2,.22,-19,-6),
        ('shot-soft',2,.2,-18.5,-6),('shot-hard',3,.32,-13.5,-2.2),
        ('dribble',4,.08,-25.5,-12),('bounce',3,.14,-21,-8),
        ('board-soft',3,.16,-21,-8),('board-hard',3,.32,-16,-3.6),
        ('net',1,.35,-19,-6),('post',2,.7,-16,-3),('take',2,.12,-22,-9),
        ('win',2,.22,-17,-5),('slide',2,.55,-21,-7),('fall',2,.4,-18,-6),
        ('catch',2,.25,-18,-6),('parry',2,.28,-15.5,-3.5),('step',4,.07,-31,-17)]:
        for j in range(num):
            y = buf(dur)
            t = axis(dur)
            k = [1,.94,1.07,1.025][j]*U(.97,1.03)
            p = U(-.12,.12)
            space = .53
            def hit(x,start=0,gain=1,pan=p):
                add(y,x,start,gain,pan)
            if label=='tap':
                hit(wood(t,2.18)*exp(-t/.021))
                hit(modes(t,[(920,1,.014),(2347,.25,.009)]),.018,.48)
            if label=='pass':
                hit(ball(t,1.14*k,.84,.61))
                hit(brush(t,660,3030,.023,.006),.008,.38)
            if label=='lob':
                hit(ball(t,1.37*k,.79,.29))
                hit(squeak(axis(.062),743*k,416),.034,.42)
                hit(noise(t,1050,4700)*rise(t,.022)*exp(-t/.057),.014,.42,-p)
            if label=='shot-soft':
                hit(ball(t,.91*k,1.21,.97))
                hit(brush(t,270,914,.041,.009),.014,.54)
            if label=='shot-hard':
                hit(ball(t,.88*k,1.46,.05))
                hit(thud(t,82*k),.007,.67)
                hit(brush(t,850,3600,.013,.0003),.003,.64)
                # Second pressure front, then turbulent air peeling away.
                hit(modes(t,[(207,.76,.049),(336,.55,.032),(754,.34,.025)],k,.26),.012,.74)
                hit(brush(t,250,1900,.071,.023),.014,.47,-.34)
                hit(brush(t,520,3100,.056,.036),.021,.26,.45)
                space=.74
            if label=='dribble':
                hit(ball(t,1.29*k,.56,.98)*exp(-t/.019))
                hit(brush(t,380,1350,.011),.006,.56)
                hit(modes(t,[(681,.54,.009),(1173,.24,.006)],k,.23),.003)
                space=.27
            if label=='bounce':
                hit(ball(t,1.48*k,.84,.24))
                hit(modes(t,[(373,1,.024),(734,.84,.018),(1493,.47,.014)],k,.13),.002,.68)
                spray(y,.002,.038,.65,10)
                space=.43
            if label.startswith('board'):
                hard = label.endswith('hard')
                hit(wood(t,k))
                hit(ball(t,.96,.95,.46),.002,.61)
                # A loose slat knocks back against the frame after the ball
                # has left. Keep the delayed knock audible on the small hits.
                hit(wood(t,k*.79),U(.031,.04),.91,-.25)
                if hard:
                    for i in range(7):
                        d = .023+i*U(.021,.03)
                        hit(wood(t,U(.65,1.8)),d,.43*exp(-d/.13),U(-.67,.67))
                    for i in range(5):
                        hit(metal(axis(.11),U(1.45,2.45),.17),U(.031,.188),.117,U(-.58,.65))
                    space=.68
            if label=='net':
                hit(brush(t,240,1260,.058,.003))
                for i in range(27):
                    d = U(.001,.22)
                    hit(brush(axis(.049),820,5200,.008),d,.5*exp(-d/.136),U(-.7,.7))
                hit(ball(t,1.2,.69,1),.212,.24)
            if label=='post':
                # Two almost coincident bending modes beat against one another.
                f = [1,.905][j]
                hit(modes(t,[(268,.58,.085),(527,1,.16),(534,.43,.14),
                             (1181,.8,.21),(1186,.36,.17),(2018,.42,.146),
                             (3042,.25,.088),(4610,.14,.045)],f))
                hit(ball(t,.96,1,.17),0,1.15)
                hit(brush(t,740,6200,.009),.003,.61)
                space=.82
            if label=='take':
                hit(brush(t,340,1600,.022,.0015))
                hit(ball(t,.96*k,.69,1),.012,.92)
                hit(brush(t,750,3700,.018),.017,.32)
                space=.34
            if label=='win':
                hit(brush(t,520,4300,.032))
                hit(squeak(axis(.056),858*k,-322),.006,.58)
                hit(ball(t,1.12*k,.89,.23),U(.057,.074),1.45,-p)
            if label=='slide':
                hit(brush(t,160,820,.047,.003))
                hit(noise(t,370,4900)*env(t,0,0,.035,.44,.16,.35,.36,.18,.5,0)*(1+.24*jitter(t,68)))
                hit(brush(t,1600,7400,.16,.053),.014,.35,-.5)
                spray(y,.009,.38,.61,88)
                hit(squeak(axis(.121),537*k,-120),.24,.14)
                hit(thud(t,129*k),.348,.23)
            if label=='fall':
                hit(brush(t,450,2300,.045,.002))
                hit(thud(t,112*k),.024,1.7)
                hit(thud(t,87*k),U(.095,.12),1.02,-p)
                hit(brush(t,140,2100,.054),.081,.61)
                hit(squeak(axis(.109),480*k,197),.135,.28)
                spray(y,.07,.155,.29,15)
            if label in ('catch','parry'):
                punch = label=='parry'
                hit(ball(t,(1.06 if punch else .84)*k,.86 if punch else .79,.67),
                    gain=.72 if punch else 1)
                for side in (-1,1):
                    hand = .021+side*.019 if punch else .028+side*.019
                    hit(brush(t,460,2900 if punch else 1510,.012 if punch else .016,.00048),
                        hand,1.38 if punch and side==1 else .79,side*.33)
                if punch:
                    hit(brush(t,1750,5700,.009),.04,1.08)
                    hit(brush(t,410,2400,.056,.021),.042,.46,-.45)
                    hit(ball(t,1.47,.73,.39),.045,.83)
                    space=.42
                else:
                    hit(brush(t,210,960,.037,.007),.044,.58)
                    hit(thud(t,136*k),.049,.71)
                    space=.31
            if label=='step':
                hit(brush(t,100,830,.012))
                hit(brush(t,720,2960,.009),U(.01,.021),.7)
                spray(y,.003,.032,.43,7)
                space=.24
            finish(label+(str(j+1) if num>1 else ''),y,lev+U(-.5,.5),cap,space)

# The bystanders. Breathy glottal pulses through open vowel resonances.
# Each call has an independent register, glissando, roughness and mouth shape.
vowels = {'ah':(796,1250,2580),'oh':(524,941,2440),'oo':(368,807,2260),
          'eh':(605,1820,2610),'mm':(304,1170,2070)}

def voice(dur,style):
    t = axis(dur)
    u = t/dur
    size = U(.9,1.09)+(rng.random()<.37)*.13
    f = U(126,191)*size**1.75
    if style=='call':
        a,b='oh',rng.choice(['ah','eh','oo'])
        pitch = f*env(u,0,1.11,.16,U(1.6,2.1),.55,1.65,1,1.18)
        volume = env(u,0,0,.12,1,.57,.77,.89,.47,1,0)
    elif style=='groan':
        a,b='ah','oh'
        pitch = f*env(u,0,1.45,.13,1.62,.69,.96,1,.69)
        volume = env(u,0,0,.12,1,.5,.78,.8,.4,1,0)
    elif style=='laugh':
        a,b='ah','eh'
        pace = U(4.2,6.7)
        h = np.mod(t*pace,1)
        pitch = f*(1.64-.63*h-.42*u)
        volume = sin(np.pi*h)**2*(1-.54*u)*release(t,.09)
    else:
        a,b=rng.choice(['oh','mm','eh']),rng.choice(['mm','ah','oo'])
        pitch = f*(.96+.105*jitter(t,6)+.14*sin(8*u))
        volume = (.6+.32*sin(U(18,33)*t))*sin(np.pi*u)**.7
    pitch *= 1+.022*jitter(t,84)+.02*sin(TAU*U(4.5,7)*t)
    phase = np.cumsum(pitch)/SR
    src = np.zeros(len(t))
    i = np.flatnonzero(np.diff(np.floor(phase)))+1
    frac = (phase[i]-np.floor(phase[i]))*SR/pitch[i]
    power = rng.uniform(.72,1.26,len(i))
    src[i] = power*(1-frac)
    src[i-1] = power*frac
    src += rng.standard_normal(len(t))*(.04 if style=='murmur' else .025)
    src *= volume*(1+.18*jitter(t,32))
    n = 1 << (len(t)+900).bit_length()
    freq = np.fft.rfftfreq(n,1/SR)
    spectrum = np.fft.rfft(src,n)*(freq/(freq+160))/(1+(freq/1350)**2)
    def throat(v):
        response = 0
        for fr,bw,g in zip(vowels[v],(89,115,194),(1,.74,.46)):
            response += g/(1+1j*(freq-fr*size*U(.965,1.035))/bw)
        return np.fft.irfft(spectrum*response,n)[:len(t)]
    blend = env(u,0,0,.15,0,.66,1)
    x = throat(a)*(1-blend)+throat(b)*blend
    return (x/rms(x))*rise(t,.009)*release(t,.022)

def claps(y,start,duration,number,level,wrap=False):
    for _ in range(number):
        t = axis(.093)
        f = U(640,1210)
        x = brush(t,f,5100,.011,.00028)+.65*brush(t,420,1140,.009,.0012)
        x += .23*modes(t,[(f,1,.009),(1.6*f,.8,.006)])
        add(y,x,start+U(0,duration),level*U(.38,1),U(-.86,.86),wrap)

def group(y,style,count,start,spread,dmin,dmax,vol,wrap=False):
    for j in range(count):
        x = voice(U(dmin,dmax),style)
        add(y,x,start+U(0,spread),vol*U(.42,1),U(-.9,.9),wrap)

def wash(y,amp,high):
    t = axis(len(y)/SR)
    for p in [-.88,0,.88]:
        x = noise(t,180,high)+.19*noise(t,1600,5600)
        gain = 1+.14*sin(TAU*t/t[-1]*rng.integers(2,6)+U(0,6))
        add(y,x*gain,0,amp,p)

def ambiences():
    y = buf(12)
    wash(y,.26,820)
    group(y,'murmur',34,0,12,.45,1.46,.22,True)
    group(y,'laugh',2,3.8,1,.6,.89,.095,True)
    for start in [.38,1.95,2.12,5.48,8.03,9.74,10.1]:
        t = axis(.13)
        x = osc(U(870,1790)*(1+.73*rise(t,.022)))*rise(t,.0007)*exp(-t/.016)
        add(y,x+.27*brush(t,780,5400,.006),start,U(.44,1.05),U(-.87,.87),True)
    # Cart passing through the back arcade on two slightly eccentric wheels.
    t = axis(4.6)
    wheel = noise(t,55,260)*.49+noise(t,360,1460)*.09
    wheel *= sin(np.pi*t/t[-1])**1.6*(1+.26*sin(31*t)+.16*jitter(t,37))
    add(y,wheel,6.1,.92,.38,True)
    for s in np.arange(0,4.3,.264):
        add(y,wood(axis(.135),U(.46,.61)),6.13+s+U(-.018,.018),.39*sin(s*.7),.46-.2*s,True)
    finish('market',y,-35,-18,1.43,True)
    y = buf(8)
    wash(y,.79,1440)
    group(y,'murmur',79,0,8,.47,1.29,.55,True)
    group(y,'call',43,0,8,.46,1.41,.82,True)
    claps(y,0,8,26,1.62,True)
    finish('crowd',y,-23,-8,.99,True)
    for i in range(2):
        y=buf(3.2)
        group(y,'call',50,-.092,.43,.79,1.92,.66)
        group(y,'call',35,.42,1.49,.6,1.21,.51)
        group(y,'laugh',8,1.52,.42,.79,1.12,.42)
        t = axis(3.2)
        for p in [-.76,.76]:
            add(y,noise(t,320,2450)*env(t,0,0,.12,1,.89,.87,2,.45,3.1,0),0,1.28,p)
        claps(y,.19,2.64,154,3.52)
        for j,s in enumerate(([.016,.32,.486,.84,1.41,1.62,2.32],
                              [.021,.24,.65,.86,1.23,1.88,2.11,2.43])[i]):
            add(y,metal(axis(.48),[1.27,.84,1.57][j%3],.84),s,U(3.2,4.15),(-1)**j*.42)
        add(y,ball(axis(.27),.93,1.21,.07),0,3.4)
        finish('goal'+str(i+1),y,-15,-2.3,1.03)
    y=buf(1.8)
    group(y,'groan',32,-.029,.21,.68,1.46,.77)
    group(y,'call',8,.17,.42,.52,1.1,.37)
    add(y,thud(axis(.29),129),0,4)
    add(y,wood(axis(.17),.69),.19,2.4,.3)
    claps(y,.73,.78,14,1.96)
    finish('conceded',y,-17,-3.3,.98)

# The band. Voices are synthesized at concert pitch and re-articulated on
# every stroke. Cache the individual resonators, never entire phrases.
@lru_cache(None)
def tone(kind,key,units):
    length = units*.025
    f = hz(key)
    if kind in ('reed','flute'):
        t = axis(length+.144)
        air = rise(t,.016)*exp(-np.maximum(t-length,0)/.034)
        wavelet = sin(TAU*U(4.91,5.45)*t)
        wobble = .004*wavelet*rise(t,.21)+.0009*jitter(t,35)
        phase = TAU*f/SR*np.cumsum(1+wobble-.025*exp(-t/.02))
        if kind=='reed':
            # Two free reeds with different tongue stiffnesses.
            x = np.zeros(len(t))
            for h,g in enumerate([1,.53,.32,.19,.21,.12,.066,.073,.042,.031,.024,.018],1):
                ph = h*phase+U(0,TAU)
                x += g/(1+(h*f/3840)**3)*(sin(ph)+.31*sin(ph*1.0036+.17))*rise(t,.005+h*.0017)
            x += .048*noise(t,630,3540)*exp(-t/.093)
        else:
            x = sin(phase)+.21*sin(2*phase+.4)+.114*sin(3*phase)+.036*sin(4*phase)
            x += (.073+.22*exp(-t/.049))*noise(t,980,3750)
        return x*air*(.91+.09*wavelet+.041*jitter(t,19))*release(t,.026)
    if kind=='keys':
        t = axis(length+.31)
        x = modes(t,[(f,1,.189),(f*2.003,.214,.103),(f*3.98,.33,.044),
                     (f*6.19,.111,.031),(f*9.4,.068,.018)],1,.012,.002)
        return (x+.114*brush(t,615,3180,.013))*exp(-np.maximum(0,t-length)/.082)
    bass = kind=='bass'
    t = axis(length+.175)
    x = np.zeros(len(t))
    B = .00016 if bass else .00005
    # Plucking point determines partial nulls. The upper partials die first.
    pick = U(.195,.254) if bass else U(.137,.187)
    for h in range(1,15):
        freq = f*h*np.sqrt(1+B*h*h)
        a = sin(np.pi*h*pick)/(h**1.45*pick*np.pi)
        a *= 1/(1+(freq/(1190 if bass else 3930))**3)
        ph = TAU*freq*(t+.00027*rise(t,.023))
        x += a*sin(ph+U(-.45,.45))*exp(-t*(1.6+.94*h))
    x += (.076 if bass else .123)*brush(t,315,1810 if bass else 4270,.011)
    return x*rise(t,.0024)*exp(-np.maximum(t-length,0)/.032)*release(t,.012)

def perform(y,kind,key,pos,length,vol,pan=0,loop=False):
    x = tone(kind,key,max(2,round(length/.025)))
    # A small random tuning change also alters the attack of repeated notes.
    rate = 1+U(-.003,.003)
    if kind in ('guitar','keys','bass'):
        x = np.interp(np.arange(len(x))*rate,np.arange(len(x)),x,right=0)
    add(y,x,pos,vol*U(.935,1.058),pan,loop)

def drum(name):
    t = axis(.27)
    if name=='palm':
        return modes(t,[(111,1,.051),(176,.5,.035),(304,.19,.016)],U(.958,1.04),.51,.0016)+.13*brush(t,220,1430,.012)
    if name=='rim':
        return .55*brush(t,1260,5630,.021)+modes(t,[(395,.57,.023),(617,.39,.016),(942,.22,.01)],U(.93,1.08),.09)
    if name=='shake':
        return brush(t,4570,9910,U(.024,.043),.009)*(1+jitter(t,220)*.28)
    if name=='hush':
        return brush(t,1670,6790,.046,.013)
    return modes(t,[(222,1,.041),(339,.6,.027),(511,.15,.026)],U(.95,1.06),.28)+.26*brush(t,710,3300,.013)

def whistle(dur,end=False):
    t = axis(dur)
    u = t/dur
    f = (1610 if end else 1770)*env(u,0,.83,.1,1,.36,1.023,.82,1,1,.82 if end else .94)
    ph = TAU/SR*np.cumsum(f*(1+.004*jitter(t,116)+.005*sin(109*t)))
    mod = 1+.17*sin(TAU*38*t+1.4*sin(48*t))
    x = mod*(sin(ph)+.24*sin(ph*1.039)+.085*sin(2*ph))+.19*noise(t,1310,5260)
    return x*rise(t,.012)*release(t,.073)

def signals():
    y=buf(.55)
    add(y,whistle(.396))
    finish('whistle',y,-22,-7,.87)
    y=buf(1.4)
    for when,d in [(0,.191),(.276,.194),(.542,.682)]:
        add(y,whistle(d,True),when)
    finish('end',y,-21,-6,.78)
    y=buf(.25)
    add(y,wood(axis(.17),1.86),0,.62)
    add(y,modes(axis(.22),[(812,1,.036),(2077,.43,.017)]),.04,.72)
    finish('late',y,-22,-8,.46)
    y=buf(.3)
    add(y,drum('palm'),0,.56)
    add(y,drum('conga'),.002,.63)
    add(y,drum('rim'),.001,.69)
    add(y,wood(axis(.19),1.85),.003,.73)
    finish('count',y,-17,-4,.48)
    y=buf(.3)
    t=axis(.3)
    add(y,noise(t,885,3880)*env(t,0,.02,.093,.24,.112,0))
    for i,k in enumerate([72,77,81]):
        perform(y,'keys',k,[0,.041,.094][i],.1,.64+i*.16,.13*(i-1))
    finish('ready',y,-19,-5,.46)
    y=buf(.7)
    add(y,wood(axis(.112),.78),0,.64,-.45)
    for d,f in [(0,699),(.139,880)]:
        add(y,modes(axis(.54),[(f,.93,.123),(2.71*f,.44,.077),(4.24*f,.22,.046)]),.021+d,.79,d*4-.3)
    finish('join',y,-20,-5,.71)
    y=buf(1.2)
    for s in [0,.29,.51,.675,.81,.918,.994]:
        add(y,drum('palm'),s,.5+s*.53)
        add(y,drum('hush'),s,.12+s*.11,.42)
    for i,k in enumerate([55,60,64,70,74]):
        perform(y,'reed',k,i*.121,1.02-i*.121,.165+i*.028,(i-2)*.22)
    add(y,metal(axis(.38),1.28),.992,.42)
    finish('golden',y,-18,-4,.74)
    for name,dur,notes,harmony in [
        ('victory',3.5,[(0,72),(.19,77),(.37,81),(.78,79),(.96,77),(1.16,86),(1.59,84),(1.94,81),(2.16,84),(2.38,89)],
         [(0,[41,57,60,65]),(.78,[46,58,62,67]),(1.59,[48,58,64,67]),(2.38,[41,57,62,65])]),
        ('defeat',2.4,[(0,81),(.28,79),(.49,77),(.87,74),(1.27,72),(1.52,69),(1.78,72)],
         [(0,[50,60,65,69]),(.87,[43,58,62,65]),(1.27,[48,58,64,67]),(1.78,[41,57,62,65])]),
        ('draw',1.8,[(0,72),(.184,77),(.4,74),(.58,79),(.88,77)],
         [(0,[46,57,62,65]),(.4,[48,58,64,67]),(.88,[41,57,62,65])])]:
        y=buf(dur)
        for i,(pos,k) in enumerate(notes):
            d = (notes[i+1][0]-pos)*.76 if i<len(notes)-1 else .49
            perform(y,'keys',k,pos,d,.6,-.19)
            perform(y,'flute' if name=='draw' else 'reed',k-12 if name=='victory' else k,pos,d,.52,.21)
        for pos,ch in harmony:
            perform(y,'bass',ch[0],pos,.37,.83)
            for i,k in enumerate(ch[1:]):
                perform(y,'guitar',k,pos+i*.013,.41,.37,-.34)
            add(y,drum('rim'),pos,.31,.51)
        if name=='victory':
            group(y,'call',22,.3,1.84,.53,1.22,.063)
            claps(y,.12,2.96,59,.34)
            add(y,metal(axis(.62),.93),2.38,.27,.52)
        elif name=='defeat':
            claps(y,.42,1.4,18,.19)
        else:
            group(y,'laugh',6,.22,.46,.73,1.06,.141)
            claps(y,.43,.6,5,.61)
        finish(name,y,-15 if name=='victory' else -17,-2.5,.64)

# "Still in Our Aprons" • F major. Chord chart, bass anchors and guitar grips.
chords = {
    'F':(41,48,57,60,65,69), 'F6':(41,48,57,62,65,69),
    'F/A':(45,48,57,60,65,69),'Dm':(38,45,57,60,65,69),
    'Gm':(43,50,58,62,65,69),'C':(36,43,58,62,64,67),
    'Bb':(46,41,57,62,65,70),'Bbm':(46,41,56,61,65,70),
    'A7':(45,40,55,61,64,69),'D7':(38,45,54,60,64,69),
    'G7':(43,38,55,59,62,65),'Am':(45,40,55,60,64,69),
    'Eb':(39,46,55,58,63,67),'C/E':(40,43,58,60,64,67),
    'F/C':(36,43,57,60,65,69),'Cs':(36,43,58,62,65,67),
}
# Hand-scored in sixteenths: onset, MIDI note, gate. The four short-long
# gestures at the front double as the keeper's signal and the result fanfare.
A = [
 ('F',   '0 72 1.5  3 77 2  6 81 4  11 79 1.5  13 77 2'),
 ('Dm',  '0 74 5  7 72 2  10 69 3'),
 ('Gm',  '0 70 2  3 74 2  6 79 3  10 77 2  13 74 2'),
 ('C',   '0 76 4  6 72 3  12 67 1  14 69 1'),
 ('F/A', '0 72 1.5  3 77 2  6 81 4  11 79 1  13 77 2'),
 ('Bb',  '0 82 4  6 81 2  9 77 2  12 74 3'),
 ('C',   '0 72 2  3 74 2  6 76 3  10 79 2  13 76 2'),
 ('F6',  '0 77 7  10 69 1  12 72 2')]
B = [
 ('Bb',  '2 74 2  5 77 2  8 82 4  14 81 1'),
 ('Am',  '0 79 3  4 76 2  7 72 6'),
 ('Gm',  '2 70 2  5 74 2  8 79 5  14 77 1'),
 ('F',   '0 76 2  3 72 2  6 69 4  12 72 1  14 76 1'),
 ('Dm',  '0 77 5  7 74 1  9 77 1  11 81 3'),
 ('G7',  '0 83 2  4 81 2  7 79 4  13 77 2'),
 ('Gm',  '0 74 3  5 70 3  10 74 2  13 77 2'),
 ('C',   '0 76 6  8 72 2  11 67 2')]
C = [
 ('Dm',  '0 69 2  6 72 2  10 74 4'),
 ('A7',  '3 76 2  6 73 5'),
 ('Dm',  '0 74 2  4 77 1  6 81 2  10 84 4'),
 ('Am',  '3 83 2  6 81 5'),
 ('Bb',  '0 82 3  5 77 2  10 74 2  14 72 1'),
 ('F/A', '0 69 4  10 72 3'),
 ('G7',  '2 71 2  6 74 3  10 77 3'),
 ('C',   '0 76 3  6 74 2  10 72 3')]
D = [
 ('Bb',  '0 77 6  10 74 2  13 70 2'),
 ('Bbm', '0 73 6  10 70 2  13 68 2'),
 ('F/A', '0 69 3  6 72 3  12 77 2'),
 ('D7',  '0 78 7  10 76 2  13 74 2'),
 ('Gm',  '0 79 2  4 74 2  7 70 4'),
 ('F/A', '0 81 2  4 77 2  7 72 4'),
 ('Bb',  '0 82 3  6 81 2  10 79 2  13 77 2'),
 ('C',   '0 76 6  8 79 4  14 76 1')]
tag = [
 ('Dm',  '0 72 1  3 77 2  6 81 3  11 79 1  13 77 2'),
 ('F/C', '0 72 4  6 69 3  12 72 2'),
 ('Bb',  '0 74 2  3 77 2  6 82 3  11 81 1  13 77 2'),
 ('C',   '0 79 4  6 76 2  10 72 3'),
 ('F/A', '0 77 2  3 81 2  6 84 4  12 81 2'),
 ('Gm',  '0 82 2  3 79 2  6 74 5  13 77 2'),
 ('Cs',  '0 79 3  4 77 3  8 74 3  12 70 2'),
 ('C',   '0 72 3  6 76 2  10 79 2  13 76 1')]
intro = [('F',''),('Dm',''),('Gm','6 70 2  10 74 2  14 77 1'),('C','0 76 4  6 72 2  10 67 1  13 69 2')]

# Line, soloist, response, intensity. The title band arrives one by one.
arrangements = {
 'title': (112,[(intro,'keys','guitar',.65),(A,'reed','keys',1),
                (B,'flute','reed',.9),(A,'reed','flute',1.09)]),
 'match': (120,[(A,'keys','flute',.94),(B,'guitar','keys',1),
                (C,'flute','guitar',.76),(A,'reed','keys',.94),
                (D,'guitar','flute',.83),(tag,'keys','reed',1.04)]),
 'last': (144,[(A,'reed','keys',1.08),(B,'keys','flute',1.09),
               (tag,'flute','reed',1.17)])}

def shutters(y):
    t = axis(1.72)
    x = (noise(t,80,440)+.21*noise(t,810,4200))*sin(np.pi*t/1.72)**.7
    add(y,x,0,.026,-.38)
    for i in range(21):
        add(y,metal(axis(.17),U(.57,.67),.21),.04+i*.077,.016+i*.00052,-.37)
    add(y,wood(axis(.28),.57),1.68,.073,-.35)
    add(y,thud(axis(.31),85),1.71,.108)
    for i,s in enumerate([2.14,2.62,2.93,3.12]):
        add(y,ball(axis(.19),1.24,.92,.3),s,.086*.63**i,.29)
    for d in [3.29,3.63]:
        add(y,brush(axis(.28),530,3050,.067,.025),d,.032,.36)

def score(name):
    bpm,sections = arrangements[name]
    bars = sum(len(s[0]) for s in sections)
    seconds = bars*240/bpm
    y = buf(seconds)
    if name=='title':
        shutters(y)
    urgent = name=='last'
    step = 15/bpm
    index=0
    for section,(chart,solo,reply,intensity) in enumerate(sections):
        for bar,(ch,notes) in enumerate(chart):
            root,fifth,*grip = chords[ch]
            end = bar==len(chart)-1
            opening = chart is intro
            interlude = chart is C or (chart is D and bar<4)
            stop = end and (chart is tag or chart is C or opening)
            lift = intensity*[1,.96,1.03,.92,1.05,.97,1.07,.98][bar]
            if opening:
                lift *= [.41,.69,1,1.18][bar]
            def when(pos):
                swing = (.11 if int(pos)%2 else 0)+(.053 if int(pos)%4==2 else 0)
                return (index*16+pos+swing)*step
            def note(inst,key,at,length,vol,pan=0):
                perform(y,inst,key,when(at)+U(-.006,.006),length*step,vol,pan,True)
            def beat(inst,at,vol,pan=0):
                add(y,drum(inst),when(at)+U(-.008,.006),vol*lift*U(.87,1.1),pan,True)
            if not opening or bar>0:
                # Bass changes direction to lead into the following root.
                next_ch = chart[bar+1][0] if not end else sections[(section+1)%len(sections)][0][0][0]
                landing = chords[next_ch][0]
                approach = landing+1 if landing<root else landing-1
                shapes = [[(0,root,5),(6,fifth,1.6),(9,root,3),(14,fifth,1.5)],
                          [(0,root,4),(6,root+12,2),(10,fifth,3),(15,approach,1)],
                          [(0,root,6),(7,fifth,2),(10,root+12,4)],
                          [(0,root,4),(6,fifth,3),(12,root,1.4),(14,approach,2)]]
                line = shapes[(index+index//8)%4]
                if urgent and bar%2==0:
                    line=[(0,root,3),(4,fifth,2),(6,root+12,2),(8,root,3),(12,fifth,3)]
                if interlude and bar<4:
                    line=[(0,root,6.1),(7,root+12,2.8),(12,fifth,2.9)]
                if stop:
                    line=[(0,root,3),(6,fifth,2),(10,root+12,1.5)]
                for at,key,gate in line:
                    note('bass',key,at,gate,.148*(1 if at==0 else .82)*(.84+.16*lift))
                if interlude:
                    # Fingerpicked interlude, with the high string anticipating
                    # the fourth beat. Leave the previous string ringing.
                    for at,k in [(0,0),(3,1),(6,2),(8,1),(11,3),(14,2)]:
                        if not stop or at<11:
                            note('guitar',grip[k],at,4.6,.074*lift,-.39)
                else:
                    # Off-beat, alternately muted and open nylon-string chords.
                    patterns = [[2,6,11,14],[2,5,10,14],[2,6,9,14],[2,7,10]]
                    for j,at in enumerate(patterns[(index+index//4)%4]):
                        if stop and at>10:
                            break
                        gate = 2.85 if j==1 else U(.64,1.38)
                        for k,key in enumerate(grip if j%2==0 else grip[::-1]):
                            note('guitar',key,at+k*.083,gate,.038*(1 if j%2==0 else .79)*lift,-.36)
            # A dry shaker plays in arcs across two beats. Leave the downbeat
            # clear at phrase boundaries and let the bass carry the pickup.
            for at in range(0,16,1 if urgent or (bar in (3,6) and not end) else 2):
                if end and at>11:
                    break
                beat('shake',at,[.019,.008,.028,.011,.017,.011,.024,.008][at%8],.46)
            if not opening or bar>=2:
                for at in ([0,4,8,12] if urgent else [0,6,10] if bar%2==0 else [0,8]):
                    if (interlude and at>0) or (stop and at>10):
                        continue
                    beat('palm',at,.122 if at in [0,8] else .085)
                for at in [4,12] if not end else [4]:
                    if not interlude:
                        beat('rim',at,.056,-.19)
                    beat('hush',at+.09,.037 if interlude else .021,-.3)
                if stop:
                    beat('conga',10,.073,.21)
                elif end or bar==3:
                    for at in ([9,11,12,14,15] if end else [9,11,14]):
                        beat('conga' if at%2 else 'rim',at,.058 if at%2 else .043,.23)
                elif bar%2:
                    beat('conga',7,.052,.26)
                    beat('conga',13,.043,.26)
                if urgent and not stop:
                    beat('conga',2,.043,.26)
                    beat('rim',15,.027,-.19)
            # Phrases move from one side of the court to the other. The match
            # gives entire half-bars to the rhythm section.
            part = solo
            if chart is C and bar in (1,3,5):
                part = reply
            if name=='match' and chart is A and solo=='reed' and bar in (2,3,6):
                part = 'keys'
            factor = {'flute':.091,'keys':.158,'guitar':.157,'reed':.082}
            focus = .81 if name=='match' else 1
            line = [float(a) for a in notes.split()]
            for j in range(0,len(line),3):
                at,key,gate = line[j:j+3]
                if name=='match' and (chart is D and bar in (3,5) or chart is B and bar==3) and at>=6:
                    continue
                gain = factor[part]*focus*(1.05 if gate>=3 else .86)
                if part=='reed' and gate>=4 and bar%4==0:
                    note(part,int(key)-2,at-.49,.46,gain*.47,.11)
                note(part,int(key),at,gate,gain,.115)
                if (urgent and bar>=4 or name=='title' and index>=20) and gate>=3:
                    note('keys' if part!='keys' else 'guitar',int(key)-12,at,gate,.069,-.27)
            # Answer in the open space, using the changing sixth and ninth.
            if not stop and not opening and bar%2 and (chart is not D or bar in (3,5)):
                for at,which in ([(10,0),(12,2),(14,1)] if end else [(11,1),(13,3),(15,2)]):
                    note(reply,grip[which],at,1.39,factor[reply]*.61*focus,.43)
            if name=='title' and index>=20:
                # Descending sixths and held tones behind the final refrain.
                for at,key,gate in [
                    [(6,72,3),(11,70,1.4),(13,69,2)],
                    [(0,65,6)],[(6,70,3),(10,69,2),(13,65,2)],
                    [(0,67,5)],[(6,72,3),(11,70,1.4),(13,69,2)],
                    [(0,74,4),(6,72,2),(9,70,2)],[(6,67,3),(10,70,3)],
                    [(0,69,6)]][bar]:
                    note('reed',key,at+.06,gate,.039,-.27)
            if bar in (0,4) and index>0 and not opening:
                beat('hush',0,.033,-.51)
            index+=1
    finish(name,y,-18,-2.15,.39,True,True)
    return dict(bpm=bpm,beats_per_bar=4,bars=bars,seconds=seconds)

if __name__=='__main__':
    start=time.monotonic()
    out=Path(sys.argv[1] if len(sys.argv)>1 else 'out')
    out.mkdir(exist_ok=True,parents=True)
    impacts()
    ambiences()
    signals()
    meta={}
    for name in arrangements:
        meta[name]=score(name)
        print(name,meta[name],flush=True)
    (out/'music.json').write_text(json.dumps(meta,indent=2)+'\n')
    print('Rendered in %.2f seconds' % (time.monotonic()-start))
