#!/opt/homebrew/bin/python3
"""Lighter Than the Dead | Dropfields and Pillar, small effects."""
import sys
import wave
from pathlib import Path
import numpy as np

SR = 44100
TAU = 2*np.pi
SEED = 371905
rng = np.random.default_rng(SEED)
U = lambda a, b: rng.uniform(a, b)


def frames(sec):
    return round(sec*SR)


def time(sec):
    return np.arange(frames(sec))/SR


def smooth(x):
    x = np.clip(x, 0., 1.)
    return x*x*(3.-2.*x)


def shape(t, *points):
    """Cubic envelope with zero slope at each landmark."""
    xs, ys = np.array(points).reshape(-1, 2).T
    a = np.interp(t, xs, np.arange(len(xs)))
    i = np.minimum(a.astype(int), len(xs)-2)
    return ys[i] + (ys[i+1]-ys[i])*smooth(a-i)


def unit(x):
    return x / np.sqrt(np.mean(x*x)+1.e-24)


def band(t, hz, octaves=.65):
    """A circular noise field. Bandwidth is the spread in octaves."""
    f = np.fft.rfftfreq(len(t), 1/SR)
    g = np.exp(-.5*(np.log2(np.maximum(f, .01)/hz)/octaves)**2)
    g *= smooth((18500-f)/6000)
    return unit(np.fft.irfft(g*np.fft.rfft(rng.standard_normal(len(t))), len(t)))


def rough(t, rate, depth):
    # Periodic irregular motion, bounded even for long stretches of friction.
    return 1+depth*np.tanh(band(t, rate, .78))


def puff(t, rise, decay):
    return (1-np.exp(-t/rise))*np.exp(-t/decay)


def modes(t, table, pitch=1., damp=1., spread=0.):
    """Partial frequencies, initial amplitudes and individual 1/e decay times."""
    x = np.zeros_like(t)
    for f, a, life in table:
        phase = TAU*f*pitch*(1+U(-spread,spread))*t
        x += a*np.sin(phase)*np.exp(-t/(life*damp))
    return x


def rub(t, table, density, pitch=1.):
    # A travelling point of contact excites many resonances at once. Vary
    # both grain size and intervals to avoid pitched, repeating scratches.
    n = len(t)
    force = np.zeros(n)
    k = int(n*density/SR)
    np.add.at(force, rng.integers(n,size=k), rng.lognormal(0,.69,k))
    force -= force.mean()
    ir = modes(t, table, pitch)
    return unit(np.fft.irfft(np.fft.rfft(force)*np.fft.rfft(ir), n))


def put(out, at, x, pan=0.):
    start = frames(at)
    y = x[:,None]*np.array([1.-pan,1.+pan])
    m = min(len(y),len(out)-start)
    out[start:start+m] += y[:m]
    if m < len(y):
        out[:len(y)-m] += y[m:]


def knock(sec, table, pitch=1., damp=1., grain=.15, color=1800):
    t = time(sec)
    x = modes(t, table, pitch, damp, .012)
    x += grain*band(t,color,.85)*puff(t,.0003,.006*damp)
    return x*smooth(t/.00032)*smooth((sec-t)/.008)


def shock(t, f, length, fall=.85):
    # A compressed surface springs back and loses stiffness very quickly.
    d = length*.28
    return np.sin(TAU*f*(t+fall*d*(1-np.exp(-t/d))))*puff(t,.00055,length)


DESK = [(106,.5,.045),(182,.6,.035),(317,.5,.024),(523,.28,.017),
        (796,.29,.013),(1283,.135,.009),(2106,.08,.007)]
CUP = [(837,.17,.037),(1397,.61,.081),(1420,.35,.062),(2605,.29,.047),
       (3861,.15,.024),(5780,.06,.015)]
FRAME = [(137,.48,.032),(234,.65,.026),(391,.62,.022),(657,.31,.013),
         (743,.2,.008),(1234,.16,.009),(2091,.08,.005)]
IRON = [(461,.52,.052),(755,.33,.087),(1151,.65,.106),(1714,.52,.091),
        (2365,.55,.062),(3484,.32,.045),(4500,.17,.029),(6332,.16,.014)]


def rope(y, i):
    t = time(4)
    apex = (1.66,2.13)[i]
    load = shape(t,0,.012,.58,.31,apex,1,apex+.42,.83,3.54,.025,3.93,0)
    p = (1.,.89)[i]
    base = .48*band(t,43*p,.26)+.37*band(t,78*p,.36)
    base += .28*band(t,146*p,.43)*rough(t,5,.28)
    put(y,0,base*load)
    # Groups of strands slip locally, always under the same slow pull.
    cable = [(66,.7,.048),(109,.72,.039),(188,.6,.021),(302,.36,.013),
             (417,.31,.01),(615,.19,.008),(933,.1,.006)]
    for side in [-1,1]:
        grind = rub(t,cable,315,p*U(.92,1.12))
        hairs = .15*band(t,460)+.071*band(t,1170)+.013*band(t,2600)
        drag = (.29*grind+hairs*rough(t,49,.65))*rough(t,2.5,.61)*rough(t,16,.42)
        put(y,0,drag*load**1.25,side*.14)
    for _ in range(88):
        at = U(.06,3.36)
        s = time(.31)
        stress = load[frames(at)]
        slip = knock(.31,cable,U(.8,1.23),U(.65,1.3),.24,930)
        slip *= smooth(s/.004)
        put(y,at,stress*U(.08,.48)*slip,U(-.19,.19))
    # Fine breaking friction above the pressure wave, for small speakers.
    for _ in range(21):
        at = U(.25,3.24)
        s = time(U(.09,.37))
        bristle = rub(s,cable[3:],U(570,1900),U(.83,1.18))
        envelope = puff(s,.007,len(s)/SR*.22)*rough(s,74,.69)
        put(y,at,.25*bristle*envelope*load[frames(at)]*smooth((s[-1]-s)/.018))


def cup(y, i):
    t = time(1.4)
    # A sleeve, the near edge of the foot ring, then the rest of the base.
    sleeve = shape(t,0,.21,.128,1,.25,.21,.4,0,.57,.45,.72,0)
    put(y,0,(.056*band(t,540)+.014*band(t,1900))*sleeve*rough(t,24,.42))
    for at, force, ring in [(.196,.49,.92),(.247,1,.57),(.277,.24,.25)]:
        put(y,at,force*knock(.46,DESK,1.19,.83,.2,1140))
        put(y,at,ring*knock(.62,CUP,1.,1.,.09,2420),.022)
    # A small adjustment on the table and fingers leaving the handle.
    s = time(.45)
    slide = rub(s,DESK+CUP[:2],1200)*puff(s,.034,.072)*rough(s,31,.47)
    put(y,.39,.16*slide*smooth((.45-s)/.04))
    put(y,.61,.115*knock(.6,CUP,1.,.7,.11))
    put(y,.68,.028*band(time(.67),790)*puff(time(.67),.09,.12),-.06)


def chair(y, i):
    t = time(1.4)
    pull = shape(t,0,.09,.084,.72,.159,.51,.37,1,.55,.47,.612,0)
    for start, p, side in [(0,1.,-.05),(.052,.84,.07)]:
        s = time(.71)
        foot = rub(s,FRAME,530,p)*rough(s,19,.64)
        grit = band(s,743,.8)*rough(s,36,.45)
        # The foot briefly catches a board joint, then slips across it.
        foot *= shape(s,.19,1,.233,.17,.254,1.14,.29,1)
        put(y,start,pull[:len(s)]*(.26*foot+.112*grit),side)
    for at, amp, p in [(.019,.44,1.),(.526,.71,.86),(.609,.47,1.),(.913,1.1,.72),(1.04,.4,.79)]:
        put(y,at,amp*knock(.34,FRAME,p,1.1,.14,870))
    sit = shape(t,.49,0,.81,.68,.926,1,1.18,.17,1.32,0)
    put(y,0,sit*(.14*band(t,287)+.05*band(t,1010))*rough(t,13,.46))
    put(y,.894,.82*shock(time(.49),63,.072))
    for a in [.956,.971,1.025,1.06,1.119]:
        put(y,a,U(.13,.28)*knock(.22,DESK,1.4,.58,.17,1340))


def page(y, i):
    t = time(1.4)
    turn = shape(t,0,.06,.09,.47,.168,.22,.34,.95,.48,.59,.578,1,.63,.18,.768,0)
    palm = shape(t,.66,0,.82,.49,.982,.74,1.19,.26,1.31,0)
    flex = [(362,.4,.01),(587,.5,.006),(930,.55,.004),(1564,.38,.003),
            (2440,.33,.002),(4090,.21,.001)]
    flutter = rough(t,15,.47)*rough(t,63,.45)
    leaf = rub(t,flex,2940)+.42*band(t,2010)+.14*band(t,4530)
    put(y,0,.26*turn*leaf*flutter,-.052)
    put(y,0,.23*palm*(band(t,620)+.42*band(t,1680)+.19*band(t,2920))*rough(t,21,.37),.06)
    for _ in range(57):
        at = U(.021,.608)
        put(y,at,turn[frames(at)]*U(.22,.84)*knock(.07,flex,U(.88,1.26),1,.16,2870))
    put(y,.58,.95*knock(.3,DESK,1.24,.59,.54,1430))
    put(y,.607,.56*knock(.27,FRAME,1.14,.61,.31,1600))


# The phase offsets separate even the closest two escapements by 45 ms.
PHASES = (1.505214,2.249410,1.957838,1.291816,1.201287,.276236,.206053,.584788,.357521)
# Case resonance, pallet resonance, depth of second contact, backstop delay, level
CLOCKS = [(214,917,.49,.017,1.),(489,1651,.21,.006,.52),(302,1210,.63,.011,.76),
          (611,2617,.38,.004,.4),(383,1933,.14,.012,.55),(738,1524,.51,.008,.48),
          (550,3027,.24,.005,.35),(814,2311,.27,.009,.38),(1030,3492,.39,.003,.26)]


def clocks(y, i):
    for j,(case,pallet,depth,gap,gain) in enumerate(CLOCKS):
        n = j+4
        side = (j-4)*.026
        metal = [(case,.84,.018),(case*1.65,.43,.009),(pallet,.64,.006),
                 (pallet*1.42,.27,.004),(pallet*2.15,.15,.003)]
        for k in range(n):
            start = (PHASES[j]-.212+k*12/n)%12
            p = 1 if (n%2 or k%2==0) else .925
            tick = knock(.143,metal,p,1.18-j*.065,.26,pallet*1.35)
            stop = knock(.105,metal,p*1.19,.59,.19,pallet)
            put(y,start,gain*tick,side)
            put(y,(start+gap)%12,depth*gain*stop,side)


def drop(y, i):
    t = time(2.6)
    p = [1.,.81,1.19][i]
    # Only low pressure and the broken timber make it across the plain.
    body = (.64*band(t,57*p,.31)+.5*band(t,111*p,.49)+.24*band(t,221*p,.53))
    put(y,0,body*puff(t,.018,.28)*rough(t,6,.33))
    for at, strength in [(0,1.),([.09,.145,.058][i],.52),([.313,.26,.404][i],.27)]:
        s = time(.78)
        fall = shock(s,53*p,.094,.55)+.47*band(s,161*p)*puff(s,.006,.098)
        fall += (.31 if i!=1 else .47)*band(s,382*p**.4,.55)*puff(s,.01,.112)
        put(y,at,fall*strength*smooth(s/.005))
    for _ in range(34):
        at = U(.121,1.43)
        bits = knock(.44,FRAME[1:],U(.86,1.41)*p**.5,.85,.43,890)
        put(y,at,bits*U(.27,.84)*np.exp(-at/.55),U(-.108,.108))
    t = time(1.86)
    put(y,.69,.026*band(t,180)*puff(t,.15,.41)*rough(t,6,.46))


def hooks(y, i):
    t = time(.8)
    for at, p, g, d in [(0,.88,1.,1.),(.006,1.29,.91,.85),(.041,.9,.53,.72),
                        (.152,.76,.67,.47),(.339,1.06,.41,.64),(.391,1.29,.54,.83)]:
        dur = min(.68,.8-at)
        put(y,at,g*knock(dur,IRON,p,d,.47,3200),U(-.09,.09))
    turn = shape(t,.04,0,.122,.39,.162,.18,.263,.46,.345,.18,.407,0)
    rasp = .4*rub(t,IRON,1050,.87)+.17*band(t,2840,.58)
    put(y,0,turn*rasp*rough(t,34,.77))
    wide = shape(t,.17,0,.395,1,.593,.35,.771,0)
    put(y,0,wide*(.26*band(t,279)+.13*band(t,671)+.034*band(t,1608)),.17)
    put(y,0,1.18*shock(t,107,.051))


def opens(y, i):
    t = time(.5)
    # Cloth takes the air first, then successive struts hit their stops.
    cloth = shape(t,0,.06,.013,.41,.035,1,.048,.68,.11,.21,.28,0)
    fabric = band(t,380,.87)+.64*band(t,1098)+.37*band(t,2830)+.16*band(t,6210)
    put(y,0,cloth*fabric*rough(t,70,.29))
    put(y,.024,2.19*shock(time(.47),86,.067,1.14))
    for at in [.044,.05,.057,.074,.102,.129]:
        snap = knock(.36,IRON,U(1.,1.28),.32,.54,3780)
        put(y,at,.91*snap*np.exp(-((at-.046)/.054)**2),U(-.14,.14))
    put(y,.102,.52*knock(.39,FRAME,1.43,1.42,.32,1700))
    put(y,0,.18*band(t,246,.85)*shape(t,0,0,.063,1,.263,.4,.46,0))


def falls(y, i):
    # All stochastic processes here live on a circle, including modulators.
    t = time(3)
    pressure = rough(t,.89,.105)*rough(t,3.5,.085)
    put(y,0,(.49*band(t,137)+.39*band(t,313)+.18*band(t,722))*pressure)
    for side in [-.135,.135]:
        hiss = .16*band(t,1252)+.058*band(t,2712)+.022*band(t,4820)
        flap = (.127*band(t,434)+.078*band(t,831))*rough(t,15,.58)*rough(t,1.8,.53)
        put(y,0,(hiss+flap)*pressure,side)
    ribs = rub(t,IRON[:3],350,.83)*rough(t,8,.74)*rough(t,2,.48)
    put(y,0,.043*ribs)


def bell(y, i):
    t = time(1.8)
    put(y,0,.31*knock(.3,FRAME,1.25,.64,.19,1290))
    # A pair of slightly split bending modes on a felt-mounted brass dome.
    brass = [(791,1,.335),(794.6,.34,.252),(1628,.39,.148),(2256,.22,.12),
             (3185,.08,.067),(4563,.037,.037)]
    s = time(1.751)
    sound = modes(s,brass)*smooth(s/.0018)
    put(y,.046,sound*smooth((1.751-s)/.25))
    put(y,.042,.42*knock(.38,DESK,1.87,.69,.28,2170))
    put(y,.144,.093*knock(.23,FRAME,1.35,.61,.14))
    put(y,0,(.043*band(t,480)+.017*band(t,1300))*puff(t,.018,.241)*rough(t,9,.52))


def bowl(y, i):
    t = time(1.6)
    vessel = [(475,.52,.063),(763,.76,.108),(1228,.39,.072),(2043,.22,.041),(3419,.1,.022)]
    turn = shape(t,0,.08,.19,.51,.532,.94,.819,.75,1.098,.42,1.25,0)
    contact = rub(t,DESK+vessel,1220,.973)*rough(t,28,.59)*rough(t,6,.37)
    # Tool marks around the foot pass the wooden wedge at decreasing speed.
    angle = np.pi*smooth((t/1.22)**.74)
    contact *= 1+.23*np.sin(27*angle)+.12*np.sin(49*angle+.8)
    put(y,0,turn*(.168*contact+.051*band(t,1128)))
    # The chip first tips under the load, then rocks back on the table.
    for at,g in [(0,.33),(.182,.24),(.468,.34),(.801,.4),(1.071,.65),(1.198,.42),(1.264,.18)]:
        sec = min(.58,1.6-at)
        put(y,at,g*knock(sec,DESK,1.49,.84,.19,1140))
        put(y,at+.003,.72*g*knock(sec-.004,vessel,1.,.82,.13,2130),.055)


def ruler(y, i):
    t = time(.45)
    p = [1.,.948,1.059][i]
    v = [.196,.213,.182][i]
    # A coherent broad face, displacing air, with a much thinner edge.
    face = shape(t,0,.041,.051,.29,.119,1,v,.57,.33,.14,.44,0)
    edge = shape(t,0,.028,.062,.38,.116,1,.16,.49,.288,.151,.394,0)
    put(y,0,(.44*band(t,191*p,.58)+.47*band(t,361*p,.43))*face)
    air = .65*band(t,643*p,.46)+.21*band(t,1265*p)+.062*band(t,2421)
    # Airflow follows the accelerating edge, and disperses as it stops.
    rate = shape(t,0,.68,.107,1.23,.216,.84,.45,.51)
    air = np.interp(np.cumsum(rate)/SR,t,air)
    put(y,0,air*edge*rough(t,32,.18))
    put(y,0,.19*band(t,277*p,.28)*shape(t,.047,0,.143,1,.359,0),.09)


def plumb(y, i):
    t = time(.5)
    p = [.975,1.056,1.][i]
    line = shape(t,0,.097,.028,.39,.111,.67,.164,1,.188,.61,.211,.17,.278,0)
    cord = [(810,.45,.003),(1281,.51,.002),(2161,.44,.0013),(3625,.38,.001)]
    # The plies pass the hand faster and faster, in short irregular groups.
    x = rub(t,cord,4100,p)
    twist = 1+.28*np.sin(TAU*(29*t+123*t*t)+.49*band(t,21))
    put(y,0,line*twist*(.46*x+.28*band(t,2313)+.087*band(t,5160))*rough(t,69,.49))
    weight = shape(t,.062,0,.13,.18,.18,1,.235,.37,.334,.107,.469,0)
    put(y,0,weight*(.51*band(t,172*p)+.59*band(t,402*p)+.23*band(t,829)),.04)
    put(y,.175,.54*shock(time(.324),88*p,.046))


def hit_rule(y, i):
    t = time(.4)
    p = [1.,.94,1.054,.976][i]
    board = [(162,.47,.04),(329,.52,.029),(491,.59,.025),(753,.47,.016),
             (1181,.27,.013),(1817,.15,.011),(3106,.08,.006)]
    put(y,0,1.14*knock(.368,board,p,U(.89,1.1),.35,1640))
    put(y,0,.93*shock(t,U(80,95),.053))
    slap = .75*band(t,578*p)+.74*band(t,1209)+.35*band(t,2740)+.13*band(t,5030)
    put(y,0,slap*puff(t,.00068,U(.014,.021)))
    fold = (.31*band(t,245)+.237*band(t,592)+.103*band(t,1530))
    put(y,0,fold*rough(t,31,.57)*puff(t,.004,.068),.048)


def hit_plumb(y, i):
    t = time(.35)
    p = [1.012,.97,.919,1.064][i]
    block = [(123,.57,.023),(325,.75,.014),(610,.58,.008),(902,.41,.006),
             (1702,.24,.004),(2210,.12,.003)]
    put(y,0,knock(.24,block,p,U(.91,1.13),.21,1270))
    put(y,0,1.21*shock(t,63*p,.041,1.52))
    dent = .56*band(t,213*p)+.96*band(t,488*p,.51)+.44*band(t,980)
    put(y,0,dent*puff(t,.00047,.026))
    put(y,0,(.22*band(t,141)+.106*band(t,720))*puff(t,.003,.06))
    s = time(.097)
    snap = .65*band(s,2556)+.21*band(s,4420)+.38*band(s,1313)
    put(y,U(.022,.034),snap*puff(s,.00039,.006),-.054)


# Name, length, variations, desired integrated loudness, renderer
ORDER = [
    ('anchor-rope',4.,2,-22,rope), ('home-cup',1.4,1,-29,cup),
    ('home-chair',1.4,1,-28,chair), ('home-page',1.4,1,-29,page),
    ('clocks',12.,1,-33,clocks), ('drop-far',2.6,3,-20,drop),
    ('hooks-catch',.8,1,-13.8,hooks), ('umbrella-opens',.5,1,-14.1,opens),
    ('umbrella-falls',3.,1,-30,falls), ('doorbell',1.8,1,-23.2,bell),
    ('bowl-wood',1.6,1,-27,bowl), ('rule-swing',.45,3,-21.5,ruler),
    ('hit-rule',.4,4,-21.7,hit_rule), ('plumb-swing',.5,3,-21.7,plumb),
    ('hit-plumb',.35,4,-21.6,hit_plumb)
]


def k_filter(n):
    # BS.1770 shelf and high pass at 44.1 kHz, evaluated on the FFT grid.
    z = np.exp(-1j*TAU*np.fft.rfftfreq(n))
    k = np.tan(np.pi*1681.974450955533/SR)
    h = k/.7071752369554196
    v = 10**(3.999843853973347/20)
    shelf = (v*(1-z)**2 + v**.4996667741545416*h*(1-z*z) + k*k*(1+z)**2)
    shelf /= ((1-z)**2 + h*(1-z*z) + k*k*(1+z)**2)
    k = np.tan(np.pi*38.13547087602444/SR)
    h = k/.5003270373238773
    return shelf*(1+h+k*k)*(1-z)**2/((1-z)**2+h*(1-z*z)+k*k*(1+z)**2)


def loudness(y, phone=False):
    n = max(len(y),frames(.4))+frames(.1)
    weighting = k_filter(n)
    if phone:
        f = np.fft.rfftfreq(n,1/SR)
        weighting *= f**2/np.sqrt(f**4+300.**4)
    audio = np.fft.irfft(np.fft.rfft(y.T,n)*weighting,n)
    blocks = np.sum(audio[:,:-frames(.1)]**2,axis=0)
    blocks = blocks[:len(blocks)//4410*4410].reshape(-1,4410).mean(1)
    windows = np.convolve(blocks,np.ones(4)/4,'valid')
    keep = windows[windows > .1*windows.mean()]
    return -.691 + 10*np.log10(keep.mean())


def contact_balance(y, loss):
    # Set the balance between body weight and the contact audible on a
    # phone. Keep the original time course and leave the cord snap alone.
    delta = loudness(y)-loudness(y,True)-loss
    n = len(y)+frames(.1)
    f = np.fft.rfftfreq(n,1/SR)
    tilt = smooth((f-170)/290)*smooth((2800-f)/1500)
    spectrum = np.fft.rfft(y.T,n)
    for _ in range(3):
        if abs(delta)<.08:
            break
        spectrum *= 10**(tilt*np.clip(delta*2.5,-2.,3.)/20)
        y = np.fft.irfft(spectrum,n)[:,:len(y)].T
        delta = loudness(y)-loudness(y,True)-loss
    return y


def align_pass(y, marker):
    # Keep the moving air continuous across the marker. The smooth time
    # offset vanishes at both ends and has zero slope at the maximum.
    a = np.arange(len(y))
    u = (a-marker)/SR
    # Give the centre of the pass priority over isolated grains earlier
    # in the gesture so the cord and the weight stay synchronized.
    y = y*(1+.51*np.exp(-.5*(u/.016)**2))[:,None]
    j = np.argmax(abs(y.mean(1)))
    offset = smooth(a/marker)*smooth((len(y)-1-a)/(len(y)-1-marker))
    coord = a+(j-marker)*offset
    y = np.column_stack([np.interp(coord,a,ch) for ch in y.T])
    focus = np.exp(-.5*(u/.0065)**2)
    mid = y.mean(1,keepdims=True)
    y = mid+(y-mid)*(1-focus[:,None])
    # Focus the short-time energy as well as the single largest sample.
    return y*(1+.5*focus[:,None])


def finish(y, name, target):
    loop = name in ('clocks','umbrella-falls')
    if not loop:
        # Remove infrasonic bias, with guards outside the one-shot.
        n = len(y)+frames(.2)
        f = np.fft.rfftfreq(n,1/SR)
        spec = np.fft.rfft(y.T,n)*smooth((f-16)/24)
        y = np.fft.irfft(spec,n)[:,:len(y)].T
        if name.startswith(('rule-swing','plumb-swing')):
            marker = frames(.12 if name.startswith('rule') else .18)
            y = align_pass(y,marker)
        if name.startswith('hit-'):
            y = contact_balance(y,1.85 if name.startswith('hit-rule') else 2.05)
        m = frames(.00046 if name.startswith(('hit-','hooks')) else .003)
        y[:m] *= smooth(np.linspace(0,1,m))[:,None]
        m = frames(.023)
        y[-m:] *= smooth(np.linspace(1,0,m))[:,None]
    y *= 10**((target-loudness(y))/20)
    # A soft knee only touches very short transients.
    for _ in range(3):
        if abs(y).max() < .76:
            break
        a = abs(y)
        y = np.sign(y)*(np.minimum(a,.52)+.247*np.tanh(np.maximum(a-.52,0)/.247))
        y *= 10**((target-loudness(y))/20)
    y *= min(1.,.77/abs(y).max())
    dither = rng.random(y.shape)-rng.random(y.shape)
    return np.rint(y*32768+dither).astype('<i2')


def main():
    global rng
    root = Path(sys.argv[1] if len(sys.argv)>1 else 'out')
    root.mkdir(parents=True,exist_ok=True)
    for base,sec,count,level,synth in ORDER:
        for i in range(count):
            name = base+(str(i+1) if count>1 else '')
            rng = np.random.default_rng([SEED,*name.encode('ascii')])
            y = np.zeros((frames(sec),2))
            synth(y,i)
            raw = finish(y,name,level)
            with wave.open(str(root/(name+'.wav')),'wb') as stream:
                stream.setparams((2,2,SR,len(raw),'NONE','not compressed'))
                stream.writeframes(raw.tobytes())
    (root/'music.json').write_text('{}\n',encoding='utf-8')


if __name__ == '__main__':
    main()
