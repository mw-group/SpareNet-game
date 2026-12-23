#!/opt/homebrew/bin/python3
"""Bramblepost QA. Usage: python3 check.py [output folder] [--detail]."""
import json, sys, re, wave, subprocess, itertools
from pathlib import Path
import numpy as np

SR = 44100
FF = '/opt/homebrew/bin/ffmpeg'
root = Path(next((arg for arg in sys.argv[1:] if not arg.startswith('--')), 'out'))
music = dict(title=70, meadow=110, night=90, village=80, fight=80, ruin=90)
events = """
tap .12 1
step-grass .14 4
step-stone .12 4
jump .2 2
land .2 2
thump .4 1
grip .14 3
open .45 1
fold .25 1
air 4 1
splash .6 1
stroke .3 2
swing .18 3
great .32 2
hit .2 4
smash .4 2
bark .22 2
crack .6 1
fall .6 2
full .35 1
notice .35 2
wind .4 2
groan .8 1
slam .5 1
dodge .25 2
fine .8 1
hurt .3 2
down 1.4 1
horn 1 2
bell 2.6 3
gate 2.4 1
chest .9 1
find 1.6 1
letter 1.8 1
stamp .3 2
bird .5 2
catch .7 1
rest 1.4 1
healed 2.6 1
sharp .7 1
page .2 1
talk .09 3
"""
fx={}
families={}
for row in events.strip().splitlines():
    name,d,count=row.split()
    variants=[name+str(i+1) for i in range(int(count))] if int(count)>1 else [name]
    families[name]=variants
    fx.update(dict.fromkeys(variants,float(d)))

def read(name):
    path=root/(name+'.wav')
    with wave.open(str(path),'rb') as w:
        assert w.getparams()[:3]==(2,2,44100) and w.getcomptype()=='NONE',name
        x=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').reshape(-1,2)/np.float32(32768.)
        assert len(x)==w.getnframes()
    log=subprocess.run([FF,'-nostats','-hide_banner','-i',str(path),'-af',
                        'ebur128=peak=true:framelog=verbose','-f','null','-'],
                       stderr=subprocess.PIPE,check=True).stderr.decode()
    values=[float(re.findall(key+r':\s*([-+\d.]+) ',log)[-1]) for key in ('I','LRA','Peak')]
    return x,values

def db(power):
    return 10*np.log10(power+1e-20)

def stats(x):
    # Compare short events in sliding 100 ms windows. Approximate K weighting
    # with the ITU high shelf and high pass frequency responses.
    n=1<<(len(x)+2047).bit_length()
    f=np.fft.rfftfreq(n,1/SR)
    k=f**2/(f**2+38**2)*np.sqrt(1+1.51*f**4/(f**4+1682**4))
    y=np.fft.irfft(np.fft.rfft(x.T,n)*k,n)[:,:len(x)]
    e=np.cumsum(np.r_[0,(y*y).sum(axis=0)],dtype='d')
    w=min(len(x),SR//10)
    level=db(max(e[w:]-e[:-w])/w)-.691
    return level

edges=np.array([0,280,500,800,1250,2000,3150,5000,7600,22051])
def bands(mono):
    # Integrate the power in successive 40 ms frames (50% overlap).
    frames=np.lib.stride_tricks.sliding_window_view(mono,1764)[::882]
    spec=abs(np.fft.rfft(frames*np.hanning(1764).astype('f'),axis=1))**2
    return np.add.reduceat(spec,np.ceil(edges[:-1]/25).astype(int),axis=1)/(1764**2*.1875)

def combat(fight, clips):
    # Try simultaneous attacks at different phases of the dance. Use mono
    # to avoid relying on stereo position for separating warnings.
    mix=fight.copy()
    margins={}
    for trial in range(40):
        start=round((trial*1.95+.07*(trial%5))*SR)
        def add(clip,offset):
            pos=start+round(offset*SR)
            mix[pos:pos+len(clip)] += clip
        add(clips['swing'+str(1+trial%3)],.0)
        add(clips['hit'+str(1+trial%4)],.102)
        add(clips['dodge'+str(1+trial%2)],.384)
        add(clips['great'+str(2-trial%2)],.693)
        add(clips['smash'+str(1+trial%2)],.909)
        name=['wind1','wind2','groan','hurt1','hurt2'][trial%5]
        warn=clips[name]
        pos=start+round(.046*SR)
        bg=bands(mix[pos:pos+len(warn)])[:,1:-1]
        cue=bands(warn)[:,1:-1]
        # Only count bands that carry at least 5% of the strongest cue band.
        # Floor the background so a near-silent bin cannot win.
        margin=db(cue)-db(np.maximum(bg,np.max(bg)*.0001))
        margin[cue<np.max(cue)*.05]=-120
        margins.setdefault(name,[]).append(np.max(np.minimum(margin[1:],margin[:-1])))
        add(warn,.046)
    print('Overlapping effects, mono sample peak %.2f dBFS'%db(np.max(abs(mix))**2))
    print('Median best 60 ms warning margin (dB)',', '.join(
          '%s %+.1f'%(name,np.median(group)) for name,group in margins.items()))

def main():
    manifest=json.loads((root/'music.json').read_text())
    assert manifest.keys()==music.keys()
    names={p.stem for p in root.glob('*.wav')}
    assert names==set(music)|set(fx),names^(set(music)|set(fx))
    peaks,folds,levels,phone,clips,excess,errors={},{},{},{},{},{},[]
    print('Music       s       LUFS   LRA    dBTP  fold dB  phone dB  join/rms')
    for name in list(music)+list(fx):
        x,(loud,lra,peak)=read(name)
        d=len(x)/SR
        if name in music:
            m=manifest[name]
            beats=m['beats_per_bar']*m['bars']
            assert all(isinstance(m[key],int) and m[key]>0 for key in ('beats_per_bar','bars'))
            assert abs(d-music[name])<2 and d==m['seconds'] and abs(beats*60*SR/m['tempo']-len(x))<1e-5
            if abs(loud+18)>.6: errors.append((name,'LUFS',loud))
        else:
            assert len(x)==round(fx[name]*SR),name
            levels[name]=stats(x)
            clips[name]=x.mean(axis=1)
        if peak>=-1.5: errors.append((name,'true peak',peak))
        peaks[name]=peak
        y=x.mean(axis=1)
        folds[name]=db(np.mean(y*y)/np.mean(x*x))
        b=bands(y)
        phone[name]=db(b[:,1:-1].sum()/b.sum())
        if name=='fight':
            fight=y.copy()
            mask=np.percentile(db(b[:,1:-1]),75,axis=0)
        if name in music or name=='air':
            around=np.concatenate((x[-4410:],x[:4410]))
            delta=np.diff(around,axis=0)
            ratio=np.max(abs(delta[4409])/np.sqrt(np.mean(delta**2,axis=0)))
            if ratio>6: errors.append((name,'seam',ratio))
            print(f'{name:10} {d:7.3f} {loud:6.1f} {lra:6.1f} {peak:6.1f} {folds[name]:7.2f} {phone[name]:9.2f} {ratio:8.2f}',flush=True)
        else:
            onset=np.flatnonzero(abs(y)>.00032)
            if not len(onset) or onset[0]>SR*.005 or abs(x[[0,-1]]).max()>.0001:
                errors.append((name,'onset or edge'))
            if '--detail' in sys.argv:
                print(f'{name:13} 100ms {levels[name]:5.1f}  TP {peak:5.1f}  fold {folds[name]:5.2f}  phone {phone[name]:5.2f}  first {onset[0]/44.1:4.2f} ms')
            if name.startswith(('wind','groan','hurt','notice','bark','swing','hit','full','dodge')):
                diff=db(b[:,1:-1])-mask
                # Strongest midrange band above the busy part of the score,
                # sustained for at least three overlapping frames.
                excess[name]=np.max(np.minimum.reduce([diff[:-2],diff[1:-1],diff[2:]]))
    frequent=['tap','step-grass','step-stone','grip','jump','swing','dodge','hit','page','talk']
    rare=['smash','crack','down','gate','letter','healed','bell','find']
    def mean_level(group):
        return np.mean([levels[v] for k in group for v in families[k]])
    lo,hi=map(mean_level,[frequent,rare])
    print('Frequent %.2f, rare %.2f, difference %.2f dB (100 ms K-weighted)'%(lo,hi,hi-lo))
    if not 6.5<=hi-lo<=9.5: errors.append('level hierarchy')
    correlations={}
    for k,vs in families.items():
        for a,b in itertools.combinations(vs,2):
            corr=abs(np.corrcoef(clips[a],clips[b])[0,1])
            correlations[a+'/'+b]=corr
            if corr>.96: errors.append((a,b,'near duplicates'))
    print('Highest variant correlations',[(n,round(float(correlations[n]),2)) for n in sorted(correlations,key=correlations.get,reverse=True)[:4]])
    print('Fight band margin (dB)',' '.join('%s %+.1f'%(k,v) for k,v in excess.items()))
    for what,table in [('Peak',peaks),('Fold loss',folds),('Phone loss',phone)]:
        print(what,', '.join('%s %.2f dB'%(n,table[n]) for n in sorted(table,key=table.get,reverse=what=='Peak')[:5]))
    combat(fight,clips)
    print(len(music),'scores,',len(fx),'effects.',errors or 'All checks passed.')
    if errors: raise SystemExit(1)

if __name__=='__main__':
    main()
