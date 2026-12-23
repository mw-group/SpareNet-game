"""Inspect the delivered WAVs independently. Run with python3 check.py [folder]."""
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

SR = 44100
MUSIC = {'calm': (96, 24, 60), 'busy': (128, 40, 75)}
SINGLE = dict(tap=.12, no=.30, jam=.50, build=.70, better=.70, sell=.40,
              wither=1.1, wave=1.6, clear=1.2, won=3, lost=2.4, star=.5)
GROUP = dict(gateup=(3,.50), gatedown=(3,.35), splash=(4,.35), shot=(3,.45),
             knock=(3,.70), quack=(3,.40), washed=(5,.35), beaten=(4,.30), eat=(3,.35))
EXPECTED = {**{name: entry[2] for name, entry in MUSIC.items()}, **SINGLE}
for name, (count, duration) in GROUP.items():
    EXPECTED.update({name+str(i+1): duration for i in range(count)})


def db(power):
    return 10*np.log10(np.maximum(power, 1.e-16))


def scan(path):
    cmd = ['/opt/homebrew/bin/ffmpeg','-nostats','-hide_banner','-i',str(path),
           '-af','ebur128=peak=true','-f','null','-']
    log = subprocess.run(cmd, capture_output=True, text=True, check=True).stderr
    summary = log.split('Summary:')[-1]
    return tuple(float(re.search(k+r':\s+([-0-9.]+)',summary)[1])
                 for k in ('Peak','I','LRA'))


def read(path, duration):
    with wave.open(str(path),'rb') as w:
        assert w.getparams()[:4] == (2,2,SR,round(duration*SR)), (path,w.getparams())
        return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768


def short(y):
    # K-weighted peak of 100 ms energy, sampled every millisecond.
    n = 1 << (len(y)+2047).bit_length()
    z = np.exp(-2j*np.pi*np.fft.rfftfreq(n))
    response = np.polyval([1.16907908,-2.65097999,1.53084123],z)
    response *= (1-z)**2
    response /= np.polyval([.71259543,-1.66365511,1],z)
    response /= np.polyval([.98919904,-1.98916967,1],z)
    filtered = np.fft.irfft(np.fft.rfft(y,n,axis=0)*response[:,None],axis=0)
    power = np.r_[0,np.cumsum(np.sum(filtered**2,axis=1))]
    return db(np.max((power[4410:]-power[:-4410])[::44])/4410)-.691


def spectrum(y):
    mono = y.mean(axis=1)
    # Energy retained on summing to mono and cutting below 300 and above 6200 Hz.
    width = min(len(y),SR)
    blocks = mono[:len(y)//width*width].reshape(-1,width)
    power = (abs(np.fft.rfft(blocks))**2).mean(axis=0)
    f = np.fft.rfftfreq(width,1/SR)
    phone = power[(f>=300)&(f<6200)].sum()
    mono_loss = db(np.mean(mono**2)/np.mean(y**2))
    return (mono_loss, mono_loss+db(phone/power.sum()),
            db(power[f>4000].sum()/power.sum()), np.dot(f,power)/power.sum())


def loop_test(y):
    boundary = np.max(abs(y[-1]-y[0]))
    area = np.vstack((y[-4410:],y[:4410]))
    steps = abs(np.diff(area,axis=0))
    ratio = boundary/np.percentile(steps,99.95)
    assert ratio < 1.3, ('unusual seam jump',ratio)
    return ratio


def compare_attacks(clips):
    # A diagnostic for cues with similar attacks, not a listening test.
    # Compare half-second spectrograms at 20 ms resolution in 11 bands.
    groups = {}
    bands = [2,5,8,12,16,23,32,46,64,84,120,180]
    for name, y in clips.items():
        if name in MUSIC:
            continue
        a = y.mean(axis=1)
        a = np.pad(a,(0,max(0,22050-len(a))))[:22050].reshape(25,882)
        b = abs(np.fft.rfft(a*np.hanning(882)))**2
        spec = np.sqrt(np.stack([b[:,i:j].sum(axis=1) for i,j in zip(bands,bands[1:])]))
        groups.setdefault(name.rstrip('12345'),[]).append(spec)
    for name, values in groups.items():
        vec = np.mean(values,axis=0).ravel()
        groups[name] = vec/np.linalg.norm(vec)
    print('Attack similarity, cosine from 0 to 1')
    for a,b in [('wave','lost'),('splash','washed'),('no','sell'),('jam','gateup'),
                ('gateup','gatedown'),('eat','quack'),('washed','beaten')]:
        print('  %-10s %-10s %.3f' % (a,b,groups[a]@groups[b]))


def test_mix(clips):
    # Ten removals over half a second together with wheel, cannon and sluice.
    flood = np.zeros((SR,2))
    def add(at, name):
        a = clips[name]
        pos = round(at*SR)
        flood[pos:pos+len(a)] += a
    for i,v in enumerate((1,5,3,4,2,4,3,1,2,5)):
        add(i*.051,'washed'+str(v))
    print('Ten washed in 0.46 s, maximum 100 ms %5.1f, sample peak %5.1f dBFS' %
          (short(flood), db(np.max(flood**2))))
    add(0,'gateup1')
    add(.105,'shot1')
    add(.23,'splash2')
    for pos in (6,12,18,24):
        start = SR*pos
        mix = clips['busy'][start:start+SR]+flood
        print('Busy + gate + jet + splash + flood at %2ds, max 100 ms %5.1f, sample peak %5.1f dBFS' %
              (pos,short(mix),db(np.max(mix**2))))


def main(folder):
    meta = json.loads((folder/'music.json').read_text())
    assert set(meta) == set(MUSIC)
    clips = {}
    levels = {}
    peaks = []
    print('File          s   dBTP  LUFS*  mono  phone   >4k    Hz  onset ms')
    for name,duration in EXPECTED.items():
        path = folder/(name+'.wav')
        y = clips[name] = read(path,duration)
        peak, loud, lra = scan(path)
        peaks.append(peak)
        mono, phone, treble, center = spectrum(y)
        assert mono > -3, (name,'mono cancellation')
        if name in MUSIC:
            d = meta[name]
            assert (d['bpm'],d['bars'],d['seconds']) == MUSIC[name]
            assert d['beats_per_bar']==4 and d['seconds']==d['bars']*240/d['bpm']
            assert abs(loud+18) <= .6
            ratio = loop_test(y)
            windows = y.reshape(-1,round(SR*duration/(d['bars']//8)),2)
            sections = db(np.mean(windows**2,axis=(1,2)))
            print('  %s LRA %.1f LU, seam step %.2f of local 99.95th percentile, phrase RMS' %
                  (name,lra,ratio), np.round(sections,1))
            onset = '-'
        else:
            loud = levels[name] = short(y)
            assert not y[[0,-1]].any(), (name,'ends')
            t = np.flatnonzero(abs(y).max(axis=1)>.001)[0]*1000/SR
            assert t < 6, (name,'onset',t)
            onset = '%.2f' % t
        print('%-10s %5.2f %6.1f %6.1f %5.1f %6.1f %5.1f %5.0f  %s' %
              (name,duration,peak,loud,mono,phone,treble,center,onset))
    print('* Integrated LUFS for music, maximum K-weighted 100 ms for effects.')
    print('Mono, phone band and >4 kHz columns are relative energy in dB. Hz is centroid.')
    for name,(n,_) in GROUP.items():
        group = np.stack([clips[name+str(i+1)].mean(axis=1) for i in range(n)])
        assert np.max(abs(np.corrcoef(group)-np.eye(n))) < .95, (name,'duplicates')
    regular = np.mean([v for k,v in levels.items() if k.startswith(
        ('tap','splash','washed','beaten','gate','shot','knock','eat'))])
    rare = np.mean([levels[k] for k in ('wave','clear','won','lost')])
    print('Frequent %.1f, major cues %.1f, difference %.1f dB' % (regular, rare, rare-regular))
    compare_attacks(clips)
    test_mix(clips)
    assert 6 <= rare-regular <= 10
    assert max(peaks)<-1.5
    print('PASS for %d WAVs. Highest true peak %.1f dBTP' % (len(clips),max(peaks)))


if __name__ == '__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
