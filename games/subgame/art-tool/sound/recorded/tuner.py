"""How far the hard plucked strings and the short tuba blows sound from the note in their file's name; writes tuning.json (file: cents) for band.py.

    python3 tuner.py"""
import json, os
import numpy as np
import band
band.TUNED.clear(); b = band.Band(8, 60, (.01, 8000), 1)


def cents(x, midi):
    """Where the first eight partials together are strongest, within a semitone and a bit of the name."""
    n = 1 << 18; f = np.abs(np.fft.rfft(x * np.hanning(len(x)), n)); at = lambda hz: f[int(hz * n / band.SR) - 2:int(hz * n / band.SR) + 3].max()
    return max((sum(np.sqrt(at(440 * 2 ** ((midi + c / 100 - 69) / 12) * h)) for h in range(1, 9)), c) for c in range(-120, 121, 3))[1]


out = {}
for name in ('zither', 'zither^', 'tuba.'):
    for midi, by in b.list(name).items():
        for path in (p for ps in by.values() for p in ps):
            x = b.take(path).x.mean(0); w = [cents(x[int(s * band.SR):int(e * band.SR)], midi) for s, e in ((.04, .2), (.2, .5), (.5, 1.)) if int(e * band.SR) <= x.size]
            # The pressed string is pushed up from its rest; the others settle.
            c = min(w) if name == 'zither^' else w[1] if name == 'zither' and len(w) > 1 else float(np.mean(w[:2])); out[os.path.relpath(path, band.RAW)] = round(float(np.clip(c, -70, 70)))
json.dump(out, open(os.path.join(band.HERE, 'tuning.json'), 'w'), indent=0)
