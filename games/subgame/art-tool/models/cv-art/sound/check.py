#!/opt/homebrew/bin/python3
"""Check a Cold Vault render. Run with --detail for individual measurements."""
import sys, json, wave, re, subprocess, hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np

SR=44100
folder=Path(next((s for s in sys.argv[1:] if not s.startswith('--')),'out'))
detail='--detail' in sys.argv
ffmpeg='/opt/homebrew/bin/ffmpeg'
music=dict(home=80,buy=30,drill=40,police=10,robbers=10,win=20,lose=16)
loops={'music/home','music/buy','music/drill','low','burn','drill-run','air-canyon','air-lab','air-turbine'}
wanted={'music/'+s:d for s,d in music.items()}
families={}
for line in """
.8 3 carbine bandit scoped bullpup smgp smgb belt duty old fall
1.4 3 pump auto heavy light hand
1 4 far-shot
.12 1 empty
.3 3 mag-out shell draw knife hurt strike-wood ladder
.35 3 mag-in land
.4 3 bolt
.8 2 bolt-hand strike-glass
.45 2 pump-hand
1.2 1 lid bottle round
.15 1 aim
.4 5 case
.35 2 knife-hit
.3 2 knife-wall hit-helmet throw
.15 2 hit
.45 1 out
2.4 1 low
.4 4 strike-concrete
.5 4 strike-metal
.25 3 strike-sand bounce
.25 4 whiz
.25 6 step-concrete step-sand step-tile
.3 6 step-metal
.2 2 jump crouch
.35 1 ring
2.4 2 blast
3 1 smoke
2.2 1 stun
4 1 burn
1.6 1 drill-set
6 1 drill-run
.2 1 drill-beat no
1.4 1 drill-off
3.5 1 vault
.3 1 buy
.08 1 tap
.06 1 move
.8 1 hurry
.4 1 join
.25 1 voice-mark
16 1 air-canyon air-lab air-turbine
""".strip().splitlines():
    duration,count,*names=line.split()
    for k in names:
        families[k]=[k+str(j+1) if count!='1' else k for j in range(int(count))]
        for name in families[k]: wanted[name]=float(duration)
meta=json.loads((folder/'music.json').read_text())
assert set(meta)==set(music)
for k,d in music.items():
    info=meta[k]
    assert info['seconds']==d and info['bars']*info['beats_per_bar']*60/info['bpm']==d
    assert int(info['bars'])==info['bars'] and info['loop']==('music/'+k in loops)
    assert info['file']=='music/'+k+'.wav'
found={p.relative_to(folder).with_suffix('').as_posix() for p in folder.rglob('*.wav')}
assert set(wanted)==found,(set(wanted)-found,found-set(wanted))

def db(power):
    return 10*np.log10(power+1e-16)

def measure(k):
    path=folder/(k+'.wav')
    with wave.open(str(path),'rb') as w:
        assert w.getparams()[:4]==(2,2,SR,round(wanted[k]*SR)),(k,w.getparams())
        raw=w.readframes(w.getnframes())
    x=np.frombuffer(raw,'<i2').reshape(-1,2).astype(float)/32768
    y=x.mean(1)
    m=k.startswith('music/')
    # FFmpeg oversamples true peaks. Its integrated loudness gate requires at least 400 ms.
    cmd=[ffmpeg,'-nostdin','-hide_banner','-nostats','-i',str(path),'-af','ebur128=peak=true:framelog=verbose','-f','null','-']
    log=subprocess.run(cmd,check=True,capture_output=True,text=True).stderr
    peak=float(re.search(r'Peak:\s+([-0-9.]+) dBFS',log)[1])
    lufs=float(re.search(r'I:\s+([-0-9.]+) LUFS',log)[1])
    if wanted[k]<.4: lufs=float('nan')
    ms=(x*x).mean()
    mono=db((y*y).mean()/ms)
    # Compare the derivative at each join with the derivative within 50 ms either side.
    edges=np.r_[x[-2205:],x[:2205]]
    dx=np.diff(edges,axis=0)
    edge=np.max(abs(dx[2204]))/(np.sqrt((dx*dx).mean())+1e-10)
    onset=np.flatnonzero(abs(y)>max(abs(y))*.01)[0]*1000/SR
    # Short windows let the same meter cover a 60 ms button and an explosion.
    e=np.pad(y*y,(0,4410))
    c=np.r_[0,np.cumsum(e)]
    loud=db(max(c[4410::441]-c[:-4410:441])/4410)
    a=y if m or k in loops else y[:4410]
    f=np.fft.rfftfreq(len(a),1/SR)
    power=abs(np.fft.rfft(a))**2
    total=power.sum()
    phone=db(power[(f>=300)&(f<=6500)].sum()/total)
    harsh=db(power[(f>=2800)&(f<6600)].sum()/total)
    center=(power*f).sum()/total
    # Normalised first 100 ms signature: octave bands plus ten energy bins.
    spec=np.histogram(f,[0,150,300,600,1200,2400,4800,9600,22051],weights=power)[0]
    env=np.array([np.sum(z*z) for z in np.array_split(y[:4410],10)])
    feature=np.r_[np.sqrt(spec/total),np.sqrt(env/env.sum())]
    phone_feature=feature
    if len(a)==4410:
        filtered=np.fft.irfft(np.fft.rfft(a)*((f>=300)&(f<=6500)))
        e2=np.sum(filtered.reshape(10,-1)**2,axis=1)
        spec2=np.histogram(f,[300,425,600,850,1200,1700,2400,3400,4800,6500],weights=power)[0]
        phone_feature=np.r_[np.sqrt(spec2/spec2.sum()),np.sqrt(e2/e2.sum())]
    return dict(phone_feature=phone_feature,peak=peak,lufs=lufs,edge=edge,mono=mono,phone=phone,onset=onset,loud=loud,
                center=center,harsh=harsh,feature=feature,digest=hashlib.sha256(raw).hexdigest(),
                mid=db(ms),end=max(abs(x[-1])),dc=max(abs(x.mean(0))))
with ThreadPoolExecutor(max_workers=4) as pool:
    results=dict(zip(wanted,pool.map(measure,wanted)))

errors=[]
print(len(results),'stereo 44.1 kHz PCM16 files, all durations and bar counts exact')
print('name                  dBTP   LUFS  RMS100   mono  phone  3-6kHz center  join  start ms')
for k,r in results.items():
    is_music=k.startswith('music/')
    if detail or k in loops or is_music or k in ('empty','hit1','hit-helmet1','hurt1','blast1','vault'):
        print(f"{k:21} {r['peak']:5.1f} {r['lufs']:6.1f} {r['loud']:7.1f} {r['mono']:6.2f} {r['phone']:6.1f} {r['harsh']:6.1f} {r['center']:6.0f} {r['edge']:5.2f} {r['onset']:6.2f}")
    if r['peak']>=-1.5 or (is_music and abs(r['lufs']+18)>.5): errors.append((k,'level'))
    if k in loops and r['edge']>5: errors.append((k,'join',r['edge']))
    if k not in loops and r['end']>1e-4: errors.append((k,'end'))
    if k not in loops and not is_music and r['onset']>4: errors.append((k,'late',r['onset']))
    if r['mono']<-3 or r['dc']>.002: errors.append((k,'mono or DC'))
assert len(set(r['digest'] for r in results.values()))==len(results)
print('Highest true peak',max((v['peak'],k) for k,v in results.items()))
print('Largest mono loss',min((round(float(v['mono']),2),k) for k,v in results.items()))
def group(names):
    return [k for s in names.split() for k in families[s]]
def median(names,metric):
    return np.median([results[k][metric] for k in group(names)])
guns='carbine bandit scoped bullpup smgp smgb pump auto heavy light belt duty hand old'
steps='step-concrete step-metal step-sand step-tile'
rare='blast stun vault'
frequent=guns+' '+steps+' case strike-concrete move'
for metric in ('loud','peak'):
    values=[median(g,metric) for g in (rare,guns,steps,frequent)]
    if abs(values[0]-values[-1]-8)>2: errors.append(('frequency balance',metric))
    print(metric,'medians dB, major / firearms / steps / very frequent, gap',np.round(values,1),round(values[0]-values[-1],1))
def distances(names,feature='feature'):
    # Lower distances flag possible confusion. This cannot measure human recognition.
    centers={k:np.mean([results[i][feature] for i in families[k]],axis=0) for k in names.split()}
    pairs=sorted((round(float(np.linalg.norm(x-y)),3),a,b) for a,x in centers.items() for b,y in centers.items() if a<b)
    correct=0
    for i in group(names):
        # Hold this take out of its family's reference whenever alternatives exist.
        refs=centers.copy()
        own=next(k for k in centers if i in families[k])
        others=[results[z][feature] for z in families[own] if z!=i]
        if others: refs[own]=np.mean(others,axis=0)
        chosen=min(refs,key=lambda k:np.linalg.norm(results[i][feature]-refs[k]))
        if chosen!=own and detail: print('  Check',i,'vs',chosen)
        correct+=int(i in families[chosen])
    print('Nearest signatures',pairs[:3], 'family matches',correct,'/',len(group(names)))
    return pairs[0][0]
if distances('hit hit-helmet hurt empty')<.4: errors.append('urgent cues too similar')
distances(steps)
distances(guns)
print('Mono, 300 to 6500 Hz approximation')
if distances('hit hit-helmet hurt empty','phone_feature')<.4: errors.append('urgent phone cues too similar')
distances(steps,'phone_feature')
distances(guns,'phone_feature')
if errors:
    print('Review:',errors)
    sys.exit(1)
print('All hard checks passed.')
