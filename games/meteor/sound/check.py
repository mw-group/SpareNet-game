#!/opt/homebrew/bin/python3
"""Audit the delivered PCM independently of the renderer. Run after make.py."""
from pathlib import Path
import json
import re
import subprocess
import sys
import wave
import numpy as np

SR = 44100
FF = '/opt/homebrew/bin/ffmpeg'
LOOPS = {'title':48,'night':96,'shower':72}
DUR = dict(LOOPS)
for seconds, names in [
    (.12,'tap'),(.25,'nope drop1 drop2'),(.3,'catch1 catch2 catch3'),
    (.45,'comet'),(.6,'link1 link2 gift fire'),(.7,'heart'),
    (.4,'gift-end block'),(.28,'dash1 dash2'),(.35,'through land1 land2 land3'),
    (.8,'land-big1 land-big2'),(.5,'ice hurt'),(.9,'warn'),
    (3.2,'win'),(2.2,'lose'),(1.2,'best')]:
    DUR.update(dict.fromkeys(names.split(),seconds))

def db(power):
    return 10*np.log10(np.maximum(power,1e-13))


def read(path):
    with wave.open(str(path),'rb') as w:
        assert (w.getframerate(),w.getnchannels(),w.getsampwidth(),w.getcomptype())==(SR,2,2,'NONE'),path
        data = w.readframes(w.getnframes())
    return np.frombuffer(data,dtype='<i2').astype(float).reshape(-1,2)/32768


def meter(path):
    # Add trailing zeros to the analysis path so even the shortest effects
    # register and the last partial 100 ms hop is included.
    cmd = [FF,'-hide_banner','-nostats','-i',str(path),'-af',
           'apad=pad_dur=0.4,ebur128=peak=true','-f','null','-']
    log = subprocess.run(cmd,stderr=subprocess.PIPE,check=True).stderr.decode()
    integrated = float(re.findall(r'I:\s*(-?[\d.]+) LUFS',log)[-1])
    short = max(map(float,re.findall(r'M:\s*(-?[\d.]+)',log)))
    tp = float(re.findall(r'Peak:\s*(-?[\d.]+) dBFS',log)[-1])
    lra = float(re.findall(r'LRA:\s*([\d.]+) LU',log)[-1])
    return integrated,short,tp,lra


def spectrum(x):
    # Sum 40 ms frames with a half-window overlap. Coarse phone proxy:
    # mono with a 250 Hz to 7 kHz passband, no device-specific EQ.
    n = 1764
    y = np.pad(x.mean(axis=1),(n//2,n//2))
    frames = np.lib.stride_tricks.sliding_window_view(y,n)[::n//2]
    s = abs(np.fft.rfft(frames*np.hanning(n)))**2
    f = np.fft.rfftfreq(n,1/SR)
    phone = (f>=250)&(f<=7000)
    power = s.sum(0)
    remain = db(power[phone].sum()/power.sum())
    center = np.sum(f*power)/power.sum()
    # Coarse spectral and rhythmic similarity, using the first second.
    bands = np.geomspace(250,7050,17)
    pixels = np.array([s[:50,(f>=lo)&(f<hi)].sum(1) for lo,hi in zip(bands,bands[1:])])
    vector = np.sqrt(np.pad(pixels,((0,0),(0,50-pixels.shape[1])))).ravel()
    return remain, center, vector/np.linalg.norm(vector), power


def phone_levels(x):
    # Energy per one-third octave on a mono speaker, every 20 ms.
    n = 1764
    y = np.pad(x.mean(axis=1),(0,n))
    frames = np.lib.stride_tricks.sliding_window_view(y,n)[::n//2]
    power = abs(np.fft.rfft(frames*np.hanning(n)))**2
    boundaries = np.rint(10*2**(np.arange(16)/3)).astype(int)
    return db(np.add.reduceat(power,boundaries,axis=1)[:,:-1]*(2/(.375*n*n)))


def masking(folder):
    # Diagnostic only. Place each cue at 160 locations in each gameplay loop.
    # Compare its prominent components with coincident music in the same band.
    print('Phone proxy: median and lower decile of strongest cue/music contrast (dB)')
    scores = [phone_levels(read(folder/(key+'.wav'))) for key in ('night','shower')]
    for name in ('catch1','catch2','catch3','link1','dash2','drop1','nope','hurt','warn','fire','land1','land2','land3','land-big1','land-big2','block'):
        cue = phone_levels(read(folder/(name+'.wav')))
        t,b = np.where(cue>=cue.max()-13)
        stats = []
        for music in scores:
            times = np.linspace(0,len(music)-len(cue)-1,160,dtype=int)
            # Noise floor guards against rewarding inaudibly soft details.
            advantage = cue[t,b]-np.maximum(-49,music[times[:,None]+t,b])
            stats.extend(np.percentile(advantage.max(axis=1),[50,10]))
        print(f'{name:10s}  night {stats[0]:5.1f} {stats[1]:5.1f}  shower {stats[2]:5.1f} {stats[3]:5.1f}')


def check(folder):
    meta = json.loads((folder/'music.json').read_text())
    assert meta.keys()==LOOPS.keys()
    problems,level,signatures,variants = [],{},{},{}
    def expect(ok,description):
        if not ok: problems.append(description)
    print('File          sec    LUFS   max M    dBTP   mono   phone   Hz    onset ms')
    for name,seconds in DUR.items():
        path = folder/(name+'.wav')
        x = read(path)
        assert len(x)==round(seconds*SR),name
        assert np.max(abs(x))>0.01,name
        lu,m,tp,lra = meter(path)
        level[name]=m
        phone,centroid,v,p = spectrum(x)
        mono = db(np.mean(x.mean(axis=1)**2)/np.mean(x**2))
        onset = np.argmax(np.max(np.abs(x),axis=1)>.01*np.max(abs(x)))*1000/SR
        print(f'{name:11s} {seconds:5.2f} {lu:7.1f} {m:7.1f} {tp:7.1f} {mono:6.1f} {phone:7.1f} {centroid:5.0f} {onset:7.2f}')
        expect(tp < -1.5,name+' true peak')
        expect(mono>-2,name+' weak mono')
        expect(phone>-10,name+' little survives phone filter')
        expect(abs(x.mean())<.002,name+' DC')
        step = np.max(np.abs(np.diff(x,axis=0)))
        expect(step<.36,name+' large single sample step')
        if name in LOOPS:
            d = meta[name]
            assert seconds==d['seconds']==60*d['beats_per_bar']*d['bars']/d['bpm']
            assert d['bars']==int(d['bars']) and d['beats_per_bar']>0
            expect(abs(lu+18)<.52,name+' integrated loudness')
            # Include the join itself, compare slope and curvature with internal audio.
            seam = np.vstack((x[-2:],x[:2]))
            delta = np.diff(x,axis=0)
            jump = abs(seam[2]-seam[1]).max()
            curve = np.abs(np.diff(seam,n=2,axis=0)).max()
            expect(jump<=np.percentile(abs(delta),99.99),name+' seam slope')
            expect(curve<=np.percentile(abs(np.diff(delta,axis=0)),99.99),name+' seam curvature')
            ratio = db(np.mean(x[:2205]**2)/np.mean(x[-2205:]**2))
            edges = [0,250,1000,2500,5000,16000]
            bands = ' '.join(f'{db(p[a//25:b//25].sum()/p.sum()):.1f}' for a,b in zip(edges,edges[1:]))
            print(f'  LRA {lra:.1f} LU, seam step {jump:.5f}, 50ms change {ratio:+.1f} dB, band dB {bands}')
        else:
            expect(onset<=8,name+' late onset')
            expect(np.max(abs(x[[0,-1]]))<.0001,name+' nonzero edge')
            signatures[name]=v
            if name[-1].isdigit():
                variants.setdefault(name[:-1],[]).append(x.mean(axis=1))
            if name.startswith('catch'):
                root = abs(np.fft.rfft(x.mean(axis=1),SR)).argmax()
                expect(abs(root-587)<=5,name+' catch root')
    for group,items in variants.items():
        similarity = max(np.corrcoef(items)[np.triu_indices(len(items),1)])
        print(f'{group} greatest waveform correlation {similarity:.3f}')
        expect(similarity<.995,group+' near-identical variants')
    for a in ['hurt','nope','warn','drop1','catch1','land1','comet','gift','dash1','block','ice','fire']:
        sim,b = max((signatures[a]@v,k) for k,v in signatures.items() if a.rstrip('123')!=k.rstrip('123'))
        print(f'Phone proxy nearest to {a:8s} {b:10s} {sim:.3f}')
        expect(sim<.9,a+' and '+b+' similar in phone proxy')
    group_mean = lambda names: np.mean([level[n] for n in names.split()])
    gap = group_mean('win best lose warn hurt')-group_mean('tap catch1 catch2 catch3 land1 land2 land3 dash1 dash2 link1 link2')
    print(f'Frequent vs major cues: {gap:.1f} LU separation (maximum 400 ms loudness)')
    expect(7<=gap<=9.5,'effect balance')
    masking(folder)
    if problems:
        raise SystemExit('Review: '+', '.join(problems))
    print(f'All {len(DUR)} files and loop metadata passed.')


if __name__=='__main__':
    check(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
