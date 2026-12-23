#!/opt/homebrew/bin/python3
"""Independent delivery and mix checks. Usage: python3 check.py [out]."""
import itertools
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

SR = 44100
FF = '/opt/homebrew/bin/ffmpeg'
folder = Path(sys.argv[1]) if len(sys.argv)>1 else Path('out')
lengths = dict(isle=120,title=60,tap=.12,page=.3,coin=.4,cast=.9,dip=.5,hook=.4,
               catch=1.2,slip=.7,build=1.1,done=2.4,heart=1,tide=2.5,ferry=2.6,bell=6,waves=12)
families = dict(talk=(4,.25),step=(4,.12),pick=(3,.3),plant=(3,.4),water=(2,.7),
                reap=(3,.4),tug=(3,.45),answer=(8,1.2))
for family,(count,sec) in families.items():
    lengths.update({family+str(i):sec for i in range(1,count+1)})
errors = []


def test(condition, message):
    if not condition:
        errors.append(message)


def loudness(path):
    # A gated integrated measurement needs 400 ms, even for a tiny button.
    result = subprocess.run([FF,'-hide_banner','-nostats','-i',str(path),'-af',
                             'apad=pad_dur=0.4,ebur128=peak=true:framelog=verbose',
                             '-f','null','-'],stderr=subprocess.PIPE,check=True)
    return [float(re.findall(label+r':\s*(-?[0-9.]+)',result.stderr.decode())[-1])
            for label in ['I','Peak']]


def dbp(x):
    return 10*np.log10(np.maximum(x,1.e-18))


def blocks(x, n):
    return np.mean(x[:len(x)//n*n].reshape(-1,n)**2,axis=1)


def spectrum(x):
    # Sum short windows. Don't let the leading impact disappear into a taper.
    n = 2048
    a = np.pad(x,(n//2,n))
    a = np.lib.stride_tricks.sliding_window_view(a,n)[::n//2]
    power = np.abs(np.fft.rfft(a*np.hanning(n)))**2
    f = np.fft.rfftfreq(n,1/SR)
    ratio = power[:,(f>=300)&(f<5000)].sum(1)/np.maximum(power.sum(1),1.e-20)
    w = power.sum(0)
    phone = w[(f>=300)&(f<5000)].sum()/w.sum()
    return (w@f/w.sum(),dbp(phone),dbp(w[f>=4000].sum()/w.sum()),
            dbp((power.sum(1)*ratio).max()*4/(n*n*.75)))


def strongest(y, start, end, low=100, high=550):
    a = y[round(start*SR):round(end*SR)]
    w = abs(np.fft.rfft(a*np.hanning(len(a)),SR*2))
    return (np.argmax(w[low*2:high*2])+low*2)/2


def loop_report(name, x, y):
    diff = np.diff(x,axis=0)
    seam = np.max(abs(x[0]-x[-1]))
    ratio = seam/np.sqrt(np.mean(diff**2))
    near = np.concatenate((y[-4410:],y[:4410]))
    local = dbp(np.mean(near**2)/np.mean(y*y))
    dyn = dbp(blocks(y,SR))
    print('    join %.2f x RMS slope, local %+.1f dB, 1s RMS p05/50/95 %s' %
          (ratio,local,np.round(np.percentile(dyn,[5,50,95]),1)))
    test(ratio<6 and local>-24, name+' possible discontinuity')
    if name in ('isle','title'):
        test(np.ptp(dyn)<27,name+' wide level swing')



def phone_mix():
    # Compare the cue's strongest 80 ms with the island bed in octave bands.
    # This is a masking proxy, not a simulation of a specific handset.
    def mono(name):
        with wave.open(str(folder/(name+'.wav')),'rb') as w:
            return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).mean(1)/32768

    def bands(x):
        n = 3528
        segments = np.lib.stride_tricks.sliding_window_view(x,n)[::n//2]
        power = np.abs(np.fft.rfft(segments*np.hanning(n)))**2
        edges = [300,600,1200,2400,4800]
        return dbp(np.stack([power[:,round(a*.08):round(b*.08)].sum(1)
                             for a,b in zip(edges,edges[1:])],axis=1)*16/(3*n*n))

    bed = bands(mono('isle')+np.tile(mono('waves'),10))
    typical = np.percentile(bed,75,axis=0)
    print('Phone octave levels at the 75th percentile of the music + surf',np.round(typical,1))
    for name in ('tap','step1','water1','plant1','reap1','pick1','dip','hook','tug1',
                 'slip','ferry','bell','talk4'):
        cue = bands(mono(name))
        early = np.max(cue[:5],axis=0)
        print(f'    {name:8s} early octave margins in dB',np.round(early-typical,1))

def report():
    meta = json.loads((folder/'music.json').read_text())
    test(set(meta)=={'isle','title'},'music index')
    test(set(lengths)=={p.stem for p in folder.glob('*.wav')},'file manifest')
    variants = {}
    levels = {}
    phones = {}
    print('             sec   LUFS*   dBTP  RMS dB  monoΔ  phoneΔ  >4kΔ  center Hz  attack ms')
    for name, d in lengths.items():
        path = folder/(name+'.wav')
        with wave.open(str(path),'rb') as w:
            test(w.getparams()[:4]==(2,2,SR,round(d*SR)),name+' format or length')
            x = np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768.
        y = x.mean(axis=1)
        level,peak = loudness(path)
        levels[name] = level
        power = np.mean(x*x)
        mono = dbp(np.mean(y*y)/power)
        centroid, phone, top, phone_peak = spectrum(y)
        phones[name] = phone_peak
        hit = np.argmax(np.max(abs(x),axis=1)>np.max(abs(x))*.02)*1000/SR
        print(f'{name:10s} {d:5.2f} {level:7.1f} {peak:6.1f} {dbp(power):7.1f} '
              f'{mono:6.2f} {phone:7.1f} {top:6.1f} {centroid:8.0f} {hit:10.2f}',flush=True)
        test(peak < -1.5,name+' true peak')
        test(mono>-2.5 and power>1.e-8,name+' mono or silence')
        test(abs(y.mean())<.003,name+' DC offset')
        if name in ('isle','title','waves'):
            loop_report(name,x,y)
        else:
            test(hit<20,name+' slow start')
            test(np.max(abs(x[[0,-1]]))<.0001,name+' edges')
        if name in meta:
            m = meta[name]
            sec = 60*m['beats_per_bar']*m['bars']/m['bpm']
            test(m['seconds']==sec==d and isinstance(m['bars'],int),name+' bar count')
            test(abs(level+18)<=1.3,name+' music loudness')
        if name=='ferry':
            tones = [strongest(y,.16,.62),strongest(y,1.15,1.85)]
            print('    Ferry centers in Hz',tones)
            test(258<tones[0]<265 and 325<tones[1]<333,'ferry question')
        if name=='bell':
            decay = dbp(blocks(y,SR))
            print('    Bell tail dB per second', np.round(decay,1))
            test(np.all(np.diff(decay)<0) and decay[4]>-55,'bell decay')
        if name[-1].isdigit():
            variants.setdefault(name[:-1],[]).append(y)
    for key,ys in variants.items():
        pair = max(abs(np.dot(a,b))/np.sqrt(np.dot(a,a)*np.dot(b,b))
                   for a,b in itertools.combinations(ys,2))
        print('%s highest take correlation %.2f' % (key,pair))
        test(pair<.96,key+' nearly identical variations')
    test(levels['isle']>levels['title'],'title level')
    familiar = np.mean([v for k,v in levels.items() if k.startswith(('pick','plant','water','reap','talk'))])
    important = np.mean([levels[k] for k in ['ferry','done','bell']])
    print('Frequent / rare integrated %.1f / %.1f, gap %.1f LU' %
          (familiar,important,important-familiar))
    test(6<=important-familiar<=13,'frequency hierarchy')
    fishing = ['cast','dip','hook','tug1','tug2','tug3','catch','slip']
    print('Loudest phone-band window dB', {n:round(float(phones[n]),1) for n in fishing})
    test(phones['dip']>max(phones[n] for n in fishing if n!='dip'),'dip salience')
    print('* Short cues include zero padding for the 400 ms meter window.')
    phone_mix()
    if errors:
        raise SystemExit('Review: '+', '.join(errors))
    print(len(lengths),'files passed')


if __name__=='__main__':
    report()
