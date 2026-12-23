#!/opt/homebrew/bin/python3
"""Check the delivered PCM, independently of the synthesizer. Run after make.py."""
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

SR = 44100
FFMPEG = '/opt/homebrew/bin/ffmpeg'
TIMES = {'lamplight':120, 'tap':.1, 'nope':.2, 'undo':.25, 'hint':.5,
         'row':.8, 'deal':1.5, 'suit':1.6, 'win':3.5}
for stem,n,t in [('lift',3,.12), ('place',4,.16), ('flip',3,.2)]:
    TIMES.update({stem+str(i+1): t for i in range(n)})


def log(power):
    return 10*np.log10(np.maximum(power,1.e-15))


def measure(path):
    run = subprocess.run([FFMPEG,'-hide_banner','-nostats','-i',str(path),
                          '-af','ebur128=peak=true','-f','null','-'],
                         capture_output=True,check=True,text=True)
    stats = run.stderr.split('Summary:')[-1]
    def read(field):
        return float(re.search(r'\b'+field+r':\s+(-?[\d.]+)',stats)[1])
    return read('Peak'),read('I'),read('LRA')


def spectrum(y):
    # Energy distribution and the cost of folding down for a small phone.
    n = 4096
    x = np.pad(y,((n//2,n),(0,0)))
    p = np.zeros(n//2+1)
    win = np.hanning(n).astype('f')
    for c in range(2):
        blocks = np.lib.stride_tricks.sliding_window_view(x[:,c],n)[::n//2]
        p += (abs(np.fft.rfft(blocks*win,axis=1))**2).sum(axis=0,dtype='d')
    p /= p.sum()
    f = np.fft.rfftfreq(n,1/SR)
    bands = np.histogram(f,[0,150,350,900,2000,5000,10000,22051],weights=p)[0]
    mono = log(np.mean((y[:,0]+y[:,1])**2)/(4*np.mean(y*y)))
    return log(bands),mono,log(p[(f>=350)&(f<6000)].sum())


def weighted(y):
    # Short one-shots do not fill an EBU gate. Report K-weighted whole-file
    # energy per second, plus the hottest sliding 60 ms, both in stereo.
    z = np.exp((-2j*np.pi)*np.fft.rfftfreq(len(y)))
    shelf = (1.53084123-2.65097999*z+1.16907908*z*z)/(1-1.66365511*z+.71259543*z*z)
    rolloff = (1-z)**2/(1-1.98916967*z+.98919904*z*z)
    k = np.fft.irfft(np.fft.rfft(y.T)*shelf*rolloff,len(y))
    p = (k*k).sum(axis=0)
    w = round(.06*SR)
    cs = np.cumsum(np.r_[0,p])
    return log(p.mean())-.691, log((cs[w:]-cs[:-w]).max()/w)-.691


def attacks(y, gap, cutoff):
    # Find distinct impact peaks from high-frequency flux in a 5 ms window.
    x = y[:round(SR*cutoff)].mean(axis=1)
    hf = np.diff(x)**2
    w = round(.005*SR)
    p = np.convolve(hf,np.ones(w)/w,mode='same')[::22]
    peaks = []
    for i in np.argsort(-p):
        if p[i] < .067*p.max():
            break
        if all(abs(i-j)*22 > gap*SR for j in peaks):
            peaks.append(i)
    ts = np.sort(peaks)*22000/SR
    return ts,log(p[peaks]/p.max())


def check(folder):
    issues = []
    def test(ok, message):
        if not ok:
            issues.append(message)

    meta = json.loads((folder/'music.json').read_text())['lamplight']
    test(meta['bars']*meta['beats_per_bar']*60/meta['bpm']==meta['seconds']==120,
         'Loop metadata disagrees with duration')
    test(meta['bars']%1==0,'Partial bar')
    print('name         dBTP   Kavg   K60  mono phone  start  tail   spectral power (dB relative to total)')
    print('                                           ms     dBFS    <150  350  900   2k   5k  10k  22k')
    levels = {}
    variants = {}
    for name,length in TIMES.items():
        path = folder/(name+'.wav')
        with wave.open(str(path),'rb') as file:
            test(file.getparams()[:4]==(2,2,SR,round(SR*length)),name+' format or length')
            x = np.frombuffer(file.readframes(file.getnframes()),'<i2').reshape(-1,2).astype('f')/32768
        peak,integrated,lra = measure(path)
        bands,fold,phone = spectrum(x)
        test(peak < -1.5,name+' true peak')
        test(fold > -1.25,name+' mono loss')
        test(phone > -10,name+' small-speaker range')
        test(np.std(x[:,0]-x[:,1]) > .0001,name+' identical channels')
        if name == 'lamplight':
            test(abs(integrated+18)<.5,'Integrated loudness')
            jump = abs(x[0]-x[-1]).max()
            d = np.diff(x,axis=0)
            p99 = np.percentile(abs(d),99.9)
            rms = log(np.mean(x.reshape(-1,SR,2)**2,axis=(1,2)))
            test(jump<p99 and abs(d[0]-d[-1]).max()<p99,'Seam discontinuity')
            test(abs(rms[0]-rms[-1])<6,'Loop level discontinuity')
            print(f'{name:11} {peak:5.1f} {integrated:6.1f}     - {fold:5.1f} {phone:5.1f}              ',
                  ''.join(f'{v:5.0f}' for v in bands))
            print(f'  EBU I {integrated} LUFS, LRA {lra} LU. Seam step {jump:.6f} vs 99.9% {p99:.6f}.')
            print(f'  1 s stereo RMS range {rms.min():.1f} to {rms.max():.1f} dBFS, last / first {rms[-1]:.1f} / {rms[0]:.1f}')
            continue
        avg,high = weighted(x)
        levels[name] = (avg,high)
        a = np.max(abs(x),axis=1)
        start = np.argmax(a>a.max()*.02)*1000/SR
        tail = log(np.mean(x[-44:]**2))
        test(start<3,name+' onset')
        test(tail<-55 and a[0]<.0001 and a[-1]<.0001,name+' boundary')
        test(bands[-1]<-13,name+' excess treble')
        print(f'{name:11} {peak:5.1f} {avg:6.1f} {high:5.1f} {fold:5.1f} {phone:5.1f} {start:5.2f} {tail:6.1f}   ',
              ''.join(f'{v:5.0f}' for v in bands))
        if name[-1].isdigit():
            variants.setdefault(name[:-1],[]).append(x.mean(axis=1))
        if name in ('deal','row','suit','nope'):
            gap,stop,expected = {'deal':(.018,1.45,54),'row':(.053,.77,10),
                                 'suit':(.034,.96,13),'nope':(.064,.2,2)}[name]
            ts,p = attacks(x,gap,stop)
            delta = np.diff(ts)
            print(f'  {len(ts)} attacks, spacing {delta.min():.1f} to {delta.max():.1f} ms, weakest {p.min():.1f} dB')
            test(len(ts)==expected,name+' attack count')
    for family,group in variants.items():
        corr = np.corrcoef(group)
        similarity = abs(corr-np.eye(len(group))).max()
        print(f'{family}: largest absolute correlation {similarity:.3f}')
        test(similarity<.8,family+' identical takes')
    common = [v for k,v in levels.items() if k.startswith(('place','lift','tap'))]
    rare = [levels[k] for k in ['suit','win']]
    diff = np.mean(rare,axis=0)-np.mean(common,axis=0)
    print(f'Rare minus frequent: {diff[0]:.2f} dB by duration, {diff[1]:.2f} dB on loudest 60 ms')
    test(abs(diff.mean()-8)<1.5,'Level contrast')
    if issues:
        raise SystemExit('Review: '+', '.join(issues))
    print(f'PASS: {len(TIMES)} stereo PCM16 files at {SR} Hz, durations and music metadata checked.')


if __name__=='__main__':
    check(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
