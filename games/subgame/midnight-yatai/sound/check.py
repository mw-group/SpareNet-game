"""Inspect a Midnight Yatai render. Usage: python3 check.py [folder]."""
import json
from pathlib import Path
import re
import subprocess
import sys
import wave
import numpy as np

SR = 44100
FFMPEG = '/opt/homebrew/bin/ffmpeg'
EXPECTED = dict(night=80, tap=.12, nope=.25, special=.6, skewer=.5,
                ember=.8, pot=1.2, goal=.7, serve=1.2, shuffle=.8, win=2.8, lose=1.9)
for prefix, lengths in [('swap',[.18]*3), ('land',[.12]*4), ('match',[.45]*3+[.5,.5,.6]),
                        ('collect',[.18]*3), ('ice',[.4]*2), ('crate',[.35]*2),
                        ('star',[.7,.7,.9])]:
    EXPECTED.update({prefix+str(i+1):d for i,d in enumerate(lengths)})


def db(power):
    return 10*np.log10(np.maximum(power,1e-13))


def meter(path):
    result = subprocess.run([FFMPEG,'-nostats','-hide_banner','-i',str(path),'-af',
                             'ebur128=peak=true:framelog=verbose','-f','null','-'],
                            capture_output=True, text=True, check=True)
    lufs = re.search(r'I:\s+([-.0-9]+) LUFS',result.stderr)
    tp = re.search(r'Peak:\s+([-.0-9]+) dBFS',result.stderr)
    return float(lufs[1]),float(tp[1])


def window(power, seconds=.12):
    n = min(len(power),round(SR*seconds))
    total = np.cumsum(np.r_[0.,power])
    return -.691+db((total[n:]-total[:-n])/n)


def spectrum(x, music=False):
    # Whole-file and peak 120 ms K-weighted energy, including sub-400 ms clips.
    # A simple mono handset estimate rolls off below 350 Hz and above 6.5 kHz.
    n = len(x) if music else 1 << (len(x)+4095).bit_length()
    f = np.fft.rfftfreq(n,1/SR)
    z = np.exp(-2j*np.pi*f/SR)
    def filt(a,b):
        return np.polyval(a[::-1],z)/np.polyval(b[::-1],z)
    k = filt([1.53084123,-2.65098,1.16907908],[1,-1.66365511,.71259543])
    k *= filt([1,-2,1],[1,-1.98916967,.98919904])
    y = np.fft.rfft(x, n, axis=0)
    weighted = np.fft.irfft(y*k[:,None],n,axis=0)[:len(x)]
    power = np.sum(weighted**2,axis=1)
    mono = np.mean(y,axis=1)
    phone = k / np.sqrt((1+(350/(f+.001))**4)*(1+(f/6500)**6))
    small = 2*np.fft.irfft(phone*mono,n)[:len(x)]**2
    band = np.array([0,110,250,500,1000,2000,4000,8000,22051])
    energy = np.abs(mono)**2
    bands = np.add.reduceat(energy,np.searchsorted(f,band[:-1]))
    peak = f[energy.argmax()]
    centroid = np.sum(f*energy)/energy.sum()
    return (window(power).max(),-.691+db(power.mean()),window(small).max(),
            db(bands/energy.sum()),peak,centroid,small)


def busy_play(clips):
    # Ten minutes of unusually busy play at unity gain, without a mix limiter.
    rng = np.random.default_rng(7)
    peak = 0
    for run in range(8):
        seconds = 80 if run<7 else 40
        mix = clips['night'][:seconds*SR].copy()
        def play(t,name):
            i = round(t*SR)
            x = clips[name]
            mix[i:i+len(x)] += x[:len(mix[i:i+len(x)])]
        for k in range(seconds*5):
            play(k*.2, 'land'+str(rng.integers(1,5)))
            play(k*.2+rng.uniform(0,.08), 'collect'+str(rng.integers(1,4)))
        for k in range(0,seconds-3,3):
            t = k+rng.uniform(0,.26)
            play(t,'swap'+str(rng.integers(1,4)))
            for j in range(1,min(7,2+rng.geometric(.6))):
                t += rng.uniform(.28,.51)
                play(t,'match'+str(j))
        for i,event in enumerate(['special','nope','ice1','crate2','goal','star1',
                                  'skewer','pot','ember','serve','win','lose']):
            if 6.1*i < seconds-2:
                play(6.1*i+rng.uniform(0,1),event)
        peak = max(peak,np.max(abs(mix)))
    return db(peak**2)


def main(folder):
    issues = []
    def require(ok, desc):
        if not ok:
            issues.append(desc)
    meta = json.loads((folder/'music.json').read_text())['night']
    require(meta['seconds']==60*meta['bars']*meta['beats_per_bar']/meta['bpm']==EXPECTED['night']
            and int(meta['bars'])==meta['bars'],'music.json timing')
    names = {p.stem for p in folder.glob('*.wav')}
    require(set(EXPECTED)==names, f'WAV inventory {names ^ set(EXPECTED)}')
    peaks,levels,phones,pitches,clips = {},{},{},{},{}
    print('K120 and Kall are short-window and full-clip K-weighted levels. Phone uses filtered mono.')
    print('Hz is the spectral centroid, Mode the strongest frequency, L/R the channel correlation, ms the onset.')
    print('            dBTP  K120  Kall Phone   Hz Mode   L/R   ms     Mono band power dB, edges 110 250 500 1k 2k 4k 8k')
    for name,duration in EXPECTED.items():
        path = folder/(name+'.wav')
        with wave.open(str(path)) as src:
            require(src.getparams()[:4]==(2,2,SR,round(SR*duration)), name+' format/length')
            x = np.frombuffer(src.readframes(src.getnframes()),'<i2').reshape(-1,2)/32768.
        lufs,tp = meter(path)
        peaks[name]=tp
        require(tp < -1.5, name+' true peak')
        require(abs(x.mean())<.001, name+' DC bias')
        corr = np.corrcoef(x.T)[0,1]
        require(corr>.25, name+' mono compatibility')
        level,full,phone,bands,mode,centroid,small = spectrum(x,name=='night')
        levels[name],phones[name],pitches[name] = level,phone,mode
        onset = np.argmax(np.max(abs(x),axis=1)>.001)/SR*1000
        print(f'{name:10} {tp:5.1f} {level:5.1f} {full:5.1f} {phone:5.1f} {centroid:4.0f} {mode:4.0f} {corr:5.2f} {onset:5.2f}  ',
              ' '.join(f'{v:4.0f}' for v in bands))
        if name=='night':
            require(abs(lufs+18)<=.5,'music loudness')
            print(f'Music {lufs} LUFS  {meta}')
            step = np.abs(x[0]-x[-1]).max()
            typical = np.quantile(abs(np.diff(x,axis=0)),.999)
            require(step < typical, 'loop jump')
            seam = np.vstack((x[-4410:],x[:4410]))
            slope = np.max(abs(np.diff(seam,axis=0)))
            print(f'Loop step {step:.5f} vs 99.9th percentile {typical:.5f}, largest nearby step {slope:.5f}')
            music_levels = window(small)[::441]
            print('Handset music over 120 ms, percentiles 10 / 50 / 90', np.percentile(music_levels,[10,50,90]).round(2))
        else:
            require(onset < 4, name+' slow onset')
            require(np.max(abs(x[[0,-1]]))<=1/32768,name+' endpoint')
        clips[name] = x
    common = 'tap swap1 swap2 swap3 land1 land2 land3 land4 collect1 collect2 collect3 match1 match2'.split()
    rare = 'match6 pot win serve star3 ember'.split()
    for label,metric in [('K120',levels),('dBTP',peaks),('Handset',phones)]:
        a,b = [np.mean([metric[n] for n in group]) for group in [common,rare]]
        print(f'{label} frequent {a:.2f} rare {b:.2f} difference {b-a:.2f} dB')
        if label=='K120':
            require(6<=b-a<=10,'relative levels')
    for group,count in [('match',6),('star',3)]:
        seq = [group+str(i+1) for i in range(count)]
        require(np.all(np.diff([pitches[n] for n in seq])>0),group+' pitch order')
        require(np.all(np.diff([levels[n] for n in seq])>0),group+' level order')
    for group,count in [('swap',3),('land',4),('ice',2),('crate',2),('collect',3)]:
        variants = np.array([clips[group+str(i+1)].mean(axis=1) for i in range(count)])
        require(np.max(abs(np.corrcoef(variants)-np.eye(count)))<.94,group+' variants too similar')
    print(f'{len(names)} WAV files, highest true peak {max(peaks.values())} dBTP ({max(peaks,key=peaks.get)})')
    mixed = busy_play(clips)
    print(f'Simulated 10 min mix, sample peak {mixed:.2f} dBFS')
    require(mixed<0,'overload during simulated play')
    if issues:
        sys.exit('Review: '+', '.join(issues))
    print('Checks passed.')


if __name__=='__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
