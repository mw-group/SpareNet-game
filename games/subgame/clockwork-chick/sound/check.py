"""Run after make.py. FFmpeg measures true peaks and integrated programme levels."""
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

FF = '/opt/homebrew/bin/ffmpeg'
SR = 44100
MUSIC = dict(shelf=60,belt=60,tower=60,chase=40)
FX = dict(select=.18,wings=.6,pound=.5,flip=.3,spin=.25,key=1,heart=.7,
          hurt=.45,boing=.65,paper=.25,roll=.5,clock=1.1,win=3.2,fail=1.9)
for group, n, duration in [('jump',3,.22),('land',3,.12),('stomp',2,.32),('crate',2,.45),
                           ('gear',2,.35),('sweeper',2,.6)]:
    for i in range(1,n+1):
        FX[group+str(i)] = duration

def measure(file):
    cmd = [FF,'-nostats','-hide_banner','-i',str(file),'-af',
           'ebur128=peak=true:framelog=verbose','-f','null','-']
    report = subprocess.run(cmd,check=True,capture_output=True,text=True).stderr.split('Summary:')[-1]
    return tuple(float(re.search(p+r'\s+(-?[\d.]+)',report)[1]) for p in ('I:', 'Peak:', 'LRA:'))


def db(p):
    return 10*np.log10(np.maximum(p,1e-15))


def spectrum(x):
    # Sum K-weighted spectral energy across channels, independently of FFmpeg's gate.
    size = 65536
    f = np.fft.rfftfreq(size,1/SR)
    z = np.exp(-2j*np.pi*f/SR)
    h = (1.53084123-2.65097999*z+1.16907908*z*z)/(1-1.66365511*z+.71259543*z*z)
    h *= (1-2*z+z*z)/(1-1.98916967*z+.98919904*z*z)
    p = np.zeros_like(f)
    for i in range(0,len(x),size):
        p += (np.abs(np.fft.rfft(x[i:i+size],size,axis=0))**2).sum(axis=1)
    p *= 2/(len(x)*size)
    weighted = db((p*abs(h)**2).sum())-.691
    phone = db(p[(f>300)&(f<6200)].sum()/p.sum())
    high = db(p[f>5000].sum()/p.sum())
    return weighted,phone,high


def fingerprint(x):
    # Compare envelopes in auditory bands at short, absolute time intervals.
    y = np.pad(x.mean(axis=1),(0,SR*4-len(x)))[:SR*4].reshape(-1,882)
    spec = abs(np.fft.rfft(y*np.hanning(882),axis=1))**2
    edges = [0,3,5,7,10,14,20,28,40,56,80,112,160,224,442]
    feat = np.add.reduceat(spec,edges[:-1],axis=1)**.39
    return feat.ravel()/np.linalg.norm(feat)


def chase_test(sounds):
    # A mono phone stress test. Alternate the two pickups at maximum rate
    # and pitch them up through a pentatonic run. Compare warnings against
    # that bed in third-octave bands, in 60 ms windows, at many start times.
    bed = sounds['chase'].copy()
    rise = (0,2,5,7,9,12)
    for j,i in enumerate(range(0,len(bed),SR//4)):
        gear = sounds['gear'+str(1+j%2)]
        src = np.arange(0,len(gear),2**(rise[j%len(rise)]/12))
        y = np.interp(src,np.arange(len(gear)),gear)
        bed[i:i+len(y)] += y[:len(bed)-i]
    length = round(.06*SR)
    window = np.hanning(length)
    bins = np.fft.rfftfreq(length,1/SR)
    edges = np.searchsorted(bins,315*2**(np.arange(14)/3))
    def bands(x):
        blocks = x[:len(x)//length*length].reshape(-1,length)
        energy = abs(np.fft.rfft(blocks*window))**2
        return np.add.reduceat(energy,edges,axis=1)[:,:-1]
    background = bands(bed)
    for name in ('hurt','sweeper1','sweeper2','jump1'):
        cue = bands(sounds[name])
        mask = np.lib.stride_tricks.sliding_window_view(background,len(cue),axis=0).swapaxes(1,2)
        loudest = cue.argmax(axis=1)
        idx = np.arange(len(cue)), loudest
        margin = db(cue[idx])-db(mask[:,idx[0],idx[1]])
        # Ignore the quiet tail. Report the median margin at each placement.
        active = cue[idx]>cue.max()*.1
        p10,med = np.percentile(np.median(margin[:,active],axis=1),[10,50])
        print(f'{name} over chase + gears, dominant band margin P10 {p10:.1f} dB, median {med:.1f} dB')


def main(folder):
    errors = []
    def expect(condition, problem):
        if not condition:
            errors.append(problem)
    meta = json.loads((folder/'music.json').read_text())
    expect(set(meta)==set(MUSIC),'Music metadata keys')
    files = {f.stem for f in folder.glob('*.wav')}
    expect(files==set(MUSIC)|set(FX),f'File set differs by {files.symmetric_difference(set(MUSIC)|set(FX))}')
    features, levels, sounds = {}, {}, {}
    print('File       sec   dBTP   K dB  phone   >5k   mono   edge          timing')
    for name, duration in {**MUSIC,**FX}.items():
        file = folder/(name+'.wav')
        with wave.open(str(file)) as wav:
            expect(wav.getparams()[:3]==(2,2,SR),name+' format')
            x = np.frombuffer(wav.readframes(wav.getnframes()),dtype='<i2').reshape(-1,2)/32768.
        expect(len(x)==round(SR*duration),name+' duration')
        if name in ('chase','gear1','gear2','hurt','sweeper1','sweeper2','jump1'):
            sounds[name] = x.mean(axis=1)
        lufs, tp, lra = measure(file)
        expect(tp < -1.5,name+' true peak')
        k, phone, high = spectrum(x)
        mono = db((x.mean(axis=1)**2).mean()/(x*x).mean())
        expect(-2.5<mono<0,name+' mono or cancellation')
        expect(phone>-11,name+' low phone energy')
        expect(np.max(abs(x.mean(axis=0)))<.002,name+' DC')
        if name in MUSIC:
            m = meta[name]
            expect(all(type(m[key]) is int and m[key]>0 for key in ('beats_per_bar','bars')),name+' bars')
            expect(m['seconds']==60*m['beats_per_bar']*m['bars']/m['bpm']==len(x)/SR,name+' loop length')
            expect(abs(lufs+18)<.65,name+' loudness')
            step = abs(x[0]-x[-1]).max()
            typical = np.percentile(abs(np.diff(np.vstack([x[-4410:],x[:4410]]),axis=0)),99.95)
            expect(step<typical*1.2,name+' unusually large wrap step')
            timing = f'{lufs:.1f} LUFS  range {lra:.1f} LU  wrap/99.95% {step/typical:.2f}'
        else:
            step = abs(x[[0,-1]]).max()
            expect(step<.0002,name+' edge click')
            idx = np.flatnonzero(np.max(abs(x),axis=1)>.001)
            onset = idx[0]*1000/SR
            expect(onset<2,name+' late attack')
            trace = np.cumsum(np.sum(x*x,axis=1))
            length = np.searchsorted(trace,.95*trace[-1])/SR
            timing = f'{onset:4.2f} ms onset  95% by {length:.3f}s'
            levels[name] = k
            features[name] = fingerprint(x)
        print(f'{name:9} {duration:5.2f} {tp:6.1f} {k:6.1f} {phone:6.1f} {high:6.1f} {mono:6.2f} {step:7.5f}  {timing}')
    soft = [v for key,v in levels.items() if key.startswith(('gear','jump','land','select'))]
    big = [levels[key] for key in ('key','win','clock')]
    gap = np.mean(big)-np.mean(soft)
    print(f'Frequent to rare gap {gap:.2f} dB (full-clip K-weighted)')
    expect(abs(gap-8)<1.25,'effect balance')
    pairs = sorted([(features[a]@features[b],a,b) for a in FX for b in FX if a<b],reverse=True)
    same = lambda a,b: a.rstrip('123')==b.rstrip('123')
    print('Closest different events', ' '.join(f'{a}/{b} {s:.2f}' for s,a,b in
          [(s,a,b) for s,a,b in pairs if not same(a,b)][:5]))
    print('Variants', ' '.join(f'{a}/{b} {s:.2f}' for s,a,b in pairs if same(a,b)))
    expect(all(s<.999999 for s,a,b in pairs),'duplicate effects')
    chase_test(sounds)
    if errors:
        raise SystemExit('Check failed: '+', '.join(errors))
    print('Passed',len(files),'files. Phone, high and mono columns show relative energy in dB.')


if __name__=='__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
