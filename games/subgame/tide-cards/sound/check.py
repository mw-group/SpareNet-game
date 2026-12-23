"""Measure the delivered files. Run after make.py, with the same folder argument."""
import sys
import json
import subprocess
import re
import wave
from pathlib import Path

import numpy as np

SR = 44100
EXPECTED = dict(beach=32*4*60/90,tap=.12,nope=.25,take1=.25,take2=.25,take3=.25,
                turn1=.22,turn2=.22,undo=.3,up1=.9,up2=.9,down1=.9,down2=.9,
                splash=.5,bucket=.9,star=.7,win=2.4,lose=1.8)
ROOT = Path(sys.argv[1] if len(sys.argv)>1 else 'out')
errors = []


def require(ok,message):
    if not ok:
        errors.append(message)


def read(name):
    path = ROOT/(name+'.wav')
    with wave.open(str(path),'rb') as f:
        require(f.getparams()[:3]==(2,2,SR),name+' format')
        require(f.getnframes()==round(EXPECTED[name]*SR),name+' frame count')
        x = np.frombuffer(f.readframes(f.getnframes()),'<i2').reshape(-1,2)/32768.
    # Pad tiny files for the 400 ms EBU meter only.
    result = subprocess.run(['/opt/homebrew/bin/ffmpeg','-nostdin','-hide_banner','-i',
        str(path),'-af','apad=whole_dur=0.4,ebur128=peak=true:framelog=verbose',
        '-f','null','-'],capture_output=True,check=True,text=True).stderr.split('Summary:')[-1]
    lufs = float(re.search(r'I:\s+([-0-9.]+) LUFS',result)[1])
    peak = float(re.search(r'Peak:\s+([-0-9.]+) dBFS',result)[1])
    require(peak < -1.5,name+' true peak')
    if name=='beach':
        require(abs(lufs+18)<=.5,'music level')
    return x,lufs,peak


def db(power):
    return 10*np.log10(np.maximum(power,1e-15))


def response(f):
    # ITU K weighting, bilinear transform at 44.1 kHz.
    z = np.exp(-2j*np.pi*f/SR)
    k = np.tan(np.pi*1681.974450955533/SR)
    q = .7071752369554196
    h = 10**(3.999843853973347/20)
    b = h**.4996667741545416
    shelf = (h*(1-z)**2 + b*k/q*(1-z*z)+k*k*(1+z)**2)/(
        (1-z)**2+k/q*(1-z*z)+k*k*(1+z)**2)
    k = np.tan(np.pi*38.13547087602444/SR)
    q = .5003270373238773
    hp = (1+k/q+k*k)*(1-z)**2/((1-z)**2+k/q*(1-z*z)+k*k*(1+z)**2)
    return abs(shelf*hp)**2


def measure(x):
    # Overlapping windows are short enough for the button and initial impacts.
    n = round(.12*SR)
    segments = np.lib.stride_tricks.sliding_window_view(x,n,axis=0)[::n//8]
    f = np.fft.rfftfreq(n,1/SR)
    k = response(f)
    levels, mobile = [],[]
    spectrum = np.zeros(len(f))
    for i in range(0,len(segments),100):
        ft = np.fft.rfft(segments[i:i+100],axis=-1)/n
        power = 2*np.sum(abs(ft)**2,axis=1)*k
        spectrum += power.sum(0)
        levels.extend(db(power.sum(1))-.691)
        mask = (f>=380)&(f<=5000)
        mobile.extend(db((abs(ft.mean(1)[:,mask])**2*4*k[mask]).sum(1))-.691)
    edges = [0,140,380,1000,2400,5000,22051]
    bands = np.histogram(f,bins=edges,weights=spectrum)[0]
    return np.array(levels),np.array(mobile),db(bands/spectrum.sum()),f[spectrum.argmax()]


def direction(x):
    centers = []
    for i in [0,.35]:
        seg = x[round(i*SR):round((i+.35)*SR)].mean(1)
        p = abs(np.fft.rfft(seg*np.hanning(len(seg))))**2
        f = np.fft.rfftfreq(len(seg),1/SR)
        centers.append(round(np.dot(p,f)/p.sum()))
    return centers


def phone_bands(x):
    # One 40 ms frame per row, folded to mono in seven bands.
    n = 1764
    y = x[:len(x)//n*n].mean(1).reshape(-1,n)
    f = np.fft.rfftfreq(n,1/SR)
    power = (abs(np.fft.rfft(y*np.hanning(n)))/n)**2 * (4/.375) * response(f)
    edges = np.searchsorted(f,[380,535,750,1050,1500,2200,3300,5000])
    return np.stack([power[:,a:b].sum(1) for a,b in zip(edges,edges[1:])],axis=1)


def gameplay(clips):
    # Audibility proxy. Compare the strongest exposed band with the score at
    # different points in the groove. Include paired card and wave events.
    bed = phone_bands(clips['beach'])
    starts = np.linspace(0,len(bed)-1,192).astype(int)
    cues = {n:phone_bands(x) for n,x in clips.items() if n!='beach'}
    print('Phone band margins in dB, 10th percentile across 192 cue positions')
    for name,x in cues.items():
        backing = bed[(starts[:,None]+np.arange(len(x)))%len(bed)]
        margins = []
        others = [None]
        if name.startswith('take'):
            others = ['up1','up2','down1','down2']
        if name.startswith(('up','down')):
            others = ['take1','take2','take3']
        for other in others:
            mask = backing.copy()
            if other:
                length = min(len(cues[other]),len(x))
                mask[:,:length] += cues[other][:length]
            # Reject benefits from comparing two nearly silent bands.
            delta = db(x)-db(mask+10**(-45/10))
            margins.append(np.percentile(delta.max(axis=(1,2)),10))
        require(min(margins)>3,name+' vulnerable to masking')
        print(f'{name} {min(margins):.1f}',end='  ')
    print()


def main():
    meta = json.loads((ROOT/'music.json').read_text())['beach']
    require(meta==dict(bpm=90,beats_per_bar=4,bars=32,seconds=EXPECTED['beach']),'timing metadata')
    print('LUFS pads to 400 ms for short cues. K120 and phone show maximum 120 ms level.')
    print('Band shares in dB with edges 140, 380, 1000, 2400 and 5000 Hz.')
    print('name     sec   LUFS    TP  K120 phone   mono   peakHz    relative band energy       onset ms')
    loud, pitches, waves, clips = {},{},{},{}
    for name in EXPECTED:
        x,lufs,peak = read(name)
        clips[name] = x
        levels,mobile,bands,pitch = measure(x)
        mono = db(np.mean(x.mean(1)**2)/np.mean(x*x))
        loud[name] = max(levels)
        pitches[name] = pitch
        onset = np.argmax(abs(x).max(1)>.001)*1000/SR
        require(mono>-2,name+' mono cancellation')
        require(np.isfinite(levels.max()) and levels.max()>-40,name+' silence')
        require(np.isfinite(mobile.max()) and mobile.max()>-35,name+' phone level')
        print(f'{name:7} {len(x)/SR:5.2f} {lufs:6.1f} {peak:5.1f} {max(levels):5.1f} '
              f'{max(mobile):5.1f} {mono:6.2f} {pitch:7.0f}  '+''.join(f'{a:5.0f}' for a in bands)+f' {onset:6.2f}')
        if name=='beach':
            edge = np.max(abs(x[-1]-x[0]))
            ref = np.percentile(abs(np.diff(x,axis=0)),99.9)
            print(f'Loop join step {edge:.6f} vs 99.9th percentile step {ref:.6f}')
            require(edge<ref,'loop discontinuity')
            print('Music p10/50/90, full and phone',np.round(np.percentile([levels,mobile],[10,50,90],axis=1).T,1))
        else:
            require(onset < 5, name+' late start')
            require(np.max(abs(x[[0,-1]]))<.0001,name+' edge click')
        if name.startswith(('up','down')):
            waves[name] = direction(x)
    print('Wave centroids, first to second 350 ms',waves)
    for name, (a,b) in waves.items():
        require((b>a)==name.startswith('up'),name+' direction')
    takes = [pitches['take'+str(i)] for i in [1,2,3]]
    require(all(abs(p/q-1)<.035 for p,q in zip(takes,[587.33,739.99,880])),'take pitches')
    freq = [v for n,v in loud.items() if n.startswith(('take','turn','up','down','tap'))]
    rare = [loud[n] for n in ['bucket','star','win','lose']]
    gap = np.mean(rare)-np.mean(freq)
    print(f'Frequent to rare difference {gap:.1f} dB')
    require(6<=gap<=10,'event dynamics')
    for family in ['turn','up','down']:
        a,b = (clips[family+str(i)].mean(1) for i in [1,2])
        require(abs(np.corrcoef(a,b)[0,1])<.95,family+' variants too similar')
    gameplay(clips)
    if errors:
        raise SystemExit('Review '+', '.join(errors))
    print('All checks passed.')


if __name__=='__main__':
    main()
