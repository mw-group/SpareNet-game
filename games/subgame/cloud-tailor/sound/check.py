#!/opt/homebrew/bin/python3
"""Check the exported PCM, independently of the score and renderer."""
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

SR = 44100
FFMPEG = '/opt/homebrew/bin/ffmpeg'
MUSIC = {'shop':90, 'out':60}
FREQUENT = dict(tap=.1,**{'cloth'+str(i+1):.35 for i in range(4)},
                **{'wear'+str(i+1):.45 for i in range(3)},
                **{'word'+str(i+1):.2 for i in range(3)})
RARE = dict(glad=.8, lift=1.8, photo=.7, gift=1.6)
NAMES = dict(**MUSIC,**FREQUENT, off=.3, button=.5, **RARE)


def db(power):
    return 10*np.log10(np.maximum(power,1e-14))


def measure(file, duration):
    # EBU R128 needs at least 400 ms. For isolated shorter sounds, pad
    # to exactly one block, then undo the known power dilution.
    proc = subprocess.run([FFMPEG,'-hide_banner','-nostats','-i',str(file),'-af',
                           'apad=whole_len=17640,ebur128=peak=true:framelog=verbose',
                           '-f','null','-'],capture_output=True,text=True,check=True)
    result = proc.stderr.split('Summary:')[-1]
    values = [float(re.search(key+r':\s+([-0-9.]+)',result)[1]) for key in ['I','LRA','Peak']]
    values[0] += db(max(.4/duration,1))
    return values


def spectrum(mono):
    # Estimate the energy available to a small single speaker, 300 Hz to 6 kHz.
    frame = min(8192,len(mono))
    slices = np.lib.stride_tricks.sliding_window_view(mono,frame)[::frame//4]
    p = np.mean(abs(np.fft.rfft(slices*np.hanning(frame)))**2,axis=0)
    p /= p.sum()
    f = np.fft.rfftfreq(frame,1/SR)
    phone = ((f>300)&(f<6000))
    return db(p[phone].sum()),np.dot(f,p),p[f>2000].sum()*100


def inspect(folder):
    errors = []
    levels = {}
    accents = {}
    meta = json.loads((folder/'music.json').read_text())
    print('                  seconds   LUFS  dBTP   mono   phone  centre   >2k   onset')
    for name,duration in NAMES.items():
        file = folder/(name+'.wav')
        with wave.open(str(file),'rb') as w:
            if w.getparams()[:4] != (2,2,SR,round(SR*duration)) or w.getcomptype()!='NONE':
                errors.append(name+' format or length')
            x = np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float).reshape(-1,2)/32768
        lu,lra,tp = measure(file,duration)
        levels[name] = lu
        mono = x.mean(axis=1)
        loss = db(np.mean(mono**2)/np.mean(x**2))
        phone,centre,air = spectrum(mono)
        onset = np.argmax(np.max(abs(x),axis=1)>.001)*1000/SR
        print(f'{name:17s} {duration:6.2f} {lu:6.1f} {tp:5.1f} {loss:6.2f} {phone:6.2f} {centre:5.0f}Hz {air:4.1f}% {onset:5.2f}ms')
        if tp >= -1.5 or not np.isfinite(lu):
            errors.append(name+' level')
        if loss < -2 or phone < -8:
            errors.append(name+' mono or midrange')
        if name in MUSIC:
            data = meta[name]
            bars = data['bars']
            if not (bars == int(bars) and data['seconds']==duration==
                    bars*data['beats_per_bar']*60/data['bpm']):
                errors.append(name+' metadata')
            if abs(lu+18)>.5:
                errors.append(name+' loudness')
            # Compare the wrap to neighbouring sample steps on both channels.
            local = np.vstack((x[-4410:],x[:4410]))
            ref = np.sqrt(np.mean(np.diff(local,axis=0)**2))
            step = np.max(abs(x[0]-x[-1]))/ref
            accel = np.max(abs(x[1]-2*x[0]+x[-1]))/np.sqrt(np.mean(np.diff(local,2,axis=0)**2))
            print(f'   {bars} bars, LRA {lra:.1f} LU, seam step {step:.2f} and curvature {accel:.2f} times local RMS')
            cold = db(np.max(np.abs(x[[0,-1]]))**2)
            print(f'   cold start and end maximum {cold:.1f} dBFS')
            if cold > -48:
                errors.append(name+' cold start')
            if step>6 or accel>6:
                errors.append(name+' seam')
        else:
            # Locate the strongest 10 ms of each action independently of pitch.
            power = np.mean(x.reshape(-1,441,2)**2,axis=(1,2))
            accents[name] = int(power.argmax())*10
            if onset>5 or np.max(np.abs(x[[0,-1]]))>.0001:
                errors.append(name+' onset or edge')
    contrast = np.mean([levels[n] for n in RARE])-np.mean([levels[n] for n in FREQUENT])
    print(f'Rare minus frequent = {contrast:.2f} LU. Shorter than 400 ms uses duration-corrected loudness.')
    if not 6 <= contrast <= 10:
        errors.append('effect contrast')
    cloth = [v for n,v in accents.items() if n.startswith('cloth')]
    wear = [v for n,v in accents.items() if n.startswith('wear')]
    print(f'Swatch accents {cloth} ms, garment accents {wear} ms.')
    if max(cloth)+50 > min(wear):
        errors.append('swatch and garment timing')
    for family in ('cloth','wear','word'):
        group = [l for n,l in levels.items() if n.startswith(family)]
        if np.ptp(group)>1.5:
            errors.append(family+' level spread')
    if errors:
        sys.exit('Check failed: '+', '.join(errors))
    print('Passed all checks.')


if __name__ == '__main__':
    inspect(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
