#!/opt/homebrew/bin/python3
"""Inspect rendered WAVs independently of the score. Usage: check.py [out]."""
from pathlib import Path
import json
import re
import subprocess
import sys
import wave
import numpy as np

folder = Path(sys.argv[1] if len(sys.argv)>1 else 'out')
sr = 44100
seconds = dict(kitchen=60,scribble=90,tap=.12,crayon=2,pop1=.18,pop2=.18,
               close=.5,right=.9,other=.4,turn=1,tick=.12,over=1.1,all=1.4,
               wipe=.5,undo=.2,heart=.35,win=2.6,join=.5)
scores = json.loads((folder/'music.json').read_text())
assert set(scores)=={'kitchen','scribble'}
issues = []
levels = {}
centers = {}

def require(ok,what):
    if not ok:
        issues.append(name+' '+what)

def db(power):
    return 10*np.log10(np.maximum(power,1e-15))

def meter(path):
    report = subprocess.run(['/opt/homebrew/bin/ffmpeg','-hide_banner','-nostats',
        '-i',str(path),'-af','ebur128=peak=true:framelog=verbose','-f','null','-'],
        capture_output=True,check=True,text=True).stderr.split('Summary:')[-1]
    return tuple(float(re.search(label+r':\s+(-?[0-9.]+)',report)[1])
                 for label in ('I','Peak','LRA'))

def short_level(x):
    # Direct biquad filtering with vectorized FFT convolution. EBU gating
    # isn't defined for clips shorter than a loudness measurement block.
    n = len(x)+4410
    z = np.exp(-2j*np.pi*np.fft.rfftfreq(n))
    h = np.ones(len(z),complex)
    for b,a in [([1.53084123,-2.65097999,1.16907908],[1,-1.66365511,.71259543]),
                ([1,-2,1],[1,-1.98916967,.98919904])]:
        h *= np.polyval(b[::-1],z)/np.polyval(a[::-1],z)
    y = np.fft.irfft(np.fft.rfft(x,n,axis=0)*h[:,None],n,axis=0)
    return db(np.sum(y*y)/len(x))-.691

def spectrum(m):
    n = 4096
    a = np.pad(m,(n//2,n//2))
    blocks = np.lib.stride_tricks.sliding_window_view(a,n)[::n//2]
    p = np.sum(abs(np.fft.rfft(blocks*np.hanning(n),axis=1))**2,axis=0)
    f = np.fft.rfftfreq(n,1/sr)
    p /= p.sum()
    return f,p

print('name       sec  level  dBTP  crest  mono  phone   Hz  >4k   detail')
for name,sec in seconds.items():
    path = folder/(name+'.wav')
    with wave.open(str(path),'rb') as f:
        assert (f.getframerate(),f.getnchannels(),f.getsampwidth())==(sr,2,2),name
        assert f.getnframes()==round(sec*sr),name
        x = np.frombuffer(f.readframes(f.getnframes()),'<i2').reshape(-1,2)/32768.
    lufs,peak,lra = meter(path)
    level = lufs if name in scores else short_level(x)
    levels[name] = level
    require(peak < -1.5,'exceeds peak ceiling')
    require(abs(x.mean(axis=0)).max()<.001,'DC')
    m = x.mean(axis=1)
    power = np.mean(x*x)
    crest = peak-db(power)
    mono = db(np.mean(m*m)/power)
    require(mono> -1.5,'mono loss')
    f,p = spectrum(m)
    phone = db(p[(f>300)&(f<6000)].sum())
    centroid = centers[name] = sum(f*p)
    high = db(p[f>4000].sum())
    detail = ''
    if name in scores or name=='crayon':
        # Inspect both value and slope across the actual circular splice.
        edge = np.vstack([x[-1102:],x[:1102]])
        for k in (1,2):
            dif = np.diff(edge,n=k,axis=0)
            z = abs(dif[1102-k:1102]).max()/np.sqrt(np.mean(dif*dif))
            require(z<7,'unusual splice difference order '+str(k))
            detail += f' d{k}={z:.2f}'
        if name in scores:
            info = scores[name]
            bars = info['bars']
            assert info['seconds']==sec==bars*info['beats_per_bar']*60/info['bpm']
            require(abs(level+18)<=.5,'music loudness')
            bar_power = np.array([db(np.mean(seg*seg)) for seg in np.array_split(m,bars)])
            blocks = db(np.mean(m.reshape(-1,4410)**2,axis=1))
            detail += (f' LRA={lra:.1f} bar spread={np.ptp(bar_power):.1f}'
                       f' 100ms p05/p95={np.percentile(blocks,5):.1f}/{np.percentile(blocks,95):.1f}')
        else:
            blocks = db(np.mean(m.reshape(-1,2205)**2,axis=1))
            ac = np.fft.irfft(abs(np.fft.rfft(m))**2)
            rep = abs(ac[441:len(m)//2]).max()/ac[0]
            detail += f' 50ms spread={np.ptp(blocks):.2f} corr={rep:.3f}'
            require(rep<.08 and np.ptp(blocks)<3,'crayon periodicity or swell')
    else:
        onset = np.nonzero(np.max(abs(x),axis=1)>.001)[0][0]/44.1
        require(onset<3,'late onset')
        require(abs(x[[0,-1]]).max()<.0002,'edge click risk')
        detail = f' onset={onset:.2f}ms'
    print(f'{name:9} {sec:5.2f} {level:6.1f} {peak:5.1f} {crest:6.1f} {mono:5.1f} {phone:6.1f} {centroid:4.0f} {high:5.1f} {detail}')
small = np.mean([levels[k] for k in ['tap','pop1','pop2','tick','undo']])
large = np.mean([levels[k] for k in ['win','all']])
print(f'Frequent vs big events: {large-small:.1f} dB. Music uses LUFS, cues use ungated K-weighted mean.')
if not 7<=large-small<=9:
    issues.append('effect hierarchy')
if centers['tick']<2*max(centers['pop1'],centers['pop2']):
    issues.append('tick/pop spectral separation')
if issues:
    sys.exit(', '.join(issues))
print('PASS')
