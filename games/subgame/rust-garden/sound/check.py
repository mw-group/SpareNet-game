#!/opt/homebrew/bin/python3
"""Read the actual delivery. Use FFmpeg's BS.1770 meter, independently of make.py."""
import json
from pathlib import Path
import re
import subprocess
import sys
import wave

import numpy as np

SR = 44100
MUSIC = dict(garden=65, boiler=65, boss=50)
SFX = dict(select=.18, bigboom=1.4, hurt=.42, pickup=.7, heart=.7, flag=1,
           saw=.8, alarm=1.6, win=3, fail=1.9)
VARIANTS = dict(pea=(4,.12), pollen=(3,.2), walnut=(3,.24), vine=(3,.26),
                clank=(4,.18), boom=(3,.6), enemyshot=(2,.22),
                jump=(2,.18), land=(2,.13), steam=(2,.9))
for event,(count,seconds) in VARIANTS.items():
    for i in range(1,count+1):
        SFX[event+str(i)] = seconds


def db(power):
    return 10*np.log10(np.maximum(power,1.e-15))


def ebu(path, short):
    # A single short effect may not fill a 400 ms block. Repeat each one
    # for the same meter, without any added padding between sounds.
    args = ['/opt/homebrew/bin/ffmpeg','-hide_banner','-nostats','-nostdin']
    if short:
        args += ['-stream_loop','9']
    args += ['-i',str(path),'-af','ebur128=peak=true:framelog=verbose','-f','null','-']
    report = subprocess.run(args, check=True, capture_output=True, text=True).stderr
    return [float(re.search(label+r':\s+([-0-9.]+)',report).group(1))
            for label in ('I','Peak','LRA')]


def spectrum(mono):
    # Average power in a succession of Hann windows. Include the attack.
    size = 4096
    a = np.pad(mono, (size//2,size//2))
    chunks = np.lib.stride_tricks.sliding_window_view(a,size)[::size//2]
    p = np.sum(abs(np.fft.rfft(chunks*np.hanning(size)))**2,axis=0)
    f = np.fft.rfftfreq(size,1/SR)
    borders = [0,35,180,350,900,2000,5000,10000,22051]
    bands = np.array([p[(f>=lo)&(f<hi)].sum() for lo,hi in zip(borders,borders[1:])])
    return db(bands/bands.sum()), f@p/p.sum()


def phone_frames(x):
    # Fold down, then examine 20 ms windows in phone-range bands.
    n = SR//50
    z = np.lib.stride_tricks.sliding_window_view(x,n)[::n//2]
    power = abs(np.fft.rfft(z*np.hanning(n)))**2
    return np.stack([power[:,i:j].sum(1) for i,j in
                     [(7,12),(12,20),(20,32),(32,50),(50,80),(80,120)]],1)


def scene(audio):
    # Overlay maximum-rate basic fire and metal hits on the middle of
    # each stage. Compare warning energy to identical runs without it.
    print('Mono phone test, event minus backing in dB, best 50 ms per warning')
    for name in MUSIC:
        track = audio[name]
        x = track[len(track)//3:len(track)//3+SR*12].copy()
        for i in range(90):
            for stem, delay in [('pea',0),('clank',.069)]:
                start = round((i/8+delay)*SR)
                shot = audio[stem+str(1+(i*3)%4)]
                x[start:start+len(shot)] += shot
        bg = phone_frames(x)
        values = []
        for event in ('enemyshot1','hurt','saw','alarm','pickup','jump1','steam1'):
            cue = phone_frames(audio[event])
            n = len(cue)
            def best(start):
                a, b = cue[:n//5*5], bg[start:start+n//5*5]
                return np.max(db(a.reshape(-1,5,6).sum((1,2)) / b.reshape(-1,5,6).sum((1,2))))
            values.append('%s %+.1f'%(event,np.median([best(i) for i in range(0,930,23)])))
        print(name, ' '.join(values))


def main(folder):
    info = json.loads((folder/'music.json').read_text())
    assert set(info)==set(MUSIC)
    assert {p.stem for p in folder.glob('*.wav')} == set(MUSIC)|set(SFX)
    errors, audio, levels, peaks = [], {}, {}, {}
    print('Name           sec    LUFS  dBTP    DC  mono loss   Hz   sub35   phone loss   attack ms / seam')
    for name, target in (MUSIC|SFX).items():
        path = folder/(name+'.wav')
        with wave.open(str(path)) as wav:
            assert wav.getparams()[:3] == (2,2,SR), name
            n = wav.getnframes()
            data = np.frombuffer(wav.readframes(n),'<i2').reshape(-1,2)/32768.
        sec = n/SR
        mono = data.mean(1)
        audio[name] = mono
        bands, center = spectrum(mono)
        dc = db(np.max(abs(data.mean(0)))**2)
        fold = db(np.mean(mono**2)/np.mean(data**2))
        loss = db(np.sum(10**(bands[3:6]/10)))
        loud, peak, lra = ebu(path, name in SFX)
        levels[name], peaks[name] = loud, peak
        if peak>=-1.5 or fold < -3 or not np.isfinite(loud):
            errors.append(name+' peak, mono or level')
        if name in MUSIC:
            meta = info[name]
            assert isinstance(meta['bars'],int) and meta['bars']>0
            expected = 60*meta['beats_per_bar']*meta['bars']/meta['bpm']
            assert abs(expected*SR-n)<1.e-5 and meta['seconds']==sec
            seam = abs(data[0]-data[-1]).max()
            local = np.concatenate([data[-4410:],data[:4410]])
            ratio = seam/np.sqrt(np.mean(np.diff(local,axis=0)**2))
            note = '%.2f x local RMS slope, LRA %.1f'%(ratio,lra)
            if abs(sec-target)>2 or abs(loud+18)>.5 or ratio>5:
                errors.append(name+' loop, duration or LUFS')
        else:
            active = np.flatnonzero(abs(mono)>.001*abs(mono).max())
            attack = active[0]*1000/SR
            note = '%.2f'%attack
            if abs(sec-target)>.001 or attack>2 or np.any(data[[0,-1]]!=0):
                errors.append(name+' duration, onset or endpoint')
        print(f'{name:13} {sec:5.2f} {loud:6.1f} {peak:5.1f} {dc:6.1f} {fold:7.2f} {center:7.0f} {bands[0]:6.1f} {loss:8.1f}       {note}')
        if name in MUSIC:
            print('    Power shares in dB below 35, 180, 350, 900, 2k, 5k, 10k and Nyquist',bands.round(1))
    for name,(count,_) in VARIANTS.items():
        group = [audio[name+str(i+1)] for i in range(count)]
        if np.max(np.corrcoef(group)-np.eye(count))>.98:
            errors.append(name+' near duplicate')
    frequent = [v for k,v in levels.items() if k.startswith(('pea','clank','select'))]
    rare = [levels[k] for k in ('bigboom','win','hurt')]
    spread = np.mean(rare)-np.mean(frequent)
    print('Rare minus frequent: %.1f LU. Highest peak: %s %.1f dBTP' %
          (spread,max(peaks,key=peaks.get),max(peaks.values())))
    if not 6.5<spread<9.5:
        errors.append('effect hierarchy')
    scene(audio)
    if errors:
        raise SystemExit('Check: '+', '.join(errors))
    print('Passed format, timing, endpoints, loop, variant, mono, peak and loudness checks.')


if __name__=='__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
