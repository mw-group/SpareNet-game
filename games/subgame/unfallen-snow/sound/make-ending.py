#!/opt/homebrew/bin/python3
"""Render only the last seven cues. Run ending/make.py [destination]."""
import json
import sys
import time
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent))
import make as score
from make import (SR, F, TAU, pitch, hz, U, frames, axis, smooth, window, noise,
                  modes, CHORD, SONG, sin, exp)

score.FORM.update(hut=(20, 4, 60), rope=(32, 4, 80), tomorrow=(28, 3, 72))


def breath(s, bar, beat, notes, gain, pan=0, openness=.1):
    """Sing a phrase on one breath. Carry the same oscillator through each slur."""
    keys, lengths = [], []
    for token in notes.replace('|', ' ').split():
        key, _, beats = token.partition(':')
        if key == '-':
            break
        keys.append(pitch(key))
        lengths.append(float(beats or 1)*s.q)
    marks = np.cumsum([0]+lengths)
    t = axis(marks[-1]+.14)
    f = np.full_like(t, keys[0]-.24)
    f += .24*smooth(t/.115)
    contour = np.ones_like(t)
    for i, (left, right) in enumerate(zip(keys, keys[1:]), 1):
        u = t-marks[i]
        width = .038 + .006*abs(right-left)
        f += (right-left)*smooth(.5+.5*u/width)
        contour *= 1-U(.16,.32)*exp(-(u/(width*1.28))**2)
    # A small amount of breath escapes as the lips close on the last note.
    age = t/marks[-1]
    f += .026*sin(11*t+U(0,6))+.018*sin(6.7*t+.3)-.16*smooth((t-marks[-1]+.13)/.27)
    f += .059*sin(U(29,32)*t+.56*sin(4.1*t))*smooth(t/.49)
    freq = hz(f)
    phase = (np.cumsum(freq,dtype=float)*(TAU/SR)).astype(F)
    x = np.zeros_like(t)
    power = np.zeros_like(t)
    # The title singer's closed vowel moves a little toward the daughter's.
    mouth = openness*(.89+.24*sin(4.4*t+U(0,6)))
    for k in range(1,10):
        h = k*freq
        a = (1.2*exp(-((h-282-103*mouth)/208)**2)
             +(.39+.38*mouth)*exp(-((h-796-135*mouth)/256)**2)
             +(.23+.13*mouth)*exp(-((h-2150)/410)**2)+.11)/k**.91
        x += a*sin(k*phase+U(0,TAU))*(1+.048*sin(U(7,16)*t+U(0,6)))
        power += a*a
    x *= .86/np.sqrt(power)
    x += noise(t,1050,800)*(.041+.056*age**4+.038*exp(-10*t))
    contour *= window(t,.154,.27)*(1-.23*age+.09*sin(3.4*t))
    s.put((bar*s.meter+beat)*s.q, x*contour, gain, pan)


def hut(s):
    # Four attempts, with empty bars between. No sustaining pad in the gaps.
    s.note(2,1.56,'wool','D',3.4,.275,-.13)
    s.line(2,'wool',.5,'-:2.25 A:1.55|-:.12 d:2.2 -:.46 e:.74',pan=.1)
    s.note(3,.51,'felt','F',2.02,.134,-.21)
    s.note(4,.39,'wool','B',1.72,.379,.08)

    breath(s,6,2.94,'A:1.22 d:1.89 e:.63',.391,-.1)
    s.note(7,.61,'wool','D',2.63,.263)
    s.note(8,.25,'wool','G',2.52,.3)
    s.line(8,'felt',.26,'-:.57 B:1.5 A:1.15',pan=.22)

    # She tries beginning at the high half of the tune instead.
    s.note(11,.41,'wool','F',3.15,.382)
    breath(s,11,1.32,'d:1.12 f:1.64 e:.58',.418,.1)
    s.note(12,.4,'wool','B',2.47,.364,-.05)
    s.note(12,1.71,'felt','d',1.34,.158,.24)

    s.note(15,.7,'wool','G',3.03,.346)
    s.note(15,1.61,'wool','B',2.56,.372)
    s.note(16,.13,'wool','D',3.4,.295)
    breath(s,16,.82,'A:1.29 d:1.87',.358,-.07)
    s.note(17,.48,'wool','A',1.6,.237,.17)


def rope(s):
    # Four against three. The bass steps down as the higher strands pull up.
    first = 'B7 B/A G7 Fs Em D/F G6 As B7 B/A G7 Fs'.split()
    second = 'Em G6 B7 B/A G7 D/F Em Fm G6 Fs B7'.split()
    for start, changes in [(2, first),(18, second)]:
        for j, name in enumerate(changes):
            i = j+start
            chord = CHORD[name]
            strain = j/(len(changes)-1)
            if start == 18:
                strain = min(1, .16+strain*1.12)
            if i in (13,28):
                s.part(i,'wool',.59,chord,'0..-----')
                s.part(i,'felt',.32,chord,'-1.-----')
                continue
            s.part(i,'bass',.70,chord,('0..1..0-' if j%3!=1 else '0...1.-1'),gate=.89)
            s.part(i,'cello',.23+.145*strain,chord,'0...' if j%2==0 else '0..-',pan=-.04)
            s.beat(i,'deep',.42+.16*strain,'8-----4-' if j%2==0 else '7--4----')
            # Friction precedes each tug; two more fingers take up the slack.
            s.beat(i,'brush',.12+.09*strain,'--6--4--',-.36)
            s.part(i,'silk',.24+.12*strain,chord,
                   ['-2.1..3.','--3..2-1','-12.3.21'][min(2,int(3*strain))],pan=.37)
            if strain>.32:
                s.part(i,'pizz',.38,chord,'1-2-1-3-' if j%2==0 else '1--2-1-3',pan=-.47)
                s.beat(i,'skin',.278,'---6--3-',.15)
            if strain>.62:
                s.part(i,'pick',.21,chord,'-3-2-1-2' if j%2 else '2-1-3-12',12,1.12,-.32)
                s.beat(i,'rim',.14,'--4--3-4',.37)

    s.line(2,'cello',.51,'A d:1.5 e:.5 B|A:2 F:1.5|G B:2 A|F:3',-12,.98,-.26)
    s.line(4,'hum',.425,'-:1.5 A d:1.5|e B:1.5 A F:.5|G B d:2|c:1.5 A:1.5',pan=.12)
    s.line(6,'bow',.379,'d:2 B A|E:2 A:2|F:1.5 A:.5 B d|e:2 c:1.5|d:2.5 B|c:2',pan=-.43)
    s.line(8,'reply',.473,'- A d:1.5 e:.5|B A:1.5 F:.5 A|B:1.5 d:.5 f e|c:2 B:1.5|B A G E|F:1.4',pan=.37)
    s.line(10,'cello',.36,'G:1.5 B d:1.5|F A B:2|E G B d|c:1.28',pan=-.14)
    s.line(11,'reed',.29,'-:1.5 F B c:.5|d B:.5 G:.5 A B|A:1.15',pan=-.38)

    # One strand stays in the same place in the stereo image throughout.
    breath(s,15,.23,'A d:1.5 e:.5 B:1.5 A F:.5',.59,.09)
    breath(s,17,.31,'A:.5 B A:.5 d c:1.5 A',.56,.09)
    breath(s,19,0,'d f:1.5 e:.5 B d A',.442,.09)
    breath(s,21,0,'G B:.5 A c:.5',.265,.09)
    s.line(18,'bow',.352,'-:1.5 G B:1.5|G:2 B:2|F:2 A:2|B:1.5 A F:.5 A|G B:2 d|A:2.7',pan=-.45)
    s.line(19,'cello',.39,'-:2 D G|B F:1.5 D:.5 F|A:2 F A|B d:1.5 e:.5 B|A F:1.5 D|E:2 G B|A:2.5',pan=.24)
    s.line(20,'reply',.395,'-:2 A d|e:1.5 B A:1.5|B:1.5 d:.5 A G|F A d:1.5 e:.5|B:2 A G|A:2 c:1.5|B:2 G B|c B:1.5 F|F:1.1',pan=.41)
    s.line(23,'reed',.306,'-:1.5 A d:1.5|e B A:2|F:1.5 A:.5 c e|d:2 B G|F A B c|B:1.1',pan=-.34)
    s.line(24,'bow',.38,'G:2 B d|c:1.5 A:.5 F A|G B d:1.5 e:.5|c:1.5 B A:1.5|D:1.68',pan=-.11)
    s.line(26,'hum',.307,'- A d e|B:1.5 A F:.5 A|B:1.35',pan=.06)
    # Ease off at the beginning of each pull, even as the hands multiply.
    for first,last,depth in [(2,13,.23),(18,28,.185)]:
        a,b = frames(first*4*s.q-.19),frames(last*4*s.q)
        u = np.linspace(0,1,b-a,endpoint=False,dtype=F)
        s.buf[:,a:b] *= 1-depth*smooth((1-u)/.96)*smooth(u*(b-a)/frames(.12))


def tomorrow(s):
    # The original eight bars fit into two breaths. A lilt in the lower
    # strings comes from the village, with room left after each long step.
    bars = SONG.split('|')
    breath(s,3,0,'|'.join(bars[:4]),.633,-.04,.54)
    breath(s,7,0,'|'.join(bars[4:]),.635,-.04,.56)
    s.line(2,'silk',.344,'-:1.64 F:.36 A:.66 B:.34',pan=.21)
    for first, changes in [(3,'D G7 B7 A D/F G6 Em D'),(14,'G6 D/F E7 As B7 G6 D/A A')]:
        for j,name in enumerate(changes.split()):
            i = first+j
            ch = CHORD[name]
            s.part(i,'felt',.488,ch,'0..' if j%4!=3 else '0.-',gate=.88)
            if j in (0,3,4,7):
                s.note(i,.054,'wool',ch[1],2.08,.32,.08)
            if j%4!=3:
                s.part(i,'silk',.332,ch,['--2.1.','-1..3.','--3.2.'][j%3],gate=1.08)
            if j in (1,4,5):
                s.note(i,2.66,'pizz',ch[2]+12,.32,.27,-.34)
            if j in (0,2,5):
                s.beat(i,'brush',.096,'--5---',.19,.18)
    s.line(6,'silk',.24,'-:1.66 A:.34 c|d:1.4',12)
    s.line(9,'felt',.212,'-:1.5 B:.5 c|F:1.75',12,pan=.28)
    # The little turn under the tune has a few bars to itself.
    s.line(14,'reed',.454,'B:.66 d:1.34 -:.66 B:.34|A F:.66 A:.34 d|B:1.66 G:.34 E|A:1.65',gate=.81)
    s.line(15,'silk',.27,'-:2 F:.66 A:.34|B:1.5 A:.5 G|E:1.37',12)
    breath(s,17,2.31,'F:.35 A:.34 B:.66 d:1.34 A:.66 B:.34 d:1.66 e:.34 f',.61,.02,.52)
    breath(s,20,0,'e:.66 d:1.34 A c:1.52',.584,.04,.54)
    s.line(21,'silk',.346,'-:1.66 E:.34 A|F:1.55',12)
    s.line(22,'wool',.405,'D:2.5|A:2.32')
    breath(s,22,.61,'A:1.08 d:1.5 e:1.26',.49,.09,.49)


def snowpress(s):
    # The lowest course sags to D. Its upper modes carry the same movement
    # through small speakers. No struck transient at the point of contact.
    t = axis(1.74)
    phase = TAU*hz(pitch('D,'))*(t+.19*(1-exp(-t/.39)))
    for k,amp in enumerate([.95,.67,.55,.7,.44,.34,.18,.13],1):
        env = window(t,.48-.031*k,1.19+.023*k)
        v = sin(phase*k*(1+k*k*.000084)+U(-.3,.3))
        s.put(0,v*env,amp,U(-.15,.15))
    s.brush(0,1.64,277,.51,.32,width=.39)
    s.brush(0,.87,660,.171,.21,-.23)
    s.brush(.21,.96,432,.16,.43,.32)
    s.grains(0,.73,134,920,.091,.61,.82)
    s.brush(0,.091,548,.079,.036)
    s.tone(.385,'D','wool',.31,.51)


def cordtight(s):
    # A short intake of fibre. The other end of the string catches first,
    # then the near end bears down just behind it.
    s.grains(0,.201,51,1350,.129,.26,.89)
    s.brush(0,.236,790,.151,.43,-.21)
    s.pull(0,.269,164,304,.353,-.18,1.41)
    s.wood(.21,347,.218,.021,.12)
    t = axis(.581)
    p = TAU*hz(pitch('d'))*(t-.0026*(1-exp(-t/.011))+.00076*(1-exp(-t/.089)))
    for k,amp,tau in [(1,.82,.148),(2,.43,.109),(3,.32,.079),(4,.18,.064),(6,.12,.026)]:
        s.put(.205,sin(k*p*(1+.00021*k*k))*window(t,.008,.1)*exp(-t/tau),
              amp,.17 if k%2 else -.2)
    s.tone(.273,'a','wool',.305,.113,-.08)


def flake(s):
    # One contact, with a pair of nearly coincident flexural modes.
    t = axis(1.55)
    x = modes(t,hz(pitch("a'")),[(1,.36,.104),(1.006,.22,.18),
              (1.501,.32,.089),(2.69,.29,.043),(4.122,.157,.029),
              (6.41,.068,.016)],attack=.0042)
    s.put(0,x,1,.115)
    s.brush(0,.071,3050,.194,.115,.08,.32)
    s.grains(0,.086,11,2750,.107,.24)
    t = axis(2.28)
    # The faint after-ring takes longer to arrive than the touch lasts.
    for f,amp,pan in [(1174.66,.075,-.44),(1176.24,.047,.52),(1760,.037,.19)]:
        s.put(.035,sin(TAU*f*t)*window(t,.24,1.96)*exp(-1.29*t),amp*.86,pan)
    s.brush(.024,.56,2340,.014,.24,-.2,.28)


def lift(s):
    # Begin in the body of snowpress. Remove the lower partials one by
    # one and let their places be taken by air. All share one exhalation.
    s.grains(0,.44,118,1290,.108,.48)
    s.brush(0,.16,830,.099,.041)
    for i,(center,gain,start,length) in enumerate([
            (186,.431,0,1.42),(362,.346,.135,1.95),(690,.255,.255,2.41),
            (1190,.192,.42,2.79),(2160,.115,.69,2.76),(3490,.062,.98,2.5)]):
        s.brush(start,length,center,gain,.29,(-1)**i*(.05+i*.068),.44)
    t = axis(3.34)
    phase = TAU*hz(pitch('D,'))*(t-.023*(1-exp(-t/.34)))
    for k,start,dur,gain,pan in [(1,0,1.08,.73,0),(2,0,1.51,.56,.06),
                (3,.08,1.87,.562,-.14),(4,.19,2.32,.471,.22),
                (6,.395,2.71,.309,-.33),(8,.62,2.59,.201,.42),
                (9,.85,2.41,.134,-.49),(12,1.07,2.25,.093,.58)]:
        env = smooth((t-start)/(.29+.039*k))*smooth((start+dur-t)/(.74*dur))
        x = sin(phase*k+.39*sin(7*t+k))+.34*sin(phase*k*1.002+.25)
        s.put(0,env*x,gain,pan)
    for pan in [-.73,.73]:
        s.brush(.54,2.92,1630,.066,.51,pan,.63)


# Timing of the diffuse field, send level, loudness (integrated for the
# loops, loudest 80 ms for the effects, as in the original order).
MUSIC = {hut:(1.56,.149,-18.4), rope:(2.28,.26,-18), tomorrow:(1.77,.199,-18.2)}
EFFECTS = {snowpress:(1.8,.82,.146,-20), cordtight:(.8,.48,.156,-22.6),
           flake:(2.5,2.08,.314,-28), lift:(3.5,1.93,.292,-15.1)}


def save_loop(path,x,target):
    # Retain the circular room tail. Taper dither below -90 dBFS so that
    # actual rests also contain digital silence, including across the join.
    x *= 10**((target-score.level(x,True))/20)
    score.limit(x,True)
    blocks = x.reshape(2,-1,441)
    peaks = np.max(np.abs(blocks),axis=(0,2))
    mask = smooth((peaks*32768-.05)/.95)
    dither = score.rng.random(x.shape,dtype=F)-score.rng.random(x.shape,dtype=F)
    dither.reshape(blocks.shape)[:] *= mask[None,:,None]
    pcm = np.rint(x*32767+dither).astype('<i2')
    with wave.open(str(path),'wb') as f:
        f.setparams((2,2,SR,0,'NONE','NONE'))
        f.writeframes(pcm.T.tobytes())


def render(folder):
    then = time.perf_counter()
    folder.mkdir(exist_ok=True,parents=True)
    if folder.resolve()==(HERE.parent/'out').resolve():
        raise ValueError('The original music.json belongs to the first twelve pieces.')
    info = {}
    for i, build in enumerate([*MUSIC,*EFFECTS]):
        score.rng = np.random.default_rng(score.SEED+300+i)
        score.wire.cache_clear()
        score.drum.cache_clear()
        name = build.__name__
        music = build in MUSIC
        if music:
            tail,send,target = MUSIC[build]
            s = score.Score(name)
            info[name] = dict(bpm=score.FORM[name][2],beats_per_bar=s.meter,
                              bars=s.bars,seconds=s.buf.shape[1]/SR)
        else:
            seconds,tail,send,target = EFFECTS[build]
            s = score.Cue(seconds)
        build(s)
        x = s.room(tail,send,.85 if music else .66)
        if music:
            save_loop(folder/(name+'.wav'),x,target)
        else:
            score.save(folder,name,x,target)
        print(name,flush=True)
    (folder/'music.json').write_text(json.dumps(info,indent=2)+'\n')
    print('Rendered in %.2f seconds' % (time.perf_counter()-then))


if __name__ == '__main__':
    render(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'out')
