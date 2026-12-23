"""Validate Rumble Alley exports with independent FFmpeg and NumPy measurements."""
import json
from pathlib import Path
import re
import subprocess
import sys
import wave
import numpy as np

RATE=44100
FFMPEG='/opt/homebrew/bin/ffmpeg'
MUSIC={'lobby':51.2,'warm':80,'night':80}
DUR=dict(**MUSIC,tap=.12,turn=.6,roll=3,sweep=.9,set=.7,strike=2.2,spare=1.4,
         open=.9,split=.9,win=3.2,end=2.2)
for base,count,d in [('drop',3,.45),('gutter',2,.92),('pin',5,.35),('crash',3,1.3),
                     ('thud',2,.6),('more',3,2.6)]:
    DUR.update({base+str(i+1):d for i in range(count)})

def meter(path):
    # Pad short assets to one complete EBU block for comparable integrated readings.
    result=subprocess.run([FFMPEG,'-hide_banner','-nostats','-i',str(path),
        '-af','apad=whole_dur=0.4,ebur128=peak=true:framelog=verbose',
        '-f','null','-'],capture_output=True,text=True,check=True)
    report=result.stderr.split('Summary:')[-1]
    return [float(re.search(key+r':\s+(-?[.\d]+)',report)[1]) for key in ['I','Peak','LRA']]

def db(x):
    return 10*np.log10(np.maximum(x,1e-15))

def energy(x):
    return np.mean(x*x)

def spectrum(x):
    mono=x.mean(axis=1)
    chunks=np.pad(mono,(0,(-len(mono))%8192)).reshape(-1,8192)
    p=(abs(np.fft.rfft(chunks))**2).sum(axis=0)
    f=np.fft.rfftfreq(8192,1/RATE)
    return 100*np.array([p[(lo<=f)&(f<hi)].sum() for lo,hi in
                         zip([0,200,500,2000,6000],[200,500,2000,6000,22051])])/p.sum()

def edge(x):
    # Test the intersample step AND curvature across the join against adjacent audio.
    span=RATE//8
    region=np.concatenate((x[-span:],x[:span]))
    tests=[]
    for order in (1,2):
        delta=np.diff(region,n=order,axis=0)
        tests.append(np.max(np.abs(delta[span-order:span]))/np.sqrt(energy(delta)))
    return max(tests)

def read(path):
    with wave.open(str(path),'rb') as w:
        assert w.getparams()[:3]==(2,2,RATE),path
        return np.frombuffer(w.readframes(w.getnframes()),'<i2').astype('f').reshape(-1,2)/32768

def phone(x):
    # A repeatable small-speaker proxy, with mono fold and 290 Hz / 5.8 kHz
    # roll-offs. This is a diagnostic, not a model of any specific device.
    size=RATE//10
    y=np.pad(x.mean(axis=1),(0,-len(x)%size)).reshape(-1,size)
    f=np.fft.rfftfreq(size,1/RATE)
    power=abs(np.fft.rfft(y))**2*2/size**2
    band=1/(1+(290/(f+.01))**6)/(1+(f/5800)**6)
    return (power*band).sum(axis=1)

def throws(dest):
    # Stack ten pin hits, a full rack and a backstop against different bars
    # of each score. Report the mix headroom needed at this particular gain.
    rng=np.random.default_rng(814)
    def get(name):
        return read(dest/(name+'.wav'))
    pins=[get('pin'+str(i)) for i in range(1,6)]
    racks=[get('crash'+str(i)) for i in range(1,4)]
    wall=get('thud1')
    peaks=[]
    mixes=[]
    for music in ['warm','night']:
        bed=get(music)
        for i in range(36):
            start=int(rng.uniform(0,len(bed)-RATE*2))
            clip=bed[start:start+2*RATE].copy()
            rack=racks[i%3]
            clip[:len(rack)]+=rack
            clip[RATE//4:RATE//4+len(wall)]+=wall
            for j in range(10):
                offset=int(RATE*rng.uniform(.015,.14 if j<5 else .58))
                pin=pins[j%5]
                clip[offset:offset+len(pin)]+=pin*rng.uniform(.25,.8)
            peaks.append(db(np.max(abs(clip))**2))
            # Allow 4 dB on the game master. Keep floating point until the meter.
            clip[:64]*=np.linspace(0,1,64)[:,None]
            clip[-64:]*=np.linspace(1,0,64)[:,None]
            mixes.append(clip*10**(-4/20))
    print(f'72 throws at unity music/crash gain, pin gains 0.25 to 0.8. Worst sample peak {max(peaks):.1f} dBFS')

    report=subprocess.run([FFMPEG,'-hide_banner','-nostats','-f','f32le','-ar','44100','-ac','2',
        '-i','pipe:0','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],
        input=np.concatenate(mixes).astype('<f4').tobytes(),capture_output=True,check=True)
    peak=float(re.findall(r'Peak:\s+(-?[.\d]+)',report.stderr.decode())[-1])
    print(f'With 4 dB master headroom, stacked true peak {peak:.1f} dBTP')
    assert peak<-1.5

def main(dest):
    meta=json.loads((dest/'music.json').read_text())
    assert set(meta)==set(MUSIC)
    levels={}
    faults=[]
    phones={}
    print('file      LUFS   dBTP  monoLoss  energy % (<200, 200-500, 500-2k, 2-6k, >6k)   onset ms / loop join')
    for name in sorted(DUR):
        path=dest/(name+'.wav')
        x=read(path)
        assert len(x)==round(RATE*DUR[name]),name
        I,peak,lra=meter(path)
        if abs(x.mean(axis=0)).max()>.001:
            faults.append(name+' DC')
        levels[name]=I
        phones[name]=phone(x)
        if peak>=-1.5:
            faults.append(name+' true peak')
        if name in MUSIC:
            m=meta[name]
            assert isinstance(m['bars'],int) and m['beats_per_bar']==4
            assert abs(m['seconds']-m['bars']*240/m['bpm'])<1e-8
            assert len(x)==round(RATE*m['seconds'])
            if abs(I+18)>.55:
                faults.append(name+' LUFS')
        loss=db(energy(x.mean(axis=1))/energy(x))
        if loss < -2:
            faults.append(name+' mono cancellation')
        if name in MUSIC or name=='roll':
            seam=edge(x)
            timing=f'{seam:.2f} sigma'
            if seam>5:
                faults.append(name+' loop')
            if name in MUSIC:
                timing+=f'  LRA {lra:.1f}'
            if name=='roll':
                blocks=x.reshape(30,-1,2)
                spread=np.ptp(db((blocks**2).mean(axis=(1,2))))
                timing+=f'  100ms range {spread:.1f} dB'
                if spread>5:
                    faults.append('roll variation')
        else:
            onset=np.flatnonzero(abs(x).max(axis=1)>.002)[0]*1000/RATE
            timing=f'{onset:.2f} ms'
            if onset>5 or np.max(np.abs(x[[0,-1]]))>.0001:
                faults.append(name+' edge')
        print(f'{name:8} {I:5.1f}  {peak:5.1f}   {-loss:4.1f}    '+''.join(f'{b:7.2f}' for b in spectrum(x))+'    '+timing)
    common=[i for n,i in levels.items() if n.startswith(('tap','turn','drop','roll','pin','thud','sweep','set'))]
    rare=[i for n,i in levels.items() if n.startswith(('win','strike','more'))]
    diff=np.mean(rare)-np.mean(common)
    print(f'{len(DUR)} assets. Frequent mean {np.mean(common):.1f}, big cues {np.mean(rare):.1f}, gap {diff:.1f} LU')
    if abs(diff-8)>1.6:
        faults.append('frequency tiers')
    for track in ['warm','night']:
        ref=db(phones[track].mean())
        print(track,'mono phone proxy, dB relative to music average')
        print(' '.join(f'{n} {db(phones[n].mean() if n=="roll" else phones[n].max())-ref:+.1f}'
                       for n in ['roll','drop1','pin1','crash1','strike','open','split']))
    for n in ['crash1','crash2','crash3']:
        h=db(phones[n])
        print(n,'phone energy, first 100 ms / 300-600 ms / last 100 ms',np.round([h[0],h[3:6].mean(),h[-1]],1))
        if h[0]-h[3:6].mean()<3 or h[0]-h[-1]<20:
            faults.append(n+' impact contour')
    throws(dest)
    if faults:
        raise SystemExit('Review '+', '.join(faults))

if __name__=='__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
