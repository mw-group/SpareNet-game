#!/opt/homebrew/bin/python3
"""Run after make.py. Independent inventory, EBU meter, boundary and mix tests."""
import json
from pathlib import Path
import re
import subprocess
import sys
import wave
import numpy as np

root = Path(sys.argv[1] if len(sys.argv)>1 else 'out')
sr = 44100
music = dict(title=64,house=96,near=64,lobby=72,dawn=56,stay=48)
loops = set(music)|{'wind','hearth','radio','ticks'}
expected = dict(music,tap=.1,switch=.12,cloth=.7,bolt=.6,clock=.9,fire=1.2,blow=.5,
                page=.4,find=1.4,home=2.2,right=.9,wrong=1.6,bell=1.8,chime=3,
                phone=2,line=3,lift=4,gate=.8,guest=2.4,ball=1.6,radio=6,wind=8,
                hearth=6,ticks=4)
families = {}
for prefix,count,length in [('step-carpet',5,.3),('step-wood',5,.3),('step-tile',4,.3),
                             ('door-open',2,.9),('door-shut',2,.7),('wood',2,.6),
                             ('knock',2,1.2),('creak',4,1.2),('piano',2,2.6)]:
    families[prefix] = [prefix+str(i+1) for i in range(count)]
    expected.update(dict.fromkeys(families[prefix],length))

issues = []
phone_bands = {}
def test(ok,name,what):
    if not ok:
        issues.append(name+' '+what)


def meter(file):
    result = subprocess.run(['/opt/homebrew/bin/ffmpeg','-hide_banner','-nostats',
        '-i',str(file),'-af','ebur128=peak=true:framelog=verbose','-f','null','-'],
        capture_output=True,check=True,text=True)
    return [float(re.search(tag+r':\s+([-0-9.]+)',result.stderr.split('Summary:')[-1])[1])
            for tag in ('I','Peak','LRA')]


def db(power):
    return 10*np.log10(1.e-15+power)


def analyze(n):
    path = root/(n+'.wav')
    with wave.open(str(path),'rb') as wav:
        test((wav.getframerate(),wav.getnchannels(),wav.getsampwidth(),wav.getcomptype())
             == (sr,2,2,'NONE'),n,'format')
        test(wav.getnframes()==round(sr*expected[n]),n,'length')
        x = np.frombuffer(wav.readframes(wav.getnframes()),'<i2').reshape(-1,2).astype(np.float32)/32768
    lu,peak,lra = meter(path)
    test(peak < -1.5,n,'true peak')
    if n in music:
        test(abs(lu+18)<=1.2,n,'integrated loudness')
    power = (x*x).mean(1)
    mono = x.mean(1)
    fold = db(np.mean(mono**2)/power.mean())
    test(fold>=-2,n,'mono loss')
    # Equivalent K-weighted Leq over sliding 100 ms windows. Parseval gives
    # energy in the approximate phone band after folding down to mono.
    blocks = np.lib.stride_tricks.sliding_window_view(x,4410,axis=0)[::441]
    f = np.fft.rfftfreq(4410,1/sr)
    z = np.exp(-2j*np.pi*f/sr)
    k = np.abs(((1.53084123-2.65098*z+1.16907908*z*z)/(1-1.66365511*z+.71259543*z*z))*
               (1-z)**2/(1-1.98916967*z+.98919904*z*z))**2
    def energies(y):
        return (np.abs(np.fft.rfft(y,axis=-1))/4410)**2*2
    if n in music:
        blocks = blocks[::10]
    spec = np.vstack([energies(b).sum(1) for b in np.array_split(blocks,1+len(blocks)//110)])
    lev = db(np.sum(spec*k,axis=1))-.691
    windows = np.lib.stride_tricks.sliding_window_view(mono,4410)[::2205]
    m = energies(windows*np.hanning(4410).astype(np.float32))*8/3
    edges = [30,48,76,120,190,300,470]
    phone_bands[n] = db(np.array([m[:,i:j].sum(1) for i,j in zip(edges,edges[1:])]).T)
    e = m.mean(0)
    band = db(e[(f>300)&(f<5000)].sum()/e.sum())
    bright = db(e[f>=2600].sum()/e.sum())
    test(band>-20,n,'weak phone band')
    # Check exact seam slope against slopes either side, including curvature.
    edge = np.vstack((x[-2205:],x[:2205]))
    diff = np.diff(edge,axis=0)
    slope = np.max(abs(diff[2204]))/max(np.max(abs(diff)),.0001)
    bend = np.diff(diff,axis=0)
    edge_step = np.max(abs(bend[2203:2205]))
    test(edge_step<max(.0005,1.5*np.max(abs(bend[2:2140])),1.5*np.max(abs(bend[2240:]))),n,'boundary click')
    env = np.sqrt(power[:len(power)//44*44].reshape(-1,44).mean(1))
    onset = np.flatnonzero(env>env.max()*.01)[0]
    first = db(power[:220].mean()/np.max(env**2))
    if n in ('wrong','guest','knock1','knock2','piano1','piano2','phone','chime','line','find','home','creak1','creak2','creak3','creak4'):
        test(first < -18,n,'fast attack')
    if n in loops:
        test(np.max(abs(x[[0,-1]]))<.005,n,'cold start click')
    if n not in loops:
        test(np.max(abs(x[[0,-1]]))<.0001,n,'nonzero endpoint')
        test(onset<=20,n,'late onset')
    display_lu = f'{lu:5.1f}' if len(x)>=17640 else '   --'
    print(f'{n:14} {display_lu} {peak:5.1f} {max(lev):6.1f} {fold:5.1f} {band:5.1f} {bright:6.1f} {onset:3} {first:5.1f} {slope:5.2f}',end='')
    if n in music:
        print(f'  LRA {lra:4.1f}  100ms p10/90 {np.percentile(lev,10):5.1f}/{np.percentile(lev,90):5.1f}')
    else:
        print()
    return max(lev),peak,mono if n not in music else None


info = json.loads((root/'music.json').read_text())
test(set(info)==set(music),'music.json','track list')
for name,duration in music.items():
    v = info[name]
    test(duration==v['seconds']==60*v['beats_per_bar']*v['bars']/v['bpm']
         and int(v['bars'])==v['bars'],name,'bar arithmetic')
print('File            LUFS  dBTP  K100   mono phone >2.6k  ms   5ms  seam')
print('K100 is the strongest 100 ms. Mono, phone and treble are dB losses, ms is onset.')
rows = {n:analyze(n) for n in expected}
for family,names in families.items():
    corr = np.corrcoef([rows[n][2] for n in names])
    test(np.max(abs(corr-np.eye(len(names))))<.97,family,'near duplicate')
    test(np.ptp([rows[n][0] for n in names])<2,family,'uneven family')
frequent = [n for n in rows if n.startswith(('step-','door-')) or n in ('tap','switch','page','ticks')]
rare = ['guest','chime','home','wrong','find','piano1','piano2']
mean = lambda group: np.mean([rows[n][0] for n in group])
gap = mean(rare)-mean(frequent)
test(6.5<=gap<=9.5,'effects','level separation')
print(f'Frequent {mean(frequent):.2f}, rare {mean(rare):.2f}, difference {gap:.2f} dB.')
print(f'{len(rows)} WAVs, highest true peak {max(row[1] for row in rows.values()):.1f} dBTP.')
# A screening test for likely masking, not a model of a listener or speaker.
background = np.percentile(np.vstack([phone_bands[n] for n in ['house','near']]),90,axis=0)
print('Strongest phone-band margins over the 90th percentile of house and near (dB)')
for n in ['wrong','right','find','home','guest','knock1','chime','phone','creak3','bell']:
    margin = max(phone_bands[n].max(axis=0)-background)
    print(f'{n} {margin:+.1f}',end='  ')
    test(margin>0,n,'possible masking')
print()
if issues:
    sys.exit('Check: '+', '.join(issues))
print('All checks passed.')
