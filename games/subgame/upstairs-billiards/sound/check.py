"""Validate the WAVs from make.py. Requires NumPy and Homebrew FFmpeg."""
from pathlib import Path
import json
import re
import subprocess
import sys
import wave

import numpy as np

SR = 44100
EXPECTED = dict(title=64, room=120, tap=.12, nope=.25, scratch=.8, foul=.7,
                rack=1.2, turn=.6, call=.3, good=.7, late=.2, frame=2, win=3.2,
                lose=2.2, solved=1.6, join=.7)
EXPECTED['break'] = 1
FAMILIES = {'chalk':(2,.5), 'cue-soft':(2,.14), 'cue-mid':(3,.16),
            'cue-hard':(2,.22), 'ball-soft':(3,.1), 'ball-mid':(4,.12),
            'ball-hard':(3,.16), 'cushion-soft':(2,.16), 'cushion-hard':(3,.22),
            'pocket-soft':(2,.55), 'pocket-hard':(3,.55), 'place':(2,.18), 'star':(3,.35)}
for family,(count,duration) in FAMILIES.items():
    for i in range(1,count+1):
        EXPECTED[family+str(i)] = duration


def db(x):
    return 20*np.log10(1.e-12+np.abs(x))


def rms(x):
    return np.sqrt(np.mean(x*x))


def meter(path):
    result = subprocess.run(['/opt/homebrew/bin/ffmpeg','-nostdin','-hide_banner',
        '-nostats','-i',str(path),'-af','ebur128=peak=true:framelog=verbose',
        '-f','null','-'],capture_output=True,text=True,check=True)
    return tuple(float(re.findall(r'\b'+key+r':\s+([-\d.]+)',result.stderr)[-1])
                 for key in ('Peak','I','LRA'))


def peak_rms(x, ms=50):
    # A short comparison window for sounds below the EBU block duration.
    integral = np.cumsum(np.r_[0., x*x])
    n = round(SR*ms/1000)
    return db(np.sqrt(np.max(integral[n:]-integral[:-n])/n))


def phone_band(x):
    # Smooth mono approximation, independent of any one phone model.
    f = np.fft.rfftfreq(len(x),1/SR)
    response = 1/np.sqrt((1+(300/(f+.01))**6)*(1+(f/6600)**6))
    return np.fft.irfft(np.fft.rfft(x)*response,len(x))


def centroid(x):
    return np.average(np.fft.rfftfreq(len(x),1/SR),weights=abs(np.fft.rfft(x))**2)


def inspect(folder):
    meta = json.loads((folder/'music.json').read_text())
    assert set(meta)=={'title','room'}
    issues = []
    stats = {}
    traces = {}
    attack = {}
    collisions = {}
    stars = []
    def require(ok, message):
        if not ok:
            issues.append(name+' '+message)
    assert all((folder/(key+'.wav')).exists() for key in EXPECTED)
    print('                     dBTP   mono    50ms   phone    Hz   onset ms   t95 ms')
    for name,duration in sorted(EXPECTED.items()):
        path = folder/(name+'.wav')
        with wave.open(str(path),'rb') as w:
            assert (w.getframerate(),w.getsampwidth(),w.getnchannels())==(SR,2,2)
            assert w.getnframes()==round(SR*duration),name
            a = np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768.
        tp,lufs,lra = meter(path)
        require(tp < -1.5,'true peak')
        x = a.mean(axis=1)
        mono = db(rms(x)/rms(a))
        require(mono > -2,'mono cancellation')
        if name in meta:
            m = meta[name]
            assert m['seconds']==duration==60*m['bars']*m['beats_per_bar']/m['bpm']
            assert m['bars']%1==0 and m['beats_per_bar']%1==0
            target = -33 if name=='room' else -18
            require(abs(lufs-target)<=.5,'loudness')
            if name=='room':
                room_max = peak_rms(phone_band(x))
            edge = np.max(np.abs(a[0]-a[-1]))
            near = np.concatenate((a[-4410:],a[:4410]))
            ratio = edge/rms(np.diff(near,axis=0))
            require(ratio < 6,'unexpected loop boundary step')
            windows = db(np.sqrt(np.mean(x.reshape(-1,SR//4)**2,axis=1)))
            print(f'{name:18} {tp:6.1f} {mono:6.2f}  {lufs:.1f} LUFS, {lra:.1f} LU range, '
                  f'loop step {ratio:.2f}x local RMS step, 250 ms P10/50/90 {np.percentile(windows,[10,50,90]).round(1)}')
            continue
        require(np.max(np.abs(a[[0,-1]]))<=1/32768,'edge click')
        onset = np.argmax(abs(x)>.01*np.max(abs(x)))*1000/SR
        require(onset<5,'slow onset')
        total = np.cumsum(x*x)
        end = np.searchsorted(total,total[-1]*.95)*1000/SR
        spectrum = np.fft.rfft(x)
        f = np.fft.rfftfreq(len(x),1/SR)
        power = abs(spectrum)**2
        traces[name] = x
        if name.startswith('star'):
            stars.append(f[np.argmax(power)])
        center = np.average(f,weights=power)
        band = phone_band(x)
        phone = peak_rms(band)
        attack[name] = peak_rms(band,10)
        if name.startswith('ball-'):
            # Separate the initial edge from the weight of the whole hit.
            n = round(.0025*SR)
            edge = centroid(x[:n]*np.hanning(2*n)[n:])
            body = db(np.sqrt(power[(f>=300)&(f<1150)].sum()/power.sum()))
            tail = db(np.linalg.norm(x[round(.015*SR):])/np.linalg.norm(x))
            collisions[name] = (edge,body,tail)
            require(4<end<17 and -24<tail<-12,'check contact length or room return')
        if name.startswith('pocket-') or name=='scratch':
            # Check the low leather catch, the fall time and the brighter
            # second impact. Exclude the musical reply in scratch.
            split = round(.1*SR)
            stop = round(.28*SR)
            fall = .1+np.argmax(abs(band[split:stop]))/SR
            gap = peak_rms(band[split:stop])-peak_rms(band[:split])
            require(.16<fall<.22 if 'soft' in name else .11<fall<.16,'fall time')
            require(1<gap<9,'balance of leather and balls')
            require(centroid(x[split:stop])>centroid(x[:split])+500,'pocket contrast')
        level = peak_rms(x)
        stats[name] = [tp,level,phone,center,end]
        print(f'{name:18} {tp:6.1f} {mono:6.2f} {level:7.1f} {phone:7.1f} {center:5.0f} {onset:10.2f} {end:8.1f}')
    print('Dominant star frequencies', np.round(stars,1))
    assert np.all(np.diff(stars)>0), 'stars are out of order'
    print('Family averages and ranges (peak, 50 ms, phone, Hz, 95% energy time)')
    families = {}
    for name,(count,_) in FAMILIES.items():
        rows = np.array([stats[name+str(i+1)] for i in range(count)])
        families[name] = rows
        print(f'{name:16}', rows.mean(axis=0).round(1), 'spread',np.ptp(rows,axis=0).round(1))
        if name!='star':
            signals = [traces[name+str(j+1)] for j in range(count)]
            pairs = np.corrcoef(signals)[np.triu_indices(count,1)]
            require(np.max(abs(pairs))<.998,'nearly identical variations')
            require(np.ptp(rows[:,2])<3,'inconsistent phone levels')
            require(np.ptp(rows[:,3])<.35*np.mean(rows[:,3]),'inconsistent timbre')
    for name in ('ball','cue','cushion','pocket'):
        rows = [families[name+'-'+kind] for kind in ('soft','mid','hard')
                if name+'-'+kind in families]
        for softer,harder in zip(rows,rows[1:]):
            require(harder[:,0].min()>softer[:,0].max()+.5,'overlapping peaks')
            require(harder[:,1].min()>softer[:,1].max()+2,'overlapping full-band levels')
            require(harder[:,2].min()>softer[:,2].max()+2,'phone dynamics overlap')
            if name=='cue':
                require(harder[:,3].min()>softer[:,3].max(),'brightness overlap')
    name = 'ball'
    soft,mid,hard = [np.array([v for k,v in collisions.items() if kind in k])
                     for kind in ('soft','mid','hard')]
    print('Ball attack Hz, 300-1150 Hz fraction in dB, return after 15 ms in dB')
    for row in (soft,mid,hard):
        print(row.mean(axis=0).round(1))
    require(soft[:,0].max()<mid[:,0].min() and mid[:,0].max()<hard[:,0].min(),
            'indistinct contact edges')
    require(hard[:,1].min()>mid[:,1].max()+1,'hard impacts lack body')

    name = 'mix'
    table = [k for k in stats if k.startswith(('ball-','cue-','cushion-','pocket-'))]
    margin = min(stats[k][2] for k in table)-room_max
    print(f'Quietest table hit over loudest room passage (50 ms phone) {margin:.1f} dB')
    require(margin>=7,'insufficient separation from room')
    # Phone measurements of the previous win and frame: -13.9 and
    # -14.2 dBFS over 10 ms, -15.0 and -15.7 dBFS over 50 ms.
    for k in table:
        require(abs(attack[k]+14)<5.5,k+' attack level')
    for k,old in [('win',-15),('frame',-15.7)]:
        print(f'{k} change from original (50 ms phone) {stats[k][2]-old:.1f} dB')
        require(stats[k][2]<old-8,k+' still too loud')
    # Compare repeated physical events to the full break, separately
    # from melodies that now deliberately sit behind the table.
    frequent = ['ball-soft','ball-mid','cue-mid','cushion-soft']
    gap = stats['break'][2]-np.mean([families[k][:,2].mean() for k in frequent])
    print(f'Break above common contacts (50 ms phone) {gap:.1f} dB')
    require(6<=gap<=10,'break dynamics')
    print(f'Highest true peak {max(row[0] for row in stats.values()):.1f} dBTP')
    if issues:
        raise SystemExit('Review: '+', '.join(issues))
    print(f'PASS  {len(EXPECTED)} files')


if __name__=='__main__':
    inspect(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
