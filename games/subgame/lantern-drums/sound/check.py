#!/opt/homebrew/bin/python3
"""Validate the delivered files and play the complete chart on the exported kit."""
import sys
import json
from pathlib import Path
import wave
from fractions import Fraction
import numpy as np
from make import SR, loudness, write, knee, rms

OUT = Path(sys.argv[1] if len(sys.argv)>1 else 'out')
LENGTHS = dict(skin=.45,rim=.25,both=.49,glow=.30,slip=.18,streak=.48,tick=.08,
               tap=.10,choose=.45,finish=2.2,lamp=.50)
COPIES = dict(skin=3,rim=3,glow=3,slip=2,lamp=3)


def read(name, seconds):
    with wave.open(str(OUT/(name+'.wav')),'rb') as f:
        assert (f.getframerate(),f.getnchannels(),f.getsampwidth()) == (44100,2,2)
        assert f.getnframes()==round(seconds*SR),name
        x = np.frombuffer(f.readframes(f.getnframes()),'<i2').reshape(-1,2)/32768
    if name!='evening':
        assert np.count_nonzero(x[-1])==0 and abs(x[:44]).max()>.00015,name
    return x


def level(a):
    return 20*np.log10(max(rms(a),1.e-10))


def measure(name,x):
    # Extend short effects with silence for a complete EBU measurement window.
    integrated,peak = loudness(np.pad(x,((0,max(0,SR//2-len(x))),(0,0))))
    mono = x.mean(axis=1)
    fold = level(mono)-level(x)
    print(f'{name:17} {len(x)/SR:6.2f} {integrated:6.1f} {peak:6.1f} {level(x):6.1f} {fold:6.1f}')
    assert peak < -1.5 and fold > -3, name
    return integrated,peak


def verify_part(p,meta):
    assert all(p[key]==meta[key] for key in ['bpm','beatsPerBar','bars'])
    bars = p['bars']
    notes,rolls = p['notes'],p['rolls']
    sections = [a['bar'] for a in p['sections']]
    assert sections[0]==0 and sorted(set(sections))==sections and sections[-1]<bars
    assert all(a['name'] and type(a['bar'])==int for a in p['sections'])
    assert len(rolls)<=3
    assert 8<=sum(n['hand']=='B' for n in notes)<=12
    for event in notes+rolls:
        assert event['rank'] in [1,2,3]
        b = event['beat']
        assert 8<=b<4*bars and (b*4==round(b*4) or abs(b*3-round(b*3))<1e-8)
    for a,n in zip(notes,notes[1:]):
        assert n['beat']-a['beat']>=.25-1e-8,(a,n)
    for n in notes:
        assert n['hand'] in 'LRB' and len(n['hand'])==1
        if n['rank']==1:
            assert n['beat']%1==0 and (n['hand']!='B' or n==notes[-1])
        if n['rank']<=2:
            assert n['beat']%.5==0
    assert notes[0]['beat']==8 and notes[-1]==dict(beat=148,hand='B',rank=1)
    stop = 8
    for r in rolls:
        start = r['beat']
        assert start>=stop and r['beats'] in (4,8) and start%4==0
        stop = start+r['beats']
        assert stop<=bars*4 and all(not start<=n['beat']<stop for n in notes)
    for rank,(lo,hi,max_hits) in enumerate([(.8,1.1,2),(1.65,2.35,4),(3,4,6)],1):
        hits = [(Fraction(n['beat']).limit_denominator(12),n['hand']) for n in notes if n['rank']<=rank]
        for r in rolls:
            if rank>=r['rank']:
                speed = 3 if rank==3 else 2
                hits.extend((Fraction(r['beat'])+Fraction(j,speed),'LR'[j%2])
                            for j in range(speed*r['beats']))
        hits.sort()
        times = np.array([float(b)*60/p['bpm'] for b,h in hits])
        density = len(hits)/(meta['seconds']-4)
        busiest = max(np.count_nonzero((times>=t)&(times<t+1-1e-8)) for t in times)
        print(f'Rank {rank} has {len(hits)} hits, {density:.2f}/s, maximum {busiest} in one second')
        assert lo<=density<=hi and busiest<=max_hits
        assert min(np.diff(times)) >= (.5,.25,.125)[rank-1]-1e-8
        # A simultaneous accent uses both thumbs. Check both recovery times.
        for thumb in 'LR':
            t = [b for b,h in hits if h in (thumb,'B')]
            assert all(b-a>=Fraction(1,2) for a,b in zip(t,t[1:]))
        assert max(np.diff(times))>=1.25
    return hits


def demo(music,kit,hits):
    track = np.zeros_like(music)
    used = dict(L=0,R=0)
    for b,h in hits:
        if h=='B':
            sound = kit['both']
        else:
            sound = kit[('skin' if h=='L' else 'rim')+str(used[h]%3+1)]
            used[h] += 1
        # Some sixteenths lie halfway between samples. Round from the
        # absolute rational time so the rounding error never accumulates.
        start = round(b*22050)
        track[start:start+len(sound)] += sound
    print('Music and player RMS',round(level(music),1),round(level(track),1))
    write(OUT/'firstlight.demo.wav',knee(music+track))


def check_pulse(x):
    # Compare high-frequency attacks with the preceding 25 ms on the grid.
    # Beat 147 is the written rest before the final unison.
    def edge(a):
        return level(np.diff(a,axis=0))
    lift = {}
    for beat in range(1,149):
        i = beat*22050
        lift[beat] = edge(x[i:i+1102])-edge(x[i-1102:i])
    assert min(lift[i] for i in range(1,8))>6
    assert np.median([lift[i] for i in lift if not 72<=i<96])>3
    assert lift[148]>6 and level(x[:1102])>-23
    assert level(x[-4410:])<-54
    print(f'Count-in attack contrast {min(lift[i] for i in range(1,8)):.1f} dB minimum, '
          f'last stroke {lift[148]:.1f} dB')


def main():
    meta = json.loads((OUT/'music.json').read_text())
    chart = json.loads((OUT/'firstlight.part.json').read_text())
    hits = verify_part(chart,meta['firstlight'])
    print('File              seconds   LUFS   dBTP    RMS   mono change')
    kit, peaks, lufs = {}, {}, {}
    for name,seconds in LENGTHS.items():
        for i in range(COPIES.get(name,1)):
            key = name+(str(i+1) if name in COPIES else '')
            x = kit[key] = read(key,seconds)
            lufs[key],peaks[key] = measure(key,x)
    assert lufs['lamp1']<lufs['lamp2']<lufs['lamp3']
    for name,seconds in [('firstlight',76),('evening',48)]:
        m = meta[name]
        assert m['seconds']==seconds==m['bars']*m['beatsPerBar']*60/m['bpm']
        assert m['beatsPerBar']==4 and m['loop']==(name=='evening')
        x = read(name,seconds)
        integrated,_ = measure(name,x)
        assert abs(integrated+18)<.75
        if m['loop']:
            seam = np.max(abs(x[0]-x[-1]))
            typical = np.sqrt(np.mean(np.diff(np.vstack((x[-4000:],x[:4000])),axis=0)**2))
            print(f'Loop boundary step {seam:.5f}, local RMS step {typical:.5f}')
            assert seam < 4*typical
        else:
            assert m['bpm']==120 and np.any(x[0]) and np.max(abs(x[-441:]))<.0003
            check_pulse(x)
            bars = x.reshape(38,88200,2)
            print('RMS by bar',*(round(level(v),1) for v in bars))
            assert level(bars[18:23])+5<level(bars[24:32])
            demo(x,kit,hits)
            measure('firstlight.demo',read('firstlight.demo',76))
    frequent = [v for k,v in peaks.items() if k.startswith(('skin','rim','tap','tick'))]
    rare = [peaks[k] for k in ['both','finish','streak','lamp3']]
    assert 6<=np.mean(rare)-np.mean(frequent)<=10
    print(f'Rare minus frequent peak level {np.mean(rare)-np.mean(frequent):.1f} dB')
    for k,x in kit.items():
        if k.startswith(('skin','rim')):
            y = x.mean(axis=1)
            energy = abs(np.fft.rfft(y))**2
            band = np.fft.rfftfreq(len(y),1/SR)
            phone = energy[(band>180)&(band<7000)].sum()/energy.sum()
            print(k, f'phone energy {phone:.0%}, onset {level(x[:44]):.1f} dB, '
                  f'125 ms decay {level(x[5513:6615])-level(x[:1102]):.1f} dB')
            assert phone>(.28 if k.startswith('skin') else .75) and level(x[:44])>-35
            assert level(x[5513:6615])-level(x[:1102]) < -9
    print('Checks passed.')


if __name__=='__main__':
    main()
