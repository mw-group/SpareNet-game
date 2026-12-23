"""Audit a Hedgehog Basket export. Run with the same folder argument as make.py."""
from pathlib import Path
import json
import re
import subprocess
import sys
import wave
import numpy as np

SR = 44100
EXPECTED = dict(forest=90,tap=.12,nope=.25,leaf1=.25,leaf2=.25,leaf3=.25,
                leaf4=.25,sweep=.6,pick1=.45,pick2=.45,sign1=.2,sign2=.2,
                unsign=.18,ouch=.6,hint=.8,star=.7,win=2.4,lose=1.8)
FFMPEG = '/opt/homebrew/bin/ffmpeg'


def scan(path, music):
    # FFmpeg needs a full 400 ms block even for an 80 ms impulse.
    af = '' if music else 'apad=pad_dur=0.4,'
    cmd = [FFMPEG,'-hide_banner','-nostats','-i',str(path),'-af',
           af+'ebur128=peak=true:framelog=verbose','-f','null','-']
    report = subprocess.run(cmd, capture_output=True,text=True,check=True).stderr
    return tuple(float(re.findall(expr,report)[-1]) for expr in
                 (r'I:\s+([-.\d]+) LUFS',r'Peak:\s+([-.\d]+) dBFS'))


def db(p):
    return 10*np.log10(np.maximum(p,1e-13))


def read(path):
    with wave.open(str(path),'rb') as w:
        assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(SR,2,2),path
        return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768.


def metrics(x):
    # Spectral energy, K-weighted short windows and a limited-bandwidth
    # mono proxy for a small loudspeaker. Sum both channels for loudness.
    n = len(x)
    f = np.fft.rfftfreq(n,1/SR)
    q = np.exp(-2j*np.pi*f/SR)
    k = np.polyval([1.16907908,-2.65098,1.53084123],q)/np.polyval([.71259543,-1.66365511,1],q)
    k *= (1-q)**2/np.polyval([.98919904,-1.98916967,1],q)
    hp = ((1+(340/(f+.01))**6)*(1+(f/6600)**6))**-.5
    p = np.zeros(n)
    spec = np.zeros_like(f)
    mono = 0
    for ch in x.T:
        ft = np.fft.rfft(ch)
        mono += ft*.5
        spec += abs(ft)**2
        p += np.fft.irfft(ft*k,n)**2
    small = 2*np.fft.irfft(mono*k*hp,n)**2
    loss = db((abs(mono)**2).sum()*2/spec.sum())
    freqs = (0,180,450,900,2400,5500,22051)
    bands = db(np.array([spec[(f>=lo)&(f<hi)].sum() for lo,hi in zip(freqs,freqs[1:])])/spec.sum())
    def peak100(power):
        integral = np.r_[0,np.cumsum(power)]
        return db((integral[4410:]-integral[:-4410]).max()/4410)-.691
    return peak100(p),peak100(small),loss,bands,p,small


def band_power(x):
    # Half-octave bands of a mono signal over successive 40 ms windows.
    # Only the range likely to survive on a small speaker is counted.
    size = 1764
    a = x[:len(x)//size*size].mean(axis=1).reshape(-1,size)
    power = abs(np.fft.rfft(a*np.hanning(size)))**2
    bands = np.rint(14*2**(np.arange(10)/2)).astype(int)
    return np.add.reduceat(power,bands,axis=1)[:,:-1]


def audition_model(folder):
    music = read(folder/'forest.wav')
    fx = {n:read(folder/(n+'.wav')) for n in EXPECTED if n!='forest'}
    bed = band_power(music)
    print('Phone masking estimate, 10th percentile of strongest onset band over music in dB')
    for name,x in fx.items():
        # Compare the first quarter second against every music alignment.
        # Ignore faint sidebands and cap the advantage of a quiet background.
        p = band_power(x[:SR//4])
        i,j = np.nonzero(p >= p.max()*.12)
        energy = bed[(np.arange(len(bed))[:,None]+i)%len(bed),j]
        contrast = db(p[i,j]/(energy+.001*bed.sum(1).mean())).max(1)
        print(f'  {name} {np.percentile(contrast,10):.1f}',end='')
    print()
    # Unity gain stress test, including three successive stars and increasing
    # pickup pitch. Pitch increments and event offsets here are illustrative.
    rng = np.random.default_rng(149)
    events = []
    for i in range(300):
        t = 2*i+rng.uniform(.04,.35)
        events.append((t,'leaf'+str(i%4+1),0))
        if i%5==1:
            events.append((t+.22,'pick'+str(i%2+1),i//5%5))
        if i%5==3:
            events.append((t+.13,'sign'+str(i%2+1),0))
        if i%10==0:
            events.append((t+.10,'sweep',0))
        if i%9==2:
            events.append((t-.036,'tap',0))
        if i%25==4:
            events.append((t+.07,['nope','ouch','hint','unsign'][i//25%4],0))
    events.extend([(297.3,'lose',0),(596.1,'win',0)])
    events.extend((597.8+.42*j,'star',j*2) for j in range(3))
    peak = 0.
    for second in range(0,600,10):
        start = second*SR
        mix = music[(start+np.arange(10*SR))%len(music)].copy()
        for t,name,steps in events:
            i = round(t*SR)-start
            if i>=len(mix) or i+len(fx[name])<=0:
                continue
            x = fx[name]
            if steps:
                pos = np.arange(0,len(x),2**(steps/12))
                x = np.stack([np.interp(pos,np.arange(len(ch)),ch) for ch in x.T],axis=1)
            a,b = max(0,i),min(i+len(x),len(mix))
            if b>a:
                mix[a:b] += x[a-i:b-i]
        peak = max(peak,abs(mix).max())
    print(f'600 s simulation with {len(events)} cues, sample peak {db(peak**2):.2f} dBFS')
    return peak


def check(folder):
    meta = json.loads((folder/'music.json').read_text())['forest']
    sec = meta['bars']*meta['beats_per_bar']*60/meta['bpm']
    assert meta['seconds']==sec and meta['bars']%1==0
    problems = []
    print('file      seconds  LUFS    dBTP  K100 phone   mono  start ms   energy dB by band, cuts 180 450 900 2400 5500 Hz')
    levels = {}
    for name,length in EXPECTED.items():
        music = name=='forest'
        path = folder/(name+'.wav')
        x = read(path)
        if abs(len(x)/SR/length-1)>.10:
            problems.append(name+' duration')
        lu,tp = scan(path,music)
        if tp >= -1.5:
            problems.append(name+' true peak')
        peak,phone,loss,bands,p,small = metrics(x)
        levels[name]=peak
        start = np.nonzero(np.max(abs(x),axis=1)>.001)[0][0]*1000/SR
        if loss < -1:
            problems.append(name+' mono cancellation')
        if not music and (np.any(x[[0,-1]]) or start>5):
            problems.append(name+' onset or endpoint')
        # Screen for isolated sample discontinuities in 10 ms blocks.
        delta = np.diff(x,axis=0)
        delta = delta[:len(delta)//441*441].reshape(-1,441,2)
        if np.any(np.max(abs(delta),axis=1)>.012+11*np.std(delta,axis=1)):
            problems.append(name+' abrupt internal step')
        print(f'{name:8} {len(x)/SR:7.3f} {lu:6.1f} {tp:7.1f} {peak:5.1f} {phone:5.1f} {loss:6.2f} {start:7.2f}     ',
              ' '.join(f'{z:5.1f}' for z in bands))
        if music:
            if abs(lu+18)>.5 or len(x)!=round(sec*SR):
                problems.append('forest loudness or bar length')
            jumps = np.diff(np.r_[x[-4096:],x[:4096]],axis=0)
            edge = np.max(abs(jumps[4095]))
            rms = np.mean(jumps**2)**.5
            print(f'  seam step {edge:.6f} ({edge/rms:.2f} times local RMS step)')
            if edge>6*rms:
                problems.append('forest seam')
            bars = db(p.reshape(meta['bars'],-1).mean(axis=1))-.691
            for i in range(0,len(bars),8):
                print('  bars %2d-%2d'%(i+1,i+8),np.round(bars[i:i+8],1))
            for label,power in [('stereo',p),('phone',small)]:
                w = db(power.reshape(-1,4410).mean(axis=1))-.691
                print('  music 100 ms',label,'p5/25/50/75/95',np.round(np.percentile(w,[5,25,50,75,95]),1))
    gap = np.mean([levels[n] for n in ['win','lose','ouch']])-np.mean(
        [levels[n] for n in ['tap','leaf1','leaf2','leaf3','leaf4']])
    print(f'Rare vs frequent, loudest K-weighted 100 ms, {gap:.2f} dB')
    if abs(gap-8)>1.5:
        problems.append('frequent vs rare balance')
    if audition_model(folder)>=1:
        problems.append('simulated mix clipping')
    if problems:
        raise SystemExit('Check failed for '+', '.join(problems))
    print('All format, level, duration, onset, mono and seam checks passed.')


if __name__=='__main__':
    check(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
