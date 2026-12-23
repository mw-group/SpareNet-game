#!/opt/homebrew/bin/python3
"""Check the rendered files independently of the score. Run check.py [folder]."""
import json, re, subprocess, sys, wave
from pathlib import Path
import numpy as np

ROOT=Path(sys.argv[1] if len(sys.argv)>1 else 'out')
SR=44100
FF='/opt/homebrew/bin/ffmpeg'
music=dict(title=56,home=96,walk=48,last=72)
expected={**music, 'tap':.12,'move':.1,'nope':.25}
for event,count,duration in [('page',3,.35),('poke',3,.35),('purr',2,.8),('eat',3,.35),('catch',3,.25)]:
    expected.update({event+str(i+1):duration for i in range(count)})
expected.update(pling=1.4,granted=.9,keep=1.4,night=1.8,morning=1.2,grow=1.8,form=3.2,wind=2)
frequent='tap move page1 page2 page3 poke1 poke2 poke3 catch1 catch2 catch3'.split()
rare=['grow','form']
issues=[]
def require(ok,msg):
    if not ok: issues.append(msg)
def db(power): return 10*np.log10(np.maximum(1e-14,power))

def measure(path):
    log=subprocess.run([FF,'-nostats','-hide_banner','-i',str(path),'-af',
        'ebur128=peak=true:framelog=verbose','-f','null','-'],
        capture_output=True,text=True,check=True).stderr.split('Summary:')[-1]
    return [float(re.search(k+r':\s+([-0-9.]+)',log)[1]) for k in ('I','LRA','Peak')]

def active(x):
    f=np.fft.rfftfreq(len(x))
    z=np.exp(-2j*np.pi*f)
    h=np.polyval([1.16907908,-2.65097999,1.53084123],z)/np.polyval([.71259543,-1.66365511,1],z)
    h*=((1-z)**2)/(1-1.98916967*z+.98919904*z*z)
    y=np.fft.irfft(np.fft.rfft(x.T)*h,len(x))
    p=np.sum(y*y,axis=0)
    e=np.r_[0,p.cumsum()]
    n=int(.08*SR)
    return db(np.max(e[n:]-e[:-n])/n)-.691

def spectrum(mono):
    n=4096
    x=np.pad(mono,(0,n-len(mono)%n)).reshape(-1,n)
    spec=np.sum(abs(np.fft.rfft(x*np.hanning(n),axis=1))**2,axis=0)
    f=np.fft.rfftfreq(n,1/SR)
    power=spec.sum()
    return np.dot(f,spec)/power,db(spec[(f>=300)&(f<7000)].sum()/power),db(spec[f>3000].sum()/power)

def frequency(x):
    # Ignore the mechanical attack. Interpolate a zero-padded FFT in log magnitude.
    x=x[2205:SR]
    n=1<<19
    a=np.log(abs(np.fft.rfft(x*np.hanning(len(x)),n))+1e-14)
    k=a.argmax()
    return (k+.5*(a[k-1]-a[k+1])/(a[k-1]-2*a[k]+a[k+1]))*SR/n

meta=json.loads((ROOT/'music.json').read_text())
require(set(meta)==set(music),'Metadata keys')
levels={}
peaks={}
variants={}
print('name      sec    LUFS  dBTP   K80  mono    Hz  phone  >3k   onset / join')
for name,secs in expected.items():
    path=ROOT/(name+'.wav')
    with wave.open(str(path),'rb') as w:
        require((w.getframerate(),w.getnchannels(),w.getsampwidth())==(SR,2,2),name+' format')
        x=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768.
    require(len(x)==round(secs*SR),name+' duration')
    # A fourth difference highlights single-sample defects in these soft sounds.
    # This screen cannot rule out every perceptible click.
    require(np.max(abs(np.diff(x,n=4,axis=0)))/16<.009,name+' sudden transient')
    lu,lra,tp=measure(path)
    require(tp< -1.5,name+' true peak')
    peaks[name]=tp
    m=x.mean(axis=1)
    mono=db(np.mean(m*m)/np.mean(x*x))
    require(mono> -2,name+' mono cancellation')
    centroid,phone,hi=spectrum(m)
    if name in music:
        a=meta[name]
        require(a['bars']*a['beats_per_bar']*60/a['bpm']==a['seconds']==secs,name+' metadata')
        require(abs(lu+18)<=.5,name+' loudness')
        # Compare the first and second differences at the seam with the local waveform.
        edge=np.vstack((x[-2205:],x[:2205]))
        diff=np.diff(edge,axis=0)
        slope=np.max(abs(diff[2204]))/np.sqrt(np.mean(diff**2))
        bend=np.diff(diff,axis=0)
        curve=np.max(abs(bend[2203:2205]))/np.sqrt(np.mean(bend**2))
        require(slope<6 and curve<7,name+' seam')
        bars=m.reshape(a['bars'],-1)
        energy=db(np.mean(bars*bars,axis=1))
        note=f'join {slope:.1f}/{curve:.1f} rms   LRA {lra:.1f}   bar spread {np.ptp(energy):.1f}'
        short='    -'
    else:
        above=np.flatnonzero(np.max(abs(x),axis=1)>.00032)
        onset=above[0]*1000/SR
        require(onset<5,name+' onset')
        require(np.max(abs(x[[0,-1]]))<.0001,name+' boundary')
        if name[-1].isdigit():
            group=variants.setdefault(name[:-1],[])
            for other in group:
                require(abs(np.dot(m,other))/(np.linalg.norm(m)*np.linalg.norm(other))<.98,
                        name+' near-duplicate variant')
            group.append(m)
        levels[name]=active(x)
        short=f'{levels[name]:5.1f}'
        note=f'{onset:.2f} ms'
        if name=='pling':
            f=frequency(m)
            note+=f'   fundamental {f:.4f} Hz'
            require(abs(f-523.25)<.04,'C5 tuning')
    label='    -' if lu<=-69 else f'{lu:5.1f}'
    print(f'{name:8} {len(x)/SR:5.2f}   {label} {tp:5.1f} {short} {mono:5.1f} {centroid:5.0f}  {phone:5.1f} {hi:5.1f}   {note}')
def gap(values):
    return np.mean([values[n] for n in rare])-np.mean([values[n] for n in frequent])
print(f'Rare minus frequent: {gap(levels):.2f} dB (80 ms K-weighted), {gap(peaks):.2f} dB (true peak)')
require(6<gap(levels)<10,'event hierarchy')
require(levels['move']<levels['tap']<levels['nope'],'menu balance')
if issues:
    sys.exit('Check: '+', '.join(issues))
print(f'{len(expected)} files passed.')
