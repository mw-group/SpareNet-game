#!/opt/homebrew/bin/python3
"""Audit the exported bank independently of the renderer."""
import json
import re
import subprocess
import sys
import wave
from pathlib import Path
import numpy as np

SR = 44100
directory = Path(sys.argv[1] if len(sys.argv)>1 else 'out')
ffmpeg = '/opt/homebrew/bin/ffmpeg'
music = dict(lobby=50,warm=80,deep=80)
sizes = dict(tap=.12,hit=.16,brush=.22,smash=.45,bounce=.14,net=.35,edge=.3,
             floor=.9,step=.14,whoosh=.25,toss=.35,perfect=.4,point=.8,lost=.7,
             rally=1.4,match=1.2,win=3,end=2.2)
counts = dict(hit=4,brush=3,smash=2,bounce=4,net=2,floor=2,step=4,perfect=3)
expected = {key+(str(i+1) if key in counts else ''):sec for key,sec in sizes.items()
            for i in range(counts.get(key,1))}
def db(v):
    return 20*np.log10(np.maximum(1e-10,v))
def rms(v):
    return np.mean(v*v)**.5
errors = []
def check(ok,reason):
    if not ok:
        errors.append(reason)
def measure(name):
    path = directory/(name+'.wav')
    with wave.open(str(path),'rb') as wf:
        check(wf.getparams()[:3]==(2,2,SR),name+' format')
        x = np.frombuffer(wf.readframes(wf.getnframes()),'<i2').reshape(-1,2)/32768.
    stats = subprocess.run([ffmpeg,'-nostats','-hide_banner','-i',str(path),
        '-af','ebur128=peak=true:framelog=verbose','-f','null','-'],
        capture_output=True,text=True,check=True).stderr
    peak = float(re.findall(r'Peak:\s+([-\d.]+) dBFS',stats)[-1])
    loud = float(re.findall(r'I:\s+([-\d.]+) LUFS',stats)[-1])
    check(peak < -1.5,name+' true peak')
    check(np.max(abs(x.mean(axis=0))) < .003,name+' DC')
    check(db(rms(x.mean(axis=1))/rms(x)) > -2,name+' mono loss')
    return x,peak,loud

# Rough mono phone speaker with a 300 Hz high pass and a 5 kHz rolloff.
def phone(x,loop=False):
    y = x.mean(axis=1)
    if not loop:
        y = np.pad(y,(0,2048))
    f = np.fft.rfftfreq(len(y),1/SR)
    return np.fft.irfft(np.fft.rfft(y)/np.sqrt((1+(300/(f+1))**6)*(1+(f/5000)**8)),n=len(y))[:len(x)]
def windows(y,n):
    a = y[:len(y)//n*n].reshape(-1,n)
    return db(np.sqrt((a*a).mean(axis=1)))
def spectrum(y):
    s = abs(np.fft.rfft(y[:4410],n=8192))**2
    f = np.fft.rfftfreq(8192,1/SR)
    return f[s.argmax()],np.sum(s*f)/s.sum()

def lanes(y):
    # Onset energy in the blade, shell and friction bands. Hann taper with
    # a shorter first edge keeps the initial contact inside the analysis.
    w = np.ones(882)
    w[:18] = np.linspace(0,1,18)
    w[-64:] = np.linspace(1,0,64)
    a = y[:len(y)//882*882].reshape(-1,882)
    v = abs(np.fft.rfft(a*w,axis=1))**2
    return np.array([db(np.sqrt(2*v[:,lo:hi].sum(axis=1))/882)
                     for lo,hi in [(16,27),(31,51),(55,97)]])

def effects():
    peaks,initial,centroids,band_levels,decays = {},{},{},{},{}
    print('Effect       dBTP   phone dBFS   onset   T90   mode   mean   tail')
    print('                     20ms max20    ms     ms    Hz     Hz    dB*')
    for name,seconds in expected.items():
        x,pk,_ = measure(name)
        check(len(x)==round(seconds*SR),name+' duration')
        check(np.max(abs(x[[0,-1]]))<.0001,name+' boundary click')
        y = phone(x)
        energy = np.cumsum(y*y)
        t90 = np.searchsorted(energy,energy[-1]*.9)*1000/SR
        first = np.flatnonzero(abs(x).max(axis=1)>np.max(abs(x))*.015)[0]*1000/SR
        check(first<6,name+' onset')
        mode,cent = spectrum(y)
        a = windows(y,882)
        band_levels[name] = lanes(y)[:,0]
        decays[name] = t90
        tail = db(rms(y[1764:3528])/rms(y[:882]))
        print(f'{name:12} {pk:5.1f} {a[0]:6.1f} {max(a):5.1f} {first:6.2f} {t90:6.1f} {mode:5.0f} {cent:6.0f} {tail:6.1f}')
        peaks[name],initial[name],centroids[name] = pk,a[0],cent
    print('* 40–80 ms relative to first 20 ms')
    group = lambda data,s: np.array([data[n] for n in data if n.rstrip('1234')==s])
    for s in counts:
        check(np.ptp(group(peaks,s))<2,s+' level scatter')
        check(np.ptp(group(centroids,s))>1,s+' duplicated variants')
    gap = min(group(centroids,'bounce'))-max(group(centroids,'hit'))
    delta = np.mean([peaks[n] for n in ['win','smash1','smash2','end']])-np.mean(
        np.r_[group(peaks,'hit'),group(peaks,'brush'),group(peaks,'bounce')])
    print(f'Bat/table centroid gap {gap:.0f} Hz, rare vs frequent peaks {delta:.1f} dB')
    check(gap>350,'bat/table separation')
    check(6<=delta<=10,'rare vs frequent levels')
    check(max(group(decays,'bounce'))<min(group(decays,'hit')),'table decay')
    check(min(group(decays,'brush'))>max(group(decays,'hit')),'spin decay')
    contrast = min(group(initial,'hit')) - max(group(initial,'perfect'))
    print(f'Hit over simultaneous reward, first 20 ms {contrast:.1f} dB')
    check(contrast>7,'reward competes with bat')
    return initial,band_levels

def tracks(initial,band_levels):
    info = json.loads((directory/'music.json').read_text())
    for name,seconds in music.items():
        x,pk,loud = measure(name)
        m = info[name]
        length = m['bars']*m['beats_per_bar']*60/m['bpm']
        check(m['bars']==int(m['bars']) and abs(length-m['seconds'])<1e-8 and
              round(length*SR)==len(x) and abs(length-seconds)<2,name+' loop grid')
        check(abs(loud+18)<=.65,name+' loudness')
        # Compare wrap slope and curvature with adjacent real samples.
        join = np.concatenate((x[-4410:],x[:4410]))
        slope = np.diff(join,axis=0)
        curve = np.diff(slope,axis=0)
        z = max(np.max(abs(slope[4409]))/rms(slope),np.max(abs(curve[4408:4410]))/rms(curve))
        check(z<6,name+' seam')
        y = phone(x,True)
        bed = windows(y,882)
        bars = windows(y,round(SR*length/m['bars']))
        print(f'{name:8} {length:.2f}s {loud:.1f} LUFS {pk:.1f} dBTP, seam {z:.2f} RMS, mono loss {db(rms(x)/rms(x.mean(axis=1))):.2f} dB')
        print('  phone bar RMS', ' '.join('%.0f'%a for a in bars))
        print('  phone 20ms dBFS, p5/50/95/100',np.round(np.percentile(bed,[5,50,95,100]),1))
        if name!='lobby':
            bands = lanes(y)
            for i,group in enumerate(['hit','bounce','brush']):
                margin = min(v for k,v in initial.items() if k.startswith(group))-np.percentile(bed,95)
                spectral = min(v[i] for k,v in band_levels.items() if k.startswith(group))-bands[i].max()
                print(f'  quietest {group} onset vs p95 music {margin:+.1f} dB, in its band vs max {spectral:+.1f} dB')
                check(spectral>3,name+' frequency overlap with '+group)
                check(margin>0,name+' masks '+group)

def play_test():
    """Stress the mix, including simultaneous score and bystander reactions."""
    def read(name):
        with wave.open(str(directory/(name+'.wav')),'rb') as w:
            return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768.
    bank = {key:read(key) for key in expected}
    for piece in ('warm','deep'):
        loop = read(piece)
        rng = np.random.default_rng(1207)
        # Stream unclipped stereo floats to the meter in blocks of one point.
        meter = subprocess.Popen([ffmpeg,'-nostats','-hide_banner','-f','f32le',
            '-ar',str(SR),'-ac','2','-i','-','-af','ebur128=peak=true:framelog=verbose',
            '-f','null','-'],stdin=subprocess.PIPE,stderr=subprocess.PIPE)
        for rally in range(40):
            first = (15*SR*rally)%len(loop)
            mix = np.concatenate([loop[first:first+15*SR],loop[:max(0,first+15*SR-len(loop))]])
            def play(key,at):
                if key in counts:
                    key += str(rng.integers(1,counts[key]+1))
                signal = bank[key]
                i = round(SR*at)
                mix[i:i+len(signal)] += signal
            play('toss',.04)
            t = .51
            strokes = 0
            while t<11.25:
                play('step',t-.16)
                play('brush' if rng.random()<.24 else 'hit',t)
                if rng.random()<.26:
                    play('perfect',t)
                play('bounce',t+rng.uniform(.41,.58))
                strokes += 1
                t += rng.uniform(.89,1.09)
            play('smash',t)
            play('bounce',t+.32)
            play('whoosh',t+.59)
            play('floor',t+.79)
            play('point' if rally%3 else 'lost',t+.84)
            if strokes>10:
                play('rally',t+.94)
            if rally%10==8:
                play('match',t+1.46)
            meter.stdin.write(mix.astype('<f4').tobytes())
        meter.stdin.close()
        report = meter.stderr.read().decode()
        check(meter.wait()==0,'mix meter')
        tp = float(re.findall(r'Peak:\s+([-\d.]+) dBFS',report)[-1])
        print(f'{piece} 10-minute mix at unity {tp:+.1f} dBTP, with 6 dB master trim {tp-6:+.1f} dBTP')

if __name__=='__main__':
    tracks(*effects())
    check({p.stem for p in directory.glob('*.wav')}==set(music)|set(expected),'file list')
    if errors:
        sys.exit('Review: '+', '.join(errors))
    play_test()
    print('All 37 files and the loop metadata passed.')
