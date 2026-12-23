#!/opt/homebrew/bin/python3
"""Audit the delivered files, independently of the synthesizer."""
import json
import re
import subprocess
import sys
import wave
from pathlib import Path
import numpy as np

root = Path(sys.argv[1] if len(sys.argv)>1 else 'out')
sr = 44100
ffmpeg = '/opt/homebrew/bin/ffmpeg'
durations = dict(attic=50,roof=80,tap=.12,no=.3,build=.45,upgrade=.9,sell=.6,
                 wet=.8,gate=.5,shower=2.2,thunder=2.4,meow=.6,win=3.2,lose=2.8)
groups = dict(hit=(4,.12),heat=(2,.6),blow=(2,.7),dry=(4,.25),coin=(3,.35))
for prefix,(count,seconds) in groups.items():
    durations.update({prefix+str(j+1):seconds for j in range(count)})

issues = []
def require(ok, label):
    if not ok: issues.append(label)

def db(power):
    return 10*np.log10(np.maximum(1e-16,power))

def meter(path):
    # EBU R128 with 4x oversampling. Only use integrated LUFS for music.
    log = subprocess.run([ffmpeg,'-nostats','-hide_banner','-i',str(path),
                          '-af','ebur128=peak=true','-f','null','-'],
                         capture_output=True,text=True,check=True).stderr.split('Summary:')[-1]
    return [float(re.search(key+r':\s+([-\d.]+)',log)[1]) for key in ('I','Peak','LRA')]

def read(name):
    with wave.open(str(root/(name+'.wav')),'rb') as w:
        require(w.getparams()[:3]==(2,2,sr) and w.getcomptype()=='NONE',name+' format')
        require(w.getnframes()==round(sr*durations[name]),name+' length')
        return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768.

def analysis(x):
    # K-weight the whole clip without a 400 ms gate. Use both channels for
    # level comparisons. Fold down and band-limit for a small speaker proxy.
    f = np.fft.rfftfreq(len(x),1/sr)
    z = np.exp(-2j*np.pi*f/sr)
    k = np.ones_like(f)
    for b0,b1,b2,a1,a2 in [(1.53084123,-2.650979995,1.16907908,-1.66365511,.71259543),
                             (1,-2,1,-1.98916967,.98919904)]:
        k *= abs((b0+b1*z+b2*z*z)/(1+a1*z+a2*z*z))
    spec = np.fft.rfft(x.T,axis=-1)*k
    weighted = np.fft.irfft(spec,len(x))
    m = np.mean(spec,axis=0)
    power = abs(m)**2
    response = 1/(1+(280/np.maximum(f,1))**6)/(1+(f/6800)**6)
    phone = np.fft.irfft(m*np.sqrt(response),len(x))
    stereo = db(2*np.sum(power)/np.sum(abs(spec)**2))
    treble = db(np.sum(power[f>3200])/np.sum(power))
    return np.sum(weighted**2,axis=0),2*phone**2,stereo,treble

def blocks(y,ms):
    n = round(ms*sr/1000)
    return db(y[:len(y)//n*n].reshape(-1,n).mean(axis=1))-.691

def level(y):
    return db(np.mean(y))-.691

def inspect():
    info = json.loads((root/'music.json').read_text())
    require(set(info)=={'attic','roof'},'metadata keys')
    require({p.stem for p in root.glob('*.wav')}==set(durations),'file list')
    levels = {}
    print('All levels in dB. K = ungated K-weighted level. Mono, phone and >3k = relative losses.')
    print('asset      sec    dBTP      K  max50    mono  phone    >3k   onset ms')
    for name,d in durations.items():
        music = name in info
        x = read(name)
        lufs,peak,lra = meter(root/(name+'.wav'))
        require(peak < -1.5,name+' true peak')
        e,phone,mono,treble = analysis(x)
        v = levels[name] = level(e)
        onset = np.argmax(np.max(abs(x),axis=1)>np.max(abs(x))*.012)*1000/sr
        top = max(blocks(e,50))
        print(f'{name:9} {d:5.2f} {peak:7.1f} {v:6.1f} {top:6.1f} {mono:7.2f} {level(phone)-v:6.1f} {treble:6.1f} {onset:7.2f}')
        require(mono> -3,name+' mono compatibility')
        require(v> -40,name+' silent or faint')
        require(onset<10,name+' delayed onset')
        if music:
            a = info[name]
            require(int(a['bars'])==a['bars'] and abs(60*a['bars']*a['beats_per_bar']/a['bpm']-a['seconds'])<1e-8
                    and a['seconds']==len(x)/sr,name+' loop grid')
            require(abs(lufs+18)<.6,name+' integrated loudness')
            diff = np.diff(np.concatenate((x[-2205:],x[:2205])),axis=0)
            jump = np.max(abs(diff[2204]))/np.sqrt(np.mean(diff**2))
            require(jump<5,name+' seam outlier')
            bar = blocks(e,d*1000/a['bars'])
            print(f'  {lufs:.1f} LUFS, LRA {lra:.1f}, seam step/local RMS step {jump:.2f}, bar levels')
            print('  '+' '.join(f'{a:.1f}' for a in bar))
        else:
            require(np.max(abs(x[[0,-1]]))<.0001,name+' unmuted edge')
            require(np.max(abs(x[:24]))<.13 and np.max(abs(x[-24:]))<.014,name+' abrupt cutoff')
    common = [levels[key] for key in levels if key[:-1] in groups]
    rare = [levels[key] for key in ('win','lose','thunder','shower','wet')]
    gap = np.mean(rare)-np.mean(common)
    print(f'Mean frequent to rare gap {gap:.2f} dB')
    require(6.5<gap<9.5,'frequency hierarchy')
    for prefix,(count,_) in groups.items():
        names = [prefix+str(i+1) for i in range(count)]
        corr = np.corrcoef([read(n).mean(axis=1) for n in names])
        require(np.max(np.abs(corr-np.eye(count)))<.95,prefix+' repeated takes')
        require(np.ptp([levels[n] for n in names])<2,prefix+' inconsistent levels')

def stress():
    # Ten seconds of simultaneous peak traffic, with deliberate timing jitter.
    # No automatic gain reduction. Compare warning energy against the same mix.
    rng = np.random.default_rng(3190)
    music = read('roof')[14*sr:24*sr]
    bed = np.zeros_like(music)
    for prefix,rate in dict(hit=10,heat=2,dry=4,coin=3,blow=.5).items():
        takes = [read(prefix+str(j+1)) for j in range(groups[prefix][0])]
        for i in range(round(10*rate)):
            at = round(sr*(i+rng.uniform(.02,.74))/rate)
            sample = takes[rng.integers(len(takes))]
            n = min(len(sample),len(bed)-at)
            bed[at:at+n] += sample[:n]
    print('Peak traffic, ungated K levels and unattenuated sample peak')
    for desc,x in [('music',music),('effects',bed),('both',music+bed)]:
        e,ph,_,_ = analysis(x)
        print(f'  {desc:9} stereo {level(e):.1f}  phone {level(ph):.1f}  peak {db(np.max(x*x)):.1f}')
    # The first 100 ms are particularly important for the two mistake cues.
    background = analysis(music+bed)[1]
    for name in ['no','wet','shower','thunder','meow']:
        cue = analysis(read(name))[1]
        snr = blocks(cue,100) - np.median(blocks(background,100))
        print(f'  {name:9} phone vs busy mix, first 100 ms {snr[0]:+.1f}, best 100 ms {max(snr):+.1f} dB')

def long_mix():
    # A stress test, not a playback prescription. Run all five repeated
    # families at their maximum rates for ten minutes. Add occasional events.
    rng = np.random.default_rng(2305)
    takes = {name:read(name) for name in durations if name!='attic'}
    queue = []
    for family,rate in dict(hit=10,heat=2,dry=4,coin=3,blow=.5).items():
        for i in range(round(600*rate)):
            name = family+str(rng.integers(1,groups[family][0]+1))
            queue.append((round((i+rng.uniform(.01,.99))*sr/rate),name))
    for name,step in dict(shower=30,meow=20,thunder=180,wet=49,gate=35,
                          tap=3,no=59,build=21,upgrade=38,sell=55).items():
        for t in range(step,600,step):
            queue.append((round((t+rng.uniform(-.25,.25))*sr),name))
    queue.append((round(596.8*sr),'win'))
    queue.sort(reverse=True)
    # Keep float headroom and carry pending tails across ten-second chunks.
    buf = np.zeros((14*sr,2))
    peak = 0
    clipped = 0
    # Verify intersample peaks of the sum in float, before any output limiter.
    ff = subprocess.Popen([ffmpeg,'-nostats','-hide_banner','-loglevel','info',
                           '-f','f32le','-ar',str(sr),'-ac','2','-i','pipe:0',
                           '-af','ebur128=peak=true:framelog=verbose','-f','null','-'],
                          stdin=subprocess.PIPE,stderr=subprocess.PIPE)
    for i in range(60):
        start = i*10*sr
        index = start%len(takes['roof'])
        buf[:10*sr] += takes['roof'][index:index+10*sr]
        while queue and queue[-1][0]<start+10*sr:
            at,key = queue.pop()
            clip = takes[key]
            buf[at-start:at-start+len(clip)] += clip
        chunk = buf[:10*sr]
        ff.stdin.write(chunk.astype('<f4').tobytes())
        peak = max(peak,np.max(np.abs(chunk)))
        clipped += np.count_nonzero(np.max(abs(chunk),axis=1)>=1)
        buf[:4*sr] = buf[10*sr:]
        buf[4*sr:] = 0
    ff.stdin.close()
    summary = ff.stderr.read().decode().split('Summary:')[-1]
    ff.stderr.close()
    if ff.wait(): raise RuntimeError(summary)
    true_peak = float(re.search(r'Peak:\s+([-\d.]+)',summary)[1])
    print(f'Ten minutes at peak traffic with unity gains: {db(peak**2):+.2f} dBFS sample peak, {clipped} frames at or above full scale.')
    print(f'Mix true peak {true_peak:+.1f} dBTP at unity, {true_peak-3:+.1f} dBTP with 3 dB of master headroom.')
    require(true_peak-3 < -1.5,'stress mix with 3 dB headroom')

if __name__=='__main__':
    inspect()
    stress()
    long_mix()
    if issues: raise SystemExit('Review '+', '.join(issues))
    print('Passed format, duration, level, variation and boundary checks for',len(durations),'assets.')
