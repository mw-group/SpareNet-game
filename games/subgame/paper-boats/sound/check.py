#!/opt/homebrew/bin/python3
"""Independent delivery checks. Run after make.py, with the same output path."""
import json
from pathlib import Path
import re
import subprocess
import sys
import wave
import numpy as np

folder = Path(sys.argv[1] if len(sys.argv)>1 else 'out')
sr = 44100
lengths = dict(garden=45, stream=70, tap=.12, ready=.35, go=.9, glide=1,
               dry=.9, up=.45, down=.45, win=3, end=2.2)
families = dict(row=(4,.3), bump=(3,.55), splash=(2,1), pad=(2,.4),
                knock=(4,.25), quack=(3,.4))
for prefix,(count,d) in families.items():
    for j in range(count):
        lengths[prefix+str(j+1)] = d
failures = []


def check(ok, message):
    if not ok:
        failures.append(message)


def level(x):
    return 10*np.log10(1.e-16+x)


def metrics(path, music):
    # Pad short cues to make their first 400 ms measurable, including the tail.
    af = ('' if music else 'apad=pad_dur=0.4,')+'ebur128=peak=true'
    run = subprocess.run(['/opt/homebrew/bin/ffmpeg','-hide_banner','-nostats','-i',str(path),
                          '-af',af,'-f','null','-'],capture_output=True,text=True,check=True)
    log = run.stderr
    peak = float(re.findall(r'Peak:\s+([-\d.]+) dBFS',log)[-1])
    integrated = float(re.findall(r'I:\s*([-\d.]+) LUFS',log)[-1])
    moments = np.array([float(m) for m in re.findall(r'M:\s*([-\d.]+)\s+S:',log)])
    return peak,integrated,moments


def spectrum(y):
    # RMS in a restricted mono band is a proxy for a small speaker.
    n = 2048
    a = np.pad(y,(0,(-len(y))%n)).reshape(-1,n)
    powers = np.sum(abs(np.fft.rfft(a))**2,axis=0)
    f = np.fft.rfftfreq(n,1/sr)
    phone = powers[(f>=350)&(f<=6000)].sum() / powers.sum()
    centroid = (f*powers).sum()/powers.sum()
    return level(phone),centroid


def join(name, x):
    # Compare both the jump and change of slope to nearby audio.
    near = np.concatenate([x[-2205:],x[:2205]])
    ratios = []
    for order in (1,2):
        d = abs(np.diff(near,n=order,axis=0))
        typical = np.percentile(d,99.9)
        ratios.append(d[2205-order:2205].max() / typical)
    joins[name] = ratios
    check(max(ratios)<1.75, name+' has an unusual discontinuity at wrap')


def character(y):
    # Time vs frequency signature over the first 400 ms, for comparing families.
    a = np.pad(y[:17640],(0,max(0,17640-len(y)))).reshape(20,882)
    p = abs(np.fft.rfft(a*np.hanning(882)))**2
    bands = np.array([g.sum(axis=1) for g in np.split(p,[6,10,16,25,40,65,100,150],axis=1)])
    return np.sqrt(bands/bands.sum())


metadata = json.loads((folder/'music.json').read_text())
check(set(metadata)=={'garden','stream'}, 'music.json keys')
check({p.stem for p in folder.glob('*.wav')}==set(lengths),'unexpected or missing WAVs')
values = {}
shapes = {}
joins = {}
tracks = {}
print('                 FFmpeg        mono   band   mean    on    hot')
print('file        sec   LUFS   dBTP   loss   loss     Hz    ms   10ms')
for name,target in lengths.items():
    path = folder/(name+'.wav')
    music = name in ('garden','stream')
    with wave.open(str(path),'rb') as w:
        check(w.getparams()[:3]==(2,2,sr) and w.getcomptype()=='NONE',name+' PCM format')
        n = w.getnframes()
        x = np.frombuffer(w.readframes(n),'<i2').astype(float).reshape(-1,2)/32768
    check(len(x)==n and abs(n/sr/target-1)<.035,name+' duration')
    pk,integrated,moments = metrics(path,music)
    check(pk < -1.5,name+' true peak')
    check(abs(x.mean(axis=0)).max()<.003,name+' DC offset')
    y = x.mean(axis=1)
    mono = level(np.mean(y*y)/np.mean(x*x))
    band,center = spectrum(y)
    check(mono> -2 and band> -9,name+' mono/phone translation')
    hot = level(np.max((y[:len(y)//441*441].reshape(-1,441)**2).mean(axis=1)))
    onset = np.argmax(abs(y)>.01*abs(y).max())/sr*1000
    if music:
        item = metadata[name]
        seconds = item['bars']*item['beats_per_bar']*60/item['bpm']
        check(abs(seconds-item['seconds'])<1e-9 and abs(seconds*sr-n)<1e-6 and
              int(item['bars'])==item['bars'],name+' bar length or metadata')
        join(name,x)
        check(abs(integrated+18)<.55,name+' integrated loudness')
        tracks[name] = moments
    else:
        check(np.max(abs(x[[0,-1]]))==0 and np.max(abs(x[[1,-2]]))<.001,name+' edge')
        check(onset<4 and abs(y).max()>.01,name+' slow or missing attack')
        shapes[name] = character(y)
    lu = integrated if music else moments.max()
    values[name] = (lu,pk,hot,center,band)
    print(f'{name:8s} {n/sr:6.3f} {lu:6.1f} {pk:6.1f} {mono:6.1f} {band:6.1f}'
          f' {center:6.0f} {onset:5.1f} {hot:6.1f}')

print('LUFS is integrated for music and maximum 400 ms for effects.')
for name,(step,slope) in joins.items():
    print(f'{name} seam vs local 99.9th percentile, step {step:.2f} and curvature {slope:.2f}')
stream = tracks['stream']


def passage(start,stop):
    # Ignore the first partial window in a section.
    moments = stream[round(start*600*4/144)+3:round(stop*600*4/144)]
    return level(np.mean(10**(moments/10)))


air,back = passage(24,30),passage(32,40)
print(f'Stream interlude {air:.1f} LUFS, return {back:.1f}, lift {back-air:.1f} LU')
check(back-air>=2,'small change on return')
usual = [v for k,v in values.items() if k.startswith(('tap','row','knock'))]
big = [v for k,v in values.items() if k.startswith(('go','win','bump','splash'))]
delta = np.mean(big,axis=0)-np.mean(usual,axis=0)
print(f'Rare minus frequent, 400 ms {delta[0]:.1f} LU, peak {delta[1]:.1f} dB, hottest 10 ms {delta[2]:.1f} dB')
check(6.5<delta[0]<10.5,'frequency vs loudness balance')
for family in families:
    group = [v for k,v in shapes.items() if k.startswith(family)]
    pairs = [np.sum(a*b) for i,a in enumerate(group) for b in group[:i]]
    print(f'{family} variant similarity {min(pairs):.2f} to {max(pairs):.2f}')
    check(max(pairs)<.9999 and min(pairs)>.50, family+' duplicate or inconsistent variants')
closest = sorted(((np.sum(v*w),k,j) for k,v in shapes.items() for j,w in shapes.items()
                  if k<j and re.sub('[0-9]','',k)!=re.sub('[0-9]','',j)),reverse=True)
print('Most similar attacks across families', ', '.join(f'{a}/{b} {s:.2f}' for s,a,b in closest[:3]))
if failures:
    sys.exit('Review '+', '.join(failures))
print('All checks passed for',len(lengths),'files.')

# Exercise a ten-minute run in ten one-minute chunks. Include simultaneous oar
# and boat noises. No audio is exported. This estimates mix bus headroom only.
def pcm(name):
    with wave.open(str(folder/(name+'.wav')),'rb') as w:
        return np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float).reshape(-1,2)/32768


rng = np.random.default_rng(907)
race = pcm('stream')
cues = {name:pcm(name) for name in shapes}
high = 0
stroke_power = []
for run in range(10):
    mix = race[:60*sr].copy()
    strokes = np.zeros_like(mix)
    for i in range(120):
        oar = cues['row'+str(1+(i+run)%4)]
        start = i*sr//2
        strokes[start:start+len(oar)] += oar
    stroke_power.append(level(np.mean(strokes**2)/np.mean(mix**2)))
    mix += strokes
    for second in range(60):
        events = []
        if second==0:
            events.append(('go',0))
        if rng.random()<.40:
            events.append(('knock'+str(rng.integers(1,5)),rng.uniform(0,.7)))
        if second%3==1:
            event = str(rng.choice(['bump','pad','quack','glide','splash','up','down','dry']))
            if event in families:
                event += str(rng.integers(1,families[event][0]+1))
            events.append((event,rng.uniform(0,.55)))
        for event,offset in events:
            pos = round(sr*(second+offset))
            mix[pos:pos+len(cues[event])] += cues[event]
    high = max(high,abs(mix).max())
print(f'Ten races, rowing RMS {np.mean(stroke_power):.1f} dB relative to score, '
      f'worst summed sample {level(high*high):.1f} dBFS at unity gain.')
