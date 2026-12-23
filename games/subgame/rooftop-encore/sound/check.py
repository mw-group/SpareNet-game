#!/opt/homebrew/bin/python3
"""Independent black-box tests. Reads the delivered PCM, not make.py."""
from pathlib import Path
import sys
import wave
import json
import subprocess
import re
import numpy as np

SR = 44100
B = 22050
FF = '/opt/homebrew/bin/ffmpeg'
folder = Path(sys.argv[1] if len(sys.argv)>1 else 'out')
durations = dict(skyline=80, slip=.16, good=.45, fair=.30, miss=.40,
                 count=.2, finish=2.4, star=.6, pick=.08, okay=.25, back=.2)
for family,n,d in [('press',8,.09),('perfect',3,.7),('streak',4,1.035),('cheer',2,2.2)]:
    durations.update({family+str(i+1):d for i in range(n)})


def read(key):
    with wave.open(str(folder/(key+'.wav'))) as w:
        assert (w.getnchannels(),w.getsampwidth(),w.getframerate()) == (2,2,SR)
        assert w.getnframes()==round(durations[key]*SR), key
        return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768.


def meter(y):
    # EBU R128 integrated loudness and oversampled true peak.
    assert np.max(abs(y)) < 1
    cmd = [FF,'-hide_banner','-nostats','-f','s16le','-ar',str(SR),'-ac','2',
           '-i','pipe:0','-af','apad=whole_dur=0.4,ebur128=peak=true:framelog=verbose',
           '-f','null','-']
    r = subprocess.run(cmd,input=(y*32768).astype('<i2').tobytes(),capture_output=True,check=True)
    report = r.stderr.decode()
    return [float(re.findall(label+r'\s+(-?[\d.]+)',report)[-1]) for label in ('I:', 'Peak:')]


def powerdb(v):
    return 10*np.log10(1e-14+v)


def short_level(y):
    # ITU-R BS.1770 pre-filter and RLB high pass, evaluated in the
    # frequency domain with a tail of zeroes for short clips.
    size = 1 << (len(y)+4410).bit_length()
    z = np.exp(-2j*np.pi*np.fft.rfftfreq(size))
    k = (1.53084123-2.650979995*z+1.16907908*z*z)/(1-1.663655114*z+.712595428*z*z)
    k *= (1-2*z+z*z)/(1-1.989169673*z+.989199035*z*z)
    w = np.fft.irfft(k[:,None]*np.fft.rfft(y,size,axis=0),axis=0)
    c = np.r_[0,np.cumsum(np.sum(w*w,axis=1))]
    return powerdb(np.max(c[4410:]-c[:-4410])/4410)-.691


def onsets(y):
    # Search all samples first, with no tempo, count or phase input.
    # The detector combines power rises and treble rises in adjacent
    # 12 ms windows. Nonmaximum suppression merges the layers of each hit.
    width = round(.012*SR)
    x = y.mean(axis=1)
    v = x*x+2*np.diff(x,prepend=0)**2
    c = np.r_[0,np.cumsum(np.pad(v,(width,width)))]
    flux = (c[2*width:]+c[:-2*width]-2*c[width:-width])/width
    peaks = np.where((flux[1:-1]>flux[:-2]) & (flux[1:-1]>=flux[2:]))[0]+1
    peaks = peaks[flux[peaks]>.002]
    mask = np.ones(len(flux),dtype=bool)
    out = []
    for i in peaks[np.argsort(-flux[peaks])]:
        if mask[i]:
            out.append(i)
            mask[max(0,i-2600):i+2600] = False
    return flux, np.array(out)


def analyse(y,chart):
    first = np.flatnonzero(np.any(y!=0,axis=1))[0]
    print('First nonzero PCM frame:',first,'of',len(y))
    assert first==0
    print('Section                            bars     LUFS   peak    side/mid')
    for row in chart['sections']:
        b,n = row['bar'],row['bars']
        x = y[b*4*B:(b+n)*4*B]
        l,p = meter(x)
        width = powerdb(np.mean((x[:,0]-x[:,1])**2)/np.mean((x[:,0]+x[:,1])**2))
        print(f"{row['name']:32s} {b:2d}-{b+n-1:2d}   {l:5.1f}  {p:5.1f}    {width:5.1f} dB")
    flux,peaks = onsets(y)
    loud = peaks[flux[peaks]>=flux.max()*.30]
    errors = (loud+B/2)%B-B/2
    print(f'Largest attacks above 30% maximum rise: {len(loud)}, '
          f'{np.sum(abs(errors)<.006*SR)} within 6 ms of a quarter.')
    print('Off-quarter strong accents (seconds):',np.round(loud[abs(errors)>.006*SR]/SR,4))
    eighth = max(abs((loud+B/4)%(B/2)-B/4))*1000/SR
    print('Max eighth-grid offset (ms)',round(eighth,3))
    assert eighth<6 and loud.max() < 78.01*SR and len(loud)>=100
    # Unlike peak search, this measurement is made at exact sample indices.
    # Band-pass a mono fold-down to assess the clap on small speakers.
    x = y.mean(axis=1)
    # Identify the kick by matching the high-frequency edge at the absolute
    # start of the WAV. Search +/- 10 ms at single-sample resolution. Unlike
    # the energy peak above, lag is unaffected by the beater's attack time.
    edge = np.diff(x,prepend=0)
    ref = edge[:441]
    padded = np.pad(edge,(441,0))
    at = np.arange(157)*B
    hits = np.array([np.correlate(padded[j:j+1323],ref) for j in at])
    lags = hits.argmax(axis=1)-441
    print('Matched kick lags (samples), min/max:',lags.min(),lags.max(),
          'over',len(lags),'beats. Last kick at frame',at[-1]+lags[-1])
    assert np.all(lags==0) and hits[:,441].min() > .1*np.dot(ref,ref)
    f = np.fft.rfftfreq(len(x),1/SR)
    phone = np.fft.irfft(np.fft.rfft(x)*(1+(300/(f+.01))**6)**-.5*(1+(f/6200)**6)**-.5)
    print('Bar  Beat four   onset ms   20 ms mono dBFS   rise dB   phone rise dB')
    for bar in range(40):
        j = (bar*4+3)*B
        i = j-662 + np.argmax(flux[j-662:j+662])
        def change(z):
            return powerdb(np.mean(z[j:j+882]**2)) - powerdb(np.mean(z[j-882:j]**2))
        print('%3d   %7.3fs    %+6.2f        %6.1f          %5.1f        %5.1f' %
              (bar,j/SR,(i-j)*1000/SR,powerdb(np.mean(x[j:j+882]**2)),change(x),change(phone)))
        assert abs(i-j) < .004*SR and change(x)>6 and change(phone)>5, bar
        assert powerdb(np.mean(x[j:j+882]**2)) > (-38 if bar==39 else -22)
    found = np.array([np.min(abs(peaks-j)) for j in at])
    print('Quarter positions with detected attack within 6 ms through final hit:',
          np.sum(found < .006*SR), 'of',len(at),'missing',np.where(found>=.006*SR)[0])
    assert np.all(found < .006*SR)
    end = (1+np.flatnonzero(np.any(y!=0,axis=1))[-1])/SR
    print('Freeze at',at[-1]/SR,'s. End of ring at',end,'s')
    assert 79.5<end<79.99


def gameplay(y):
    # Test a full-volume solo run. Mix in memory and measure the result,
    # including overlapping awards on the same fourth beat.
    x = y.copy()
    def event(i,key):
        z = read(key)
        x[i:i+len(z)] += z
    streaks = [7,15,23,35]
    for bar in range(2,39):
        for k in range(8):
            event(bar*4*B+round((k+1)*B/3),'press'+str(k+1))
        at = (bar*4+3)*B
        event(at,'perfect'+str(1+bar%3))
        if bar in streaks:
            event(at,'streak'+str(streaks.index(bar)+1))
            event(at,'cheer'+str(1+int(bar>16)))
    l,p = meter(x)
    print('Simulated clean run:',l,'LUFS,',p,'dBTP')
    assert p < -1.5


def main():
    chart = json.loads((folder/'skyline.map.json').read_text())
    meta = json.loads((folder/'music.json').read_text())['skyline']
    for obj in [meta,chart]:
        assert (obj['bpm'],obj['beatsPerBar'],obj['bars'])==(120,4,40)
    assert meta['seconds']==80 and not meta['loop']
    bars = []
    for s in chart['sections']:
        bars.extend(range(s['bar'],s['bar']+s['bars']))
        assert 1<=s['energy']<=5 and s['feel'] and s['name']
    assert bars==list(range(40))
    hits = [a['beat'] for a in chart['accents']]
    assert hits==sorted(set(hits)) and all(0<=h<160 and h*2==int(h*2) for h in hits)
    assert max(np.bincount(np.array(hits,dtype=int)//4))<=2
    assert all(1<=a['weight']<=3 and a['what'] for a in chart['accents'])
    y = read('skyline')
    analyse(y,chart)
    levels = {}
    print('File       seconds   first > -65 dB (ms)   LUFS-I*    dBTP   K/100ms')
    for name in sorted(durations):
        x = read(name)
        i = np.flatnonzero(abs(x).max(axis=1)>10**(-65/20))[0]
        l,p = meter(x)
        levels[name] = short_level(x) if name!='skyline' else l
        print(f'{name:10s} {len(x)/SR:7.3f}      {1000*i/SR:6.3f}          {l:6.1f}  {p:6.1f}    {levels[name]:6.1f}')
        assert p < -1.5 and np.all(x[-1]==0) and i<SR*.001, name
        assert np.max(abs(x[0]))<.002 and np.any(x[:,0]!=x[:,1]), name
        if name=='skyline':
            assert abs(l+18)<.35
    print('* Zero padded to 400 ms minimum. K/100ms = maximum K-weighted level over 100 ms (song shows integrated).')
    frequent = [v for k,v in levels.items() if k.startswith(('perfect','press','good','fair'))]
    rare = [v for k,v in levels.items() if k.startswith(('finish','streak','cheer'))]
    gap = np.mean(rare)-np.mean(frequent)
    print('Mean rare minus frequent:',round(gap,2),'dB')
    assert 7<gap<9
    notes = [int(np.argmax(abs(np.fft.rfft(read('press'+str(i)).mean(1)[200:],SR)))) for i in range(1,9)]
    print('Press fundamentals (Hz):',notes)
    assert min(np.diff(notes))>0
    assert min(np.diff([levels['streak'+str(i)] for i in range(1,5)]))>0
    gameplay(y)
    print('Passed:',len(durations),'stereo PCM16 files, 44.1 kHz, plus both JSON maps.')


if __name__=='__main__':
    main()
