#!/opt/homebrew/bin/python3
"""Snowpaws: Pocketful of Powder. Run with an optional destination directory."""
import json
import math
import re
import subprocess
import sys
import time
import wave
from pathlib import Path
import numpy as np

SR = 44100
TAU = math.tau
SEED = 739042
rng = np.random.default_rng(SEED)
uni = rng.uniform
FF = '/opt/homebrew/bin/ffmpeg'


def clock(seconds):
    return np.arange(round(SR*seconds)) / SR


def hz(note):
    return 440 * 2**((note-69)/12)


def sin(cycles):
    return np.sin(TAU*cycles)


def phase(freq):
    return np.cumsum(freq)/SR


def curve(t, *points):
    return np.interp(t, points[::2], points[1::2])


def ramp(u):
    x = np.clip(u, 0., 1.)
    return x*x*(3-2*x)


def window(t, attack=.002, release=.01):
    return ramp(t/attack)*ramp((t[-1]-t)/release)


def unit(y):
    return y / max(1.e-8, np.sqrt(np.mean(y*y)))


def noise(n, low, high, slope=3, grain=0):
    """Periodic band-limited air, or filtered random impacts at grain Hz."""
    if grain:
        x = np.zeros(n)
        i = rng.integers(n, size=max(2, round(grain*n/SR)))
        x[i] = rng.standard_normal(len(i))
    else:
        x = rng.standard_normal(n)
    f = np.fft.rfftfreq(n, 1/SR)
    color = (f / np.hypot(low, f))**slope / (1+(f/high)**(slope*2))**.5
    return unit(np.fft.irfft(np.fft.rfft(x)*color, n))


class Field:
    """All events, including soft attacks before the beat, can cross a splice."""
    def __init__(self, seconds, loop=False):
        self.audio = np.zeros((round(seconds*SR), 2))
        self.loop = loop

    def put(self, pos, mono, gain=1, pan=0):
        i = round(pos*SR)
        g = mono*gain
        lr = np.column_stack((g*np.sqrt(1-pan), g*np.sqrt(1+pan)))
        n = len(self.audio)
        if self.loop:
            i %= n
            while i+len(lr) > n:
                self.audio[i:] += lr[:n-i]
                lr = lr[n-i:]
                i = 0
        if i < 0:
            lr, i = lr[-i:], 0
        if i < n:
            self.audio[i:i+len(lr)] += lr[:n-i]

    def space(self, amount, length):
        # A common little room with discrete reflections and diffuse late field.
        x = self.audio
        t = clock(length)
        mono = x.mean(axis=1)
        for c in range(2):
            ir = noise(len(t), 210, 4900)*window(t,.046,.04)*np.exp(-6*t/length)
            ir *= .73 / np.linalg.norm(ir)
            for delay, a in zip([.013,.021,.032,.051], [.42,-.28,.24,.19]):
                ir[round(SR*(delay+uni(0,.005)))] += a
            block = 131072 if len(x)>131072 else 2**math.ceil(math.log2(len(x)+len(t)))
            stride = block-len(t)+1
            response = np.fft.rfft(ir,block)
            for j in range(0,len(x),stride):
                y = np.fft.irfft(np.fft.rfft(mono[j:j+stride],block)*response)*amount
                l = min(len(x)-j,block)
                x[j:j+l,c] += y[:l]
                if self.loop and block>l:
                    x[:block-l,c] += y[l:]


def meter(x):
    p = subprocess.run([FF,'-hide_banner','-nostats','-f','f32le','-ar',str(SR),
                        '-ac','2','-i','pipe:0','-af','ebur128=peak=true:framelog=verbose',
                        '-f','null','-'], input=x.astype('<f4').tobytes(),
                        stderr=subprocess.PIPE, check=True)
    return float(re.findall(r'I:\s+([-\d.]+) LUFS',p.stderr.decode())[-1])


def weight(x):
    # A short-window loudness estimate with a high shelf and bass roll-off.
    n = len(x)
    f = np.fft.rfftfreq(n, 1/SR)
    eq = f*f/(f*f+38**2) * np.sqrt(1+1.51/(1+(1600/(f+1.e-8))**4))
    y = np.fft.irfft(np.fft.rfft(x,axis=0)*eq[:,None],n,axis=0)
    e = np.r_[0.,np.cumsum((y*y).sum(axis=1))]
    w = min(n,round(SR*.12))
    return 10*np.log10(max(e[w:]-e[:-w])/w)-.691


def write(name, field, level=None):
    x = field.audio
    if not field.loop:
        x[:44] *= ramp(np.arange(44)/44)[:,None]
        n = min(len(x)//5, round(SR*(.11 if level is None else .013)))
        x[-n:] *= ramp(np.arange(n)[::-1]/n)[:,None]
    measured = meter(x) if level is None else weight(x)
    x *= 10**(((-18 if level is None else level)-measured)/20)
    # Smooth knee, with headroom left for intersample peaks.
    if np.max(np.abs(x)) > .55:
        mask = np.abs(x)>.55
        z = x[mask]
        x[mask] = np.sign(z)*(.55+.21*np.tanh((np.abs(z)-.55)/.21))
    with wave.open(str(OUT/(name+'.wav')),'wb') as stream:
        stream.setparams((2,2,SR,0,'NONE',''))
        for start in range(0,len(x),262144):
            y = x[start:start+262144]
            d = rng.random(y.shape)-rng.random(y.shape)
            stream.writeframes(np.rint(y*32767+d).astype('<i2').tobytes())


# Instruments. The two reeds use different bore spectra. Tonguing, bend and
# delayed vibrato are played per note. No external oscillators or patches.
SPECTRA = {
    'reed': [1,.19,.57,.10,.26,.065,.11,.04,.06],
    'flute':[1,.28,.105,.048,.027],
    'horn':[1,.72,.43,.38,.22,.13,.07,.05,.035],
    'bow':[1,.62,.42,.32,.28,.22,.14,.10,.07,.06,.035,.03],
    'bass':[.93,.79,.55,.33,.23,.16,.095,.076,.04,.036],
    'pizz':[1,.78,.44,.21,.08,.14,.11,.055,.033],
    'guitar':[1,.51,.29,.19,.23,.085,.12,.075,.026,.04],
    'wood':[1,.075,.22,.075,.061,.035],
    'felt':[1,.46,.12,.11,.059,.046,.043,.03],
}
PLUCK = {'bass':(.43,.003),'pizz':(.16,.002),'guitar':(.29,.004),
         'wood':(.225,.002),'felt':(.48,.004)}
PAN = dict(reed=-.09,flute=.18,horn=-.22,bow=.32,bass=-.04,
           pizz=.38,guitar=-.41,wood=-.28,felt=.21)


def instrument(kind, pitch, dur, force, bend=0):
    f = hz(pitch+uni(-.045,.045))
    pluck = kind in PLUCK
    tail = .135 if pluck else .11
    t = clock(dur+tail)
    specs = SPECTRA[kind]
    if pluck:
        decay, attack = PLUCK[kind]
        decay *= (360/f)**.14
        p = f*(t+.00031*(1-np.exp(-t/.016)))
        env = window(t,attack,tail)*np.exp(-t/decay)
        y = 0.
        for i,a in enumerate(specs,1):
            h = [1,2,4.013,6.23,9.48,12.7][i-1] if kind=='wood' else i*(1+.000045*i*i)
            if f*h>15500:
                break
            y += a*sin(h*p+uni(-.06,.06))*np.exp(-t*(h-1)*.63/decay)
        if kind in ('guitar','felt'):
            y += .24*sin(p*1.003)+.08*sin(p*2.006)*np.exp(-t*6)
        m = min(len(t),2600)
        y[:m] += noise(m,500,2200)*.14*np.exp(-t[:m]*105)
        if kind=='bass':
            y = np.tanh(y*.92)*1.5
    else:
        attack = min(dur*.41,dict(reed=.024,flute=.037,horn=.031,bow=.087)[kind])
        vibrato = sin(uni(4.8,5.7)*t+uni(0,1))*ramp((t-.058)/.21)
        # A soft scoop into the pitch and a relaxed end to the breath.
        offset = (uni(-.55,-.18)*np.exp(-t/.023)+bend*ramp((t/dur-.35)/.7)
                  +.095*vibrato-.092*ramp((t-dur+.03)/.115))
        p = phase(f*2**(offset/12))
        env = window(t,attack,tail)*(.8+.22*np.exp(-t*8)+.042*vibrato)
        y = 0.
        for i,a in enumerate(specs,1):
            if f*i>15000:
                break
            # Clarinet voicing lightens above the break. A little more
            # upper partial energy at the start models the tongue release.
            shade = 1 if kind!='reed' else 1/np.sqrt(1+(f*i/2380)**4)
            y += shade*a*sin(p*i)*(.72+.28*np.exp(-t*(i-1)*2.8))
        if kind=='bow':
            y = .68*y+.34*sin(p*1.005)+.23*sin(p*1.992)+.2*sin(p*3.009)
        y += noise(len(t),940,4300)*(.024+.118*np.exp(-t*38))
    return force*env*y / math.sqrt(sum(a*a for a in specs))


def drum(k):
    if k=='boot':
        t=clock(.218)
        y=sin(87*t-1.8*np.exp(-t*60))+.31*sin(175*t-.7*np.exp(-t*65))
        return (y+.11*noise(len(t),300,1500))*window(t)*np.exp(-t*19)
    if k=='rim':
        t=clock(.115)
        return window(t,.001)*np.exp(-t*43)*(sin(473*t)+.6*sin(821*t)+.4*noise(len(t),800,3500))
    t=clock(.21 if k=='brush' else .103)
    return noise(len(t),1500 if k=='brush' else 4200,7600)*window(t,.005)*np.exp(-t*(19 if k=='brush' else 37))


# Melody letters are diatonic in D. The upper octave is lower case, a
# trailing number counts eighth notes. Accidentals are relative to nature.
NOTES = dict(zip('CDEFGABcdefgab', [61,62,64,66,67,69,71,73,74,76,78,79,81,83]))
def line(text):
    total=0
    for token in text.split():
        m = re.fullmatch(r'([A-Ga-gr])([#bn]?)([.0-9]*)',token)
        letter,acc,length=m.groups()
        dur=float(length or 1)
        note=NOTES.get(letter)
        if acc:
            note+=dict(b=-1,n=0,**{'#':1})[acc]-(letter.upper() in 'FC')
        if note is not None:
            yield total,note,dur
        total+=dur
    assert total==8, (text,total)


# The opening skip and the answering long note, followed by a borrowed
# minor subdominant. Other strains change the answer and the pickup.
THEME = [
 ('D','F A B2 A r d c'), ('Bm','B2 F A3 r2'),
 ('Em','E G A2 G r B A'), ('A','F2 E3 r D E'),
 ('D/F','F A B2 A r d e'), ('G','f2 e d2 B A G'),
 ('Gm','Bb2 A G2 E2 r'), ('A','A3 G E2 r2')]
RETURN = THEME[:4]+[
 ('Bm','F A B2 d2 c B'),('E','G#2 E B3 A G#'),
 ('Em A','G B A2 E F E C'),('D','D3 r3 D E')]
KITE = [
 ('G','B3 d e d B A'), ('D/F','F2 A2 r2 F A'),
 ('Em','G3 B d B G F'), ('D','E D3 r2 D E'),
 ('F#','F A# c2 r c B A#'), ('Bm','B2 d c B A F D'),
 ('E','E2 G#2 B d c B'), ('A','A2 r E A B c e')]
HIDE = [
 ('Bm','B r2 F r2 D E'),('F#','F2 r A# r F r2'),
 ('Bm','D r F r B2 A G#'),('E','E3 r3 E F'),
 ('G','G B r d r2 B G'),('D/F','F2 r A r2 F D'),
 ('Em','E G r B r A G2'),('A','E2 r2 E F G G#')]
CHASE = [
 ('D','d2 A F A2 r A'), ('C','cn2 G E G2 r G'),
 ('G/B','B A G2 B A G D'),('A','E3 r E G A c'),
 ('D','d A F A d2 e f'), ('Am D7','e2 cn A F2 A cn'),
 ('G','B2 G B d e d B'), ('A','c A3 r2 D E')]
SNEAK = [
 ('Em','E r2 B G r2 E'),('B7','D# r2 A F r2 D#'),
 ('Em','E G F E r2 B A'), ('A','G2 E2 r4'),
 ('C','G r E r G r cn2'), ('Bm','F r D r F r B2'),
 ('Bb','Fn G A2 Bb2 d2'), ('A','c3 r A G F E')]
DANCE = [
 ('D','F A B A d2 r A'), ('G','B d e d g2 r e'),
 ('F#','f2 c A# F A# c e'),('Bm','d B F D B2 r B'),
 ('E','G# B d B e d B G#'), ('A','A c e A c e a2'),
 ('G A','g2 e d c2 r A'),('D','d3 r3 r2')]
HOP = [
 ('D','F A B2 A r d2'), ('G','B d g2 r2 g f'),
 ('E','e B G# B e2 d B'), ('A','c3 r E A c e'),
 ('Bm','f.5 e.5 d B2 F A B d'), ('G','g.5 f.5 e d2 B G B d'),
 ('D A','f2 d A e2 c A'), ('D','d2 r6')]
SIGH = [
 ('Dm','Fn A Bb2 A2 r2'), ('Gm','G2 D Fn3 r2'),
 ('Bb A','Fn2 E D C3 r'),('D','F A B2 A d3')]
# Bass, then carefully spaced voicings for the small string section.
CHORD = {
 'D':(38,57,62,66,71), 'D/F':(42,57,62,66,69),'D7':(38,57,60,66,69),
 'G':(43,55,59,62,69),'G/B':(35,55,59,62,67),'Gm':(43,55,58,62,64),
 'A':(33,55,59,61,64),'Am':(33,55,60,64,69),'Bm':(35,54,57,62,66),
 'Em':(40,55,59,62,66),'E':(40,56,59,62,66),'F#':(42,54,58,61,64),
 'C':(36,55,60,64,69),'B7':(35,57,59,63,66),'Bb':(34,53,58,62,69),
 'Dm':(38,57,62,65,69)}
# Orchestration, register, density and local dynamics by phrase.
SCORE = {
 'home':(112,[(THEME,'reed',0,2,1),(KITE,'flute',0,3,1.03),
              (HIDE,'wood',0,1,.83),(RETURN,'reed',0,3,1.06)]),
 'play':(128,[(THEME,'wood',0,2,1),(CHASE,'reed',0,3,1),
              (HIDE,'pizz',0,1,.76),(KITE,'flute',0,2,.98),
              (RETURN,'reed',0,3,1),(SNEAK,'wood',0,1,.72),
              (CHASE,'pizz',0,2,.96),(KITE,'wood',0,3,1.02)]),
 'last':(160,[(DANCE,'reed',0,3,1),(CHASE,'wood',0,4,1),
              (HIDE,'reed',0,2,.92),(RETURN,'flute',0,4,1.03),
              (DANCE,'reed',0,4,1.08)]),
 'win':(140,[(HOP,'reed',0,4,1)]),
 'lose':(80,[(SIGH,'horn',-12,0,1)])}


def music(name):
    bpm, parts = SCORE[name]
    bars = sum(len(section) for section,*_ in parts)
    seconds = bars*240/bpm
    scene = Field(seconds,name in ('home','play','last'))
    tick = 30/bpm
    swing = dict(home=.17,play=.125,last=.063,win=.14,lose=.19)[name]
    bar=0
    for s,(section,lead,transpose,density,level) in enumerate(parts):
        for j,(harmony,melody) in enumerate(section):
            last = bar==bars-1
            final = last and not scene.loop
            push = level*(1+.042*math.sin(math.pi*j/4))
            hush = density==1
            rush = density==4
            fill = j in (3,7) and not final
            chords = harmony.split()

            def stamp(i):
                return (bar*8+i+swing*math.sin(math.pi*i/2)**2)*tick

            def play(k,i,key,d,g,pan=None,bend=0):
                start=stamp(i)
                duration=max(.04,stamp(i+d)-start)
                # Lead the beat slightly with a bowed or blown attack.
                lag=dict(bow=-.034,flute=-.017,reed=-.012,horn=-.017).get(k,0)
                a=instrument(k,key,duration,uni(.94,1.05)*push*g,bend)
                scene.put(start+lag+uni(-.007,.007),a,1,PAN[k] if pan is None else pan)

            def beat(k,i,g,p):
                scene.put(stamp(i)+uni(-.006,.006),drum(k),g*push*uni(.88,1.1),p)

            for i,n,d in line(melody):
                k=lead
                if name=='lose' and last:
                    k='felt'
                elif name=='win' and j in (1,3,5):
                    k='flute'
                elif section in (KITE,CHASE) and j in (1,3) and name!='last':
                    k='wood' if lead!='wood' else 'reed'
                elif section is HIDE and j in (4,5):
                    k='reed'
                legato = .9 if d>1 else (.63 if k=='reed' else .74)
                g = (1 if i in (0,2,4) else .84)*(1.22 if k in PLUCK else .91)
                bend=-1.65 if k=='horn' and d>=2 else 0
                play(k,i,n+(0 if k=='felt' else transpose),legato*d,g,bend=bend)
                if name=='lose' and last:
                    play('flute',i,n,d*.86,.47)
                if (density>=3 or name=='home') and i in (0,2,4) and not hush:
                    play('wood' if k!='wood' else 'pizz',i,n+12 if n<74 else n,.64,.245,.23)
                if rush and j in (2,4,6) and d>=1:
                    play('horn',i,n-12,d*.7,.41,-.26)
                if name=='win' and j in (0,1,3,7) and d>=2:
                    play('horn',i,n-12,d*.69,.56,-.28,-.45 if j==3 else .16)
                if d>=3 and name not in ('win','lose') and j%2:
                    # A reply in the gap, echoing the end of the phrase.
                    for off,m in enumerate(CHORD[chords[-1]][2:4]):
                        play('pizz',i+d-1+off,m+12,.6,.36,.43)

            # A second player joins in from across the meadow. Their
            # answers fill rests, so neither part has to play constantly.
            if section is KITE and name=='home':
                for i,n,d in line(['r4 G2 F E','r3 D F2 E D','r4 E2 F G','r2 A F D2 r2',
                                   'r3 F A#2 r2','F3 E D2 r2','r4 E2 D B','C3 r E2 r2'][j]):
                    play('reed',i,n if n!=71 else 59,d*.83,.37,-.34)
            if name=='last' and s==4 and j in (0,1,3,7):
                for i,n,d in line({0:'r2 D F A2 F D',1:'r2 G B d2 B G',
                                   3:'r2 D F B2 d B',7:'r2 D E F G A E'}[j]):
                    play('wood',i,n,.79,.51,.34)
            if name=='lose' and j==2:
                play('horn',6,45,1.1,.52,-.3,-3.8)

            for part,symbol in enumerate(chords):
                root,*voicing=CHORD[symbol]
                base=part*4
                fifth = root+7 if symbol not in ('D/F','G/B') else voicing[0]-12
                if fifth>48:
                    fifth-=12
                if name=='lose':
                    play('bass',base,root,2.6,.72)
                    for a,m in enumerate(voicing[:3]):
                        play('bow',base+a*.09,m,3.1,.196,-.17+a*.22)
                        if not last:
                            play('pizz',base+2,m,.8,.51)
                    if last:
                        for idx,m in enumerate([50,57,62,66,71,76]):
                            play('felt',idx*.64,m,6.6-idx*.64,.39,-.45+idx*.15)
                    continue
                play('bass',base,root,1.62 if not hush else 1.1,.81)
                if len(chords)==1 and not final:
                    play('bass',4,fifth if j%4!=3 else root,1.2,.76)
                    if density>=3 and (j%2 or rush):
                        nxt=section[(j+1)%len(section)][0].split()[0]
                        play('bass',7,CHORD[nxt][0]+(1 if j%3 else -1),.75,.55)
                    if rush and not fill:
                        play('bass',3,root+12,.53,.46)
                if final:
                    for a,m in enumerate([50,57,62,66,71]):
                        play('felt',.069*a,m,2.4,.62)
                    continue
                if hush:
                    for i in ([2,6] if j%2==0 else [3,7]):
                        play('pizz',i,voicing[(i+j)%3],.61,.46)
                    continue
                # Short backbeats with a staggered pick across three strings.
                if len(chords)>1:
                    strums=[base+2]
                elif section is CHASE:
                    strums=[1,4.5,6] if j%2==0 else [2,5]
                elif section is HOP or (name=='last' and s==4):
                    strums=[1,3,6] if j%2==0 else [2,4,7]
                else:
                    strums=[2,5] if j%4==2 else [2,6]
                for i in strums:
                    for a,m in enumerate(voicing[:3]):
                        play('guitar',i+a*.036,m,1.07,.34 if i==2 else .29)
                if (name=='home' and s!=2) or (density>=3 and s%2==1):
                    for a,m in enumerate(voicing[1:3]):
                        play('bow',base+.04*a,m,3.45 if len(chords)>1 else 6.6,
                             .135 if name=='play' else .174,.38-.61*a)
                if density>=3 or (name=='home' and j%2==0):
                    for i in ([1,3] if len(chords)>1 else (
                            [0,3,5] if section is CHASE or rush else [1,3,5,7])):
                        m=voicing[(i//2+j)%4]
                        play('pizz',base+i,m,.74,.39 if rush else .3)
                if name=='home' and s==0 and j in (1,3,7):
                    for i,m in enumerate(reversed(voicing[1:])):
                        play('felt',4+i,m+12,1.95,.26)

            if density:
                beat('boot',0,.54 if not hush else .25,-.025)
                if final:
                    # Leave a gap, then the last hop.
                    for m in (50,57,66,74):
                        play('pizz',5,m,1.45,.71)
                    play('wood',5,86,1.67,.92)
                    play('bass',5,38,1.3,.91)
                    beat('boot',5,.68,0)
                elif hush:
                    beat('rim',6,.17,.35)
                else:
                    beat('boot',4,.42,0)
                    for i in (2,6):
                        beat('brush',i,.175 if density>2 else .135,.16)
                        if density>=3:
                            beat('rim',i,.19,-.19)
                    for i in ([1,3,5,7] if density>=3 else [3,7]):
                        beat('hat',i,.064 if i==7 else .049,-.33)
                    if fill:
                        for i in ([5,6,6.5,7,7.5] if rush else [6.5,7,7.5]):
                            beat('brush' if i%1 else 'rim',i,.088+(i-5)*.033,.23)
                    if rush:
                        beat('boot',3,.26,0)
                        beat('hat',4,.09,.28)
                    if name=='win' and j in (0,2,4,5):
                        for i in (2,6):
                            beat('brush',i+.095,.22,-.31)
                            beat('rim',i-.085,.28,.33)
            bar+=1
    scene.space(.20 if name in ('home','lose') else .156,.66)
    write(name,scene)
    return dict(bpm=bpm, beats_per_bar=4, bars=bars, seconds=seconds)


def render_score():
    global rng,uni
    info={}
    for i,title in enumerate(SCORE):
        rng=np.random.default_rng(SEED+i)
        uni=rng.uniform
        info[title]=music(title)
        print(f'{title:10} {time.monotonic()-started:5.1f}s elapsed',flush=True)
    (OUT/'music.json').write_text(json.dumps(info,indent=2)+'\n')


# Foley primitives. Air is diffuse, crust is a field of tiny breaking bonds,
# and a packing sound has an underlying low resonant squeeze.
def puff(s,pos,d,g,lo,hi,pan=0,peak=.15,grain=0):
    t=clock(d)
    u=t/d
    env=ramp(u/peak)*ramp((1-u)/(1-peak))**1.6
    s.put(pos,noise(len(t),lo,hi,3,grain)*window(t,.0008,.001)*env,g,pan)


def blob(s,pos,d,g,f0,f1,pan=0,rate=4,bright=.35,fall=3):
    t=clock(d)
    u=t/d
    p=phase(f1+(f0-f1)*np.exp(-rate*u))
    y=sin(p)+bright*sin(p*2.007+.045)*np.exp(-3*u)+bright*.42*sin(p*3.03)*np.exp(-6*u)
    s.put(pos,y*window(t,min(.003,d*.05),d*.29)*np.exp(-fall*u),g,pan)


def crush(s,pos,d,g,pan=0,size=1,peak=.15):
    puff(s,pos,d,g,125/size,710/size,pan,peak)
    puff(s,pos,d*.89,g*.42,510/size,2400/size,pan,peak*.8,2200)
    puff(s,pos+.03*d,d*.95,g*.19,1900/size,6900/size,pan,peak*1.25,950)
    # Tiny clumps give an irregular pressure contour.
    for j in range(8):
        l=uni(.04,.26)
        puff(s,pos+uni(0,.69)*d,l*d,g*uni(.14,.43),330,uni(1050,3600)/size,
             np.clip(pan+uni(-.19,.19),-.9,.9),.13,5100)


def chip(s,pos,note,d,g,pan=0,k='wood'):
    s.put(pos,instrument(k,note,max(.04,d-.115),g),1,pan)


def whistle(s,pos,d,g,points,pan=0,edge=.2,atk=.05):
    t=clock(d)
    u=t/d
    p=phase(curve(u,*points)*(1+.006*sin(7*t)))
    y=sin(p)+edge*(sin(2*p)+.51*sin(3*p)+.19*sin(4*p))
    breath=noise(len(t),700,3350)*.053
    s.put(pos,(y+breath)*window(t,d*atk,d*.36),g,pan)


def sweep(s,pos,d,g,way=1,heavy=1,near=False):
    # A moving noise resonance: filtered air modulates a sliding carrier.
    t=clock(d)
    u=t/d
    z=(u-.49)*5
    env=window(t,.062*d if near else .22*d,.29*d)/(1+z*z)
    pan=way*np.tanh(z*1.4)*(.82 if near else .38)
    center=(1-.33*np.tanh(z*1.9))*uni(850,1090)/heavy
    p=phase(center)
    y=noise(len(t),180,1290/heavy)*.62+noise(len(t),960,4200/heavy)*.21
    y+=noise(len(t),22,210)*sin(p)*.68
    y+=sin(.57*p)*(.56 if near else .23)
    s.put(pos,y*env,g,pan)


def voice(s,pos,d,g,f,shape,pan=0,vowel='oh',vib=.03):
    """A little glottal pulse train through moving mouth resonances."""
    t=clock(d)
    u=t/d
    v0,v1={'oh':((490,1000,2450),(770,1450,2650)),
           'ee':((630,1850,3100),(410,2390,3210)),
           'mm':((600,1160,2180),(300,820,2050)),
           'ah':((980,1680,2840),(720,1430,2950))}[vowel]
    freq=f*curve(u,*shape)*(1+vib*sin(t*uni(6,9))+.006*sin(t*33))
    p=phase(freq)
    y=0
    form=[a+(b-a)*ramp((u-.12)/.73) for a,b in zip(v0,v1)]
    for i in range(1, min(21,int(8300/freq.max()))):
        h=i*freq
        a=.64/i**1.4
        for fc,bw,w in zip(form,[235,300,440],[1,.61,.29]):
            a+=w/(1+((h-fc)/bw)**2)/i**.69
        y+=a*sin(i*p+.055*i)
    air=noise(len(t),550,3700)
    y=unit(y)*(.91+.09*sin(14*t))+.095*air
    s.put(pos,y*window(t,min(.042,d*.24),d*.36),g,pan)


def foley(key,i,s):
    r=uni(.91,1.09)
    side=(-1 if i%2 else 1)
    if key in ('tap','move'):
        if key=='tap':
            blob(s,0,.094,1,620,346,bright=.6)
            puff(s,0,.043,.27,600,3800)
            blob(s,.009,.064,.43,1020,825,.12)
        else:
            blob(s,0,.075,.85,510,762,bright=.26)
            puff(s,0,.048,.2,1100,3700)
    elif key=='nope':
        for j in range(2):
            blob(s,j*.082,.115,1,285-j*47,217-51*j,bright=.96,fall=1.6)
            blob(s,j*.082,.104,.76,604-j*101,449-92*j,bright=.56,fall=1.51)
            puff(s,j*.082,.082,.24,240,1570,grain=2400)
    elif key in ('pick','join','go','point','point-them','minute','over'):
        # The same skip as the title, answered from the opposite side.
        seq,delta,k={
            'pick':([66,69,71],.092,'wood'), 'join':([57,62,66],.114,'pizz'),
            'go':([62,69,74,78],.079,'wood'),'point':([69,71,78],.113,'wood'),
            'point-them':([67,64,57],.129,'pizz'),
            'minute':([71,71,76,76],.181,'wood'),
            'over':([74,69,66,62],.231,'felt')
        }[key]
        for j,n in enumerate(seq):
            x=delta*j
            pan=(j-1)*.155*(-1 if key in ('join','point-them') else 1)
            chip(s,x,n,.26 if j!=len(seq)-1 else .48,1,pan,k)
            if key in ('go','minute','over'):
                chip(s,x,n-12,.4,.67,-pan,'pizz')
                puff(s,x,.088,.135,500,2600)
        if key=='pick':
            voice(s,.096,.327,.37,458,[0,.8,.55,1.39,1,1.2],.18,'ee')
        elif key=='join':
            blob(s,.22,.23,.68,465,878,.18)
        elif key=='go':
            sweep(s,0,.57,.33)
            voice(s,.14,.56,.52,380,[0,.75,.3,1.54,.7,1.62,1,1.34],-.22,'ah')
        elif key=='over':
            for j,n in enumerate(seq):
                s.put(j*delta,instrument('horn',n-12,.18 if j<3 else .48,.82),1,-.15)
            crush(s,.75,.57,.33)
        elif key=='minute':
            whistle(s,.34,.58,.52,[0,510,.16,664,.45,652,.51,584,.61,670,1,650])
    elif key=='count':
        n=[62,66,69][i]
        chip(s,0,n,.29,1)
        blob(s,0,.24,.78,hz(n)*.78,hz(n)/2,bright=.8)
        puff(s,0,.136,.16,440,2900)
        chip(s,.061,n+12,.216,.29+.12*i,.21,'pizz')
    elif key=='step':
        crush(s,0,.114,.59,.04*side,r,uni(.09,.18))
        blob(s,0,.11,.76,218*r,102*r,bright=.56)
        puff(s,uni(.058,.078),.073,.58,840,2300,grain=1650)
    elif key=='dig':
        for j in range(2):
            pos=j*uni(.14,.174)
            crush(s,pos,.23,.8,.32*(-1)**j,r+.15*j,.32)
            blob(s,pos+.067,.127,.55,142*r,315*r,.21*(-1)**j)
        puff(s,.235,.16,.29,520,3300,peak=.22,grain=710)
    elif key=='pat':
        crush(s,0,.116,.38,size=.73*r,peak=.047)
        blob(s,0,.153,1.2,395*r,212*r,bright=.62)
        blob(s,.009,.125,.53,877*r,624*r,.11,rate=3.3)
        puff(s,.027,.098,.23,1380,4700,grain=1300)
    elif key=='ready':
        crush(s,0,.102,.27)
        blob(s,0,.147,1,283,595,bright=.32)
        chip(s,.046,81,.176,.76,.11)
    elif key=='big':
        crush(s,0,.48,.62,size=1.4,peak=.3)
        whistle(s,0,.77,.88,[0,132,.42,360,.51,292,.62,401,.73,348,.86,407,1,370],edge=.55)
        blob(s,.535,.24,.62,160,288)
    elif key in ('throw','heave','fly'):
        heavy=key=='heave'
        near=key=='fly'
        d=.5 if heavy or near else [.245,.221,.233,.248][i]
        start=.101 if heavy else (0 if near else [0,.024,.013,0][i])
        sweep(s,start,d-start,1,side,r*(1.59 if heavy else 1),near)
        if not near:
            crush(s,0,.49*d,.25,size=r)
            blob(s,start+d*.41,d*.37,.74,181*r,531*r if not heavy else 240*r,side*.26)
            if heavy:
                voice(s,0,.261,.71,267*r,[0,.74,.42,1.32,.62,1.47,1,.87],-.17,'oh')
                puff(s,.305,.185,.27,920,3360,side*.41,.18,3500)
    elif key=='warn':
        sweep(s,0,.60,.63,-1,1.49,True)
        for j in range(2):
            whistle(s,.235*j,.29,1,[0,410+j*65,.52,799+j*110,1,660+j*80],edge=.52)
            puff(s,.235*j,.14,.25,170,740)
    elif key in ('hit','boom'):
        huge=key=='boom'
        k=r*(.64 if huge else 1)
        # Momentary flattened face, hollow upward pop, then the little
        # trailing beads of snow that break off and land independently.
        crush(s,0,.29 if huge else .174,.49,size=1.05/k,peak=.069)
        blob(s,0,.27/k,1.29,369*k,99*k,rate=8,bright=.75,fall=4.6)
        lip=[.017,.023,.013,.022,.019][i]
        blob(s,lip,.205/k,1.56,218*k,687*k,rate=[2.62,2.35,2.9,2.67,2.43][i],bright=.71,fall=1.94)
        blob(s,lip*2.3,.15/k,.84,476*k,1142*k,-.22,rate=2.11)
        blob(s,lip*4,.146,.53,676*r,1270*r,.22,rate=2.35)
        for j in range(4 if not huge else 12):
            x=uni(.084,.237 if not huge else .68)
            pan=uni(-.68,.68)
            blob(s,x,.092,.22,uni(350,635)*k,uni(850,1610)*k,pan,rate=2.4)
            puff(s,x,.068,.15,600,3400,pan,grain=2700)
        if huge:
            crush(s,.043,.81,.51,size=.93,peak=.25)
            blob(s,.021,.25,1.27,392*r,864*r,.09,rate=3.1,bright=.64,fall=1.93)
            puff(s,.041,.32,.52,930,4180,-.18,.18,2700)
            blob(s,.085,.68,1,145,60,bright=.81)
            blob(s,.36,.36,.74,133,303,.33)
    elif key=='ouch':
        crush(s,0,.365,1,size=.83*r,peak=.075)
        crush(s,.016,.274,.54,.56,1.27)
        crush(s,.013,.261,.54,-.56,1.27)
        voice(s,.027,.345,.87,405*r,[0,1.34,.28,1,.6,.73,1,.53],.02,'mm')
        blob(s,0,.223,.88,283*r,91*r,bright=.7)
    elif key=='wall':
        crush(s,0,.157,.59,size=r,peak=.063)
        for n,a in [(247,.93),(446,1.13),(718,.42),(1119,.61)]:
            blob(s,0,.19,a,n*r*1.018,n*r,bright=.14,fall=4.8)
            blob(s,.073,.149,a*.42,n*r,n*r*.99,.34,bright=.1)
        puff(s,.044,.233,.26,740,4300,grain=1600)
    elif key=='miss':
        puff(s,0,.194,.83,134,438*r,peak=.237)
        puff(s,0,.087,.36,560,1810*r,grain=1800)
        blob(s,0,.184,.94,514*r,134*r,rate=3.1,fall=1.95)
    elif key=='tumble':
        for j in range(3):
            x=j*(.181-.012*j)*r
            blob(s,x,.21,.94,320*r/(1+j*.19),173*r/(1+j*.16),.21*(-1)**j)
            crush(s,x,.18,.43,.27*(-1)**j)
        whistle(s,.024,.51,.52,[0,365*r,.31,838*r,.6,511*r,.72,590*r,1,170*r],edge=.28)
        crush(s,.472,.32,1,size=1.32,peak=.09)
        blob(s,.472,.32,1.46,243*r,73,bright=.69)
    elif key=='up':
        blob(s,0,.223,.9,147*r,408*r)
        for j in range(5):
            crush(s,.043+j*.077,.144,.53-j*.05,.42*(-1)**j,.75*r)
    elif key=='roll':
        sweep(s,0,.49,.31,side,1.44)
        for j in range(3):
            x=j*uni(.14,.161)
            pan=side*(.37*j-.37)
            crush(s,x,.153,.76,pan,1.35*r)
            blob(s,x,.173,1.06,194*r,94*r,pan)
    elif key=='branch':
        for j in range(4):
            x=.071*j
            blob(s,x,.17,.44,594-60*j,356-j*53,.21,bright=.84)
            puff(s,x,.118,.35,1000,3840,.3,grain=1300)
        puff(s,.091,.813,.57,320,2780,peak=.54)
        for j in range(7):
            x=uni(.421,.81)
            crush(s,x,.37,.49,uni(-.64,.64),uni(.91,1.32))
        blob(s,.61,.52,1.16,180,72,bright=.68)
    elif key=='cheer':
        for j in range(8):
            x=j*.017 if j<4 else uni(.28,.45)
            d=uni(.39,.68)
            shape=[0,.89,.27,uni(1.35,1.75),.63,uni(1.19,1.65),1,uni(.75,1.28)]
            voice(s,x,d,.48,uni(287,526),shape,uni(-.74,.74),['oh','ee','ah'][j%3],.048)
        voice(s,.661,.49,.52,413*r,[0,1,.34,1.61,.72,1.39,1,.97],-.32,'ee',.043)
        for j in range(12):
            crush(s,uni(.14,1.06),.102,.17,uni(-.64,.64),.64)
    elif key=='sulk':
        f=[325,423,267][i]
        voice(s,0,.192,.61,f,[0,1.28,.43,1.17,1,.89],.09,'mm')
        voice(s,.327,.65,.81,f,[0,1.15,.24,1.01,.48,.76,.83,.68,1,.6],-.05,'mm',.05)
        puff(s,.51,.48,.11,360,2240,peak=.36)
    elif key=='laugh':
        f=[391,528,302,455][i]
        n=[4,5,4,3][i]
        for j in range(n):
            x=.75*j/n
            voice(s,x,.82/n,.78-.33*j/n,f*(1-.21*j/n)*uni(.94,1.08),
                  [0,.81,.29,1.24,.54,1.1,1,.72],.12*sin(j*.4),['ah','ee','oh','ah'][i],.014)
            puff(s,x,.56/n,.17,570,2800,peak=.13)
    else:
        raise KeyError(key)


def beds(key,s,d):
    t=clock(d)
    u=t/d
    if key=='dizzy':
        for j,n in enumerate([78,81,83,76,74,81]):
            x=.1+j/3
            pan=.68*sin(x/2)
            chip(s,x,n,.53,.66,pan,'felt')
            f=hz(n)
            whistle(s,x,.42,.25,[0,f*.93,.38,f*1.01,1,f*.94],pan,.09,.15)
    elif key=='slide':
        s.put(0,noise(len(t),175,1580),.58+.13*sin(2*u)+.066*sin(5*u))
        for pan in (-.54,.54):
            s.put(0,noise(len(t),1270,4830,3,4300),.22+.06*sin(3*u+pan),pan)
        for j in range(23):
            puff(s,uni(0,d),uni(.067,.245),uni(.17,.47),110,670,uni(-.38,.38),.34)
        whistle(s,.28,1.61,.22,[0,420,.46,620,.81,578,1,503],-.19,.08,.23)
    elif key=='ice':
        s.put(0,noise(len(t),812,4190,3,5400),.23+.13*sin(2*u))
        for j in range(4):
            x=j*.5+.06
            p=(-1)**j*.43
            f=uni(835,1320)
            whistle(s,x,.39,.41,[0,f*.7,.33,f,.53,f*.97,1,f*.61],p,.18,.22)
            puff(s,x-.081,.48,.64,950,5700,p,.39,3900)
            blob(s,x-.068,.14,.59,410,377,p)
    elif key=='wind':
        for pan in (0,-.87,.87):
            angle=uni(0,1)
            breath=.78+.19*sin(u+angle)+.12*sin(3*u+angle)+.055*sin(7*u)
            s.put(0,noise(len(t),72,429)*breath,1.26 if pan==0 else 1,pan)
            s.put(0,noise(len(t),485,2370)*breath**2,.23,pan)
        for j in range(7):
            puff(s,uni(0,d),uni(1.2,4.6),.21,600,1570,uni(-.8,.8),.48)
    elif key=='fire-camp':
        s.put(0,noise(len(t),97,603),.67+.13*sin(u*5)+.12*sin(u*11))
        for p in (-.58,.58):
            s.put(0,noise(len(t),690,4160,3,4800),.13+.037*sin(3*u+p),p)
        for j in range(186):
            x=uni(0,d)
            a=.19+uni(0,1)**4
            pan=uni(-.62,.62)
            puff(s,x,uni(.013,.094),a,440,uni(1410,5140),pan,.09,1200)
            if j%3==0:
                blob(s,x,uni(.019,.064),a*1.73,uni(405,1350),uni(170,390),pan)
    else:
        raise KeyError(key)


# Family, number of takes, seconds and level of the strongest 120 ms.
CUES = [
 ('tap',1,.1,-24),('move',1,.08,-26),('nope',1,.2,-19),('pick',1,.5,-18),
 ('join',1,.5,-19),('count',3,.3,-16),('go',1,.8,-13),
 ('step',6,.15,-27.5),('dig',3,.4,-24),('pat',4,.18,-23.5),('ready',1,.2,-19.5),
 ('big',1,.8,-18),('throw',4,.25,-23),('heave',2,.5,-18),
 ('fly',3,.5,-22),('warn',1,.6,-14),('hit',5,.35,-17),('ouch',4,.4,-18),
 ('boom',2,.9,-12),('wall',3,.3,-22),('miss',3,.2,-25),
 ('tumble',3,.8,-18),('dizzy',1,2,-25),('up',2,.5,-21),('roll',2,.5,-23),
 ('slide',1,2,-26),('ice',1,2,-26),('branch',1,1.2,-16),
 ('cheer',3,1.2,-18),('sulk',3,1,-20),('laugh',4,.8,-20),
 ('point',1,.6,-21),('point-them',1,.6,-21),('minute',1,1,-15),
 ('over',1,1.4,-14),('wind',1,12,-36),('fire-camp',1,8,-31)]
LOOPS = {'wind','fire-camp','dizzy','slide','ice'}


def render_effects():
    global rng,uni
    for index,(key,takes,d,level) in enumerate(CUES):
        for i in range(takes):
            name=key+str(i+1) if takes>1 else key
            rng=np.random.default_rng(SEED+100*(index+1)+i)
            uni=rng.uniform
            s=Field(d,key in LOOPS)
            if s.loop:
                beds(key,s,d)
            else:
                foley(key,i,s)
            if d<=2:
                s.space(.091 if d<.3 else .129,max(.064,min(d*.64,.34)))
            trim = i*.9 if key=='count' else (uni(-.48,.48) if takes>1 else 0)
            write(name,s,level+trim)


if __name__=='__main__':
    started=time.monotonic()
    OUT=Path(sys.argv[1] if len(sys.argv)>1 else 'out')
    OUT.mkdir(parents=True,exist_ok=True)
    render_score()
    render_effects()
    print(f'Complete in {time.monotonic()-started:.1f}s.')
