#!/opt/homebrew/bin/python3
"""Check the delivered PCM, independent of the score. Pass a folder or use out."""
import json
import re
import subprocess
import sys
import wave
from pathlib import Path
import numpy as np

folder = Path(sys.argv[1] if len(sys.argv)>1 else 'out')
rate = 44100
lengths = dict(morning=75, tap=.12, nope=.25, fall=.7, wake=.6, swap=.2,
               star=.7, win=2.4, lose=1.8)
for group, count, length in [('shoot',3,.25),('stick',3,.15),('bounce',2,.12),
                              ('dye',2,.4),('pop',4,.18)]:
    lengths.update({group+str(i+1): length for i in range(count)})
frequent = [name for name in lengths if name.startswith(('tap','stick','bounce','pop','shoot'))]
rare = ['win','fall']
issues = []


def require(ok, msg):
    if not ok:
        issues.append(msg)


def scan(filename):
    result = subprocess.run(['/opt/homebrew/bin/ffmpeg','-hide_banner','-nostats',
        '-i',str(filename),'-af','ebur128=peak=true','-f','null','-'],
        capture_output=True, check=True, text=True)
    summary = result.stderr.split('Summary:')[-1]
    return tuple(float(re.search(k+r':\s*([-+.0-9]+)',summary)[1]) for k in ('I','Peak','LRA'))


def power(x):
    return 10*np.log10(max(np.mean(x*x),1e-14))


def kpower(y):
    # Ungated sum of stereo channel powers. Useful below the 400 ms LUFS window.
    z = np.exp(-2j*np.pi*np.fft.rfftfreq(len(y)))
    k = (1-z)**2 * (1.53084123-2.65098*z+1.16907908*z*z)
    k /= (1-1.989169674*z+.989199036*z*z)*(1-1.66365511*z+.712595428*z*z)
    w = np.fft.irfft(k[:,None]*np.fft.rfft(y,axis=0),len(y),axis=0)
    return (w*w).sum(axis=1)


def kd(p):
    return -.691+10*np.log10(max(np.mean(p),1e-14))


def loudest(p, width=.05):
    n = round(rate*width)
    cs = np.cumsum(np.r_[0.,p])
    return kd(np.max(cs[n:]-cs[:-n])/n)


def bands(y, splits):
    ps = abs(np.fft.rfft(y))**2
    bins = np.searchsorted(np.fft.rfftfreq(len(y),1/rate),splits)
    return 10*np.log10(np.maximum(np.add.reduceat(ps,np.r_[0,bins])/ps.sum(),1e-12))


def phone(y):
    # A deliberately simple mono phone proxy, with a smooth roll-off.
    f = np.fft.rfftfreq(len(y),1/rate)
    h = np.sqrt(1/(1+(340/np.maximum(f,1))**6)/(1+(f/7000)**6))
    return np.fft.irfft(h*np.fft.rfft(y.mean(axis=1)),len(y))


def pitch(y):
    # Dominant partial in short successive windows, not a pitch tracker.
    return [round(rate*np.argmax(abs(np.fft.rfft(a*np.hanning(len(a)),4096)))/4096)
            for a in np.array_split(y[:min(len(y),rate//2)],8)]


def masking(samples):
    # Compare events with different points in the music on a mono phone.
    # Use the strongest 1/3-octave contrast in each 30 ms frame. Discard
    # differences too quiet to help identification. This isn't a listening test.
    width = 1323
    def analyse(y):
        y = phone(y)
        frames = np.lib.stride_tricks.sliding_window_view(y,width)[::441]
        windowed = np.fft.rfft(frames*np.hanning(width),axis=1)
        edges = np.searchsorted(np.fft.rfftfreq(width,1/rate), 315*2**(np.arange(15)/3))
        powers = np.add.reduceat(abs(windowed)**2,edges,axis=1)[:,:-1]
        return 10*np.log10(1e-12 + powers*5.333/width**2)
    music = analyse(samples['morning'])
    print('Phone masking proxy, 10th percentile and median of best 30 ms contrast (dB)')
    for name in ['tap','nope','shoot1','stick1','bounce1','swap','pop1','dye1','wake','fall','star']:
        event = analyse(samples[name])
        offsets = np.arange(0,len(music)-len(event),13)
        backing = music[offsets[:,None]+np.arange(len(event))]
        margin = event[None,:,:]-np.maximum(backing,-52)
        print('%9s %5.1f %5.1f'%(name,*np.percentile(margin.max(axis=(1,2)),[10,50])))


def check():
    meta = json.loads((folder/'music.json').read_text())['morning']
    require(meta['bars']%1==0 and meta['beats_per_bar']%1==0 and
            meta['bars']*meta['beats_per_bar']*60/meta['tempo']==meta['seconds']==75, 'tempo')
    require({p.stem for p in folder.glob('*.wav')}==set(lengths),'wav inventory')
    samples, levels, short, portable = {}, {}, {}, {}
    print('file       sec  truePk  K avg K50max    RMS  monoΔ phoneΔ  first ms  end5ms   >4k')
    for name,d in lengths.items():
        path = folder/(name+'.wav')
        with wave.open(str(path),'rb') as wav:
            assert wav.getparams()[:4] == (2,2,rate,round(d*rate)), name
            y = np.frombuffer(wav.readframes(wav.getnframes()),'<i2').reshape(-1,2)/32768.
        samples[name] = y
        luv, peak, lra = scan(path)
        m = y.mean(axis=1)
        p = kpower(y)
        rms = power(y)
        portable[name] = power(phone(y))
        mono = power(m)-rms
        levels[name] = kd(p)
        short[name] = loudest(p)
        start = np.flatnonzero(abs(y).max(axis=1)>.001)[0]*1000/rate
        end = power(y[-221:])
        high = bands(m,[4000])[-1]
        print(f'{name:9} {d:5.2f} {peak:6.1f} {kd(p):6.1f} {short[name]:6.1f} {rms:6.1f} {mono:6.1f} {portable[name]-rms:6.1f} {start:8.2f} {end:8.1f} {high:6.1f}')
        require(peak < -1.5, name+' true peak')
        require(-2 < mono < 0,name+' mono compatibility or identical channels')
        require(portable[name]-rms > -6, name+' weak on phone')
        if name=='morning':
            print(f'Music {luv:.1f} LUFS, range {lra:.1f} LU')
            require(abs(luv+18)<.5, 'music loudness')
            edges = np.diff(np.vstack([y[-2:],y[:2]]),axis=0)
            diff = abs(np.diff(y,axis=0))
            jump = abs(edges[1]).max()
            print('Loop step %.6f, ordinary 99.9%% step %.6f'%(jump,np.quantile(diff,.999)))
            require(jump<=np.quantile(diff,.999), 'loop seam')
            print('Music energy shares in dB, split at 160, 340, 900, 2000, 4500, 8500 Hz')
            for i,section in enumerate(np.array_split(m,4)):
                print(i+1, bands(section,[160,340,900,2000,4500,8500]).round(1))
            bars = np.array([kd(a) for a in np.array_split(p,meta['bars'])])
            print('Bar levels',bars.round(1))
            require(np.ptp(bars)<6, 'large bar level range')
        else:
            require(start<2.5, name+' onset')
            require(end<-57 and abs(y[[0,-1]]).max()<.0001,name+' effect edges')
    for group in (levels, short, portable):
        gap = np.mean([group[n] for n in rare])-np.mean([group[n] for n in frequent])
        print('Rare minus frequent, %s %.2f dB'%('K avg' if group is levels else
              'K 50ms' if group is short else 'phone RMS',gap))
        if group is levels or group is portable:
            require(6<gap<10, 'level gap')
    print('Dominant partials, Hz')
    for name in ('shoot1','stick1','bounce1','tap','swap','nope','dye1','wake','pop1','pop2','pop3','pop4'):
        print(name,pitch(phone(samples[name])))
    pops = [samples['pop'+str(i)] for i in range(1,5)]
    peaks = [pitch(phone(x))[0] for x in pops]
    require(np.all(np.diff(peaks)>0),'pop order')
    train = np.zeros((round(1.08*rate),2))
    for i in range(10):
        off = i*4410
        x = pops[i%4]
        train[off:off+len(x)] += x
    valley = np.mean([power(train[i*4410:i*4410+1102])-power(train[i*4410+3308:(i+1)*4410])
                      for i in range(10)])
    print('10/s pop train %.2f K avg, %.1f dB between attacks and gaps'%(kd(kpower(train)),valley))
    require(valley>12,'pops run together')
    masking(samples)
    if issues:
        raise SystemExit('Review '+', '.join(issues))
    print('Passed',len(samples),'files')


if __name__ == '__main__':
    check()
