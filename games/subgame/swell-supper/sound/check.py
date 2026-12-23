"""Run after make.py. Optional argument is the directory of game audio."""
import json
import re
import subprocess
import sys
import wave
from itertools import combinations
from pathlib import Path
import numpy as np

sys.dont_write_bytecode=True
from make import loud

folder=Path(sys.argv[1] if len(sys.argv)>1 else 'out')
sr=44100
groups={'take':(3,.14),'put':(3,.16),'chop':(4,.12),'plate':(2,.2),
        'onto':(2,.25),'scrub':(3,.2),'lean':(2,2.6),'slip':(3,.35),
        'roll':(2,.6),'serve':(2,.9),'star':(3,.6)}
dur=dict(tap=.12,cut=.35,clean=.4,dunk=.35,boil=.5,fry=.7,pot=4,pan=4,
         done=.6,smoke=.8,burnt=.7,bin=.35,order=.7,missed=.8,back=.4,
         fall=.7,catch=.6,no=.15,count=.3,start=.9,star=.6,win=3,end=2)
for family,(n,d) in groups.items():
    dur.update({family+str(j+1):d for j in range(n)})
score=json.loads((folder/'music.json').read_text())
assert set(score)=={'lobby','cook','late'}
for name,target in zip(('lobby','cook','late'),(60,90,60)):
    row=score[name]
    assert int(row['bars'])==row['bars'] and row['bars']>0
    sec=row['bars']*row['beats_per_bar']*60/row['bpm']
    assert abs(sec-target)<=3 and abs(row['seconds']-sec)<1e-9
    dur[name]=sec
files={p.stem for p in folder.glob('*.wav')}
assert files==set(dur),files.symmetric_difference(dur)
loops=set(score)|{'pot','pan'}
levels,peaks,mono,profiles={},{},{},{}
issues=[]


def meter(path):
    # FFmpeg's 4x oversampling also measures cues shorter than a loudness block.
    info=subprocess.run(['/opt/homebrew/bin/ffmpeg','-hide_banner','-nostats',
        '-i',str(path),'-af','ebur128=peak=true:framelog=verbose','-f','null','-'],
        stderr=subprocess.PIPE,check=True,text=True).stderr
    return tuple(float(re.search(key+r':\s*([-\d.]+)',info)[1])
                 for key in ('I','Peak','LRA'))


def db(x):
    return 10*np.log10(np.maximum(x,1e-16))


def spectrum(y):
    # Analyze in ~46 ms frames. No extra gain is given to one-shot peaks.
    size=2048
    frames=np.lib.stride_tricks.sliding_window_view(y,size)[::size//2]
    return np.abs(np.fft.rfft(frames*np.hanning(size),axis=1))**2


freq=np.fft.rfftfreq(2048,1/sr)
phone=(1/(1+(320/np.maximum(freq,1))**4))/(1+(freq/6500)**6)
edges=300*2**(np.arange(16)/3)
def bands(y):
    s=spectrum(y)*phone
    return np.stack([s[:,(freq>=a)&(freq<b)].sum(1) for a,b in zip(edges,edges[1:])],axis=1)


def check(name,test,why):
    if not test:
        issues.append(name+' '+why)


print('name       full K   dBTP   mono loss  phone loss   centroid   start ms   tail ms')
for name,d in sorted(dur.items()):
    path=folder/(name+'.wav')
    with wave.open(str(path),'rb') as w:
        assert (w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getnframes())==(
            2,2,sr,round(sr*d)),name
        x=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float32).reshape(-1,2)/32768
    lu,tp,lra=meter(path)
    peaks[name]=tp
    levels[name]=k=loud(x)
    y=mono[name]=x.mean(1)
    s=spectrum(y).mean(0)
    loss=-db(np.mean(y*y)/np.mean(x*x))
    phone_loss=-db(np.sum(s*phone)/s.sum())
    center=np.sum(freq*s)/s.sum()
    active=np.flatnonzero(np.max(abs(x),axis=1)>np.max(abs(x))*.01)
    attack=active[0]*1000/sr
    tail=(len(x)-active[-1])*1000/sr
    print(f'{name:10} {k:6.1f} {tp:7.1f} {loss:9.2f} {phone_loss:11.2f} {center:10.0f} {attack:9.2f} {tail:10.1f}')
    check(name,tp < -1.5,'true peak')
    check(name,loss<2,'mono loss')
    check(name,attack<5,'delayed onset')
    check(name,np.max(abs(x.mean(0)))<.002,'DC')
    if name not in loops:
        check(name,np.max(abs(x[[0,-1]]))<.0001,'boundary')
    else:
        step=np.max(abs(x[0]-x[-1]))
        steps=np.max(abs(np.diff(x,axis=0)),axis=1)
        q99=np.percentile(steps,99.9)
        jump=db((step/q99)**2)
        check(name,step<=q99*1.25,'seam outlier')
        count=score[name]['bars'] if name in score else 40
        envelope=db(np.array([np.mean(a*a) for a in np.array_split(y,count)]))
        print('  seam vs 99.9th percentile step %+.1f dB, %.1f LUFS, %.1f LU range, block RMS spread %.1f dB'%
              (jump,lu,lra,np.ptp(envelope)))
        if name in score:
            check(name,abs(lu+18)<=.5,'music loudness')
            print('  bar RMS',np.round(envelope,1))
            print('  band levels <180,180-350,350-1k,1-3k,3-7k,7k+',
                  np.round(db(np.histogram(freq,[0,180,350,1000,3000,7000,23000],weights=s)[0]/s.sum()),1))
        else:
            check(name,np.ptp(envelope)<4,'prominent repeating grain')
    if name not in score:
        # A rough fingerprint of the shape and colour of a cue on a phone.
        a=bands(y)**.5
        p=np.stack([v.mean(0) for v in np.array_split(a,4)]).ravel()
        profiles[name]=p/np.linalg.norm(p)

for name,(n,_) in groups.items():
    variants=[name+str(j+1) for j in range(n)]
    match=max(np.corrcoef(mono[a],mono[b])[0,1] for a,b in combinations(variants,2))
    print(name,'closest waveform correlation %.3f'%match)
    check(name,match<.995,'duplicate')
print('Similar cue pairs by phone spectrum and relative timing')
pairs=sorted(((profiles[a]@profiles[b],a,b) for a,b in combinations(profiles,2)
              if a.rstrip('1234')!=b.rstrip('1234')),reverse=True)
print(' '.join(f'{a}/{b} {v:.3f}' for v,a,b in pairs[:8]))
freqs=[freq[np.argmax(spectrum(mono['star'+str(i)]).sum(0))] for i in (1,2,3)]
check('stars',np.min(np.diff(freqs))>0,'pitch order')
print('Star peaks',np.round(freqs))
common=[k for k in levels if k.startswith(('take','put','chop','scrub'))]
rare=['serve1','serve2','star1','win','start']
diff=np.mean([levels[k] for k in rare])-np.mean([levels[k] for k in common])
print('Reward vs routine difference %.2f dB (ungated K-weighted mean)'%diff)
check('contrast',7<diff<10,'levels')
print('Highest true peak',max(peaks,key=peaks.get),max(peaks.values()))

# Stress-test cue masking. Compare the strongest few bands of each cue to
# those SAME bands in ten different mono passages with two busy workstations.
for scene in ('cook','late'):
    bed=mono[scene].copy()
    for name,step in [('pot',4),('pan',4),('chop',.33),('scrub',.36),('take',1.4),('put',1.67),('lean',15)]:
        for i,t in enumerate(np.arange(.1,len(bed)/sr,step)):
            v=mono[name+str(i%groups[name][0]+1) if name in groups else name]
            j=int(t*sr)
            bed[j:j+len(v)]+=v[:len(bed)-j]
    for name in ['done','smoke','burnt','lean1','fall','missed','order','serve1','cut','clean','slip1']:
        cue=bands(mono[name])
        margin=[]
        for start in np.arange(0,40,4):
            back=bands(bed[start*sr:start*sr+len(mono[name])])
            masked=cue>cue.max()*.05
            margin.append(np.percentile((db(cue)-db(back))[masked],65))
        print('%s %-7s band advantage median %+.1f, worst %+.1f dB'%(scene,name,np.median(margin),min(margin)))
if issues:
    raise SystemExit(str(issues))
print(len(dur),'files passed')
