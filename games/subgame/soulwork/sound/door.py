"""Lighter Than the Dead / Pillar. Render the market heard through the shut gate."""
import json
from pathlib import Path
import sys
import wave

import numpy as np

RATE = 44100
# Work at a quarter rate inside the closed gate. Even the raw modes fit here.
SR = RATE // 4
SECONDS = 24
N = SR * SECONDS
SEED = 4817206
F = np.fft.rfftfreq(N, 1 / SR)
TAU = 2 * np.pi


def gain(db):
    return 10.0 ** (db / 20)


def rms(x):
    return np.sqrt(np.mean(x * x))


def place(bus, time, x):
    """All sound, including the local reflections, lives on the same circle."""
    i = round(time * SR) % N
    k = min(len(x), N - i)
    bus[i:i+k] += x[:k]
    bus[:len(x)-k] += x[k:]


def drift(rng, size, knots):
    # Interpolate between random values with zero slope at each join.
    x = rng.normal(size=knots)
    p = np.arange(size) * (knots / size)
    j = p.astype(int)
    u = (1 - np.cos(np.pi * (p - j))) / 2
    return (1 - u) * x[j] + u * x[(j + 1) % knots]


def band(f, center, width):
    return np.exp(-0.5 * ((f - center) / width) ** 2)


# Centre, spread, upper band, swell in dB, and (crest, duration) per visit.
# Only one group approaches the gate at a time.
GROUPS = [
    (392, 92, 760, 4.1, [(21.84, 4.54), (9.29, 1.78), (12.75, 1.86)]),
    (527, 86, 1020, 4.35, [(1.49, 2.74), (15.26, 3.15), (7.11, 2.58)]),
    (310, 68, 627, 3.9, [(5.01, 1.62), (18.78, 1.54), (3.48, 1.22)]),
]


def swell(t, visits):
    y = np.zeros_like(t)
    for peak, length in visits:
        phase = ((t-peak+SECONDS/2) % SECONDS-SECONDS/2) / length
        y += np.cos(np.pi * np.clip(phase, -.5, .5))**1.6
    return y


def crowd(rng):
    """A time-varying power spectrum for a mass of people. No vocal sources."""
    # Four overlapping independent fields of Gaussian noise at every instant.
    hop = 441
    frames = N // hop
    size = 4 * hop
    hz = np.fft.rfftfreq(size, 1 / SR)
    f = hz[hz < 2400][None, :]
    power = np.zeros((frames, f.size))

    def wander(n):
        return drift(rng, frames, n)[:, None]

    # Crowded low middle, smaller bright patches passing through it. The broad
    # skirts blend together while the narrow cores keep the noise grainy.
    for count, lo, hi, spread, level in (
        (15, 155, 322, 14, 1.14), (20, 305, 590, 18, 1.0),
        (17, 545, 905, 26, .72), (13, 830, 1470, 42, .55)
    ):
        for _ in range(count):
            c = rng.uniform(lo, hi) * (1 + .086 * wander(24) + .029 * wander(95))
            w = spread * np.exp(.22 * wander(39))
            a = level * np.exp(np.clip(1.09 * wander(32) + .55 * wander(102), -3, 2.18))
            power += a * (band(f, c, w * .44) + .105 * band(f, c, w * 2.1))
    power += .16 * band(f, 465, 420)
    # A diffuse background. Small groups rise separately from it, with
    # different spectral weights and no moving harmonic series.
    power /= np.mean(power, axis=1, keepdims=True)
    for center, width, upper, _, visits in GROUPS:
        shape = band(f, center + 32*wander(24), width)
        shape += .57*band(f, upper + 61*wander(38), 142)
        patch = shape * np.exp(.37*wander(59))
        strength = swell(np.arange(frames)*hop/SR, visits)
        power *= 1 + 4 * strength[:, None] * patch
    z = rng.normal(size=power.shape) + 1j * rng.normal(size=power.shape)
    blocks = np.fft.irfft(z * np.sqrt(power), n=size) * np.hanning(size)
    bus = np.zeros(N)
    for i, x in enumerate(blocks):
        place(bus, i * hop / SR, x)
    return bus / rms(bus)


def gate():
    # Smooth transmission loss, panel resonances, then a steep top rolloff.
    db = np.interp(F, [0, 65, 125, 220, 360, 480, 680, 900, 1170, 1390,
                       1510, 1610, 1780, 2060, 2500],
                      [-100, -34, -12, -4, -.6, 0, -1, -2, -3.4, -6,
                       -10, -20, -39, -65, -110])
    return gain(db + 1.3 * band(F, 398, 47) - 1.5 * band(F, 633, 64)
                + .9 * band(F, 805, 70))


def space(rng, distance):
    # Early returns between opposite shop fronts, then a short diffuse tail.
    ir = np.zeros(N)
    ir[0] = 1
    for t in [.013, .024, .038, .057, .082]:
        i = int(SR * (t + rng.uniform(-.003, .003)))
        ir[i] = rng.choice([-1, 1]) * (.22 + .19 * distance) * np.exp(-t / .057)
    t = np.arange(int(.66 * SR)) / SR
    tail = rng.normal(size=t.size) * np.minimum(t / .028, 1) ** 3 * np.exp(-t / .125)
    ir[:len(t)] += (.52 + .55 * distance) * tail / np.linalg.norm(tail)
    return np.fft.rfft(ir) * gain(-distance * 4.5 * (F / 1400) ** 2)


def phone(x):
    return np.fft.irfft(np.fft.rfft(x) * (F >= 300))


def energy(x, ms=20):
    n = round(SR*ms/1000)
    s = np.cumsum(np.r_[0., x*x, x[:n-1]**2])
    return np.maximum(0, (s[n:] - s[:-n]) / n)


def murmur(rng):
    x = np.fft.irfft(np.fft.rfft(crowd(rng)) * gate())
    # Set the broad swells after transmission through the wood. Partially
    # smooth only the fast statistical flutter of the overlapping fields.
    t = np.arange(N)/SR
    waves = sum(height*swell(t, visits) for _,_,_,height,visits in GROUPS)
    # A soft undercurrent continues in between groups.
    waves += 2.4*swell(t, [(10.86,1.35), (17.44,1.7)])
    waves += 1.78*swell(t, [(6.36,1.41), (7.99,1.45)])
    e = energy(phone(x))
    mean = np.fft.irfft(np.fft.rfft(np.roll(e, round(.01*SR))) * band(F,0,30))
    x *= gain(waves) / mean**.48
    return x / rms(x)


# Frequency, relative strength, amplitude decay time. A strike excites several
# modes of each surface. The higher wooden modes decay first.
BOARD = [(201,.56,.074),(380,1,.055),(537,.55,.049),(934,.53,.034),(1341,.34,.028)]
BOX = [(145,.72,.102),(305,1,.074),(461,.71,.048),(722,.51,.033),(1127,.31,.023)]
SOLE = [(236,.62,.042),(472,.94,.030),(739,.72,.026),(1091,.63,.020),(1410,.41,.014)]
RIM = [(278,.68,.057),(506,.79,.041),(657,.5,.032),(989,.49,.053),(1316,.31,.041)]
POT = [(369,.45,.097),(624,1,.133),(1031,.66,.117),(1391,.59,.092),(1843,.45,.083)]
PAIL = [(303,.85,.102),(486,.72,.092),(789,.89,.104),(1269,.68,.081),(1586,.51,.074)]
BELL = [(852,.53,.245),(870,.16,.163),(1169,1,.31),(1173,.37,.218),(1494,.65,.145),(2127,.8,.087)]


class Street:
    def __init__(self, rng, bed, collect):
        self.rng = rng
        self.u = rng.uniform
        self.track = np.zeros(N)
        self.actions = np.zeros(N)
        self.side = np.zeros(N)
        self.reference = energy(phone(bed))
        # Footfalls and moving loads also reach the door through the sill.
        self.filter = gate() * gain(4.4 * band(F, 222, 58))
        self.collect = collect

    def send(self, name, db, distance, pan):
        transfer = self.filter * space(self.rng, distance)
        x = np.fft.irfft(np.fft.rfft(self.track) * transfer)
        # Keep the quieter mechanics of each object audible between its
        # contacts. Smooth the gain on both sides of a peak to avoid edges.
        e = energy(phone(x))
        env = np.fft.irfft(np.fft.rfft(np.roll(e, round(.01*SR))) * band(F,0,12))
        # Let the wheel rattle and the child's light footfalls rise and
        # fall freely. Bring out the longer scrapes on nearby wood.
        contour = .36 if distance < .5 and 'cart' not in name else .32
        x *= (env / e.max() + .048)**(-contour)
        ratio = energy(phone(x)) / self.reference
        x *= gain(db) / np.sqrt(ratio.max())
        self.actions += x
        self.side += .074 * pan * x
        if self.collect is not None:
            self.collect[name] = x
        self.track.fill(0)

    def hit(self, when, body, amp, pitch=1, length=1, rise=.006):
        length *= 1.28
        rise *= 1.36
        r = self.rng
        t = np.arange(round(SR * max(x[2] for x in body) * 6 * length)) / SR
        x = np.zeros_like(t)
        metal = body in (BELL, POT, PAIL)
        for freq, level, decay in body:
            tau = decay * length * self.u(.84, 1.14)
            jitter = .001 if metal else .021
            f = freq * pitch * self.u(1-jitter, 1+jitter)
            phase = TAU * f * t + self.u(-np.pi, np.pi)
            main = np.cos(phase)
            if not metal:
                # Coupled, lossy resonances of the adjoining boards and stones.
                main += .47 * np.cos(phase * 1.094 + 1.2) * np.exp(-t / tau)
                main += .32 * np.sin(phase * .827) * np.exp(-t / (.79*tau))
            x += level * self.u(.68, 1.22) * main * np.exp(-t / tau)
        # The contact patch is granular, particularly on paving and wood.
        grain = r.normal(size=len(t))
        x += (.54 if metal else 1.8) * grain * np.exp(-t / (.024 * length))
        x *= (1 - np.exp(-t / rise)) ** 2
        x *= np.minimum(1, (t[-1] - t) / .008)
        place(self.track, when, x * amp)

    def rub(self, when, dur, amp, low, high, width, grain=1):
        """A scatter of bristles or grit under changing pressure."""
        n = round(dur * SR)
        p = np.arange(n) / n
        noise = self.rng.normal(size=n)
        noise *= np.exp(.36 * grain * drift(self.rng, n, max(4, round(dur * 116))))
        hz = np.fft.rfftfreq(n, 1 / SR)
        x = np.zeros(n)
        for c, a in [(low, 1-p), (high, p)]:
            response = band(hz, c, width) + .27 * band(hz, c * 1.6, width * 1.4)
            x += np.fft.irfft(np.fft.rfft(noise) * response, n=n) * a
        x *= np.sin(np.pi * p) ** .64 * np.exp(.15 * drift(self.rng, n, 9))
        place(self.track, when, x * amp / rms(x))

    def axle(self, start, duration, scale):
        # The dry hub binds briefly under load. Uneven friction excites the
        # timber in little clusters as the wheel turns, between the stones.
        rng = np.random.default_rng(SEED + round(scale * 100))
        u = rng.uniform
        at = .36
        while at < duration - .36:
            span = u(.22, .46)
            strength = .37 * np.sin(np.pi * at/duration) * u(.65, 1.15)
            t = np.arange(round(.058 * SR)) / SR
            response = np.sin(np.pi * np.minimum(t/.005, 1) / 2)**2 * np.exp(-t/.010)
            step = 0.
            while step < span:
                p = step/span
                f = scale * (687 + 136*np.sin(np.pi*p) + u(-46,46))
                x = np.sin(TAU*f*t) + .82*np.sin(TAU*.61*f*t) + .49*np.sin(TAU*1.53*f*t)
                x *= response * np.sin(np.pi*p) * strength * u(.44,1.18)
                place(self.track, start+at+step, x)
                step += u(.003,.017)
            at += u(1.01, 1.37)

    def cart(self, start, duration, scale, name, level, distance):
        self.axle(start, duration, scale)
        self.rub(start, duration, .154, 198, 384, 178, .67)
        self.rub(start + .14, duration-.28, .062, 675, 420, 250, .92)
        # Two wheels with slightly staggered contacts. The load shifts on
        # the worst joints and the loose iron brace answers the wooden axle.
        t = .037
        while t < duration:
            p = t / duration
            v = np.sin(np.pi * p) ** .63 * self.u(.36, 1.03)
            a = start + t
            self.hit(a, BOX, v, scale * .86, 1.04, .009)
            self.hit(a+self.u(.016,.068), RIM, v*self.u(.52,1.05), scale)
            if self.u() < .54:
                self.hit(a+self.u(.07,.11), BOARD, .55*v, scale * 1.21, .66)
            if self.u() < .23:
                self.hit(a+.049, PAIL, .19*v, scale*1.39, .51)
            t += self.u(.093, .207)
        # A loose retaining pin skips against the rim after a few jolts.
        pin = np.random.default_rng(SEED + round(1000*scale))
        for at in (.38, .73, 1.28, 1.62, 2.25, 2.59):
            at += pin.uniform(-.11, .11)
            for bounce in range(pin.integers(2,5)):
                t = np.arange(round(.16*SR))/SR
                x = np.sin(TAU*scale*1072*t) + .84*np.sin(TAU*scale*729*t)
                x *= np.exp(-t/.026) * (1-np.exp(-t/.005))**2
                place(self.track, start+at, x*pin.uniform(.38,.69)*.79**bounce)
                at += pin.uniform(.034,.072)
        # Brief coasts over flatter stones interrupt the clatter.
        coasts = [(.77,.23), (1.53,.21), (2.07,.26), (2.92,.22)]
        self.track *= gain(-7*swell(np.arange(N)/SR-start, coasts))
        self.send(name, level, distance, -.34)

    def steps(self, start, times, child, name, level, distance):
        base = self.u(1.14,1.29) if child else self.u(.81,1.06)
        floor = .44 if child else .29
        walk = np.zeros_like(self.track)
        for i, offset in enumerate(times):
            self.track.fill(0)
            p = i / (len(times)-1)
            # Slightly different heel and toe for the two shoes. A small
            # dragging contact lengthens as the adult passes the listener.
            a = (floor + (1-floor) * np.sin(np.pi*p)) * self.u(.89,1.09)
            pitch = base * (1.05 if i % 2 else .97)
            t = start + offset
            if not child or i%3:
                self.rub(t-.034, self.u(.09,.13) if child else self.u(.13,.215),
                         .18*a, 835, 475, 319)
            self.hit(t, SOLE, a, pitch, .79 if child else 1.57, .0056)
            delay = self.u(.021,.049) if child else self.u(.056,.091)
            self.hit(t+delay, SOLE, a*self.u(.51,.8), pitch*1.15, .78 if child else 1.08)
            # Account for the variation in how a shoe meets the stones.
            step = phone(np.fft.irfft(np.fft.rfft(self.track) * self.filter))
            walk += self.track * (a / np.sqrt(energy(step).max()))**.8
        self.track[:] = walk
        self.send(name, level, distance, .64 if child else -.53)

    def bell(self, t, strength, n):
        self.hit(t, BELL, .84, 1, 1, .012)
        rebound = (1, .22, .67)[n-1]
        self.hit(t+self.u(.139,.31), BELL, rebound*self.u(.38,.9), 1, .82, .01)
        self.send('handbell '+str(n), strength, .94, .56)

    def crate(self, t, pitch, level, n, distance=.32):
        self.rub(t-.34, .43, .128 if n == 1 else .235, 729, 309, 209)
        self.hit(t, BOX, 1, pitch, 1.1, .008)
        self.hit(t+self.u(.049,.104), BOARD, .76, pitch*.85)
        for d in sorted(self.u(.087,.28,5)):
            self.hit(t+d, RIM, self.u(.12,.42), pitch*self.u(1,1.43), .63)
        self.rub(t+.09, .37, .094 if n == 1 else .147, 384, 667, 242)
        self.send('crate '+str(n), level, distance, -.84)

    def shutter(self, start):
        self.hit(start, RIM, .66, 1.07)
        self.rub(start+.12, 1.09, .298, 335, 924, 210, .74)
        self.rub(start+.21, .92, .197, 588, 727, 67)
        for dt in [.16,.28,.37,.445,.52,.58,.642,.72,.81,.93,1.08]:
            self.hit(start+dt, BOARD, self.u(.37,.77), 1.18, .8)
        self.hit(start+1.15, BOARD, .84, .79, 1.24)
        self.hit(start+1.24, RIM, .63, .92)
        self.send('shutter', 13.85, .48, .65)

    def bucket(self, t):
        self.hit(t, PAIL, .85, .92)
        self.hit(t+.086, BOX, .82, 1.22)
        self.rub(t+.007, .46, .244, 337, 728, 218)
        self.rub(t+.275, .39, .154, 713, 362, 236)
        for _ in range(26):
            dt = self.u(.07,.54)
            self.hit(t+dt, RIM, self.u(.037,.17), self.u(.88,2), .53)
        self.hit(t+.43, PAIL, .53, 1.19)
        self.hit(t+.489, PAIL, .26, 1.19, .61)
        self.send('bucket', 13.38, .23, .39)

    def ladle(self, t, db, n):
        # The same pot struck in two places by the ladle, then allowed to ring.
        if n == 1:
            self.rub(t-.39, .45, .102, 952, 587, 137)
        self.hit(t, POT, .9, 1, .84 if n == 1 else 1.08, .007)
        self.hit(t+.012, RIM, .32, 1.1, .65)
        self.send('ladle '+str(n), db, .42, -.72)

    def compose(self):
        self.cart(-.46, 3., 1.04, 'near cart', 13.20, .23)
        self.crate(2.68, .98, 13.8, 1)
        self.bell(3.15, 4.93, 1)
        self.shutter(4.38)
        for i, (t, dur, db) in enumerate([(6.22,.51,4.46),(6.94,.44,4.65),
                                          (7.56,.47,3.92),(8.59,.59,4.87)]):
            self.rub(t, dur, .36, self.u(568,760), self.u(1070,1340), 310, .7)
            self.rub(t+dur*.17, dur*.73, .14, 431, 675, 166, .61)
            self.send('broom '+str(i+1), db, .78, .3)
        self.crate(8.13, 1.16, 7.6, 3, .61)
        self.bucket(9.42)
        self.ladle(10.46, 13.65, 1)
        self.ladle(10.804, 12.75, 2)
        self.steps(11.98, [0,.267,.502,.72,.946,1.16,1.404,1.68], True,
                   'running feet', 4.77, .78)
        self.cart(13.81, 3., .84, 'middle cart', 7.88, .64)
        for i, (t, pitch, db) in enumerate([(14.36,1.04,13.65),(15.51,.84,12.87),(16.94,.95,13.7)]):
            self.rub(t-.42, .47, .285, 520, 783, 153)
            self.hit(t, BOARD, .85, pitch, 1.19)
            self.hit(t+self.u(.084,.158), BOARD, 1, pitch * 1.05, 1.4)
            self.hit(t+.23, BOX, .43, 1.17)
            self.send('plank '+str(i+1), db, .39, -.69)
        self.bell(17.67, 4.72, 2)
        self.crate(18.66, 1.09, 12.72, 2)
        self.steps(19.88, [0,.518,1.01,1.62,2.12,2.58,3.11,3.7], False,
                   'clogs', 13.85, .21)


def render(collect=None):
    rng = np.random.default_rng(SEED)
    bed = murmur(rng)
    street = Street(rng, bed, collect)
    street.compose()
    mid = bed + street.actions
    # A little diffuse energy on either side of the boards. All direct sound
    # survives the fold to mono on a phone.
    diffuse = np.fft.irfft(np.fft.rfft(mid) * np.exp(1j*rng.uniform(0, TAU, F.size)))
    side = street.side + .066 * diffuse
    if collect is not None:
        collect['bed'] = bed
        collect['actions'] = street.actions
    stereo = np.stack((mid + side, mid - side), axis=1)
    scale = gain(-32.5) / rms(stereo)
    stereo *= scale
    if collect is not None:
        for x in collect.values():
            x *= scale
    return 4 * np.fft.irfft(np.fft.rfft(stereo, axis=0), n=4*N, axis=0)


def pcm(signal):
    rng = np.random.default_rng(SEED + 1)
    dither = rng.random(signal.shape) - rng.random(signal.shape)
    return np.rint(32768 * signal + dither).clip(-32768, 32767).astype('<i2')


def main(folder):
    folder.mkdir(parents=True, exist_ok=True)
    samples = pcm(render())
    with wave.open(str(folder / 'street-behind.wav'), 'wb') as w:
        w.setparams((2, 2, RATE, len(samples), 'NONE', 'not compressed'))
        w.writeframes(samples.tobytes())
    (folder / 'music.json').write_text(json.dumps({}, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main(Path(sys.argv[1] if len(sys.argv) > 1 else 'out'))
