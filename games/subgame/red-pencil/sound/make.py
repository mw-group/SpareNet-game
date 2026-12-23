#!/opt/homebrew/bin/python3
"""The Red Pencil. Original score and foley, synthesized entirely at 44100 Hz."""
from pathlib import Path
import json
import sys
import wave
import numpy as np

SR = 44100
TAU = 2 * np.pi
SEED = 836129
rng = np.random.default_rng(SEED)
sin, exp = np.sin, np.exp


def nsec(s):
    return round(SR * s)


def times(s):
    return np.arange(nsec(s)) / SR


def db(d):
    return 10 ** (d / 20)


def ease(x):
    u = np.clip(x, 0, 1)
    return u * u * (3 - 2 * u)


def window(t, attack, release):
    return ease(t / attack) * ease((t[-1] - t) / release)


def curve(t, *pairs):
    return np.interp(t, pairs[::2], pairs[1::2])


def wander(t, rate):
    # Interpolated, bounded random gesture.
    x = t * rate
    return np.interp(x, np.arange(int(x[-1]) + 2),
                     rng.uniform(-1, 1, int(x[-1]) + 2))


def noise(t, *bands):
    """Unit RMS noise through a sum of log-frequency resonances (Hz, octave width, gain)."""
    size = 1 << (len(t) - 1).bit_length()
    f = np.fft.rfftfreq(size, 1 / SR)
    octaves = np.log2(f + 1e-6)
    h = sum(a * exp(-.5 * ((octaves - np.log2(c)) / w) ** 2) for c, w, a in bands)
    h *= ease((18300 - f) / 4000) * ease((f - 38) / 50)
    y = np.fft.irfft(np.fft.rfft(rng.normal(size=size)) * h)[:len(t)]
    return y / np.std(y)


def stereo(s):
    return np.zeros((nsec(s), 2), dtype=np.float32)


def place(dst, when, mono, pan=0, wrap=False):
    """Constant-power placement. Perform all looping in the time domain."""
    j = nsec(when) % len(dst) if wrap else nsec(when)
    m = min(len(mono), len(dst) - j)
    gain = np.stack([np.sqrt(1 - pan), np.sqrt(1 + pan)], axis=-1)
    source = mono[:, None] * gain
    dst[j:j+m] += source[:m]
    if wrap and m < len(mono):
        dst[:len(mono)-m] += source[m:]


def room(dry, seconds, amount, wrap=False):
    # Shoji and timber. Shared geometry, different paths to the two ears.
    # Each band of the diffuse field has its own reverberation time.
    t = times(seconds)
    early = [.0087, .013, .0178, .023, .029, .036, .041, .053, .065, .081, .097]
    src = dry.mean(axis=1)
    wet = np.empty_like(dry)
    size = 1 << (2 * len(t) - 1).bit_length()
    step = size - len(t) + 1
    spectra = []
    for ear in [-1, 1]:
        ir = np.zeros(len(t))
        for k, at in enumerate(early):
            j = nsec(at + ear * (.00029 * (-1)**k + k * .000031))
            if j < len(t):
                ir[j] = (-1 if k in (1, 4, 7, 8) else 1) * (.51 - .034*k) * rng.uniform(.5, 1)
        ir = np.convolve(ir, [.08, .18, .32, .24, .12, .06])[:len(t)]
        rise = ease((t - .020) / .048)
        cloud = sum(noise(t, (hz, width, 1)) * a * exp(-6.91 * t / (seconds * frac))
                    for hz, width, a, frac in [(440, 1.21, .84, .96), (1900, .78, .89, .75),
                                                 (5400, .62, .57, .46)])
        cloud *= rise * ease((seconds - t) / .06)
        ir = .66 * ir / np.linalg.norm(ir) + .87 * cloud / np.linalg.norm(cloud)
        # Tame low room modes that would otherwise swallow a particular note.
        h = np.fft.rfft(ir.astype('f'), n=size)
        # Equalization introduces pre-ringing. Keep the causal part only,
        # with zero endpoints, before doing linear overlap-add convolution.
        shaped = np.fft.irfft(h / (1 + (abs(h)/2.7)**4)**.25)[:len(t)]
        shaped *= ease((t-.004)/.004)*ease((seconds-t)/.048)
        spectra.append(np.fft.rfft(shaped,n=size))
    for ear, h in enumerate(spectra):
        y = np.zeros(len(src) + len(t) - 1, dtype='f')
        for k in range(0, len(src), step):
            a = np.fft.irfft(np.fft.rfft(src[k:k+step], n=size) * h, n=size)
            y[k:k+size] += a[:len(y)-k]
        wet[:, ear] = y[:len(src)]
        if wrap:
            wet[:len(t)-1, ear] += y[len(src):]
    return dry + amount * wet


def pitch(name):
    return 440 * 2**((12 * (int(name[-1]) - 4) +
                      ['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'].index(name[:-1]) - 9) / 12)


def modes(t, rows, attack=.001):
    """Impact response, rows of (frequency, amplitude, e-folding time)."""
    y = np.zeros(len(t))
    for f, a, d in rows:
        y += a * sin(TAU * f * t) * exp(-t / d)
    return y * window(t, attack, min(.030, t[-1]*.25))


def string(f, held, v, silk=False):
    # A small felt upright and a finger-plucked silk string share a wooden body.
    # Each hammer excites two slightly different string lengths. The initial
    # bridge loss gives way to a longer, quieter aftersound.
    t = times(held + (.52 if silk else .88))
    f *= 2**(rng.uniform(-1, 1)/1200)
    stiff = .000055 if silk else .00010 + .00017*(f / 490)**2 + .00012*(110/f)**2
    detune = rng.uniform(.00063, .00121)
    contact = rng.uniform(.135, .208) if silk else rng.uniform(.108, .145)
    y = np.zeros(len(t))
    for k in range(1, 21):
        freq = f*k*np.sqrt((1 + stiff*k*k)/(1+stiff))
        if freq > 10000:
            break
        # Hammer / finger position suppresses certain harmonics.
        a = sin(np.pi*k*contact) / sin(np.pi*contact)
        a *= k**(-1.44 if silk else -1.18)
        a *= 1/(1+(freq/((2580 if silk else 1450)*(.62+.5*v)))**2)
        a *= .84 + .31*exp(-((freq-530)/190)**2) + .18*exp(-((freq-1190)/320)**2)
        a *= rng.uniform(.88, 1.12)
        d = (1.22 if silk else 1.9) * (250/f)**.32 / (1+.24*(k-1)**1.18)
        phase = TAU * freq * (t + (.000071 if silk else .000021)*(1-exp(-t/.039)))
        wave1 = sin(phase + rng.uniform(-.24,.24))
        if not silk and k <= 8:
            wave1 = .70*wave1 + .34*sin(phase*(1+detune) + .07)
        y += a * wave1 * (.65*exp(-t/(.55*d)) + .35*exp(-t/(1.85*d)))
    y *= ease(t/(.003 if silk else .008)) * exp(-np.maximum(0,t-held)/(.061 if silk else .113))
    # Felt, soundboard impulse, quiet key return.
    s = times(.135)
    hit = noise(s, (320, .68, 1), (1220, .53, .34), (3500, .60, .13))
    hit *= window(s, .0018, .02)
    y[:len(s)] += .102 * hit * exp(-s/.019) + .085*modes(s, [(156,1,.025),(359,.6,.021)],.002)
    if silk:
        y[:len(s)] += .083 * noise(s, (2700,.65,1)) * exp(-s/.012) * window(s,.001,.04)
    else:
        j = nsec(held)
        y[j:j+len(s)] += .031 * hit[::-1] * exp(-s/.026)
    # Bass hammers carry less weight than the treble in this room.
    return v * y * window(t, .001, .094) * (.87+.13*ease((f-115)/230))


def reed(f, held, v):
    # An intimate breath tone with a lip bend and late, shallow vibrato.
    t = times(held+.32)
    cents = (-13*exp(-t/.081) + 4*wander(t, 6)
             + 6*ease((t-.24)/.46)*sin(TAU*4.68*t + .7*wander(t,2)))
    ph = TAU*f*np.cumsum(2**(cents/1200))/SR
    body = sin(ph) + (.23 + .07*wander(t,4))*sin(2*ph+.5) + .119*sin(3*ph) + .038*sin(4*ph)
    air = noise(t,(860,.86,1),(2400,.53,.44))
    env = ease(t/.212)*ease((held+.32-t)/.45)*(1+.065*wander(t,7))
    return v*(env*body + .054*air*window(t,.076,.35))


# Bar numbers are one-based. Within a bar the first beat is zero.
# Each token is position:pitch:duration:touch. Durations are pedal/finger
# holds in quarter notes. Unequal little rolls are written into the part.
NIGHT = {
 'felt': """
 1  1.53:A4:.59:72 2.06:E5:1.29:83
 2  .46:D5:1.62:72 2.28:F#4:.49:56
 3  .09:B4:1.96:69
 5  .63:A4:.78:57 1.51:G4:.45:49 2.03:E4:1.48:58
 6  1.86:F#4:1.72:49
 8  2.44:D4:.44:43
 9  .04:A4:1.45:70 1.52:E5:.72:76 2.35:D5:1.32:68
10  1.87:F#4:.6:54 2.56:B4:1.93:65
12  .94:A4:.61:56 1.76:F#4:.57:48 2.36:E4:1.29:50
13  1.28:D4:1.54:54
15  .12:E4:.91:42 1.73:C#4:1.17:47
17  .07:B3:1.82:45 .16:D4:1.67:39
18  1.67:A3:1.44:43 1.74:C#4:1.39:47
20  .15:G3:1.98:41 .24:B3:1.73:51
21  2.2:D5:.58:58
22  .01:C#5:1.48:59 1.79:A4:1.88:55
24  1.57:E4:1.17:43
25  1.54:A4:.58:65 2.08:E5:1.37:79
26  .54:D5:1.36:70 2.27:F#4:.51:53
27  .08:B4:1.31:65 1.65:A4:1.57:54
29  .29:G4:.64:55 1.1:E4:.57:46 1.89:D4:1.9:53
31  .85:A3:.54:40 1.43:E4:1.46:52
32  .18:D4:1.48:45
 """,
 'silk': """
 1  .04:B2:2.7:63 .84:F#3:1.86:46 1.08:D4:1.55:34
 3  0:G2:2.85:64 .73:D3:2.1:41 1.51:A3:1.41:39
 5  .09:E3:2.56:52 .22:B3:2.29:37
 6  .95:D3:2.36:47 1.59:A3:1.86:33
 8  .75:A2:1.57:42
 9  0:F#2:2.85:60 .62:C#3:2.29:37 1:A3:1.88:35
11  .07:G2:2.72:61 .82:D3:1.98:37 1.54:F#3:1.39:38
12  .34:A2:2.1:47 1.35:E3:1.5:39
13  .53:B2:2.68:56 1.54:F#3:1.61:42 2.35:A3:.95:36
15  .04:A2:2.65:50 .65:E3:1.8:37
17  0:G2:2.64:55 2.13:D3:1.4:37
18  1.52:F#2:2.16:52
20  .05:E3:2.83:51 1.94:F#3:.58:34 2.57:G3:.86:34
21  1.57:B2:1.27:47
22  .05:A2:2.95:57 .89:E3:2.04:40 1.93:B3:1.23:33
24  .17:A3:1.73:36
25  .06:D3:2.9:61 .75:A3:2.11:44 1.2:F#4:1.56:34
26  .53:C#3:1.98:46 1.16:A3:1.7:35
27  .03:B2:2.91:58 .76:F#3:1.67:40 1.61:D4:1.4:39
29  .02:G2:2.73:60 .73:D3:2.4:46 1.68:B3:1.24:36
30  1.13:E3:1.52:41
31  .16:A2:2.7:52 1.97:B3:1.19:31
32  2.46:F#3:1.09:32
 """,
 'air': """
 9  .15:D4:2.57:22
11  .15:D4:1.83:19
16  2.49:A4:.62:33
17  .03:E5:1.44:33 1.52:D5:1.75:35
18  1.37:F#4:.57:30 2.01:A4:1.21:31
19  .24:B4:1.32:34
20  .15:G4:1.23:32 1.55:F#4:.69:27 2.24:E4:1.63:29
25  .32:F#3:2.59:22
26  .11:E3:1.62:19
27  .19:D4:2.11:20
29  .18:B3:2.33:19
 """}
DAY = {
 'felt': """
 1  .07:D4:1.36:49 1.49:A4:.57:74 2.04:E5:1.44:85
 2  .49:D5:1.58:75 2.24:F#4:.49:58
 3  .04:B4:1.38:72 1.62:A4:.63:61 2.34:F#4:.59:59
 4  .15:D4:2.04:63
 5  .57:B4:.46:61 1.09:D5:.79:70 1.99:F#5:1.17:75
 6  .48:E5:.69:65 1.36:C#5:.59:59 2.05:A4:1.38:59
 7  1.13:F#4:.68:53 1.93:D4:1.33:52
 8  1.81:E4:.89:49
 9  .18:F#4:1.36:52 1.49:A4:.58:69 2.05:E5:1.32:78
10  .49:D5:1.43:69 2.19:F#4:.66:57
11  .06:B4:1.48:68 1.62:A4:.58:61 2.29:G4:.58:55
12  .02:F#4:.91:58 1.13:E4:1.13:54 2.53:C#4:.43:46
13  .08:D4:2.63:63 .22:A4:2.23:46 1.04:D5:2.49:52
 """,
 'silk': """
 1  0:D3:2.89:62 .53:A3:2.33:45 1.03:F#4:1.46:42
 2  .04:F#2:2.9:50 .73:A3:2.15:39 1.49:D4:1.27:35
 3  .02:G2:2.89:62 .62:D3:2.14:47 1.15:G3:1.57:42
 4  .04:D3:2.78:52 .77:A3:1.97:40 1.59:E4:1.1:36
 5  .01:B2:2.88:61 .48:F#3:2.34:48 1.53:A3:1.36:40
 6  .05:A2:2.88:53 1.06:E3:1.67:39 1.64:A3:1.18:39
 7  .06:G2:2.75:54 .79:D3:1.86:44 1.51:B3:1.26:35
 8  .08:A2:2.78:51 .54:E3:2.23:39 1.16:C#4:1.62:40
 9  .07:F#2:2.78:59 .62:A3:2.21:42 1.2:D4:1.62:36
10  .04:B2:2.83:57 .56:F#3:2.16:44 1.47:A3:1.4:37
11  .01:E3:2.78:53 .7:B3:2.1:39 1.28:D4:1.48:39
12  .02:A2:2.85:53 .63:E3:2.14:44 1.68:G3:1.06:36
13  0:D3:3.45:62 .56:A3:2.61:45 1.62:F#4:1.84:34
14  1.94:A3:1.53:32 2.5:D4:1.35:28
 """,
 'air': """
 1  .18:F#3:2.72:24
 2  .13:A3:2.08:21
 3  .15:D4:2.21:23
 5  .18:D4:2.65:24
 6  .06:E4:2.13:21
 7  .18:G4:1.35:28 1.62:F#4:.71:24 2.37:E4:1.54:21
 9  .22:A3:2.53:24
10  .12:D4:2.55:22
11  .21:G3:2.49:24
12  .15:A3:2.34:22
13  .17:F#3:3.18:23
 """}


def music(bars, score, bpm):
    beat = 60/bpm
    total = beat*3*bars
    track = stereo(total)
    for part, lines in score.items():
        for row in lines.strip().splitlines():
            bar, *notes = row.split()
            for token in notes:
                pos, name, length, vel = token.split(':')
                start = (3*(int(bar)-1)+float(pos))*beat + rng.uniform(-.013,.013)
                f, hold = pitch(name), float(length)*beat
                v = int(vel)*.01*rng.uniform(.96,1.04)
                if part == 'air':
                    x, pan = reed(f,hold,v), .18
                else:
                    x = string(f,hold,v,part=='silk')
                    pan = -.24 if part=='silk' else .09+.094*np.log2(f/330)
                place(track, start, x, pan+rng.uniform(-.044,.044), True)
    return room(track, 2.05, .21, True)


# Foley. All the granular events below drive freshly generated resonances.
def wood(f, duration, hardness=.6):
    t = times(duration)
    body = modes(t, [(f,1,.023), (1.67*f,.61,.016), (2.72*f,.4*hardness,.011),
                     (4.39*f,.28*hardness,.007), (.53*f,.43,.012)], .0012)
    skin = noise(t,(580,.66,1),(1820,.69,hardness),(3400,.49,.25*hardness))
    return body + skin * (.31+.31*hardness)*exp(-t/.007)*window(t,.00065,.02)


def tap():
    a = stereo(.102)
    hit = wood(486,.101,.41)
    place(a,0,hit)
    place(a,.0058,.093*hit,-.62)
    place(a,.0091,.074*hit,.54)
    return a


def grit(t, count, hz):
    # Tiny fibre breaks. The amplitude distribution gives occasional
    # accents rather than homogeneous white noise.
    impulses = np.zeros(len(t))
    at = rng.integers(0,len(t),count)
    np.add.at(impulses,at,rng.laplace(size=count))
    p = times(.004)
    grain = modes(p,[(hz,1,.00062),(hz*1.63,.65,.00042),(hz*.58,.37,.00088)],.00013)
    y = np.convolve(impulses,grain)[:len(t)]
    return y/np.std(y)


def paper(i):
    length = [.246,.268,.232,.254][i]
    t = times(length)
    u = t/length
    a = stereo(length)
    r = [1,.92,1.07,.965][i]
    at = [.56,.66,.61,.53][i]
    # Soft leading edge, brief fold, then the back of the sheet settles.
    front = curve(u,0,.13,.082,.52,.22,1,at-.09,.18,at,.04,.92,0)
    back = curve(u,0,0,at-.16,.02,at,.63,at+.1,.76,.95,.04,1,0)
    flutter = (1+.29*wander(t,69)+.13*wander(t,213))
    matte = noise(t,(760*r,.47,.81),(1750*r,.64,1),(3280*r,.48,.30))
    edge = noise(t,(1350*r,.54,.46),(2410*r,.43,1),(4420*r,.31,.29))
    y = matte*(front+.44*back) + edge*(.24*front+.62*back)
    y += grit(t,275,2370*r)*(.115*front+.17*back)
    y += .48*noise(t,(410*r,.28,1))*back
    place(a,0,y*flutter*window(t,.002,.024),(.19-.38*u)*(-1)**i)
    return a


def pencil(t, speed, pressure, f):
    # Velocity changes the balance of paper hiss and cedar resonances.
    grain = grit(t, int(t[-1]*5200), 1960)
    dull = noise(t,(620,.42,.54),(1270,.35,1),(2420,.42,.45))
    fine = noise(t,(2320,.4,.74),(3730,.35,1),(5830,.28,.26))
    body = noise(t,(f,.091,1),(2.33*f,.12,.65),(3.66*f,.099,.34))
    drag = .81+.21*wander(t,49)+.14*wander(t,148)+.12*wander(t,430)
    return (body*.81 + dull*(1.15-.58*speed) + fine*(.12+.48*speed) +
            grain*(.32+.22*speed)) * drag * pressure


def note(i):
    a = stereo(.605)
    t = times(.309)
    for k, at in enumerate([0,.085+.014*i,.173+.017*i]):
        s = times([.078,.069,.106][k])
        place(a,at,.25*pencil(s,.62,window(s,.005,.027),905), -.12+.097*k)
    # The notebook borrows the first leap, plucked at the octave node.
    for k, name in enumerate(['A4','E5']):
        at = [.039, .192+.023*i][k]
        f = pitch(name)
        y = string(f,.085+.043*k,.63+.16*k,True)
        y *= exp(-np.arange(len(y))/(SR*(.143+.082*k)))
        place(a,at,y,[-.09,.12][k])
    # A glint from the second string makes this legible against the piano.
    s = times(.211)
    place(a,at+.004,modes(s,[(1319,.127,.072),(1982,.082,.046),
                            (2690,.046,.032)],.003),.19)
    return room(a,.47,.09)


def door(i):
    length, stop = [(.517,.405),(.544,.429)][i]
    a = stereo(length)
    t = times(stop)
    u = t/stop
    f = [317,288][i]
    sign = [1,-1][i]
    speed = np.maximum(0,sin(np.pi*u))**.58 * (1+.081*wander(t,24))
    pos = np.cumsum(speed)
    pos /= pos[-1]
    # A ribbed runner catching on the sill, travelling across the image.
    track = noise(t,(233,.46,1),(520,.34,.62),(960,.21,.26))
    rub = noise(t,(470,.21,1),(849,.23,.62),(1780,.42,.44))
    ph = TAU * np.cumsum(84+136*speed+12*wander(t,27))/SR
    ripple = .31*sin(ph) + .127*sin(2*ph+.52) + .053*sin(4*ph)
    # The loose paper membrane flutters just after each change in speed.
    sheet = noise(t,(698,.25,1),(1490,.31,.72),(2645,.26,.39))
    flutter = ease(speed)*(.58+.42*wander(t,29))
    y = (.46*track+.39*rub*speed+.77*ripple+.089*grit(t,235,1120)
         +.24*sheet*flutter)
    y *= (.84+.27*wander(t,49))*(.16+.84*speed)*window(t,.015,.019)
    place(a,0,y,sign*(pos-.5)*.68)
    place(a,0,.52*wood(1.42*f,.071),-.3*sign)
    for p in [.06,.23,.48,.66,.92]:
        j = np.searchsorted(pos,p)
        place(a,t[j],.27*wood(f*rng.uniform(1.25,1.65),.044,.32),sign*(p-.5)*.61)
    place(a,stop-.006,1.42*wood(f,.105,.72),.28*sign)
    place(a,stop+.017,.65*wood(f*1.93,.077,.45),.22*sign)
    return room(a,.41,.13)


def strike():
    a = stereo(.719)
    t = times(.616)
    u = t/t[-1]
    speed = curve(u,0,0,.076,.16,.21,.62,.49,.86,.8,1,.94,.81,1,.2)
    pressure = curve(u,0,.24,.04,.39,.11,.87,.26,1,.68,.94,.91,1.11,.976,.8,1,0)
    # Imperfect desk, two small catches in the laid paper and a final lift.
    pressure *= 1 + .071*wander(t,21)
    for at in [.177,.423]:
        pressure *= 1+.28*exp(-((t-at)/.006)**2)-.19*exp(-((t-at-.009)/.004)**2)
    vib = TAU*np.cumsum(194+173*speed+37*wander(t,62))/SR
    burr = (.17*sin(vib)+.12*sin(3*vib+.53))*(.6+.42*wander(t,107))
    # A flexing tip bows the shaft. Two close, narrow ridges in the
    # friction spectrum follow the hand, broken up by the paper tooth.
    bend = 962+424*speed-87*pressure+91*wander(t,38)
    phase = TAU*np.cumsum(bend)/SR
    tooth = (.46*sin(phase+2.8*wander(t,460)) +
             .28*sin(1.92*phase+2.1*wander(t,380)))
    tooth *= (.78+.43*wander(t,111)+.32*wander(t,36))
    y = pencil(t,speed,pressure,781)+(burr+tooth)*pressure
    place(a,0,y*window(t,.003,.017),-.27+.54*u**1.28)
    place(a,0,1.67*wood(588,.093,.88),-.24)
    place(a,.593,1.43*wood(732,.073,.94),.24)
    place(a,.592,modes(times(.126),[(881,.84,.047),(1318,.55,.038),(2054,.25,.02)],.002),.22)
    return room(a,.37,.082)


def wrong():
    a = stereo(.712)
    # A sheepish pair of stopped strings. The second settles a little flat.
    for k,(at,name) in enumerate([(0,'B3'),(.243,'F#3')]):
        f = pitch(name)
        t = times([.273,.455][k])
        bend = (.0016 if k==0 else .0028)*(1-exp(-t/.071))
        ph = TAU*f*(t+bend)
        y = .73*sin(ph)+.82*sin(2.003*ph+.42)+.47*sin(2.998*ph)+.23*sin(4.016*ph)
        y += .21*sin(5.023*ph+.27)*exp(-t/.053)
        y *= exp(-t/(.081+.049*k))*window(t,.007,.132)
        place(a,at,y*(1-.11*k),.085*(-1)**k)
        place(a,at,.33*wood(f*2.77,.079,.5),0)
    for at,f in [(.387,1490),(.562,1143)]:
        place(a,at,.21*wood(f,.065,.93),-.14)
    return room(a,.56,.13)


def solved():
    # Split vibrational modes of a cast bronze bell. Slow beating belongs
    # to the bell itself and survives downmixing. D3 hum, D4 prime, A4 quint.
    a = stereo(2.247)
    t = times(2.247)
    f = pitch('D4')
    for ratio,amp,life,split in [
        (.498,.49,1.24,.64),(1,1,1.17,1.13),(1.501,.53,1.02,1.81),
        (2.008,.64,.91,1.47),(2.546,.246,.53,2.63),(3.018,.33,.67,2.14),
        (3.961,.236,.47,3.57),(4.872,.19,.44,3.25),(6.241,.178,.32,5.13),
        (7.12,.14,.28,4.7),(8.63,.155,.21,6.33),(11.21,.098,.17,8.3),
        (13.51,.077,.108,9.4),(16.72,.044,.083,11)]:
        env = amp*exp(-t/life)*ease(t/(.0018+.016/ratio))
        phase = rng.uniform(-np.pi,np.pi)
        for side,weight in [(-1,.72),(1,.36)]:
            w = TAU*(f*ratio + side*split/2)
            place(a,0,env*weight*sin(w*t+phase+side*.36),side*rng.uniform(.03,.26))
    place(a,0,.63*wood(385,.113,.83),-.08)
    # Return off the hillside.
    echo = a.mean(axis=1)
    for at,pan,g in [(.132,.52,.14),(.207,-.56,.103),(.337,.19,.078)]:
        place(a,at,g*echo,pan)
    return room(a,1.95,.226)


def k_power(x):
    # Magnitude squared of the BS.1770 shelf and high pass at 44.1 kHz.
    # Transform in short overlapping slabs with a guard for filter memory.
    size, pad = 65536, 4096
    z = exp(-1j*TAU*np.fft.rfftfreq(size))
    h = ((1.53084123-2.65097999*z+1.16907908*z*z)/(1-1.66365511*z+.71259543*z*z)
         *(1-2*z+z*z)/(1-1.98916967*z+.98919904*z*z))
    p = np.empty(len(x),dtype='f')
    for j in range(0,len(x),size-pad):
        s = x[max(0,j-pad):j+size-pad]
        y = np.fft.irfft(np.fft.rfft(s.T,n=size)*h)
        v = (y*y).sum(axis=0)
        p[j:j+size-pad] = v[min(j,pad):min(j,pad)+min(size-pad,len(x)-j)]
    return p


def loud(x, music_track):
    p = k_power(x)
    if music_track:
        s = np.r_[0.,np.cumsum(p,dtype='d')[4409::4410]]
        blocks = (s[4:]-s[:-4])/17640
        level = blocks[blocks>1.18e-7].mean()
        level = blocks[blocks>level*.1].mean()
    else:
        # Match brief effects on their strongest 100 ms, even for the short tap.
        s = np.r_[0.,np.cumsum(p,dtype='d')]
        level = (s[4410:]-s[:-4410]).max()/4410
    return 10*np.log10(level)-.691


def master(x, target, loop):
    if not loop:
        x *= window(np.arange(len(x))/SR,.00047,min(.43,len(x)/SR*.135))[:,None]
    x *= db(target-loud(x,loop))
    # Linked, gradual gain riding, including across the loop joint.
    for _ in range(2):
        if abs(x).max() < .76:
            break
        hop = 441
        pad = (-len(x))%hop
        peaks = np.pad(abs(x).max(axis=1),(0,pad)).reshape(-1,hop).max(axis=1)
        cuts = np.maximum(0,np.log(peaks/.715+1e-8))
        g = np.pad(cuts,25,mode='wrap' if loop else 'edge')
        g = np.maximum.reduce([g[25-k:25-k+len(cuts)]*exp(-max(0,abs(k)-1)/6)
                               for k in range(-24,25)])
        nodes = np.arange(-1,len(cuts)+1)*hop+hop/2
        x *= exp(-np.interp(np.arange(len(x)),nodes,
                 np.pad(g,1,mode='wrap' if loop else 'edge')))[:,None]
        x *= db(target-loud(x,loop))
    return x * min(1,.766/abs(x).max())


def write(folder,name,x,target,loop=False):
    x = master(x,target,loop)
    # Triangular dither, with exact zero at one-shot endpoints.
    pcm = np.rint(x*32768 + rng.random(x.shape,dtype='f') - rng.random(x.shape,dtype='f')).astype('<i2')
    if not loop:
        pcm[[0,-1]] = 0
    with wave.open(str(folder/(name+'.wav')), 'wb') as wav:
        wav.setparams((2,2,SR,0,'NONE','NONE'))
        wav.writeframes(pcm.tobytes())


def main(folder):
    folder.mkdir(parents=True,exist_ok=True)
    meta = {}
    for name,bars,score,bpm in [('inn',32,NIGHT,64),('dawn',14,DAY,63)]:
        x = music(bars,score,bpm)
        write(folder,name,x,-18,True)
        meta[name] = dict(bpm=bpm,beats_per_bar=3,bars=bars,seconds=len(x)/SR)
    (folder/'music.json').write_text(json.dumps(meta,indent=2)+'\n')
    write(folder,'tap',tap(),-24.2)
    for i in range(4):
        write(folder,'page'+str(i+1),paper(i),-22.5)
    for i in range(2):
        write(folder,'note'+str(i+1),note(i),-18.7)
        write(folder,'door'+str(i+1),door(i),-19.3)
    write(folder,'strike',strike(),-14.9)
    write(folder,'wrong',wrong(),-17.3)
    write(folder,'solved',solved(),-13.9)


if __name__ == '__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
