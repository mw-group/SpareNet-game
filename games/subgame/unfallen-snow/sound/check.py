#!/opt/homebrew/bin/python3
"""Offline delivery and mix audit. Usage: python3 check.py [folder]."""
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

SR = 44100
FFMPEG = '/opt/homebrew/bin/ffmpeg'
SONGS = dict(title=64,home=84,uneasy=72,road=90,fight=80,boss=96)
FX = dict(tap=.12,move=.08,nope=.25,page1=.25,page2=.25,page3=.25,ring=1.6,
          fray=1.4,door=.6,untie=1.8,thread=1.6,got=.6,coin=.35,wear=.35,
          join=1.6,memory=1.8,chapter=2.6,meet=.9,hit1=.22,hit2=.22,hit3=.22,
          hit4=.22,smash1=.45,smash2=.45,hurt1=.28,hurt2=.28,hurt3=.28,
          block1=.3,block2=.3,guard=.35,mend=.7,vow=.9,kept=.9,broken=.8,
          foevow=.8,knot=.2,down=.8,calm=2.4,won=1.8,level=1.,lost=1.8)
issues = []

def db(energy):
    return 10*np.log10(energy+1e-14)

def meter(path):
    # Pad short files to allow at least one complete EBU meter block.
    cmd = [FFMPEG,'-hide_banner','-nostats','-i',str(path),'-af',
           'apad=whole_dur=0.5,ebur128=peak=true:framelog=verbose','-f','null','-']
    report = subprocess.run(cmd,capture_output=True,check=True,text=True).stderr.split('Summary:')[-1]
    return tuple(float(re.search(key+r':\s+([-\d.]+)',report)[1]) for key in ['I','LRA','Peak'])

def short_level(x):
    # Tabulated K response, evaluated over the loudest 80 ms, with 10 ms hops.
    a = np.lib.stride_tricks.sliding_window_view(x,3528,axis=0)[::441]
    bins = np.fft.rfftfreq(3528,1/SR)
    weight = np.interp(bins,[0,25,50,100,200,500,1000,1500,2000,3000,5000,12000],
                       [-80,-10,-4,-1.2,-.3,0,.65,1.85,3.03,3.8,4,4])
    power = np.sum(abs(np.fft.rfft(a))**2,axis=1)
    return db(np.max(power@10**(weight/10)*2/3528**2))-.691

def analyze(path,sec,is_song):
    name = path.stem
    with wave.open(str(path),'rb') as file:
        assert file.getparams()[:4]==(2,2,SR,round(sec*SR)),name
        x = np.frombuffer(file.readframes(file.getnframes()),'<i2').reshape(-1,2).astype('f')/32768
    loud,lra,tp = meter(path)
    if tp>=-1.5: issues.append(name+' true peak')
    mono = x.mean(axis=1)
    fold = db(np.mean(mono**2)/np.mean(x**2))
    size = 2048 if is_song else 512
    chunks = mono[:len(mono)//size*size].reshape(-1,size)
    spectrum = np.abs(np.fft.rfft(chunks*np.hanning(size)))**2
    freqs = np.fft.rfftfreq(size,1/SR)
    total = spectrum.sum(0)
    phone = db(total[(freqs>220)&(freqs<5200)].sum()/total.sum())
    bright = db(total[freqs>3000].sum()/total.sum())
    if fold< -2: issues.append(name+' mono loss')
    if phone< -4: issues.append(name+' phone band')
    # A step produces an isolated burst in the uppermost octave. Compare
    # adjacent 2 ms windows to flag likely edits inside a file as well.
    for channel in x.T:
        edge = np.abs(np.diff(channel,n=6))/64
        high = edge[:len(edge)//88*88].reshape(-1,88).max(axis=1)
        nearby = np.maximum(high[:-2],high[2:])
        if np.any(high[1:-1]>np.maximum(.002,16*nearby)):
            issues.append(name+' possible internal click')
            break
    details = f'{name:8} {loud:5.1f} {tp:5.1f} {fold:5.1f} {phone:5.1f} {bright:6.1f}'
    if is_song:
        if abs(loud+18)>.55: issues.append(name+' loudness')
        diff = np.diff(x,axis=0)
        seam = np.max(abs(x[0]-x[-1]))/np.max(abs(diff))
        bend = np.max(abs(x[1]-2*x[0]+x[-1]))/np.max(abs(np.diff(diff,axis=0)))
        if seam>.85 or bend>.85: issues.append(name+' seam')
        seconds = np.array_split(x,round(sec))
        rms = np.array([db(np.mean(a*a)) for a in seconds])
        print(details+f' {lra:5.1f} {seam:5.2f} {bend:5.2f}    '+''.join(
            ' .:-=+*#%@'[min(9,max(0,round((l+40)/2.8)))] for l in rms))
    else:
        active = np.where(abs(x).max(axis=1)>np.max(abs(x))*.01)[0]
        onset,tail = active[0]/44.1,(len(x)-active[-1])/44.1
        if onset>10 or np.any(x[[0,-1]]): issues.append(name+' edges')
        volume = short_level(x)
        print(details+f' {volume:6.1f} {onset:5.1f} {tail:5.1f}')
        # Compare coarse spectral envelopes in real time, including event timing.
        out = np.zeros((230,13))
        for i,col in enumerate(np.array_split(np.arange(1,257),[1,2,3,4,6,9,13,19,28,43,67,110])):
            out[:len(chunks),i] = spectrum[:,col].sum(1)**.37
        return volume,(out/np.linalg.norm(out)).ravel()

def main(folder):
    info = json.loads((folder/'music.json').read_text())
    assert set(info)==set(SONGS)
    print('Music     LUFS  dBTP  mono phone   >3k   LRA  seam  bend    RMS each second')
    for name,sec in SONGS.items():
        m = info[name]
        assert abs(60*m['bars']*m['beats_per_bar']/m['bpm']-sec)<1e-8
        assert m['seconds']==sec and isinstance(m['bars'],int)
        analyze(folder/(name+'.wav'),sec,True)
    print('Effects   LUFS  dBTP  mono phone   >3k  K80ms onset  tail (ms below -40 dB relative)')
    levels,shapes = {},{}
    for name,sec in FX.items():
        levels[name],shapes[name] = analyze(folder/(name+'.wav'),sec,False)
    def average(names):
        return np.mean([levels[n] for n in names.split()])
    delta = average('calm untie chapter join')-average('tap page1 page2 page3 hit1 hit2 hit3 hit4 hurt1 hurt2 hurt3 block1 block2 knot')
    print(f'Rare vs frequent (80 ms K-weighted) {delta:+.2f} dB')
    if not 6<delta<10: issues.append('effect contrast')
    pairs = [(float(a@b),i,j) for i,a in shapes.items() for j,b in shapes.items()
             if i<j and i.rstrip('1234')!=j.rstrip('1234')]
    print('Closest different events by time and spectrum')
    for score,i,j in sorted(pairs,reverse=True)[:5]:
        print(f'{i} and {j} {score:.3f}')
    for prefix,n in [('hit',4),('page',3),('hurt',3),('smash',2),('block',2)]:
        group = [shapes[prefix+str(i+1)] for i in range(n)]
        scores = [a@b for i,a in enumerate(group) for b in group[:i]]
        if max(scores)>.9999: issues.append(prefix+' duplicate variations')
        print(f'{prefix} variations {min(scores):.3f} to {max(scores):.3f}')
    print('Warnings and mistakes')
    for n in ['nope','broken','foevow','meet','lost','hurt1']:
        score,i,j = max(pair for pair in pairs if n in pair)
        print(f'{n} closest to {j if i==n else i} {score:.3f}')
    if issues: raise SystemExit(', '.join(issues))
    print(f'{len(SONGS)} loops, {len(FX)} effects passed.')
if __name__=='__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
