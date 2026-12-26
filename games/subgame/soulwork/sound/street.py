"""Lighter Than the Dead / Early Scale Street. Procedural Foley, no score.
Run with Python 3 and NumPy. All spatial and dynamics processing is offline.
"""
import json
import sys
import wave
import zlib
from functools import lru_cache
from pathlib import Path

import numpy as np

SR = 44100
TAU = 2 * np.pi
SEED = 754291
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else 'out')


def count(d):
    return round(SR*d)


def axis(d):
    return np.arange(count(d))/SR


def unit(x):
    return x / np.sqrt(np.mean(x*x) + 1e-25)


def db(a):
    return 10.**(np.asarray(a)/20.)


def curve(x, *points):
    return np.interp(x, points[::2], points[1::2])


def shape(t, attack, release):
    return np.sin(1.5707963*np.minimum(1, np.minimum(t/attack, (t[-1]-t)/release)))**2


def start(name, seconds, lufs=-25, space='lane', loop=False):
    global title, length, mix, rng, u, level, room, cyclic
    title, length, level, room, cyclic = name, seconds, lufs, space, loop
    mix = np.zeros((2, count(seconds)))
    rng = np.random.default_rng(SEED + zlib.crc32(name.encode()))
    u = rng.uniform


def put(at, x, gain=1, p=0):
    # Positive pan goes right. Keep interaural delays small for phone fold-down.
    for ch, sign in enumerate((-1, 1)):
        i = count(at) + round((1 if title=="weigh-turns" else 9)*max(0, -sign*p))
        sig = gain*np.sqrt(1+sign*np.asarray(p))*x
        if cyclic:
            i %= mix.shape[1]
            a = min(len(x), mix.shape[1]-i)
            mix[ch, i:i+a] += sig[:a]
            mix[ch, :len(x)-a] += sig[a:]
        else:
            a, b = max(0, -i), min(len(x), mix.shape[1]-i)
            if b > a:
                mix[ch, i+a:i+b] += sig[a:b]


def fast(n):
    step = 1 << max(0, int(n).bit_length()-4)
    k = (n+step-1)//step
    return step*(k+(k in (11, 13)))


@lru_cache(64)
def grid(n):
    return np.fft.rfftfreq(n, 1/SR)


def band(f, low, high, slope=3):
    return ((1+(low/np.maximum(1,f))**(2*slope))*(1+(f/high)**(2*slope)))**-.5


def filter_audio(x, lo, hi, order=3, wrap=False):
    n = x.shape[-1] if wrap else fast(x.shape[-1]+2048)
    return np.fft.irfft(np.fft.rfft(x, n)*band(grid(n),lo,hi,order), n)[..., :x.shape[-1]]


def texture(n, fc, width=.68, grain=0):
    """A resonant noise band, with variable contact density (impulses per second)."""
    m = fast(n+256)
    f = grid(m)
    if grain:
        a = np.zeros(m)
        k = max(6, round(m*grain/SR))
        np.add.at(a, rng.integers(0,m,k), rng.normal(size=k))
    else:
        a = rng.standard_normal(m)
    # Log-symmetric pressure response, specified by fractional bandwidth.
    h = 1/(1+((f/float(fc)-fc/np.maximum(f,1))/(2*width))**2)
    return unit(np.fft.irfft(np.fft.rfft(a)*h, m)[128:128+n])


def drift(n, rate):
    marks = max(3, round(rate*n/SR))
    return np.interp(np.linspace(0,marks-1,n), np.arange(marks), rng.normal(size=marks))


def cyclic_drift(n, bumps):
    phase = TAU*np.arange(n)/n
    return unit(sum(np.cos(phase*k+u(0,TAU))*u(.4,1) for k in range(1,bumps+1)))


def rub(at, d, g, fc, end=None, p=0, width=.58, grain=0, motion=.26,
        env=None, attack=None, release=None):
    """Move the centre of friction along a path by overlapping contact patches."""
    t = axis(d)
    n = len(t)
    v = t/d
    centers = [fc] if end is None else np.geomspace(fc, end, max(3, min(8, int(abs(np.log2(end/fc))*2)+2)))
    x = np.zeros(n)
    for i,c in enumerate(centers):
        w = 1 if len(centers)==1 else np.cos(1.5707963*np.minimum(1,abs(v*(len(centers)-1)-i)))
        x += texture(n,c,width,grain)*w
    mod = np.clip(1+motion*(drift(n,39)+.45*drift(n,137)), .06, 2.6)
    if env is not None:
        mod *= curve(v,*env)
    w = shape(t, attack or min(.045,d*.26), release or min(.085,d*.33))
    put(at, x*w*mod, g, p)


# Natural modes are inharmonic. Each impact excites a different set of nodes.
# Entries are frequency ratio, pressure, relative decay time.
MODES = {
    'board': [(1,1,1),(1.61,.64,.9),(2.58,.84,.68),(3.14,.43,.52),(4.72,.52,.42),(6.86,.38,.26),(10.7,.25,.18)],
    'peg': [(1,1,1),(1.48,.6,.73),(2.73,.75,.53),(4.21,.55,.46),(6.54,.25,.32)],
    'pan': [(1,.46,.7),(1.534,1,.98),(1.566,.57,.9),(2.398,.56,1),(3.66,.63,.59),(4.17,.28,.56),(5.84,.34,.54),(8.36,.23,.34),(10.41,.17,.25)],
    'link': [(1,.83,1),(1.32,.6,.75),(2.06,1,.68),(2.87,.74,.48),(3.59,.41,.55),(5.44,.32,.26)],
    'iron': [(1,1,1),(1.27,.57,.93),(2.51,.56,.65),(3.31,.47,.5),(5.88,.39,.52),(8.95,.28,.37),(13.87,.24,.31),(18.03,.19,.23)],
    'pot': [(1,1,1),(1.076,.51,.8),(2.673,.51,.69),(4.17,.29,.42),(4.86,.18,.53)],
    'line': [(1,1,1),(2.01,.7,.87),(3.04,.6,.7),(4.12,.37,.54),(6.47,.26,.4)]
}


def hit(at, kind, f, g, decay=None, p=0, hard=1):
    # Decay is time to -8.7 dB. Finite contact patch plus body and edge transients.
    td, color, rough = {'board':(.035,940,.72),'peg':(.016,2120,.78),
        'pan':(.165,3180,.32),'link':(.037,4110,.5),'iron':(.067,1730,.66),
        'pot':(.108,2360,.29),'line':(.14,1230,.41)}[kind]
    td = decay or td
    t = axis(5.6*td+.006)
    x = np.zeros_like(t)
    for r,a,b in MODES[kind]:
        freq = f*r*u(.991,1.009)
        if freq > 13500:
            continue
        x += a*u(.63,1.28)*np.exp(-t/(td*b*u(.83,1.16)))*np.sin(TAU*freq*t+u(-.62,.62))
    x = unit(x)*np.sqrt(.008/td)
    n = min(len(t),count(.06))
    x[:n] += (texture(n,color*hard,.84)*1.9 + texture(n,f,.62))*rough*np.exp(-t[:n]/(.0055+.004/hard))
    put(at, x*shape(t,.00068/hard,.009),g,p)


def strain(at,d,g,f,end,p=0,wood=True):
    """Stick-slip under load. Slipping teeth excite fixed resonances in the support."""
    t = axis(d)
    n = len(t)
    v = t/d
    speed = np.geomspace(f,end,n)*np.clip(1+.052*drift(n,33)+.024*drift(n,123),.6,1.35)
    phase = TAU*np.cumsum(speed)/SR
    buzz = sum(np.sin(phase*k+u(-2,2))*k**-.72 for k in range(1,7))
    tears = np.clip(.76+.53*drift(n,76)+.42*drift(n,19),.02,2)
    pulse = np.zeros(n)
    j = np.where(np.diff(np.floor(phase/TAU))>0)[0]
    pulse[j] = u(.15,1.3,len(j))
    m = fast(n+1024)
    fr = grid(m)
    h = sum(a/(1+1j*(fr-c)/b) for c,b,a in ([(296,31,1),(586,43,.7),(1193,84,.47),(2132,180,.23)]
            if wood else [(704,28,.6),(1331,39,.7),(2010,65,.42),(3277,96,.42)]))
    fibers = np.fft.irfft(np.fft.rfft(pulse*tears,m)*h,m)[:n]
    x = .37*unit(buzz)*tears + unit(fibers) + .47*texture(n,950 if wood else 2220,.68,1900)
    put(at, x*shape(t,min(.024,d*.18),min(.046,d*.34)),g,p)


def cloth(at,d,g,p=0,wet=False):
    rub(at,d,g,410 if wet else 780,u(280,570),p,.79,1000, .38)
    rub(at+.005,d*.86,g*.56,1880,u(960,3140),p,.69,3900,.42)
    for a in u(.03,.77,4):
        rub(at+d*a,d*u(.09,.22),g*u(.22,.52),u(740,2070),p=p,grain=940)


def drop(at,g,p=0):
    t = axis(.095)
    f = u(880,1340)
    x = np.sin(TAU*f*t*(.79+4.2*t))*np.exp(-t/.012)
    put(at,x*shape(t,.001,.015),g,p)
    rub(at,.054,g*.67,2150,610,p,grain=620,attack=.001)


def links(at,d,g,k=6,f=1510,p=0):
    for a in np.sort(u(0,1,k)):
        hit(at+d*a,'link',f*u(.78,1.32),g*u(.34,1)*(1-.53*a),u(.013,.048),p+u(-.1,.1))


def board(at,g,p=0,f=207):
    hit(at,'board',f*u(.91,1.1),g,u(.023,.043),p)
    hit(at+u(.001,.005),'peg',f*u(2.3,3.1),g*.45,u(.009,.02),p)


def pan(at,g,p=0,f=431,td=.136):
    hit(at,'pan',f,g,td,p)
    hit(at+.003,'iron',f*.56,g*.46,.039,p)
    links(at+.006,.057,g*.31,3,p=p)


def thud(at,g,p=0,f=97):
    rub(at,.119,g*1.6,f,f*.69,p,width=.38,motion=.07,attack=.002,env=(0,1,.18,.77,1,0))
    rub(at,.074,g,395,193,p,attack=.0015,motion=.18,env=(0,1,.2,.6,1,0))
    hit(at,'board',f*1.38,g*.48,.025,p,.65)


# Outdoor lane, interior through paper and plaster, space under the boards,
# enclosed yard, and distant sources. Tail given as RT60 in seconds.
SPACES = {'lane':(.42,.16,8000,62), 'wall':(.41,.43,2150,118),
          'under':(.25,.27,4800,82), 'well':(.69,.28,7100,68),
          'far':(.91,.52,2490,94),'sky':(1.25,.25,5600,47),
          'attack':(.28,.11,8800,81),'air':(.55,.13,6150,68)}


def space_audio():
    rt, wet, hi, lo = SPACES[room]
    n = mix.shape[1]
    m = n if cyclic else fast(n+count(rt))
    f = grid(m)
    mid = np.fft.rfft(mix.mean(axis=0),m)
    t = axis(rt)
    # Matched early reflections, decorrelated late field. The upper partials die first.
    times = u(.005,.049,9)*min(1.6,rt/.48)
    signs = rng.choice([-1,1],9)
    for ch in range(2):
        impulse = rng.normal(size=len(t))*shape(t,.027,.023)*np.exp(-6.91*t/rt)
        impulse *= .94/np.linalg.norm(impulse)
        for a,s in zip(times,signs):
            impulse[count(a+u(-.0018,.0018))] += .34*s*np.exp(-7*a)
        ir = np.fft.rfft(impulse,m)*band(f,104,hi*.55,2)
        dry = np.fft.rfft(mix[ch],m)
        h = band(f,lo,hi,2.2)
        if room in ('wall','under','far'):
            h *= .75+.28/(1+((f-462)/197)**2)+.19/(1+((f-817)/127)**2)
        mix[ch] = np.fft.irfft(h*(dry+wet*mid*ir),m)[:n]


def kw(f):
    # BS.1770 high shelf and RLB sections, coefficients for 44100 Hz.
    z = np.exp(-1j*TAU*f/SR)
    shelf = (1.53084123-2.650979995*z+1.16907908*z*z)/(1-1.66365511*z+.712595428*z*z)
    return np.abs(shelf*(1-z)**2/(1-1.989169674*z+.989199035*z*z))


def loudness(x):
    n = fast(x.shape[-1]+512)
    y = np.fft.irfft(np.fft.rfft(x,n)*kw(grid(n)),n)[:,:x.shape[-1]]
    c = np.r_[0,np.cumsum(np.sum(y*y,axis=0))]
    k = count(.4)
    blocks = (c[k::k//4]-c[:-k:k//4])/k
    blocks = blocks[blocks>1.e-9*blocks.max()]
    return -.691+10*np.log10(blocks[blocks>=blocks.mean()*.1].mean())


def high(x):
    return filter_audio(x,300,17000,6,cyclic)


def finish(warn=None, peak=None, quiet=None):
    space_audio()
    if not cyclic:
        t = axis(length)
        mix[:] *= shape(t,.00038,.002 if warn else min(.064,.068*length))
        if quiet is not None:
            mix[:] *= curve(t,0,1,quiet-.048,1,quiet,0)
    if warn:
        warning_profile(warn)
    else:
        if peak is not None:
            # Keep the impact transient distinct from loose debris and reflections.
            t = axis(length)
            v = max(abs(mix[:,abs(t-peak)<.004]).ravel())
            mix[:] *= .68 + .32*np.exp(-((t-peak)/.005)**2)
            # Let the initial contact through and ride down any late secondary peak.
            tail = np.max(abs(mix[:,abs(t-peak)>.006]))
            if tail>.84*v:
                mix[:] *= curve(abs(t-peak),0,1,.004,1,.009,.84*v/tail)
        mix[:] *= db(level-loudness(mix))
    # Keep the close-up impacts out of the rooms. Soft saturation also keeps
    # the brief ping of the falling drop from jumping out in the yard.
    if room=='wall' or title.startswith(('hung-near','weigh-near')):
        mix[:] = .39*np.tanh(mix/.39)
        mix[:] *= db(level-loudness(mix))
    # A soft knee only on the largest displacements.
    for _ in range(3 if title=="weigh-lands-weight" else 2):
        if abs(mix).max()<.696:
            break
        magnitude = np.abs(mix)
        mix[:] = np.where(magnitude>.59, np.sign(mix)*(.59+.126*np.tanh((magnitude-.59)/.126)),mix)
        if not warn:
            mix[:] *= db(min(.48,level-loudness(mix)))
    if cyclic and room=='wall':
        # Choose a cut inside an ongoing movement with comparable pressure on both
        # sides. A looping house can also be unmuted part way through a gesture.
        energy = np.sum(mix*mix,axis=0)
        block = count(.05)
        threshold = .25*energy.mean()
        def cost(i):
            before,after = energy[i-block:i].mean(),energy[i:i+block].mean()
            slope = np.max(abs(mix[:,i]-mix[:,i-1]))
            return abs(np.log(before/after))+max(0,1-min(before,after)/threshold)+.25*slope/np.sqrt(before+after)
        cut = min(range(block,mix.shape[1]-block,count(.017)),key=cost)
        mix[:] = np.roll(mix,-cut,axis=1)
    pcm = mix.T*32767
    # TPDF dither, preserving digital silence at stops.
    pcm += (rng.random(pcm.shape)-rng.random(pcm.shape))*(pcm!=0)
    with wave.open(str(OUT/(title+'.wav')),'wb') as fh:
        fh.setparams((2,2,SR,0,'NONE',''))
        fh.writeframes(np.rint(pcm).astype('<i2').tobytes())


def bed(bands, width, movement):
    # Independent bands move at unrelated rates. All modulation and noise are periodic.
    n = mix.shape[1]
    f = grid(n)
    for fc,bw,g,speed in bands:
        h = 1/(1+((f/fc-fc/np.maximum(1,f))/(2*bw))**2)
        env = np.exp(movement*(cyclic_drift(n,speed)+.34*cyclic_drift(n,speed*4)))
        for p,a in [(0,1),(-.97,width),(.97,width)]:
            x = unit(np.fft.irfft(h*np.fft.rfft(rng.normal(size=n)),n))
            put(0,x*env*(1+.09*cyclic_drift(n,5)),a*g,p)


def interior(name):
    start('home-'+name,11,-27,'wall',True)
    bed([(207,.62,.024,2),(490,.7,.019,3),(1170,.7,.011,6)],.57,.17)


def knife(t,g,p):
    rub(t-.066,.089,.42*g,2700,947,p,grain=1950)
    board(t,.91*g,p,268)
    hit(t+.003,'peg',850,.48*g,.008,p)
    rub(t+.019,.063,g*.23,1460,p=p,grain=810)


def broom(t,d,g,p):
    rub(t,d,g,640,1440,p,.69,2700,.19,env=(0,.46,.34,1,.77,.78,1,.13))
    rub(t+.026,d*.81,g*.72,2280,1050,p,.64,5100,.23)
    for a in u(.03,.8,9):
        rub(t+d*a,d*u(.044,.16),g*.38,u(590,1380),p=p,grain=640)


def rock(t,d,g,p=0):
    rub(t,d,g*.53,207,348,p,.43,480,.22)
    rub(t,d*.86,g*.27,704,417,p,.46,1010)
    strain(t+d*.12,d*.52,g*.35,u(53,87),u(92,152),p)
    strain(t+d*.71,d*.22,g*.24,122,57,p)
    hit(t+d*.91,'board',181,g*.31,.041,p,.58)


def homes():
    interior('a')
    for t in [-.104,.217,.579,1.202,1.49,1.79,2.06,2.461,3.193,3.468,
              7.098,7.535,7.84,8.119,8.58,9.404,9.657,10.02,10.44]:
        knife(t,u(.58,1),u(-.18,.04))
    for t in [2.74,3.68,4.25,6.37,8.84,10.62]:
        rub(t,.256,.21,1160,600,grain=1110)
    rub(3.85,.59,.37,598,1540,.11,grain=2010)
    for t in u(4.26,4.92,17):
        hit(t,'board',u(248,502),u(.08,.29),.017,.18)
    for t,g in [(4.43,.34),(5.21,.52),(5.286,.36),(5.39,.18)]:
        hit(t,'pan',354,g,.058,.2)
        board(t,.56*g,.2)
    cloth(5.86,.39,.13)
    finish()

    interior('b')
    for t,d,p in [(-.26,.57,-.26),(.54,.43,-.32),(1.25,.69,-.22),(2.47,.4,-.06),
                  (3,.32,.06),(3.69,.58,.14),(4.46,.47,.2),(5.19,.36,.31),
                  (6.57,.65,.18),(7.53,.5,.1),(8.24,.38,-.04),(9.63,.72,-.2)]:
        broom(t,d,u(.58,.97),p)
        rub(t+d,.19,.13,462,p=p,grain=1780)
    board(5.907,1.05,.24)
    broom(5.946,.27,.37,.23)
    for t in (1.95,3.44,8.9,10.51):
        board(t,.27,u(-.22,.22),159)
    finish()

    interior('c')
    for t,d in [(-.14,.37),(.72,.46),(1.34,.26),(2.47,.48),(3.22,.29),
                (4.07,.52),(5.79,.42),(6.53,.24),(7.03,.44),(8.7,.34),(9.66,.57)]:
        p = u(-.13,.13)
        cloth(t-.094,.28,.18,p)
        rub(t,d,.36,1090,2440,p,.31,3300,.32)
        strain(t+.04,d*.56,.073,382,576,p)
        hit(t+d-.016,'peg',902,.16,.011,p)
    for t in [1.96,4.89,7.91,10.48]:
        hit(t,'pot',1117,.25,.039,-.12)
        board(t,.38,-.12,327)
    for t in [.45,5.13,5.44,8.23]:
        rub(t,.124,.26,3200,1440,.14,grain=3000)
        hit(t+.104,'link',1520,.43,.02,.14)
        hit(t+.109,'peg',702,.32,.012,.14)
    finish()

    interior('d')
    for t in [.19,2.63,4.25,6.98,8.76,10.53]:
        cloth(t-1.04,.43,u(.21,.32),-.18)
        cloth(t-.68,.54,.23,.033)
        rub(t-.44,.31,.14,1360,690,.1,grain=900)
        f = u(569,755)
        hit(t,'pot',f,.54,.083,.2)
        hit(t+u(.04,.096),'pot',f*1.035,.34,.044,.19)
        board(t+.008,.42,.21)
        rub(t+.107,.185,.116,728,p=.18,grain=1880)
    finish()

    interior('e')
    for t,p in [(-.069,-.09),(.51,-.2),(1.06,-.29),(1.8,-.32),(2.23,-.26),
                (3.17,-.24),(6.29,-.13),(7.22,.02),(7.69,.15),(8.32,.32),(9.35,.27),(10.29,.06)]:
        g = u(.51,.86)
        board(t,g,p,184)
        thud(t,g*.45,p)
        hit(t+u(.063,.139),'board',312,g*.68,.025,p)
        rub(t-.076,.143,.19,809,392,p,grain=780)
    for t,d in [(2.62,.59),(5.58,.41)]:
        strain(t,d,.19,65,135,-.34)
        rub(t,d,.29,540,307,-.34,grain=690)
        board(t+d,.58,-.3)
    for t in [3.56,4.16,4.82]:
        cloth(t,.33,.13,-.23)
        for a in u(0,.37,4):
            hit(t+a,'peg',u(390,910),u(.12,.36),.02,-.21)
    finish()

    interior('f')
    for t,d in [(-.37,.98),(.77,.75),(1.72,1.16),(3.49,.69),(4.38,1.02),
                (5.48,.87),(6.93,1.06),(8.18,.77),(9.41,.97)]:
        rock(t,d,u(.39,.67),u(-.09,.09))
    finish()

    for i in (1,2,3):
        start('home-stops'+str(i),.9,-27,'wall')
        if i==1:
            rub(0,.16,.19,1400,690,grain=1370)
            board(.136,.64)
            hit(.141,'link',1210,.37,.045)
            hit(.207,'peg',624,.34)
        if i==2:
            broom(0,.23,.43,.08)
            board(.278,.81,.17,261)
            rub(.302,.105,.24,662,grain=790)
        if i==3:
            rock(0,.43,.68)
            board(.384,.21,0,156)
        finish(quiet=.56)
    for i in (1,2):
        start('home-again'+str(i),1.4,-27,'wall')
        for t,g in [(0,.36),(.76 if i==1 else .86,.85)]:
            if i==1:
                knife(t+.068,g,0)
            else:
                broom(t,.23+.21*g,g,0)
        finish()


def lanes():
    start('air-street',12,-34,'air',True)
    bed([(137,.5,.39,2),(278,.46,.51,3),(496,.5,.51,2),
         (986,.51,.35,4),(2140,.57,.14,6)],.94,.12)
    for a in u(0,12,11):
        rub(a,u(1.1,3.2),.13,635,300,u(-.9,.9),grain=1900,motion=.1,attack=.51,release=.55)
    finish()
    start('air-under',12,-32,'under',True)
    bed([(129,.3,.65,3),(266,.29,.35,2),(532,.42,.76,5),
         (905,.21,.27,6),(2247,.66,.31,4)],.28,.15)
    for a in u(0,12,17):
        p = u(-.4,.4)
        strain(a,u(.21,.83),u(.07,.17),u(47,92),u(67,112),p)
        rub(a,.62,.24,396,146,p,grain=417)
        hit(a+.087,'board',u(161,231),.29,.052,p,.49)
    finish()
    start('air-well',12,-33,'well',True)
    bed([(179,.26,.64,2),(328,.31,.53,4),(631,.34,.46,2),
         (1206,.54,.39,3),(2701,.58,.19,5)],.65,.14)
    for a in u(0,12,12):
        p = u(-.71,.71)
        cloth(a,u(.7,1.77),u(.12,.3),p,True)
        rub(a+.17,.68,.17,532,315,p,.32,720)
    finish()
    start('air-turn',12,-30,'air',True)
    bed([(97,.49,.56,3),(215,.5,.51,2),(425,.58,.47,2),
         (770,.44,.41,3),(1120,.21,.15,4),(2470,.72,.31,5),(4910,.58,.11,5)],1.3,.18)
    for a in [1,4.15,7.2,10.3]:
        rub(a,4.2,.37,327,704,u(-.83,.83),.31,motion=.11,attack=1.7,release=2)
    finish()

    for i in (1,2):
        start('street-far'+str(i),3,-30,'far')
        rub(0,2.88,.4,371,215,-.15,.48,549,attack=.02,release=1.48)
        t = .009
        while t<2.74:
            p = (t/2.8-.5)*(-1)**i
            g = u(.57,1.1)*curve(t,0,.53,.69,1,1.4,.81,2.74,.06)
            board(t,g,p,154)
            hit(t+.037,'iron',280,g*.38,.041,p)
            rub(t,.104,g*.47,637,360,p,grain=890)
            t += u(.085,.206)
        for t in [.21,.83,1.55,2.26]:
            strain(t,.21,.096*(3-t),161,236)
        finish()


def signals():
    start('bell-morning',5,-19,'sky')
    t = axis(5)
    # Twin modes on an imperfect casting beat against one another as the bronze cools.
    for r,g,td in [(.501,.44,1.09),(1,1,.96),(1.189,.55,.73),(1.498,.33,.55),
                   (2.005,.74,.66),(2.629,.29,.39),(3.047,.26,.49),(3.963,.23,.33),
                   (4.211,.14,.25),(5.43,.11,.29),(6.856,.08,.16),(8.83,.06,.13)]:
        freq = 366.4*r
        for shift,amp in [(0,1),(u(.42,1.26)*np.sqrt(r),.48)]:
            env = shape(t,.003,.62)*np.exp(-t/td)
            put(0,np.sin(TAU*(freq+shift)*t+u(-.46,.46))*env,g*amp,u(-.24,.24))
    hit(0,'iron',185,.72,.06)
    rub(0,.088,.42,1260,415,attack=.001)
    finish()

    start('horn',4,-18.8,'sky')
    hit(.002,'iron',169,.42,.031)
    for a,d,freqs,pressure in [
        (.012,.23,(0,89,.061,117,.23,97),(0,.1,.031,.54,.11,.28,.23,0)),
        (.175,.424,(0,104,.09,136,.31,126,.424,106),(0,0,.064,.37,.11,.21,.18,.6,.424,0)),
        (1,2.4,(0,117,.19,139,.54,142,.84,155,1.11,176,1.29,171,1.69,145,2.08,137,2.4,114),
         (0,.05,.21,.71,.63,.61,.91,.83,1.19,1,1.51,.65,1.8,.79,2.16,.56,2.4,0))]:
        t = axis(d)
        n = len(t)
        load = curve(t,*pressure)*np.maximum(.2,1+drift(n,53)*(.029 if a==1 else .19))
        f = curve(t,*freqs)*(1+drift(n,26)*(.002 if a==1 else .018))
        phase = TAU*np.cumsum(f)/SR
        x = np.zeros(n)
        for k in range(1,27):
            # High pass radiation from a flared tube, reflecting off a brass mute.
            h = (1-np.exp(-(k*f/334)**2))*np.exp(-k/(2.2+4*load))
            h *= .9+.54/(1+((k*f-836)/214)**2)
            x += h*np.sin(k*phase-.04*k*k)
        x += texture(n,701,.92,8110)*(.057 if a==1 else .31)
        put(a,shape(t,.013,.055)*load*x,1)
    finish()

    for i in (1,2):
        start('door-scale'+str(i),.7,-26)
        rub(0,.39,.13,920,465,grain=1110)
        links(.004,.28,.28,6)
        for a,g in [(0,.52),(.229,.31),(.351,.16),(.43,.11)]:
            pan(a*(1 if i==1 else .89),g,0,547+i*19,.063)
        finish()

    start('house-sinks',2.4,-22,'far')
    for a,p in [(0,-.41),(.19,.38)]:
        strain(a,.81,.55,61,178,p)
        hit(a+.716,'line',182,.61,.28,p)
    rub(.52,1.36,.72,470,148,grain=720)
    for a in u(.57,1.84,11):
        board(a,u(.34,.84),u(-.38,.38),132)
    strain(.87,.91,.49,134,45)
    thud(1.86,.92)
    finish()

    start('house-lighter',2.2,-20,'far')
    strain(0,.54,.44,169,55,-.24)
    strain(.113,.62,.35,152,48,.29)
    for a,p in [(.37,-.32),(.59,.32)]:
        rub(a,.52,.51,147,618,p,grain=431)
        hit(a+.18,'line',232,.48,.22,p)
        board(a+.05,.67,p)
    rub(.493,1.49,.32,414,1367,.17,motion=.13,release=.75)
    strain(.92,.39,.18,89,148)
    hit(1.33,'board',317,.41,.077)
    finish()


def shops():
    start('hand-out',1.1,-26)
    hit(0,'peg',476,.66)
    strain(.037,.25,.34,82,173)
    rub(.021,.293,.42,742,386,grain=1300)
    board(.31,.61)
    cloth(.343,.42,.27)
    thud(.707,.51,0,134)
    rub(.724,.19,.16,613,405)
    finish()
    start('hand-takes',.9,-25.6)
    for a in (0,.084,.192):
        hit(a,'iron',324,.64,.039)
        hit(a+.008,'link',1161,.26,.048)
        thud(a+.004,.43)
    cloth(.21,.243,.29)
    rub(.39,.421,.43,974,327,grain=1200)
    board(.61,.28)
    finish()
    start('hand-gives',.9,-26)
    rub(0,.69,.49,518,308,grain=1580,attack=.008)
    for a in [0,.117,.229,.481,.615]:
        rub(a,.162,.23,3107,1270,grain=2070,motion=.54,attack=.004)
        for b in u(.001,.141,5):
            rub(a+b,.023,.22,u(1250,4660),grain=680,attack=.0007)
    board(.654,.74)
    finish()
    for i in (1,2):
        start('window-shuts'+str(i),.6,-28,'wall')
        d = .316+.038*i
        rub(0,d,.36,719,328,grain=1130,attack=.006)
        strain(.024,d*.74,.12,151,68)
        board(d,.49,0,247)
        hit(d+.081,'peg',u(710,911),.21,.01)
        finish()

    start('grind',8,-27,'lane',True)
    bed([(204,.38,.061,4),(456,.43,.058,6),(1161,.71,.036,9)],.47,.21)
    for a,d,g in [(-.361,2.912,.62),(4.36,.93,.49),(5.87,1.11,.53)]:
        env = (0,0,.17,.69,.39,.81,.54,.63,.78,1,1,.19)
        rub(a,d,g,1597,2832,.04,.38,5610,.15,env,d*.13,d*.16)
        rub(a,d,g*.48,718,1351,-.1,.61,3140,.22,env,d*.14,d*.14)
        rub(a,d,g*.22,3111,1920,.16,.099,3200,.24,env,d*.12,d*.2)
        for b in u(.15,.89,6):
            rub(a+b*d,.1,g*.26,917,grain=1510)
    rub(3.34,.324,.23,1741,786,grain=1860)
    rub(3.66,.166,.119,812,grain=670)
    finish()

    start('grind-stop',.8,-25)
    rub(0,.185,.28,2119,660,grain=2520,attack=.006)
    hit(.172,'iron',421,.77,.042)
    hit(.177,'pan',736,.41,.069)
    rub(.204,.13,.19,1522,grain=900)
    finish()

    start('chute-slide',4,-20,'well')
    thud(0,.74)
    rub(0,3.45,.63,202,857,grain=2860,motion=.14,env=(0,.28,.47,.64,1,1.48))
    rub(.031,3.38,.43,462,2087,width=.36,grain=3470,motion=.18,
        env=(0,.19,.38,.48,.77,.96,1,1.47))
    t = .02
    while t<3.33:
        p = .35*np.sin(t*4)
        hit(t,'iron',u(128,157),.41+.11*t,.086,p)
        hit(t+.009,'pan',267,.21,.072,p)
        t += .345/(1+t*t*.42)
    for a,p in [(1.058,-.63),(2.414,.69)]:
        rub(a,.459,.84,371,1524,p,.28,1600)
        strain(a+.171,.327,.31,183,72,p,False)
        hit(a+.29,'iron',133,1,.126,p)
    thud(3.5,.97,0,78)
    rub(3.513,.316,.29,433,132,grain=820)
    finish()


def warning_profile(points):
    # Draw the dynamics on the audible part of the mono signal. A short, smoothly
    # interpolated side chain leaves the individual grains and transients intact.
    t = axis(length)
    hp = high(mix.mean(axis=0))
    idx = np.arange(0,len(t),count(.004))
    power = np.r_[0,np.cumsum(hp*hp)]
    half = count(.016)
    a,b = np.maximum(0,idx-half),np.minimum(len(t),idx+half)
    e = np.sqrt((power[b]-power[a])/(b-a))
    rms = np.interp(t,t[idx],np.maximum(e,.08*np.median(e)))
    mix[:] *= db(curve(t,*points))/rms
    # Keep the moment of commitment exposed by making room between action beats.
    depth = {'weigh-dips':1.45,'weigh-tips':2.27,'hung-fills':2.46,
             'under-lifts':0,'weigh-draws':2.42,'weigh-turns':2.85,'hung-sleeve':1.47}[title]
    mix[:] *= db(curve(t,0,0,.092,0,.135,-depth,length-.133,-depth,length-.095,0))
    opening = high(mix.mean(axis=0))[:count(.1)]
    mix[:] *= db(-24.55-10*np.log10(np.mean(opening**2)))
    ending = high(mix.mean(axis=0))[-count(.1):]
    lift = -17.12-10*np.log10(np.mean(ending**2))
    mix[:] *= db(curve(t,0,0,length-.14,0,length-.1,lift))


def warnings():
    start('weigh-dips',.9,space='attack')
    # Running links decelerate to the balance point. Then the beam drops.
    rub(0,.68,.51,1741,987,width=.36,grain=1560,attack=.001)
    for j,a in enumerate([0,.041,.079,.116,.169,.23,.29,.361,.449,.553]):
        f = 2110-j*121
        hit(a,'link',f,.6,.044)
        hit(a+.013,'iron',f*.47,.49,.057)
    hit(.565,'pan',482,.56,.132)
    rub(.648,.334,.81,1214,427,width=.31,grain=2900)
    strain(.684,.302,.36,401,96,wood=False)
    hit(.837,'iron',215,.37,.049)
    finish((0,-25,.028,-22,.078,-26,.136,-29,.181,-21,.235,-27,.282,-29,
            .349,-21,.416,-28,.518,-21,.564,-20,.628,-29,.669,-30,.729,-23,
            .802,-21,.848,-17,.9,-14))

    start('weigh-tips',.9,space='attack')
    # A plate skates on its hook, ringing out as the underside turns towards us.
    for a,d,f in [(0,.41,339),(.213,.43,454),(.533,.46,695)]:
        hit(a,'pan',f,.66,.176)
        rub(a,d,.26,f*1.55,f*3,.14,.148,3100,attack=.002)
    rub(0,1,.22,753,3021,-.08,.26,3400,attack=.002)
    rub(.579,.42,.22,1185,4217,.02,.17,2800)
    links(.753,.151,.19,4,2130)
    finish((0,-24,.059,-23,.1,-26,.175,-29,.229,-21,.284,-22,.372,-28,.453,-22,
            .514,-28,.58,-20,.658,-23,.69,-27,.756,-22,.814,-19,.876,-16,.9,-13.5))

    start('weigh-turns',.8,space='attack')
    strain(0,.451,.52,62,163,wood=False)
    hit(.001,'iron',144,.68,.092)
    hit(.008,'link',1670,.61,.061)
    rub(0,.451,.51,471,913,width=.44,grain=830,attack=.002)
    for a in [0,.145,.262,.351]:
        links(a,.054,.81,5,1931,p=.19)
        hit(a,'iron',306,.44,.071)
    for a,d,p in [(.382,.236,-.47),(.536,.184,.48),(.663,.174,-.41),(.752,.121,.26)]:
        rub(a,d,.69,2540,771,p,.42,4800,.16)
        links(a,d*.75,.59,5,1877,p=p)
    finish((0,-24,.032,-22,.093,-29,.146,-21,.218,-31,.27,-21,.31,-30,.35,-21,
            .406,-31,.479,-20,.545,-30,.609,-20,.661,-30,.71,-20,.737,-21,.8,-13))

    start('weigh-draws',.6,space='attack')
    hit(0,'iron',216,1.19,.048)
    # Rough shoe teeth cross three joints in the paving, then clear the street.
    for a,d in [(0,.122),(.139,.089),(.259,.099)]:
        strain(a,d,.62,91,45,wood=False)
        hit(a,'iron',238,.89,.027)
        rub(a,d,.82,618,368,width=.25,grain=393,attack=.002)
    rub(.002,.399,.59,1480,551,width=.37,grain=712,attack=.001)
    rub(0,.408,.53,733,389,width=.29,grain=682)
    for a in u(.004,.341,23):
        hit(a,'peg',u(421,891),.18,.008)
    rub(.008,.329,.65,1998,1486,width=.143,grain=2160,motion=.39)
    hit(.359,'link',1314,.52,.046)
    rub(.393,.286,.69,384,1670,width=.79,attack=.026)
    rub(.482,.204,.44,696,1173,width=.33,grain=2160)
    finish((0,-22,.037,-23,.089,-27,.13,-29,.18,-21,.218,-24,.253,-28,.313,-21,
            .366,-22,.411,-30,.471,-23,.522,-20,.569,-17,.6,-13))

    start('under-lifts',.75,space='attack')
    for a,d in [(0,.352),(.535,.301)]:
        strain(a,d,.63,86,249,-.13)
        strain(a+.022,d*.79,.3,204,477,.11)
        rub(a,d,.44,610,1331,grain=691,attack=.002)
        for b in (0,.09,.156,.237):
            board(a+b,.46,.03,224)
            hit(a+b+.008,'peg',706,.42,.012)
    # Two nail heads break free at different depths. Short, splintered
    # friction rather than a continuous pitched squeal.
    for a,p in [(0,-.12),(.056,.08),(.549,-.12),(.609,.08)]:
        rub(a,.057,.88,1110,1440,p,.14,873,.45,attack=.001)
        hit(a+.004,'peg',1041,.44,.009,p)
        rub(a+.006,.042,.45,2510,1770,p,.18,580,.35)
    hit(.306,'board',234,.56,.093)
    rub(.294,.307,.12,443,502,width=.32,grain=770)
    rub(.611,.192,.61,433,851,grain=1070)
    finish((0,-23,.041,-22,.09,-27,.132,-29,.171,-21,.222,-27,.295,-20,.346,-22,
            .39,-29,.506,-30,.54,-28,.578,-21,.603,-22,.637,-26,.682,-20.1,.708,-18.3,.75,-12.5))

    start('hung-fills',.9,space='attack')
    cloth(0,.56,.61,0,True)
    rub(0,1,.66,334,893,width=.73,attack=.001,motion=.12)
    for a,p in [(.257,-.44),(.422,.44)]:
        rub(a,.26,.68,740,1660,p,.76,1820)
        cloth(a,.31,.32,p,True)
    # The two damp folds peel apart with little bursts of trapped water.
    for a in (.063,.277,.431):
        for offset in u(0,.059,6):
            rub(a+offset,.033,.31,1090,2240,u(-.21,.21),.43,1261,attack=.001)
    hit(.548,'line',327,.48,.17)
    strain(.569,.26,.17,152,74)
    rub(.665,.315,.71,1410,412,grain=3080)
    finish((0,-25,.053,-23,.107,-26,.169,-29,.263,-21,.35,-20,.413,-27,.502,-20,
            .566,-22,.635,-28,.713,-22,.804,-20,.858,-16,.9,-14.5))

    start('hung-sleeve',.65,space='attack')
    rub(0,.279,.81,3712,824,-.24,.49,3190,attack=.001)
    cloth(.01,.338,.48,-.18,True)
    for a in (.018,.057,.143,.18):
        drop(a,.57,-.19)
    rub(.176,.294,.21,1082,617,-.18,.41,1170)
    rub(.417,.324,.76,796,3950,.19,.42,4400,attack=.041)
    rub(.493,.236,.39,1331,3671,.08,.67,1220)
    finish((0,-25,.028,-22,.075,-25,.121,-29,.177,-21,.229,-20,.311,-28,.373,-29,
            .423,-26,.464,-22,.509,-25,.558,-19,.616,-16,.65,-13))


def spine(times,g,p=0,descending=True):
    for i,t in enumerate(times):
        k = i if descending else len(times)-1-i
        hit(t,'pan',652*.905**k,g*(1-.057*i)*u(.71,1),u(.04,.084),p)
        hit(t+.004,'link',u(1200,1710),g*.34,.019,p)


def weigher():
    start('weigh-puts',1.7,-24.5)
    links(0,.29,.45,9)
    rub(0,.32,.24,1174,426,grain=1900,attack=.003)
    pan(.3,1.11,0,384,.108)
    thud(.3,.57)
    links(.343,.265,.41,8)
    for a,g in [(.606,.19),(.724,.144),(.801,.11),(.843,.081)]:
        hit(a,'link',1963,g,.031)
    finish(quiet=1)
    start('weigh-nods',1.1,-25)
    strain(0,.25,.19,151,84,wood=False)
    hit(.162,'link',1370,.52,.061)
    rub(.23,.319,.39,483,1215,grain=920)
    pan(.287,.68,0,483,.099)
    links(.39,.31,.43,7)
    spine([.659,.713,.789],.32,.18,False)
    finish()

    start('weigh-bends',2.4,-23.5)
    spine([0,.083,.151,.204,.299,.424,.587,.672],.61)
    strain(.004,.74,.18,89,52,wood=False)
    for a in (.81,1.236,1.588,2.016):
        rub(a-.11,.145,.13,340,812,grain=710)
        hit(a,'iron',u(201,294),.78,.054)
        pan(a+.011,.56,0,409,.089)
        links(a+.025,.107,.27,4)
    finish()
    for i in (1,2):
        start('weigh-lands-pan'+str(i),.7,-18,'attack')
        pan(0,1.24,0,386+12*i,.129)
        thud(0,.74,0,126)
        hit(.001,'iron',231,.61,.051)
        hit(.009,'pan',507+i*8,.42,.121)
        rub(0,.105,.59,2560,642,grain=5600,attack=.0009,env=(0,1,.19,.54,1,.08))
        links(.037,.134,.31,6)
        hit(.07+.012*i,'pan',617,.24,.071)
        finish(peak=.003)
    start('weigh-lands-weight',.7,-17,'attack')
    thud(0,1.21,0,81)
    hit(0,'iron',143,1.15,.073)
    hit(.001,'iron',281,.93,.052)
    rub(0,.127,1.03,1320,316,width=.82,grain=3410,attack=.001,env=(0,1,.2,.58,1,0))
    rub(.026,.174,.24,714,240,grain=876)
    rub(.008,.091,.47,821,493,width=.46,grain=2417,attack=.012)
    hit(.018,'iron',191,.33,.033)
    finish(peak=.003)

    start('weigh-sweeps',.6,-20,'attack')
    for a,p in [(0,-.63),(.033,-.27),(.086,.11),(.156,.53),(.261,.37)]:
        rub(a,.23,.33,1380,386,p,.73,2700)
        links(a,.122,.23,6,p=p)
    hit(.097,'iron',266,.73,.071)
    hit(.099,'link',1237,.72,.04)
    finish(peak=.101)

    start('weigh-takes',1,-22)
    hit(0,'link',1212,.53,.071)
    rub(0,.53,.39,318,1760,-.1,.33,1660,attack=.004)
    for a in u(.082,.39,7):
        hit(a,'iron',u(460,970),.19,.027,.19)
    spine([.416,.48,.538,.596],.55,.11)
    hit(.675,'iron',186,.46,.083)
    hit(.745,'link',1526,.24,.049)
    finish()
    start('weigh-returns',1.9,-19)
    spine([0,.136,.246,.323,.391,.447,.49,.528,.561,.59],.94)
    rub(.173,1.358,.44,1896,338,width=.47,grain=1470)
    for a in sorted(u(.23,1.406,37)):
        p = u(-.68,.68)*(1-a/1.5)
        hit(a,'iron',u(620,1080)/(a+.72),u(.14,.48),.044,p)
        hit(a+.015,'link',u(1080,1720),.18,.039,p)
    hit(1.323,'pan',319,.75,.134)
    thud(1.352,1.04)
    finish()

    for i in (1,2,3):
        start('weigh-walks'+str(i),.6,-27)
        hit(0,'iron',u(303,346),.78,.044)
        thud(.003,.46,0,116)
        rub(.004,.108,.29,863,418,grain=990)
        spine([.057,.106+u(-.012,.012),.16,.214+u(-.012,.012),.3],.35)
        finish()
    for i in (1,2):
        start('weigh-near'+str(i),1.8,-27,'far')
        hit(0,'link',1420,.26,.032)
        links(0,.242,.32,8)
        pan(.19,.77,0,387,.093)
        for a in [.486,.59,.644,.68]:
            hit(a,'link',1951,.178,.021)
        a = 1.159+.083*i
        strain(a,.191,.172,148,74,wood=False)
        hit(a+.143,'link',1331,.32,.052)
        spine([a+.19,a+.26,a+.293],.29)
        finish()
    start('weigh-dies',1.8,-20)
    pan(0,.89,-.23,372,.21)
    thud(.008,.74,-.23)
    for t in [.181,.584,1.04]:
        strain(t,.204,.34,128,41,.13,False)
        links(t,.29,.47,6)
    spine([.09,.234,.37,.51,.606,.714,.793,.833,.88],.75,.14)
    hit(.971,'iron',149,1.21,.094,.24)
    hit(1.317,'iron',177,.87,.072)
    thud(1.317,1.33)
    links(1.364,.25,.36,7)
    finish()


def boards():
    start('under-grabs',.5,-22,'under')
    rub(0,.146,.94,1910,677,grain=3540,attack=.002,env=(0,1,.2,.7,1,.1))
    thud(.004,.86,0,164)
    cloth(.009,.247,.34)
    strain(.107,.167,.13,127,211)
    finish(peak=.01)

    start('under-misses',1,-22,'under')
    thud(0,1,0,122)
    board(.001,.79)
    rub(0,.116,.62,970,416,grain=2310,attack=.002)
    for a,p in [(.217,-.18),(.359,-.066),(.477,.03),(.653,.101),(.772,.168)]:
        hit(a,'peg',u(523,712),.33,.016,p)
        rub(a+.009,.122,.19,1130,697,p,grain=590)
    finish(peak=.005)

    for i in (1,2,3):
        start('under-near'+str(i),1.3,-28,'under')
        d = u(.747,.965)
        rub(0,d,.37,1085,541,.06,.25,390,.37,attack=.004)
        rub(0,d,.24,286,355,.1,.23,604,.46)
        for a in u(.017,d-.06,12):
            hit(a,'peg',u(590,758),.11,.009,.1)
        strain(.09,d*.56,.103,56,u(74,113))
        hit(d,'board',321,.29,.031,.1)
        finish()
    start('under-dies',1.6,-22,'under')
    strain(0,.201,.38,123,51)
    board(.184,.71)
    for a,g in [(.302,.92),(.499,.68),(.61,.52),(.674,.31)]:
        hit(a,'pot',943,g*.44,.043)
        board(a,g*.71,0,313)
    rub(.676,.827,.26,622,305,.39,.37,485,.42,release=.31)
    for a in [.688,.729,.775,.826,.89,.967,1.055,1.17,1.326,1.46]:
        hit(a,'peg',617,.41*(1.6-a),.012,(a-.65)*.77)
    finish()


def washing():
    start('hung-covers',.9,-21,'under')
    thud(.008,.76,0,97)
    rub(0,.229,.83,1848,369,grain=4350,attack=.003,env=(0,.7,.12,1,.37,.49,1,0))
    cloth(.012,.386,.43,.19,True)
    rub(.064,.771,.36,430,153,width=.59,grain=2360,release=.336)
    finish(peak=.023)
    start('hung-slaps',.5,-21,'attack')
    rub(0,.129,.94,2230,409,grain=3570,attack=.0009,env=(0,1,.13,.7,.49,.26,1,0))
    thud(.001,.85,0,149)
    cloth(.008,.147,.36,.12,True)
    for a in u(.019,.072,4):
        drop(a,.21,u(-.24,.24))
    finish(peak=.003)
    for i in (1,2,3):
        start('hung-slides'+str(i),.9,-26)
        cloth(0,.731,.18,0,True)
        for j,a in enumerate([0,u(.14,.216),u(.304,.378),u(.479,.576)]):
            p = (j-1.5)*.18
            rub(a,.223,.38,1384,558,p,.41,784,.33,attack=.004)
            strain(a+.011,.129,.15,246,131,p)
            hit(a+.156,'peg',u(489,625),.47,.027,p)
        hit(.598,'line',276,.22,.09)
        finish()
    for i in (1,2):
        start('hung-near'+str(i),1.6,-28,'well')
        cloth(0,.29,.074,.1,True)
        drop(.084,.86,.1)
        a = .618+.108*i
        strain(a,.351,.101,81,162,-.23)
        hit(a+.094,'line',u(245,317),.18,.138,-.23)
        rub(a+.031,.52,.081,730,398,-.17,grain=901)
        finish()
    start('hung-dies',2.4,-21,'well')
    hit(0,'line',487,.87,.094,-.16)
    rub(0,.074,.83,3150,722,grain=1830,attack=.001)
    hit(.047,'peg',773,.22,.025,.26)
    for a,d,p in [(.091,.57,-.34),(.41,.747,.21),(.979,.51,-.24),(1.202,.801,.27)]:
        cloth(a,d,.13,p,True)
    rub(.164,1.832,.145,987,311,.03,.69,2160,.19,attack=.32)
    thud(2,.53,0,113)
    rub(2,.283,.53,1257,322,grain=4290,attack=.003,env=(0,1,.14,.63,1,0))
    finish()


if __name__ == '__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    homes()
    lanes()
    signals()
    shops()
    warnings()
    weigher()
    boards()
    washing()
    # No music cues are scheduled for Early Scale Street.
    (OUT/'music.json').write_text('{}\n',encoding='utf8')
