#!/opt/homebrew/bin/python3
"""Independent file, meter, splice, dynamics and cue checks. Optional folder."""
from pathlib import Path
import json
import re
import subprocess
import sys
import wave
import numpy as np

ROOT=Path(sys.argv[1] if len(sys.argv)>1 else 'out')
FF='/opt/homebrew/bin/ffmpeg'
SR=44100
MUSIC=dict(home=70,play=120,last=60,win=14,lose=12)
GROUPS={
  .1:'tap', .08:'move', .2:'nope ready miss3', .5:'pick join heave2 fly3 up2 roll2',
  .3:'count3 wall3', .8:'go big tumble3 laugh4', .15:'step6', .4:'dig3 ouch4',
  .18:'pat4', .25:'throw4', .6:'warn point point-them', .35:'hit5', .9:'boom2',
  2:'dizzy slide ice', 1.2:'branch cheer3', 1:'sulk3 minute',1.4:'over',
  12:'wind',8:'fire-camp'}
DUR=dict(MUSIC)
for d,groups in GROUPS.items():
    for g in groups.split():
        if g[-1].isdigit():
            for j in range(1,int(g[-1])+1):
                DUR[g[:-1]+str(j)]=d
        else:
            DUR[g]=d
LOOPS='home play last dizzy slide ice wind fire-camp'.split()
errors=[]
def check(test,msg):
    if not test:
        errors.append(msg)


def db(power):
    return 10*np.log10(np.maximum(power,1e-14))


def meter(path):
    # Send silence after even the shortest event so the oversampler drains.
    log=subprocess.run([FF,'-nostats','-hide_banner','-i',str(path),'-af',
        'apad=pad_dur=0.1,ebur128=peak=true:framelog=verbose','-f','null','-'],
        check=True,stderr=subprocess.PIPE).stderr.decode()
    return [float(re.findall(k+r':\s+([-\d.]+)',log)[-1]) for k in ('I','Peak','LRA')]


def stats(x):
    # 40 ms Hann windows on a 10 ms grid. Integrate both channels with
    # the 44.1 kHz BS.1770 shelf and high-pass transfer functions.
    n,hop=1764,441
    f=np.fft.rfftfreq(n,1/SR)
    z=np.exp(-2j*np.pi*f/SR)
    shelf=(1.53084123-2.650979995*z+1.16907908*z*z)/(1-1.66365511*z+.71259543*z*z)
    hp=(1-2*z+z*z)/(1-1.98916967*z+.989199035*z*z)
    w=np.abs(hp*shelf)**2
    phone=w/(1+(315/(f+.01))**6)/(1+(f/7500)**6)
    window=np.hanning(n)
    scale=2/(np.sum(window**2)*n)
    frames=np.lib.stride_tricks.sliding_window_view(np.pad(x,((n//2,n//2),(0,0))),n,axis=0)[::hop]
    levels=[]
    for j in range(0,len(frames),256):
        a=np.fft.rfft(frames[j:j+256]*window,axis=-1)
        power=np.sum(np.abs(a)**2,axis=1)*scale
        mono=np.abs(a.mean(axis=1))**2*2*scale
        bands=np.add.reduceat(mono*phone,[0,16,23,32,45,64,90,128,181,256],axis=1)
        levels.append(np.column_stack(((power*w).sum(1),(mono*w).sum(1),
                                        bands.sum(1),bands)))
    a=np.concatenate(levels)
    def loud(y):
        l=min(12,len(y))
        return db(np.max(np.convolve(y,np.ones(l)/l,'valid')))-.691
    k,mono,small=a[:,:3].T
    signature=np.zeros((60,10))
    length=min(len(a),60)
    signature[:length]=np.sqrt(a[:length,3:])
    return (loud(k),db(mono.sum()/k.sum()),loud(small),
            signature/np.linalg.norm(signature),k,a[:,3:])


def contour(x):
    # Strongest partial in consecutive 40 ms frames between 200 and 2225 Hz.
    y=x.mean(axis=1)
    n=SR//25
    frames=y[:len(y)//n*n].reshape(-1,n)
    p=abs(np.fft.rfft(frames*np.hanning(n),axis=1))
    return (8+np.argmax(p[:,8:90],axis=1))*25


def contrast(background,cue):
    # Compare the three strongest bands in a cue's loudest 80 ms with
    # the same bands at every possible 10 ms offset in the two game loops.
    def integrate(a):
        return np.lib.stride_tricks.sliding_window_view(a,8,axis=0).sum(axis=-1)
    event=integrate(cue)
    moment=event[event.sum(axis=1).argmax()]
    indices=np.argsort(moment)[-3:]
    margins=db(moment[indices])-db(integrate(background)[:,indices])
    return np.percentile(margins.max(axis=1),10)


def splice(x):
    # Compare the change across the wrap with the track's own 99.9th
    # percentile slope. A splice can cross zero or any other amplitude.
    delta=np.abs(x[-1]-x[0])
    slope=np.abs(np.diff(x,axis=0))
    return np.max(delta/np.quantile(slope,.999,axis=0))


def read(path):
    with wave.open(str(path),'rb') as w:
        check((w.getframerate(),w.getnchannels(),w.getsampwidth())==(SR,2,2),path.name+' format')
        return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).astype(float)/32768


def audit():
    meta=json.loads((ROOT/'music.json').read_text())
    check(set(meta)==set(MUSIC),'music.json keys')
    found={p.stem for p in ROOT.glob('*.wav')}
    check(set(DUR)==found,'inventory '+str(set(DUR)^found))
    peaks={}
    levels={}
    speakers={}
    features={}
    bands={}
    pitches={}
    print('File          sec   LUFS   dBTP  K120  monoΔ phone  onset/ms or wrap ratio')
    for name,d in DUR.items():
        if name not in found:
            continue
        path=ROOT/(name+'.wav')
        x=read(path)
        length=len(x)/SR
        check(abs(length/d-1)<.06,name+' duration')
        if name in MUSIC:
            entry=meta[name]
            bars,bpb=entry['bars'],entry['beats_per_bar']
            check(bars==int(bars) and bars>0 and bpb==int(bpb) and bpb>0,name+' bars')
            check(abs(length-entry['seconds'])<1.e-9 and
                  abs(length-bars*bpb*60/entry['bpm'])<1.e-9,name+' metadata')
        integ,peak,lra=meter(path)
        check(peak < -1.5,name+' peak')
        peaks[name]=peak
        k,mono,phone,feat,energy,bands[name]=stats(x)
        if name not in MUSIC:
            pitches[name]=contour(x)
        levels[name]=k
        speakers[name]=phone
        features[name]=feat
        check(mono>-3.0,name+' mono loss')
        check(np.max(abs(x))>.001,name+' empty')
        if name in LOOPS:
            seam=splice(x)
            check(seam<1.3,name+' splice')
            edge=f'wrap {seam:4.2f}'
        else:
            first=np.flatnonzero(np.max(abs(x),axis=1)>.003*np.max(abs(x)))[0]*1000/SR
            check(first<12,name+' late attack')
            check(np.max(abs(x[[0,-1]]))<=2/32768,name+' abrupt end')
            edge=f'{first:5.2f} ms'
        reading=f'{integ:6.1f}' if name in MUSIC or name in LOOPS else '     -'
        print(f'{name:11} {length:6.2f} {reading} {peak:6.1f} {k:5.1f} {mono:6.2f} {phone:5.1f}  {edge}')
        if name in MUSIC:
            check(abs(integ+18)<.55,name+' loudness')
            if name in LOOPS:
                sections=np.array_split(energy,meta[name]['bars']//8)
                means=[round(float(db(np.mean(v))-.691),1) for v in sections]
                print(f'  LRA {lra:.1f} LU, eight-bar means {means}')
                if name=='play':
                    check(max(means)-min(means)>3,'play dynamics')
    if len(peaks)<len(DUR):
        return
    winner=max(peaks,key=peaks.get)
    print(f'{len(peaks)} waves. Highest true peak {winner} {peaks[winner]:.1f} dBTP')
    def family(name):
        return name.rstrip('123456')
    def group(names):
        return np.mean([v for n,v in levels.items() if family(n) in names.split()])
    freq=group('move tap step dig pat ready throw fly hit ouch wall miss roll point point-them')
    rare=group('count go warn boom branch minute over')
    print(f'Frequent {freq:.1f}, large moments {rare:.1f}, difference {rare-freq:.1f} dB (strongest 120 ms)')
    check(6.5<rare-freq<9.5,'event balance')
    check(levels['count1']<levels['count2']<levels['count3'],'count dynamics')
    check(pitches['count1'][2]<pitches['count2'][2]<pitches['count3'][2],'count pitch')
    for n,p in pitches.items():
        if family(n)=='hit':
            check(p[4]>p[1]+100,n+' missing rising plop')
        elif family(n)=='ouch':
            check(p[6]<p[1]-100,n+' missing downward response')
    background=np.vstack([bands['play'],bands['last']])
    for key in ('hit','ouch','ready','warn','boom'):
        worst=min(contrast(background,b) for n,b in bands.items() if family(n)==key)
        print(f'{key} phone band margin at 90% of gameplay offsets, weakest take {worst:+.1f} dB')
    # Time/frequency similarity is a diagnostic, not a listening test.
    pairs=sorted([(float((features[a]*features[b]).sum()),a,b) for a in features
                  for b in features if a<b and family(a)!=family(b)
                  and a not in MUSIC and b not in MUSIC],reverse=True)
    print('Closest different cues on a mono phone approximation')
    print(', '.join(f'{a}/{b} {v:.2f}' for v,a,b in pairs[:7]))
    for key in ('ready','warn','hit','ouch','nope'):
        similarity,a,b=next(p for p in pairs if key in [family(n) for n in p[1:]])
        low=min(v for n,v in speakers.items() if family(n)==key)
        print(f'{key} weakest phone {low:.1f}, closest pair {a}/{b} {similarity:.2f}')
    for key in ('step','dig','pat','throw','hit','ouch','laugh','cheer','sulk'):
        takes=[n for n in features if family(n)==key]
        sim=[(features[a]*features[b]).sum() for a in takes for b in takes if a<b]
        print(f'{key} takes similarity {min(sim):.2f} to {max(sim):.2f}')
        check(max(sim)<.9999,key+' duplicate variations')


if __name__=='__main__':
    audit()
    if errors:
        sys.exit('CHECK: '+', '.join(errors))
    print('All automated checks passed.')
