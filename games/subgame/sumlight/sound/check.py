#!/opt/homebrew/bin/python3
"""Independent checks on the delivered PCM. Run with the same output path as make.py."""
import json
from pathlib import Path
import re
import subprocess
import sys
import wave
import numpy as np

SR = 44100
FFMPEG = '/opt/homebrew/bin/ffmpeg'
MUSIC = dict(title=50,floor0=60,floor1=60,floor2=60,floor3=60,floor4=60,boss=50,ending=50)
EFFECTS = {}
for group, dur in [
    ('swing1 swing2 swing3 throw1 throw2 throw3',.2), ('hit1 hit2 hit3',.18),
    ('clink spark1 spark2 spark3',.3), ('pop1 pop2 pop3 pot1 pot2',.4),
    ('spawn1 spawn2 split ouch jump',.35), ('shoot1 shoot2 dodge',.25),
    ('land open door',.5), ('step1 step2 step3 step4',.1), ('heal wrong',.7),
    ('light',.6), ('right',1.1), ('prize bossDown',1.6), ('break',.8),
    ('beam write',.9), ('clear',1.), ('boss fall',1.4), ('win',2.4),
    ('tap',.12), ('move',.08)
]:
    EFFECTS.update(dict.fromkeys(group.split(),dur))


def ebu(path):
    # Padding lets even an 80 ms menu sound reach the end of the true-peak meter.
    p = subprocess.run([FFMPEG,'-nostats','-hide_banner','-i',str(path),'-af',
        'apad=pad_dur=0.5,ebur128=peak=true:framelog=verbose','-f','null','-'],
        capture_output=True, text=True, check=True)
    s = p.stderr.split('Summary:')[-1]
    return [float(re.search(label+r':\s+([-\d.inf]+)',s).group(1)) for label in ('I','LRA','Peak')]


def db(power):
    return 10*np.log10(np.maximum(1e-15,power))


def metrics(x):
    mono = x.mean(axis=1)
    folded = db(np.mean(mono**2)/np.mean(x**2))
    # 100 ms loudest passage for short cues. Use 75% overlap, both channels,
    # and BS.1770 weighting. The integrated gate alone drops very short sounds.
    n = 4410
    frames = np.lib.stride_tricks.sliding_window_view(
        np.pad(x,((n//2,n//2),(0,0))), n, axis=0)[::n//4]
    energy = (abs(np.fft.rfft(frames))**2).sum(axis=1)*2/n**2
    f = np.fft.rfftfreq(n,1/SR)
    z = np.exp(-2j*np.pi*f/SR)
    h = (1.53084123-2.65097999*z+1.16907908*z*z)/(1-1.66365511*z+.71259543*z*z)
    h *= (1-2*z+z*z)/(1-1.98916967*z+.98919904*z*z)
    weighted = energy * abs(h)**2
    moments = db(weighted.sum(axis=1))-.691
    spectrum = weighted.sum(axis=0)
    phone = db(spectrum[(f>=300)&(f<=7000)].sum()/spectrum.sum()) + folded
    bright = db(spectrum[f>4000].sum()/spectrum.sum())
    return folded, phone, bright, moments


def fingerprint(x):
    # Time vs. perceptual frequency bands, including duration. Group variants only
    # after checking that the PCM differs. This is a confusion flag, not a listener test.
    t = x.mean(axis=1)
    a = np.pad(t[:SR],(0,SR-len(t[:SR]))).reshape(50,-1)
    spec = abs(np.fft.rfft(a*np.hanning(a.shape[1])))**2
    features = np.add.reduceat(spec,[0,3,5,8,12,17,24,35,50,72,100,145,210],axis=1)**.36
    return features.ravel()/np.linalg.norm(features)



def combat_test(out):
    """Stress the warning cues against a repeatable, busy 12-second mono fight."""
    def read(folder,stem):
        with wave.open(str(out/folder/(stem+'.wav')),'rb') as f:
            x = np.frombuffer(f.readframes(12*SR),'<i2').reshape(-1,2)
            return x.mean(axis=1).astype('f')/32768.
    fight = read('music','boss')
    for group,rate,variants,delay in [('hit',4,3,.052),('swing',2,3,0),('step',3,4,.017),
                                      ('pop',2,3,.186),('spark',3,3,.09)]:
        for j in range(12*rate):
            cue = read('sfx',group+str(j%variants+1))
            start = round((j/rate+delay)*SR)
            region = fight[start:start+len(cue)]
            region += cue[:len(region)]
    def bands(x):
        # Compare power inside each broad phone band over the strongest 40 ms.
        n = 1764
        y = x[:len(x)//n*n].reshape(-1,n)
        power = abs(np.fft.rfft(y*np.hanning(n)))**2
        return np.add.reduceat(power[:,:280],[12,18,27,40,60,90,135,202],axis=1)
    for name in ('shoot1','shoot2','ouch','wrong','spawn1','spawn2','spawns','land','write'):
        if name=='spawns':
            cue = 2*(read('sfx','spawn1')+read('sfx','spawn2'))
            print(f'Four simultaneous spawns in mono peak at {db(np.max(cue**2)):.1f} dBFS')
        else:
            cue = read('sfx',name)
        a = bands(cue)
        differences = []
        for j in range(20):
            pos = round((j*.557+.036)*SR)
            other = bands(fight[pos:pos+len(cue)])
            # Ignore very faint harmonics in empty bands.
            diff = db(a)-db(other)
            differences.append(diff[a>a.max()*.12].max())
        print(f'{name:9} phone band advantage over combat, median {np.median(differences):5.1f} dB, worst {min(differences):5.1f} dB')


def main(out):
    meta = json.loads((out/'music.json').read_text())
    assert set(meta)==set(MUSIC)
    problems, levels, vectors = [], {}, {}
    for category, rows in [('music',MUSIC), ('sfx',EFFECTS)]:
        folder = out/category
        assert {p.stem for p in folder.glob('*.wav')} == set(rows), category
        loop = category=='music'
        print('music     sec     LUFS   LRA    dBTP    mono   phone    >4k   seam/99%   100ms 5-95%' if loop else
              'sfx       sec   100ms   dBTP    mono   phone    >4k   onset ms  active ms')
        for name,dur in rows.items():
            path = folder/(name+'.wav')
            with wave.open(str(path),'rb') as r:
                assert (r.getframerate(),r.getnchannels(),r.getsampwidth(),r.getcomptype())==(SR,2,2,'NONE')
                n = r.getnframes()
                x = np.frombuffer(r.readframes(n),'<i2').reshape(-1,2).astype('f')/32768.
            assert len(x)==n and np.max(abs(x))>0
            sec = n/SR
            integrated,lra,peak = ebu(path)
            fold,phone,bright,mom = metrics(x)
            if peak>=-1.5 or not np.isfinite(peak):
                problems.append((category,name,'true peak',peak))
            if fold < -2.0 or phone < -11:
                problems.append((category,name,'mono or bandwidth'))
            if loop:
                m = meta[name]
                bars = m['bars']
                beats = m['beats_per_bar']
                assert bars==int(bars)>0 and beats==int(beats)>0
                assert abs(m['seconds']-sec)<1e-8 and abs(60*bars*beats/m['bpm']-sec)<1e-8
                assert abs(sec-dur)<=2
                diff = abs(np.diff(x,axis=0))
                seam = max(abs(x[0]-x[-1]))/np.percentile(diff,99)
                a,b = np.percentile(mom,[5,95])
                print(f'{name:9} {sec:5.2f} {integrated:6.1f} {lra:5.1f} {peak:7.1f} {fold:7.2f} {phone:7.2f} {bright:6.1f} {seam:8.2f}  {a:6.1f} .. {b:5.1f}')
                if abs(integrated+18)>.6 or seam>2 or np.max(diff)>.39:
                    problems.append((category,name,'loudness or discontinuity'))
            else:
                assert abs(sec-dur)<1/SR
                active = np.where(np.max(abs(x),axis=1)>np.max(abs(x))*.01)[0]
                onset, end = 1000*active[[0,-1]]/SR
                levels[name] = mom.max()
                vectors[name] = fingerprint(x)
                print(f'{name:9} {sec:4.2f} {mom.max():7.1f} {peak:6.1f} {fold:7.2f} {phone:7.2f} {bright:6.1f} {onset:7.2f} {end:8.1f}')
                if onset>4 or np.max(abs(x[[0,-1]]))>1.e-4 or np.max(abs(np.diff(x,axis=0)))>.55:
                    problems.append((category,name,'onset or edge'))
    frequent = [v for k,v in levels.items() if k.startswith(('swing','throw','hit','pop','spark'))]
    rare = [levels[k] for k in ('boss','bossDown','prize','win','beam')]
    delta = np.mean(rare)-np.mean(frequent)
    print(f'Frequent {np.mean(frequent):.1f}, rare {np.mean(rare):.1f}, difference {delta:.1f} dB')
    if abs(delta-8)>1.5:
        problems.append(('level contrast',delta))
    family = lambda s: s.rstrip('1234')
    pairs = []
    for i,(a,v) in enumerate(vectors.items()):
        for b,w in list(vectors.items())[:i]:
            score = v@w
            if family(a)!=family(b):
                pairs.append((score,a,b))
            elif score>.9999:
                problems.append((a,b,'duplicate'))
    print('Closest unrelated cues',', '.join(f'{a}/{b} {s:.2f}' for s,a,b in sorted(pairs,reverse=True)[:6]))
    combat_test(out)
    if problems:
        raise SystemExit(str(problems))
    print(f'Passed {len(MUSIC)} loops and {len(EFFECTS)} effects.')


if __name__=='__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
