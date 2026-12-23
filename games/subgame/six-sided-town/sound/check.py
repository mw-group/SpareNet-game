#!/opt/homebrew/bin/python3
"""Check the actual PCM deliveries, independently of the synthesizer."""
import json
import re
import subprocess
import sys
import wave
from pathlib import Path
import numpy as np

SR = 44100
MUSIC = {'town':100,'sky':50}
LENGTH = dict(MUSIC,tap=.12,slide=.9,splash=1,open=.8,shut=.6,home=1.4,undo=.35,win=3.2)
for name,count,d in [('step',4,.12),('push',4,.35),('bump',3,.25),('over',3,.6)]:
    for i in range(count):
        LENGTH[name+str(i+1)] = d


def meter(path, short):
    args = ['/opt/homebrew/bin/ffmpeg','-nostats','-hide_banner']
    # Repetition permits comparison of very short shots on an active basis.
    if short:
        args += ['-stream_loop','19']
    args += ['-i',str(path),'-af','ebur128=peak=true:framelog=verbose','-f','null','-']
    log = subprocess.run(args,stderr=subprocess.PIPE,check=True).stderr.decode()
    def number(pattern):
        return float(re.findall(pattern,log)[-1])
    return number(r'I:\s*(-?[\d.]+) LUFS'), number(r'Peak:\s*(-?[\d.]+) dBFS')


def db(power):
    return 10*np.log10(np.maximum(1e-13,power))


def spectrum(x):
    # Use overlapping windows to retain transients at either end.
    mono = x.mean(axis=1)
    frames = np.lib.stride_tricks.sliding_window_view(np.pad(mono,1024),2048)[::441]
    power = np.abs(np.fft.rfft(frames*np.hanning(2048)))**2
    hz = np.fft.rfftfreq(2048,1/SR)
    total = power.sum(axis=0)
    keep = total[(hz>=300)&(hz<=5200)].sum()
    # Compare coarse changes of colour and loudness over the gesture.
    bins = np.searchsorted(hz,[0,180,300,470,700,950,1400,2000,3000,4900,7800])
    bands = np.add.reduceat(power,bins,axis=1)
    shape = np.sqrt([block.mean(axis=0) for block in np.array_split(bands,10)])
    return db(keep/total.sum()), (hz@total)/total.sum(), shape/np.linalg.norm(shape)


def phone_frames(x):
    # Twenty millisecond steps. Retain the real durations of gestures,
    # using eight roughly logarithmic bands from 300 to 5200 Hz.
    y = np.pad(x.mean(axis=1),882)
    frames = np.lib.stride_tricks.sliding_window_view(y,1764)[::882]
    power = np.abs(np.fft.rfft(frames*np.hanning(1764)))**2
    return np.add.reduceat(power,[12,19,27,39,56,80,116,160,209],axis=1)[:,:-1]


def isolated_impulse(x):
    # A spurious sample has much more high-frequency energy than its
    # immediate surroundings. Compare third differences to a 10 ms window.
    edge = np.max(np.abs(np.diff(x,n=3,axis=0)),axis=1)
    energy = np.pad(edge*edge,(220,221)).cumsum()
    local = np.sqrt((energy[441:]-energy[:-441])/441)
    return np.any((edge>.018)&(edge>15*local))


def check(folder):
    meta = json.loads((folder/'music.json').read_text())
    errors = []
    def require(condition, note):
        if not condition:
            errors.append(note)
    require(set(meta)==set(MUSIC),'Incorrect music list')
    require({p.stem for p in folder.glob('*.wav')}==set(LENGTH),'Incorrect WAV list')
    loudness, shapes, peaks, phone_shapes = {}, {}, {}, {}
    longest = int(50*max(v for k,v in LENGTH.items() if k not in MUSIC))+1
    separation = {}
    print('File      sec   LUFS   dBTP   mono  phone   Hz   onset 90% ms  max Δ')
    for key,d in LENGTH.items():
        path = folder/(key+'.wav')
        with wave.open(str(path),'rb') as w:
            require(w.getparams()[:4]==(2,2,SR,round(SR*d)),key+' format or length')
            x = np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768.
        loud,peak = meter(path,d<.4)
        loudness[key] = loud
        peaks[key] = peak
        require(peak < -1.5,key+' true peak')
        power = (x**2).mean(axis=1)
        mono = db((x.mean(axis=1)**2).mean()/power.mean())
        require(-2 < mono < 0,key+' stereo fold')
        phone,centroid,shape = spectrum(x)
        require(phone > -6,key+' low energy in phone band')
        onset = np.argmax(power>power.max()*.0001)/SR*1000
        active = np.searchsorted(np.cumsum(power),.90*power.sum())/SR*1000
        delta = np.abs(np.diff(x,axis=0))
        print(f'{key:8} {d:5.2f} {loud:6.1f} {peak:6.1f} {mono:6.2f} {phone:6.2f}'
              f' {centroid:5.0f} {onset:6.2f} {active:6.0f} {delta.max():6.3f}')
        require(np.abs(x.mean(axis=0)).max()<.001,key+' DC')
        require(not isolated_impulse(x),key+' isolated impulse')
        if key == 'town':
            street = phone_frames(x)
        if key in MUSIC:
            m = meta[key]
            require(m['bars']%1==0 and m['bars']*m['beats_per_bar']*60/m['bpm']
                    == m['seconds'] == d,key+' loop metadata')
            require(abs(loud+18)<.6,key+' loudness')
            seam = np.max(np.abs(x[0]-x[-1]))
            local = np.concatenate((delta[:4410],delta[-4410:]))
            limit = np.percentile(local,99.99)
            require(seam<limit,key+' seam')
            windows = db(power.reshape(-1,SR//4).mean(axis=1))
            quarters = np.percentile(windows,[5,50,95])
            print('  join Δ %.5f vs nearby %.5f | 250 ms RMS p5/50/95 %s | quiet (< -30 dBFS) %.1f%%'
                  %(seam,limit,np.round(quarters,1),100*np.mean(windows < -30)))
        else:
            shapes[key] = shape
            energy = phone_frames(x)
            phone_shapes[key] = np.pad(np.sqrt(energy/energy.sum()),
                                       ((0,longest-len(energy)),(0,0)))
            # Test the attack at 1000 starting positions against the town.
            # This checks spectral masking risk, not human recognition.
            bg = np.lib.stride_tricks.sliding_window_view(street,5,axis=0)[::5]
            contrast = energy[:5]/(bg.transpose(0,2,1)+.003*street.mean())
            separation[key] = np.percentile(db(contrast.max(axis=(1,2))),5)
            require(onset<1.5,key+' delayed attack')
            require(np.max(np.abs(x[[0,-1]]))<.0001,key+' endpoints')
    # Worst-case sum even if the true peaks coincide, including rounding.
    ceiling = sum(10**((max(peaks[k] for k in group)+.05)/20)
                  for group in (MUSIC,shapes))
    print('Score + one effect, peak upper bound %.2f dBTP'%db(ceiling**2))
    require(ceiling<1,'two-source mix headroom')
    weakest = min(separation,key=separation.get)
    print('Lowest 5th percentile attack contrast above town in best phone band'
          f' {weakest} {separation[weakest]:.1f} dB')
    frequent = ['tap','step1','push1','over1','undo']
    rare = ['home','win','splash']
    gap = np.mean([loudness[k] for k in rare])-np.mean([loudness[k] for k in frequent])
    print(f'Rare minus frequent (family average) {gap:.2f} LU')
    require(6<gap<10,'event loudness hierarchy')
    def family(k):
        return k.rstrip('1234')
    pairs = sorted(((a*b).sum(),k,l) for k,a in shapes.items()
                   for l,b in shapes.items() if k<l)
    within = [p for p in pairs if family(p[1])==family(p[2])]
    across = [p for p in pairs if family(p[1])!=family(p[2])]
    print('Closest different gestures by normalized time and spectrum')
    for score,k,l in across[-5:][::-1]:
        print(f'  {k} / {l}  {score:.3f}')
    print('Variant similarity %.3f to %.3f'%(within[0][0],within[-1][0]))
    score,k,l = max(((phone_shapes[k]*phone_shapes[l]).sum(),k,l) for _,k,l in across)
    print(f'Closest pair in real time, phone band {k} / {l} {score:.3f}')
    if errors:
        raise SystemExit('Check failed: '+', '.join(errors))
    print('All format, duration, level, impulse, endpoint and loop checks passed.')


if __name__=='__main__':
    check(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
