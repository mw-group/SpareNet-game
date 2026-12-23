"""Independent delivery checks. Run with the same optional folder as make.py."""
import sys
import wave
import re
import json
import subprocess
from pathlib import Path
import numpy as np

RATE = 44100
FILES = dict(festival=80,select=.22,lamp=1.2,mask=1.3,hurt=.45,goal=3,fail=1.9)
for prefix,count,seconds in [('jump',3,.25),('land',3,.14),('leap',2,.55),
                             ('fly',5,.4),('stomp',2,.35),('drum',2,.7)]:
    FILES.update({prefix+str(i+1):seconds for i in range(count)})

def read(path):
    with wave.open(str(path),'rb') as w:
        assert (w.getframerate(),w.getnchannels(),w.getsampwidth()) == (RATE,2,2),path
        return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768.


def ffmpeg(path):
    log = subprocess.run(['/opt/homebrew/bin/ffmpeg','-hide_banner','-nostats',
        '-i',str(path),'-af','ebur128=peak=true:framelog=verbose','-f','null','-'],
        stderr=subprocess.PIPE,check=True,text=True).stderr
    def value(k):
        return float(re.findall(r'\b'+k+r':\s+([-\d.]+)',log)[-1])
    return value('Peak'),value('I')


def db(p):
    return 10*np.log10(np.maximum(p,1e-20))


def window_peak(power, seconds):
    n = round(seconds*RATE)
    s = np.cumsum(np.r_[0,power])
    return db(np.max(s[n:]-s[:-n])/n)


def detail(y):
    # Compare the hottest 100 ms with a phone proxy (mono, 350 to 5500 Hz).
    # The spectrum is weighted using the two ITU biquads for 44.1 kHz.
    n = len(y)
    f = np.fft.rfftfreq(n,1/RATE)
    z = np.exp(-2j*np.pi*f/RATE)
    w = ((1.53084123-2.650979995*z+1.16907908*z*z)/(1-1.663655113*z+.712595428*z*z)
         *(1-z)**2/(1-1.989169674*z+.989199036*z*z))
    weighted = np.array([np.fft.irfft(w*np.fft.rfft(ch),n) for ch in y.T])
    power = np.sum(weighted**2,axis=0)
    weighted_mono = weighted.mean(axis=0)
    mono_loss = db(2*np.mean(weighted_mono**2)/power.mean())
    spec = np.abs(np.fft.rfft(weighted_mono))**2
    phone = db(spec[(f>350)&(f<5500)].sum()/spec.sum())+mono_loss
    return window_peak(power,.1)-.691,phone,mono_loss


def music_checks(y):
    slope = np.abs(np.diff(y,axis=0))
    edge = np.max(abs(y[0]-y[-1]))
    normal = np.quantile(slope,.999)
    print(f'Loop boundary step {edge:.5f}, interior 99.9th percentile {normal:.5f}')
    assert edge<normal
    mono = y.mean(axis=1)
    rms = db(np.mean(mono.reshape(40,-1)**2,axis=1))
    print('Two-second bar RMS range', np.round([rms.min(),rms.max()],2))
    f = np.fft.rfftfreq(2*RATE,1/RATE)
    p = (abs(np.fft.rfft(mono.reshape(40,-1)*np.hanning(2*RATE)))**2).mean(axis=0)
    edges = (0,70,150,350,700,1400,2800,5600,11000,22050)
    print('Mono band power, dB relative to total')
    print('  '.join(f'{a}-{b} {db(p[(f>=a)&(f<b)].sum()/p.sum()):.1f}'
          for a,b in zip(edges,edges[1:])))


def bands(y):
    # Slide a 50 ms phone-band analyser along the loop and the cue attacks.
    length = RATE//20
    frames = y.mean(axis=1)[:len(y)//length*length].reshape(-1,length)
    p = abs(np.fft.rfft(frames*np.hanning(length)))**2
    edges = np.rint(np.geomspace(350,5500,13)/20).astype(int)
    return db(np.stack([p[:,lo:hi].sum(axis=1) for lo,hi in zip(edges,edges[1:])],axis=1))


def separation(music, cue):
    # Estimate the best-exposed band in the first 100 ms at each possible
    # start. Report its 10th percentile so busy passages count too.
    margin = np.maximum(cue[0]-music,cue[1]-np.roll(music,-1,axis=0))
    return np.percentile(margin.max(axis=1),10)


def game_mix(folder):
    # Ten minutes of dense play at unity gain. Keep only one lap in memory.
    # This is a headroom stress test, not a model of perceived fatigue.
    sounds = {k:read(folder/(k+'.wav')) for k in FILES}
    rng = np.random.default_rng(729)
    peak = 0
    for lap in range(8):
        duration = 40 if lap==7 else 80
        mix = sounds['festival'][:duration*RATE].copy()
        def put(s,name):
            i = round(s*RATE)
            y = sounds[name][:len(mix)-i]
            mix[i:i+len(y)] += y
        for j in range(duration):
            put(j+rng.uniform(0,.16),'jump'+str(1+(j+lap)%3))
            put(j+rng.uniform(.53,.85),'land'+str(1+(2*j+lap)%3))
            for k in range(3):
                put(j+k/3,'fly'+str(1+(3*j+k)%5))
        for name,period in [('leap',5),('stomp',8),('drum',10),('hurt',16),('lamp',40)]:
            for j in range(duration//period):
                suffix = str(1+(j+lap)%2) if name+'1' in sounds else ''
                put((j+rng.random())*period,name+suffix)
        put(duration-3,'goal' if lap%2 else 'fail')
        peak = max(peak,np.max(abs(mix)))
    print(f'Ten-minute stress mix sample peak {db(peak**2):.1f} dBFS')
    assert peak<1


def main(folder):
    meta = json.loads((folder/'music.json').read_text())['festival']
    assert meta['bars'] == int(meta['bars'])
    assert meta['bars']*meta['beats_per_bar']*60/meta['bpm']==meta['seconds']==FILES['festival']
    assert {p.stem for p in folder.glob('*.wav')}==set(FILES)
    small, big, notes, levels, issues = [],[],[],{},[]
    print('name      truePk   K100  RMS    phoneΔ monoΔ onsetMs tailPk   Δmax margin')
    for name,duration in FILES.items():
        path = folder/(name+'.wav')
        y = read(path)
        assert len(y)==round(duration*RATE)
        peak,loudness = ffmpeg(path)
        k,phone,mono = detail(y)
        levels[name] = k
        onset = np.where(np.max(abs(y),axis=1)>10**(-50/20))[0][0]*1000/RATE
        tail = db(np.max(y[-32:]**2))
        slope = abs(np.diff(y,axis=0)).max()
        if name=='festival':
            music = bands(y)
        margin = separation(music,bands(y)) if name!='festival' else 0.
        print(f'{name:9} {peak:5.1f} {k:6.1f} {db((y*y).mean()):6.1f} {phone:6.1f} {mono:5.1f} {onset:6.2f} {tail:7.1f} {slope:6.3f} {margin:5.1f}')
        if peak>=-1.5 or mono< -2 or phone< -8:
            issues.append(name+' peak or translation')
        if name=='festival':
            print('Integrated',loudness,'LUFS')
            if abs(loudness+18)>.5:
                issues.append('music level')
            music_checks(y)
            continue
        if onset>4 or tail> -53 or abs(y[0]).max()>.0001:
            issues.append(name+' onset or edge')
        if name=='fail' and np.max(abs(y[RATE:round(1.08*RATE)]))>.0001:
            issues.append('missing darkness before the last spark')
        if name in ('hurt','fail') and margin<6:
            issues.append(name+' masked by score')
        if name.startswith(('jump','land','fly','select')):
            small.append(k)
        elif name in ('goal','mask','lamp','fail'):
            big.append(k)
        if name.startswith('fly'):
            spectrum = abs(np.fft.rfft(y.mean(axis=1),RATE))
            notes.append(int(np.argmax(spectrum)))
    print('Firefly fundamentals in Hz',notes)
    assert np.allclose(notes,[880,1046.5,1174.7,1318.5,1760],rtol=.01)
    gap = np.mean(big)-np.mean(small)
    print(f'Rare minus frequent (K100) {gap:.2f} dB')
    if not 7<=gap<=9 or levels['hurt']<max(small)+5:
        issues.append('effect hierarchy')
    assert not issues,issues
    game_mix(folder)
    print('Passed format, timing, joins, loudness, peaks, mono and pitch checks.')


if __name__=='__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
