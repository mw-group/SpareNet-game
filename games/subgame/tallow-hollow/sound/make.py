"""The Last Night of Tallow Hollow — additional score and Foley.
Run /opt/homebrew/bin/python3 make.py here. All times outside the score are seconds.
"""
import time
import wave
import numpy as np
import base as b
from base import (SR, TAU, OUT, u, clock, env, ramp, curve, hz, unit, unit_scale,
                  filter_audio, noise, modes, db, loudness, truepeak, path,
                  bronze, felt, bow, metal, splinter, Room, Score)

SEED = 27182818


def write(name, x, peak=None):
    loop = peak is None
    if loop:
        b.master(x, True)
        x *= 10**((-18-loudness(x))/20)
        # Control the occasional piano hammer across BOTH sides of the cut.
        step = 49
        excess = np.maximum(0, db(abs(x.reshape(2,-1,step)).max((0,2)))+2.45)
        if excess.max():
            g = np.maximum.reduce([np.roll(excess,i)*(1-i/180 if i>0 else 1+i/22)
                                   for i in range(-22,181)])
            g = np.mean([np.roll(g,i) for i in range(-4,5)],axis=0)
            x *= 10**(-np.interp(np.arange(x.shape[1])/step,np.arange(len(g)),g,period=len(g))/20)
        x -= x.mean(1,keepdims=True)
        x *= 10**(min(-18-loudness(x),-1.69-db(truepeak(x,True)))/20)
        cut = 1+np.argmin(abs(np.diff(x[:,:350])).max(0))
        x = np.roll(x,-cut,axis=1)
    else:
        t = clock(x.shape[1]/SR)
        release = .014 if name.startswith('reload') else min(.08,t[-1]*.19)
        taper = ramp(t/.0006)*ramp(t[::-1]/release)
        for c in x:
            c[:] = filter_audio(c,36,7100,order=6)
            c -= (c*taper).sum()/taper.sum()
            c *= taper
        if name.startswith('step-'):
            # Equalize weight across alternating feet despite gravel and
            # random modal phases changing the crest factor of each step.
            gain = min(-27.8-loudness(x),peak-db(truepeak(x)))
            x *= 10**(gain/20)
        else:
            x *= 10**(peak/20)/truepeak(x)
    assert abs(x).max()<.85
    with wave.open(str(OUT/(name+'.wav')),'wb') as f:
        f.setparams((2,2,SR,0,'NONE','NONE'))
        f.writeframes(np.rint(32768*x.T).astype('<i2').tobytes())
    print('%6.2fs  %s' % (time.monotonic()-start,name),flush=True)


class Cue(b.Effect):
    def save(self,name,peak,wet=.15,space='wood',drive=0):
        if drive:
            self.x[:] = drive*np.tanh(self.x/drive)
        if wet:
            tail = rooms[space].wet(self.x.mean(0))
            self.x += 1.36*wet*tail*unit_scale(self.x)/unit_scale(tail)
        write(name,self.x,peak)


def puff(d,lo,hi,a=.001):
    t = clock(a+5*d+.012)
    return noise(t,lo,hi)*env(t,a,d)


def body(f,d,bend=.12):
    t = clock(.04+d*5)
    return modes(t,f*np.array([1,1.56,2.43,3.35,5.16]),d*np.array([1,.81,.6,.48,.27]),
                 [1,.68,.53,.42,.26],.0016,bend,.012)


def wick(note,d=.39):
    # Thin glass chimney. The first two modes sing in sympathy with the strings.
    t = clock(5*d+.04)
    return modes(t,hz(note)*np.array([1,2.004,2.81,4.145,5.37]),
                 d*np.array([1,.6,.35,.21,.15]),[1,.38,.21,.16,.08],.004)


def finish(s,name,length,scale,amount):
    tail = Room(length,scale).wet(s.send,True)
    s.dry += amount*tail*unit_scale(s.dry)/unit_scale(tail)
    # Preserve the upper pipework when small speakers lose the pedal.
    if name in ('works','tower'):
        for c in s.dry:
            c += .43*filter_audio(np.pad(c,8192,mode='wrap'),398,2040)[8192:-8192]
    write('music-'+name,s.dry)


def organ(n,dur,open_pipe=False):
    # A pair of slightly mistuned ranks on one slowly varying wind supply.
    t = clock(dur+.68)
    breath = noise(t,1.1,6)
    p = TAU*path(t,hz(n)*(1+.00067*breath),1.9,2,3,.54)
    y = np.zeros_like(t)
    for k,g in enumerate(([1,.42,.33,.12,.11,.058,.03] if open_pipe else
                          [1,.082,.47,.046,.26,.03,.073]),1):
        y += g*(np.sin(k*p+.4*k)+.44*np.sin(k*p*1.0022+.61))
    y += .052*noise(t,430,2600)+.24*np.sin(2.98*p)*np.exp(-t/.11)
    return y*(.94+.042*breath)*ramp(t/.28)*ramp(t[::-1]/.75)


def title():
    s = Score(18,60)
    # A single felt hammer close to the listener. Allow a breath at the end of
    # each thought. The answering hand doesn't arrive until the falling fourth.
    s.phrase(.24,b.THEME+b.ANSWER,1.03)
    for at,n,g in [(0,50,.46),(2.14,57,.29),(4,46,.62),(5.91,53,.38),
                   (8,41,.58),(9.56,48,.36),(12,43,.48),(13,50,.28),(14,45,.59)]:
        s.play(at,felt(n,2.5,.5),g,.21,.63)
    for at,n,d,g,p in [
        (-.6,45,4.8,.17,.2),(3.72,53,7.8,.21,-.33),(7.6,48,4.1,.19,.35),
        (11.6,46,2.2,.22,.24),(13.68,49,2.2,.24,.27),(15.65,50,6,.29,.19),
        (16.2,41,4,.23,-.3),(19.8,43,4,.27,-.34),(22,46,2,.18,.21),
        (23.9,45,3.7,.25,.2),(27.7,38,4.8,.21,-.22),(29.7,53,2.6,.19,.41)]:
        s.play(at,bow(n,d,0,False),g,p,.58)
    s.phrase(16.38,[(0,69,1.8),(2,65,1),(3.5,62,.5),(4,58,1.6),(6,62,1.3),
                     (8,64,2),(10.5,61,.8),(12,62,2.6)],.69)
    s.phrase(18.1,[(0,60,1.2),(2,62,1.8),(5.95,57,2.3),(9.82,53,2)],.32,True)
    # A brief glimpse of inhabited houses, in F, over a descending inner line.
    for j,(lo,inner,top) in enumerate([(41,53,60),(40,52,60),(38,53,57),(34,50,53),
                                         (43,55,58),(45,52,55),(38,50,53),(34,46,53)]):
        at = 32+4*j
        s.strings(at-.32,lo,4.17,.295 if j<6 else .18,.04)
        s.play(at+.04,felt(inner,2.34,.45),.47,.18,.47)
        s.play(at+1.52,felt(top,1.57,.3),.32,.27,.53)
        if j<6:
            s.play(at+.44,bow(top,3.34,-1,False),.22,-.39,.6)
    s.phrase(32.15,[(0,72,1.4),(1.5,67,.41),(2,69,1.36),(3.5,65,.39),(4,64,1.5),
                    (6,67,1.25),(8,69,2.6),(11,72,.72),(12,74,2.13),
                    (15,69,.66),(16,70,1.5),(18,65,1.6),(20,64,2.8)],.44,True)
    s.phrase(38.21,[(0,60,1),(2,62,1.8),(4,65,1.35),(6,69,1.6),(8,65,1),
                     (10,62,2.3),(14,61,1.4),(15.45,64,.42)],.81)
    s.phrase(56.2,[(0,74,2.3),(2.83,69,.6),(4,70,2.6),(7,65,.74),
                    (8,64,2.54),(11,61,1.64)],.77)
    s.play(63.8,organ(45,6.8),.18,.04,.79)
    s.play(67.1,felt(52,2.8,.3),.42,.14,.55)
    for at,n,g in [(6,74,.17),(27.96,74,.31),(30.6,81,.14),(44,77,.2),(64,76,.16)]:
        s.play(at,wick(n,1.13),g,.46,.91)
    for at,n,g in [(23.9,45,.15),(54,50,.21),(69.7,45,.13)]:
        s.play(at,bronze(n,9),g,-.39,.92)
    finish(s,'title',4.4,1.27,.36)


def works():
    s = Score(24,60/.72)
    # One eccentric flywheel. A three-beat cam walks against four-beat bars.
    # The regulator loses pressure twice. No regular bright combat transients.
    roots = [38,38,39,33,38,34,31,33, 38,39,36,35,34,31,33,33, 38,38,34,31,39,36,33,33]
    weights = [1,.87,.8,.62,1,.88,.92,.55,.76,.98,1.12,1.06,1,.84,.66,.42,
               .72,.89,1,.88,1.11,.81,.69,.58]
    for j,(n,w) in enumerate(zip(roots,weights)):
        at = j*4
        s.play(at-.42,bow(n,3.04,0,False),.36*w,-.12,.44)
        s.play(at,organ(n+12,2.17),.22*w,.27,.57)
        if j not in (3,7,15,23):
            s.play(at,body(hz(n-5),.38,.052),.97*w,0,.39)
            s.play(at+2.43,bow(n+12,.46,1,True),.29*w,.33,.45)
        if j in (2,6,9,10,11,13,18,20,21):
            s.play(at+.73,bow(n+19,1.91,-1,False),.24*w,-.43,.43)
        if j%4!=3:
            t = clock(2.55)
            valve = noise(t,145,680)+.29*noise(t,870,2610)
            valve *= (.89+.12*noise(t,4,25))*env(t,u(.4,.86),1.06,.59)
            s.play(at+.57,valve,.25*w,(-1)**j*.52,.62)
    for j in range(32):
        at = 3*j
        w = weights[at//4]
        if j in (10,20,21,30):
            continue
        t = clock(1.49)
        # Bearing rub, piston and the much smaller return stroke.
        p = TAU*path(t,74+7*np.sin(TAU*t/2.16),3,1,2,.2)
        rub = (noise(t,87,417)+.47*np.sin(3*p)+.31*np.sin(5*p))*env(t,.18,.38,.3)
        s.play(at-.36,rub,.26*w,-.37,.53)
        s.play(at,body(118,.13,.045),.49*w,-.26,.46)
        s.play(at+.145,metal(384,.044),.13*w,.28,.59)
        s.play(at+1.63,puff(.087,183,840,.026),.29*w,.35,.47)
        if j%3!=1:
            t = clock(2.12)
            pipe = modes(t,[292,447,716,1174,1841],[.52,.29,.35,.16,.082],attack=.008)
            s.play(at+1.71,pipe,.19*w,.44,.67)
    # Interrupted fragments move between the piano and a stopped pipe.
    for at,phrase in [(1.3,b.THEME[:3]),(14.6,b.THEME[3:]),(25,b.ANSWER[:3]),
                       (38,[(0,75,1.5),(2.5,70,.48),(3,71,1.1),(5,65,2)]),
                       (57,b.THEME[1:4]),(71.6,b.THEME[:2]),(82.4,b.THEME[2:])]:
        s.phrase(at,phrase,.51,False,-12)
        pos,n,d = phrase[-1]
        s.play(at+pos+.18,organ(n,1.65),.117,-.46,.9)
    for at,n in [(7,57),(21,58),(31,52),(41,63),(48,62),(65,57),(76,58),(90,61)]:
        s.play(at,filter_audio(bronze(n,6),160,1600),.13,.47,.87)
    finish(s,'works',3.48,1.61,.34)


def tower():
    s = Score(16,50)
    # Low open fifths, then thirds, then a high descant. Each lighting keeps
    # one more pipe singing. The last suspension resolves across the join.
    chords = [(38,45,50),(36,43,55),(34,41,50),(33,40,52),
              (38,45,53),(41,48,57),(43,50,58),(33,45,55),
              (34,41,53),(36,43,52),(38,45,53),(41,48,57),
              (43,50,58),(34,41,53),(33,40,50),(33,40,49)]
    for j,row in enumerate(chords):
        w = [.71,.55,.62,.47,.73,.74,.82,.65,.79,.88,1,.87,.8,.71,.59,.39][j]
        for k,n in enumerate(row):
            if k==2 and j in (0,1,3,15):
                continue
            d = (4.14-.18*k)*s.beat
            s.play(j*4-.31+.11*k,organ(n,d,k==2),w*[.52,.29,.24][k],
                   [-.08,.37,-.44][k],.81)
        if 4<=j<=13:
            s.play(j*4+.08,bow(row[2],3.99,1,False),.184*w,.26,.73)
    for at,n,g in [(-.19,50,.32),(15.77,50,.24),(31.9,46,.23),(47.8,55,.29),(61.6,45,.12)]:
        s.play(at,bronze(n,11.6),g,.18,.98)
    s.phrase(.53,[(0,74,2.4),(3,69,.85),(4,70,2.5),(7,65,.72),
                  (8,64,2.71),(11,62,.86),(12,61,1.9)],.46)
    s.phrase(15.97,[(0,62,2.5),(3,65,.85),(4,69,2.8),(7,72,.86),(8,67,2.1),
                     (10.5,65,1.2),(12,64,2.2)],.26,True)
    for at,n,d in [(16,57,3),(20,60,3.5),(24,62,3.1),(28,61,2.66),
                   (32,62,3.7),(36,64,3.6),(40,65,3.6),(44,69,3.4),(48,67,3.78),
                   (52,65,3.22),(56,64,2.36),(59,61,1.8)]:
        s.play(at,organ(n,d*s.beat,True),.196,-.31,.82)
    s.phrase(32.35,[(0,74,1.5),(2,69,.7),(3,70,1.54),(5,67,2.24),
                     (8,69,2.8),(11,72,.73),(12,77,2.3),(15,76,.9),(16,74,2.9),
                     (20,70,2.64),(24,69,2.24)],.51)
    s.phrase(40.12,[(0,74,3.53),(4,72,3.34),(8,70,3.21),(12,69,2.9),
                     (15,65,.88),(16,64,3.15)],.215,True)
    for at,n in [(15.95,74),(31.94,77),(39.98,81)]:
        s.play(at,wick(n,1.51),.27,.53,.92)
    finish(s,'tower',7.62,2.41,.71)


def moments():
    # The little turn back up to Bb now goes to B natural. Let F hang over
    # the tonic until the very last change to F sharp in the lower voice.
    a = Cue(7.24)
    for at,n,g in [(.002,74,.81),(.84,69,.52),(1.13,71,.69),(1.99,65,.47),
                   (2.31,64,.68),(3.47,62,.85),(3.57,69,.34),(4.26,74,.33)]:
        a.put(at,felt(n,2,g),g,-.1)
    for at,n,d,g,p in [(0,38,1.6,.37,0),(.08,57,1.9,.22,.25),(1.03,43,1.12,.32,.12),
                       (1.06,59,.91,.19,.3),(1.84,53,.48,.22,-.36),(2.14,45,1.3,.28,0),
                       (2.21,52,1.38,.24,.31),(3.26,38,2.18,.34,0),(3.36,54,2.04,.26,-.31),
                       (3.72,57,1.54,.18,.38)]:
        a.put(at,bow(n,d,0,False),g,p)
    # The morning bell retains the hum and prime. Suppress the minor
    # tierce here to leave the major third to the strings.
    bell = bronze(50,4)
    bell -= filter_audio(bell,168,184,order=24)*1.11
    a.put(3.41,bell,.19,.34)
    a.put(3.63,wick(78,.86),.17,-.23)
    a.save('win',-3.6,.42,'nave')

    a = Cue(3.52)
    a.put(.001,puff(.061,460,2640),.26)
    for at,n,g in [(.005,65,.77),(.51,64,.54),(1.14,50,.51)]:
        a.put(at,felt(n,1.25,.36),g,-.1)
    a.put(.21,bow(45,1.29,-1,False),.23,.17)
    a.save('lose',-8.1,.33,'lane')

    a = Cue(1.17)
    a.put(.001,metal(672,.013),.14)
    a.put(.004,wick(74,.123),.67,-.04)
    a.put(.145,wick(81,.198),.49,.09)
    a.save('goal',-14.8,.16)

    # Answer the approved A-D-F pickup with a wider, slower broken chord.
    a = Cue(2.15)
    a.put(.002,metal(555,.038),.31)
    for at,n,g in [(.005,50,.46),(.108,57,.37),(.237,65,.43),(.422,69,.52),(.65,74,.68)]:
        a.put(at,felt(n,.91,g),g,(n-62)*.017)
        a.put(at+.006,wick(n+12,.27),g*.54,-.14)
    a.put(.645,wick(77,.38),.41,.18)
    a.save('find',-4.9,.27,'lane')

    a = Cue(2.78)
    t = clock(.23)
    grit = noise(t,1450,5440)*(.68+.29*noise(t,9,96))*env(t,.071,.085)
    a.put(.025,grit,.67,-.18)
    a.put(.124,splinter(1.44),.41,-.24)
    t = clock(1.97)
    a.put(.16,noise(t,630,3860)*env(t,.023,.18),.44)
    a.put(.19,noise(t,136,620)*env(t,.068,.26),.47)
    flame = (.7+.16*noise(t,4,25))*noise(t,250,1910)
    a.put(.37,flame*env(t,.23,.61,.52),.23)
    for i in range(22):
        d = u()**1.7
        a.put(.17+1.53*d,splinter(u(.7,1.6)),.089*(1-d),u(-.41,.41))
    for at,n,g in [(.31,50,.31),(.41,57,.24),(.64,65,.14)]:
        a.put(at,organ(n,.93),g,u(-.28,.28))
        a.put(at+.026,wick(n+12,.54),g*.64)
    a.save('kindle',-8.3,.23,'lane',1.14)

    a = Cue(.82)
    a.put(.002,body(272,.026,-.33),.51)
    a.put(.011,puff(.052,330,1810),.51)
    drops(a,.014,.12,11,360,.32)
    a.put(.079,body(143,.052,.7),.66)
    a.put(.14,wick(69,.12),.68)
    a.put(.227,wick(74,.125),.52,.11)
    a.save('heal',-6.9,.11,drive=1.1)

    a = Cue(.98)
    # Lots of tiny creases under two broad sheets of moving air.
    for at,d,g,p in [(.002,.112,.67,-.23),(.135,.262,1,.18),(.436,.18,.56,-.06)]:
        t = clock(d)
        shape = ramp(t/(.011 if at<.01 else d*.51))*ramp(t[::-1]/(d*.61))
        y = noise(t,670,5210,[(1310,240,1.2),(2740,390,.88)])
        a.put(at,y*shape*(.59+.16*noise(t,16,117)),g,p)
        for j in range(26):
            pos = u()
            a.put(at+pos*d,puff(u(.001,.005),850,5470),g*u(.16,.55),p)
    a.put(.003,body(382,.022),.32)
    a.save('paper',-11.3,.09)

    a = Cue(1.02)
    a.put(.012,metal(423,.021),.52)
    t = clock(.89)
    gate = curve(t,0,0,.021,1,.1,.52,.139,.052,.17,.66,.27,.24,
                 .32,.11,.69,.1,.72,.31,.77,.084,.89,0)
    y = noise(t,401,3620,[(1160,230,.97)])*(.64+.26*noise(t,4,85))
    for i in range(27):
        b.add(y,u(0,.85),puff(.003,740,3740),u(.35,1.36))
    a.put(.036,y*gate,.74)
    # Squelch opens, a little upward two-note station call peeks through.
    for at,n,d,g in [(.167,69,.102,.43),(.313,74,.176,.5)]:
        t = clock(d+.12)
        p = TAU*path(t,hz(n)*(1-.064*np.exp(-t/.017)),5,9,5,.1)
        a.put(at,(np.sin(p)+.29*np.sin(2*p))*ramp(t/.012)*ramp(t[::-1]/.157),g)
    a.x[:] = np.tanh(a.x*1.25)
    a.save('radio',-12.6,.093)


def drops(a,at,span,count,f,g):
    for i in range(count):
        z = u()**1.62
        k = f*u(.58,1.98)
        d = u(.006,.026)
        t = clock(.13)
        y = modes(t,[k,1.84*k,2.6*k],[d,.68*d,.53*d],[1,.42,.21],.0013,-u(.31,.59),.012)
        y += .38*noise(t,590,3120)*env(t,.001,.006)
        a.put(at+span*z,y,g*u(.46,1)*(1-.68*z),u(-.44,.44))


def actions():
    a = Cue(.19)
    a.put(.001,body(423,.013),.74)
    a.put(.004,metal(1180,.021),.39)
    a.put(.033,wick(86,.026),.21)
    a.save('tap',-15,.074)

    a = Cue(.236)
    a.put(.002,metal(682,.024),.58)
    a.put(.008,puff(.034,190,1540),.47)
    a.put(.068,body(174,.029),.84)
    a.put(.074,metal(481,.027),.78)
    a.save('click',-9.1,.119)

    for coach in (False,True):
        end = 1.6 if coach else 1.1
        a = Cue(end)
        # Release, break, sprung extractor. Small brass rims bounce after ejection.
        for at,f,v in [(.002,711,.55),(.079,327,.69),(.126,239,.53),(.206,967,.39)]:
            a.put(at,metal(f*(.81 if coach else 1.04),.031),v,-.14)
            a.put(at+.005,body(f*.51,.028),.61*v,-.16)
        for j in range(2 if coach else 1):
            for at,v in [(.25,.45),(.389,.26),(.441,.114)]:
                a.put(at+.048*j,metal(1246-142*j,.041),v,.2+.19*j)
        for at in ([.64,1.056] if coach else [.52,.703]):
            a.put(at-.15,puff(.062,360,2820,.037),.27,.16)
            a.put(at-.049,metal(u(810,959),.019),.29,.11)
            a.put(at,puff(.029,470,1790),.38)
            a.put(at+.014,body(185 if coach else 274,.044),.72)
            a.put(at+.028,metal(494 if coach else 712,.028),.59,.09)
        a.put(end-.276,puff(.082,190,2340,.039),.34,-.09)
        a.put(end-.135,body(116 if coach else 193,.034),1.04)
        a.put(end-.131,metal(324,.021),.87)
        a.put(end-.061,metal(820,.02),1.08)
        a.put(end-.049,metal(1132,.013),.72)
        a.save('reload-'+('coach' if coach else 'pistol'),-3.6,.106,drive=1.41)

    a = Cue(.68)
    for at,v in [(.002,1),(.142,.68)]:
        a.put(at,metal(418,.029),v,-.09)
        a.put(at+.038,body(129,.04),v*.99)
        a.put(at+.044,metal(276,.039),v*.78)
        a.put(at+.071,metal(684,.019),v*.43,.1)
    a.save('locked',-6.3,.17)

    a = Cue(3.74)
    for at,f,g in [(.002,274,.91),(.098,171,.62),(.28,326,.73),(.37,197,.47)]:
        a.put(at,metal(f,.108),g,-.25)
        a.put(at+.014,body(82,.129),g)
    t = clock(2.19)
    speed = ramp(t/.43)*ramp(t[::-1]/.37)*(.83+.12*np.sin(t*8)+.04*np.sin(t*23))
    p = TAU*path(t,65+47*speed,31,42,6,.15)
    rub = noise(t,68,427)+.53*noise(t,497,2270)
    for k in [3,5,8,11,14]:
        rub += np.sin(k*p)*(.49+.32*np.sin(13*t+k))*np.exp(-((k*speed-6)/6)**2)
    a.put(.394,rub*speed,.37,.16)
    for i in range(17):
        at = .46+2.07*np.arccos(1-2*i/16)/np.pi
        a.put(at,metal(u(260,314),.072),u(.16,.34),i*.041-.33)
        a.put(at+.035,body(91,.046),.32)
    a.put(2.533,body(67,.184),1.72)
    a.put(2.537,puff(.064,103,1475),.93)
    for at,g in [(2.563,.81),(2.66,.53),(2.791,.32)]:
        a.put(at,metal(193,.13),g,.35)
    a.save('gate',-4.4,.32,'hall',2.09)

    a = Cue(3.46)
    t = clock(2.8)
    steam = (noise(t,920,4720)+.63*noise(t,153,1170))*(.73+.14*noise(t,4,34))
    a.put(.024,steam*curve(t,0,0,.17,.58,.68,.38,.93,.51,1.5,.21,2.8,0))
    for at,g,p in [(.21,.51,-.31),(.56,.62,.29),(.89,1,-.09),(1.21,.69,.38)]:
        b.fracture(a,at,.29,g)
        a.put(at+.086,body(73,.141,.57),g*1.32,p)
        a.put(at+.19,puff(.21,82,581,.04),g,p)
    a.put(1.47,body(58,.21,.67),1.61)
    drops(a,.62,1.33,53,411,.54)
    drops(a,1.49,1.61,68,302,.86)
    a.save('melt-door',-5.1,.275,'hall',2.14)


def larynx(t,f0,tract,opening,rough,air):
    # Asymmetric glottal pulse with alternate-cycle instability and jitter.
    # Crossfade tract responses to the SAME excitation so the vowels join.
    p = path(t,f0*(1+rough*.026*noise(t,14,67)),13,24,5.7,.19)
    phase = p%1
    flow = ramp(phase/.49)*(1-ramp((phase-.49)/.158))
    breath = noise(t,138,4350)
    src = unit(np.gradient(flow))*(1+rough*(.51*np.sin(np.pi*p)+.21*noise(t,9,41)))
    src += breath*(air+.33*phase**4)
    def vowel(row):
        return unit(filter_audio(src,96,4230,list(zip(row,[77,116,181,290],[14,11,7,3.8]))))
    return vowel(tract[0])*(1-opening)+vowel(tract[1])*opening


def voices():
    for i in range(2):
        a = Cue([1.67,1.78][i])
        t = clock([1.07,1.19][i])
        z = t/t[-1]
        pitch = (curve(z,0,218,.11,313,.23,362,.42,281,.55,256,.65,347,.78,296,1,188)
                 if not i else curve(z,0,242,.12,336,.28,283,.42,261,.62,388,.78,343,1,211))
        op = curve(z,0,0,.15,.94,.34,.54,.48,.12,.66,1,.9,.26,1,.06)
        shape = (curve(z,0,0,.063,.56,.17,1,.35,.68,.48,.084,.58,.43,.66,.85,.9,.31,1,0)
                 if not i else curve(z,0,0,.047,.43,.11,.92,.23,.44,.34,.058,.47,.66,
                                     .59,1,.76,.67,.87,.25,1,0))
        y = larynx(t,pitch,([411,1372,2880,3670],[822,2110,3060,3940]),op,.29,.19)
        a.put(.017,y*shape,1)
        a.put(.003,puff(.062,1010,3750,.032),.43)
        a.put(.83+.12*i,puff(.096,680,2160,.038),.31,.13)
        a.save('moan-high'+str(i+1),-4.4,.191,'lane',1.91)

    a = Cue(3.22)
    t = clock(2.41)
    pitch = curve(t,0,64,.21,86,.43,124,.62,112,.91,98,1.14,82,
                  1.31,89,1.55,107,1.88,84,2.19,62,2.41,51)
    op = curve(t,0,.05,.25,.41,.43,1,1.1,.67,1.42,.94,1.76,.6,2.28,.04)
    shape = curve(t,0,0,.15,.2,.31,.75,.49,1,.88,.81,1.19,.44,
                  1.44,.96,1.7,.81,2.12,.39,2.41,0)
    y = larynx(t,pitch,([280,626,1950,2710],[665,1042,2231,3140]),op,1.04,.24)
    lower = larynx(t,pitch*.507,([161,491,1190,2190],[371,725,1480,2580]),op,.86,.12)
    a.put(.03,shape*(y+.59*lower))
    a.put(.057,shape*filter_audio(y,258,2650),.26,-.43)
    a.put(.128,shape*filter_audio(lower,98,1470),.38,.51)
    b.fracture(a,.197,.32,.53)
    b.fracture(a,1.291,.22,.41)
    a.put(.23,body(63,.39,.51),.81)
    a.put(.01,puff(.158,261,2170,.069),.53)
    a.save('roar',-1.86,.35,'nave',1.96)

    for i in range(2):
        a = Cue(.806+i*.057)
        t = clock(.49+.044*i)
        z = t/t[-1]
        breath = noise(t,170,3670,[(601+144*i,141,5),(1390,235,3.3),(2510,305,1.6)])
        breath *= curve(z,0,0,.041,.81,.17,1,.31,.58,.57,.33,.71,.45,1,0)
        huff = larynx(t,(171+24*i)*(1-.41*z),([352,924,1980,3021],
                       [685,1271,2430,3230]),1-z,.76,.72)
        a.put(.004,breath+.63*huff*env(t,.018,.143,.18))
        a.put(.001,body(104+21*i,.064,.76),1.31)
        a.put(.003,puff(.046,217,1871),.72)
        a.save('hurt'+str(i+1),-3.5,.089,drive=2.54)


def rush(a,at,d,g,pitch,pan):
    # The sound of displaced air follows the arm past the ear.
    t = clock(d)
    z = t/d
    amp = ramp(z/.66)*ramp((1-z)/.38)
    for k,f in enumerate([1231,642,249,128]):
        c = f*pitch
        y = noise(t,c*.63,c*1.49)*np.exp(-((z-.36-k*.128)/.219)**2)
        a.put(at,y*amp,g*(.54+.19*k),pan*(1-2*k/3))


def combat():
    for i in range(2):
        a = Cue(1.89+i*.093)
        drops(a,.003,.44,21,322,.57)
        for j,c in enumerate([139,216,385,663,1183]):
            t = clock(.793)
            s = noise(t,c*.54,c*1.67)*(1+.21*noise(t,3,27))
            a.put(.044+j*(.202+.014*i),s*env(t,.264,.32,.32),.69)
        drops(a,.47,.67,25,495,.46)
        b.fracture(a,1.112+i*.094,.183,.67)
        a.put(1.36+i*.077,body(117,.091),.92)
        a.save('rise'+str(i+1),-5.5,.24,'lane',1.81)

        a = Cue(.78)
        a.put(.002,splinter(.78+.15*i),.68)
        a.put(.011,body(183-21*i,.044),.59)
        a.put(.042,puff(.079,680,2630,.035),.58)
        for j in range(5):
            a.put(.032+j*.018,splinter(u(.87,1.3)),.16)
        rush(a,.107,.51,.78,.91+i*.19,.27*(-1)**i)
        a.put(.446,puff(.039,277,1390),.38)
        a.save('strike'+str(i+1),-4.8,.14,'lane',2.24)

        a = Cue(.354+i*.038)
        f = [1411,1680][i]
        t = clock(.39)
        a.put(.002,metal(f*.71,.041),.57)
        a.put(.002,modes(t,f*np.array([1,1.046,1.71,2.63,3.31]),
                         [.087,.061,.102,.043,.022],[1,.33,.62,.37,.18],.0005,-.063,.008))
        a.put(.012,body(547,.021),.37)
        a.save('clink'+str(i+1),-8.3,.129,'lane')

    for i in range(3):
        a = Cue(.243+.014*i)
        f = [181,214,159][i]
        a.put(.001,body(f,.031,.81),1.21)
        a.put(.002,puff(.019,235,940),.72)
        a.put(.004,puff(.009,928,2940),.57)
        drops(a,.013,.056,7,530,.39)
        # A brief suction pop after the muzzle flash, pitched above the report.
        t = clock(.112)
        c = [973,1130,1080][i]
        pop = modes(t,[c,c*1.74,c*2.72],[.022,.014,.009],[1,.71,.57],.001,-.48,.011)
        a.put(.049+.003*i,pop,.68)
        a.save('hit'+str(i+1),-6.4,.093,drive=1.39)

    a = Cue(1.33)
    a.put(.002,body(130,.071,.6),.68)
    a.put(.005,puff(.073,437,2081),.42)
    rush(a,.026,.612,.81,.86,.45)
    t = clock(.91)
    p = TAU*path(t,curve(t,0,427,.2,701,.38,624,.57,357,.91,241),26,12,8,.1)
    a.put(.143,(np.sin(p)+.52*np.sin(2*p)+.39*noise(t,720,1810))*env(t,.15,.423,.32),.72)
    drops(a,.329,.51,15,424,.31)
    a.save('throw',-5.1,.26,'nave',1.51)

    a = Cue(1.24)
    a.put(.002,body(102,.086,.61),1.14)
    a.put(.001,puff(.088,150,1430),.92)
    a.put(.019,puff(.132,760,3020,.042),.47)
    drops(a,.007,.35,43,485,.76)
    drops(a,.24,.76,27,381,.33)
    a.save('splash',-4.6,.16,'hall',1.85)

    a = Cue(.53)
    a.put(.002,metal(437,.018),.47)
    a.put(.011,puff(.04,185,1288),.39)
    rush(a,.003,.338,1.02,1.5,.47)
    a.put(.25,metal(322,.019),.39,-.17)
    a.save('swing',-8.1,.137,drive=2.11)


def arc():
    # A 200 ms hop moves the carriers by integer cycles. Complementary
    # amplitude windows for the mains hum, equal power windows for corona.
    t = clock(.4)
    edge = np.pi*t/.4
    win = np.sin(edge)**.65
    win /= np.sqrt(win**2+abs(np.cos(edge))**1.3)
    phase = TAU*(100*t+.072*np.sin(TAU*15*t)+.029*np.sin(TAU*35*t))
    core = sum(g*np.sin(k*phase+u(0,6)) for k,g in
               [(1,.46),(2,.63),(3,.44),(5,.33),(6,.29),(8,.23),(11,.19),(14,.14),(18,.1)])
    ion = noise(t,328,2470,[(697,130,.61),(1560,410,.42)])*(.62+.103*noise(t,8,95))
    ion += noise(t,1690,4030)*(.15+.13*np.maximum(0,np.sin(phase))**4)
    for at in np.arange(.002,.39,.009):
        b.add(ion,at+u(0,.006),puff(.002,1010,4200),u(.13,.54))
    a = Cue(.4)
    a.put(0,win**2*core+win*ion)
    for i in range(2):
        a.x[i] += .147*win*noise(t,514,2320)
    a.save('arc',-9.2,0)


def materials():
    for i in range(4):
        k = [1.021,.924,1.119,.974][i]
        p = .125*(-1)**i
        toe = [.103,.125,.086,.11][i]
        for iron in (False,True):
            a = Cue(.697 if iron else .52)
            for at,g in [(.004,1),(toe,.48 if iron else .66)]:
                a.put(at,puff(.035,64,411,.004),.62*g,p)
                a.put(at,puff(.014,315,1810),.35*g,p)
                if iron:
                    t = clock(.51)
                    y = modes(t,np.array([138,228,413,729,1247,2016])*k,
                              [.076,.091,.067,.102,.039,.031],[.97,.79,.47,.61,.42,.29],.001)
                    a.put(at,y,g,p)
                    a.put(at+.006,metal(595*k,.036),.42*g,p)
                else:
                    a.put(at,body(152*k,.031),g,p)
                    # A compressed cluster of gravel under the sole, then loose grains.
                    for j in range(31):
                        z = u()**1.41
                        c = u(794,2890)
                        a.put(at+.124*z,puff(u(.002,.009),.54*c,1.61*c),
                              g*(1-.54*z)*u(.057,.258),p+u(-.21,.21))
            if iron:
                a.put(.068,puff(.047,425,2230,.029),.28,p)
                # Thin grating continues to ring after the boot has left it.
                a.put(.022,modes(t,k*np.array([719,1123,1654]),[.129,.087,.063],
                                  [.25,.22,.13],.002),1,p)
                a.save('step-iron'+str(i+1),-8.5,.177,'hall')
            else:
                a.put(.017,puff(.067,342,2190,.054),.5,p)
                a.save('step-dirt'+str(i+1),-8.5,.108,'lane')

    def board(a,at,k,g,p):
        t = clock(.456)
        a.put(at,modes(t,k*np.array([179,296,417,734,1062]),
                       [.049,.069,.041,.03,.019],attack=.001,bend=.066),g,p)
        a.put(at,puff(.026,271,1704),g*.47,p)
        for j in range(7):
            a.put(at+u(0,.067),splinter(k*u(.69,1.53)),g*u(.083,.26),p)
    for i in range(2):
        a = Cue(.59)
        board(a,.002,1.14-i*.28,1,0)
        a.put(.002,splinter(1.19-i*.27),.84)
        a.save('wood'+str(i+1),-6.7,.173,'wood',1.74)

    a = Cue(1.73)
    board(a,.002,.84,1,0)
    for j in range(31):
        a.put(.002+.39*u()**1.8,splinter(u(.56,1.4)),u(.19,.79),u(-.46,.46))
    for at,k,g,p in [(.172,.71,.91,-.28),(.359,1.02,.88,.23),(.507,.84,.64,-.42),
                     (.624,1.29,.57,.46),(.692,.88,.4,-.32),(.872,1.36,.29,.38),
                     (1.09,1.13,.21,-.08)]:
        board(a,at,k,g,p)
    a.save('crate',-3.8,.23,'wood',2.28)

    a = Cue(2.34)
    a.put(.002,splinter(1.51),.7)
    # An intact lamp. Swinging changes both listener distance and radiation.
    t = clock(2.27)
    angle = np.cos(TAU*1.41*t)*np.exp(-t/1.23)
    travel = t+.00072*angle
    for ch in range(2):
        y = sum(g*np.sin(TAU*f*travel)*np.exp(-t/d) for f,g,d in
                [(943,.73,.42),(952,.47,.37),(2126,.57,.32),(3211,.28,.21),(4588,.17,.14)])
        a.x[ch,:len(t)] += y*ramp(t/.002)*(1+(-1)**ch*.32*angle)
    for j in range(5):
        at = .213+j*.353
        a.put(at,metal(614,.041),.28*.72**j,.56*(-1)**j)
        a.put(at+.028,metal(855,.026),.17*.73**j,.49*(-1)**j)
    a.save('glass',-7.1,.212,'lane')


def render():
    global start, rooms
    start = time.monotonic()
    OUT.mkdir(exist_ok=True)
    b.rng = np.random.default_rng(SEED+99)
    rooms = dict(wood=Room(.85,.57),lane=Room(1.48,1.13),
                 hall=Room(2.64,1.52),nave=Room(4.72,2.24))
    for i,fn in enumerate([title,works,tower,moments,actions,voices,combat,arc,materials]):
        b.rng = np.random.default_rng(SEED+i)
        fn()


if __name__ == '__main__':
    render()
