"""Independent delivery, transition, dynamics and spectral checks for Market Kickabout."""
from pathlib import Path
import wave
import subprocess
import json
import sys
import re
import numpy as np

root = Path(sys.argv[1] if len(sys.argv)>1 else 'out')
rate = 44100
expected = {'title':60,'match':96,'last':40,'market':12,'crowd':8,
            'tap':.12,'net':.35,'ready':.3,'whistle':.55,'conceded':1.8,
            'late':.25,'golden':1.2,'end':1.4,'victory':3.5,'defeat':2.4,
            'draw':1.8,'join':.7,'count':.3}
variants = {'pass':(3,.16),'lob':(2,.22),'shot-soft':(2,.2),'shot-hard':(3,.32),
            'dribble':(4,.08),'bounce':(3,.14),'board-soft':(3,.16),'board-hard':(3,.32),
            'post':(2,.7),'take':(2,.12),'win':(2,.22),'slide':(2,.55),'fall':(2,.4),
            'catch':(2,.25),'parry':(2,.28),'step':(4,.07),'goal':(2,3.2)}
for key,(count,seconds) in variants.items():
    for i in range(1,count+1):
        expected[key+str(i)]=seconds
music = json.loads((root/'music.json').read_text())
loops = set(music)|{'market','crowd'}
failures = []
def require(ok,issue):
    if not ok:
        failures.append(issue)
def db(power):
    return 10*np.log10(np.maximum(1e-15,power))
def scan(path):
    log = subprocess.run(['/opt/homebrew/bin/ffmpeg','-nostats','-hide_banner','-i',str(path),
                          '-af','ebur128=peak=true:framelog=verbose','-f','null','-'],
                         check=True,stderr=subprocess.PIPE).stderr.decode()
    return [float(re.findall(r'\b'+k+r':\s+(-?[.\d]+)',log)[-1]) for k in ['I','Peak','LRA']]
def fast(x):
    # Maximum 60 ms RMS, also meaningful below the 400 ms LUFS gate.
    n=round(.06*rate)
    energy=np.cumsum(np.r_[0,x**2])
    window=(energy[n:]-energy[:-n])/n
    return db(window.max()),window.argmax()/rate
def spectrum(x):
    n=4096
    if len(x)<n:
        x=np.pad(x,(0,n-len(x)))
    # Reflect at the attack so onset energy gets full weight.
    blocks=np.lib.stride_tricks.sliding_window_view(np.pad(x,n//2,mode='reflect'),n)[::n//2]
    psd=(np.abs(np.fft.rfft(blocks*np.hanning(n)))**2).sum(axis=0)
    f=np.fft.rfftfreq(n,1/rate)
    psd/=psd.sum()
    return [100*psd[(f>=lo)&(f<hi)].sum() for lo,hi in zip([0,200,650,2200,6500],[200,650,2200,6500,22100])]
def phone(x):
    # A repeatable proxy for a small mono transducer, no device measurements.
    f=np.fft.rfftfreq(len(x),1/rate)
    gain=((1+(330/(f+1))**6)*(1+(f/6400)**8))**-.5
    return np.fft.irfft(np.fft.rfft(x)*gain,len(x))
def transitions(name,x):
    slope=np.abs(np.diff(x,axis=0))
    boundary=np.abs(x[0]-x[-1])
    ratio=(boundary/np.percentile(slope,99.99,axis=0)).max()
    def energy(a):
        return db(np.mean(a*a))
    n=int(.02*rate)
    seam=energy(np.vstack([x[-n:],x[:n]]))
    quiet=np.percentile(db((x.reshape(-1,2*n)**2).mean(axis=1)),1)
    print(f'   join step / 99.99% step {ratio:.3f}   seam {seam:.1f} dB   quietest 1% {quiet:.1f} dB')
    require(ratio<1.2 and seam>quiet-6,name+' check loop boundary')

require(set(music)=={'title','match','last'},'music.json keys')
require(set(expected)=={p.stem for p in root.glob('*.wav')},'WAV inventory')
print('File          LUFS dBTP  RMS  fast phone mono   onset ms   spectral energy % <200/650/2200/6500/above')
stats={}
signatures={}
for name,dur in expected.items():
    path=root/(name+'.wav')
    with wave.open(str(path),'rb') as w:
        require((w.getframerate(),w.getnchannels(),w.getsampwidth(),w.getcomptype())==
                (rate,2,2,'NONE'),name+' PCM format')
        n=w.getnframes()
        require(n==round(dur*rate),name+' duration')
        y=np.frombuffer(w.readframes(n),dtype='<i2').reshape(-1,2)/32768.
    lu,tp,lra=scan(path)
    require(tp< -1.5,name+' true peak')
    if name in music:
        m=music[name]
        require(abs(lu+18)<=.6,name+' loudness')
        require(m['bars']%1==0 and m['bars']*m['beats_per_bar']*60/m['bpm']==m['seconds']==n/rate,name+' bar arithmetic')
    x=y.mean(axis=1)
    peak=np.max(abs(x))
    onset=np.argmax(abs(x)>.012*peak)*1000/rate
    total=db(np.mean(y*y))
    fold=db(np.mean(x*x))-total
    require(fold> -3.1,name+' mono cancellation')
    require(np.max(abs(y.mean(axis=0)))<.003,name+' DC offset')
    require(np.mean((y[:,0]-y[:,1])**2)>1e-8,name+' stereo width')
    if name not in loops:
        require(onset<=3,name+' slow start')
        require(np.max(abs(y[[0,-1]]))<.0001,name+' endpoints')
    high,pos=fast(x)
    ph,phpos=fast(phone(x))
    if dur<=.7:
        # Compare timbre and articulation separately from mix gain. A matrix
        # of 10 ms slices by seven bands above 300 Hz, summed to mono.
        blocks=np.pad(x,(0,rate-len(x)))[:22050].reshape(50,441)
        ps=abs(np.fft.rfft(blocks))**2
        edges=[3,5,8,12,19,31,50,70]
        v=np.sqrt(np.stack([ps[:,i:j].sum(axis=1) for i,j in zip(edges,edges[1:])],1))
        signatures.setdefault(re.sub(r'\d+$','',name),[]).append(v/np.linalg.norm(v))
    bands=spectrum(x)
    stats[name]=(lu,tp,total,high,ph,fold,phpos)
    loud=f'{lu:5.1f}' if lu>-70 else '    -'
    print(f'{name:12} {loud} {tp:5.1f} {total:5.1f} {high:5.1f} {ph:5.1f} {fold:4.1f}   {onset:5.2f}      '+
          ' '.join(f'{b:5.1f}' for b in bands))
    if name in loops:
        transitions(name,y)
        if name in music:
            print(f'   {m["bars"]} bars @ {m["bpm"]} bpm, {dur}s, LRA {lra:.1f} LU')
print('Variant checks')
for family,(size,duration) in variants.items():
    names=[family+str(i+1) for i in range(size)]
    values=np.array([stats[n] for n in names])
    spread=np.ptp(values[:,3])
    require(spread<3.5,family+' inconsistent level')
    signals=[]
    for label in names:
        with wave.open(str(root/(label+'.wav')),'rb') as w:
            signals.append(np.frombuffer(w.readframes(w.getnframes()),dtype='<i2')[::2])
    corr=np.max(np.abs(np.corrcoef(signals)-np.eye(size)))
    require(corr<.96,family+' near duplicate')
    print(f'{family:12} max correlation {corr:.2f}, level spread {spread:.1f} dB')
def average(groups,index):
    return np.mean([s[index] for n,s in stats.items() if re.sub(r'\d+$','',n) in groups])
common=['tap','pass','dribble','bounce','board-soft','take','step']
rare=['shot-hard','goal','victory','parry','post']
for k,label in [(1,'true peak'),(3,'fast RMS'),(4,'phone fast RMS')]:
    diff=average(rare,k)-average(common,k)
    print(f'Rare minus frequent, {label}: {diff:.1f} dB')
    if k==3:
        require(6<=diff<=11,'frequent vs rare level')
require(average(['shot-hard'],4)>average(['shot-soft'],4)+3,'phone shot contrast')
require(average(['dribble'],4)>average(['step'],4)+2,'phone dribble vs step')
print('Phone-range envelope similarity, 1 = identical shape (diagnostic only)')
for a,b in [('board-soft','bounce'),('pass','lob'),('shot-hard','parry'),
            ('take','catch'),('board-hard','shot-hard'),('shot-soft','bounce')]:
    x,y=[np.mean(signatures[k],axis=0) for k in (a,b)]
    print(f'{a} / {b}  {np.sum(x*y)/np.linalg.norm(x)/np.linalg.norm(y):.3f}')
print(f'{len(stats)} files, maximum {max(a[1] for a in stats.values()):.1f} dBTP')
if failures:
    sys.exit('Review: '+', '.join(failures))
print('All automated checks passed.')
