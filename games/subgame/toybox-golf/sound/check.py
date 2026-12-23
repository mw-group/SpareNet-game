#!/opt/homebrew/bin/python3
"""Audit the actual PCM files. Run with python3 check.py [folder]."""
from pathlib import Path
import json
import re
import subprocess
import sys
import wave
import numpy as np

SR = 44100
EXPECTED = dict(toys=75,tap=.12,nope=.25,hit1=.2,hit2=.2,hit3=.2,
                wall1=.14,wall2=.14,wall3=.14,wall4=.14,drum1=.4,drum2=.4,
                wet=.5,honey=.5,cling=.45,stick=.25,dry=.4,magnet=.5,
                door=.6,pipe=.6,pit=.8,cup=.8,star=.7,win=2.2,lose=1.7)
FFMPEG = '/opt/homebrew/bin/ffmpeg'


def db(power):
    return 10*np.log10(np.maximum(power,1e-14))


def read(path):
    with wave.open(str(path),'rb') as f:
        assert f.getparams()[:3]==(2,2,SR),path
        raw = f.readframes(f.getnframes())
    return np.frombuffer(raw,dtype='<i2').astype(float).reshape(-1,2)/32768


def ebu(path):
    # Pad past the scanner's final partial frame, including for the short clips.
    result = subprocess.run([FFMPEG,'-nostats','-hide_banner','-i',str(path),
            '-af','apad=pad_dur=0.4,ebur128=peak=true:framelog=verbose',
            '-f','null','-'],stderr=subprocess.PIPE,text=True,check=True)
    summary = result.stderr.split('Summary:')[-1]
    return [float(re.search(k+r':\s+(-?[.0-9]+)',summary)[1]) for k in ('I','Peak','LRA')]


def bands(x):
    # Energy over time, in broad bands, after mono fold-down.
    w = 2205
    hop = 441
    m = np.pad(x.mean(axis=1),w//2)
    frames = np.lib.stride_tricks.sliding_window_view(m,w)[::hop]
    hz = np.fft.rfftfreq(w,1/SR)
    edges = np.searchsorted(hz,[0,140,230,360,510,730,1050,1500,2100,3100,4600,6800,9600])
    b = []
    for i in range(0,len(frames),200):
        p = np.abs(np.fft.rfft(frames[i:i+200]*np.hanning(w)))**2
        b.append(np.add.reduceat(p,edges,axis=1)*16/(3*w*w))
    return np.vstack(b)


def stress(folder):
    # Sample a simultaneous cup and fanfare at different places in the song.
    # Try a second result screen with a short delay and a five-bounce volley.
    get = lambda name: read(folder/(name+'.wav'))
    music = get('toys')
    star = get('star')
    cases = {}
    for delay in (0,.30):
        y = np.zeros((3*SR,2))
        def put(at,sound):
            i = round(at*SR)
            y[i:i+len(sound)] += sound
        put(0,get('cup'))
        put(delay,get('win'))
        for j in range(3):
            idx = np.arange(0,len(star)-1,2**(2*j/12))
            high = np.column_stack([np.interp(idx,np.arange(len(star)),z) for z in star.T])
            put(.65+delay+j*.24,high)
        cases[f'results +{delay:.2f}s'] = y
    y = np.zeros((3*SR,2))
    put(0,get('hit1'))
    for i in range(5):
        put(.118+.2*i,get('wall'+str(1+i%4)))
    cases['five bounces'] = y
    for name,sound in cases.items():
        peaks = np.array([np.max(abs(music[i:i+len(sound)]+sound))
                          for i in range(0,len(music)-len(sound),21713)])
        print(f'{name}: worst of {len(peaks)} mixes {db(peaks.max()**2):.2f} dBFS sample peak')
        if peaks.max()>=1:
            print('Warning: overload in overlap test')


def check(folder):
    meta = json.loads((folder/'music.json').read_text())['toys']
    assert meta['seconds']==60*meta['bars']*meta['beats_per_bar']/meta['bpm']==EXPECTED['toys']
    assert meta['bars']==int(meta['bars'])
    problems = []
    levels,prints = {},{}
    print('Name      sec   LUFS   dBTP  K100   mono phone  >4k6 onset_ms  90%_ms')
    for name,d in EXPECTED.items():
        path = folder/(name+'.wav')
        x = read(path)
        assert len(x)==round(d*SR),name
        loud,peak,lra = ebu(path)
        if peak >= -1.5:
            problems.append(name+' true peak')
        b = bands(x)
        energy = b.sum(axis=0)
        mono = db(np.mean(x.mean(axis=1)**2)/np.mean(x**2))
        phone = db(energy[2:12].sum()/energy.sum())
        high = db(energy[10:].sum()/energy.sum())
        if mono < -1 or phone < -6:
            problems.append(name+' mono or phone band')
        if name!='toys':
            from make import short_level
            k = levels[name] = short_level(x)
            active = np.flatnonzero(np.max(abs(x),axis=1)>.003*np.max(abs(x)))
            start = active[0]*1000/SR
            end = np.searchsorted(np.cumsum(b.sum(axis=1)),energy.sum()*.90)*10
            if start>3 or np.max(abs(x[[0,-1]]))>2/32768:
                problems.append(name+' onset or edge')
            # Keep both the spectrum and the timing in the fingerprint.
            a = np.pad(b,((0,max(0,221-len(b))),(0,0)))[:221]**.5
            prints[name] = a.ravel()/np.linalg.norm(a)
        else:
            k = start = end = 0
            if abs(loud+18)>.4:
                problems.append('music loudness')
            delta = np.diff(x,axis=0)
            wrap = x[0]-x[-1]
            local = np.vstack((delta[-441:],delta[:441]))
            ratio = abs(wrap).max()/np.sqrt(np.mean(local**2))
            print('Music LRA %.1f LU, seam step %.5f (%.2fx local RMS step)'%(lra,abs(wrap).max(),ratio))
            if ratio>5:
                problems.append('seam')
            print('Band share dB, edges 0/140/230/360/510/730/1050/1500/2100/3100/4600/6800/9600')
            print(np.round(db(energy/energy.sum()),1))
            print('4-bar RMS dB',np.round(db(np.mean(x.reshape(8,-1)**2,axis=1)),1))
            print('50 ms RMS percentiles',np.round(np.percentile(db(b.sum(axis=1)),[1,10,50,90,99]),1))
        print(f'{name:7} {d:5.2f} {loud:6.1f} {peak:6.1f} {k:5.1f} {mono:6.1f} {phone:5.1f} {high:5.1f} {start:6.2f} {end:7.0f}')
    freq = [v for n,v in levels.items() if n.startswith(('wall','tap','hit'))]
    great = [levels[n] for n in ('win','cup')]
    gap = np.mean(great)-np.mean(freq)
    print(f'Big minus frequent events, strongest K-weighted 100 ms: {gap:.1f} dB')
    if abs(gap-8)>1.5:
        problems.append('hierarchy')
    sims = [(float(prints[n]@prints[m]),n,m) for n in prints for m in prints if n<m and n.rstrip('1234')!=m.rstrip('1234')]
    print('Most similar events:',', '.join(f'{n}/{m} {s:.2f}' for s,n,m in sorted(sims,reverse=True)[:5]))
    stress(folder)
    if problems:
        raise SystemExit('Review: '+', '.join(problems))
    print(f'{len(EXPECTED)} WAVs passed format, timing, level and boundary checks.')


if __name__=='__main__':
    check(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
