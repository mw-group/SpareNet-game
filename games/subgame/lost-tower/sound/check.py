#!/opt/homebrew/bin/python3
"""Independent QC of rendered files. Usage: python3 check.py [folder]."""
import json
import re
import subprocess
import sys
import wave
from pathlib import Path
import numpy as np

SR=44100
fx=dict(tap=.12,page=.3,nope=.25,locked=.3,key=.35,gem=.5,drink=.45,
        treasure=1.4,door=.6,crumble=.8,stairs=.6,fly=.8,letter=.6,buy=.4,
        undo=.35,victory=3)
for group,count,d in [('step',4,.08),('strike',4,.2),('finish',2,.35),
                      ('ouch',3,.2),('block',2,.2),('home',2,.7)]:
    fx.update({group+str(i+1):d for i in range(count)})
music={'title':50,'cellar':96}


def ffmeter(path):
    # The 400 ms integration window needs zero padding for one-shot sounds.
    proc=subprocess.run(['/opt/homebrew/bin/ffmpeg','-nostats','-hide_banner',
        '-i',str(path),'-af','apad=whole_len=17640,ebur128=peak=true:framelog=verbose',
        '-f','null','-'],check=True,capture_output=True,text=True)
    i=float(re.findall(r'I:\s+([-\d.]+) LUFS',proc.stderr)[-1])
    tp=float(re.findall(r'Peak:\s+([-\d.]+) dBFS',proc.stderr)[-1])
    return i,tp


def db(power):
    return 10*np.log10(np.maximum(1e-15,power))


def k100(x):
    # Independent approximation to K weighting by a frequency response table.
    f=np.fft.rfftfreq(len(x),1/SR)
    gain=np.interp(f,[0,20,40,60,100,200,500,1000,1500,2000,3000,6000],
                   [-90,-13,-5.6,-3,-1,-.25,0,.7,1.9,3,3.8,4])
    y=np.fft.irfft(np.fft.rfft(x,axis=0)*10**(gain[:,None]/20),len(x),axis=0)
    p=np.sum(y**2,axis=1)
    cs=np.r_[0,np.cumsum(p)]
    n=min(len(p),4410)
    return db((cs[n:]-cs[:-n]).max()/n)-.691


def spectrum(m):
    f=np.fft.rfftfreq(len(m),1/SR)
    p=abs(np.fft.rfft(m))**2
    p/=p.sum()
    phone=np.sum(p[(f>=350)&(f<6800)])
    edges=np.geomspace(90,11000,34)
    profile=np.add.reduceat(p,np.searchsorted(f,edges))[:-1]
    return np.sum(p*f),db(phone),db(p[f>4000].sum()),np.sqrt(profile)


def phone_bands(m):
    # Non-overlapping 40 ms frames, 1/3 octave bands on a small mono speaker.
    x=np.pad(m,(0,(-len(m))%1764)).reshape(-1,1764)
    power=2*abs(np.fft.rfft(x,axis=1)/1764)**2
    edges=np.rint(14*2**(np.arange(14)/3)).astype(int)
    return db(np.add.reduceat(power,edges,axis=1)[:,:-1])


def mix_test(folder):
    """Exercise the busiest walking and combat patterns at unity game gain."""
    def read(name):
        with wave.open(str(folder/(name+'.wav')),'rb') as w:
            return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768
    bed=read('cellar')
    clips={name:read(name) for name in fx}
    layer=np.zeros_like(bed)
    def place(at,group,index):
        src=clips[group+str(index+1)]
        start=round(at*SR)
        layer[start:start+len(src)] += src
    for mode in ('walking','combat'):
        layer.fill(0)
        if mode=='walking':
            for i in range(96*8):
                place(i/8,'step',i%4)
        else:
            for i in range(96):
                if i%10==9:
                    place(i,'finish',(i//10)%2)
                    place(i+.32,'home',(i//10)%2)
                else:
                    place(i,'strike',i%4)
                    if i%4==1:
                        place(i+.24,'block',(i//4)%2)
                    else:
                        place(i+.24,'ouch',i%3)
        relative=db(layer.var()/bed.var())
        peak=np.max(abs(layer+bed))
        print(f'  {mode} RMS relative to cellar {relative:.1f} dB, combined sample peak {db(peak**2):.1f} dBFS')
        assert peak<1


def inspect(folder):
    data=json.loads((folder/'music.json').read_text())
    assert set(data)==set(music)
    failures=[]
    backing=[]
    signatures={}
    levels={}
    print('name        sec     I    dBTP  K100   mono phone   >4k   Hz  start/ms')
    for name in [*music,*sorted(fx)]:
        path=folder/(name+'.wav')
        with wave.open(str(path),'rb') as w:
            assert (w.getnchannels(),w.getframerate(),w.getsampwidth())==(2,SR,2)
            n=w.getnframes()
            x=np.frombuffer(w.readframes(n),'<i2').reshape(-1,2)/32768.
        assert n==round((music|fx)[name]*SR)
        assert np.max(abs(x))>0 and not np.array_equal(x[:,0],x[:,1])
        i,tp=ffmeter(path)
        if tp>=-1.5:
            failures.append(name+' peak')
        m=x.mean(axis=1)
        mono=db(np.mean(m*m)/np.mean(x*x))
        hz,phone,hi,shape=spectrum(m)
        if mono < -2 or phone < -10:
            failures.append(name+' translation')
        if name in music:
            backing.append(phone_bands(m))
            d=data[name]
            assert n==round(SR*d['seconds'])==round(SR*60*d['beats_per_bar']*d['bars']/d['bpm'])
            assert type(d['bars'])==int
            if abs(i+18)>.5:
                failures.append(name+' loudness')
            diff=np.diff(x,axis=0)
            jump=np.max(np.abs(x[-1]-x[0]))
            percentile=np.mean(abs(diff)<=jump)*100
            if jump>np.max(abs(diff)):
                failures.append(name+' seam')
            bars=db(np.mean(m.reshape(d['bars'],-1)**2,axis=1))
            print('  %s loop join %.5f (%.1f percentile), range of bar RMS %.1f to %.1f dB' %
                  (name,jump,percentile,bars.min(),bars.max()))
            short=0
            start=0
        else:
            if name in ('locked','nope','ouch1','strike1','block1','tap','step1','door'):
                peak=phone_bands(m).max(axis=0)
                # Use the three strongest action bands to avoid inaudible harmonics.
                focus=np.argsort(peak)[-3:]
                margin=np.max(peak[focus]-np.vstack(backing)[:,focus],axis=1)
                print('  %s phone band margin over music, 10th percentile %+.1f dB' %
                      (name,np.percentile(margin,10)))
            short=k100(x)
            levels[name]=short
            start=np.where(abs(m)>.01*np.max(abs(m)))[0][0]/44.1
            if start>5 or np.max(abs(x[[0,-1]]))>1e-4:
                failures.append(name+' edges')
            p=m**2
            # Fixed-duration time slots and spectral bands, for possible confusions.
            env=np.sqrt(np.r_[np.add.reduceat(p,np.arange(0,n,882)),np.zeros(151)][:150])
            signatures[name]=np.r_[shape,env/np.linalg.norm(env)]
        print(f'{name:10} {n/SR:5.2f} {i:6.1f} {tp:6.1f} {short:5.1f} {mono:6.1f} {phone:5.1f} {hi:5.1f} {hz:4.0f} {start:6.2f}')
    groups={}
    for name,signature in signatures.items():
        groups.setdefault(name.rstrip('1234'),[]).append(signature)
    means={k:np.mean(v,axis=0) for k,v in groups.items()}
    pairs=sorted((np.linalg.norm(means[a]-means[b]),a,b) for a in means for b in means if a<b)
    for key in ['locked','nope']:
        dist,a,b=next(row for row in pairs if key in row[1:])
        print(f'  {key} nearest comparison {a if key==b else b}  distance {dist:.3f}')
    for dist,a,b in pairs[:5]:
        print(f'  Nearest unrelated events {a}, {b}  distance {dist:.3f}')
    for k,v in groups.items():
        if len(v)>1:
            ds=[np.linalg.norm(a-b) for j,a in enumerate(v) for b in v[:j]]
            print(f'  {k} variation {min(ds):.3f} to {max(ds):.3f}')
            if min(ds)<.001:
                failures.append(k+' repeated variant')
    big=np.mean([levels[k] for k in ('victory','treasure','crumble')])
    often=np.mean([v for k,v in levels.items() if k.startswith(('strike','ouch','block','tap'))])
    print(f'  Loudest 100 ms, rare {big:.1f}, frequent actions {often:.1f}, gap {big-often:.1f} dB')
    if abs(big-often-8)>2:
        failures.append('event balance')
    if failures:
        raise SystemExit('Review '+', '.join(failures))
    mix_test(folder)
    print('PASS',len(fx),'effects and',len(music),'scores')


if __name__=='__main__':
    inspect(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
