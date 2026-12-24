# The engine sets second 0 of a song at the first sample above 0.00316. In an MP3 that sample lies a little before the first stroke.
# This finds out how much, by laying the packed song over the one that was computed. The numbers stand in sounds.ts as BEGIN.
import sys, glob, os, wave, numpy as np
def read(p):
    with wave.open(p) as w: return np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(float) / 32768, w.getframerate()
out = {}
for f in sorted(glob.glob(sys.argv[1] + '/*.back.wav')):
    a, sr = read(f); b, s2 = read(f.replace('.back', '')); n = int(20 * sr); b = np.interp(np.arange(int(len(b) * sr / s2)) / sr, np.arange(len(b)) / s2, b)
    first = int(np.argmax(np.abs(a) > .00316)); x, y = a[:n], b[:n]; m = 1 << (int(np.log2(2 * n)) + 1); c = np.fft.irfft(np.fft.rfft(x, m) * np.conj(np.fft.rfft(y, m)), m); d = int(np.argmax(c)); d = d - m if d > m / 2 else d
    out[os.path.basename(f)[:-9]] = round((d - first) / sr, 4)
print('BEGIN', out)
