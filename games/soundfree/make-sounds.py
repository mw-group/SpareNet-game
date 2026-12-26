#!/usr/bin/env python3
# Writes the sound files of this check game: six sounds and one piece of music, 30 seconds each,
# one channel, 44.1 kHz, a quiet tone of a different pitch in each. About 2.6 MB a file, so they
# are made when needed and not kept in the repository.
import math, os, struct, wave

here = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'sfx')
os.makedirs(here, exist_ok=True)
RATE, SECONDS = 44100, 30
for i, name in enumerate(['s1', 's2', 's3', 's4', 's5', 's6', 'm1']):
    pitch = 220 * 2 ** (i / 7)
    one = [int(6000 * math.sin(2 * math.pi * pitch * n / RATE)) for n in range(RATE)]
    with wave.open(os.path.join(here, name + '.wav'), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes(struct.pack('<%dh' % RATE, *one) * SECONDS)
print('written to', here)
