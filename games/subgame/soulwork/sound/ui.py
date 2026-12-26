#!/opt/homebrew/bin/python3
"""Lighter Than the Dead | Foley for the weighing house. Python and NumPy only."""
from pathlib import Path
import sys
import wave
import numpy as np

SR = 44100
SEED = 172951
PI = np.pi


def k_power(n):
    """Squared response of the BS.1770 shelf and RLB high pass at this rate."""
    z = np.exp(-2j * PI * np.fft.rfftfreq(n))
    h = 1
    for freq, q, shelf in ((1681.97445095553, .7071752369554196, True),
                           (38.13547087602444, .5003270373238773, False)):
        k = np.tan(PI * freq / SR)
        d = 1 + k/q + k*k
        if shelf:
            v = 10 ** (3.999843853973347 / 20)
            b = v ** .4996667741545416
            num = (v + b*k/q + k*k + 2*(k*k-v)*z + (v-b*k/q+k*k)*z*z) / d
        else:
            num = (1-z)**2
        h *= num / (1 + (2*(k*k-1)*z + (1-k/q+k*k)*z*z)/d)
    return abs(h)**2


def level(audio):
    # A short cue is one complete exposure. Repeating it fills the meter window.
    n = len(audio)
    energy = np.sum(abs(np.fft.rfft(audio, axis=0))**2, axis=1)
    return -.691 + 10*np.log10(2*np.dot(energy, k_power(n))/n**2)


def normal(x):
    return x / np.sqrt(np.mean(x*x) + 1e-24)


def contour(t, points):
    """Raised cosine interpolation between (millisecond, pressure) pairs."""
    x, y = np.array(points, dtype=float).T
    p = np.interp(t, x, np.arange(len(x)))
    i = np.minimum(p.astype(int), len(x)-2)
    return y[i] + .5*(y[i+1]-y[i])*(1-np.cos(PI*(p-i)))


# Log-frequency lobes of a small patch of material. Centre, width in octaves,
# relative amplitude. Wider low lobes represent larger areas moving as a unit.
GRAINS = {
    'felt': [(535,.52,.58), (978,.41,1), (1540,.34,.55), (2260,.31,.21)],
    'board': [(365,.50,.61), (753,.42,1), (1280,.30,.72), (2010,.39,.43), (3400,.30,.18)],
    'leaf': [(641,.45,.35), (1100,.36,.85), (1670,.28,1), (2510,.29,.65), (3970,.33,.35)],
    'edge': [(963,.31,.27), (1530,.29,.59), (2320,.28,1), (3380,.27,.74), (4610,.25,.36)],
    'wood': [(201,.43,.61), (420,.40,1), (650,.33,.72), (1030,.35,.32), (1670,.32,.15)],
    'tack': [(460,.42,.52), (865,.36,1), (1390,.30,.8), (2310,.37,.53), (3620,.32,.28)],
}


class Desk:
    """All time arguments within a gesture are in milliseconds."""
    def __init__(self, ms, index):
        self.rng = np.random.default_rng([SEED, index])
        self.t = np.arange(round(ms*SR/1000))*(1000/SR)
        self.mix = np.zeros((len(self.t), 2))
        self.ms = ms

    def place(self, sl, x, pan):
        # Equal power near the centre. No short delays or reflected paths.
        self.mix[sl, 0] += x*np.sqrt(1-pan)
        self.mix[sl, 1] += x*np.sqrt(1+pan)

    def patch(self, material, f, scale):
        r = self.rng
        octaves = np.log2(np.maximum(f, 1) / scale)
        response = np.zeros_like(f)
        for center, width, gain in GRAINS[material]:
            shift = np.log2(center) + r.normal(0, .025 if material == 'felt' else .055)
            response += gain*np.exp(-.5*((octaves-shift)/width)**2)
        # Shallow irregular ridges scatter the fibres' broad-band excitation.
        grid = np.arange(0, 23000, 134)
        response *= np.exp(np.interp(f, grid, r.normal(0,.10 if material == 'felt' else .24,len(grid))))
        limit = 3230 if material == 'felt' else 5440
        return response / np.sqrt(1+(f/limit)**18)

    def rub(self, material, gain, path, rate=4, grain=.6, scale=1., pan=0.):
        """Friction under varying pressure. Rate is mean asperities per ms.
        A sparse train contacts the paper in clumps as the sheet sticks and
        yields. A second dense train is the softer continuous drag underneath.
        """
        r = self.rng
        sl = slice(*np.searchsorted(self.t, [path[0][0], path[-1][0]]))
        t = self.t[sl]
        n = len(t)
        p = contour(t, path)
        if isinstance(pan, tuple):
            pan = np.linspace(*pan, n)
        pad = 400
        m = n + pad*2
        f = np.fft.rfftfreq(m, 1/SR)
        raw = np.zeros(m)
        count = max(8, int(m*1000/SR*rate))
        pos = r.integers(m, size=count)
        np.add.at(raw, pos, r.choice([-1,1], count)*r.lognormal(0,.56,count))
        # Two scales of pressure irregularity, from skin ridges and buckling.
        for period, amount in ((2.3,.45), (8.2,.64)):
            grid = np.arange(0, m+SR*period/1000, SR*period/1000)
            amp = np.interp(np.arange(m), grid, r.normal(size=len(grid)))
            raw *= np.exp(np.clip(amount*grain*amp, -1.2, .94))
        raw = normal(raw)*grain + r.normal(size=m)*(1-grain)
        filtered = np.fft.irfft(np.fft.rfft(raw)*self.patch(material,f,scale), m)[pad:pad+n]
        # Soft yielding of the surface bounds the loudest isolated grains.
        texture = normal(np.tanh(.32*normal(filtered)))
        if material == 'felt':
            # Skin absorbs the high harmonics created at the point of contact.
            padded = np.pad(texture, pad)
            texture = np.fft.irfft(np.fft.rfft(padded)/(1+(f/3070)**12), m)[pad:pad+n]
        self.place(sl, gain*p*texture, pan)

    def fold(self, at, strength, width, kind='leaf', scale=1., pan=0.):
        """Local collapse and recovery of a bend, including adjacent fibres."""
        self.rub(kind, strength, [(at,0), (at+.16*width,1), (at+.44*width,.49),
                                   (at+width,0)], 2.1, .73, scale, pan)

    def crease(self, at, force, size, pan, adhesive=False):
        # A stressed spot goes first. Its neighbours give way over a few ms.
        # Short, lossy bends in the same patch share the same modes. Each
        # smaller patch has less mass, so the last fibres sound a little finer.
        r = self.rng
        resonances = np.array([610,965,1370,1860,2350,3150,4090])*r.uniform(.88,1.11,7)/size
        gains = np.array([.33,.65,.78,1,.89,.53,.33])
        offsets = np.cumsum(r.uniform(.28,1.28,8)*np.linspace(.4,2.1,8))
        offsets -= offsets[0]
        # Friction builds just before the sheet moves. Let the background
        # scrape momentarily ease off as the stress is released.
        region = slice(*np.searchsorted(self.t, [at-5,at+10]))
        ease = contour(self.t[region]-at,[(-5,1),(-.35,.52),(1,.83),(4,.67),(10,1)])
        self.mix[region] *= ease[:,None]
        for j, offset in enumerate(offsets):
            sl = slice(*np.searchsorted(self.t,[at+offset,at+offset+8]))
            t = self.t[sl]-at-offset
            k = t[:,None]
            bend = .16 if adhesive else -.04
            excursion = k*(1+bend*(1-np.exp(-k/.75)))
            phase = .002*PI*resonances*(1+.018*j)*excursion
            decay = np.exp(-k*(.48+resonances*.00017))
            pulse = (np.sin(phase)*decay) @ (gains*r.choice([-1.,1.],7))
            pulse *= contour(t, [(0,0),(.52,1),(4,1),(8,0)])
            self.place(sl, pulse*force*r.uniform(.76,1.18)*np.exp(-j*.22), pan)

    def modes(self, at, gain, modes, attack, end, pan=0.):
        # Short inharmonic resonances. Each contact excites a different patch.
        sl = slice(*np.searchsorted(self.t, [at, at+end]))
        t = self.t[sl]-at
        x = np.zeros(len(t))
        for hz, strength, decay in modes:
            phase = self.rng.uniform(-.65,.65)
            x += strength*np.sin(.002*PI*hz*t+phase)*np.exp(-t/decay)
        x *= contour(t, [(0,0), (attack,1), (.71*end,1), (end,0)])
        self.place(sl, gain*x, pan)

    def finish(self, target):
        env = contour(self.t, [(0,0), (1.35,1), (self.ms-10,1), (self.ms-.1,0)])
        x = self.mix*env[:,None]
        x *= 10**((target-level(x))/20)
        if np.max(abs(x)) > .83:
            raise ValueError('Insufficient headroom')
        # Triangular dither, gated only at the two digital boundaries.
        x = x*32768 + (self.rng.random(x.shape)-self.rng.random(x.shape))*env[:,None]
        return np.rint(x).astype('<i2')


def opening():
    d = Desk(350, 1)
    # The thick backing first resists the hand, then more of the leaf lifts.
    d.rub('board', .78, [(0,0),(10,.65),(40,.41),(94,.68),(175,.86),(279,0)], 4,.62,1.,-.18)
    d.rub('leaf', .92, [(1,0),(18,.22),(74,.29),(142,.55),(212,1.12),(278,.66),(350,0)],
          5,.61,.96,(-.22,.19))
    d.rub('edge', .46, [(71,0),(159,.52),(239,1),(283,.68),(336,0)], 3,.73,.97,.27)
    for at, amp, width in [(3,.27,28),(67,.43,36),(121,.39,23),(179,.69,32),
                           (199,.42,19),(231,.71,26),(259,.43,26),(298,.18,22)]:
        d.fold(at,amp,width,'leaf',.81+at*.001,at*.0014-.18)
    for at, a, size in [(29,.78,1.45),(81,1.12,1.32),(117,1.46,1.22),
                        (156,1.62,1.38),(171,1.4,1.17),(204,1.92,1.14),
                        (226,1.58,1.1),(252,1.66,1.17),(281,.91,.96)]:
        d.crease(at,a,size,at*.0015-.18)
    return d


def closing():
    d = Desk(220, 2)
    d.rub('board', 1.04, [(0,0),(7,.73),(18,1),(52,.61),(111,.19),(170,0)], 6,.48,.95,.10)
    d.rub('felt', .62, [(1,0),(14,.88),(48,.98),(96,.43),(159,.19),(220,0)], 11,.32,.87,-.16)
    d.rub('leaf', .43, [(0,0),(6,1),(27,.5),(68,.27),(128,0)], 3,.59,1.,.21)
    d.fold(8,.76,24,'board',.9,-.16)
    d.fold(22,.54,28,'leaf',.8,-.23)
    d.fold(47,.24,28,'board',1.,.14)
    return d


def page(i):
    mid, down, scale, duration = [(119,213,1.,300),(139,224,.95,314),(113,201,1.045,290)][i]
    d = Desk(duration, 10+i)
    d.rub('felt', .63, [(0,0),(11,1),(32,.59),(69,0)], 6,.49,1.09,.19)
    d.fold(9,.44,32,'edge',.93,.17)
    d.rub('leaf', .76, [(16,0),(52,.5),(mid,.95),(mid+29,.63),(down,.16),(down+51,0)],
          4,.65,scale,(.24,-.21))
    d.rub('edge', .47, [(27,0),(mid-22,1),(mid+18,.55),(down,0)], 4,.57,scale,(-.06,-.29))
    for offset, a in [(-46,.4),(-19,.65),(5,.64),(32,.48)]:
        d.fold(mid+offset+d.rng.uniform(-7,7),a,d.rng.uniform(16,30),'leaf',scale,.16-offset*.004)
    d.rub('board', .59, [(down-8,0),(down+4,1),(down+17,.69),(duration,0)], 5,.53,1.11,-.17)
    d.fold(down+2,.53,25,'leaf',scale,-.02)
    for at, a, size in [(17,.74,1.14),(mid-45,1.,.95),(mid-19,1.28,1.05),
                        (mid+8,1.44,1.16),(mid+42,.82,1.08),(down+6,.9,1.35)]:
        d.crease(at+d.rng.uniform(-5,5),a,size,.18-at*.00165)
    # A yielding sheet rounds off isolated peaks where two folds overlap.
    # Use the same smooth gain for both ears so the position stays steady.
    peak = np.max(np.abs(d.mix), axis=1)
    d.mix /= (1+(peak[:,None]/3.35)**4)**.25
    return d


def move(i):
    ms, top, shade = [(100,27,.96),(96,31,1.024),(104,28,.949),(99,25,1.04)][i]
    d = Desk(ms, 20+i)
    d.rub('felt', .87, [(0,0),(14,.58),(top,1),(58,.52),(ms,0)], 8,.36,shade,-.07)
    d.rub('felt', .55, [(2,0),(top-4,.8),(top+12,1),(ms-6,0)], 5,.43,shade*1.12,.15)
    return d


def seal():
    d = Desk(400, 30)
    # Slab bears down on a small wooden desk through a stack of receipts.
    d.modes(0,.51, [(153,.72,36),(237,.64,27),(345,1,23),(412,.88,31),
                     (533,.91,16),(672,.51,19),(932,.32,13)], 4,148)
    d.rub('wood', .94, [(0,0),(6,1),(22,.75),(51,.45),(103,.10),(172,0)], 9,.36,1.,-.05)
    d.rub('board', .49, [(0,0),(4,1),(20,.56),(43,.31),(105,0)], 5,.52,1.,.16)
    d.fold(3,.45,22,'leaf',.85,-.14)
    d.rub('felt', .13, [(28,0),(49,1),(114,.45),(171,0)], 5,.58,1.1,.14)
    # The ink bridge stretches, parts in small patches, and takes the top
    # sheet up a fraction with it. No second strike.
    d.rub('felt', .13, [(182,0),(211,.65),(225,1),(249,.46),(297,0)], 4,.54,1.,.12)
    for at, a, w, s in [(205,.10,13,.79),(214,.19,12,.92),(219,.35,14,1.1),
                         (227,.25,10,1.26),(231,.19,9,1.39),(243,.12,12,1.48)]:
        d.fold(at,a,w,'tack',s,-.09)
    d.rub('leaf', .09, [(221,0),(242,1),(278,.54),(333,.16),(400,0)], 4,.64,.84,.21)
    d.crease(211,.22,1.68,-.10,True)
    d.crease(220,.48,1.36,.04,True)
    d.crease(226,.31,1.08,.09,True)
    d.crease(238,.19,.98,.16,True)
    return d


def coin():
    d = Desk(350, 31)
    d.modes(0,1.18, [(1260,.53,9),(2197,.85,12),(3020,.53,10),(3475,.68,13),
                     (4842,.55,7),(5913,.24,6)], 1.6,90,.045)
    d.modes(1,.73, [(309,.54,32),(534,.85,24),(787,.71,21),(1109,.65,17),
                     (1523,.37,12)], 2.6,150,-.07)
    d.rub('edge', .81, [(0,0),(2,1),(9,.79),(26,.34),(58,0)], 8,.34,1.07,.18)
    d.rub('board', .49, [(0,0),(5,1),(26,.71),(53,.31),(114,0)], 5,.56,1.08,-.13)
    d.rub('wood', .37, [(2,0),(14,1),(40,.68),(102,.19),(189,0)], 5,.43,1.16,.1)
    d.rub('felt', .065, [(29,0),(71,1),(136,.48),(218,.19),(350,0)], 5,.59,.98,-.2)
    return d


def slip(i):
    stop = [191,203][i]
    d = Desk(stop+56,40+i)
    d.rub('edge', .69, [(0,0),(14,.51),(59,.91),(97,.74),(stop-65,1),(stop-11,.49),(stop+8,0)],
          7,.55,.85+.032*i,(-.15,.14))
    d.rub('leaf', .55, [(1,0),(18,.64),(73,1),(stop-20,.63),(stop+9,0)], 5,.59,1.04,.18)
    d.fold(stop,.45,26,'leaf',1.07,-.05)
    d.rub('felt', .29, [(stop-6,0),(stop+6,1),(stop+56,0)],6,.41,1.17,.07)
    # The strip slides faster once it clears the weight of the stack.
    for at in [28,59,81,100,116,147,171]:
        d.crease(at+d.rng.uniform(-4,4), d.rng.uniform(.64,.91),.92,.06)
    d.mix *= contour(d.t, [(0,1),(stop-26,1),(stop-3,.32),(stop+4,1),(stop+56,1)])[:,None]
    d.crease(stop+4,.69,1.21,.04)
    return d


def cues():
    yield 'ui-open', opening(), -27
    yield 'ui-close', closing(), -27
    for i in range(3):
        yield f'ui-page{i+1}', page(i), -28
    for i in range(4):
        yield f'ui-move{i+1}', move(i), -34
    yield 'ui-seal', seal(), -22
    yield 'ui-coin', coin(), -24
    for i in range(2):
        yield f'ui-slip{i+1}', slip(i), -29


def render(folder):
    folder.mkdir(exist_ok=True, parents=True)
    for name, gesture, target in cues():
        data = gesture.finish(target)
        with wave.open(str(folder / (name + '.wav')), 'wb') as wav:
            wav.setparams((2, 2, SR, 0, 'NONE', 'not compressed'))
            wav.writeframes(data.tobytes())
        print(name, len(data), 'frames')
    # No score is commissioned for this interface.
    (folder/'music.json').write_text('{}\n', encoding='utf-8')


if __name__ == '__main__':
    render(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
