#!/opt/homebrew/bin/python3
"""Lighter Than the Dead | the lamplighter. Run with an optional destination."""
from pathlib import Path
import json
import re
import subprocess
import sys
import wave

import numpy as np

SR = 44100
FF = '/opt/homebrew/bin/ffmpeg'
SEED = 740195
rng = np.random.default_rng(SEED)


def frames(seconds):
    return round(seconds * SR)


def rms(x):
    return np.sqrt(np.mean(x*x))


def ramp(x):
    x = np.clip(x, 0, 1)
    return x*x*(3-2*x)


def arc(t, a, b, c, power=1):
    """Asymmetrical stroke. The peak can move independently of either end."""
    return (ramp((t-a)/(b-a))*ramp((c-t)/(c-b)))**power


def contour(t, points):
    x, y = np.array(points).T
    i = np.clip(np.searchsorted(x, t)-1, 0, len(x)-2)
    return y[i] + (y[i+1]-y[i])*ramp((t-x[i])/(x[i+1]-x[i]))


def wander(n, rate):
    # Interpolate a circular sequence of random velocities, also for the loops.
    k = max(4, round(n*rate/SR))
    v = rng.normal(size=k)
    u = np.arange(n)*(k/n)
    i = u.astype(int)
    return v[i] + (v[(i+1) % k]-v[i])*ramp(u-i)


def rough(n, *scales):
    z = sum(depth*wander(n, rate) for rate, depth in scales)
    return np.exp(1.5*np.tanh(z/1.5))


# Approximate transfer through each surface in dB at log-spaced frequencies.
# These shape impulses as well as continuous sliding. No room response.
HZ = np.array([60, 150, 300, 550, 950, 1650, 2900, 5100, 8900, 14500, 20000])
SURFACE = {
    'fold':  [-90,-38,-15, -6, -1, -5,-13,-22,-31,-51,-90],
    'flax':  [-90,-56,-30,-17, -8, -3, -6,-12,-23,-46,-90],
    'hair':  [-90,-64,-44,-32,-22,-12, -6, -7,-14,-40,-90],
    'wick':  [-80,-21, -9, -2, -6,-14,-22,-34,-48,-70,-90],
    'oil':   [-90,-55,-29,-17,-10, -6, -9,-18,-30,-55,-90],
    'twist': [-90,-50,-28,-11, -1, -7,-10,-19,-32,-52,-90],
    'fibre': [-90,-65,-40,-23,-13, -4, -6,-10,-20,-46,-90],
    'paper': [-90,-40,-19,-13, -5, -9, -5,-13,-20,-44,-90],
    'hinge': [-90,-48,-20, -8,-13, -3,-12, -9,-21,-42,-90],
    'grain': [-90,-59,-33,-21, -9, -8, -2, -5,-16,-41,-90],
    'stone': [-90,-25, -8, -4, -6,-11,-17,-22,-32,-59,-90],
    'skin':  [-85,-17, -4, -3, -7,-13,-18,-28,-40,-64,-90],
}


def texture(n, mat, rate=0, size=1):
    """Many contacts merge into continuous friction at high sliding speeds."""
    if rate == 0:
        x = rng.normal(size=n)
    else:
        # Sparse slip at the contact points. Nearby points occasionally slip
        # as a group, especially when the twist is under tension.
        m = max(6, round(rate*n/SR))
        index = rng.integers(n, size=m)
        force = rng.uniform(.14, 1, m)*rng.choice([-1, 1], m)
        x = np.bincount(index, weights=force, minlength=n)
        for k in [1, 2, 4]:
            j = (index+rng.integers(2, 25*k, m)) % n
            x += np.bincount(j, weights=force*rng.uniform(-.86,.86,m)/k**.45, minlength=n)

    f = np.fft.rfftfreq(n, 1/SR)
    u = np.log2(np.maximum(1, f)*size)
    level = np.interp(u, np.log2(HZ), SURFACE[mat])
    # Irregular resonances of the little patch currently in contact.
    level += np.interp(u, np.linspace(6,15,88), rng.normal(0,1.9,88))
    y = np.fft.irfft(np.fft.rfft(x)*10**(level/20), n=n)
    return y/rms(y)


def scuff(t, speed, depth, lanes):
    """Friction across irregularly spaced threads, offset across the fold."""
    n = len(t)
    total = np.zeros(n)
    for _ in range(lanes):
        v = speed*rng.uniform(.73,1.28)*rough(n,(11,.23),(93,.27))
        phase = (np.cumsum(v)/SR+rng.random()) % 1
        ridge = np.exp(-((phase-.5)/.146)**2)
        total += ridge*rough(n,(39,.37),(175,.23))
    total /= total.mean()
    gain = (1-depth) + depth*total
    return gain/rms(gain)


def rub_modes(n, density, modes, size=1):
    """Short local bending response to a train of contacts, fully damped
    within milliseconds. Incommensurate modes keep metal and grit unpitched.
    """
    t = np.arange(frames(.017))/SR
    h = np.zeros_like(t)
    for f, amplitude, decay in modes:
        freq = f*rng.uniform(.955,1.045)/size
        h += amplitude*np.sin(2*np.pi*freq*t)*np.exp(-t/decay)
    h *= ramp((.017-t)/.007)
    # Small bursts of unequal force, with an initial contact at the edge.
    m = round(n/SR*density)
    pos = np.r_[0,rng.integers(n,size=m)]
    forces = np.r_[1.,rng.uniform(-.75,.91,m)]
    x = np.bincount(pos,weights=forces,minlength=n)
    y = np.convolve(x,h)[:n]
    return y/rms(y)


class Scene:
    def __init__(self, seconds):
        self.n = frames(seconds)
        self.t = np.arange(self.n)/SR
        self.mid = np.zeros(self.n)
        self.side = np.zeros(self.n)

    def local(self, start, duration):
        i = frames(start)
        return slice(i, i+frames(duration)), np.arange(frames(duration))/SR

    def add(self, region, x, pan=0):
        if region.start:
            # Feather internal contacts too, without moving their start.
            n = min(len(x),frames(.0012))
            x[:n] *= ramp(np.arange(n)/n)
        self.mid[region] += x
        self.side[region] += x*pan

    def dab(self, when, length, gain, mat, peak=.18, rate=0, pan=0, size=1):
        sl, t = self.local(when, length)
        e = arc(t/length, 0, peak, 1, .76)
        self.add(sl, gain*e*texture(len(t), mat, rate, size), pan)

    def linen(self, start, length, gain, peak=.4, size=1, pan=.05, fine=.55):
        # The hollow of a fold leads, then the two faces slide against one
        # another. Very fine trailing edges slip at different speeds.
        sl, t = self.local(start, length)
        u = t/length
        n = len(t)
        e = arc(u, -.036, peak, 1, .78)*rough(n, (12,.12), (47,.08))
        e *= scuff(t, 52+41*e, .29, 5)
        self.add(sl, gain*e*texture(n,'fold', 6900, size), pan*(1-2*u))
        slide = arc(u, .015, peak+.057, .98, .8)
        e2 = slide*rough(n, (19,.21), (76,.16), (215,.1))
        e2 *= scuff(t, 68+109*slide, .51, 4)
        self.add(sl, gain*fine*e2*texture(n,'flax', 3900, size), -pan)
        # Short furrows in the weave, bunched along its length.
        for _ in range(round(5+length*9)):
            x = rng.uniform(.035,.89)
            duration = min(length*(.99-x), rng.uniform(.022,.132))
            self.dab(start+x*length, duration, gain*slide[int(x*n)]*rng.uniform(.13,.4),
                     rng.choice(['fold','flax','flax']), rng.uniform(.19,.64),
                     rng.uniform(850,3800), pan, size*rng.uniform(.82,1.14))

    def hemp(self, start, length, gain, size=1, release=False):
        sl, t = self.local(start,length)
        n = len(t)
        u = t/length
        if release:
            load = 1-ramp(u/.89)
            p = [(0,.06),(.08,.88),(.23,.82),(.42,1),(.76,.28),(1,0)]
        else:
            load = ramp(u/.56)*(1-.48*ramp((u-.72)/.28))
            p = [(0,.045),(.16,.32),(.39,.84),(.52,1),(.69,.72),(.78,.64),(1,0)]
        e = gain*contour(u,p)*rough(n,(15,.12),(64,.12))
        # Three bundles bind together. Motion slows to a few tiny slips.
        drag = texture(n,'twist',2200,size)*(1-.53*load)
        edge = texture(n,'fibre',1400,size*1.07)*(.15+.54*load)
        # A few ridges catch in a row, then the twist stops moving.
        bind = scuff(t, 43+103*load, .57, 2)
        self.add(sl,e*drag*(.4+.6*bind),.052)
        self.add(sl,e*edge*bind,-.068)
        stiff = rub_modes(n, 480, [(840,.82,.00094),(1673,1,.00081),
                                    (2425,.55,.00043),(3570,.44,.00042)],size)
        self.add(sl,e*stiff*(.23+.29*load)*scuff(t, 98+93*load,.54,2),.02)
        for winding in range(3):
            x = rng.uniform(0,.045)
            while x < .95:
                j = int(x*n)
                d = rng.uniform(.009,.038)*(.92+.38*load[j])
                if d < length*(1-x):
                    self.dab(start+length*x,d,e[j]*rng.uniform(.19,.65),
                             'twist' if winding==0 else 'fibre',.16,840,
                             .085*(winding-1),size*(1.4-.55*load[j]))
                x += rng.uniform(.016,.041)*(1+.92*load[j]**2)/length

    def contact(self, start, gain, center, duration, pan=0):
        """A yielding pad absorbs a short compression wave, then spreads."""
        sl, t = self.local(start,duration)
        u = t/duration
        force = (1-np.exp(-t/.0014))*np.exp(-5.7*u)*ramp((1-u)/.32)
        pulse = 0
        for ratio, amp in [(1,.84),(1.43,.58),(2.18,.34),(3.15,.23),(4.81,.16)]:
            phase = center*ratio*rng.uniform(.94,1.06)*(t+.0019*(1-np.exp(-t/.008)))
            pulse += amp*np.sin(2*np.pi*phase)*np.exp(-ratio*2.9*u)
        x = pulse + .63*texture(len(t),'skin') + .3*texture(len(t),'stone')*np.exp(-6*u)
        self.add(sl,gain*force*x,pan)

    def sand(self, start, gain, length, pan=0):
        # One grain catches and rolls across a second facet.
        size = rng.uniform(.83,1.2)
        self.dab(start,length,gain*.54,'stone',.34,1850,pan,size)
        self.dab(start+.16*length,length*.32,gain*.76,'grain',.23,3530,pan,size)
        # A hard edge turns and is immediately smothered by skin.
        sl,t = self.local(start+.22*length,.22*length)
        grain = rub_modes(len(t), 870, [(1270,.7,.00041),(2910,1,.00036),
                                         (4623,.64,.00027),(6880,.53,.00018)],size)
        self.add(sl,.49*gain*grain*arc(t,-.0003,length*.044,length*.22),pan)
        self.dab(start+.58*length,length*.37,gain*.55,'grain',.17,2310,pan,size*.86)


def waiting():
    s = Scene(18)
    n = s.n
    drift = rough(n,(1.2,.105),(7,.07),(46,.055))
    s.mid += .375*drift*texture(n,'fold',7900)
    s.mid += .137*texture(n,'flax',5900)*rough(n,(2,.15),(29,.13))
    s.side += .028*texture(n,'flax')
    # Open sleeve, a small inversion, two hem movements and a long unfurling.
    for at,d,g,peak,size,pan,fine in [
        (.51,2.78,.85,.53,1.16,.067,.47),
        (4.27,2.22,.65,.33,.78,-.1,.84),
        (7.14,2.95,.875,.61,1.23,-.067,.36),
        (10.89,2.39,.76,.45,.94,.083,.65),
        (14.35,2.85,.778,.39,1.05,-.075,.51)]:
        s.linen(at,d,g,peak,size,pan,fine)
    s.linen(8.73,1.24,.42,.52,.94,.09)
    s.linen(15.39,1.77,.425,.51,.85,.066)
    return s


def light(s, start, length, gain, envelope=1):
    sl, t = s.local(start,length)
    n = len(t)
    heat = rough(n,(1.8,.054),(10,.067),(37,.04))
    s.add(sl, gain*envelope*heat*texture(n,'wick'), .012)
    s.add(sl, gain*envelope*.38*texture(n,'oil')*rough(n,(6,.105),(51,.075)), -.043)


def flame():
    # Relatively prime lengths in centiseconds, so both beds realign after 4h41m06s.
    s = Scene(9.37)
    light(s,0,9.37,1)
    for at,g in [(2.134,.86),(7.458,.64)]:
        s.dab(at,.017,g,'flax',.13,4800)
        s.dab(at+.001,.005,g*.77,'grain',.21)
    return s


def cord(i):
    s = Scene(1.2)
    s.hemp(0,[1.166,1.095,1.19][i],1,[.99,1.09,.93][i])
    return s


def slack():
    s = Scene(1.4)
    s.hemp(0,.73,.91,1.04,True)
    s.linen(.33,1.04,.49,.57,1.11,.071,.4)
    for at,g in [(.809,.84),(.846,.54),(.913,.35)]:
        s.dab(at,.132,g,'fold',.16,3300,.03,1.21)
        s.dab(at+.017,.067,.53*g,'twist',.32,1380,-.06)
    return s


def turn(i):
    s = Scene(.9)
    direction = 1-2*i
    s.linen(0,.877,.82,.382,1.06-.13*i,.103*direction,.54)
    sl,t = s.local(.106,.751)
    s.add(sl, .32*texture(len(t),'hair',6600)*arc(t,.0,.292,.751)
          *rough(len(t),(26,.13),(146,.1)), direction*.1)
    s.dab(.214,.345,.75,'flax',.35,4700,-direction*.04)
    # The second sleeve is finer and needs a little brake after the turn.
    sweep = 1+(.12+.22*i)*arc(s.t,.217,.345,.46)
    s.mid *= sweep
    s.side *= sweep
    return s


def takes():
    s = Scene(1.4)
    s.linen(0,.5,.23,.52,.91)
    # A gathered cuff is already moving at the start of the reach.
    s.dab(0,.106,.043,'flax',.07,3300)
    s.contact(.6,1.92,222,.164)
    s.dab(.6,.058,.74,'stone',.045,0,.026,1.17)
    s.dab(.603,.025,.32,'paper',.11,7700)
    # The front of the pressure wave carries the weight. Damp the noisy
    # compression behind it, keeping the seat of the pebble at frame 26460.
    sl,t = s.local(.6,.099)
    wavefront = 2*np.pi*448*(t-.00082)
    core = (1-wavefront**2)*np.exp(-.5*wavefront**2)*ramp(t/.00048)
    s.mid[sl] = 1.48*np.tanh(s.mid[sl]/1.48)*(.64+.36*ramp(t/.048))
    s.mid[sl] += 2.03*core + .86*np.sin(2*np.pi*269*t)*np.exp(-t/.009)*ramp((.095-t)/.025)
    s.linen(.635,.753,.285,.29,1.2,-.063,.43)
    return s


def cannot():
    s = Scene(.9)
    s.linen(0,.42,.36,.36,.96)
    s.dab(.056,.286,.54,'paper',.23,4450,-.062)
    s.dab(.138,.143,.68,'skin',.18,0,.02,.81)
    s.dab(.291,.309,.52,'paper',.54,2140,.033)
    s.dab(.363,.152,.28,'skin',.46)
    # The paper buckles in three places without the seal giving way.
    for x in [.4,.429,.467]:
        s.dab(x,.034,.24,'paper',.31,1800)
        s.dab(x+.013,.009,.36,'paper',.16,750,rng.uniform(-.04,.04),.81)
    return s


def lift(i):
    s = Scene(1.1)
    # Two short, pinched areas of sliding iron, each damped by the hand.
    for at,pan,g,size in [(0,-.087,.65,1.08),(.062+.017*i,.089,.52,.91)]:
        sl,t = s.local(at,.401)
        rub = texture(len(t),'hinge',1850,size)*rough(len(t),(31,.18),(87,.15))
        s.add(sl,g*rub*arc(t,-.01,.127+.033*i,.401),pan)
        drag = rub_modes(len(t), 1130, [(698,.44,.0017),(1464,1,.00124),
                                          (2287,.55,.00106),(3984,.45,.00083),
                                          (5450,.32,.00047)], size)
        angle = arc(t,-.018,.143,.375)
        s.add(sl,.81*g*drag*angle*scuff(t,59+62*angle,.41,3),pan)
        s.dab(at+.02,.048,.43,'hinge',.12,0,pan,size)
        s.dab(at+.266,.054,.32,'hinge',.31,2100,pan,size)
    light(s,0,1.1,.49,arc(s.t,-.018,.46+.061*i,1.09,.89))
    s.linen(.195+.038*i,.849,.6,.51-.058*i,1+.094*i,-.079,.59)
    return s


def sways():
    s = Scene(1.8)
    s.linen(0,.49,1,.193,.86,.147,.82)
    s.linen(.152,1.14,.26,.28,1.17,-.13,.54)
    s.hemp(.807,.62,1.02,.99)
    return s


def toe():
    s = Scene(.7)
    s.dab(0,.336,.22,'skin',.52,4600,.035,.74)
    s.mid += .047*texture(s.n,'skin',3100,.84)*arc(s.t,-.042,.027,.141)
    s.dab(.103,.316,.36,'stone',.56,2660,.01,.87)
    s.sand(.221,.85,.121,-.023)
    s.dab(.302,.265,.18,'skin',.22,0,0,.9)
    return s


def step(i):
    s = Scene(.45)
    ball = [.168,.193,.146,.182][i]
    size = [1.04,.94,.99,1.08][i]
    pan = .058*(-1)**i
    s.contact(0,1.14,294/size,.139,pan)
    s.dab(.002,.077,.52,'stone',.146,4200,pan,size)
    s.dab(.018,ball+.143,.185,'skin',.58,3200,pan,size)
    s.contact(ball,.81,375/size,.152,pan)
    s.dab(ball,.185,.44,'skin',.205,5400,pan,.94*size)
    s.dab(ball+.012,.129,.23,'stone',.25,3100,pan,.83)
    for start in [.009,ball-.011,ball+.043,ball+.103]:
        s.sand(start+rng.uniform(0,.028),rng.uniform(.12,.26),rng.uniform(.024,.057),pan)
    return s


def pieces():
    yield 'cloth', waiting(), -36
    yield 'flame', flame(), -40
    for i in range(3):
        yield f'cord{i+1}', cord(i), -30
    yield 'slack', slack(), -29
    for i in range(2):
        yield f'turns{i+1}', turn(i), -31
    yield 'takes', takes(), -27
    yield 'cannot', cannot(), -31
    for i in range(2):
        yield f'lifts{i+1}', lift(i), -29
    yield 'sways', sways(), -28
    yield 'toe', toe(), -31
    for i in range(4):
        yield f'step{i+1}', step(i), -29


def render(folder):
    folder.mkdir(exist_ok=True, parents=True)
    # Independent dither cannot affect the sequence of gestures.
    noise = np.random.default_rng(SEED+1)
    for name, s, target in pieces():
        x = np.column_stack((s.mid+s.side, s.mid-s.side))
        if name not in ('cloth','flame'):
            x *= (ramp(s.t/.0012)*ramp((s.n/SR-s.t)/.009))[:,None]
        # Gated K-weighted measurement of the exact unpadded take.
        x *= .15/np.max(abs(x))
        result = subprocess.run([FF,'-hide_banner','-nostats','-f','f32le','-ar',str(SR),
                                 '-ac','2','-i','pipe:0','-af','ebur128','-f','null','-'],
                                input=x.astype('<f4').tobytes(), stderr=subprocess.PIPE,check=True)
        level = float(re.findall(rb'I:\s*([-\d.]+) LUFS',result.stderr)[-1])
        x *= 10**((target-level)/20)
        if abs(x).max() > .78:
            raise ValueError(f'{name} needs more headroom')
        # Triangular dither only where there is signal. Preserve silent tails.
        dither = (noise.random(x.shape)-noise.random(x.shape))*np.minimum(1,abs(x)*32768)
        pcm = np.rint(x*32768+dither).astype('<i2')
        with wave.open(str(folder/f'guide-{name}.wav'),'wb') as w:
            w.setparams((2,2,SR,0,'NONE','none'))
            w.writeframes(pcm.tobytes())
        print(f'guide-{name:<9} {s.n/SR:5.2f}s   target {target} LUFS')
    (folder/'music.json').write_text(json.dumps({})+'\n',encoding='utf8')


if __name__ == '__main__':
    render(Path(sys.argv[1]) if len(sys.argv)>1 else Path('out'))
