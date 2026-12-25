# Building blocks for sounds computed with numpy. Nothing recorded, nothing borrowed. Copied into each game's sound/ folder.
import sys, os, wave, numpy as np
SR = 32000; rng = np.random.default_rng(7); OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
os.makedirs(OUT, exist_ok=True)
def save(name, x, peak=0.6, fade=True):
    x = np.asarray(x, float); x = x / (np.abs(x).max() + 1e-9) * peak
    if fade: n = min(len(x), 400); x[-n:] *= np.linspace(1, 0, n)
    with wave.open(f'{OUT}/{name}.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
def t(s): return np.arange(int(SR * s)) / SR
def N(s): return rng.standard_normal(int(SR * s))
def low(x, f): X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / np.sqrt(1 + (q / f) ** 6), len(x))
def band(x, a, b): return low(x, b) - low(x, a)
def lay(n, parts):
    x = np.zeros(int(SR * n))
    for at, y in parts:
        i = int(at * SR); m = min(len(y), len(x) - i)
        if m > 0: x[i:i + m] += y[:m]
    return x
def E(T, a, d): return np.minimum(1, T / a) * np.exp(-T / d)
def sine(f, s, a=.003, d=.15, slide=0): T = t(s); return np.sin(2 * np.pi * np.cumsum(f * (1 + slide * T)) / SR) * E(T, a, d)
def ring(f, s, d, parts=((1, 1), (2.76, .28), (5.4, .1))): T = t(s); return sum(a * np.sin(2 * np.pi * f * k * T) * np.exp(-T * k / d) for k, a in parts) * np.minimum(1, T / .003)
def knock(f, s=.16, d=.03, noise=.4): return sine(f, s, .001, d) + noise * band(N(s), 500, 4000) * E(t(s), .001, .008)
def swish(s, a, b, peak=.4): T = t(s); u = T / s; return band(N(s), a, b) * np.where(u < peak, u / peak, (1 - u) / (1 - peak)) ** 1.5
def drum(f, s=.5, d=.13, skin=.25): T = t(s); return np.sin(2 * np.pi * np.cumsum(f * (1 + .7 * np.exp(-T / .02))) / SR) * E(T, .001, d) + skin * band(N(s), 200, 2500) * E(T, .001, .02)
def loop_noise(s, f, width, wob=None):
    """Noise whose end runs into its beginning (periodic by construction)."""
    n = int(SR * s); q = np.fft.rfftfreq(n, 1 / SR); X = np.exp(-((np.log(q + 1) - np.log(f)) / width) ** 2) * np.exp(2j * np.pi * rng.random(len(q))); x = np.fft.irfft(X, n); x /= np.abs(x).max()
    if wob: T = np.arange(n) / n; x = x * (1 - wob[1] + wob[1] * (.5 + .5 * np.sin(2 * np.pi * T * wob[0])))
    return x
# A voice: harmonics of a gliding pitch, weighted by formants that glide too.
def voice(s, pitch, F, amp, breath=.03, vib=.012):
    T = t(s); u = T / s; f0 = np.interp(u, *zip(*pitch)) * (1 + vib * np.sin(2 * np.pi * 5.5 * T) * np.minimum(1, u * 2)); ph = 2 * np.pi * np.cumsum(f0) / SR
    f1, f2, f3 = (np.interp(u, *zip(*[(p[0], p[1][k]) for p in F])) for k in range(3)); x = np.zeros(len(T))
    for n in range(1, 30):
        f = n * f0; g = np.exp(-((f - f1) / 110) ** 2) + .62 * np.exp(-((f - f2) / 150) ** 2) + .26 * np.exp(-((f - f3) / 260) ** 2) + .035 / n; x += g * np.sin(n * ph + n * n * .7) * (f < 7000)
    return (x + breath * band(N(s)[:len(T)], 500, 4000) * 2) * np.interp(u, *zip(*amp))
def common():
    save('tap', sine(740, .07, .002, .016), .3); save('no', sine(170, .16, .002, .035) + .3 * low(N(.16), 600) * E(t(.16), .001, .01), .45); save('page', swish(.28, 1500, 6000), .2)
