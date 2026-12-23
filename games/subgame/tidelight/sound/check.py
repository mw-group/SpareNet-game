"""Measure the delivered WAVs, including a repeatable stress test in a mono mix."""
import json
from pathlib import Path
import re
import subprocess
import sys
import wave

import numpy as np

sys.dont_write_bytecode = True
from make import k_energy

SR = 44100
FFMPEG = '/opt/homebrew/bin/ffmpeg'
MUSIC = {'shore':45, 'run':65}
DUR = {'light':.35,'step':.12,'jump':.30,'slide':.50,'hit':.45,'splash':.8,
       'pop':.25,'gift':.9,'ready':.9,'lamp':2.6,'goal':1,'wave':2.4,'tap':.12}
NAMES = {k+(str(i+1) if n>1 else ''):s for k,s in DUR.items()
         for n in [dict(light=6,step=4,jump=2).get(k,1)] for i in range(n)}
errors = []


def require(test, message):
    if not test:
        errors.append(message)


def db(power):
    return 10*np.log10(np.maximum(1e-14, power))


def ffmpeg(path=None, mix=None):
    # Padding flushes the true peak interpolator on sub-block effects.
    source = ['-i',str(path)] if path else ['-f','f32le','-ar',str(SR),'-ac','2','-i','pipe:0']
    cmd = [FFMPEG,'-nostats','-hide_banner',*source,'-af',
           'apad=pad_dur=0.05,ebur128=peak=true:framelog=verbose','-f','null','-']
    data = None if mix is None else mix.astype('<f4',copy=False).tobytes()
    log = subprocess.run(cmd, input=data, check=True, capture_output=True).stderr.decode()
    return [float(re.findall(key+r':\s+([-\d.]+)',log)[-1]) for key in ('I','Peak','LRA')]


def read(path):
    with wave.open(str(path),'rb') as src:
        assert (src.getframerate(),src.getnchannels(),src.getsampwidth(),src.getcomptype()) == (SR,2,2,'NONE'),path
        raw = src.readframes(src.getnframes())
    return np.frombuffer(raw,dtype='<i2').astype('f').reshape(-1,2)/32768.


def loud100(x):
    p = np.r_[0.,np.cumsum(k_energy(x))]
    w = SR//10
    return db(np.max(p[w:]-p[:-w])/w)-.691


def bands(x):
    # RMS in mono, approximating the bottom octave lost on a small speaker.
    n = 2205
    y = x[:len(x)//n*n].reshape(-1,n,2).mean(2)
    f = np.fft.rfftfreq(n,1/SR)
    z = abs(np.fft.rfft(y*np.hanning(n),axis=1))**2 * (2/.375/n**2)
    edges = (0,280,700,1600,3500,7000,22051)
    return np.stack([z[:,(f>=a)&(f<b)].sum(1) for a,b in zip(edges,edges[1:])],axis=1)


def inspect(folder):
    meta = json.loads((folder/'music.json').read_text())
    assert set(meta)==set(MUSIC)
    sounds,levels = {},{}
    expected = MUSIC | NAMES
    assert set(p.stem for p in folder.glob('*.wav'))==set(expected)
    print('          sec   dBTP  K100  mono loss   mono band RMS dBFS, edges 280/700/1600/3500/7000 Hz')
    for name,d in expected.items():
        path = folder/(name+'.wav')
        x = sounds[name] = read(path)
        music = name in MUSIC
        sec = len(x)/SR
        require(abs(sec-d) <= (2 if music else 1/SR),name+' duration')
        integrated,peak,lra = ffmpeg(path)
        require(peak < -1.5,name+' true peak')
        loss = db(np.mean(x.mean(1)**2) / np.mean(x**2))
        require(loss > -4,name+' downmix loss')
        levels[name] = loud100(x)
        spectrum = db(bands(x).mean(0))
        print(f'{name:7} {sec:6.3f} {peak:6.1f} {levels[name]:5.1f} {loss:7.2f}    ',
              ' '.join(f'{v:5.1f}' for v in spectrum))
        if music:
            m = meta[name]
            assert isinstance(m['bars'],int) and m['beats_per_bar']==4
            assert m['bars']*m['beats_per_bar']*60/m['bpm']==m['seconds']==sec
            require(abs(integrated + 18) <= .5,name+' integrated loudness')
            # Compare the splice to ordinary adjacent differences on either side.
            border = np.concatenate((x[-4410:],x[:4410]))
            diff = abs(np.diff(border,axis=0))
            ratio = diff[4409].max()/np.quantile(diff,.999)
            print(f'      {integrated:.1f} LUFS, LRA {lra:.1f}, seam step {ratio:.3f} of local 99.9th percentile')
            require(ratio<1.3,name+' seam jump')
        else:
            onset = np.flatnonzero(abs(x).max(1)>max(.00012,.001*abs(x).max()))[0]/SR
            require(onset<.005,f'{name} onset {onset*1000:.1f} ms')
            require(abs(x[[0,-1]]).max()<.0001,name+' click at edge')
        require(abs(x.mean(axis=0)).max()<.001,name+' DC offset')
    freq = []
    for i in range(1,7):
        y = sounds['light'+str(i)].mean(1)
        freq.append(int(np.argmax(abs(np.fft.rfft(y,SR)))))
    print('Light pitches (Hz)',freq)
    require(np.max(abs(12*np.log2(np.array(freq)/440)-[5,7,9,12,14,17]))<.12,'light pitch')
    for family,n in (('step',4),('jump',2)):
        v = np.stack([sounds[family+str(i+1)].mean(1) for i in range(n)])
        r = np.corrcoef(v)[np.triu_indices(n,1)]
        require(max(abs(r))<.95, family+' duplicate variants')
    great = np.mean([levels[k] for k in ['lamp','wave','hit']])
    daily = np.mean([levels[k] for k in ['light1','jump1','slide','tap']])
    print(f'Great vs frequent (excluding quieter footfalls) {great-daily:.1f} dB')
    require(6 <= great-daily <= 11, 'event hierarchy')
    return sounds


def playtest(sounds):
    # Schedule one long burst per two seconds, and deliberately collide the
    # warning with a jump and light. No run-time gain or ducking is assumed.
    mix = sounds['run'].copy()

    def add(k,at):
        x = sounds[k]
        j = round(at*SR)
        mix[j:j+len(x)] += x

    for j in range(316):
        add('step'+str(1+j%4), j/5)
    for j in range(63):
        add('jump'+str(1+j%2), j+.08)
        if j%2 == 0:
            for i in range(6):
                add('light'+str(i+1),j+.08+i/6)
        if j%3==1:
            add('slide',j+.44)
    background = bands(mix)
    print('Dominant phone band vs median busy background (50 ms windows)')
    margins = {}
    for k in NAMES:
        a = bands(sounds[k])[:,1:5]
        b = np.median(background[:,1:5],axis=0)
        frame,band = np.unravel_index((a/b).argmax(),a.shape)
        margins[k] = db(a[frame,band]/b[band])
        print(f'{k} {margins[k]:+.1f}',end='   ')
    require(margins['hit']>8,'weak warning in mono')
    require(min(margins[f'light{i}'] for i in range(1,7))>2,'masked pickup in mono')
    for j in (4,18,28,42,56):
        add('hit',j+.08)
    for k,t in [('gift',8),('gift',31),('gift',52),('lamp',40),('ready',34),
                ('goal',23),('splash',12),('splash',47),('pop',26),('wave',61.6)]:
        add(k,t)
    _,peak,_ = ffmpeg(mix=mix)
    print(f'\nBusy mix true peak {peak:.1f} dBTP, clipped samples {np.sum(abs(mix)>=1)}')
    require(peak<0 and abs(mix).max()<1,'stress mix overload')


if __name__=='__main__':
    playtest(inspect(Path(sys.argv[1] if len(sys.argv)>1 else 'out')))
    if errors:
        sys.exit('Failed: '+' / '.join(errors))
    print('All delivery checks passed.')
