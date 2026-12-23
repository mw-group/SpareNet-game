"""Independent delivery checks. Run /opt/homebrew/bin/python3 check.py [folder]."""
import json
from pathlib import Path
import re
import subprocess
import sys
import wave

import numpy as np

SR = 44100
FFMPEG = '/opt/homebrew/bin/ffmpeg'
TIMES = dict(club=65,sky=100,tap=.12,engine=2,wind=4,rain=4,radio1=.35,radio2=.35,
             ring=.9,flaps=.7,stall=.5,chirp1=.45,chirp2=.45,thump=.55,step=1.2,
             stop=1.3,drop=.6,chute=.6,balloon=1,splash=1.4,crash=1.1,boom=3.2,
             star=.9,win=2.6,oh=1.2)
BEDS = {'engine','rain','wind'}
SONGS = {'club','sky'}


def db(power):
    return 10*np.log10(np.maximum(1e-14,power))


def meter(file):
    # Zero padding makes the short sounds measurable, including their release.
    # Score loops are measured exactly once with no leading or trailing zeros.
    filt = '' if file.stem in SONGS|BEDS else 'apad=pad_dur=0.4,'
    run = subprocess.run([FFMPEG,'-hide_banner','-nostats','-i',str(file),
                          '-af',filt+'ebur128=peak=true','-f','null','-'],
                         capture_output=True,check=True,text=True)
    summary = run.stderr.split('Summary:')[-1]
    integrated, peak = [float(re.search(k+r':\s+([-\d.]+)',summary)[1]) for k in ('I','Peak')]
    moments = np.array([float(v) for v in re.findall(r' M:\s*([-\d.]+)',run.stderr)])
    return integrated, peak, np.max(moments[3:])


def seam(x):
    # First and second differences across the wrap, in typical interior units.
    edge = np.concatenate((x[-2:],x[:2]))
    return max(np.max(abs(np.diff(edge,n=k,axis=0)[2-k:2])) /
               np.sqrt(np.mean(np.diff(x,n=k,axis=0)**2)) for k in (1,2))


def spectral(mid):
    # Approximate mono phone passband, plus narrow-line energy and brightness.
    frames = np.pad(mid,(0,4096-len(mid)%4096)).reshape(-1,4096)
    p = np.abs(np.fft.rfft(frames*np.hanning(4096)))**2
    f = np.fft.rfftfreq(4096,1/SR)
    total = p.sum()
    phone = db(p[:,(f>=300)&(f<7000)].sum()/total)
    high = db(p[:,f>=2700].sum()/total)
    shape = np.histogram(f,bins=np.geomspace(39,14000,32),weights=p.sum(0))[0]
    profile = np.sqrt(shape/shape.sum())
    return phone, high, profile


def main(folder):
    issues = []
    def need(ok, msg):
        if not ok:
            issues.append(msg)

    files = {p.stem for p in folder.glob('*.wav')}
    if files != TIMES.keys():
        raise ValueError(f'Unexpected or missing files: {files ^ TIMES.keys()}')
    score = json.loads((folder/'music.json').read_text())
    need(score.keys()==SONGS,'score entries')
    levels, profiles, variants, flight = {}, {}, {}, {}
    print('            sec    LUFS-I   dBTP     Mmax   mono   phone   >2.7k   start or seam')
    for name,expected in TIMES.items():
        path = folder/(name+'.wav')
        with wave.open(str(path),'rb') as src:
            n = src.getnframes()
            need((src.getframerate(),src.getnchannels(),src.getsampwidth())==(SR,2,2), name+' format')
            x = np.frombuffer(src.readframes(n),'<i2').astype(float).reshape(-1,2)/32768
        length = n/SR
        need(abs(length-expected)<=expected*.05,name+' duration')
        integrated, peak, m = meter(path)
        levels[name] = m
        need(peak < -1.5,name+' peak')
        need(peak > -36 and np.max(abs(x))<.999,name+' silent or clipped')
        need(np.max(np.abs(x.mean(0)))<.003,name+' DC')
        mid = x.mean(1)
        mono = db(np.mean(mid**2)/np.mean(x**2))
        phone, high, profiles[name] = spectral(mid)
        need(mono>-3.5,name+' mono loss')
        need(phone>-9,name+' phone band loss')
        if name in BEDS or name in ('sky','stall','ring'):
            flight[name] = mid
        if name in SONGS|BEDS:
            z = seam(x)
            note = f'{z:.2f} sigma'
            need(z<5,name+' wrap anomaly')
        else:
            start = np.flatnonzero(np.max(abs(x),axis=1)>.0015)[0]*1000/SR
            note = f'{start:.2f} ms'
            need(start<6,name+' onset')
            need(np.max(abs(x[[0,-1]]))<=2/32768,name+' edges')
        print(f'{name:10}{length:6.2f}   {integrated:6.1f}  {peak:6.1f}   {m:6.1f}  {mono:5.1f}  {phone:6.1f}  {high:6.1f}   {note}')
        if name in SONGS:
            spec = score[name]
            bars = spec['bars']
            need(isinstance(bars,int) and bars>0,name+' bars')
            exact = bars*60*spec['beats_per_bar']/spec['bpm']
            need(abs(length-exact)<.5/SR and spec['seconds']==length,name+' bar length')
            need(abs(integrated+18)<=.5,name+' music loudness')
            e = db(np.mean(mid.reshape(bars,-1)**2,axis=1))
            print('  bar RMS in dBFS', ' '.join(str(round(v)) for v in e))
            need(e.max()-e.min()<17,name+' dynamic range')
        if name in BEDS:
            # A local burst or hole could mark the start of every repetition.
            frames = mid.reshape(-1,SR//10)
            energy = db(np.mean(frames**2,axis=1))
            h = np.abs(np.fft.rfft(mid*np.hanning(n)))**2
            strongest = np.argmax(h)
            print(f'  100 ms range {np.ptp(energy):.2f} dB, largest bin {strongest/length:g} Hz, {db(h.max()/h.sum()):.1f} dB share')
            need(np.ptp(energy)<4,name+' repeating level change')
        if name[-1] in '12':
            variants[name] = mid

    for pair in ('radio','chirp'):
        a,b = pair+'1',pair+'2'
        likeness = profiles[a]@profiles[b]
        corr = np.corrcoef(variants[a],variants[b])[0,1]
        print(f'{pair} variants, spectral similarity {likeness:.3f}, correlation {corr:.3f}')
        need(likeness>.78 and abs(corr)<.95,pair+' variation')
    common = ['tap','engine','wind','rain','radio1','radio2','ring','flaps']
    rare = ['boom','win','crash']
    gap = np.mean([levels[k] for k in rare])-np.mean([levels[k] for k in common])
    print(f'Mean momentary loudness gap {gap:.2f} dB')
    need(6<=gap<=10,'effect hierarchy')
    need(levels['stall']>levels['engine']+4,'stall warning')
    # In-flight test with the music fader at -12 dB. Sweep the cue over the
    # entire score, including coincident prop harmonics at three speeds.
    sky = flight['sky']*10**(-12/20)
    for name, lo, hi, seconds in [('stall',820,1020,.4),('ring',820,1410,.2)]:
        w = round(seconds*SR)
        freq = np.fft.rfftfreq(w,1/SR)
        keep = (freq>=lo)&(freq<=hi)
        def power(x):
            frames = x[:len(x)//w*w].reshape(-1,w)
            return np.mean(abs(np.fft.rfft(frames)[:,keep])**2,axis=1)
        cue = power(flight[name][:w])[0]
        bed = sky + np.resize(flight['wind'],sky.shape) + np.resize(flight['rain'],sky.shape)
        margins = []
        for speed in (.78,1,1.32):
            engine = flight['engine']
            turn = np.arange(len(sky))*speed
            prop = np.interp(turn,np.arange(len(engine)),engine,period=len(engine))
            margins.extend(db(cue/power(bed+prop)))
        print(f'{name} in-band margin over flight mix, 5th percentile {np.percentile(margins,5):.1f} dB')
        if name=='stall':
            need(np.min(margins)>3,'stall masking')
    if issues:
        raise SystemExit('Review: '+', '.join(issues))
    print('All delivery checks passed.')


if __name__=='__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
