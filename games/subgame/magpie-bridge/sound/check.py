#!/opt/homebrew/bin/python3
"""Measure a rendered Magpie Bridge set. Usage: check.py [output folder]."""
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

SR = 44100
FFMPEG = '/opt/homebrew/bin/ffmpeg'
EXPECTED = dict(river=80, tap=.12, nope=.25, drop=.3, birds=1.2, cloud=.6,
                moon=1.4, faster=.8, win=3, lose=2)
for group, lengths in [('move',[.08]*3), ('turn',[.15]*3), ('land',[.2]*3),
                       ('bridge',[1.2,1.2,1.3,1.5]), ('star',[.7,.7,.9])]:
    EXPECTED.update({group+str(i):t for i,t in enumerate(lengths,1)})


def read(path):
    with wave.open(str(path),'rb') as w:
        assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(SR,2,2),path
        data = np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768.
    return data


def ebu(path):
    proc = subprocess.run([FFMPEG,'-hide_banner','-nostats','-i',str(path),'-af',
        'ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,check=True)
    report = proc.stderr.decode().split('Summary:')[-1]
    return [float(re.search(tag+r'\s+(-?[\d.]+)',report)[1]) for tag in ('I:', 'Peak:')]


def db(p):
    return 10*np.log10(np.maximum(p,1e-14))


def power(x):
    return (x*x).mean()


def window(x):
    # Maximum short-window power, including for files shorter than EBU's gate.
    m = round(.08*SR)
    p = np.r_[0,np.cumsum(x*x)]
    return (p[m:]-p[:-m]).max()/m


def phone(x):
    # Approximate a mono handset passband. This is only a translation check.
    f = np.fft.rfftfreq(len(x),1/SR)
    h = (1+(290/np.maximum(f,1))**6)**-.5 * (1+(f/6600)**6)**-.5
    return np.fft.irfft(np.fft.rfft(x)*h,len(x))


def spectrum(x):
    y = np.fft.rfft(x)
    p = abs(y)**2
    f = np.fft.rfftfreq(len(x),1/SR)
    return (p*f).sum()/p.sum(), f[p.argmax()], db(p[f>4000].sum()/p.sum())


def river_check(x, info):
    assert info['bars']*info['beats_per_bar']*60/info['bpm']==info['seconds']==len(x)/SR
    joint = np.abs(x[0]-x[-1]).max()
    delta = np.abs(np.diff(x,axis=0))
    local = np.vstack((delta[:4410],delta[-4410:]))
    scale = np.percentile(local,99.9)
    print('Loop step %.6f, nearby 99.9th percentile %.6f' % (joint,scale))
    assert joint < 1.6*scale
    bars = x.mean(axis=1).reshape(info['bars'],-1)
    print('Sections    RMS    phone    centroid Hz    >4k dB')
    for a,b in [(0,4),(4,12),(12,20),(20,24),(24,32),(32,40)]:
        y = bars[a:b].ravel()
        c,_,h = spectrum(y)
        print('%2d-%2d     %5.1f   %5.1f      %5.0f         %5.1f' %
              (a+1,b,db(power(y)),db(power(phone(y))),c,h))


def mixes(files):
    # Stack a dense passage over the refrain with no ducking.
    music = files['river'][48*SR:56*SR]
    fx = np.zeros_like(music)
    def add(at,key):
        i = round(at*SR)
        fx[i:i+len(files[key])] += files[key]
    for i in range(64):
        add(i/8,'move'+str(i%3+1))
    for i in range(16):
        add(.025+i/2,'turn'+str(i%3+1))
    for i in range(7):
        add(i+.35,'land'+str(i%3+1))
    for i in [1,4]:
        add(i+.281,'drop')
    add(.52,'nope')
    add(2.5,'faster')
    add(5.4,'birds')
    add(5.4,'bridge4')
    print('Stress mix music %.1f, FX %.1f dB RMS, summed sample peak %.1f dBFS' %
          (db(power(music)),db(power(fx)),db(np.max(abs(fx+music))**2)))


def long_play(files):
    # Ten minutes of dense play. Process 10 s at a time with a carry for tails.
    rng = np.random.default_rng(717)
    music = files['river']
    fx = np.zeros((13*SR,2))
    peak = 0
    clipped = 0
    running = []
    for section in range(60):
        def hit(t, name):
            i = round(t*SR)
            fx[i:i+len(files[name])] += files[name]
        for family, count in [('move',80), ('turn',20), ('land',10)]:
            for i in range(count):
                hit((i+rng.uniform(.15,.85))*10/count,family+str(rng.integers(1,4)))
        for j in range(10):
            sec = section*10+j
            if sec%3==0:
                hit(j+.49,'drop')
            if sec%60==59:
                hit(j+.16,'faster')
            if sec%15==7:
                hit(j+.25,'birds')
                hit(j+.25,'bridge'+str(int(rng.choice([1,1,1,1,2,2,3,4]))))
            if sec%11==1:
                hit(j+.75,'nope')
        i = section*10*SR % len(music)
        m = music[i:i+10*SR]
        effects = fx[:len(m)]
        summed = m+effects
        peak = max(peak,np.max(abs(summed)))
        clipped += (abs(summed)>1).sum()
        running.append(db(power(effects)/power(m)))
        fx[:3*SR] = fx[10*SR:]
        fx[3*SR:] = 0
    print('10 min simulation: median FX/music %+.1f dB, peak %.1f dBFS, %d clipped samples'
          % (np.median(running),db(peak*peak),clipped))


def main(folder):
    info = json.loads((folder/'music.json').read_text())['river']
    assert {p.stem for p in folder.glob('*.wav')}==set(EXPECTED)
    files,levels = {},{}
    print('Name      sec    dBTP   RMS80   mono loss  phone80  center Hz  peak Hz   >4k dB  start ms')
    for name,dur in EXPECTED.items():
        path = folder/(name+'.wav')
        x = files[name] = read(path)
        assert len(x)==round(SR*dur),name
        lufs,peak = ebu(path)
        assert peak < -1.5,(name,peak)
        mono = x.mean(axis=1)
        center,dominant,top = spectrum(mono)
        start = np.flatnonzero(abs(mono)>.01*abs(mono).max())[0]*1000/SR
        loss = db(power(mono)/power(x))
        rms = db(window(np.sqrt((x*x).mean(axis=1))))
        levels[name] = rms
        print('%-8s %5.2f   %5.1f   %5.1f   %6.2f     %5.1f    %6.0f    %6.0f    %5.1f   %5.2f' %
              (name,dur,peak,rms,loss,db(window(phone(mono))),center,dominant,top,start))
        assert loss > -3 and abs(x.mean())<.001,name
        if name=='river':
            print('River %.1f LUFS' % lufs)
            assert abs(lufs+18)<=1
            river_check(x,info)
        else:
            assert start < 5 and not np.any(x[[0,-1]]),name
    for family in ('turn','land','move'):
        variants = [files[family+str(i)].mean(axis=1) for i in [1,2,3]]
        print(family,'maximum variant correlation %.2f' % np.max(
              np.abs(np.corrcoef(variants)-np.eye(3))))
    def group(names):
        return np.mean([levels[k] for k in names.split()])
    print('Rare minus frequent %.1f dB' % (group('bridge3 bridge4 moon win star3')-
                                          group('tap move1 turn1 land1 drop')))
    for family,count in [('star',3),('bridge',4)]:
        assert np.all(np.diff([levels[family+str(i+1)] for i in range(count)])>0)
    assert levels['birds'] < levels['bridge1']-6
    mixes(files)
    long_play(files)
    print('Checked %d files' % len(files))


if __name__=='__main__':
    main(Path(sys.argv[1]) if len(sys.argv)>1 else Path('out'))
