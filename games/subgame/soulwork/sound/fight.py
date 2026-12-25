#!/opt/homebrew/bin/python3
"""Render the dry Lighter Than the Dead one-shots. All score and envelope times are in ms."""
import math
import sys
import wave
from pathlib import Path
from functools import lru_cache
import numpy as np

SR = 44100
SEED = 6043817
TAU = 2 * np.pi

# Number of takes, length, strongest 80 ms. For the combat ladders
# and dry footsteps use mono RMS above 300 Hz, elsewhere stereo K.
PHONE = {'swing','swing-heavy','hit','hit-heavy','riposte','block',
         'block-heavy','guard-break','step-stone','step-wood','step-iron','step-earth'}
CUES = {
    'swing': (4, 300, -27.1), 'swing-heavy': (3, 500, -23.6),
    'hit': (5, 350, -20.2), 'hit-heavy': (3, 450, -16.6),
    'hit-bone': (3, 250, -18.2), 'hit-stone': (3, 350, -16.6),
    'hit-iron': (3, 400, -16.7), 'block': (4, 350, -20.8),
    'block-heavy': (2, 550, -17.4), 'guard-break': (1, 800, -14.3),
    'parry': (3, 1400, -9.6), 'riposte': (2, 1300, -12.5),
    'roll': (3, 500, -21.5), 'roll-heavy': (3, 800, -18.6),
    'step-stone': (5, 180, -31.5), 'step-earth': (5, 180, -32.4),
    'step-wood': (4, 200, -30.8), 'step-water': (4, 280, -25.1),
    'step-iron': (4, 220, -30.6), 'gear': (4, 180, -31.8),
    'land': (2, 350, -18.8), 'spent': (2, 700, -18.8),
    'hurt': (4, 400, -16.1), 'drink': (2, 1100, -20.2),
    'empty': (1, 400, -22), 'lock': (1, 120, -27),
    'foe-down': (3, 900, -16),
    'death': (1, 3500, -12.5),
    'opened': (2, 800, -13.6), 'stagger': (3, 350, -22.4),
    'heavier': (1, 900, -15.4), 'lighter': (1, 900, -18.4),
    'weight-lost': (1, 2200, -24.5),
}

def frames(ms):
    return round(ms * SR / 1000)

@lru_cache(maxsize=256)
def time(ms):
    return np.arange(frames(ms)) * (1000.0 / SR)

def smooth(x):
    x = np.clip(x, 0, 1)
    return x*x*(3-2*x)

def tail(t, length):
    return smooth((t[-1]-t) / length)

def color(rng, n, lo, hi, slope=3):
    # Independent air, friction and pressure sources. Smooth filter shoulders
    # keep the excitation local, even in very short grains.
    size = 1 << (n+63).bit_length()
    f = np.fft.rfftfreq(size, 1/SR)
    f[0] = 1
    curve = ((1+(lo/f)**(2*slope))*(1+(f/hi)**(2*slope)))**-.5
    curve[0] = 0
    x = np.fft.irfft(np.fft.rfft(rng.standard_normal(size))*curve)[:n]
    return x / max(.00001, np.sqrt(np.mean(x*x)))

# Frequencies, excitation amplitudes and amplitude decay constants.
# Steel flexural modes split under load. Wood loses treble very quickly.
BLADE = [(508,.35,73),(1394,1,110),(2672,.71,91),(4305,.57,55),
         (6330,.4,41),(8721,.22,23),(11488,.12,15)]
PLATE = [(298,.65,42),(454,.72,51),(681,.48,31),(835,1,62),
         (1183,.71,54),(1522,.6,36),(1647,.41,42),(2146,.6,51),
         (2890,.58,28),(3384,.45,24),(4530,.45,23),(5800,.36,17),(7834,.25,12)]
OAK = [(174,1,46),(277,.8,33),(427,.75,27),(564,.51,21),
       (774,.4,19),(1184,.38,14),(1710,.29,9),(2570,.25,5)]
BONE = [(625,.44,13),(987,.73,19),(1540,1,14),(2365,.81,9),
        (2938,.53,12),(4171,.48,8),(6555,.27,6)]
ROCK = [(342,.63,18),(743,.8,11),(1072,.51,11),(1717,.82,8),
        (2758,.94,7),(3650,.6,9),(4967,.42,7),(7044,.32,5)]
STRAP = [(276,.86,24),(389,1,16),(644,.72,14),(907,.55,9),(1651,.4,6)]
RIM = [(391,.85,56),(698,1,53),(1233,.55,41),(1927,.54,29),
       (2516,.43,23),(3168,.32,21),(4910,.21,17)]
# Broad board modes, a thin crossbar, and an iron band riveted to a shield.
BOARD = [(184,.87,48),(372,.59,42),(518,.96,35),(832,.96,27),
         (1127,.65,19),(1518,.59,14),(2330,.4,9)]
GRATE = [(219,1.02,49),(477,.67,43),(972,.63,57),(1768,.73,58),
         (2950,1,66),(4119,.61,51),(5341,.56,36),(7317,.42,21)]
BAND = [(723,.48,37),(1113,.63,52),(1692,1,71),(2245,.58,45),
        (3237,.89,44),(3723,.76,37),(5528,.62,25),(8112,.27,9)]

class Scene:
    def __init__(self, duration, seed, take):
        self.rng = np.random.default_rng(seed)
        self.u = self.rng.uniform
        self.mix = np.zeros((frames(duration), 2))
        self.take = take
        self.side = 1 if take%2 else -1
        self.scale = self.u(.94,1.065)

    def put(self, at, x, gain, pan=0):
        i = frames(at)
        n = min(len(self.mix)-i, len(x))
        if n <= 0:
            return
        p = np.asarray(pan)[:n] if np.ndim(pan) else pan
        v = gain*x[:n]
        self.mix[i:i+n,0] += v*(1-p)
        self.mix[i:i+n,1] += v*(1+p)

    def rub(self, at, dur, gain, lo, hi, rise, fall, pan=0, flutter=.2,
            speed=1, shape=None):
        """One rough surface, optionally slowing down over its stroke."""
        t = time(dur)
        if speed != 1:
            path = np.arange(len(t))*(1+(speed-1)*.5*t/dur)
            z = color(self.rng, math.ceil(path[-1])+2,lo,hi)
            x = np.interp(path,np.arange(len(z)),z)
        else:
            x = color(self.rng,len(t),lo,hi)
        if flutter:
            knots = max(4,round(dur/self.u(2.5,8)))
            grain = np.interp(t,np.linspace(0,dur,knots),self.rng.standard_normal(knots))
            x *= np.clip(1 + flutter*grain, .05, 2.3)
        if shape is None:
            env = smooth(t/rise)*np.exp(-np.maximum(t-rise,0)/fall)
        else:
            env = np.interp(t,*zip(*shape))
        self.put(at,x*env*tail(t,min(16,dur*.24)),gain,pan)

    def modes(self, at, bank, gain, scale=1, sustain=1, pan=0, split=0, width=.035):
        """An impulse spreads through an irregular set of resonant modes."""
        norm = math.sqrt(sum(a*a for _,a,_ in bank)/2)
        for f,a,decay in bank:
            freq = f*scale*self.u(.988,1.012)
            if freq > 16600:
                continue
            tau = decay*sustain*self.u(.88,1.15)
            t = time(round(5.5*tau+2))
            w = TAU*.001*freq*t
            phase = self.u(-.55,.55)
            x = np.sin(w+phase)
            if split:
                x = .83*x+.59*np.sin(w*(1+self.u(.55,1.5)*split)+phase+.9)
            env = np.exp(-t/tau)*smooth(t/.24)*tail(t,tau)
            self.put(at,x*env,gain*a*self.u(.8,1.18)/norm,pan+self.u(-width,width))

    def body(self, at, g, size=1, pan=0):
        # Compression, yielding hide and the shorter resonance in the grip.
        # The first few cycles lose tension. Follow with aperiodic pressure.
        s = size*self.u(.94,1.07)
        for f,drop,d,amp in [(103,110,39,.96),(184,101,32,.73),
                             (318,95,21,.58),(479,135,14,.39)]:
            t = time(round(5*d*s))
            a = t/s
            w = .001*TAU*(f*a+drop*6*(1-np.exp(-a/6)))*self.u(.95,1.05)
            x = np.sin(w+self.u(-.3,.3))
            x += .22*np.sin(2*w+.47)+.095*np.sin(3*w+.9)
            self.put(at,x*smooth(a/.9)*np.exp(-a/d)*tail(t,10),g*amp,pan)
        self.rub(at,165*s,.78*g,94/s,475/s,2.8,29*s,pan,.15)
        self.rub(at+5,110*s,.4*g,295/s,980/s,1.8,17*s,pan,.26)

    def crush(self, at, g, pan=0):
        # A loaded joint gives way in stages. Keep a broad crack in the
        # middle register even when the underlying mass is very large.
        self.rub(at,86,.94*g,535,1670,.63,15,pan,.2,.72)
        self.rub(at+4,127,.69*g,323,720,5,25,pan,.22,.74)
        self.modes(at+2,STRAP,.73*g,1.88,1.08,pan)
        self.grit(at+4,48,.62*g,14,1060,3410,9,pan,1.48)

    def grit(self, at, dur, g, count, lo, hi, length=7, pan=0, curve=1):
        # Stick-slip at changing pressure. A few large grains carry the load.
        for q in self.rng.random(count):
            k = self.u(.68,1.36)
            d = length*self.u(.45,1.65)
            self.rub(at+dur*q**curve,d,g*self.u(.24,1)*(1-.65*q),lo*k,hi*k,
                     min(.48,d*.14),d*.26,pan+self.u(-.1,.1),.12)

    def cloth(self, at, d, g, pan=0):
        r = self.u(.78,1.2)
        self.rub(at,d,g,310*r,1270*r,d*.27,d*.28,pan,.42,.58)
        self.rub(at+3,d*.88,g*.44,1480*r,4670*r,d*.17,d*.2,pan,.45,.7)
        self.grit(at,d*.85,.61*g,round(7+d*.1),770,3630,12,pan)

    def plates(self, at, g, s=1, p=0):
        for dt,amp,k in [(0,1,1),(self.u(9,18),.66,1.32),(self.u(26,49),.45,1.15)]:
            pos = p+self.u(-.08,.08)
            self.modes(at+dt,PLATE,g*amp,s*k*self.scale,.66,pos,.021)
            self.rub(at+dt,24,g*.52*amp,1800,8200,.4,4,pos)

    def swing(self, heavy):
        u = self.u
        peak = u(143,156) if heavy else u(54,76)
        dur = 500 if heavy else 300
        s = (.74 if heavy else 1)*self.scale
        side = self.side
        self.cloth(0,peak*1.48,.18)
        self.modes(0,STRAP,.14,s,.86)
        # Three scales of vortex shed from tip, fuller and hand. Resample
        # along the arc so pitch falls most rapidly as the blade passes.
        for j,(lo,hi,g,lag) in enumerate([(166,450,1,8),(530,927,.76,-2),
                  (1210,1830,.4,-8),(2120,5630,.27,-10),(96,214,.56,14)]):
            t = time(dur)
            c = peak+lag/s
            dist = (t-c)/np.where(t<c,peak*.51,(dur-peak)*(.22+.032*j))
            path = np.cumsum(1-.55*np.tanh(dist*1.52))
            band = color(self.rng,math.ceil(path[-1])+2,lo*s,hi*s)
            x = np.interp(path,np.arange(len(band)),band)
            env = np.exp(-.88*np.abs(dist)**1.55)
            self.put(0,x*env*smooth(t/9)*tail(t,25),g,side*.205*np.tanh(dist*1.42))
        self.cloth(peak+32,dur-peak-32,.14,side*.12)
        self.modes(peak+19,BLADE,.041,s*.96,.56,side*.13)

    def hide(self,at,g,size=1,p=0):
        s = self.scale/size
        self.body(at+1,g,size,p)
        self.modes(at,STRAP,g*.88,s*1.32,1.18,p)
        self.rub(at,42,g*.95,1210*s,5160*s,.35,6,p,.14)
        self.rub(at+2,73,g*.74,558*s,1820*s,1.3,12,p,.19,.62)
        self.grit(at+2,50*size,g*.66,17,1430*s,5870*s,6,p,1.7)
        self.cloth(at+16,176*size,g*.17,p)
        self.modes(at+self.u(6,12),BLADE,g*.08,.97,.39,p)

    def bite(self,big):
        # The edge catches, drags against taut fibres, then slips through.
        # Broad overlapping slip pulses avoid a second pitched thump.
        u,p = self.u,self.side*.085
        s = self.scale*(.82 if big else 1)
        self.hide(0,1,1.2 if big else .97)
        self.rub(0,79,1.24,1190*s,2440*s,.62,19,0,.17,.67)
        self.rub(3,132,1.02,655*s,1230*s,3,34,0,.24,.68)
        self.grit(2,44,.79,23,1620*s,4550*s,7,p,1.5)
        if big:
            self.body(u(13,17),1,1.53)
            self.crush(1,1.36)
            self.modes(22,BONE,.47,.74,.95,p)
            self.rub(12,116,1.26,411,823,6,28,-p,.18,.77)
            # The weight pins the blade for an instant before it twists out.
            t = time(450)
            self.mix *= (1-.64*smooth((t-35)/23))[:,None]
        release = u(108,116) if big else u(56,71)
        span = 1.29 if big else 1
        if big:
            self.rub(66,92,.29,477,1080,41,17,p,.29,.61)
        else:
            self.rub(15,release+25,.46,840*s,2650*s,release*.7,17,p,.4,.54)
        self.rub(release-6,159*span,.65,465*s,1030*s,9,38*span,p,.3,.74)
        self.rub(release,132*span,.57,1110*s,2360*s,2,26*span,p,.24,.51)
        for delay,amp in [(0,.58),(u(8,15),.45),(u(22,32),.31),(u(50,65),.19)]:
            pos = release+delay*span
            self.modes(pos,STRAP,amp,s*u(1.55,2.1),.82,p)
            self.grit(pos,21,amp,10,982,3260,10,p)
        self.cloth(release+39,193*span,.15,-p)
        self.rub(release+71*span,154*span,.22,394,1132,13,39*span,-p,.35,.62)
        if big:
            # Pressure under the hand outlasts the sharp edge. Give the
            # fibres a second, higher band that survives a small speaker.
            pressure,drag,thump = [(1.42,.72,1.96),(1.53,.73,1.77),(.15,.51,1.55)][self.take-1]
            self.rub(3,134,thump,71,221,14,36,0,.09,.71)
            self.rub(4,65,.88,1440,3580,13,24,p,.14,.81)
            self.rub(18,54,.65,829,1960,12,18,-p,.12,.82)
            self.rub(release+17,193,.49,1330,3450,14,59,p,.23,.73)
            self.rub(release+1,181,.63,92,235,7,42,0,.13,.64)
            # The hide stays under shear until the short stop at 65 ms.
            for lo,hi,g in [(513,1330,1.16),(1570,3420,.81)]:
                self.rub(24,44,g,lo,hi,1,1,0,.11,.88,
                         [(0,0),(15,.28),(27,.86),(36,.99),(44,0)])
            self.rub(151,188,drag,507,1430,13,58,-p,.23,.81)
            self.rub(159,132,.36,1610,3600,9,37,p,.32,.7)
            self.rub(4,69,pressure,317,448,11,27,0,.12,.91)

    def hit(self, mat):
        u,s,p = self.u,self.scale,self.side*.1
        if mat in ('hit','hit-heavy'):
            self.bite(mat=='hit-heavy')
        elif mat=='hit-bone':
            self.modes(0,BONE,1.32,s,1.24)
            self.rub(0,28,.8,2050,7900,.23,4)
            self.body(1,.42,.68)
            for dt,g in [(u(8,16),.84),(u(22,39),.54),(u(51,75),.21),(u(98,138),.12)]:
                self.modes(dt,BONE,g,s*u(1.12,1.78),u(.46,.88),p)
                self.rub(dt,20,g*.62,1740,6810,.28,3,p)
            self.grit(6,118,.26,15,2400,7200,4,p,1.5)
        elif mat=='hit-stone':
            self.body(0,.89,.88)
            self.modes(0,ROCK,1.44,s,1.43)
            self.rub(0,115,.96,1190,6500,.26,16,0,.36)
            self.rub(11,169,.44,810,3840,13,48,p,.56,.45)
            self.grit(8,156,.73,45,1530,6600,6,p,1.35)
            self.modes(8,BLADE,.32,.94,.77,p,.009)
            for dt,a in [(u(43,69),.55),(u(125,161),.24),(u(201,237),.11)]:
                self.modes(dt,ROCK,a,u(1.1,1.72),1,p)
                self.grit(dt,51,a*.52,6,1630,6680,5,p)
        elif mat=='hit-iron':
            self.body(0,.61,.78)
            self.rub(0,61,.85,1050,7800,.28,7)
            for dt,g,k in [(0,1,.92),(u(6,13),.71,1.02),(u(31,47),.42,.84),
                           (u(64,83),.23,1.07),(u(101,139),.14,.83)]:
                self.modes(dt,PLATE,g,k*s,1.37,p,.046)
            self.rub(12,180,.31,1640,4830,5,43,p,.56,.57)
            self.modes(1,BLADE,.26,1,.49,-p,.029)

    def block(self,level):
        s = self.scale*[1,.84,.77][level]
        p = self.side*.13
        self.modes(0,OAK,1.19,s,1.34,0,.012)
        self.body(3,.85,1/s)
        self.rub(0,67,.8,963,5130,.25,8)
        self.modes(1,BAND,1.36,self.scale,.89,p,.012)
        self.modes(6,BLADE,.23,1,.45,-p)
        self.modes(.45,RIM,.81,s,1.12,p,.008)
        # A stiff face transmits the impact to a wooden brace, then
        # the rim recoils against the rivets across the shield.
        brace = self.u(25,32)+level*9
        self.modes(3,BOARD,1.22,self.scale,1.13)
        self.modes(brace,BOARD,.96,self.scale*.93,1.12,-p)
        self.rub(brace,78,.49,509,1421,.6,14,-p)
        self.modes(brace+6,BAND,.66,1.02,.78,-p,.009)
        self.plates(self.u(68,85),.18,1.21,-p)
        self.cloth(37,257,.14,-p)
        if level==1:
            self.body(22,.73,1.49)
            self.modes(47,RIM,.64,s,.89,-p,.019)
            self.modes(63,OAK,.57,s,1.1,-p)
            self.plates(108,.36,1.31,-p)
            self.rub(87,408,.21,151,667,42,121,-p,.48,.62)
            self.grit(108,345,.24,64,1070,4400,16,-p)
            self.modes(self.u(289,334),STRAP,.23,.96,1.45)
        elif level==2:
            self.modes(0,BONE,1.4,.84,1.5)
            self.modes(9,PLATE,1.07,1.57,1.69,-p,.032)
            self.body(19,1.08,1.61)
            for dt,a in [(13,.96),(33,.77),(63,.67),(104,.5),(168,.31)]:
                self.modes(dt,OAK,a,self.u(1.21,2.4),.66,p)
                self.rub(dt,48,.9*a,1300,7510,.28,8,p)
            self.grit(2,202,.83,43,1565,6500,9,p)
            self.rub(40,312,.62,496,1260,42,84,p,.43,.35)
            self.plates(218,.43,.77,p*2)
            self.mix *= smooth((592-time(800))/140)[:,None]

    def parry(self):
        # Keep the contact in the centre. The grind across the bevel
        # stops as the longer, unloaded bending modes take over.
        p = self.side*.14
        self.rub(0,54,1.21,1580,10900,.18,7,0,.12)
        self.modes(0,PLATE,1.23,1.28,.53,0,.016)
        self.body(.45,.96,.83)
        self.modes(1,BLADE,.86,1.23,.64,-p)
        self.rub(2,98,.52,2770,6480,8,21,p,.31,1.47)
        self.grit(4,46,.52,13,1920,8670,5,p)
        # One fixed frequency per mode. No beating pairs or pitch drift.
        # Successively higher partials are exposed as the blade clears.
        k = self.u(.994,1.006)
        t = time(1394)
        for f,amp,rise,decay in [(1394,.16,33,215),(2672,.36,54,415),
                (4305,.555,93,584),(6330,.48,112,512),(8721,.287,123,391),
                (11488,.14,82,184)]:
            env = smooth(t/rise)*np.exp(-np.maximum(t-rise,0)/decay)*tail(t,329)
            x = np.sin(TAU*.001*f*k*t+self.u(-3,3))
            self.put(6,x*env,amp*self.u(.95,1.05),self.u(-.13,.13))
        self.modes(11,BLADE,.29,1.174,.72,-p)
        self.rub(2,171,.24,1190,2670,3,25,-p,.34,1.52)
        self.cloth(14,211,.13,p)

    def riposte(self):
        p = self.side*.12
        self.hide(0,1.25,1.31)
        self.body(12,.92,1.63)
        self.crush(2,1.64)
        self.crush(14,1.04,-p)
        self.modes(1,BLADE,.36,1,.88,p)
        self.modes(28,BONE,.59,.64,1.7)
        self.rub(20,241,.41,190,711,15,68,0,.34,.58)
        self.grit(11,173,.48,32,871,3527,12,p,1.61)
        self.cloth(133,316,.116,-p)
        self.modes(248,STRAP,.13,.75,1.9,p)
        # Release at frame 26460. The body lands only after the draw.
        self.modes(600,STRAP,.93,1.48,1.1,p)
        self.rub(600,164,1.03,870,4220,.51,33,p,.28,1.34)
        self.grit(600,126,.57,29,1380,5630,10,p,1.46)
        self.rub(602,264,.87,223,841,24,68,p,.26,.6)
        self.modes(631,BLADE,.33,1,1.19,p)
        self.cloth(711,297,.18,-p)
        self.fall(self.u(875,939),1.66,1.44,-p)

    def foot(self, mat, at=0, g=1, p=0, walking=False):
        u = self.u
        toe = u(32,63)
        s = self.scale
        # Heel load and the softer, wider sole taking the rest of the weight.
        softness = dict(earth=.33,iron=.68,wood=.64,stone=.67).get(mat,1) if walking else 1
        self.body(at,g*.57*softness,.84*s,p)
        self.modes(at,STRAP,g*.51*softness,s,1,p)
        self.body(at+toe,g*u(.24,.4)*softness,.67*s,p)
        self.cloth(at+toe+4,99,g*.087,p)
        if mat=='stone' and walking:
            self.modes(at,ROCK,g*.79,s*1.04,1.09,p)
            self.rub(at,34,g*.73,2330,6470,.26,4,p)
            self.rub(at+toe,50,g*.24,1204,3540,.8,8,p)
            self.modes(at+toe,ROCK,g*.29,s,.78,p)
            self.grit(at+toe+3,45,g*.14,9,2360,5710,4,p)
        elif mat=='stone':
            self.modes(at,ROCK,g*.58,s*.82,1.22,p)
            self.rub(at,51,g*.39,1700,4850,.45,6,p)
            self.rub(at+toe,58,g*.21,953,2790,1.4,11,p)
            self.grit(at+toe+7,48,g*.17,9,1820,5640,5,p)
            self.rub(at+toe+6,59,g*.084,1463,3493,12,15,p,.47,.65)
            self.modes(at+toe,ROCK,g*.17,s*.8,.71,p)
        elif mat=='earth':
            # Soil compacts twice. A few dry stems snap under the toe.
            self.rub(at,151,g*.59,215,826,12,38,p,.34,.67)
            self.grit(at+4,73,g*.28,37,490,1660,15,p)
            self.grit(at+toe,87,g*.26,31,623,2230,13,p)
            self.grit(at+toe+4,59,g*.13,14,2320,5010,8,p)
            self.rub(at+29,149,g*.27,368,1130,29,43,p,.35,.64)
            self.grit(at+80,78,g*.145,21,981,2560,11,p)
        elif mat=='wood':
            self.modes(at,BOARD,1.17*g,s*u(.92,1.04),1.29,p)
            self.modes(at+toe,BOARD,g*.59,s,.93,p)
            self.modes(at+u(5,13),OAK,g*.52,1.69*s,1.21,p+.065)
            self.rub(at+3,70,g*.24,983,2840,1,12,p)
            self.grit(at+toe+8,66,g*.16,11,621,1678,7,p)
        elif mat=='iron':
            self.modes(at,GRATE,.94*g,s,1.19,p,.013)
            self.modes(at+toe,GRATE,g*.5,s,.94,p,.018)
            self.modes(at+toe+u(17,33),GRATE,g*.33,1.18*s,.71,p,.027)
            self.rub(at,37,g*.31,1747,6750,.51,7,p)
            self.grit(at+toe,80,.22*g,23,2400,6390,8,p)
        elif mat=='water':
            self.rub(at,171,g*.42,374,1434,3,44,p,.34)
            self.rub(at+6,226,g*.44,1560,5770,17,59,p,.39,.86)
            self.grit(at,158,g*.29,60,1420,6930,10,p)
            # Tiny, rising, damped cavities distributed across the splash.
            for q in self.rng.random(90):
                f = math.exp(u(math.log(537),math.log(5900)))
                self.bubble(at+4+q**1.65*233,f,g*u(.17,.49)*(1-.68*q),
                            u(3,7)*(1500/f)**.48,p+u(-.29,.29))
            for dt in [u(8,20),u(27,49),u(91,132),u(154,196)]:
                self.bubble(at+dt,u(367,797),g*u(.31,.52)*(1-dt/330),u(9,17),p)
            self.rub(at+95,152,g*.18,1040,3950,21,33,p,.56,1.28)

    def bubble(self,at,f,g,tau,p=0):
        t = time(round(6*tau))
        a = t/tau
        x = np.sin(TAU*.001*f*t*(1+.057*a))*np.exp(-a)*smooth(a/.23)
        self.put(at,x*tail(t,tau),g,p)

    def roll(self,heavy):
        p = self.side*.18
        u = self.u
        t = u(212,257) if heavy else u(119,153)
        rise = u(585,632) if heavy else u(343,371)
        self.cloth(0,t*1.3,.39,-p)
        self.modes(0,STRAP,.49,1.3,1,-p)
        self.grit(1,t*.72,.38,19,840,3350,14,-p)
        self.cloth(t*.46,t*1.94,.43,-p*.57)
        self.fall(t,1.23 if heavy else .86,1.19 if heavy else .93,0)
        self.rub(t+6,rise-t,.37,205,811,37,(rise-t)*.47,0,.4,.59)
        self.cloth(t+39,rise-t+47,.38,.54*p)
        self.grit(t+25,rise-t,.41,38,884,3996,11,p)
        self.foot('stone',rise,.67,p)
        if heavy:
            self.plates(8,.5,.93,-p)
            self.plates(t-67,.33,1.18,-p)
            self.plates(t+2,.93,.78,0)
            self.plates(t+u(86,123),.61,1.07,p*.35)
            self.body(t+150,.54,1.16,p*.6)
            self.plates(rise-87,.32,.92,p)
            self.plates(rise+33,.38,1.09,p)
        else:
            self.modes(rise-46,STRAP,.23,.85,1.11,p)

    def fall(self,at,g,s,p):
        self.body(at,g,s,p)
        self.modes(at,STRAP,g*.64,.88/s,1.84,p)
        self.rub(at,89,g*.41,538,2150,2,17,p)
        self.grit(at+3,126*s,g*.27,22,1037,4010,13,p,1.4)
        self.cloth(at+27,198*s,g*.19,p)
        if s>1.15:
            self.rub(at+1,121,.62*g,376,1034,1.6,24,p,.29,.7)
            self.modes(at+7,STRAP,.52*g,1.64,1.55,p)

    def movement(self,name):
        if name.startswith('step'):
            self.foot(name[5:],p=.041*self.side,walking=True)
        elif name=='gear':
            self.plates(0,.73,1.14,.1*self.side)
            self.modes(self.u(48,75),PLATE,.27,1.53,.42,-.12*self.side)
            self.cloth(0,169,.34)
            self.modes(16,STRAP,.44,1.17,.79)
        elif name=='land':
            self.foot('stone',0,1,-.145)
            dt = self.u(26,47)
            self.foot('stone',dt,1.12,.145)
            self.body(dt+7,.72,1.17)
            self.plates(dt+57,.19,.93,.15)
            self.cloth(dt+21,272,.24)
        else:
            self.roll(name=='roll-heavy')

    def breath(self,at,d,g,s=1,p=0):
        # Unvoiced turbulence passing through three moving formants.
        for lo,hi,a,v in [(325,530,.85,.65),(840,1260,.68,.69),
                          (2170,2920,.39,.88),(3140,5810,.22,.7)]:
            self.rub(at,d,g*a,lo*s,hi*s,d*.116,d*.39,p,.16,v)
        self.rub(at,d,g*.53,181*s,801*s,d*.19,d*.52,p,.17,.66)

    def hurt(self):
        self.fall(0,1.15,1.23,0)
        self.plates(1,.32,.73)
        self.modes(14,PLATE,.23,.68,.45,.09)
        self.body(11,.71,1.44)
        self.breath(self.u(21,37),342,.47,.89)
        self.cloth(126,245,.12,-.1)

    def spent(self):
        # Grip loosening, buckles sliding down, then the hand meets the belt.
        p = self.side*.13
        self.modes(0,STRAP,.58,1.24,1)
        self.cloth(0,176,.32)
        self.plates(19,.31,1.06,p)
        self.rub(22,529,.125,315,1536,57,159,0,.12,.76)
        self.rub(39,436,.06,1800,4220,77,138,0,.14,.72)
        self.rub(102,357,.23,546,1645,39,137,-p,.41,.5)
        self.grit(127,222,.24,29,752,2360,16,-p)
        self.cloth(254,411,.25,-p)
        dt = self.u(408,447)
        self.modes(dt,STRAP,.68,1.14,1.37,-p)
        self.body(dt+3,.42,1.13,-p)
        self.plates(dt+16,.42,.93,-p)
        self.modes(dt+self.u(75,96),PLATE,.21,.89,.72,-p,.018)

    def slosh(self,at,d,g,p):
        # A small wave against the inner wall and entrained air escaping.
        self.rub(at,d,g*.7,369,1250,d*.16,d*.33,p,.29,.77)
        self.rub(at,d*.8,g*.32,1360,4350,d*.24,d*.19,p,.46,.67)
        for q in self.rng.random(32):
            f = self.u(750,3180)
            self.bubble(at+d*.76*q,f,g*self.u(.19,.53)*(1-.57*q),
                        self.u(3,7),p+self.u(-.09,.09))

    def flask(self,empty):
        neck = [(457,1,39),(1178,.5,27),(2253,.35,21),(3478,.28,19)]
        if empty:
            self.modes(0,neck,1,.83,1.67)
            self.rub(0,55,.64,957,4830,.42,6)
            self.modes(98,neck,.52,.83,1.1)
            self.grit(99,26,.23,5,1770,3750,6)
            return
        self.modes(0,STRAP,.57,1.38,.93)
        self.rub(0,109,.47,581,2320,10,36,0,.41,1.67)
        self.grit(1,65,.53,15,830,3790,9)
        dt = self.u(61,84)
        self.modes(dt,neck,.86,1.15,.93)
        self.rub(dt,38,.69,1110,5530,.34,6)
        self.rub(dt,63,.84,303,687,.8,11)
        p = self.side*.1
        self.cloth(115,242,.13,-p)
        self.slosh(147,137,.43,-p)
        self.modes(278,neck,.21,1.15,.66,-p)
        self.slosh(267,109,.23,-p)
        # One short draw at frame 19845. Let the weight of the liquid
        # return to the base as the flask is lowered.
        self.modes(450,neck,.49,1.07,.54)
        self.rub(450,124,.66,282,876,2,29)
        self.rub(450,77,.32,890,2450,1,14)
        self.slosh(450,119,.54,0)
        self.rub(478,146,.31,367,861,12,42,0,.18,.57)
        self.slosh(601,166,.265,p)
        self.modes(681,STRAP,.23,1.34,1.26,p)
        self.cloth(653,354,.089,p)
        for side in [-.22,.22]:
            self.rub(593,507,.14,163,384,134,153,side,.08,.72)

    def foe(self):
        p = self.side*.16
        self.modes(0,STRAP,.34,.83,1.54,p)
        self.grit(0,147,.28,16,771,3550,13,p)
        self.cloth(0,325,.23,p)
        self.breath(8,359,.16,.63,p)
        self.fall(self.u(143,192),.57,.96,p)
        t = self.u(362,447)
        self.fall(t,1.25,1.59,0)
        self.fall(t+self.u(59,97),.62,1.11,-p)
        self.modes(t+112,BONE,.18,.66,1.4,-p)
        self.grit(t+103,202,.16,14,940,3110,11,-p)

    def death(self):
        self.hurt()
        self.cloth(245,522,.19)
        self.fall(568,.61,.89,-.12)
        self.fall(717,.74,1.08,.12)
        self.plates(735,.33,.86,.14)
        self.cloth(808,467,.136,-.21)
        # The same blade as the parry falls flat and skips on the slabs.
        for dt,g,decay in [(1101,.54,1.23),(1232,.32,.91),(1309,.22,.64),(1355,.11,.45)]:
            self.modes(dt,BLADE,g,1,decay,-.26,.006)
            self.modes(dt,ROCK,g*.72,.94,1.2,-.21)
            self.rub(dt,64,g*.85,1207,5810,.37,8,-.24)
        self.grit(1323,220,.13,28,1602,4521,11,-.29)
        self.fall(1587,.74,1.51,.07)
        self.modes(1663,PLATE,.17,.79,.94,.15)
        # The external details recede, leaving a last low rush of air.
        self.breath(1681,1021,.097,.72)
        for p in [-.34,.34]:
            self.rub(1194,2256,.087,112,394,481,607,p,.095,.38)
        self.rub(81,3330,.075,63,209,268,1361,0,.11,.49)
        self.mix *= smooth((3500-time(3500))/912)[:,None]

    def strain(self,at,d,g,knots,pan,shape,overtone=.41):
        # A taut hide dragged over a hollow frame. Vary the speed of
        # friction through three broad resonances, with irregular sticking.
        t = time(d)
        speed = np.interp(t,*zip(*knots))
        jitter = np.arange(0,d+14,14)
        speed *= 1+.036*np.interp(t,jitter,self.rng.standard_normal(len(jitter)))
        path = np.cumsum(speed)
        env = np.interp(t,*zip(*shape))*tail(t,16)
        for lo,hi,a in [(570,772,1),(1100,1360,overtone),(186,355,.62)]:
            x = color(self.rng,math.ceil(path[-1])+2,lo,hi,7)
            self.put(at,np.interp(path,np.arange(len(x)),x)*env,g*a,pan)

    def opened(self):
        # Tension tears at the seam, drops in two short slips, then
        # catches. Leave the intake of air suspended behind the gap.
        p = .12*self.side
        bend = self.u(78,92)
        self.modes(0,STRAP,1.04,1.07,.75,-p)
        self.rub(0,55,.58,570,1040,.45,9,-p)
        self.grit(2,33,.33,11,620,1240,7,-p)
        self.strain(0,221,1,[(0,1.33),(34,1.07),(bend,.82),(142,.59),(221,.54)],0,
                    [(0,0),(5,1),(30,.67),(58,.18),(bend,1),(134,.58),(221,0)],.22)
        self.body(bend,.84,1.42,p)
        self.modes(bend+4,STRAP,.56,.82,1.6,p)
        self.rub(bend,115,.47,345,637,5,38,0,.25,.76)
        # Quiet, unvoiced air, no metal or pitched tail.
        for lo,hi,g,side in [(442,635,.42,-p),(811,1000,.18,p),(1590,2140,.055,0)]:
            self.rub(166,633,g,lo,hi,1,1,side,.11,.83,
                     [(0,0),(51,.12),(146,.78),(270,1),(455,.8),(552,.43),(633,0)])

    def stagger(self):
        p = self.side*.21
        self.modes(0,STRAP,.85,1.44,.87,-p)
        self.cloth(0,159,.56,-p)
        self.rub(4,138,.49,1030,3760,20,42,-p,.49,.57)
        a = self.u(66,99)
        b = self.u(181,224)
        # A slipping toe, a heel searching across the other side.
        for at,g,side in [(a,.67,-p),(b,1.07,p)]:
            self.body(at,g*.61,.84,side)
            self.rub(at,93,g,445,1430,4,18,side,.37,.58)
            self.grit(at,72,g*.57,23,1150,4130,9,side,1.35)
            self.modes(at+7,STRAP,g,1.07,.94,side)
        self.cloth(a+12,222,.34,p)
        self.modes(b+29,PLATE,.24,1.11,.42,p)
        self.rub(b+12,110,.53,2180,4260,7,27,p,.43,.59)
        self.grit(b+14,65,.39,16,2370,5120,9,p)

    def load(self,down):
        # The same buckle and rivet answer one another on both changes.
        # Both pulls run through the same holes in opposite directions.
        for at,g,k,p in [(0,1.14,1,-.1),(42,.92,1.23,.1)]:
            self.modes(at,PLATE,.55*g,k,.64,p,.016)
            self.modes(at,STRAP,g,k*1.28,.92,p)
            self.rub(at,30,.46*g,1100,4300,.5,6,p)
        self.cloth(7,192,.18)
        speeds = [2.46,2.19,1.44,1.26,.81,.66]
        if not down:
            speeds.reverse()
        travel = list(zip([0,88,204,311,453,620],speeds))
        self.strain(80,620,.52,travel,0,[(0,0),(64,.83),(163,.44),(224,1),
                    (295,.65),(388,.32),(450,1),(536,.65),(620,0)])
        for at,k,side in [(158,speeds[1],-.14),(311,speeds[2],.14),(548,speeds[4],0)]:
            self.modes(at,STRAP,.58,k,1,side)
            self.grit(at,58,.21,18,611*k,1560*k,13,side,1.3)
            self.rub(at,102,.26,421*k,865*k,6,32,side,.34,.79)
        if down:
            self.body(315,.48,1.21,-.12)
            self.body(556,1.1,1.56)
            self.modes(577,OAK,.71,.9,1.48)
            self.rub(558,298,.57,232,684,17,84,0,.19,.63)
            self.modes(657,STRAP,.43,.91,1.22,.12)
            self.grit(613,188,.16,24,355,1050,16)
        else:
            self.body(96,.61,1.31)
            self.rub(303,580,.26,1080,1790,239,152,0,.14,1.48)
            self.rub(356,519,.12,2360,3380,196,135,.14,.11,1.32)
            self.grit(558,128,.17,11,1810,3880,13,-.11)

    def weight_lost(self):
        # A distant mass shifting beneath loose earth. As the opening
        # narrows, finer particles disappear before the last low pressure.
        self.modes(0,STRAP,.27,.89,2)
        self.rub(0,1735,.29,172,478,183,723,0,.17,.45)
        self.rub(0,1230,.13,528,1360,44,394,.12,.24,.61)
        for at,g,k in [(47,.39,.92),(213,.62,.78),(341,.49,.68),(614,.33,.54)]:
            self.modes(at,OAK,g,k,1.69)
            self.grit(at,298,g*.58,43,421*k,1570*k,28,.11,1.4)
        for side in [-.22,.22]:
            self.rub(413,1246,.22,316,1031,441,293,side,.44,.4)
            self.grit(584,891,.17,108,397,860,34,side)
        self.rub(1220,578,.31,298,797,169,81,0,.27,.56)
        self.rub(1408,748,.67,79,272,26,169,0,.15,.52)
        self.modes(1429,OAK,.49,.73,1.81)
        self.grit(1458,290,.14,27,410,861,24)

    def render(self,name):
        if name.startswith('swing'):
            self.swing(name=='swing-heavy')
        elif name.startswith('hit'):
            self.hit(name)
        elif name in ('block','block-heavy','guard-break'):
            self.block(('block','block-heavy','guard-break').index(name))
        elif name.startswith(('step','roll')) or name in ('gear','land'):
            self.movement(name)
        elif name in ('empty','drink'):
            self.flask(name=='empty')
        elif name=='lock':
            self.modes(0,STRAP,.67,1.67,.66)
            self.modes(1,ROCK,.63,1.21,.57)
            self.rub(0,25,.31,1250,4460,.32,4)
            self.modes(16,STRAP,.39,1.28,.56)
        elif name=='foe-down':
            self.foe()
        elif name in ('heavier','lighter'):
            self.load(name=='heavier')
        elif name=='weight-lost':
            self.weight_lost()
        else:
            getattr(self,name)()
        return self.mix

@lru_cache(maxsize=12)
def weighting(n):
    # BS.1770 K filter at 44.1 kHz, rendered with zero padding.
    z = np.exp(-1j*TAU*np.fft.rfftfreq(n))
    shelf = (1.53084123005-2.65097999515*z+1.16907907992*z*z)/(1-1.66365511326*z+.71259542807*z*z)
    return shelf*(1-z)**2/(1-1.98916967363*z+.98919903579*z*z)

def strongest(x,phone):
    n = 1 << (len(x)+4095).bit_length()
    if phone:
        y = np.fft.irfft(np.fft.rfft(x.mean(axis=1),n)*(np.fft.rfftfreq(n,1/SR)>=300))[:len(x),None]
    else:
        y = np.fft.irfft(np.fft.rfft(x,n,axis=0)*weighting(n)[:,None],axis=0)[:len(x)]
    power = np.r_[0.,np.cumsum(np.sum(y*y,axis=1))]
    w = frames(80)
    return (0 if phone else -0.691)+10*np.log10(np.max(power[w:]-power[:-w])/w)

def master(x, target, phone):
    # Arrest the very sharpest contacts without changing the whole tail.
    t = np.arange(len(x))*1000/SR
    x *= (smooth(t/.32)*tail(t,min(24,t[-1]*.1)))[:,None]
    x = np.tanh(x/(np.max(np.abs(x))*.86))
    x *= 10**((target-strongest(x,phone))/20)
    knee = .47
    for i in range(3):
        peak = np.abs(x)>knee
        if not peak.any():
            break
        x[peak] = np.sign(x[peak])*(knee+.27*np.tanh((np.abs(x[peak])-knee)/.27))
        if i<2:
            x *= 10**((target-strongest(x,phone))/20)
    return np.rint(x*32767).astype('<i2')

def make(folder):
    folder.mkdir(parents=True,exist_ok=True)
    (folder/'music.json').write_text('{}\n',encoding='ascii')
    count = 0
    for family,(takes,duration,target) in CUES.items():
        for i in range(1,takes+1):
            name = family+str(i) if takes>1 else family
            # Seeding per take keeps unrelated changes out of the other cues.
            identity = 'load' if family in ('heavier','lighter') else name
            scene = Scene(duration,[SEED,*identity.encode('ascii')],i)
            mix = scene.render(family)
            spread = .24 if family in PHONE else .48
            if family=='hit-heavy':
                spread = .06
            samples = master(mix,target+scene.u(-spread,spread),family in PHONE)
            with wave.open(str(folder/(name+'.wav')),'wb') as out:
                out.setparams((2,2,SR,0,'NONE','not compressed'))
                out.writeframes(samples.tobytes())
            count += 1
    print(f'Rendered {count} effects to {folder}')

if __name__=='__main__':
    make(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
