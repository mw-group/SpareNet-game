#!/opt/homebrew/bin/python3
"""Run on a finished folder. Add --detail for envelopes and spectra."""
import json
from pathlib import Path
import re
import subprocess
import sys
import wave
import numpy as np

RATE = 44100
LENGTHS = dict(inn=90,dawn=40,tap=.1, page1=.25,page2=.25,page3=.25,page4=.25,
               note1=.6,note2=.6,door1=.5,door2=.5,strike=.7,wrong=.7,solved=2.2)
FFMPEG = '/opt/homebrew/bin/ffmpeg'
errors = []


def require(ok, message):
    if not ok:
        errors.append(message)


def db(power):
    return 10*np.log10(np.maximum(1e-14,power))


def strongest_tones(a,starts,low=300,high=850):
    # Inspect a short window after each attack, in the phone's midrange.
    tones = []
    for t in starts:
        i = round(RATE*t)
        x = a[i:i+4410]*np.hanning(4410)
        spec = abs(np.fft.rfft(x,RATE))
        tones.append(low+int(np.argmax(spec[low:high])))
    return np.array(tones)


def check_transients(a,name):
    # Flag isolated curvature spikes relative to each 10 ms window.
    # The small floor excludes quantization noise in very quiet passages.
    ds = abs(np.diff(a,n=2,axis=0)).max(axis=1)
    z = ds[:len(ds)//441*441].reshape(-1,441)
    ratio = z.max(axis=1)/(.0002+np.sqrt((z*z).mean(axis=1)))
    require(ratio.max()<11, f'{name} possible click at {np.argmax(ratio)/100:.2f}s')


def meter(path):
    # FFmpeg oversamples for true peak. Clips shorter than 400 ms have
    # no integrated reading. Also report a short K-weighted energy below.
    r = subprocess.run([FFMPEG,'-nostats','-hide_banner','-i',str(path),
                        '-af','ebur128=peak=true','-f','null','-'],
                       capture_output=True,text=True,check=True)
    report = r.stderr.split('Summary:')[-1]
    return [float(re.search(key+r':\s+(-?[\d.]+)',report)[1]) for key in ('I','Peak','LRA')]


def analyze(a):
    # Independent estimate of strongest 100 ms via Parseval in overlapping
    # 20 ms Hann windows. Include the actual stereo channel gains.
    hop = RATE//100
    f = np.fft.rfftfreq(2*hop,1/RATE)
    z = np.exp(-2j*np.pi*f/RATE)
    k = abs((1.53084123-2.65097999*z+1.16907908*z*z)/(1-1.66365511*z+.71259543*z*z)
            *(1-2*z+z*z)/(1-1.98916967*z+.98919904*z*z))**2
    weights = np.hanning(2*hop+1)[:-1].astype('f')
    pad = np.pad(a,((hop,hop),(0,0)))
    spectrum = np.zeros(len(f))
    mid = np.zeros(len(f))
    energies = []
    for j in range(0,len(a),hop*500):
        frames = np.lib.stride_tricks.sliding_window_view(
            pad[j:j+hop*501],2*hop,axis=0)[::hop][:500]
        X = np.fft.rfft(frames*weights)
        p = (abs(X)**2).sum(axis=1)
        p[:,[0,-1]] *= .5
        spectrum += p.sum(axis=0)
        mid += (.5*abs(X.sum(axis=1))**2).sum(axis=0)
        energies.extend((p*k).sum(axis=1)/(hop*sum(weights**2)))
    e = np.asarray(energies)
    short = db(np.convolve(e,np.ones(10)*.1,'valid').max())-.691
    mono = db(mid.sum()/spectrum.sum())
    phone = db(mid[(f>=300)&(f<=6000)].sum()/spectrum.sum())
    centroid = np.average(f,weights=spectrum)
    treble = db(spectrum[f>=4000].sum()/spectrum.sum())
    return short,mono,phone,centroid,treble,e


def main(folder,detail):
    meta = json.loads((folder/'music.json').read_text())
    require(set(meta)=={'inn','dawn'},'music.json contents')
    clips, levels = {},{}
    print('           seconds   LUFS   dBTP   K100    mono   phone   Hz-avg  >4k dB   onset/ms')
    for name,dur in LENGTHS.items():
        path = folder/(name+'.wav')
        with wave.open(str(path),'rb') as w:
            assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(RATE,2,2),path
            a = np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).astype('f')/32768
        seconds = len(a)/RATE
        require(abs(seconds/dur-1)<.12,name+' duration')
        lufs,tp,lra = meter(path)
        require(tp < -1.5,name+' true peak')
        require(np.max(abs(a.mean(axis=0)))<.001,name+' DC bias')
        check_transients(a,name)
        short,mono,phone,centroid,high,e = analyze(a)
        levels[name] = short
        require(mono > -1.25,name+' mono cancellation')
        require(phone > -9,name+' weak phone band')
        onset = np.argmax(abs(a).max(axis=1)>.02*np.max(abs(a)))*1000/RATE
        il = f'{lufs:6.1f}' if seconds>=.4 else '     -'
        print(f'{name:9} {seconds:8.3f} {il} {tp:6.1f} {short:6.1f} {mono:7.2f} '
              f'{phone:7.2f} {centroid:8.0f} {high:7.1f} {onset:8.2f}')
        if name in meta:
            m = meta[name]
            require(seconds==m['seconds']==m['bars']*m['beats_per_bar']*60/m['bpm']
                    and type(m['bars']) is int,name+' loop length')
            require(abs(lufs+18)<=.5,name+' LUFS')
            # Compare slope and curvature at the seam to the nearby waveform.
            seam = np.vstack([a[-2205:],a[:2205]])
            ratios = []
            for order in (1,2):
                ds = abs(np.diff(seam,n=order,axis=0))
                ratios.append(ds[2205-order:2205].max()/np.percentile(ds,99.9))
            require(max(ratios)<1.5,name+' discontinuous loop')
            quiet = np.mean(db(e)-.691<-30)
            starts = np.array([1.6,2.15,3.62,5.36,6.22])*60/m['bpm']
            tones = strongest_tones(a.mean(axis=1),starts)
            require(np.all(abs(tones-[440,659,587,370,494])<5),name+' melody contour')
            print('  Main phrase in Hz',tones)
            print(f'  {m["bars"]} bars, LRA {lra:.1f} LU, below -30 for {quiet:.1%}, '
                  f'join slope/curvature relative to local p99.9 {ratios[0]:.2f}/{ratios[1]:.2f}')
            if detail:
                print('  K-weighted 1 s means',np.round(db(e[:len(e)//100*100].reshape(-1,100).mean(1))-.691).astype(int))
        else:
            clips[name]=a.mean(axis=1)
            require(onset<4 and np.max(abs(a[[0,-1]]))==0,name+' onset/tail')
            require(db(e[-1]/max(e))<-26,name+' tail too hot')
            if detail:
                print('  relative envelope (dB)',np.round(db([np.mean(x) for x in np.array_split(e,min(len(e),20))])-db(e.max())).astype(int))
    frequent = np.mean([v for n,v in levels.items() if n=='tap' or n.startswith('page')])
    delta = (levels['strike']+levels['solved'])/2-frequent
    print(f'Rare vs frequent, strongest K-weighted 100 ms: {delta:.2f} dB')
    require(7<=delta<=9,'frequency hierarchy')
    for name in ('note1','note2','wrong'):
        tones = strongest_tones(clips[name],[.045,.282])
        print(f'{name} phone-band contour in Hz',tones)
        expected = [498,373] if name=='wrong' else [440,659]
        require(np.all(abs(tones-expected)<10),name+' cue contour')
    for key in ('page','note','door'):
        group = [v for n,v in clips.items() if n.startswith(key)]
        corr = max(abs(np.corrcoef(x[:min(len(x),len(y))],y[:min(len(x),len(y))])[0,1])
                   for j,x in enumerate(group) for y in group[:j])
        print(f'{key} maximum variant correlation {corr:.3f}')
        require(corr<.93,key+' variants too alike')
    if errors:
        raise SystemExit('Review: '+', '.join(errors))
    print('All checks passed.')


if __name__=='__main__':
    main(Path(next((s for s in sys.argv[1:] if s!='--detail'),'out')),'--detail' in sys.argv)
