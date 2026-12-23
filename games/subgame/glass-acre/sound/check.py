#!/opt/homebrew/bin/python3
"""Independent checks on the delivered PCM. Usage: python3 check.py [folder]."""
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

SR = 44100
FFMPEG = '/opt/homebrew/bin/ffmpeg'
SCORES = dict(day=120,night=90)
LOOPS = dict(earth=3,sand=3,stone=3,water=4,rain=8)
SHOTS = dict(tap=.12,no=.25,back=.35,new=1.8,page=.3,evening=1.4)
FAMILIES = dict(dig=(4,.3),seed=(4,.18),sprout=(4,.35),build=(2,.7),came=(3,.8))
for stem,(count,duration) in FAMILIES.items():
    SHOTS.update({stem+str(i+1):duration for i in range(count)})


def db(power):
    return 10*np.log10(np.maximum(power,1e-18))


def meter(path, mix=None):
    # Integrated LUFS does not exist for events shorter than the 400 ms gate.
    source = ['-i',str(path)] if mix is None else ['-f','f32le','-ar',str(SR),'-ac','2','-i','pipe:0']
    log = subprocess.run([FFMPEG,'-hide_banner','-nostats',*source,
                          '-af','ebur128=peak=true:framelog=verbose','-f','null','-'],
                         input=None if mix is None else mix.astype('<f4').tobytes(),
                         check=True,capture_output=True).stderr.decode()
    return tuple(float(re.search(key+r':\s+([-0-9.]+)',log).group(1))
                 for key in ('I','LRA','Peak'))


def read(path,duration):
    with wave.open(str(path),'rb') as f:
        params = f.getparams()
        assert params[:4] == (2,2,SR,round(SR*duration)), (path,params)
        assert params.comptype == 'NONE'
        return np.frombuffer(f.readframes(params.nframes),'<i2').reshape(-1,2).astype('f')/32768


def inspect(x):
    # 100 ms sliding K power using the standard's two biquads.
    n = len(x)
    f = np.fft.rfftfreq(n,1/SR)
    z = np.exp(-2j*np.pi*f/SR)
    k = ((1.53084123005-2.65097999515*z+1.16907907992*z*z) /
         (1-1.66365511326*z+.71259542807*z*z) * (1-z)**2 /
         (1-1.98916967363*z+.98919903579*z*z))
    power = np.zeros(n)
    for channel in x.T:
        power += np.fft.irfft(np.fft.rfft(channel)*k,n)**2
    cumulative = np.r_[0,power.cumsum()]
    windows = (cumulative[4410::441]-cumulative[:-4410:441])/4410
    short = db(windows)-.691
    # A deliberately simple small speaker proxy with a mono sum and band limits.
    spec = abs(np.fft.rfft(x.mean(axis=1)))**2
    phone = 1/((1+(320/np.maximum(1,f))**4)*(1+(f/6800)**6))
    loss = db(np.sum(spec*phone)/np.sum(spec))
    center = np.average(f,weights=spec)
    bands = [db(spec[(f>=lo)&(f<hi)].sum()/spec.sum()) for lo,hi in
             [(0,165),(165,400),(400,1000),(1000,2500),(2500,6000),(6000,22050)]]
    side = db(np.mean((x[:,0]-x[:,1])**2)/np.mean((x[:,0]+x[:,1])**2))
    mono = db(np.mean(x.mean(axis=1)**2)/np.mean(x*x))
    return short,loss,center,bands,side,mono


def bands_50ms(x):
    # Approximate midrange masking using mono half-octave bands. This estimates
    # whether the cue has room in the mix, not whether a listener recognises it.
    w = x.mean(axis=1)
    w = np.pad(w,(0,(-len(w))%2205)).reshape(-1,2205)
    power = abs(np.fft.rfft(w*np.hanning(2205)))**2
    limits = np.round(320*2**(np.arange(10)/2)/20).astype(int)
    return np.stack([power[:,i:j].sum(1) for i,j in zip(limits,limits[1:])],axis=1)


def session(folder, title):
    def load(key):
        return read(folder/(key+'.wav'),(SCORES|LOOPS|SHOTS)[key])

    mix = load(title)
    mix += np.resize(load('rain'),mix.shape)
    # Compare the two warning knocks and new guest theme to many possible
    # backgrounds. Ignore cue bands more than 16 dB below its strongest band.
    background = bands_50ms(mix)
    for name in ['no','new']:
        cue = bands_50ms(load(name))
        margins = []
        for i in range(0,len(background)-len(cue),7):
            over = db(cue)-db(background[i:i+len(cue)])
            margins.append(over[cue>.025*cue.max()].max())
        print(f'{title} + rain, {name} strongest band margin in 90% of placements '
              f'{np.percentile(margins,10):.1f} dB')
    def overlay(when, sound):
        i = round(when*SR)
        mix[i:i+len(sound)] += sound

    shots = {k:load(k) for k in SHOTS}
    for t in range(0,SCORES[title]-29,30):
        for i,key in enumerate(['earth','sand','stone','water']):
            overlay(t+4*i,shots['tap'])
            overlay(t+4*i+.12,load(key))
        for i in range(15):
            overlay(t+16.2+i/3,shots['dig'+str(1+i%4)])
        for i in range(28):
            overlay(t+21.3+i/6,shots['seed'+str(1+i%4)])
        for dt,key in [(23.34,'sprout2'),(25.2,'sprout4'),(26.1,'no'),(26.7,'back'),
                       (27.25,'build2'),(28,'new' if t==0 else 'came1')]:
            overlay(t+dt,shots[key])
    lu,lra,tp = meter(None,mix)
    print(f'{title} test session {lu:.1f} LUFS, range {lra:.1f} LU, peak {tp:.1f} dBTP')
    return tp


def main(folder):
    manifest = json.loads((folder/'music.json').read_text())
    required = SCORES | LOOPS | SHOTS
    issues = []
    def require(test, msg):
        if not test:
            issues.append(msg)
    require(set(manifest)==set(SCORES),'Music manifest names')
    require({p.stem for p in folder.glob('*.wav')}==set(required),'WAV set')
    results = {}
    variants = {}
    print('Name        LUFS  dBTP  LU100  phone   Hz   Mid/side*    Bands below 165/400/1k/2.5k/6k/22k in dB   Boundary')
    for name,seconds in required.items():
        path = folder/(name+'.wav')
        x = read(path,seconds)
        lu,lra,tp = meter(path)
        short,loss,center,bands,side,mono = inspect(x)
        results[name] = lu if name in LOOPS else max(short)
        require(tp < -1.5,name+' true peak')
        require(mono > -2 and side > -46,name+' stereo or mono compatibility')
        require(loss > -9,name+' phone loss')
        if name in SCORES:
            m = manifest[name]
            require(m['bars']%1==0 and m['beats_per_bar']%1==0 and
                    seconds==m['seconds']==m['bars']*m['beats_per_bar']*60/m['bpm'], name+' tempo')
            require(abs(lu+18)<=.5,name+' loudness')
        if name in SHOTS:
            first = np.flatnonzero((abs(x)>.0005).any(axis=1))[0]*1000/SR
            end = db(np.max(abs(x[-1]))**2)
            extra = f'on {first:4.2f} ms  end {end:.0f} dB'
            require(first <= 4 and end < -78,name+' edge')
            stem = name.rstrip('1234')
            if stem in FAMILIES:
                variants.setdefault(stem,[]).append(x.mean(axis=1))
        else:
            # The derivative across the join should be typical of the actual loop.
            dx = np.diff(x,axis=0)
            jump = np.max(abs(x[0]-x[-1]))
            ratio = jump/np.sqrt(np.mean(dx*dx))
            edge = db(np.max(abs(x[[0,-1]]))**2)
            extra = f'join {ratio:.2f}x  edge {edge:.0f} dB'
            require(ratio < 4 and jump<np.percentile(abs(dx),99.99),name+' join')
            if name in SCORES:
                extra += f'  LRA {lra:.1f}'
            else:
                crest = max(short)-lu
                extra += f'  max accent {crest:.1f}'
                require(crest<5,name+' recurring accent')
        integrated = f'{lu:5.1f}' if seconds>=.4 else '   --'
        print(f'{name:10} {integrated} {tp:5.1f} {max(short):6.1f} {loss:6.1f} {center:5.0f}'
              f' {side:7.1f}     '+''.join(f'{b:6.1f}' for b in bands)+'   '+extra)
    print('* Side level relative to mid. Phone column estimates loss after a 320 Hz to 6.8 kHz filter.')
    for stem, takes in variants.items():
        corr = np.max(abs(np.corrcoef(takes)-np.eye(len(takes))))
        print(f'{stem} max correlation {corr:.3f}',end='    ')
        require(corr<.88,stem+' variants too similar')
    regular = [v for k,v in results.items() if k.rstrip('1234') in
               ('tap','dig','seed','sprout','earth','sand','stone','water')]
    gap = results['new']-np.mean(regular)
    print(f'\nNew guest above frequent effects by {gap:.1f} dB (100 ms maximum, integrated for beds).')
    require(6<=gap<=10,'effect level gap')
    for title in SCORES:
        require(session(folder,title)<0,title+' test mix overload')
    if issues:
        raise SystemExit('Review '+', '.join(issues))
    print(f'Passed {len(required)} files and music.json')


if __name__=='__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
