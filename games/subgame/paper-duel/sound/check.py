"""Technical and perceptual proxies for Paper Duel. Run with python3 check.py [folder]."""
from pathlib import Path
import json
import re
import subprocess
import sys
import wave
import numpy as np

SR = 44100
FFMPEG = '/opt/homebrew/bin/ffmpeg'
CUES = {
    'desk':80, 'tap':.12, 'nope':.25, 'draw':.16, 'pick':.12, 'play':.22,
    'fold':.4, 'crease':.45, 'hit':.22, 'smash':.35, 'hurt':.5, 'block':.28,
    'guard':.4, 'mend':.6, 'stick':.3, 'cut':.35, 'soak':.5, 'blow':.8,
    'tear':.45, 'grow':.6, 'turn':.6, 'win':2, 'clear':3.4, 'lose':2
}
COUNTS = dict(draw=4,pick=2,play=2,fold=2,hit=4,block=2)
EXPECTED = {(key + str(i+1) if key in COUNTS else key): duration
            for key,duration in CUES.items() for i in range(COUNTS.get(key,1))}


def measure(path):
    command = [FFMPEG, '-nostdin','-hide_banner','-nostats','-i',str(path),
               '-af','ebur128=peak=true:framelog=verbose','-f','null','-']
    report = subprocess.run(command,capture_output=True,check=True,text=True).stderr
    loudness = float(re.search(r'I:\s+([-0-9.]+) LUFS',report)[1])
    peak = float(re.search(r'Peak:\s+([-0-9.]+) dBFS',report)[1])
    return loudness,peak


def db(x):
    return 10*np.log10(np.maximum(x,1e-15))


def weighted_power(x):
    # Pad each transient before weighting it. No 400 ms gate on UI sounds.
    from make import k_power
    return k_power(np.pad(x,((441,441),(0,0))))


def max100(power):
    cumulative = np.cumsum(power)
    return db(np.max(cumulative[4410:]-cumulative[:-4410])/4410)-.691


def phone_power(x):
    # Compare the warnings with every 100 ms window of the mono score.
    mono = x.mean(axis=1)
    f = np.fft.rfftfreq(len(x),1/SR)
    response = 1/np.sqrt((1+(320/np.maximum(1,f))**6)*(1+(f/7000)**6))
    y = np.fft.irfft(np.fft.rfft(mono)*response,len(x))
    return weighted_power(y[:,None])[441:-441]


def profile(x):
    # 10 ms hops. The phone model is a mono sum, 320 Hz to 7 kHz.
    mono = x.mean(axis=1)
    window = np.hanning(882)
    frames = np.lib.stride_tricks.sliding_window_view(np.pad(mono,441),882)[::441]
    power = np.abs(np.fft.rfft(frames*window,axis=1))**2
    f = np.arange(power.shape[1])*50
    phone = 1/(1+(320/np.maximum(f,1))**6)/(1+(f/7000)**6)
    total = power.sum(axis=0)
    loss = db((total@phone)/total.sum())
    treble = db(total[f>=4000].sum()/total.sum())
    # Hellinger similarity on time and frequency envelopes. A flag to inspect
    # similar cues, not a substitute for recognition tests with players.
    groups = [0,180,280,400,560,780,1060,1500,2130,3200,4800,7200,11000,22100]
    bins = np.array([power[:,(f>=a)&(f<b)].sum(axis=1) for a,b in zip(groups,groups[1:])])
    bins = np.pad(bins,((0,0),(0,(-bins.shape[1])%3))).reshape(len(bins),-1,3).sum(axis=2)
    feat = np.sqrt(bins / bins.sum())
    return loss,treble,feat,total


def family(name):
    return name.rstrip('1234')


def main(folder):
    meta = json.loads((folder/'music.json').read_text())['desk']
    assert meta['bars']*meta['beats_per_bar']*60/meta['bpm']==meta['seconds']==EXPECTED['desk']
    assert meta['bars'] == int(meta['bars'])
    features,levels,peaks,issues = {},{},{},[]
    warnings = {}
    print('name       seconds   dBTP   K100    mono   phone   >4kHz    onset ms')
    for name,duration in EXPECTED.items():
        path = folder/(name+'.wav')
        with wave.open(str(path),'rb') as w:
            assert (w.getframerate(),w.getnchannels(),w.getsampwidth(),w.getnframes()) == (
                SR,2,2,round(duration*SR)),name
            x = np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768.
        loud,peak = measure(path)
        peaks[name] = peak
        if peak>=-1.5:
            issues.append(f'{name} peak {peak}')
        mono = db(np.mean(x.mean(axis=1)**2)/np.mean(x*x))
        loss,treble,feat,spectrum = profile(x)
        if mono < -3:
            issues.append(f'{name} cancels in mono')
        if name=='desk':
            power = phone_power(x)
            sums = np.cumsum(np.r_[0,power])
            bed = db((sums[4410:]-sums[:-4410])/4410)-.691
            jump = np.max(np.abs(x[0]-x[-1]))
            p99 = np.quantile(np.abs(np.diff(x,axis=0)),.99)
            if abs(loud+18)>.5 or jump>p99:
                issues.append('desk level or splice')
            print(f'desk {duration:g}s, {loud:g} LUFS, {peak:g} dBTP, mono {mono:.2f} dB, phone {loss:.2f} dB, treble {treble:.2f} dB')
            print(f'  Loop step {jump:.5f} vs 99th percentile {p99:.5f}')
            print('  Spectrum dB relative to total, octave lower edges in Hz')
            print('  ',{f:round(float(db(spectrum[f//50:2*f//50].sum()/spectrum.sum())),1)
                        for f in [50,100,200,400,800,1600,3200,6400]})
            continue
        if name in ('nope','hurt','smash','grow'):
            warnings[name] = max100(phone_power(x))
        features[name] = feat
        levels[name] = level = max100(weighted_power(x))
        onset = np.where(np.max(np.abs(x),axis=1)>.001)[0][0]*1000/SR
        if onset>4 or np.max(np.abs(x[[0,-1]]))>2/32768:
            issues.append(f'{name} onset or boundary')
        print(f'{name:10}{duration:6.2f}{peak:8.1f}{level:7.1f}{mono:8.2f}{loss:8.2f}{treble:9.2f}{onset:10.2f}')
    pairs = {}
    for i,(a,x) in enumerate(features.items()):
        for b,y in list(features.items())[:i]:
            key = family(a),family(b)
            n = min(x.shape[1],y.shape[1])
            sim = np.sum(x[:,:n]*y[:,:n])
            if key[0]==key[1]:
                if sim>.99995:
                    issues.append(f'duplicate variants {a} {b}')
            else:
                pairs[key] = max(sim,pairs.get(key,0))
    print('Warning K100 minus median 100 ms of music on simulated phone')
    median = np.median(bed)
    for name,level in warnings.items():
        print(f'  {name:6} {level-median:+.1f} dB')
    print('Closest different actions by time and spectrum')
    for k in sorted(pairs,key=pairs.get,reverse=True)[:6]:
        print(f'  {k[0]} / {k[1]}  {pairs[k]:.3f}')
    def average(*groups):
        return np.mean([l for n,l in levels.items() if family(n) in groups])
    delta = average('clear','win','lose') - average('tap','draw','pick','play','hit')
    print(f'Rare minus frequent {delta:.2f} dB (loudest 100 ms), max true peak {max(peaks.values())} dBTP')
    if abs(delta-8)>1.5:
        issues.append('effect level separation')
    if issues:
        sys.exit('Failed: '+', '.join(issues))
    print(f'{len(EXPECTED)} files passed')


if __name__ == '__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
