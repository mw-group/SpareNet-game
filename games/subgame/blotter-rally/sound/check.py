#!/opt/homebrew/bin/python3
"""Check delivered files, independent of the renderer. Optional folder argument."""
import json
from pathlib import Path
import re
import subprocess
import sys
import wave
import numpy as np

SR = 44100
MUSIC = dict(drawer=60,morning=80,journey=80,midnight=80)
LOOPS = ('motor','rough','skid')
FX = dict(tap=.12,motor=2,skid=2,rough=2,count=.3,go=.7,hop=.18,
          land1=.25,land2=.25,charge1=.25,charge2=.28,charge3=.32,burst=.6,
          bump1=.2,bump2=.2,bump3=.2,wall1=.3,wall2=.3,parcel=.4,got=.35,
          eraser=.5,plane=.6,note=.35,ink=.45,band=.55,clip=.5,bubble=.4,
          pop=.35,key=.9,hit=.6,score=.35,pass_=.35,lap=.7,last=.9,win=2.4,done=1.6,join=.5)
FX['pass']=FX.pop('pass_')

def meter(path,repeat=False):
    # Tile short cues for a comparative loudness measurement. Peak checks
    # always use the original file. A repeated cue is not a playback mix.
    cmd = ['/opt/homebrew/bin/ffmpeg','-hide_banner','-nostats','-i',str(path),
           '-af',('aloop=loop=19:size=44100,' if repeat else '')+
           'ebur128=peak=true:framelog=verbose','-f','null','-']
    log = subprocess.run(cmd,check=True,capture_output=True,text=True).stderr
    def val(tag): return float(re.search(tag+r':\s+([-\d.]+)',log).group(1))
    return val('I'),val('Peak'),val('LRA')

def rms(x):
    return np.sqrt(np.mean(x*x))

def db(v):
    return 20*np.log10(np.maximum(v,1e-12))

def spectrum(y):
    # Power spectrum averaged over 40 ms frames.
    n = 1764
    blocks = np.lib.stride_tricks.sliding_window_view(y,n)[::441]
    f = np.fft.rfftfreq(n,1/SR)
    power = abs(np.fft.rfft(blocks*np.hanning(n)))**2
    return f,power

def ratio(f,a,lo,hi):
    return 10*np.log10(np.sum(a[(f>=lo)&(f<hi)])/a.sum())

def check(folder):
    issues = []
    def test(ok,msg):
        if not ok: issues.append(name+' '+msg)
    metadata = json.loads((folder/'music.json').read_text())
    assert set(metadata)==set(MUSIC)
    levels,features,centers,phone_bands = {},{},{},{}
    boundaries = np.array([300,425,600,850,1200,1700,2400,3400,4800,6000])
    highest = (-np.inf,'')
    print('Cue         LUFS dBTP   RMS  mono  phone bright   Hz   extra diagnostics')
    for name,secs in {**MUSIC,**FX}.items():
        path = folder/(name+'.wav')
        with wave.open(str(path),'rb') as fp:
            test((fp.getframerate(),fp.getnchannels(),fp.getsampwidth(),fp.getcomptype())==
                 (SR,2,2,'NONE'),'format')
            x = np.frombuffer(fp.readframes(fp.getnframes()),dtype='<i2').reshape(-1,2)/32768.
        test(len(x)==round(secs*SR),'duration')
        lu,peak,lra = meter(path)
        if secs<.4:
            lu,tiled_peak,_ = meter(path,True)
            peak = max(peak,tiled_peak)
        highest = max(highest,(peak,name))
        test(peak < -1.5,'true peak')
        levels[name] = lu
        extra = ''
        y = x.mean(axis=1)
        mono = db(rms(y)/rms(x))
        test(mono>-1.5,'mono loss')
        f,w = spectrum(y)
        a = w.sum(axis=0)
        phone = ratio(f,a,300,6000)
        bright = ratio(f,a,4000,22050)
        centroid = np.sum(f*a)/a.sum()
        centers[name] = centroid
        phone_bands[name] = np.stack([w[:,(f>=l)&(f<r)].sum(1)
                                      for l,r in zip(boundaries,boundaries[1:])],axis=1)
        test(phone>-12,'weak 300 Hz to 6 kHz band')
        test(bright<-6,'high treble')
        if name in MUSIC:
            info = metadata[name]
            test(abs(lu+18)<=.5,'music loudness')
            test(info['bars']%1==0 and info['beats_per_bar']==4 and
                 info['seconds']==secs==info['bars']*240/info['bpm'],'bar count')
            extra += f'LRA {lra:.1f} '
        if name in MUSIC or name in LOOPS:
            # Compare the seam with both the local waveform and its slopes.
            around = np.concatenate((x[-4410:],x[:4410]))
            steps = []
            for order in [1,2]:
                diff = np.diff(around,axis=0,n=order)
                steps.append(np.max(abs(diff[4410-order:4410])/np.std(diff,axis=0)))
            test(max(steps)<5,'seam')
            extra += 'seam %.2f/%.2f sigma '%tuple(steps)
            if name in LOOPS:
                p = db(np.sqrt(np.sum(w,axis=1)))
                dev = p.std()
                extra += f'40ms SD {dev:.2f} dB'
                test(dev<2,'uneven sustain')
                # Large secondary peaks would indicate a shorter repeating cell.
                corr = np.fft.irfft(abs(np.fft.rfft(y))**2)
                secondary = np.max(abs(corr[SR//8:len(y)//2]))/corr[0]
                extra += f' correlation {secondary:.2f}'
                test(secondary<.45,'short repeating pattern')
                if name=='motor':
                    for speed in [.5,1,2]:
                        retained = ratio(f*speed,a,300,6000)
                        extra += ' %gx %.1fdB'%(speed,retained)
                        test(retained>-12,'phone band at %gx'%speed)
        else:
            attack = np.flatnonzero(np.max(abs(x),axis=1)>.005*np.max(abs(x)))[0]/SR
            edge = np.max(abs(x[[0,-1]]))
            test(attack<.005,'late onset')
            test(edge<.0001,'edge offset')
            extra = f'attack {attack*1000:.2f}ms edge {edge*32768:.0f} LSB'
            # Compare time-varying spectra on a common relative timeline.
            bands = [0,150,225,300,400,525,650,800,1000,1300,1600,2100,2700,3500,5000,8000,22051]
            h = np.stack([w[:,(f>=l)&(f<r)].sum(1) for l,r in zip(bands,bands[1:])],1)
            h = h[np.rint(np.linspace(0,len(w)-1,20)).astype(int)]**.35
            features[name] = h/np.linalg.norm(h)
        print(f'{name:10} {lu:5.1f} {peak:5.1f} {db(rms(x)):5.1f} {mono:5.1f} {phone:6.1f} {bright:6.1f} {centroid:5.0f}   {extra}')
    print('Highest true peak %.1f dBTP in %s'%highest)
    def group(names):
        return np.mean([levels[k] for k in names.split()])
    margin = group('win done go')-group('tap hop bump1 bump2 bump3 land1 land2 charge1 burst pass')
    print('Loudness gap between big and frequent cues %.1f dB'%margin)
    if not 6<margin<10: issues.append('effect levels')
    if not levels['charge1']<levels['charge2']<levels['charge3']: issues.append('charge progression')
    if not centers['charge1']<centers['charge2']<centers['charge3']: issues.append('charge spectrum')
    # A masking screen in mono. Compare the 80th percentile of cue power
    # against average music plus four uncorrelated motors at nominal pitch.
    # This is a level comparison, not a model of the listener or the mixer.
    motors = 4*phone_bands['motor'].mean(0)
    print('Strongest phone band above backing, worst of three races')
    for name in ('count','go','wall1','wall2','pop','hit','last'):
        sig = np.percentile(phone_bands[name],80,axis=0)
        excess = min(np.max(10*np.log10(sig/(motors+phone_bands[m].mean(0))))
                     for m in MUSIC if m!='drawer')
        print(f'  {name} {excess:.1f} dB')
        test(excess>0,'masked by backing')
    pairs = sorted(((np.sum(a*b),i,j) for i,a in features.items() for j,b in features.items()
                   if i<j and i.rstrip('123')!=j.rstrip('123')),reverse=True)
    print('Closest spectral envelopes across events')
    for score,i,j in pairs[:6]: print('  %.3f %s / %s'%(score,i,j))
    if issues: raise SystemExit('\n'.join(issues))
    print('All checks passed on %d files.'%len(levels))

if __name__=='__main__':
    check(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
