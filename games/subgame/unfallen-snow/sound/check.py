#!/opt/homebrew/bin/python3
"""Offline delivery and mix audit. Usage: python3 check.py [folder]."""
import hashlib
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

SR = 44100
FFMPEG = '/opt/homebrew/bin/ffmpeg'
SONGS = dict(title=64,home=84,uneasy=72,road=90,fight=80,boss=96,
             town=84,still=80,city=88,mountain=90,last=104,firstsnow=76)
FX = dict(tap=.12,move=.08,nope=.25,page1=.25,page2=.25,page3=.25,ring=1.6,
          fray=1.4,door=.6,untie=1.8,thread=1.6,got=.6,coin=.35,wear=.35,
          join=1.6,memory=1.8,chapter=2.6,meet=.9,hit1=.22,hit2=.22,hit3=.22,
          hit4=.22,smash1=.45,smash2=.45,hurt1=.28,hurt2=.28,hurt3=.28,
          block1=.3,block2=.3,guard=.35,mend=.7,vow=.9,kept=.9,broken=.8,
          foevow=.8,knot=.2,down=.8,calm=2.4,won=1.8,level=1.,lost=1.8)
# SHA-256 of the approved files before adding the second half of the score.
APPROVED = {
    'block1': '644173d285eb644d70fbe1016214622811fce69e11f255c91fffc23ee2572802',
    'block2': '8f926eedf8bf53e2929e8a15723ff1b5590430348eb0c8a79503c059d9148b3c',
    'boss': '31728018511a80678d09ebaa9daec4b7159add5bf7a5b6143ec83cb834b25831',
    'broken': '02c850124328c9dcfa432a86732cbeb096b67deaab48d96117927cb198c37897',
    'calm': 'b17a43fefbfde85405d459ebbc270ca9a1ff8630c8dd1e63d18a1f35691c76bd',
    'chapter': '310e1e1617f324d90d13f98636c27423fa18c1b287e0d303105904dd9c0ca7a8',
    'coin': '740f6d5c0cf1154e02730264ddfa60917a81103bfa06d6bcbf9a0adae2c405b9',
    'door': '171a941d4aa1122e56e01617ec2e63af435c02a5b3792e5d9956fc54f60ae001',
    'down': '5c8bb049259d0451a352a24518dab5eb2cf28aa315fe5f4cb45d6e67166c3d53',
    'fight': '1ff3e961613e3fbb74db79869b2bfc82115f073df3e6588c860194b9c16a487e',
    'foevow': '07099273b14b46f791ffeccbb374ef86e9b33992cbd8da256f4a12be994fa2e3',
    'fray': '7f89e6a8a6bd2c361f62d372a4cf8c6e6548ac1f4b00dc3f98043c59ece33878',
    'got': '6d9db07cb1bb0e9b2ae98f1c38ebf546459ad7cff09387e827c395921195a166',
    'guard': '458ae839790a34213436bf6677b98e143a7b286327dea5d444b7988b3e960472',
    'hit1': '7f91eeb27ba59b115df1e9eeb123671ee49fa89d386c2807578134e3b98b2995',
    'hit2': 'b86dee18b447ffb4656482544e0d8324657819d733b8c383b93cbe76319cdb37',
    'hit3': '1de71852cd0fd3d07f9236344528744c2d6ff41fe1ed4776ef1973edc11ffe6b',
    'hit4': 'fbeab9cf9da237e73ef6d2df7cc5aec4075550dadd3ff5f3d2d1fd1d0a466c17',
    'home': 'e98f7128aa6456e4978f1890849c115a6375dac134893954efaf93f5a602fb63',
    'hurt1': 'f15075bc70ae746e5ab1642996b30dba503563dbfcbb54551c6527fe9cb29cc9',
    'hurt2': '73752acca120aeb27e38c0c06ba5f24024e48cf98c39e54355e797c273eda519',
    'hurt3': '1a1d017a42296809ebc196ac19064880e58e41f34ed793aa4820ab2fc440f7c8',
    'join': '1f4a33163da9ea035cc9879bc5fc22dfd76f03c3865b1db851da2ca7954f7611',
    'kept': 'df5d3090c7bc62e0f64e679919b2d3f8925d40fea9a7fa48ba3a8dca02212a5d',
    'knot': '57d6139429faeb1d31ea721ed2ebaa5464cab06d87aef23a3687dc5c988a7e63',
    'level': '56d92d80839735318b0f7eada95b105c9eea7375fd905022add4ad1bfc05585b',
    'lost': '426e97da47f19c559c189e51448a7a226e4081dd89e33fe8c75ea8357f2ea4ab',
    'meet': '3a5abfe0397b16b4238188b8dba743cc7d9cabca7e45c85562c9a678ccee347d',
    'memory': '249b59d57d5641b700ef00df0001c68414ad84d960f573f02a1a8352303e9ece',
    'mend': '950232148b17ca22acdd293b31e5f42c012159234984c614058826e745c49452',
    'move': '60e11b1da98d00ff1d37e649c235256b32c7a3bc43aa54f6338ee8292c62fe36',
    'nope': '5ba4c63e3cfc11855751cd285ac2a6c7f6147ddf480760c0b9549550c1d9e2d3',
    'page1': '59c08888401a6c62057cfb0a41c4689aa848972fc5a15bf8a2b416a039d230e9',
    'page2': '903b9a525df718c6b639623037d67737b08aca0678955ad2dae69ddd2d551ad7',
    'page3': '8776ebdf86afb0b45a3ff2b406b28ff04ef71e99cc4436f184e08c05eec73732',
    'ring': 'ceda921517b8714beafa9bae5c49a758b197f52ddb89ad8a10f1280bad627b10',
    'road': '983379ecf61c08f83a43bb1c62475720b66b4a8b68d12a8567a89a8ab54be606',
    'smash1': '2ae6093393139a9bb0023f30e842b83c0843482480c2ae8515f61825a0b04e5c',
    'smash2': '09063cd2b4a96aff060cb6ca775c630401cf3523f34aceead104e0b60e58601d',
    'tap': 'a2e7d188c2769adb26abdeff1413c63f601a6aa50debc6026cfc0a8628eddd91',
    'thread': 'c8f0d9c64b7777eb20a766aa107be1bcf40689d2cd8da237243d78951e2ecb37',
    'title': '17c4062023d9a0b2bf5c8a51e9259c4fbcf4e84d661019038277160d15fdb2d4',
    'uneasy': 'c00c9b2e90584510a5059c62a4a21a736de8c7a807b83abdaa90c9c381ec7208',
    'untie': 'e273510817986c5f1cbf620e9b9c737cd39bc49c77d19ce216eeb2edac71f05a',
    'vow': '392f6fb70b47abbc5c095f4c58a4a8ff801b9595f40c4eff70953c13ca5a99cc',
    'wear': '52cafb794713062522325b0165625648e08c5d96fa08d154db710ae524da4b85',
    'won': '9f2ba5eaf14f130d7d4476cce4ccfe5ccf797d5780b83e458a96c5505228f1a6',
}
issues = []

def db(energy):
    return 10*np.log10(energy+1e-14)

def meter(path):
    # Pad short files to allow at least one complete EBU meter block.
    cmd = [FFMPEG,'-hide_banner','-nostats','-i',str(path),'-af',
           'apad=whole_dur=0.5,ebur128=peak=true:framelog=verbose','-f','null','-']
    report = subprocess.run(cmd,capture_output=True,check=True,text=True).stderr.split('Summary:')[-1]
    return tuple(float(re.search(key+r':\s+([-\d.]+)',report)[1]) for key in ['I','LRA','Peak'])

def short_level(x):
    # Tabulated K response, evaluated over the loudest 80 ms, with 10 ms hops.
    a = np.lib.stride_tricks.sliding_window_view(x,3528,axis=0)[::441]
    bins = np.fft.rfftfreq(3528,1/SR)
    weight = np.interp(bins,[0,25,50,100,200,500,1000,1500,2000,3000,5000,12000],
                       [-80,-10,-4,-1.2,-.3,0,.65,1.85,3.03,3.8,4,4])
    power = np.sum(abs(np.fft.rfft(a))**2,axis=1)
    return db(np.max(power@10**(weight/10)*2/3528**2))-.691

def analyze(path,sec,is_song):
    name = path.stem
    with wave.open(str(path),'rb') as file:
        assert file.getparams()[:4]==(2,2,SR,round(sec*SR)),name
        x = np.frombuffer(file.readframes(file.getnframes()),'<i2').reshape(-1,2).astype('f')/32768
    loud,lra,tp = meter(path)
    if tp>=-1.5: issues.append(name+' true peak')
    mono = x.mean(axis=1)
    fold = db(np.mean(mono**2)/np.mean(x**2))
    size = 2048 if is_song else 512
    chunks = mono[:len(mono)//size*size].reshape(-1,size)
    spectrum = np.abs(np.fft.rfft(chunks*np.hanning(size)))**2
    freqs = np.fft.rfftfreq(size,1/SR)
    total = spectrum.sum(0)
    phone = db(total[(freqs>220)&(freqs<5200)].sum()/total.sum())
    bright = db(total[freqs>3000].sum()/total.sum())
    if fold< -2: issues.append(name+' mono loss')
    if phone< -4: issues.append(name+' phone band')
    # A step produces an isolated burst in the uppermost octave. Compare
    # adjacent 2 ms windows to flag likely edits inside a file as well.
    for channel in x.T:
        if is_song:
            channel = np.pad(channel,256,mode='wrap')
        edge = np.abs(np.diff(channel,n=6))/64
        high = edge[:len(edge)//88*88].reshape(-1,88).max(axis=1)
        nearby = np.maximum(high[:-2],high[2:])
        if np.any(high[1:-1]>np.maximum(.002,16*nearby)):
            issues.append(name+' possible internal click')
            break
    details = f'{name:8} {loud:5.1f} {tp:5.1f} {fold:5.1f} {phone:5.1f} {bright:6.1f}'
    if is_song:
        if abs(loud+18)>.55: issues.append(name+' loudness')
        diff = np.diff(x,axis=0)
        seam = np.max(abs(x[0]-x[-1]))/np.max(abs(diff))
        bend = np.max(abs(x[1]-2*x[0]+x[-1]))/np.max(abs(np.diff(diff,axis=0)))
        if seam>.85 or bend>.85: issues.append(name+' seam')
        seconds = np.array_split(x,round(sec))
        rms = np.array([db(np.mean(a*a)) for a in seconds])
        if name=='last':
            groups = x.reshape(13,-1,2)
            gains = db(np.mean(groups**2,axis=(1,2)))
            print('Trial, RMS per four bars',np.round(gains,1))
            if gains[10:12].mean()-gains[:3].mean()<5:
                issues.append('trial crescendo')
        print(details+f' {lra:5.1f} {seam:5.2f} {bend:5.2f}    '+''.join(
            ' .:-=+*#%@'[min(9,max(0,round((l+40)/2.8)))] for l in rms))
    else:
        active = np.where(abs(x).max(axis=1)>np.max(abs(x))*.01)[0]
        onset,tail = active[0]/44.1,(len(x)-active[-1])/44.1
        if onset>10 or np.any(x[[0,-1]]): issues.append(name+' edges')
        volume = short_level(x)
        print(details+f' {volume:6.1f} {onset:5.1f} {tail:5.1f}')
        # Compare coarse spectral envelopes in real time, including event timing.
        out = np.zeros((230,13))
        for i,col in enumerate(np.array_split(np.arange(1,257),[1,2,3,4,6,9,13,19,28,43,67,110])):
            out[:len(chunks),i] = spectrum[:,col].sum(1)**.37
        return volume,(out/np.linalg.norm(out)).ravel()

def main(folder):
    info = json.loads((folder/'music.json').read_text())
    assert set(info)==set(SONGS)
    old_form = dict(title=(24,3,67.5),home=(28,4,80),uneasy=(18,4,60),
                    road=(36,4,96),fight=(40,4,120),boss=(48,3,90))
    for name,(bars,meter,bpm) in old_form.items():
        assert info[name]==dict(bars=bars,beats_per_bar=meter,bpm=bpm,seconds=SONGS[name]),name
    assert set(APPROVED)==set(FX)|set(old_form)
    for name,digest in APPROVED.items():
        with (folder/(name+'.wav')).open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=digest:
                issues.append(name+' changed since approval')
    print(f'Checked {len(APPROVED)} approved WAV hashes')
    print('Music     LUFS  dBTP  mono phone   >3k   LRA  seam  bend    RMS each second')
    for name,sec in SONGS.items():
        m = info[name]
        assert abs(60*m['bars']*m['beats_per_bar']/m['bpm']-sec)<1e-8
        assert m['seconds']==sec and isinstance(m['bars'],int) and m['bars']>0
        assert isinstance(m['beats_per_bar'],int) and m['beats_per_bar']>0
        analyze(folder/(name+'.wav'),sec,True)
    print('Effects   LUFS  dBTP  mono phone   >3k  K80ms onset  tail (ms below -40 dB relative)')
    levels,shapes = {},{}
    for name,sec in FX.items():
        levels[name],shapes[name] = analyze(folder/(name+'.wav'),sec,False)
    def average(names):
        return np.mean([levels[n] for n in names.split()])
    delta = average('calm untie chapter join')-average('tap page1 page2 page3 hit1 hit2 hit3 hit4 hurt1 hurt2 hurt3 block1 block2 knot')
    print(f'Rare vs frequent (80 ms K-weighted) {delta:+.2f} dB')
    if not 6<delta<10: issues.append('effect contrast')
    pairs = [(float(a@b),i,j) for i,a in shapes.items() for j,b in shapes.items()
             if i<j and i.rstrip('1234')!=j.rstrip('1234')]
    print('Closest different events by time and spectrum')
    for score,i,j in sorted(pairs,reverse=True)[:5]:
        print(f'{i} and {j} {score:.3f}')
    for prefix,n in [('hit',4),('page',3),('hurt',3),('smash',2),('block',2)]:
        group = [shapes[prefix+str(i+1)] for i in range(n)]
        scores = [a@b for i,a in enumerate(group) for b in group[:i]]
        if max(scores)>.9999: issues.append(prefix+' duplicate variations')
        print(f'{prefix} variations {min(scores):.3f} to {max(scores):.3f}')
    print('Warnings and mistakes')
    for n in ['nope','broken','foevow','meet','lost','hurt1']:
        score,i,j = max(pair for pair in pairs if n in pair)
        print(f'{n} closest to {j if i==n else i} {score:.3f}')
    if issues: raise SystemExit(', '.join(issues))
    print(f'{len(SONGS)} loops, {len(FX)} effects passed.')
if __name__=='__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
