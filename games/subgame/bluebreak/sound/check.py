#!/opt/homebrew/bin/python3
"""Independent file, loudness, loop, phone and gameplay checks for Bluebreak."""
import sys, wave, json, math, re, subprocess
from pathlib import Path
import numpy as np

FF='/opt/homebrew/bin/ffmpeg'
SR=44100
music=dict(title=48,sky1=90,sky2=90,sky3=90,sky4=96,boss=72,last=90,blue=40)
effects=dict(tap=.1,power=.5,gift=.9,bomb=1.6,ouch=.9,warn=1.8,shift=.7,fall=2.4,clear=5,over=3)
families=dict(shot=(4,.06),hit=(4,.06),pop=(4,.3),crash=(2,.8),spray=(3,.18),
              graze=(3,.07),sun=(3,.09))
for name,(count,seconds) in families.items():
    for i in range(count):
        effects[name+str(i+1)]=seconds

def db(power):
    return 10*math.log10(max(1e-14,float(power)))

def meter(source):
    args=[FF,'-hide_banner','-nostats']
    if isinstance(source,Path):
        data=None
        args+=['-i',str(source)]
    else:
        data=source.astype('<f4').tobytes()
        args+=['-f','f32le','-ar',str(SR),'-ac','2','-i','pipe:0']
    args+=['-af','ebur128=peak=true:framelog=verbose','-f','null','-']
    out=subprocess.run(args,input=data,stderr=subprocess.PIPE,check=True).stderr.decode()
    return tuple(float(re.findall(k+r':\s+([-0-9.]+)',out)[-1]) for k in ['I','Peak','LRA'])

def read(path):
    with wave.open(str(path)) as w:
        assert (w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getcomptype())==(2,2,SR,'NONE'),path
        return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).astype('f')/32768

def features(x):
    # Analyze bands after mono folding. Estimate phone loss using a
    # 330 Hz high-pass and 6 kHz low-pass, 12 and 24 dB/octave.
    n=2048
    y=x.mean(1)
    blocks=y[:len(y)//n*n].reshape(-1,n)
    f=np.fft.rfftfreq(n,1/SR)
    s=(abs(np.fft.rfft(blocks,axis=1))**2).mean(0)
    s/=s.sum()
    phone=(s/(1+(330/(f+.01))**4)/(1+(f/6000)**8)).sum()
    mono=db(np.mean(y*y)/np.mean(x*x))
    centroid=round(np.sum(s*f))
    return mono,db(phone)+mono,centroid,db(s[f>3000].sum()),db(s[f<180].sum())

def strongest(x):
    # R128 gates on 400 ms blocks and cannot rate a 60 ms effect.
    # For events compare maximum energy in a sliding 60 ms window.
    w=round(.06*SR)
    e=np.r_[0,np.cumsum((x*x).sum(1),dtype='d')]
    return db(np.max(e[w:]-e[:-w])/w)

def stress(dest,fx):
    rng=np.random.default_rng(281)
    backing=read(dest/'sky3.wav')[:SR*30]
    pool=np.zeros_like(backing)
    print('30 s continuous max rates, no ducking, unity playback')
    for name,rate in [('shot',8),('hit',10),('graze',6),('sun',8),('spray',2),('pop',2)]:
        track=np.zeros_like(backing)
        for j in range(30*rate):
            a=round(SR*((j+.35)/rate+rng.uniform(-.012,.012)*(name!='shot')))
            x=fx[name+str(rng.integers(1,1+families[name][0]))]
            track[a:a+len(x)]+=x[:len(track)-a]
        pool+=track
        print('%s %.1f LUFS'%(name,meter(track)[0]),end='  ')
    print()
    print('                  LUFS   dBTP   LRA')
    for key,track in [('effects',pool),('backing',backing),('together',backing+pool)]:
        print('%-16s %6.1f %6.1f %5.1f'%((key,)+meter(track)))
    for j,key in enumerate(['warn','ouch','shift','bomb','crash1','fall','clear']):
        x=fx[key]
        a=SR*(j*4)
        pool[a:a+len(x)]+=x
    print('with rare cues   %6.1f %6.1f %5.1f'%meter(backing+pool))

def flight(dest,fx):
    # One hundred seconds per combat loop, crossing all six loop points.
    # Hits and collectibles arrive in bursts. Continuous fire stays on.
    rng=np.random.default_rng(20261224)
    print('Ten minutes at unity gain, with bursts at maximum rates')
    print('track          LUFS   dBTP   LRA  phone warning / loss above backing (dB)')
    def phone_power(x):
        # Same approximate transfer function as the summary. Compare
        # energy over the first half second, including the onset.
        y=x[:SR//2].mean(1)
        f=np.fft.rfftfreq(len(y),1/SR)
        return np.sum(abs(np.fft.rfft(y))**2/(1+(330/(f+.01))**4)/(1+(f/6000)**8))
    worst=-100
    for name in ['sky1','sky2','sky3','sky4','boss','last']:
        music_loop=read(dest/(name+'.wav'))
        mix=np.vstack([music_loop,music_loop[:100*SR-len(music_loop)]])
        def play(cue,at):
            start=round(at*SR)
            if cue in families:
                cue+=str(rng.integers(1,1+families[cue][0]))
            segment=mix[start:start+len(fx[cue])]
            segment+=fx[cue][:len(segment)]
        for sec in range(100):
            for cue,rate,chance in [('shot',8,1),('hit',10,.65),('pop',2,.78),
                                    ('graze',6,.31),('spray',2,.76),('sun',8,.37)]:
                if rng.random()>chance: continue
                offset=0 if cue=='shot' else rng.uniform(0,1/rate)
                for j in range(rate):
                    play(cue,sec+j/rate+offset)
        for sec in range(0,100,20):
            play('power',sec+5.13)
            play('crash',sec+11.43)
        for cue,at in [('bomb',14),('gift',19),('shift',60),('bomb',71),
                       ('shift',78),('fall',92),('clear',94.4)]:
            play(cue,at)
        margins=[]
        for cue,at in [('warn',39),('ouch',28)]:
            margins.append(db(phone_power(fx[cue])/phone_power(mix[SR*at:])))
            play(cue,at)
        lu,tp,lra=meter(mix)
        worst=max(worst,tp)
        print(f'{name:12} {lu:6.1f} {tp:6.1f} {lra:5.1f} {margins[0]:8.1f} {margins[1]:6.1f}')
    print('Highest simulated mix peak %.1f dBTP'%worst)

def check(dest):
    info=json.loads((dest/'music.json').read_text())
    assert info.keys()==music.keys()
    assert {p.stem for p in dest.glob('*.wav')}==music.keys()|effects.keys()
    fx={}
    problems=[]
    print('track     sec   LUFS   dBTP   LRA   mono  phone  meanHz >3k dB <180dB  seam/RMS')
    for name,d in music.items():
        meta=info[name]
        p=dest/(name+'.wav')
        x=read(p)
        bars=meta['bars']
        assert isinstance(bars,int) and bars>0 and meta['beats_per_bar'] in (3,4)
        exact=bars*meta['beats_per_bar']*60/meta['bpm']
        assert abs(exact-meta['seconds'])<1e-8 and abs(exact-d)<.01 and len(x)==round(exact*SR)
        lu,tp,lra=meter(p)
        mono,phone,cent,high,low=features(x)
        diff=np.diff(x,axis=0)
        seam=np.max(abs(x[0]-x[-1]))/np.sqrt(np.mean(diff**2))
        print(f'{name:8} {d:4} {lu:6.1f} {tp:6.1f} {lra:5.1f} {mono:6.1f} {phone:6.1f} {cent:7} {high:6.1f} {low:6.1f} {seam:8.2f}')
        if abs(lu+18)>.6 or tp>=-1.5 or mono<-3 or seam>6:
            problems.append(name)
    print('cue      sec  60ms   dBTP   mono  phone  meanHz >3k dB   onset ms')
    for name,d in effects.items():
        p=dest/(name+'.wav')
        fx[name]=x=read(p)
        assert len(x)==round(d*SR)
        tp=meter(p)[1]
        mono,phone,cent,high,low=features(x)
        onset=np.argmax(np.max(abs(x),axis=1)>.001)*1000/SR
        print(f'{name:8}{d:4.2f} {strongest(x):5.1f} {tp:6.1f} {mono:6.1f} {phone:6.1f} {cent:7} {high:6.1f} {onset:9.2f}')
        if onset>4 or tp>=-1.5 or mono<-3 or np.max(abs(x[[0,-1]]))>.0001 or not np.any(x):
            problems.append(name)
    for family,(count,_) in families.items():
        mat=np.stack([fx[family+str(i+1)].mean(1) for i in range(count)])
        if np.max(np.corrcoef(mat)-np.eye(count))>.985:
            problems.append(family+' duplication')
    often=[strongest(x) for k,x in fx.items() if k.rstrip('1234') in ('shot','hit','spray','sun','pop','graze')]
    rare=[strongest(fx[k]) for k in ['warn','shift','bomb','fall','ouch','clear','gift','power','over','crash1']]
    gap=np.mean(rare)-np.mean(often)
    print('Rare minus frequent, 60 ms energy %.2f dB'%gap)
    if not 6<=gap<=10:
        problems.append('level gap')
    stress(dest,fx)
    flight(dest,fx)
    if problems:
        raise SystemExit('Review '+', '.join(problems))
    print('Passed for %d music loops and %d effects.'%(len(music),len(effects)))

if __name__=='__main__':
    check(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
