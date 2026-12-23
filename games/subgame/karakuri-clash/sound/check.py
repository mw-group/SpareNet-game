"""Repeatable delivery checks. Run with the same optional folder as make.py."""
import json
from pathlib import Path
import re
import subprocess
import sys
import wave

import numpy as np

SR = 44100
DURATIONS = {
    'tap':120,'swing3':180,'whoosh2':350,'light4':180,'heavy3':300,'big2':500,
    'guard3':200,'jump2':200,'land2':200,'dash':250,'grab':280,'slam':700,
    'shot2':450,'burst':800,'super':1300,'gong':1800,'ko':1600,'clap':600,
    'win':2200,'lose':1600
}
FFMPEG = '/opt/homebrew/bin/ffmpeg'
failures = []


def test(ok,message):
    if not ok:
        failures.append(message)


def decibels(a):
    return 10*np.log10(np.maximum(a,1.e-15))


def read(path):
    with wave.open(str(path),'rb') as w:
        assert (w.getframerate(),w.getnchannels(),w.getsampwidth(),w.getcomptype()) == (SR,2,2,'NONE'), path
        return np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').reshape(-1,2)/32768.


def meter(path):
    cmd = [FFMPEG,'-hide_banner','-nostats','-i',str(path),'-af','ebur128=peak=true',
           '-f','null','-']
    summary = subprocess.run(cmd,check=True,capture_output=True,text=True).stderr.split('Summary:')[-1]
    def number(key):
        return float(re.search(key+r':\s+([-+\d.]+)',summary)[1])
    tp = number('Peak')
    test(tp < -1.5,f'{path.stem} over true peak limit, {tp}')
    return tp,number('I'),number('LRA')


def duration_table():
    expected = {}
    for label,ms in DURATIONS.items():
        if label[-1].isdigit():
            for i in range(1,int(label[-1])+1):
                expected[label[:-1]+str(i)] = ms
        else:
            expected[label] = ms
    return expected


def scan(x):
    # K-weighted power in sliding 100 ms windows. FFmpeg's 400 ms gating
    # blocks would discard the shortest cues entirely.
    n = len(x)
    size = 1 << n.bit_length()
    f = np.fft.rfftfreq(size,1/SR)
    w = np.exp(-2j*np.pi*f/SR)
    b1 = np.polyval([1.16907908,-2.65097999,1.53084123],w)
    a1 = np.polyval([.71259543,-1.66365511,1],w)
    a2 = np.polyval([.98919904,-1.98916967,1],w)
    k = b1*(1-w)**2/(a1*a2)
    y = np.fft.rfft(x,n=size,axis=0)
    def levels(s):
        energy = (np.fft.irfft(s,axis=0)[:n]**2).sum(axis=1)
        sums = np.cumsum(np.r_[0,energy])
        m = SR//10
        return decibels((sums[m::441]-sums[:-m:441])/m)-.691
    full = levels(y*k[:,None])
    # Approximate a single small speaker by a 350 Hz to 7 kHz passband.
    phone = 1/np.sqrt((1+(350/np.maximum(f,1))**6)*(1+(f/7000)**6))
    narrow = levels(y.mean(axis=1,keepdims=True)*(k*phone*np.sqrt(2))[:,None])
    return full,narrow


def attack_band(x):
    """20 ms mono power where the wood cracks and guard transients sit."""
    mono = x.mean(axis=1)
    n = SR//50
    windows = mono[:len(mono)//n*n].reshape(-1,n)
    spec = np.fft.rfft(windows,axis=1)
    return decibels(2*np.sum(np.abs(spec[:,37:110])**2,axis=1)/n**2)


def signature(x):
    # Relative energy by time and frequency. This measures acoustic contrast,
    # and cannot certify that a listener will identify a sound in a fight.
    mono = x.mean(axis=1)
    buf = np.pad(mono,(0,(-len(mono))%441)).reshape(-1,441)
    power = np.abs(np.fft.rfft(buf*np.hanning(441),n=1024))**2
    f = np.fft.rfftfreq(1024,1/SR)
    edges = [0,170,340,680,1360,2700,5400,11000,22051]
    bins = np.array([power[:,(f>=a)&(f<b)].sum(axis=1) for a,b in zip(edges,edges[1:])])
    bands = bins.sum(axis=1)
    bins = np.pad(bins,((0,0),(0,220-len(buf))))
    sig = np.sqrt(bins.reshape(8,110,2).sum(axis=2)/bands.sum())
    return sig,100*bands/bands.sum()


def music(folder,name,meta):
    path = folder/(name+'.wav')
    x = read(path)
    tp,lu,lra = meter(path)
    secs = meta['beats_per_bar']*meta['bars']*60/meta['tempo']
    test(isinstance(meta['bars'],int) and abs(secs-meta['seconds'])<1e-9
         and abs(secs*SR-len(x))<1e-5,name+' invalid loop metadata')
    test(abs(secs-{'song':55,'battle':70}[name])<=2,name+' length')
    test(abs(lu+18)<.6,name+' integrated loudness')
    # Compare the wrap step against ordinary internal steps, including downbeats.
    diff = np.abs(np.diff(x,axis=0))
    join = np.max(np.abs(x[0]-x[-1]))
    p99 = np.quantile(diff,.999)
    test(join<1.5*p99,name+' unusual seam')
    test(np.max(np.abs(x[[0,-1]]))<.025,name+' loud cold start')
    stereo = decibels(np.mean((x[:,0]-x[:,1])**2)/np.mean((x[:,0]+x[:,1])**2))
    full,phone = scan(x)
    print(f'{name}: {len(x)} frames, {secs:.6f}s, {lu} LUFS, {tp} dBTP, {lra} LU range, side/mid {stereo:.1f} dB')
    print(f'  seam step {join:.5f} vs 99.9th percentile {p99:.5f}, 100ms median {np.median(full):.1f}, phone {np.median(phone):.1f}')
    print('  4-bar sections, stereo RMS (dBFS)    % power in octave bands starting below 170 Hz')
    for i,bars in enumerate(np.array_split(x,meta['bars']//4)):
        # Average non-overlapping excerpts across the section.
        band = np.mean([signature(a)[1] for a in np.array_split(bars,5)],axis=0)
        print(f'  {1+i*4:2d}    {decibels(np.mean(bars**2)):5.1f}    '+''.join(f'{b:6.1f}' for b in band))
    return np.median(phone),attack_band(x),tp


def main(folder):
    info = json.loads((folder/'music.json').read_text())
    expected = duration_table()
    test(set(info)=={'song','battle'},'music.json keys')
    test({f.stem for f in folder.glob('*.wav')}==set(info)|set(expected),'WAV inventory')
    _,_,menu_tp = music(folder,'song',info['song'])
    backing,battle_attacks,battle_tp = music(folder,'battle',info['battle'])
    signatures,levels,brightness = {},{},{}
    transient_margins = []
    print('Cue         TP   K100  Phone  RMS  Start ms   % below 170 / 340 / 680 / 1360 / 2700 / 5400 / 11000 / above')
    for name,ms in expected.items():
        path = folder/(name+'.wav')
        x = read(path)
        test(len(x)==round(SR*ms/1000),name+' wrong length')
        tp,_,_ = meter(path)
        full,phone = scan(x)
        levels[name] = [max(full),max(phone),tp]
        onset = np.where(np.max(np.abs(x),axis=1)>.001)[0][0]*1000/SR
        test(onset<3,name+' delayed attack')
        test(np.max(np.abs(x[[0,-1]]))<.0001,name+' edge discontinuity')
        test(max(phone)>max(full)-8,name+' weak on small speakers')
        if name.startswith(('light','heavy','big','guard')):
            transient_margins.append(max(attack_band(x)[:3])-np.percentile(battle_attacks,99))
        signatures[name],b = signature(x)
        brightness[name] = b[4:].sum()
        print(f'{name:8} {tp:5.1f} {max(full):6.1f} {max(phone):6.1f} {decibels(np.mean(x*x)):5.1f} {onset:6.2f}    '+''.join(f'{a:6.1f}' for a in b))
    def avg(*keys):
        return np.mean([v for n,v in levels.items() if n.rstrip('1234') in keys],axis=0)
    freq = avg('tap','swing','light','guard','jump','land')
    rare = avg('super','ko','win','lose','big','slam','gong')
    print('Rare minus frequent (100ms K, phone, TP) in dB',np.round(rare-freq,2))
    test(6<rare[0]-freq[0]<10,'frequent vs rare balance')
    test(rare[1]-freq[1]>5,'small speaker level contrast')
    print(f'Lowest attack margin over 99th percentile of battle, 1.85–5.5 kHz: {min(transient_margins):.1f} dB')
    test(min(transient_margins)>0,'impact masking risk')
    print(f'Highest true peak: {max(menu_tp,battle_tp,max(s[2] for s in levels.values())):.1f} dBTP')
    test(avg('light')[1]+2<avg('heavy')[1]<avg('big')[1]-2,'phone impact weight ordering')
    print('Light / heavy / big phone margin over median battle (dB)',
          np.round([avg(n)[1]-backing for n in ['light','heavy','big']],2))
    guard = min(v for n,v in brightness.items() if n.startswith('guard'))
    hit = max(v for n,v in brightness.items() if n.startswith(('light','heavy','big')))
    print(f'Power above 1360 Hz, dimmest guard {guard:.1f}%, brightest hit {hit:.1f}%')
    test(guard>hit+20,'guard vs hit contrast')
    # Report the closest families to guide revision. A large similarity
    # between two variants is expected, so exclude within-family pairs.
    pairs = {}
    for name,sig in signatures.items():
        for other,s2 in signatures.items():
            a,b = name.rstrip('1234'),other.rstrip('1234')
            if a==b and name<other:
                test(not np.allclose(sig,s2),f'{name} and {other} match')
                test(abs(levels[name][0]-levels[other][0])<1,'uneven '+a+' levels')
            if a>=b:
                continue
            pairs[a,b] = max(pairs.get((a,b),0),float((sig*s2).sum()))
    print('Closest across families:',', '.join(f'{a}/{b} {v:.3f}' for (a,b),v in sorted(pairs.items(),key=lambda p:-p[1])[:7]))
    if failures:
        raise SystemExit('Failed: '+', '.join(failures))
    print(f'PASS: {len(expected)+2} stereo PCM16 files, 44100 Hz, timing, edges, true peaks and balance.')


if __name__=='__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
