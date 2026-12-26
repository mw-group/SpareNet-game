"""Lighter Than the Dead / Dropfields. Offline physical and stochastic foley."""
from pathlib import Path
from contextlib import contextmanager
import sys
import wave
import numpy as np

SR = 44100
TAU = np.pi * 2
rng = np.random.default_rng(712195)
rand = rng.uniform
out = Path(sys.argv[1] if len(sys.argv) > 1 else 'out')
out.mkdir(parents=True, exist_ok=True)


@contextmanager
def layer(seed):
    # Isolate new details from the original sequence of prop variations.
    global rng, rand
    previous = rng
    rng = np.random.default_rng(seed)
    rand = rng.uniform
    try:
        yield
    finally:
        rng = previous
        rand = rng.uniform


def frames(d):
    return int(round(SR*d))


def time(d):
    return np.arange(frames(d))/SR


def smooth(a):
    x = np.clip(a, 0, 1)
    return x*x*(3-2*x)


def amp(t, *pairs):
    return np.interp(t, pairs[::2], pairs[1::2])


def unit(x):
    return x / max(np.sqrt(np.mean(x*x)), 1.e-10)


def band(n, hz, octaves=.8, slope=0):
    # A periodic random pressure field with a log-Gaussian spectrum.
    # Padding very short grains avoids tuning them to the grain duration.
    size = n if n == frames(10) else 1 << (max(n, 1024)-1).bit_length()
    f = np.maximum(1., np.fft.rfftfreq(size, 1/SR))
    g = np.exp(-.5*(np.log2(f/hz)/octaves)**2) * (f/hz)**slope
    g *= smooth((19100-f)/3900)*smooth((f-23)/23)
    z = rng.standard_normal(len(f)) + 1j*rng.standard_normal(len(f))
    return unit(np.fft.irfft(g*z, n=size)[:n])


def drift(n, cycles):
    # Periodic interpolation, including the join between knots.
    idx = np.arange(n)*(cycles/n)
    a = idx.astype(int)
    k = rng.uniform(-1, 1, cycles+1)
    k[-1] = k[0]
    return k[a]+(k[a+1]-k[a])*smooth(idx-a)


def env(t, attack, decay):
    return smooth(t/attack)*np.exp(-t/decay)


def osc(t, freq, bend=0, tc=.03, phase=0):
    return np.sin(TAU*freq*(t+bend*tc*(-np.expm1(-t/tc)))+phase)


def place(start, x, gain=1., pan=0.):
    # Near-field equal-power direction with a small interaural time difference.
    # The four beds use a circular mix, so grains can straddle the loop point.
    i = frames(start)
    if np.ndim(pan):
        q = np.arange(len(x))
    for side, sign in enumerate((-1,1)):
        k = i
        p = sign*pan
        y = x*gain*np.sqrt(1+.91*p)
        if np.ndim(pan):
            y = np.interp(q+np.minimum(p,0)*22, q, y, left=0)
        else:
            k += round(22*max(0,-p))
        if loop:
            k %= len(bus)
        m = min(len(y),len(bus)-k)
        if m>0:
            bus[k:k+m, side] += y[:m]
        if loop and m<len(y):
            bus[:len(y)-m,side] += y[m:]


def begin(d, looping=False):
    global bus, loop
    bus = np.zeros((frames(d),2))
    loop = looping
    return time(d)


def air(x, width=.055):
    bus[:] += x[:,None]
    # Independent, quiet diffuse pressure fluctuations in the side channel.
    y = width*np.roll(x,frames(.0727))
    bus[:,0] += y
    bus[:,1] -= y


def k_weight(x):
    f = np.fft.rfftfreq(len(x), 1/SR)
    z = np.exp(-1j*TAU*f/SR)
    hp = (1-z)**2/(1-1.990047454834*z+.990072250367*z*z)
    shelf = (1.53512486-2.69169619*z+1.19839281*z*z)/(1-1.69065929*z+.73248077*z*z)
    return np.fft.irfft(np.fft.rfft(x,axis=0)*(hp*shelf)[:,None], n=len(x),axis=0)


def focus(x, span):
    y = k_weight(x)
    length = frames(span)
    power = np.cumsum(np.r_[0., (y*y).sum(axis=1)])
    return np.sqrt(np.max(power[length:]-power[:-length])/length)*.9235


def save(name, db, limit=-2.4, reference=None):
    # Target loudest 100 ms for one-shots, mean energy for continuous beds.
    if not loop:
        bus[:15] *= smooth(np.arange(15)/15)[:,None]
        tail = frames(.00005 if name == 'drop-fall' else .009)
        bus[-tail:] *= smooth(np.linspace(1,0,tail))[:,None]
    target = 10**(db/20)
    ceiling = 10**(limit/20)
    span = 10 if loop else .1
    x = bus * (target/(focus(bus,span) if reference is None else reference))
    # A rounded knee only on unusually high excursions.
    if np.max(abs(x)) > ceiling*.76:
        for _ in range(2):
            knee = .68*ceiling
            x = np.sign(x)*np.where(abs(x)<knee,abs(x),knee+(ceiling-knee)*np.tanh((abs(x)-knee)/(ceiling-knee)))
            x *= min(1.045, target/focus(x,span))
    # Measure intersample maxima with three fractional-delay sinc phases.
    peak = np.max(abs(x))
    for frac in (.25,.5,.75):
        h = np.sinc(np.arange(-20,21)-frac)*np.kaiser(41,9)
        for y in x.T:
            peak = max(peak,np.max(abs(np.convolve(y,h,'same'))))
    x *= min(1.,ceiling/peak)
    pcm = np.rint(32767*x).astype('<i2')
    with wave.open(str(out/(name+'.wav')), 'wb') as wav:
        wav.setparams((2,2,SR,len(x),'NONE','uncompressed'))
        wav.writeframes(pcm.tobytes())


def grain(s, d, g, f, width=.74, pan=0, attack=.1, decay=.23):
    t = time(d)
    y = band(len(t),f,width)*env(t,d*attack,d*decay)*smooth((d-t)/(.16*d))
    place(s,y,g,pan)


def rub(s,d,g,hz,pan=0,rate=34,texture=.55):
    # Cloth and fibres catch in groups rather than making a uniform noise.
    t = time(d)
    n = len(t)
    v = smooth(t/(d*.23))*smooth((d-t)/(d*.38))
    m = (1+.55*drift(n,max(3,round(rate*d))))*(1+texture*drift(n,max(4,round(3.71*rate*d))))
    a = band(n,hz,.75)
    b = band(n,2.8*hz,.63)
    place(s,(a+.39*b*(1+drift(n,5)))*m*v,g,pan)


def modes(t, f, ratios, levels, life, bend=0, hardness=1, spread=.022):
    body = np.zeros(len(t))
    for r,l in zip(ratios,levels):
        hz = f*r*rand(1-spread,1+spread)
        if hz>15500:
            continue
        d = life*rand(.8,1.19)/r**.52
        body += l*rand(.78,1.18)*hardness**np.log2(r)*osc(t,hz,bend,.023,rand(-.42,.42))*np.exp(-t/d)
    return body


def balance(x,t,tau=.009):
    # Return the deflected surface to rest, cancelling net displacement
    # with a broad, smooth recoil inside the existing contact.
    r = (t/tau)**2 * np.exp(-t/tau) * smooth((t[-1]-t)/tau)
    return x - r*(np.sum(x)/np.sum(r))


def board(s, g, f=187, pan=0, life=.047, hard=.92, style=0):
    # Different boundary conditions for panels, rails, hollow boxes and slats.
    banks = ([1,1.52,2.27,2.93,4.13,5.7,7.82,11.1],
             [1,2.64,4.97,7.79,9.1,11.58,15.2,18.6],
             [1,1.26,1.84,2.6,3.35,5.17,6.8,8.39],
             [1,1.97,3.12,4.82,6.12,8.37,10.81,14.25])
    d = 5.3*life
    t = time(d)
    n = len(t)
    y = modes(t,f,banks[style],[.95,.67,.61,.48,.35,.29,.19,.13],life,rand(.003,.042),hard)
    # Hammer contact, rough edge, and a broad short-lived panel vibration.
    y += .44*band(n,1.48*f,.68)*np.exp(-t/(life*.65))
    y += .62*hard**2*band(n,min(4800,8*f),.94)*np.exp(-t/(.0045*hard))
    y += .23*hard**3*band(n,4120,.63)*np.exp(-t/.0018)
    place(s,balance(y*smooth(t/(.00052/hard))*smooth((d-t)/.014),t),g,pan)


def metal(s,g,f,pan=0,life=.047,bend=0,glass=False):
    d = life*5
    t = time(d)
    ratios = [1,1.44,2.39,3.94,5.76] if glass else [1,1.108,1.86,2.73,4.33,6.12]
    a = modes(t,f,ratios,[1,.61,.72,.49,.35,.21],life,bend,1,.012)
    a += band(len(t),3910,.82)*.86*np.exp(-t/.002)
    place(s,a*smooth(t/.00034)*smooth((d-t)/(.15*d)),g,pan)


def strain(s,d,g,hz,pan=0,speed=1):
    # Loaded joints slip, stop, then slip faster. Each slip excites the same wood.
    t = time(d)
    n = len(t)
    v = .68+.32*np.sin(np.pi*t/d)+.28*drift(n,6)
    phase = np.cumsum(speed*v*(49+26*drift(n,4))*(1+.17*drift(n,23))/SR)
    pulse = np.exp(-np.mod(phase,1)*10)
    wavelet = .5*band(n,hz,.38)+.32*band(n,2.71*hz,.4)+.18*band(n,4.95*hz,.58)
    for r,a in [(1,.66),(1.82,.32),(3.24,.2)]:
        wavelet += a*np.sin(TAU*hz*r*np.cumsum(1+.037*drift(n,7))/SR)
    place(s,wavelet*(pulse+.065)*smooth(t/(d*.19))*smooth((d-t)/(d*.33))*v,g,pan)


def field(n):
    # Several spatial scales of shear in short grass. No narrow pitched whistle.
    x = .64*band(n,107,.84)*(1+.29*drift(n,6))
    x += .43*band(n,248,.55)*(1+.34*drift(n,8))
    x += .22*band(n,512,.64)*(1+.42*drift(n,10))
    x += .081*band(n,1290,.76)*(1+.48*drift(n,21))
    x += .038*band(n,3410,.61)*(1+.64*drift(n,42))
    return x*(1+.15*drift(n,4))


def quiet_detail(name,db,lift,seed,bands):
    # Keep the deep pressure at its existing absolute level. A second
    # periodic field puts some of each place's character on a small driver.
    n = len(bus)
    ref = focus(bus,10)
    with layer(seed):
        extra = np.zeros(n)
        for hz,width,gain,cycles,depth in bands:
            extra += gain*band(n,hz,width)*(1+depth*drift(n,cycles))
    f = np.fft.rfftfreq(n,1/SR)
    shape = smooth((f-300)/100)*smooth((1500-f)/300)
    texture = unit(np.fft.irfft(np.fft.rfft(extra)*shape,n=n))
    mono = bus.mean(axis=1)
    floor = np.fft.irfft(np.fft.rfft(mono)*(f>=300),n=n)
    # Gently even out coincident swells over a moving quarter second.
    # The power estimate wraps across the seam, just like the texture.
    added = np.sqrt(np.mean(floor**2)*(10**(lift/10)-1))
    power = (floor+added*texture)**2
    distance = np.minimum(np.arange(n),n-np.arange(n))/SR
    kernel = np.exp(-.5*(distance/.126)**2)
    local = np.fft.irfft(np.fft.rfft(power)*np.fft.rfft(kernel/kernel.sum()))
    air(added*unit(texture*(power.mean()/local)**.31),.059)
    save(name,db,reference=ref)


def beds():
    t = begin(10,True)
    n = len(t)
    bed = field(n)
    # Restrain any broad swell that would mark the length of the loop.
    power = np.mean(bed.reshape(20,-1)**2,axis=1)
    control = np.interp(t,np.arange(.25,10,.5),power,period=10)
    air(bed*(power.mean()/control)**.23,.069)
    for _ in range(220):
        grain(rand(0,10),rand(.025,.21),rand(.012,.058),rand(1460,4560),.54,rand(-.22,.22),.22,.34)
    # Very fine scratches ride in small bunches, never a single loud tick.
    # Use a separate stream for the field so later props keep their timbre.
    local = np.random.default_rng(9714)
    for _ in range(112):
        start = local.uniform(0,10)
        p = local.uniform(-.31,.31)
        for _ in range(local.integers(3,9)):
            d = local.uniform(.011,.055)
            u = time(d)/d
            pitch = local.uniform(1160,3660)
            # Broad, irregular friction without isolated chirps.
            lag = np.arange(-38,39)/SR
            kernel = np.cos(TAU*pitch*lag)*np.exp(-.5*(lag*pitch*2.3)**2)
            fibre = np.convolve(local.standard_normal(len(u)),kernel,'same')
            y = unit(fibre)*np.sin(np.pi*u)**2
            place(start+local.exponential(.045),y,local.uniform(.011,.038),p)
    # Shear moves faster through the light, dry ends of the stems.
    quiet_detail('air-field',-41,5,9611,[
        (442,.41,.86,7,.22),(737,.39,.55,19,.33),(1130,.35,.39,41,.51)])

    begin(10,True)
    air(.83*field(n),.088)
    for f,a in [(153,.27),(368,.24),(607,.14),(877,.1),(1600,.049)]:
        # Air drawn through gaps of different widths.
        air(a*band(n,f,.19)*(1+.52*drift(n,7)),.076)
    for i in range(24):
        strain(rand(0,10),rand(.22,.78),rand(.16,.38),rand(114,238),rand(-.18,.18),.63)
    for i in range(52):
        board(rand(0,10),rand(.025,.089),rand(142,310),rand(-.15,.15),.038,.56,2)
    save('air-heap-top',-35.3)

    begin(10,True)
    for f,a in [(74,.51),(134,.34),(226,.24),(365,.132),(621,.057)]:
        air(a*band(n,f,.37)*(1+.19*drift(n,9)))
    for _ in range(31):
        strain(rand(0,10),rand(.22,.83),rand(.14,.4),rand(93,182),rand(-.12,.12),.46)
    for _ in range(44):
        board(rand(0,10),rand(.044,.13),rand(82,200),rand(-.11,.11),.062,.44,2)
    # Overlapping hollow wood cavities behind closed drawers.
    quiet_detail('air-heap-in',-43,8,9612,[
        (382,.27,.85,5,.13),(527,.22,.54,9,.18),(763,.24,.31,16,.21),
        (1036,.18,.14,11,.24)])

    begin(10,True)
    # Large static load: broad sub pressure, many barely moving cable strands.
    air(.86*band(n,54,.46)+.38*band(n,87,.31)+.096*band(n,164,.47),.035)
    for f,a in [(102,.1),(177,.072),(272,.093),(398,.109),(572,.072),(934,.03)]:
        air(a*band(n,f,.086)*(1+.44*drift(n,5)),.071)
    for i in range(17):
        strain(rand(0,10),rand(.5,1.5),rand(.05,.115),rand(117,212),rand(-.12,.12),.41)
    # The load shifts almost imperceptibly between bundles of taut cables.
    quiet_detail('air-below-pan',-43.7,9,9613,[
        (408,.13,.49,4,.14),(568,.14,.62,3,.18),(804,.15,.43,6,.15),
        (979,.12,.28,5,.19),(1250,.14,.12,8,.22)])


def close_pass(t,i,sign):
    # The leading edge bends stems. The trailing eddy lifts the coat again
    # after a brief lull. Both move with the prevailing wind.
    wake = (3.15,3.27,3.16)[i-1]
    crown = np.exp(-((t-2.49)/.455)**2)
    eddy = np.exp(-((t-wake)/.184)**2)
    ripple = 1+.12*drift(len(t),49)+.08*drift(len(t),123)
    lull = 1-.19*np.exp(-((t-(wake-.26))/.119)**2)
    bus[:] *= (lull*(1.16 + (1.40*crown+1.37*eddy)*ripple))[:,None]
    # Cloth close to the ear. A loose hem catches, pulls taut and releases.
    for s,d,g,p in [(2.06,.48,.41,-.21),(2.28,.42,.58,.12),
                    (2.47,.34,.49,-.15),(wake-.18,.36,.33,.24)]:
        rub(s+rand(-.04,.04),d,(1.44 if i==3 else 1.30)*g,rand(415,608),p,rand(13,25),.69)
    # Several patches of blades fold at different rates under the same front.
    for center,level in [(2.22,.53),(2.48,1),(2.65,.7),(wake,.65)]:
        side = sign*.62*np.tanh((center-2.46)*2.8)
        for _ in range(8):
            s = center+rand(-.147,.059)
            p = side+rand(-.31,.31)
            rub(s,rand(.09,.27),level*rand(.08,.228)*(1.48 if i==3 else 1),rand(1070,2430),p,57)
            for _ in range(7):
                grain(s+rand(.012,.14),rand(.018,.092),level*rand(.102,.35),
                      rand(1830,4870),.44,p,.12,.36)
    # A smaller roll of turbulent air carries the loose stems away.
    place(0,eddy*(.58*band(len(t),245,.68)+.46*band(len(t),714,.58)),
          1+.3*drift(len(t),53),.7*sign)


def fit_door(hit,a):
    # Set the balance between the panel and its edge from the energy
    # surviving a mono fold-down. Use a broad crossover to avoid ringing.
    hit[-frames(.02):] *= smooth(np.linspace(1,0,frames(.02)))[:,None]
    pad = frames(.025)
    f = np.fft.rfftfreq(len(hit)+2*pad,1/SR)
    z = np.fft.rfft(np.pad(hit,((pad,pad),(0,0))),axis=0)
    energy = abs(z.mean(axis=1))**2
    ratio = np.sqrt(energy[f<300].sum()/energy[f>=300].sum())
    edge = ratio/(2.69-1.25*a)
    curve = 1+(edge-1)*smooth((f-195)/205)
    hit[:] = np.fft.irfft(z*curve[:,None],axis=0)[pad:-pad]
    hit[:14] *= smooth(np.arange(14)/14)[:,None]
    hit[-frames(.009):] *= smooth(np.linspace(1,0,frames(.009)))[:,None]
    hit /= focus(hit,.1)
    # Shorten unusually sharp contact spikes without damping the panel.
    hit[:] = 3.7*np.tanh(hit/3.7)
    hit *= 10**(-19*(1-a)/20)/focus(hit,.1)


def gusts():
    for i,sign in enumerate([1,-1,0],1):
        t = begin(6)
        n = len(t)
        far = amp(t,0,.081,.85,.22,1.74,.47,2.48,1,3.26,.58,4.47,.2,5.49,0)
        near = np.exp(-((t-2.51)/.61)**2)
        loc = sign*.83*np.tanh((t-2.49)*1.84)
        x = (.64*band(n,121,.86)+.4*band(n,311,.58))*(1+.27*drift(n,21))
        x += .24*band(n,598,.54)*(1+.33*drift(n,13))
        place(0,x*far,.81,loc)
        y = .64*band(n,190,.77)+.29*band(n,880,.75)+.23*band(n,2120,.67)
        place(0,y*near*(1+.28*drift(n,34)),1,loc*.73)
        if not sign:
            # High overhead: widen at the crown, then dull the rearward wake.
            a = 1-smooth((t-2.53)/.84)
            for p in [-1,1]:
                place(0,band(n,5200,.43)*near*a,.24,p*near*.91)
                place(0,band(n,717,.74)*near,.43,p*near*.86)
        rub(2.14,.78,.43,287,0,17)
        for _ in range(82):
            s = np.clip(rng.normal(2.49,.31),1.52,3.61)
            grain(s,rand(.023,.18),rand(.029,.14),rand(1440,5470),.46,np.clip(rand(-.49,.49)+.5*sign*(s-2.5),-.93,.93),.16,.38)
        ref = focus(bus,.1)
        with layer(5410+i):
            close_pass(t,i,sign)
        bus[frames(5.5):] = 0
        save('gust'+str(i),-26.2,reference=ref)
    for i in (1,2):
        begin(5)
        times = [0,.32,.6,.91,1.19,1.46,1.72,2.01,2.26,2.5] if i==1 else [0,.39,.74,1.09,1.46,1.73,2.05,2.4]
        for j,s in enumerate(times):
            a = j/(len(times)-1)
            # The stile, jamb and latch share one contact. Distance takes
            # the edge off the attack and the little tongue inside the lock.
            p = (.75-.71*a)*(-1)**i+rand(-.04,.04)
            f = rand(139,186)
            board(s,1,f,p,.046,.65+.21*a,2)
            board(s+rand(.002,.005),.48,1.65*f,p,.032,.74+.1*a,0)
            if rand()<.82:
                metal(s+rand(.006,.012),.038+.077*a,rand(803,1450),p,.022)
            if j%3==0:
                board(s+.003,.22,f,p,.036,.68,2)
            # Calibrate each panel before the next strike. The small
            # variations in cavity size must not reverse the approach.
            hit = bus[frames(s):frames(s+.24)]
            fit_door(hit,a)
            bus[frames(s+.24):frames(s+.245)] = 0
        strain(times[-1]-.085,.32,.072,217,.09*(-1)**i,.77)
        save('gust-doors'+str(i),-17.4)


def weight(s,g,pitch,pan=0,soft=1):
    # Soil and body displacement. A very short compression drops into a
    # much slower ground vibration. Keep a little grit above phone cutoff.
    t = time(.52*soft)
    n = len(t)
    a = .00145*soft**2
    y = osc(t,pitch,.87,.012*soft)*1.1*env(t,a,.073*soft)
    y += .52*osc(t,pitch*1.91,.51,.014)*env(t,a,.046*soft)
    y += (.57*band(n,pitch*1.67,.81)+.36*band(n,264/soft,.77))*env(t,a,.053*soft)
    y += .38*band(n,762/soft,.86)*env(t,a*.36,.016*soft)
    place(s,balance(y*smooth((.52*soft-t)/.035),t,.014*soft),g,pan)


def rooms():
    t = begin(2)
    air(field(len(t))*.146*(1-smooth((t-.042)/.41)),.2)
    weight(.009,.49,98,0,1.57)
    rub(0,.32,.32,639,-.12,62)
    rub(.063,.52,.16,275,.09,24)
    for _ in range(23):
        grain(rand(.018,.18),rand(.012,.055),rand(.018,.054),rand(968,3160),.53,rand(-.26,.26))
    board(.167,.15,164,.06,.067,.49,2)
    strain(.29,.51,.21,172,.14,.5)
    rub(.43,.84,.048,453,.16,15)
    board(.794,.054,238,.13,.045,.51,0)
    air(.044*band(len(t),170,.69)*smooth(t/.33)*smooth((2-t)/.92))
    save('home-in',-26)
    t = begin(1.2)
    rub(0,.264,.35,440,-.07,43)
    board(.007,.32,206,-.08,.042,.52,2)
    grain(.092,.21,.17,1927,.81,.14)
    x = (.39*field(len(t))+.063*band(len(t),1680,.82))*smooth((t-.053)/.24)*smooth((1.2-t)/.72)
    air(x,.24)
    rub(.163,.44,.11,960,.26,31)
    save('home-out',-26.8)


def warnings():
    begin(1.2)
    # One pin under load: a little torn edge, the tongue and a lighter burr.
    grain(0,.031,.27,3170,.72,0,.04)
    metal(.001,.69,2193,0,.034,-.073)
    metal(.037,.38,1572,.027,.055,.054)
    grain(.034,.049,.16,1413,.65)
    t = time(.18)
    # The small bright edge of the retainer lives between the escapement
    # and its upper partials. It flexes downwards as the load comes off.
    edge = osc(t,2070,.137,.012)+.48*osc(t,2183,.069,.009)
    place(.001,edge*env(t,.0007,.019),.71)
    save('drop-loose',-21.6)
    t = begin(1.2)
    n = len(t)
    u = t/1.2
    # Sky to face: rise in angular size and air pressure, with ragged edges.
    for j,(f,a) in enumerate([(96,.84),(186,.66),(380,.51),(790,.31),(1540,.19),(2960,.083)]):
        v = (.073+.088*u+.839*u**(2.65+.26*j))*(1+.135*drift(n,10+j))
        place(0,band(n,f,.68)*v,a)
    for p in [-1,1]:
        place(0,band(n,684,.89)*u**3,.32,p*.72*u**2)
    # Air whistling across the rim with a fluctuating effective aperture.
    for hz,a in [(275,.29),(634,.12),(1260,.065)]:
        pressure = (1+.48*drift(n,21))
        phase = TAU/SR*np.cumsum(hz*(.67+.88*u**1.54+.08*drift(n,31)))
        place(0,np.sin(phase)*pressure*(.103+.897*u**2),a)
    bus[:] *= (1+1.12*u**12)[:,None]
    # The bow wave compresses at the cut. Turn through zero on the last
    # sample, leaving no space for a tail between the two sound files.
    left = t[-1]-t
    crest = 1.055*np.max(abs(bus))
    polarity = np.sign(bus[-118].mean()) or 1
    w = smooth((.0105-left)/.003)
    compression = np.sin(np.pi*np.minimum(left/.0026,1))**2
    recoil = np.sin(np.pi*np.clip((left-.0026)/.0049,0,1))**2
    pulse = compression - recoil*(compression.sum()/recoil.sum())
    bus[:] = (1-w[:,None])*bus + (polarity*crest*pulse)[:,None]
    counter = np.sin(np.pi*np.clip((left-.012)/.15,0,1))**2
    bus[:] -= (counter/counter.sum())[:,None]*bus.sum(axis=0)
    save('drop-fall',-12.8)


def dust(s,d,g,pan=0):
    rub(s,d,g,583,pan,13,.32)
    for _ in range(42):
        pos = rand(0,.92)
        grain(s+pos*d,rand(.012,.058),g*rand(.12,.56)*(1-pos),rand(830,3910),.74,rand(-.7,.7))


def split(s,g,pan=0,d=.088):
    # Splinter fibres separate in uneven bundles.
    grain(s,d*.4,g,2190,.97,pan,.016,.16)
    for _ in range(13):
        u = rand()**2
        p = pan+rand(-.14,.14)
        f = rand(620,4100)
        grain(s+d*u,rand(.004,.031),g*rand(.23,.89)*(1-.7*u),f,.64,p,.036,.21)
    board(s+.004,.59*g,rand(297,478),pan,.019,1.11,1)


def shards(s,d,g,count):
    for i in range(count):
        u = rand()**1.51
        k = s+d*u
        p = rand(-.85,.85)*(.33+.67*u)
        a = g*rand(.22,1)*(1-.7*u)
        f = rand(1430,6140)
        metal(k,a,f,p,rand(.009,.043),rand(-.018,.018),True)
        if i%3==0:
            metal(k+rand(.022,.086),.39*a,f,p,.015,0,True)


def spring(s,g,p):
    # Coupled coils unwind, beating and detuning under changing load.
    t = time(1.33)
    y = np.zeros_like(t)
    for f,a in [(236,.46),(352,.47),(528,.27),(765,.29),(1042,.14),(1541,.1)]:
        wobble = np.sin(TAU*8.1*t+.7)*np.exp(-t/.28)
        phase = TAU*f*(t+.0017*wobble+.006*(1-np.exp(-t/.073)))
        y += a*np.sin(phase)*np.exp(-t/(.39*(236/f)**.44))
        y += .48*a*np.sin(phase+TAU*4.73*t)*np.exp(-t/.21)
    place(s,y*smooth(t/.003)*smooth((1.33-t)/.24),g,p)


def clock_hour():
    # Single bent steel gong rod. All decay belongs to the rod itself.
    t = time(1.8)
    y = np.zeros_like(t)
    for f,a,life in [(301,1,.65),(305,.42,.58),(609,.52,.43),(824,.34,.54),
                     (1212,.21,.31),(1676,.26,.2),(2487,.12,.13),(3790,.08,.056)]:
        y += a*osc(t,f,.014,.11)*np.exp(-t/life)
    place(2.2,y*smooth(t/.0017)*smooth((1.8-t)/.32),.47)
    board(2.2,.17,414,0,.027,.84,1)


def collapse(seed,contacts,fractures,density):
    # A loaded frame folds in stages. Rows are onset, relative force,
    # panel pitch, lateral position and the way the wood is supported.
    with layer(seed):
        for s,g,f,p,style in contacts:
            board(s,.66*g,f,p,.057 if style!=3 else .039,.93,style)
            # Friction drives broad, moving resonances between the individual
            # blows. Their decay ends with the compression of the joint.
            t = time(.151)
            n = len(t)
            force = env(t,.012,.051)*smooth((.151-t)/.041)
            flex = .59*band(n,f,.37)+.37*band(n,1.68*f,.34)
            flex += .19*band(n,2.61*f,.44)
            place(s,flex*force*(1+.37*drift(n,14)),g,p*.69)
        for s,g,p in fractures:
            split(s,g,p,.069)
    # Keep the leading blow distinct from later contacts, including the
    # second end of the bed. Soft limiting only catches the tallest spikes.
    t = time(.4)
    x = bus[:len(t)]
    ceiling = (4.85-1.70*smooth((t-.017)/.016))[:,None]
    x += (ceiling*np.tanh(x/ceiling)-x)*smooth((.38-t)/.07)[:,None]
    x *= (1+density*smooth((t-.016)/.042)*smooth((.33-t)/.091))[:,None]


def drops():
    begin(2.5)
    weight(0,2.1,66)
    board(0,1.63,113,-.06,.069,.94,2)
    board(.006,1.02,193,.17,.047,1.03,0)
    split(.008,.85,.12)
    split(.062,.76,-.22,.146)
    board(.136,.76,142,-.29,.08,.96,1)
    metal(.157,.18,811,-.26,.069)
    strain(.178,.36,.77,254,.3,1.47)
    board(.398,.63,123,.42,.069,.87,0)
    metal(.421,.16,1126,.4,.045)
    for s,g,p in [(.654,.49,-.29),(.751,.28,-.36),(1.024,.32,-.42),(1.107,.16,-.46),(1.226,.063,-.48)]:
        board(s,g,238,p,.047,.86,1)
    dust(.122,1.99,.079)
    collapse(8651,[
        (.005,1.3,383,-.02,2),(.036,.98,215,.16,2),(.073,.9,372,-.14,0),
        (.101,.81,263,.07,0),(.144,.85,318,-.16,1),(.181,.89,249,.16,2),
        (.211,.76,374,-.23,0)],[(.032,.66,.17),(.107,.8,-.21),(.174,.66,.19),(.213,.61,-.07)],.09)
    save('drop-wardrobe',-9.93)

    begin(2.5)
    weight(0,1.94,79,-.14)
    board(.001,1.58,148,-.15,.066,1.06,1)
    split(.011,.81,-.21)
    weight(.129,1.02,84,.18)
    board(.131,.97,156,.17,.073,1,1)
    for j,s in enumerate([.044,.181,.231,.272,.36,.515,.635,.693,.852,1.07]):
        board(s,rand(.28,.69)*(1-.061*j),rand(213,431),rand(-.58,.58),rand(.03,.062),1.04,3)
    metal(.233,.25,682,.26,.058)
    spring(.385,.51,.26)
    dust(.163,1.78,.057)
    collapse(8652,[
        (.003,1.65,373,-.13,1),(.025,1.15,339,-.1,1),(.054,1.29,425,-.16,3),
        (.092,1.32,362,.05,3),(.119,.91,338,.08,1),(.155,1.47,345,.16,1),
        (.184,1.04,458,.23,3),(.212,1.05,396,-.24,3)],
        [(.018,1.12,-.18),(.078,.92,-.14),(.147,1.02,.18),(.205,.78,.24)],.135)
    save('drop-bed',-9.77)

    begin(2.2)
    board(0,1.49,236,-.07,.052,1.03,1)
    board(.004,1.24,326,.07,.043,1.09,3)
    board(.012,.95,162,-.23,.046,1,0)
    weight(.003,.76,108)
    split(.016,.54,.14)
    for j in range(9):
        s = .043+.113*j+rand(-.018,.017)
        p = rand(-.54,.54)
        f = rand(204,495)
        for k in range(3):
            board(s+k*rand(.015,.046),rand(.29,.71)*(1-.069*j)*(1-.25*k),f*rand(.93,1.39),p,.035,1.04,1 if k!=1 else 3)
    dust(.071,1.29,.049)
    for s,a,f in [(1.201,.31,229),(1.365,.24,246),(1.486,.15,234),(1.554,.085,260),(1.607,.062,230)]:
        board(s,a,f,.36,.036,.89,3)
    collapse(8653,[
        (.007,1.21,398,.1,1),(.027,.97,467,-.14,3),(.048,.92,295,-.09,1),
        (.069,.81,478,.21,3),(.093,.96,355,.15,1),(.124,1,412,-.25,3),
        (.149,1.07,318,-.12,1),(.171,.88,517,.24,3),(.198,.97,401,-.17,3),
        (.227,.72,324,.25,1)],[(.046,.82,.15),(.115,.85,-.19),(.164,.72,.21),(.212,.69,-.14)],.11)
    save('drop-chairs',-10.06)

    begin(1.4)
    weight(0,1.13,74,0,1.96)
    rub(.001,.35,.41,371,.06,36)
    grain(0,.49,.26,145,.88,0,.048,.32)
    dust(.092,1.07,.081)
    for s,g in [(.319,.28),(.633,.12),(.847,.048)]:
        weight(s,g,89,.12,1.78)
        rub(s,.262,g*.26,440,-.11,14)
    save('drop-mattress',-21.8)

    begin(4)
    weight(0,1.86,74)
    board(.002,1.67,172,-.08,.062,1.02,2)
    split(.012,.84,-.17)
    grain(.014,.117,.59,4310,.86,.1,.014)
    shards(.026,.74,.24,56)
    for s,g,p in [(.064,.76,.19),(.148,.57,-.21),(.217,.42,.21),(.39,.34,.1),(.477,.21,.23),(.681,.12,-.16),(.767,.085,-.17)]:
        board(s,g,rand(138,246),p,.054,.81,2)
        metal(s+.006,g*.61,rand(447,658),p,.062)
    dust(.053,.94,.061)
    bus[frames(1.01):frames(1.1)] *= smooth(np.linspace(1,0,frames(.09)))[:,None]
    bus[frames(1.1):] = 0
    clock_hour()
    collapse(8654,[
        (.004,1.78,411,-.06,2),(.031,1.06,261,-.16,0),(.074,.84,368,.14,2),
        (.104,1.2,287,.04,2),(.129,.91,421,.16,1),(.166,1.07,321,-.17,2),
        (.203,1.07,362,.14,0)],[(.023,.76,-.13),(.098,.72,.16),(.173,.78,-.11)],.16)
    save('drop-clock',-9.68)


def walking():
    begin(1.4)
    split(0,1.68,-.14)
    split(.006,1.52,.12)
    board(.001,1.13,226,.03,.043,1.12,3)
    board(.017,1.12,138,-.11,.051,1.01,1)
    strain(.026,.147,.87,269,.17,2.15)
    grain(.066,.34,.47,318,.82,0,.23,.28)
    for i,s in enumerate([.124,.185,.316,.46,.69,.803,1.086]):
        p = rand(-.56,.56)
        board(s,.47*.72**i,rand(215,452),p,.043,1-.058*i,3)
        grain(s,.087,.127*.72**i,rand(619,1984),.87,p)
    save('junk-breaks',-12.7)
    for i,(f,style,length,delay,p) in enumerate([(162,2,.048,.063,-.072),(219,1,.039,.051,.058),(187,0,.054,.079,-.04),(262,3,.042,.056,.074)],1):
        begin(.35)
        weight(0,.72,rand(94,121),p,1.08)
        rub(.001,.158,.131,622,p,41)
        board(.002,.81,f,p,length,.71,style)
        board(delay,.32,1.41*f,-p,length*.78,.69,style)
        if i==1:
            metal(.087,.055,942,p,.023)
        elif i==3:
            board(.115,.095,f*.89,p,.027,.67,2)
        else:
            strain(.036,.129,.19,rand(180,305),p,1.38)
        save('step-junk'+str(i),-20.9+rand(-.45,.45))


def detail():
    begin(1.6)
    rub(0,.21,.25,646,-.07,43)
    board(.024,.18,142,-.09,.038,.41,2)
    rub(.133,.38,.17,377,-.09,23)
    # The wrapping drags along the grain in two strokes.
    rub(.336,.794,.29,498,.02,56)
    rub(.763,.512,.19,723,.08,71)
    for i in range(47):
        s = rand(.37,1.214)
        grain(s,rand(.016,.055),rand(.018,.064),rand(674,2046),.55,(s-.7)*.33)
    board(1.205,.43,169,.11,.046,.44,2)
    grain(1.2,.207,.16,275,.81,.09,.041)
    rub(1.235,.272,.082,587,.09)
    save('bolt-soft',-32.6)

    for i,(f,lag) in enumerate([(869,.032),(1036,.023),(1259,.013)],1):
        begin(.45)
        # Increasingly tight engagement of the escapement, with no chime.
        board(0,.31,328+i*53,0,.021,.93,1)
        grain(.001,.024,.37,3250,.69,0,.032)
        metal(.002,.28,f*1.53,0,.016)
        board(lag,.256,f*.41,0,.028,.88,0)
        metal(lag,.50+i*.035,f,0,.024+.003*i,-.013)
        grain(lag,.039,.124,1470,.76,0,.049)
        # A damped pallet suppresses the band reserved for the loose pin.
        lag = np.arange(-85,86)/SR
        felt = np.exp(-.5*(TAU*485*lag)**2)
        notch = 2*np.cos(TAU*2160*lag)*felt/felt.sum()
        for channel in bus.T:
            channel -= .62*np.convolve(channel,notch,'same')
        save('beat'+str(i),-21.4+.72*i)

    begin(1.1)
    board(0,1.06,219,-.054,.049,.99,0)
    grain(0,.102,1.58,3860,.91,0,.008,.17)
    for s in [.002,.009,.013,.022,.037,.052]:
        metal(s,.67,rand(1070,2720),rand(-.28,.28),.036,rand(-.039,.029),True)
    shards(.013,.274,.38,58)
    shards(.284,.681,.166,47)
    for p in (-.52,.52):
        grain(.043,.264,.26,5360,.72,p,.19,.32)
    strain(.112,.166,.27,311,.06,1.13)
    save('shattered',-12.3)

    begin(1)
    weight(0,1.19,103,0,1.42)
    rub(0,.191,.44,353,-.08,46)
    grain(.028,.222,.58,1380,.94,0,.061,.25)
    for p in (-.52,.52):
        grain(.05,.46,.37,635,.92,p,.18,.29)
    for _ in range(65):
        s = rand(.102,.878)
        grain(s,rand(.033,.128),.073*(1-s)**1.6,rand(1660,5610),.5,rand(-.86,.86),.25,.39)
    save('burst',-16.5)


if __name__ == '__main__':
    beds()
    gusts()
    rooms()
    warnings()
    drops()
    walking()
    detail()
    (out/'music.json').write_text('[]\n',encoding='utf-8')
