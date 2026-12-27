"""Plays a score on recorded instruments (instruments.json: single notes, CC0). No tone is made by a program: every note is a recording of one
note, chosen by pitch and strength, moved by at most a few semitones, and never the same one twice running. What the program does is what players
and a hall do: when each begins, how hard, how a long note swells and dies, where each sits, one room for all."""
import glob, json, os, re, shutil, subprocess, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.environ.get('INSTRUMENTS') or os.path.join(HERE, 'raw', 'music'); SR = 44100; FF = shutil.which('ffmpeg') or '/opt/homebrew/bin/ffmpeg'
db = lambda d: 10 ** (d / 20); STEP = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11); HARD = ['pppp', 'ppp', 'pp', 'p', 'mp', 'mf', 'f', 'ff', 'fff']
S = 'VSCO-2-CE/Strings/'; B = 'VSCO-2-CE/Brass/'; P = 'VSCO-2-CE/VSCO 1 Percussion/'; V = 'VCSL/'; I = V + 'Idiophones/Struck Idiophones/'; M = V + 'Membranophones/Struck Membranophones/'
# name: (folder, part of the file's name, semitones its names are off, seat left -1 to right 1, how far back in decibels of room, colour)
LONG = {'cello': (S + 'Cello Section/susvib', '', 0, .3, -13), 'viola': (S + 'Viola Section/susvib', '', 0, .12, -12), 'violin': (S + 'Violin Section/susVib', '', 0, -.35, -12), 'bass': (S + 'Solo Contrabass/SusVib', '', 0, .42, -14),
  'cello~': (S + 'Cello Section/trem', '', 0, .3, -11), 'viola~': (S + 'Viola Section/trem', '', 0, .12, -11), 'violin~': (S + 'Violin Section/Trem', '', 0, -.35, -11), 'bass~': (S + 'Solo Contrabass/Trem', '', 0, .42, -12),
  'horn': (B + 'F Horn/sus', '', 0, -.28, -8), 'horn+': (B + 'F Horn/mute', '', 0, -.28, -7), 'bone': (B + 'Tenor Trombone/sus', '', 0, .22, -9), 'tuba': (B + 'Tuba/sus', '', 0, .32, -9), 'bassoon': ('VSCO-2-CE/Woodwinds/Bassoon/sus', '', 0, .05, -10),
  'low pipe': (V + 'Aerophones/Edge-blown Aerophones/Baroque Bass Recorder/Sus*', '', 0, -.08, -7), 'pipe': (V + 'Aerophones/Edge-blown Aerophones/Baroque Tenor Recorder/Sus*', '', 0, -.1, -7),
  'thin bow': (V + 'Chordophones/Zithers/Psaltery, Bowed and Plucked/LongBow', '', 0, -.5, -8), 'glass': (I + 'Vibraphone/Bowed', '', 0, .5, -7), 'zither~': (V + 'Chordophones/Zithers/Dan Tranh/Tremolo', '', 0, -.22, -9)}
SHORT = {'cello.': (S + 'Cello Section/spic', '', 0, .3, -13), 'viola.': (S + 'Viola Section/spic', '', 0, .12, -12), 'violin.': (S + 'Violin Section/Spic', '', 0, -.35, -12), 'bass.': (S + 'Solo Contrabass/Spic', '', 0, .42, -14),
  'cello,': (S + 'Cello Section/pizzT', '', 0, .3, -13), 'viola,': (S + 'Viola Section/pizz', '', 0, .12, -12), 'bass,': (S + 'Solo Contrabass/Pizz', '', 0, .42, -14),
  'horn.': (B + 'F Horn/stac', '', 0, -.28, -8), 'bone.': (B + 'Tenor Trombone/stac', '', 0, .22, -9), 'tuba.': (B + 'Tuba/stac', '', 0, .32, -9), 'harp': (S + 'Harp', '', -12, -.45, -11),
  'zither': (V + 'Chordophones/Zithers/Dan Tranh/Normal', '', 0, -.22, -11), 'zither^': (V + 'Chordophones/Zithers/Dan Tranh/Vibrato', '', 0, -.22, -10), 'lute': (V + 'Chordophones/Composite Chordophones/Strumstick/Finger', '', 0, .18, -13), 'pluck': (V + 'Chordophones/Zithers/Psaltery, Bowed and Plucked/Pluck', '', 0, -.5, -10), 'timpani': (M + 'Timpani 1/Hit', '', 0, -.05, -9)}
# Hard plucked strings and short blows sound beside their name: by how many cents, measured by tuner.py.
TUNED = json.load(open(os.path.join(HERE, 'tuning.json'))) if os.path.exists(os.path.join(HERE, 'tuning.json')) else {}
KETTLES = (41.5, 46.8, 49.5, 52.45, 54.55)  # to what the five drums were tuned, measured
STRUCK = {'deep': (M + 'Bass Drum 2', 'bassdrum_hit', .0, -10), 'deep2': (M + 'Bass Drum 1', '', .05, -11), 'giant': (P + 'drums/other/ethnic/giant/mallet', '', -.12, -9), 'giant sticks': (P + 'drums/other/ethnic/giant/sticks', '', -.12, -10), 'giant hand': (P + 'drums/other/ethnic/giant/hand', '', -.12, -11), 'giant rim': (P + 'drums/other/ethnic/giant', 'rimshot', -.12, -9),
  'tom': (M + 'Legacy Toms/tenor_lower', '', .2, -10), 'frame': (M + 'Frame Drum', 'HDrumL_Hit_', -.3, -10), 'frame dull': (M + 'Frame Drum', 'HDrumL_HitMuted', -.3, -11), 'frame high': (M + 'Frame Drum', 'HDrumS_Hit', -.4, -10),
  'anvil': (I + 'Anvil', '', .45, -10), 'iron': (I + 'Brake Drum', 'YarnM', .4, -8), 'iron hard': (I + 'Brake Drum', 'Hammer', .4, -10), 'log': (I + 'Slit Drum', 'LogDrumLo', -.38, -11), 'log high': (I + 'Slit Drum', 'LogDrumHi', -.38, -11), 'logs': (P + 'varWood/log_drum', '', -.38, -11), 'wood': (I + 'Woodblock', 'wood_click', .3, -9), 'claves': (P + 'varWood', 'claves', .3, -8),
  'gong': (I + 'Gong 1', 'gong_', .1, -8), 'cymbal': (I + 'Suspended Cymbal 1', 'hit_(?!bell|stick)', -.2, -9), 'cup': (I + 'Hand Bells, Nepalese', '', .5, -7), 'cups': ('VSCO-2-CE/Miscellania Raw/Misc 2/NepaleseBells', '', .5, -7)}
# One recording that is a gesture by itself: found by its name, its loudest moment lands on the beat.
GESTURE = {'rise 2': (I + 'Suspended Cymbal 1/susCymb1_cresc_2s', -.2, -9), 'rise 4': (I + 'Suspended Cymbal 1/susCymb1_cresc_4s', -.2, -9), 'rise 7': (I + 'Suspended Cymbal 1/susCymb1_cresc_7.5s', -.2, -9), 'drum rise': (M + 'Bass Drum 2/bassdrum_cresc_med', 0, -10), 'sweep up': (V + 'Chordophones/Zithers/Dan Tranh/Gliss/Gliss_Up_Med_ff_1', -.22, -9),
  'sweep down': (V + 'Chordophones/Zithers/Dan Tranh/Gliss/Gliss_Dwn_Med_ff_1', -.22, -9), 'sweep slow': (V + 'Chordophones/Zithers/Dan Tranh/Gliss/Gliss_Dwn_Slw_mf_2', -.22, -8), 'sweep up slow': (V + 'Chordophones/Zithers/Dan Tranh/Gliss/Gliss_Up_Slw_mf_1', -.22, -8), 'gong scrape': (I + 'Gong 1/gong_scrape_mf', .1, -7), 'iron bow': (I + 'Brake Drum/BrakeDrum1_Bowed_rr2_Mid', .4, -6), 'iron bow 2': (I + 'Brake Drum/BrakeDrum2_Bowed_rr1_Mid', .4, -6),
  'cymbal bow': (I + 'Suspended Cymbal 1/susCymb1_bow_13', -.2, -7), 'drum rub': (M + 'Bass Drum 2/bassdrum_rub7', 0, -8), 'ratchet': (P + 'varWood/ratchet1', .3, -10)}


def eq(x, *pts):
    n = x.shape[-1] + 16384; f = np.maximum(np.fft.rfftfreq(n, 1 / SR), 1); g = db(np.interp(np.log2(f), np.log2([p[0] for p in pts]), [p[1] for p in pts])); return np.fft.irfft(np.fft.rfft(x, n) * g, n)[..., :x.shape[-1]]


def level(x):
    """Loudness as the ear weighs it, of the loudest 60 ms."""
    y = eq(x.mean(0), (40, -14), (100, -3), (300, -1), (1000, 0), (2000, 3), (8000, 4), (16000, 0)); n = 2646; return np.sqrt(np.max(np.convolve(y ** 2, np.ones(n) / n, 'same')) + 1e-12)


class Take:
    """One recording: begins where it is first heard, as loud as every other; `lead`: seconds until it has spoken; `holds`: how long it stays strong."""
    def __init__(self, path):
        b = subprocess.run([FF, '-v', 'error', '-i', path, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout; x = np.frombuffer(b, '<f4').reshape(-1, 2).T.astype(np.float32); n = 441; k = x.shape[1] // n
        e = np.sqrt((x[:, :k * n].mean(0).reshape(k, n) ** 2).mean(1) + 1e-14); pk = e[:max(1, min(k, 400))].max(); on = int(np.argmax(e > pk * .06)); a = max(0, on * n - 300); self.x = x[:, a:]; e = e[on:]; self.lead = min(.3, float(np.argmax(e > pk * .55)) / 100)
        s = np.convolve(e, np.ones(15) / 15, 'same'); mid = np.median(s[10:120]) if len(s) > 130 else s.max(); far = np.nonzero(s < mid * .4)[0]; far = far[far > 60]; self.holds = (far[0] if len(far) else len(s)) / 100; self.x = self.x / level(self.x[:, :SR * 6]) * .1; self.loud = float(np.argmax(np.convolve(e, np.ones(9) / 9, 'same'))) / 100


LEAPT = 'TenRecorder_SusVib_E3_rr1_Main.wav'  # the breath leapt up a twelfth: sounds B instead of E
def named(f, off):
    if f == LEAPT: return None
    if f.startswith('Timpani'): return KETTLES[int(f[7]) - 1]
    m = re.search(r'(?:^|_)([A-Ga-g])(#?)(\d)(?:_|\.)', f); return None if not m else STEP[m[1].upper()] + bool(m[2]) + 12 * (int(m[3]) + 2) + off
def strength(f):
    m = re.search(r'_(?:v|vl)(\d)', f) or re.search(r'_v(\d)', f)
    if m: return int(m[1])
    m = re.search(r'_(p{1,4}|mp|mf|f{1,3})(?:\d?|_mf)(?:_|\.)', f); return HARD.index(m[1]) if m else 0


class Band:
    takes = {}; menu = {}
    def __init__(self, beats, bpm, hall, seed=1, breath=()):
        """`breath`: (beat, seconds) places where all wait a moment; the piece is a ring, what rings on at its end is heard at its beginning."""
        self.rng = np.random.default_rng(seed); self.beats = beats; b = np.arange(beats * 16 + 1) / 16; pace = np.full(len(b), 60 / bpm)
        for at, more in breath: pace += more * np.exp(-.5 * ((b - at) / 1.1) ** 2) / (1.1 * 2.5066)
        self.clock = (b, np.concatenate([[0], np.cumsum((pace[1:] + pace[:-1]) / 2 / 16)])); self.long = self.clock[1][-1]; self.n = int(round(self.long * SR)); self.dry = np.zeros((2, self.n)); self.wet = np.zeros((2, self.n)); self.last = {}; self.hall = hall; self.count = 0; self.names = set(); self.drift = {}
    def at(self, beat): k, b = divmod(beat, self.beats); return k * self.long + float(np.interp(b, *self.clock))
    def u(self, a, b): return float(self.rng.uniform(a, b))
    def take(self, p):
        if p not in Band.takes: Band.takes[p] = Take(p)
        return Band.takes[p]
    def list(self, name):
        if name in Band.menu: return Band.menu[name]
        d = LONG.get(name) or SHORT.get(name); o = {}
        if d:
            for p in sorted(glob.glob(os.path.join(RAW, glob.escape(d[0]).replace('[*]', '*'), '*.wav'))):
                n = named(os.path.basename(p), d[2])
                if n is not None: o.setdefault(n, {}).setdefault(strength(os.path.basename(p)), []).append(p)
        else:
            d = STRUCK[name]
            for p in sorted(glob.glob(os.path.join(RAW, d[0], '*.wav'))):
                if re.search(d[1], os.path.basename(p)): o.setdefault(0, {}).setdefault(strength(os.path.basename(p)), []).append(p)
        assert o, name; Band.menu[name] = o; return o
    def pick(self, name, midi, x):
        """The take for a pitch and a strength from 0 to 1; not the one that was played last by this desk."""
        o = self.list(name); z = min(o, key=lambda q: abs(q - midi) + (.3 if q > midi else 0)); near = [q for q in o if abs(q - midi) <= max(2.6, abs(z - midi))]; last = self.last.get(name, [])
        c = [(abs(q - midi) * .7 + abs(sorted(o[q]).index(k) / max(1, len(o[q]) - 1) - x) * 4 + (6 if p in last[-1:] else 2.2 if p in last[-3:] else 0) + self.u(0, .8), p, q) for q in near for k in o[q] for p in o[q][k]]; _, p, q = min(c); self.last[name] = (last + [p])[-4:]; self.names.add(os.path.relpath(p, RAW)); return self.take(p), midi - q - TUNED.get(os.path.relpath(p, RAW), 0) / 100
    def lay(self, t, x, pan, far):
        """Down into the ring. Who sits far to one side is heard a trace later at the other ear."""
        l, r = np.cos((pan + 1) * np.pi / 4) * 1.414, np.sin((pan + 1) * np.pi / 4) * 1.414; mid = x.mean(0); wide = (x - mid) * .8; late = int(abs(pan) * 22); a, b = mid.copy(), mid.copy()
        if late: (b if pan < 0 else a)[late:] = mid[:-late]
        y = np.stack([(a + wide[0]) * l, (b + wide[1]) * r]); i = int(round(t * SR)) % self.n; self.count += 1
        while y.shape[1]:
            k = min(y.shape[1], self.n - i); self.dry[:, i:i + k] += y[:, :k]; self.wet[:, i:i + k] += y[:, :k] * db(far); y = y[:, k:]; i = 0
    def turn(self, take, semis, need, bend=None, skip=0.):
        rate = 2 ** (semis / 12) * np.ones(int(need * SR)) ; src = take.x
        if bend is not None: rate *= 2 ** (bend(np.arange(len(rate)) / SR) / 1200)
        pos = np.cumsum(rate) - rate[0] + skip * SR; pos = pos[pos < src.shape[1] - 3]; i = pos.astype(int); f = (pos - i).astype(np.float32); i = np.maximum(i, 1)
        a, b, c, d = src[:, i - 1], src[:, i], src[:, i + 1], src[:, i + 2]; return b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a)))
    def desk(self, name):
        """Nobody plays exactly with the others: every desk is a little early or late, and changes its mind slowly."""
        v = self.drift.get(name, 0.); v = self.drift[name] = np.clip(v * .8 + self.rng.normal(0, .0045), -.014, .014); return v + self.rng.normal(0, .005)
    def sing(self, name, beat, midi, beats, v=.6, shape=(.72, 1, .8), tie=False, scoop=0., gain=0., late=0., tone=None, off=None, pan=None):
        """A long note: `v` strength 0 to 1, `shape` how it swells (begin, middle, end), `tie`: carries on from the one before, `scoop`: cents it begins below and slides in."""
        d = LONG[name]; t0 = self.at(beat) + late + self.desk(name); need = self.at(beat + beats) - self.at(beat) + (.07 if tie else 0); off = off or min(.5, .16 + need * .1); done = 0.; first = True; cents = self.rng.normal(0, 2.5)
        while done < need - .05:
            low, sl = self.pick(name, midi, max(0, v - .3)); high, sh = self.pick(name, midi, min(1, v + .25)); skip = low.lead * .8 if (tie or not first) else 0; part = min(need - done, max(.8, min(low.holds, high.holds) / 2 ** (max(sl, sh) / 12) - .5 - skip)); lead = max(low.lead - skip, 0) * .85 if first else 0; more = off if done + part >= need - .05 else .45; full = part + lead + more
            bend = (lambda t: cents - scoop * np.exp(-t / .11)) if first and scoop else (lambda t: cents + 0 * t); y = [self.turn(k, s, full, bend, skip) for k, s in ((low, sl), (high, sh))]; n = min(q.shape[1] for q in y); t = np.arange(n) / SR; u = np.clip((done + t - lead) / need, 0, 1); s = np.interp(u, (0, .42, 1), shape) * v
            up = np.clip((s - .25) / .6, 0, 1); x = y[0][:, :n] * np.cos(up * np.pi / 2) + y[1][:, :n] * np.sin(up * np.pi / 2); env = db((s - 1) * 26); a = int((.05 if first and not tie else .09 if first else .4) * SR) if (tie or not first) else 60; env[:a] *= np.sin(np.linspace(0, np.pi / 2, min(a, n)))[:n]
            k = int(more * SR); env[-k:] *= np.cos(np.linspace(0, np.pi / 2, min(k, n))) ** 1.6; x = x * env * db(gain); x = eq(x, *tone) if tone else x; self.lay(t0 + done - lead, x, d[3] if pan is None else pan, d[4]); done += part; first = False
    def hit(self, name, beat, midi, v=.6, dies=None, gain=0., late=0., tone=None, ring=None, bend=None, pan=None):
        """A short or plucked note, or a stroke (midi 0). `dies`: damped by the hand, seconds until a third is left."""
        d = SHORT.get(name); seat, far = (d[3], d[4]) if d else STRUCK[name][2:]; v = float(np.clip(v + self.rng.normal(0, .035), .03, 1)); k, s = self.pick(name, midi, v) if d else (self.pick(name, 0, v)[0], midi + self.u(-.25, .25)); need = ring or min(k.x.shape[1] / SR / 2 ** (s / 12), 9 if d is None else 6); x = self.turn(k, s, need, bend or (lambda t, c=self.rng.normal(0, 3): c + 0 * t)); n = x.shape[1]
        env = np.full(n, db((v - 1) * 26 + gain)); 
        if dies: env *= np.exp(-np.maximum(0, np.arange(n) / SR - .02) / dies)
        e = min(n, int(.12 * SR)); env[-e:] *= np.linspace(1, 0, e); x = x * env; x = eq(x, *tone) if tone else x; self.lay(self.at(beat) + late + self.desk(name) - min(k.lead, .05) * .8, x, seat if pan is None else pan, far)
    def gesture(self, name, beat, v=.6, long=None, gain=0., semis=0., front=False):
        """A roll, a sweep, a scrape: its loudest moment comes on the beat, or its beginning with `front`."""
        path, pan, far = GESTURE[name]; self.names.add(path + '.wav'); k = self.take(os.path.join(RAW, path + '.wav')); x = self.turn(k, semis, k.x.shape[1] / SR / 2 ** (semis / 12) - .01); top = 0 if front else k.loud / 2 ** (semis / 12); n = x.shape[1]; env = np.full(n, db((v - 1) * 26 + gain)); a = min(n, int(.08 * SR)); env[:a] *= np.linspace(0, 1, a)
        if long: i = int((top + long) * SR); env[i:] *= np.exp(-np.arange(max(0, n - i)) / SR / .3)
        env[-a:] *= np.linspace(1, 0, a); self.lay(self.at(beat) - top, x * env, pan, far)
    def room(self):
        """One hall for everybody: the first returns off its walls, then a tail that darkens. Folded into the ring."""
        long, dark = self.hall; r = np.random.default_rng(4); n = int(long * 1.35 * SR); t = np.arange(n) / SR; o = []
        for side in (0, 1):
            w = r.standard_normal(n); x = np.zeros(n)
            for lo, hi, k in ((90, 500, 1.), (500, 2000, .82), (2000, 5000, .5), (5000, 11000, .27)): x += eq(w, (lo / 2, -30), (lo, 0), (hi, 0), (hi * 2, -30)) * np.exp(-6.9 * t / (long * k)) * (1 if hi < dark else .6)
            x *= np.clip((t - .018) / .06, 0, 1) * .06
            for q in range(9): x[int((.014 + .0105 * q * (1 + .1 * q) + r.uniform(0, .005)) * SR)] += .8 ** q * r.choice([-1, 1]) * .55
            o.append(eq(x, (60, -20), (160, -3), (400, 0), (3000, 0), (9000, -4)) / np.sqrt((x ** 2).sum()))
        return np.stack(o)
    def finish(self, path, lufs, tone=((35, 0), (20000, 0)), warm=1.0, ride=()):
        h = self.room(); ring = np.zeros((2, self.n)); 
        for i in range(0, h.shape[1], self.n): q = h[:, i:i + self.n]; ring[:, :q.shape[1]] += q
        F = np.fft.rfft(self.dry) + np.fft.rfft(self.wet) * np.fft.rfft(ring); f = np.maximum(np.fft.rfftfreq(self.n, 1 / SR), 1); F *= db(np.interp(np.log2(f), np.log2([p[0] for p in tone]), [p[1] for p in tone])) * np.clip((f / 28) ** 2, 0, 1); x = np.fft.irfft(F, self.n)
        # The hand on the desk: what is soft stays soft, but not lost under a fight.
        if ride: t = [self.at(b) for b, _ in ride]; x *= db(np.interp(np.arange(self.n) / SR, t, [g for _, g in ride], period=self.long))
        x /= np.percentile(np.abs(x), 99.95)
        g = 1.; 
        for _ in range(4):
            y = np.tanh(x * warm * g) / warm; y = self.peaks(y); w = loud(np.concatenate([y, y[:, :SR * 4]], 1)); g *= db(lufs - w); x = x
        y = self.peaks(np.tanh(x * warm * g) / warm); os.makedirs(os.path.dirname(path), exist_ok=True)
        with wave.open(path, 'wb') as q: q.setnchannels(2); q.setsampwidth(2); q.setframerate(SR); q.writeframes((np.clip(y.T, -1, 1) * 32767).astype('<i2').tobytes())
        return dict(seconds=round(self.long, 3), notes=self.count, recordings=len(self.names), lufs=round(float(loud(y)), 1), peak=round(float(np.abs(y).max()), 3))
    def peaks(self, y, top=.89):
        """What would be too loud is let down a moment before it comes and comes back slowly; round the ring."""
        n = 220; m = np.abs(y).max(0); k = self.n // n + 1; e = np.pad(m, (0, k * n - self.n)).reshape(k, n).max(1); need = np.minimum(1, top / np.maximum(e, 1e-9)); need = np.minimum.reduce([np.roll(need, s) for s in range(-3, 2)]); 
        for _ in range(2):
            for i in range(1, k): need[i] = min(need[i], need[i - 1] * 1.012 + .0005)
            need[0] = min(need[0], need[-1] * 1.012)
        return np.clip(y * np.interp(np.arange(self.n) / n, np.arange(k) + .5, np.convolve(np.pad(need, 1, 'wrap'), np.ones(3) / 3, 'valid')), -.97, .97)


def loud(y):
    """Loudness of the whole after ITU-R BS.1770, by ffmpeg."""
    e = subprocess.run([FF, '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'ebur128', '-f', 'null', '-'], input=y.T.astype('<f4').tobytes(), capture_output=True).stderr.decode(); return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1])
