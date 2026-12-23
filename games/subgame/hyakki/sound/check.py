#!/opt/homebrew/bin/python3
"""Independent checks on the rendered files. Usage: python3 check.py [out]"""
from pathlib import Path
import json
import re
import subprocess
import sys
import wave
import numpy as np

SR = 44100
folder = Path(sys.argv[1] if len(sys.argv)>1 else 'out')
score = {'title':(80,20), **{f'night{i}':(112,16) for i in range(1,5)}, 'battle':(128,24)}
times = {name:b*240/t for name,(t,b) in score.items()}
families = {'shot':.16,'hit':.16,'kill':.42,'soul':.45}
for key,seconds in families.items():
    times.update({key+str(i):seconds for i in range(1,6 if key=='soul' else 5)})
times.update(tap=.18,pick=.75,level=2.2,heal=1.4,hurt=.6,thunder=1.5,
             boss=4.2,charge=1.3,swell=2.6,dawn=6.5,over=4.6,
             kindle=1.1,gate=1.9,splash=.8,crash=1.4)
meta = json.loads((folder/'music.json').read_text())
issues = []
waves = {}
momentary = {}
peaks = {}
levels = {}


def require(good, message):
    if not good:
        issues.append(message)


def db(x):
    return 20*np.log10(np.maximum(1e-12,x))


def rms(x):
    return np.sqrt(np.mean(x*x))


def meter(path):
    # Include the energy of the very shortest sounds in a full EBU block.
    cmd = ['/opt/homebrew/bin/ffmpeg','-nostdin','-nostats','-hide_banner','-i',str(path),
           '-af','apad=whole_dur=0.4,ebur128=peak=true','-f','null','-']
    out = subprocess.run(cmd,capture_output=True,text=True,check=True).stderr
    moment = max(map(float,re.findall(r' M:\s*([-\d.]+)',out)))
    integ = float(re.findall(r' I:\s*([-\d.]+) LUFS',out)[-1])
    peak = float(re.findall(r'Peak:\s*([-\d.]+) dBFS',out)[-1])
    return integ,moment,peak


def spectrum(y):
    size = 4096
    # Half-overlap and center the first window on the initial transient.
    a = np.lib.stride_tricks.sliding_window_view(np.pad(y,size//2),size)[::size//2]
    s = np.mean(abs(np.fft.rfft(a*np.hanning(size)))**2,axis=0)
    f = np.fft.rfftfreq(size,1/SR)
    s /= np.sum(s)
    return np.sum(f*s),db(np.sqrt(s[(f>=260)&(f<=6500)].sum())),s


print('              LUFS    Mmax   dBTP   mono  phone   Hz    onset or loop step')
for name,d in times.items():
    path = folder/(name+'.wav')
    with wave.open(str(path),'rb') as w:
        require(w.getparams()[:4]==(2,2,SR,round(SR*d)),name+' format or length')
        x = np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768.
    waves[name] = x
    l,m,p = meter(path)
    peaks[name],levels[name],momentary[name] = p,l,m
    require(p < -1.5,name+' true peak')
    y = x.mean(axis=1)
    mono = db(rms(y)/rms(x))
    require(-2.5<mono<0,name+' mono compatibility or stereo')
    centroid,phone,sp = spectrum(y)
    require(phone>-7.5,name+' limited energy on small speakers')
    if name in score:
        bpm,bars = score[name]
        require(meta[name]==dict(bpm=bpm,bars=bars,beats_per_bar=4,seconds=d),name+' metadata')
        require(abs(l+18)<.55,name+' music level')
        step = np.max(abs(x[0]-x[-1]))
        ref = np.quantile(abs(np.diff(np.vstack((x[-4410:],x[:4410])),axis=0)),.999)
        require(step<ref,name+' loop discontinuity')
        tail = f'{step:.5f} / {ref:.5f}'
        require(rms(x[:441])>.001 and rms(x[-441:])>.001,name+' empty loop joint')
    else:
        onset = np.where(abs(y)>.0005)[0][0]*1000/SR
        require(onset<5,name+' late onset')
        require(np.max(abs(x[[0,-1]]))==0 and rms(x[-44:])<.001,name+' edge')
        tail = f'{onset:.2f} ms'
    print(f'{name:11} {l:6.1f} {m:7.1f} {p:6.1f} {mono:6.2f} {phone:6.2f} {centroid:5.0f}   {tail}')

print('Highest true peak',max(peaks.values()),'dBTP')
fams = []
for key in families:
    group = [n for n in times if n.startswith(key)]
    avg = np.mean([momentary[n] for n in group])
    fams.append(avg)
    pairs = [np.corrcoef(waves[a][:,0],waves[b][:,0])[0,1] for a in group for b in group if a<b]
    print(f'{key} mean M {avg:.1f}, highest variant correlation {max(pairs):.3f}')
    require(max(pairs)<.96,key+' duplicate')
rare = ['boss','level','dawn','over','crash']
for metric in [levels,momentary]:
    gap = np.mean([metric[n] for n in rare])-np.mean([metric[n] for n in times if n[:-1] in families])
    print(f'Rare minus frequent ({"integrated" if metric is levels else "max 400 ms"}) {gap:.2f} dB')
    if metric is levels:
        require(6<gap<10,'event level difference')
freqs = []
for i in range(1,6):
    y = waves['soul'+str(i)].mean(axis=1)[1102:]
    freqs.append(np.argmax(abs(np.fft.rfft(y*np.hanning(len(y)),SR))))
print('Light pitches in Hz',list(map(int,freqs)))
require(min(np.diff(freqs))>35,'ascending lights')

for n,stamp in [('boss',.95),('swell',1.07)]:
    y = waves[n].mean(axis=1)
    # Locate the attack by its flux in the first 3 ms, independently of phase.
    q = round(stamp*SR)
    d = np.diff(y)
    e = np.cumsum(np.r_[0,d*d])
    w = round(.003*SR)
    flux = e[2*w:]-2*e[w:-w]+e[:-2*w]
    pos = np.argmax(flux)+w
    rise = db(rms(y[q:q+882])/rms(y[q-882:q]))
    print(f'{n} target frame {q}, strongest attack {pos/SR:.5f}s, 20 ms rise {rise:.1f} dB')
    require(abs(pos-q)<.005*SR and rise>3,n+' impact timing')

tracks = [waves[f'night{i}'] for i in range(1,5)]
for i,(a,b) in enumerate(zip(tracks,tracks[1:]),1):
    steps = [np.max(abs(b[q]-a[q-1])) for q in range(0,len(a),len(a)//4)]
    print(f'Night {i} to {i+1} maximum hard-switch step {max(steps):.5f}')
    # Every transition must match the uninterrupted music sample for sample.
    for q in range(0,len(a),len(a)//4):
        ix = (q+np.arange(-64,64))%len(a)
        require(np.max(abs(a[ix]-b[ix]))<=2/32768,'stage switch '+str(i))
a = waves['battle']
pre = rms(a[round(12*SR*1.875):round(16*SR*1.875)])
rest = rms(a[round(16.4*SR*1.875):round(19*SR*1.875)])
print(f'Battle respite {db(rest/pre):.1f} dB')
require(db(rest/pre)<-5,'battle contrast')

# Exercise all four repeat rates simultaneously on a mono downmix.
random = np.random.default_rng(123)
bed = tracks[-1][:SR*10].mean(axis=1)
crowd = np.zeros_like(bed)
for key,rate in zip(families,[8,12,5,6]):
    for i in range(rate*10):
        j = 1+i%5 if key=='soul' else random.integers(1,5)
        y = waves[key+str(j)].mean(axis=1)
        q = int(SR*(i+random.random()*.23)/rate)
        z = crowd[q:q+len(y)]
        z += y[:len(z)]
print(f'Full-rate effects vs night4 {db(rms(crowd)/rms(bed)):+.1f} dB RMS, '
      f'mono sum sample peak {db(max(abs(crowd+bed))):+.1f} dBFS')
# Estimate warning audibility across several placements. Measure the
# strongest octave of the opening gesture through a telephone-sized band.
def octaves(y):
    f = np.fft.rfftfreq(len(y),1/SR)
    p = abs(np.fft.rfft(y))**2
    return np.array([np.sum(p[(f>=lo)&(f<lo*2)]) for lo in (300,600,1200,2400)])

for n in ['hurt','charge','level']:
    y = waves[n].mean(axis=1)
    w = SR//10
    margin = max(db(rms(y[i:i+w])/rms((crowd+bed)[i:i+w])) for i in range(0,len(y)-w+1,w))
    print(f'{n} best 100 ms relative to stress mix {margin:+.1f} dB')
    if n in ['hurt','charge']:
        music = waves['battle'][:len(bed)].mean(axis=1) if n=='charge' else bed
        masker = crowd+music
        cue = octaves(y[:w])
        ratios = [max(10*np.log10(cue/octaves(masker[j:j+w]))) for j in range(0,len(bed)-w,w)]
        print(f'{n} opening octave margin, median {np.median(ratios):+.1f} dB over 99 placements')
        require(np.median(ratios)>2,n+' warning masked')
if issues:
    raise SystemExit('Check: '+', '.join(issues))
print('Passed',len(times),'files.')
