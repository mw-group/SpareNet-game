"""Independent checks on the delivered PCM. Usage: python3 check.py [folder]"""
from pathlib import Path
import json
import re
import subprocess
import sys
import wave
import numpy as np

RATE = 44100
DURATIONS = dict(dusk=65,moon=70,select=.2,glue=.8,go=.8,hint=1,undo=.3,win=2.8,fail=1.6)
GROUPS = dict(move=(2,.1),throw=(2,.4),stick=(4,.3),creak=(3,.5),bump=(3,.18))
for stem,(count,seconds) in GROUPS.items():
    for j in range(count):
        DURATIONS[stem+str(j+1)] = seconds


def db(energy):
    return 10*np.log10(energy+1.e-18)


def scan(file, song):
    # Ensure even the shortest effect has a full 400 ms R128 block.
    chain = ('' if song else 'apad=whole_dur=0.4,')+'ebur128=peak=true:framelog=verbose'
    log = subprocess.run(['/opt/homebrew/bin/ffmpeg','-hide_banner','-nostats',
        '-i',str(file),'-af',chain,'-f','null','-'],capture_output=True,check=True).stderr.decode()
    return [float(re.findall(p,log)[-1]) for p in
            (r'I:\s+([-\d.]+) LUFS',r'Peak:\s+([-\d.]+) dBFS')]


def loud_window(x):
    # Approximate K weighting via the BS.1770 shelf and high pass response.
    f = np.fft.rfftfreq(len(x),1/RATE)
    w = np.exp(-2j*np.pi*f/RATE)
    h = (1.53512486-2.69169619*w+1.19839281*w*w)/(1-1.69065929*w+.73248077*w*w)
    h *= (1-w)**2/(1-1.99004745*w+.99007225*w*w)
    a = np.fft.irfft(np.fft.rfft(x,axis=0)*h[:,None],len(x),axis=0)
    e = np.r_[0,np.cumsum(np.sum(a*a,axis=1))]
    k = RATE//10
    return db(np.max(e[k:]-e[:-k])/k)-.691


def click_score(x, song):
    # Compare the fourth difference against its local 5 ms RMS, with a
    # noise floor to ignore dither. Wrap songs and use silence for one-shots.
    a = np.pad(x,((112,112),(0,0)),mode='wrap' if song else 'constant')
    z = np.diff(a,n=4,axis=0)
    energy = np.r_[0,np.cumsum(np.sum(z*z,axis=1))]
    rms = np.sqrt((energy[221:]-energy[:-221])/442 + 1.e-6)
    return np.max(np.max(abs(z[110:-110]),axis=1)/rms)


def main():
    folder = Path(sys.argv[1] if len(sys.argv)>1 else 'out')
    manifest = json.loads((folder/'music.json').read_text())
    assert set(manifest)=={'dusk','moon'}
    assert set(p.stem for p in folder.glob('*.wav'))==set(DURATIONS)
    issues = []
    clicks = {}
    values = {}
    waves = {}
    print('file       sec    LUFS   dBTP   K100   mono  phone  >4kHz  step   onset/ms or seam')
    for name,seconds in DURATIONS.items():
        song = name in manifest
        file = folder/(name+'.wav')
        with wave.open(str(file)) as w:
            assert w.getparams()[:3]==(2,2,RATE)
            x = np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768
        n = len(x)
        dur = n/RATE
        if abs(dur/seconds-1) > (.04 if song else .15):
            issues.append(name+' duration')
        integrated,peak = scan(file,song)
        if peak>=-1.5:
            issues.append(name+' true peak')
        mono = x.mean(axis=1)
        fold = db(np.mean(mono**2)/np.mean(x*x))
        # Mono phone proxy. Power between 300 Hz and 7 kHz, including fold-down.
        power = abs(np.fft.rfft(mono))**2
        f = np.fft.rfftfreq(n,1/RATE)
        phone = fold+db(power[(f>=300)&(f<7000)].sum()/power.sum())
        bright = db(power[f>4000].sum()/power.sum())
        step = abs(np.diff(x,axis=0)).max()
        clicks[name] = click_score(x,song)
        if clicks[name]>8:
            issues.append(name+' isolated transient')
        if fold < -2 or phone < -9:
            issues.append(name+' mono/phone loss')
        if song:
            m = manifest[name]
            bars = m['bars']
            assert int(bars)==bars and m['beats_per_bar']>0
            assert abs(m['seconds']-dur)<1.e-9
            assert abs(bars*m['beats_per_bar']*60/m['tempo']*RATE-n)<1.e-6
            if abs(integrated+18) > .65:
                issues.append(name+' integrated level')
            join = abs(x[0]-x[-1]).max()
            local = np.diff(np.r_[x[-2205:],x[:2205]],axis=0)
            ratio = join / np.sqrt(np.mean(local**2))
            end = f'{ratio:.2f} x local RMS step'
            if ratio>5 or join>.05:
                issues.append(name+' seam')
            hot = '  -- '
        else:
            onset = np.nonzero(abs(mono)>.001)[0][0]*1000/RATE
            end = f'{onset:.2f}'
            if onset>5 or np.any(x[[0,-1]]):
                issues.append(name+' endpoints')
            values[name] = loud_window(x)
            waves[name] = mono
            hot = f'{values[name]:5.1f}'
        print(f'{name:8} {dur:6.3f} {integrated:6.1f} {peak:6.1f}  {hot} {fold:6.1f} {phone:6.1f} {bright:6.1f} {step:6.3f}   {end}')
    worst = max(clicks,key=clicks.get)
    print(f'Largest isolated transient score {clicks[worst]:.2f} in {worst} (flag above 8)')
    frequent = [v for k,v in values.items() if k.startswith(('select','bump','move'))]
    contrast = np.mean([values['win'],values['fail']])-np.median(frequent)
    print(f'Win/fail vs median frequent cue, K-weighted 100 ms: {contrast:.1f} dB')
    if not 6<=contrast<=10:
        issues.append('frequency hierarchy')
    for stem in GROUPS:
        variants = [a for k,a in waves.items() if k.startswith(stem)]
        n = min(map(len,variants))
        corr = np.corrcoef([a[:n] for a in variants])
        biggest = abs(corr-np.eye(len(variants))).max()
        print(f'{stem} max absolute correlation between variants {biggest:.2f}')
        if biggest>.95:
            issues.append(stem+' duplicates')
    if issues:
        sys.exit('Review '+', '.join(issues))
    print('All 23 files passed.')


if __name__=='__main__':
    main()
