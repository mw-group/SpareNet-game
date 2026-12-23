"""Decode the deliverables, measure cue-specific signatures and run masking probes.
Run after make.py. Reference files are synthesized locally in a temporary folder.
The comparisons are proxies for perception, not a listening test.
"""
import contextlib
import io
import tempfile
import time
import wave
from pathlib import Path
import numpy as np
import base as b
from base import SR, db, unit_scale as rms, loudness, truepeak, filter_audio
from check_base import spectrum

LOOPS = ['music-title','music-works','music-tower']
FAMILIES = {'moan-high':2,'rise':2,'strike':2,'hit':3,'clink':2,'hurt':2,
            'step-dirt':4,'step-iron':4,'wood':2}
SINGLES = """win lose goal find kindle heal paper radio gate locked roar melt-door
throw splash swing reload-pistol reload-coach click arc crate glass tap""".split()
EXPECTED = set(LOOPS+SINGLES+[f'{k}{i+1}' for k,v in FAMILIES.items() for i in range(v)])
failures = []


def read(path):
    with wave.open(str(path),'rb') as f:
        assert (f.getframerate(),f.getnchannels(),f.getsampwidth(),f.getcomptype())==(SR,2,2,'NONE')
        return np.frombuffer(f.readframes(f.getnframes()),'<i2').reshape(-1,2).T/32768


def references():
    old = b.OUT,b.rng
    try:
        with tempfile.TemporaryDirectory(dir='.') as folder, contextlib.redirect_stdout(io.StringIO()):
            b.OUT = Path(folder)
            b.start = time.monotonic()
            for j,fn in enumerate([b.fight,b.effects],1):
                b.rng = np.random.default_rng(b.SEED+j)
                fn()
            return {n:read(b.OUT/(n+'.wav')).mean(0) for n in
                    'battle moan1 moan2 pickup step-stone1 step-wood1 explosion pistol shotgun'.split()}
    finally:
        b.OUT,b.rng = old


def section(x,start=0,end=None):
    return x[round(start*SR):None if end is None else round(end*SR)]


def level(x,start=0,end=None):
    return db(rms(section(x,start,end)))


def frames(x,d=.005):
    n = round(SR*d)
    return db(np.sqrt(np.mean(x[:len(x)//n*n].reshape(-1,n)**2,axis=1)))


def require(ok,msg):
    if not ok:
        failures.append(msg)


def intent(name,x,bands,pk,lu,attack,active):
    """Each family gets a temporal or spectral test for its gameplay role."""
    sub,bass,low,warm,mid,pres,edge,air = bands
    k = name.rstrip('1234')
    dur = len(x)/SR
    def test(ok,msg):
        require(ok,name+' '+msg)
    def change(a,c):
        return level(x,*a)-level(x,*c)
    if name in LOOPS:
        test(60<=dur<=80 and abs(lu+18)<.15,'length and loudness')
        test(bass+low+warm>24 and mid+pres+edge>=20,'body and phone clarity')
        secs = frames(x,1)
        test(np.ptp(secs)>5 and secs.min()>-44,'breathing room without dropouts')
        if k=='music-title':
            # Hear the five unornamented pitches in the first few seconds.
            for beat,n,d in b.THEME:
                y = section(x,beat+.28,beat+.28+min(.44,d))
                f = np.fft.rfftfreq(len(y),1/SR)
                e = abs(np.fft.rfft(y*np.hanning(len(y))))**2
                test(e[abs(f-b.hz(n))<6].sum()/e.sum()>.06,'theme note '+str(n))
        if k=='music-works':
            # Recurrent cam and breathing valve over the bass.
            pulse = frames(filter_audio(x,330,2100),.02)
            period = round(3*.72/.02)
            corr = np.corrcoef(pulse[period:],pulse[:-period])[0,1]
            test(corr>.1 and pres+edge<9,'audible mechanism with space for warnings')
            print('    3-beat mechanical envelope correlation %.2f'%corr)
        if k=='music-tower':
            test(level(x,39,57)>level(x,0,16)+1,'chorale opens out')
        print('    1 s RMS span %.1f to %.1f dBFS'%(secs.min(),secs.max()))
    elif k=='win':
        test(6.6<dur<7.6 and 2.8<attack<4.1 and change((3.4,4),(6.4,7))>12,'resolution then decay')
    elif k=='lose':
        test(3.25<dur<3.8 and warm+low>52 and change((0,.5),(2.6,3))>13,'short, receding lower phrase')
    elif k=='goal':
        test(1<dur<1.36 and pk<-12 and mid>55 and level(x,.15,.25)>-35,'small second chime')
    elif k=='find':
        test(1.8<dur<2.3 and attack>.4 and low+warm>26,'delayed full chord')
    elif k=='kindle':
        hiss = filter_audio(x,1800,6500)
        test(level(hiss,.04,.25)>level(hiss,.68,1.1)+7 and change((.5,1),(.05,.13))>2,
             'match before full flame')
        test(low+warm>36 and active>2,'lingering warmth')
    elif k=='heal':
        test(attack<.21 and mid>38 and level(x,.2,.34)>-27,'immediate gulp and pitched release')
    elif k=='paper':
        test(pres+edge>71 and active>.53 and pk<-9,'soft extended rustle')
    elif k=='radio':
        test(.85<dur<1.17 and pres+edge>18 and mid>34 and change((.16,.49),(.8,.98))>10,
             'squelch, call and space for text')
    elif k=='gate':
        test(bass+low>31 and level(x,.7,2)>-27 and 2.45<attack<2.73,'long slide and massive stop')
    elif k=='locked':
        test(active<.67 and level(x,.14,.22)>-27 and change((0,.09),(.35,.49))>12,'second rattle and refusal')
    elif k=='roar':
        test(2.7<dur<3.4 and bass+low>10 and mid+pres>35 and lu>-14 and level(x,1.35,1.74)>-18,
             'chest, vowel and second surge')
    elif k=='melt-door':
        test(pres+edge>11 and 1<attack<1.9 and active>2.65 and sub+bass+low>32,'steam, collapse and pooling')
    elif k=='moan-high':
        test(dur<2 and level(x,.09,.23)>-22 and pres>9,'urgent bright voice')
        test(frames(x,.05)[5:12].min()<level(x,.1,.25)-6,'breath catches')
    elif k=='rise':
        early = section(x,.14,.43)
        late = section(x,.88,1.13)
        test(level(filter_audio(late,650,2370))-level(filter_audio(early,650,2370))>3
             and level(x,1.16,1.47)>-26,'upward friction then standing weight')
    elif k=='strike':
        test(.32<attack<.51 and level(x,0,.091)>-24 and active<.8,'early warning, half-second swing')
    elif k=='hit':
        test(dur<.45 and attack<.03 and low+warm>34 and active<.29,'quick yielding thump')
    elif k=='clink':
        test(dur<.45 and pres+edge>74 and active>.23,'ringing deflection')
    elif k=='throw':
        test(.22<attack<.56 and level(x,.57,.74)>-29,'wind-up and whistle in flight')
    elif k=='splash':
        test(attack<.07 and mid+pres>38 and active>.82,'wet landing, spreading drops')
    elif k=='hurt':
        test(attack<.086 and low+warm>12 and mid+pres>40 and change((0,.14),(.35,.49))>7,'body and breath')
    elif k=='swing':
        test(.11<attack<.3 and active<.54 and mid+pres>29,'fast close air pass')
    elif k.startswith('reload'):
        coach = k.endswith('coach')
        test(len(x)==round(SR*(1.6 if coach else 1.1)),'exact wait')
        for at in ([.08,.24,.64,1.056] if coach else [.08,.24,.52,.703]):
            test(level(x,at,at+.05)>-31,'action at %.3f'%at)
        test(level(filter_audio(x,710,3600),dur-.061,dur-.012)>-23,'ready catch')
    elif k in ('click','tap'):
        test(dur<.25 and pres>13 and pk<(-12 if k=='tap' else -7),'short restrained hardware')
    elif k=='arc':
        test(dur==.4 and mid+pres>43 and edge<11,'steady current body')
    elif k.startswith('step'):
        test(attack<.056 and lu<-24 and level(x,.09,.14)>-37,'subdued heel and toe')
        test((pres+edge>8 and active<.54) if k=='step-dirt' else
             (warm+mid>38 and active>.56),'grains or ringing plate')
    elif k=='wood':
        test(attack<.023 and low+warm>41 and active<.55,'solid board and short splinters')
    elif k=='crate':
        test(active>1 and level(x,.4,.72)>-31 and pres+edge>16,'splitting followed by falling boards')
    elif k=='glass':
        test(mid+pres>65 and level(x,1.21,1.36)>-50 and active>1.32,'ring and returning chain')
    else:
        raise ValueError(name)


def measure(name):
    x = read(Path('out')/(name+'.wav'))
    loop = name in LOOPS
    pk = db(truepeak(x,loop))
    lu = loudness(x)
    power = spectrum(x)
    dc = abs(x.mean(1)).max()
    mono = x.mean(0)
    corr = np.mean(x[0]*x[1])/(rms(x[0])*rms(x[1]))
    f = frames(mono)
    onset = np.flatnonzero(f>=max(f.max()-32,-52))[0]*220/SR
    attack = (np.argmax(f)+.5)*220/SR
    active = (np.flatnonzero(f>=f.max()-40)[-1]+1)*220/SR
    require(pk<-1.5 and dc<1e-5 and power[-1]<1 and corr>.08,name+' peak/DC/air/mono')
    if loop:
        slope = abs(x[:,0]-x[:,-1]).max()/rms(np.diff(x))
        require(slope<2,name+' seam')
        extra = ' seam %.3fx'%slope
    else:
        require(not x[:,[0,-1]].any(),name+' edge')
        if name.rstrip('12') not in ('moan-high','hurt','roar','rise','radio','kindle','melt-door'):
            require(onset<.015,name+' slow onset')
        extra = ''
    print(f'{name:14} {len(mono)/SR:5.2f} {pk:6.2f} {lu:5.1f} '+''.join(f'{v:5.1f}' for v in power)
          +f' {onset*1000:4.0f} {attack*1000:5.0f} {active:5.2f} {corr:5.2f} {dc:7.1e}'+extra)
    intent(name,mono,power,pk,lu,attack,active)
    return mono


def pitch(x):
    # Strongest autocorrelation peak in voiced 70 ms windows. The first
    # maximum is often a vowel formant or second harmonic.
    values = []
    for y in np.lib.stride_tricks.sliding_window_view(x,3087)[::1764]:
        if rms(y)<.38*rms(x):
            continue
        r = np.fft.irfft(abs(np.fft.rfft(y,8192))**2)[:720]
        peaks = np.where((r[1:-1]>r[:-2]) & (r[1:-1]>r[2:]))[0]+1
        peaks = peaks[(peaks>96) & (r[peaks]>.33*r[0])]
        if len(peaks):
            values.append(SR/peaks[r[peaks].argmax()])
    return np.median(values) if values else 0


def comparisons(s):
    def fraction(n,lo,hi):
        x = s[n]
        return 100*(rms(filter_audio(x,lo,hi,order=6))/rms(x))**2
    hi = [fraction(k,1150,5000) for k in ['hit1','hit2','hit3','clink1','clink2']]
    print('1.15–5 kHz %, soft hits then shell',np.round(hi,1))
    require(min(hi[3:])-max(hi[:3])>48,'shell distinction')
    voices = ['moan1','moan2','moan-high1','moan-high2']
    fs = [pitch(s[k]) for k in voices]
    print('Pitch Hz, slow then fast',np.round(fs))
    require(min(fs[2:])>1.55*max(fs[:2])>0,'drip pitch separation')
    for n in ['pickup','find']:
        y = s[n]
        e = frames(y)
        print('%s 100–400 Hz %.1f%%, loudest frame %.0f ms, energy %.1f dB re 1 s FS'%
              (n,fraction(n,100,400),5*e.argmax(),db(np.linalg.norm(y)/np.sqrt(SR))))
    require(fraction('find',100,400)>fraction('pickup',100,400)+25 and
            np.linalg.norm(s['find'])>np.linalg.norm(s['pickup'])*1.34,'find greater than pickup')
    for material in ['dirt','iron']:
        levels = [level(s['step-'+material+str(i)]) for i in range(1,5)]
        print(material,'mono RMS dBFS',np.round(levels,1))
        require(np.ptp(levels)<3,'uneven '+material+' steps')


def overlap(x):
    hop = SR//5
    for jitter in [0,.018]:
        rng = np.random.default_rng(123)
        z = np.zeros(22*hop)
        for i in range(20):
            y = np.interp(np.arange(2*hop)*(1+rng.uniform(-jitter,jitter)),
                          np.arange(len(x)),x,right=0)
            z[i*hop:(i+2)*hop] += y
        steady = z[hop:20*hop]
        e = frames(steady,.02)
        spread = np.percentile(e,95)-np.percentile(e,5)
        print('Arc 20 starts, pitch +/-%.1f%%, 20ms RMS span %.2f, P95-P5 %.2f dB, peak %.2f dBTP'%
              (100*jitter,np.ptp(e),spread,db(truepeak(z[None]))))
        require(spread<(4.6 if jitter else 2) and db(truepeak(z[None]))<-1.5,'arc stability')


def bands(x):
    # Third-octave power in 40 ms Hann windows every 10 ms. Mono phone range.
    windows = np.lib.stride_tricks.sliding_window_view(x,1764)[::441]
    cut = np.searchsorted(np.fft.rfftfreq(1764,1/SR),315*2**(np.arange(13)/3))
    result = []
    for i in range(0,len(windows),128):
        p = abs(np.fft.rfft(windows[i:i+128]*np.hanning(1764)))**2
        result.append(np.add.reduceat(p,cut,axis=1)[:,:-1])
    return np.concatenate(result)


def fight(s):
    # One unattenuated weapon, footsteps, two moving voices and occasional blast.
    # No limiter: compare source powers before any common bus gain.
    mix = s['battle'].copy()
    for i,at in enumerate(np.arange(0,44,.57)):
        b.add(mix,at,s['shotgun' if i%5==2 else 'pistol'])
        b.add(mix,at+.036,s['hit'+str(1+i%3)])
    for i,at in enumerate(np.arange(0,44,.36)):
        b.add(mix,at,s['step-iron'+str(i%4+1)])
    for i,at in enumerate(np.arange(0,44,1.37)):
        b.add(mix,at,s['moan'+str(i%2+1)],.7)
    for at in [2.31,16.94,26.47,40.13]:
        b.add(mix,at,s['explosion'])
    beds = [bands(x) for x in [s['battle'],mix]]
    print('Phone masking, dB above battle / crowded fight, 10th percentile across 200 starts')
    print('Using second strongest exposed band in a 40 ms window within the indicated cue.')
    for n,start,end in [('strike1',0,.135),('strike2',0,.135),('moan-high1',0,.26),
                        ('moan-high2',0,.26),('hurt1',0,.14),('hurt2',0,.14),
                        ('reload-pistol',1.026,1.1),('reload-coach',1.526,1.6),
                        ('throw',0,.4),('roar',.2,.72),('rise1',.25,1),('rise2',.25,1)]:
        a = bands(section(s[n],start,end))
        scores = []
        for bed in beds:
            pos = np.linspace(0,len(bed)-len(a),200,dtype=int)
            noise = bed[pos[:,None]+np.arange(len(a))]
            # Ignore bands more than 20 dB down from this cue's strongest.
            margin = 10*np.log10((a+1e-10)/(noise+1e-10))
            margin[:,a<a.max()*.01] = -100
            best = np.sort(margin,axis=-1)[:,:,-2].max(1)
            scores.append(np.percentile(best,10))
        print(f'  {n:14} {scores[0]:5.1f} / {scores[1]:5.1f}')
        require(scores[0]>4 and scores[1]>0,n+' masked')
    # Hard case: a bullet hits at exactly the time of the shot, no travel delay.
    for n in ['hit1','hit2','hit3','clink1','clink2']:
        a = bands(s[n][:5292])
        scores = []
        for gun in ['pistol','shotgun']:
            bed = bands(s[gun][:5292])
            margin = 10*np.log10((a+1e-10)/(bed+1e-10))
            scores.append(margin[a>a.max()*.05].max())
        print(f'  {n:14} best band vs pistol / shotgun {scores[0]:5.1f} / {scores[1]:5.1f}')
        require(min(scores)>0,n+' lost in report')


def main():
    files = {p.stem for p in Path('out').glob('*.wav')}
    if EXPECTED-files:
        raise SystemExit('Missing '+str(sorted(EXPECTED-files)))
    print('Seconds, 4x dBTP, LUFS, power % by upper frequency, first and max 5ms window (ms),')
    print('last -40 dB (s), stereo correlation and maximum channel DC.')
    print('name               s     TP  LUFS   60  100  200  400   1k   3k   8k  22k   on   max  last  corr      DC')
    signals = {}
    for n in sorted(EXPECTED):
        y = measure(n)
        if n not in LOOPS:
            signals[n] = y
    signals.update(references())
    comparisons(signals)
    overlap(signals['arc'])
    fight(signals)
    print(len(EXPECTED),'files checked.',len(failures),'outside targets.',*failures,sep=' ')
    if failures:
        raise SystemExit(1)


if __name__=='__main__':
    main()
