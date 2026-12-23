"""Measure Windbend renders independently with FFmpeg and NumPy."""
import json, sys, wave, subprocess, re
from pathlib import Path
import numpy as np

folder=Path(sys.argv[1] if len(sys.argv)>1 else 'out')
music=dict(garage=60,sun=90,mist=90,night=90)
beds=dict(engine=2,wind=4,tyre=2,gravel=2.5,rain=4)
events=dict(tap=.12,gear=.18,count=.5,go=1.2,burst=.8,draft=.6,jump=.5,
            land1=.45,land2=.45,stunt=.6,touch1=.3,touch2=.3,wall1=.5,wall2=.5,
            crash=1.2,up=.7,pass1=.5,pass2=.5,lap=.9,last=1.8,win=3,done=2,join=.6)
meta=json.loads((folder/'music.json').read_text()) if (folder/'music.json').exists() else {}
rate=44100
errors=[]
def test(ok,why):
    if not ok: errors.append(why)
def db(x):
    return 10*np.log10(np.maximum(1.e-18,x))
def power(x):
    return np.mean(x*x)
def read(name):
    with wave.open(str(folder/(name+'.wav')),'rb') as w:
        test(w.getparams()[:3]==(2,2,rate),name+' format')
        return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768.
def meter(name):
    # Pad events to measure even the shortest transients. For loops include
    # an actual join in FFmpeg's oversampled true peak measurement.
    more=['-stream_loop','1'] if name in music or name in beds else []
    cmd=['/opt/homebrew/bin/ffmpeg','-nostats','-hide_banner',*more,'-i',str(folder/(name+'.wav')),
         '-af',('apad=pad_dur=0.4,' if name in events else '')+'ebur128=peak=true','-f','null','-']
    log=subprocess.run(cmd,capture_output=True,check=True,text=True).stderr
    loud=float(re.findall(r'I:\s*(-?[.0-9]+) LUFS',log)[-1])
    tp=float(re.findall(r'Peak:\s*(-?[.0-9]+) dBFS',log)[-1])
    moment=max(map(float,re.findall(r'\sM:\s*(-?[.0-9]+)',log)))
    return loud,tp,moment

def spectrum(x):
    p=abs(np.fft.rfft(x))**2
    return np.fft.rfftfreq(len(x),1/rate),p/p.sum()
def windows(x):
    # 40 ms Hann windows, half overlap, approximate one-third-octave bands.
    frames=np.lib.stride_tricks.sliding_window_view(x,1764)[::882]
    freq=abs(np.fft.rfft(frames*np.hanning(1764)))**2
    edges=np.rint(11*2**(np.arange(16)/3)).astype(int)
    return np.stack([freq[:,i:j].sum(1) for i,j in zip(edges,edges[1:])],axis=1)

def traffic():
    # A conservative mono stress test. Full player, wind, rain, and music,
    # with three nearby engines at -6 dB each. No game-side effects ducking.
    t=np.arange(12*rate)
    def loop(n,ratio,offset):
        x=read(n).mean(1)
        return np.interp(t*ratio+offset,np.arange(len(x)),x,period=len(x))
    bg=loop('night',1,rate*9)+loop('wind',1,0)+loop('rain',1,0)
    for i,v in enumerate([1.31,.78,1.65,1.07]):
        bg+=loop('engine',v,i*1179)*(1 if not i else .5)
    floor=np.percentile(windows(bg),75,axis=0)
    print('Strongest phone band above busy harbour background (dB)')
    signatures={}
    contrasts={}
    for n in events:
        x=read(n).mean(1)
        spec=windows(np.pad(x,(0,882)))
        contrasts[n]=round(float(db(np.max(spec/floor))),1)
        # Compare timing and spectral shape independent of playback gain.
        sig=windows(np.pad(x,(0,3*rate-len(x))))**.4
        signatures[n]=sig.ravel()/np.linalg.norm(sig)
    print(contrasts)
    pairs=[]
    for n,a in signatures.items():
        for k,b in signatures.items():
            if n<k and n.rstrip('12')!=k.rstrip('12'):
                pairs.append((round(float(a@b),3),n,k))
    print('Most similar unpaired cues (time and frequency envelope only)',sorted(pairs,reverse=True)[:4])

def audit():
    levels={}
    test(set(meta)==set(music),'music.json keys')
    print('            sec    I   dBTP   Mmax   mono  phone   >4k  crest  joinZ  range')
    for name,sec in (music|beds|events).items():
        if not (folder/(name+'.wav')).exists():
            errors.append('missing '+name)
            continue
        x=read(name)
        dur=len(x)/rate
        test(abs(dur-sec)<(.04*sec if name in music else .0001),name+' duration')
        loud,tp,moment=meter(name)
        levels[name]=moment
        test(tp < -1.5,name+' true peak')
        test(abs(x.mean())<.001,name+' DC')
        if name in music and name in meta:
            m=meta[name]
            test(isinstance(m['bars'],int) and m['bars']*m['beats_per_bar']*60/m['bpm']==m['seconds']==dur,name+' timing')
            test(abs(loud+18)<=.7,name+' LUFS')
        mono=x.mean(axis=1)
        ratio=db(power(mono)/power(x))
        test(ratio>-3.1,name+' mono loss')
        f,p=spectrum(mono)
        phone=db(p[(f>=280)&(f<7500)].sum())+ratio
        bright=db(p[f>4000].sum())
        crest=db(np.max(abs(x))**2/power(x))
        detail=''
        if name not in events:
            w=4410
            z=abs(x[0]-x[-1])/np.std(np.diff(np.vstack((x[-w:],x[:w])),axis=0),axis=0)
            test(max(z)<5,name+' seam')
            blocks=db(np.mean(mono[:len(mono)//w*w].reshape(-1,w)**2,axis=1))
            span=np.percentile(blocks,95)-np.percentile(blocks,5)
            detail=f'{max(z):6.2f} {span:6.1f}'
            if name in beds:
                test(span<4,name+' pumping')
                # Look for recurring slow accent patterns in the 50 ms RMS.
                # This window averages two engine cycles, preserving throttle
                # movement while rejecting the intended ignition rhythm.
                envelope=np.sqrt(np.mean(mono.reshape(-1,2205)**2,axis=1))
                mod=max(abs(np.fft.rfft(envelope))[1:])*2/envelope.sum()
                test(mod<.15,name+' strong slow modulation')
        else:
            test(power(x[:132])>power(x)*.0001,name+' late onset')
            test(abs(x[0]).max()<.0001 and abs(x[-1]).max()<.0001,name+' ends')
        print(f'{name:9} {dur:5.2f} {loud:5.1f} {tp:6.1f} {moment:6.1f} {ratio:6.1f} {phone:6.1f} {bright:5.1f} {crest:6.1f} {detail}')
    if not set(music|beds|events).issubset(levels):
        print('FAILED '+', '.join(errors))
        return True
    for stem in ['pass','wall','touch','land']:
        test(not np.array_equal(read(stem+'1'),read(stem+'2')),stem+' duplicate variants')
    traffic()
    def mean(names):
        return np.mean([levels[n] for n in names.split()])
    gap=mean('win go last crash')-mean('tap gear tyre wind engine gravel rain burst draft pass1 pass2 touch1 touch2')
    print('Frequent vs big event gap %.2f LU'%gap)
    test(6<gap<10,'event contrast')
    f,p=spectrum(read('engine').mean(axis=1))
    for speed in [.5,1,2]:
        peaks=(np.argsort(-p)[:6])
        print('Engine x%.1f, phone %.1f dB, >3 kHz %.1f dB, strongest Hz'%(speed,
              db(p[(f*speed>=280)&(f*speed<7500)].sum()),db(p[f*speed>3000].sum())),np.round(f[peaks]*speed,1))
    print('FAILED '+', '.join(errors) if errors else 'All technical checks passed.')
    return bool(errors)

if __name__=='__main__':
    sys.exit(audit())
