#!/opt/homebrew/bin/python3
"""Independent delivery tests. No playback device is needed."""
from pathlib import Path
import json
import re
import subprocess
import sys
import wave

import numpy as np

SR = 44100
FFMPEG = '/opt/homebrew/bin/ffmpeg'
DURATIONS = dict(hut=45,slope=65,tap=.12,**{f'bell{i}':.6 for i in range(1,7)},
                 gold=1.2,wood1=.5,wood2=.5,wood3=.5,ice1=.8,ice2=.8,
                 dent1=.4,dent2=.4,burst=1.3,grow=.7,star=.9,arrive=1.6,win=3,odd=1.6,lose=2.4)


def db(power):
    return 10*np.log10(np.maximum(power,1e-14))


def meter(path,music):
    # EBU R128 needs at least 400 ms. Append measurement silence only
    # for short files. Use peak momentary loudness to compare events.
    filt = 'ebur128=peak=true'
    if not music:
        filt = 'apad=pad_dur=0.4,'+filt
    result = subprocess.run([FFMPEG,'-nostdin','-nostats','-hide_banner','-i',str(path),
                             '-af',filt,'-f','null','-'],capture_output=True,check=True,text=True)
    trace,summary = result.stderr.split('Summary:')[-2:]
    momentary = np.array(re.findall(r' M:\s*([-\d.]+)',trace),float)
    lufs = float(re.search(r'I:\s*([-\d.]+) LUFS',summary)[1])
    tp = float(re.search(r'Peak:\s*([-\d.]+) dBFS',summary)[1])
    return lufs,tp,momentary


def spectrum(mono):
    n = 2048
    # Half-overlapping Hann windows, including the leading transient.
    x = np.pad(mono,n//2)
    blocks = np.lib.stride_tricks.sliding_window_view(x,n)[::n//2]
    p = np.abs(np.fft.rfft(blocks*np.hanning(n),axis=1))**2
    return p, np.fft.rfftfreq(n,1/SR)


def phone_bands(p,f):
    # Third-octave bands. A screening test for masking, not a listening test.
    edges = 300*2**(np.arange(15)/3)
    return np.stack([p[:,(f>=lo)&(f<hi)].sum(axis=1)
                     for lo,hi in zip(edges,edges[1:])],axis=1)


def check(folder):
    info = json.loads((folder/'music.json').read_text())
    errors, levels, bell_notes, waves = [],{},[],{}
    def test(ok,message):
        if not ok:
            errors.append(message)
    test(set(info)=={'hut','slope'},'Unexpected music metadata')
    test(set(f.stem for f in folder.glob('*.wav'))==set(DURATIONS),'Unexpected WAV list')
    print('file       sec  I-LUFS  M-max  dBTP   mono  phone   >4k   onset(ms) / seam step')
    margins = {}
    fingerprints = {}
    for name,duration in DURATIONS.items():
        path = folder/(name+'.wav')
        music = name in ('hut','slope')
        with wave.open(str(path),'rb') as f:
            test(f.getparams()[:3]==(2,2,SR) and f.getcomptype()=='NONE',name+' format')
            x = np.frombuffer(f.readframes(f.getnframes()),'<i2').reshape(-1,2)/32768.
        seconds = len(x)/SR
        test(abs(seconds-duration)<(.04*duration if music else .0001),name+' length')
        lu,tp,m = meter(path,music)
        test(tp < -1.5,name+' true peak')
        mono = x.mean(axis=1)
        loss = db(mono.var()/x.var())
        test(-2.5<loss<0,name+' mono or stereo image')
        spectra,freqs = spectrum(mono)
        p = spectra.sum(axis=0)
        phone = db(p[(freqs>300)&(freqs<6000)].sum()/p.sum())
        high = db(p[freqs>4000].sum()/p.sum())
        test(phone>-9,name+' weak phone band')
        if music:
            meta = info[name]
            test(meta['seconds']==seconds and
                 len(x)==round(SR*60*meta['bars']*meta['beats_per_bar']/meta['bpm'])
                 and int(meta['bars'])==meta['bars'],name+' bar length')
            test(abs(lu+18)<=.55,name+' loudness')
            jump = abs(x[0]-x[-1]).max()
            slopes = np.abs(np.diff(np.vstack([x[-4410:],x[:4410]]),axis=0))
            limit = np.quantile(slopes,.999)
            test(jump<limit,name+' discontinuity at loop point')
            detail = f'{jump:.5f} (local p99.9 {limit:.5f})'
            sections = np.array_split(m[3:],meta['bars']//8)
            print(name,'8-bar mean levels (LUFS)',[round(float(db(np.mean(10**(a/10)))),1) for a in sections])
            if name=='slope':
                band_power = phone_bands(spectra,freqs)
                music_windows = band_power[:len(band_power)//5*5].reshape(-1,5,14).mean(axis=1)
        else:
            onset = np.argmax(np.max(abs(x),axis=1)>.001)*1000/SR
            test(onset<5 and not x[[0,-1]].any(),name+' attack or endpoints')
            test(abs(x[-44:]).max()<.001,name+' tail')
            levels[name] = max(m)
            waves[name] = mono
            # Compare the opening ~100 ms with every similar-length window
            # of slope in mono. Report the lower decile of the best band.
            attack = phone_bands(spectra[:5],freqs).mean(axis=0)
            fingerprints[name] = np.sqrt(attack/attack.sum())
            margins[name] = np.percentile(db(attack/music_windows).max(axis=1),10)
            if name.startswith('bell'):
                spec = np.abs(np.fft.rfft(mono,SR*2))
                bell_notes.append(spec.argmax()/2)
                test(db(mono[SR//2:].var()/mono[:SR//10].var()) < -22,name+' repeat overlap')
            detail = f'{onset:.2f}'
        print(f'{name:8} {seconds:5.2f} {lu:7.1f} {max(m):6.1f} {tp:5.1f} {loss:6.2f} {phone:6.1f} {high:5.1f}   {detail}')
    print('Bell fundamentals (Hz)',', '.join(f'{n:g}' for n in bell_notes))
    scale = 440*2**((np.array([79,81,83,84,86,88])-69)/12)
    test(np.max(abs(1200*np.log2(bell_notes/scale)))<15,'Bell tuning')
    for k in ('wood','ice','dent'):
        group = [v for n,v in waves.items() if n.startswith(k)]
        corr = np.corrcoef(group)
        test(np.max(abs(corr-np.eye(len(group))))<.85,k+' variants too similar')
    frequent = np.mean([v for k,v in levels.items() if k.startswith('bell') or k=='tap'])
    rare = np.mean([levels[k] for k in ('gold','win','burst','arrive','odd','lose')])
    print(f'Frequent to rare contrast {rare-frequent:.1f} LU (loudest 400 ms)')
    test(6.5<=rare-frequent<=9.5,'Effect contrast')
    weak = min(margins,key=margins.get)
    print(f'Lowest phone-band onset margin over slope, 10th percentile: {weak} {margins[weak]:.1f} dB')
    test(margins[weak]>0,'Possible onset masking')
    for a,b in [('win','lose'),('star','gold'),('dent1','grow'),('dent2','grow')]:
        print(f'{a} / {b} onset spectrum similarity: {fingerprints[a]@fingerprints[b]:.2f}')
    if errors:
        raise SystemExit('Failed: '+', '.join(errors))
    print(f'Passed all checks on {len(DURATIONS)} files.')


if __name__=='__main__':
    check(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
