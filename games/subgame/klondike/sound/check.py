#!/opt/homebrew/bin/python3
"""Run after make.py. Usage: python3 check.py [out]"""
from pathlib import Path
import itertools
import json
import re
import subprocess
import sys
import wave
import numpy as np
from make import weight

SR = 44100
FFMPEG = '/opt/homebrew/bin/ffmpeg'
DURATIONS = dict(evening=110., tap=.10, recycle=.60, home=.45, nope=.20,
                 undo=.25, hint=.50, deal=1.50, win=3.50)
for family,count,d in [('lift',3,.12),('place',4,.16),('flip',3,.2),('draw',3,.18)]:
    DURATIONS.update({family+str(i+1):d for i in range(count)})


def dbpow(e):
    return 10*np.log10(np.maximum(e,1e-18))


def measure(path, music):
    # Silence after a short effect lets the 400 ms EBU meter finish a block.
    filters = '' if music else 'apad=pad_dur=0.4,'
    filters += 'ebur128=peak=true:framelog=verbose'
    s = subprocess.run([FFMPEG,'-hide_banner','-nostats','-i',str(path),
                        '-af',filters,'-f','null','-'],check=True,
                       capture_output=True,text=True).stderr
    return [float(re.search(r'\b'+field+r':\s+([-0-9.]+)',s).group(1))
            for field in ('I','Peak','LRA')]


def read(path):
    with wave.open(str(path),'rb') as w:
        assert w.getparams()[:3]==(2,2,SR),path
        return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768.


def spectrum(m):
    # Averaged power in octave-like bands. A simple phone proxy rolls off
    # bass below 350 Hz and the top end above 7 kHz after mono summing.
    n = 4096
    u = np.pad(m,(n//2,n//2))
    z = np.lib.stride_tricks.sliding_window_view(u,n)[::n//2]
    power = (abs(np.fft.rfft(z*np.hanning(n)))**2).sum(axis=0)
    f = np.fft.rfftfreq(n,1/SR)
    power /= power.sum()
    phone = dbpow(np.sum(power/(1+(350/np.maximum(f,1))**4)/(1+(f/7000)**4)))
    bands = np.histogram(f,[0,150,350,800,1800,4000,8000,22051],weights=power)[0]
    return round(f@power),phone,100*bands


def loudest(k):
    e = np.r_[0.,np.cumsum((k*k).sum(axis=1))]
    return dbpow(np.max(e[4410:]-e[:-4410])/4410)-.691


def contact_band(m):
    # Inspect the quieter of the two warning knocks against the upper
    # midrange in busy passages. This is a masking proxy, not a listening test.
    z = np.lib.stride_tricks.sliding_window_view(np.pad(m,441),882)[::441]
    s = np.fft.rfft(z*np.hanning(882))
    return dbpow((abs(s[:,34:80])**2).sum(axis=1)/(882**2*.1875))


def signature(m):
    # Joint time/frequency envelopes, to flag gestures worth checking by ear.
    t = np.pad(m[:13230],(220,max(0,13230-len(m))+221))
    z = np.lib.stride_tricks.sliding_window_view(t,441)[::220]
    a = abs(np.fft.rfft(z*np.hanning(441)))**2
    e = np.add.reduceat(a,[0,4,9,20,46,80],axis=1)
    e = e[:-2]+2*e[1:-1]+e[2:]
    s = np.sqrt(e)
    return s.ravel()/np.linalg.norm(s)


def main(folder):
    files = {p.stem:p for p in folder.glob('*.wav')}
    assert files.keys()==DURATIONS.keys(),files.keys()^DURATIONS.keys()
    meta = json.loads((folder/'music.json').read_text())['evening']
    assert meta['seconds']==60*meta['bars']*meta['beats_per_bar']/meta['bpm']
    assert int(meta['bars'])==meta['bars']
    peaks, shapes, levels, contacts = {},{},{},{}
    print('name       sec   LUFS  dBTP   K100  monoLoss phoneLoss  Hz   90%ms   power % (<150/350/800/1800/4000/8000/above)')
    for name,path in sorted(files.items()):
        music = name=='evening'
        x = read(path)
        m = x.mean(axis=1)
        if name in ('evening','nope'):
            contacts[name] = contact_band(m)
        length = len(m)/SR
        assert abs(length/DURATIONS[name]-1)<.025,name
        lufs,pk,lra = measure(path,music)
        peaks[name] = pk
        cent,phone,bands = spectrum(m)
        loss = dbpow((m*m).mean()/(x*x).mean())
        k = weight(x)
        levels[name] = loudest(k)
        energy = np.cumsum((k*k).sum(axis=1))
        t90 = np.searchsorted(energy,.9*energy[-1])/44.1
        print(f'{name:9} {length:5.2f} {lufs:6.1f} {pk:5.1f} {levels[name]:6.1f} {loss:7.2f} {phone:9.2f} {cent:6} {t90:7.1f}   '+ ' '.join('%4.1f'%p for p in bands))
        assert loss>-.9 and pk < -1.5,name
        if music:
            assert length==meta['seconds'] and abs(lufs+18)<.55
            seam = abs(x[0]-x[-1]).max()
            ref = np.sqrt(np.mean(np.diff(x,axis=0)**2))
            assert seam<4*ref and np.std(x[:4410])>.002
            print('  LRA %.1f LU, join step %.6f vs RMS step %.6f'%(lra,seam,ref))
            bars = dbpow((k*k).sum(axis=1).reshape(meta['bars'],-1).mean(axis=1))-.691
            print('  bar range %.2f .. %.2f LUFS'%(bars.min(),bars.max()))
        else:
            assert np.max(abs(x[[0,-1]]))<=1/32768,name
            assert np.max(abs(x[:88]))>.001,name
            if length<.4:
                shapes[name] = signature(m)
            if name=='deal':
                # Each 51.4 ms beat should contain one clearly defined accent.
                env = np.convolve(m*m,np.hanning(530)/264.5,'same')
                starts = np.rint(np.arange(28)*.0514*SR).astype(int)
                strokes = env[starts[:,None]+np.arange(round(.0514*SR))]
                pos = np.argmax(strokes,axis=1)/44.1
                accents = dbpow(strokes.max(1)/strokes[:,[0,-1]].max(1))
                print('  28 deal accents at %.1f..%.1f ms, minimum contrast %.1f dB'%(
                    min(pos),max(pos),min(accents)))
                assert min(pos)>12 and max(pos)<41 and min(accents)>4
    knocks = contacts['nope']
    margin = min(knocks[:7].max(),knocks[7:14].max())-np.percentile(contacts['evening'],90)
    print('Weaker knock vs 90th percentile of score at 1.7-4 kHz: %+.1f dB'%margin)
    same,other = [],[]
    for a,b in itertools.combinations(shapes,2):
        group = same if a[:-1]==b[:-1] else other
        group.append((round(float(shapes[a]@shapes[b]),3),a,b))
    print('Within-family similarity',min(same),max(same))
    print('Closest different gestures',sorted(other,reverse=True)[:4])
    frequent = np.mean([v for n,v in levels.items() if n[-1].isdigit() or n=='tap'])
    rare = .5*(levels['deal']+levels['win'])
    print('Rare minus frequent (loudest 100 ms, K-weighted) %.2f dB'%(rare-frequent))
    assert 6<rare-frequent<10
    print('Passed %d stereo files at 44100 Hz, PCM16. Highest true peak %.1f dBTP.'%(
        len(files), max(peaks.values())))


if __name__=='__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
