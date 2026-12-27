"""Makes what the listening page needs beside the new sounds: the game's present sounds, copied, and one stretch of walking and fighting,
once with the present sounds as loud as the game plays them and once with the new ones, both at the same moments.

    python3 listen.py [game's sfx folder]      after mix.py; writes listen/old, listen/scene-old.wav, listen/scene-new.wav, listen/list.json"""
import glob, json, os, shutil, subprocess, sys, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); L = os.path.join(HERE, 'listen'); SFX = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '../../../soulwork/assets/sfx'); SR = 44100; FF = shutil.which('ffmpeg') or '/opt/homebrew/bin/ffmpeg'
num = lambda p: int(''.join(c for c in os.path.basename(p).split('.')[0] if c.isdigit()) or 0)
fam = lambda folder, n: [os.path.basename(p) for p in sorted((p for e in ('wav', 'mp3') for p in glob.glob(os.path.join(folder, f'{n}[0-9]*.{e}'))), key=num)]
# (key, new sound, present sound, loudness the game gives the present one: soulwork/sound/ear.ts)
LIST = [(f'{g}-{w}', f'step-{g}-{w}', o, 0.6 if w == 'run' else 0.38) for g, o in (('stone', 'step-stone'), ('mud', 'step-earth'), ('wood', 'step-wood')) for w in ('walk', 'run', 'laden')]
LIST += [('swing', 'swing', 'swing', 0.8), ('swing-heavy', 'swing-heavy', 'swing-heavy', 1), ('hit', 'hit', 'hit', 1), ('hit-heavy', 'hit-heavy', 'hit-heavy', 1), ('block', 'block', 'block', 1), ('parry', 'parry', 'parry', 1), ('roll', 'roll', 'roll', 0.9), ('hurt', 'hurt', 'hurt', 0.85), ('falls', 'falls', 'foe-down', 1)]
# Grounds the page has beside them, not heard in the stretch: what the game plays on such a floor today. `wood2` is held against the first new wood, not against the game's.
MORE = [(f'{g}-{w}', f'step-{g}-{w}', o, 0.6 if w == 'run' else 0.38) for g, o in (('earth', 'step-earth'), ('water', 'step-water'), ('grass', 'step-grass'), ('straw', 'step-straw'), ('felt', 'step-felt'), ('junk', 'step-junk'), ('iron', 'step-iron'), ('link', 'step-link'), ('lead', 'lead-step'), ('chalk', 'step-wood'), ('slate', 'step-wood'), ('paper', 'step-stone'), ('rope', 'step-stone')) for w in ('walk', 'run', 'laden')]
# Set by hand in the rhythm the game's own rules gave for a walk and a fight: steps 0.6 s walking, 0.27 jogging, 0.21 running; a blow lands 0.19 s after its swing starts.
T = []; t = 0.3
def go(kind, n, gap):
    global t
    for _ in range(n): T.append((round(t, 3), kind)); t += gap
def at(d, kind):
    global t
    t += d; T.append((round(t, 3), kind))
go('stone-walk', 6, 0.61); go('wood-walk', 5, 0.6); go('mud-walk', 5, 0.62); go('mud-run', 5, 0.24); go('stone-run', 7, 0.225); t += 0.25
at(0, 'swing'); at(0.19, 'hit'); at(0.55, 'swing'); at(0.19, 'hit'); at(0.8, 'block'); at(0.5, 'stone-walk'); at(0.5, 'roll'); at(1.15, 'swing-heavy'); at(0.21, 'hit-heavy')
at(1.0, 'hurt'); at(0.55, 'stone-run'); at(0.24, 'stone-run'); at(0.9, 'parry'); at(0.85, 'swing-heavy'); at(0.21, 'hit-heavy'); at(0.3, 'falls'); t += 2.0; go('stone-laden', 5, 0.72)
if __name__ == '__main__':
    os.makedirs(os.path.join(L, 'old'), exist_ok=True); rng = np.random.default_rng(3); rows = {}
    for k, n, o, v in LIST:
        new, old = fam(os.path.join(L, 'new'), n), fam(SFX, o); assert new and old, k; rows[k] = dict(new=new, old=old, v=v)
    rows['gear'] = dict(new=[], old=fam(SFX, 'gear'), v=0.35)
    for k, n, o, v in MORE:
        new, old = fam(os.path.join(L, 'new'), n), fam(SFX, o)
        if new: assert old, k; rows[k] = dict(new=new, old=old, v=v)
    for w in ('walk', 'run', 'laden'):
        new, old = (fam(os.path.join(L, 'new'), f'step-{g}-{w}') for g in ('wood2', 'wood'))
        if new: rows[f'wood2-{w}'] = dict(new=new, old=[f'../new/{f}' for f in old], v=1, plain=True)   # plain: without the game's extra rattle
    for r in rows.values():
        for f in r['old']:
            if '/' not in f: shutil.copyfile(os.path.join(SFX, f), os.path.join(L, 'old', f))
    pcm = lambda p: np.frombuffer(subprocess.run([FF, '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, '<f4').reshape(-1, 2).astype(float)
    whole = {}
    for side in ('old', 'new'):
        x = np.zeros((int((T[-1][0] + 2) * SR), 2)); bag = {}
        for i, (at_, k) in enumerate(T):
            for key in [k] + (['gear'] if side == 'old' and k.endswith('laden') and i % 2 else []):
                q = bag.setdefault(key, [])
                if not q: q += [str(f) for f in rng.permutation(rows[key][side])]
                y = pcm(os.path.join(L, side, q.pop())) * (rows[key]['v'] if side == 'old' else 1)
                s = int(at_ * SR); y = y[:len(x) - s]; x[s:s + len(y)] += y
        whole[side] = x
    down = min(1, 0.97 / max(np.abs(x).max() for x in whole.values()))   # both by the same, so the comparison stays honest
    for side, x in whole.items():
        with wave.open(os.path.join(L, f'scene-{side}.wav'), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x * down, -1, 1) * 32767).astype('<i2').tobytes())
    json.dump(dict(rows=rows, scene=T, seconds=round(len(x) / SR, 2), down=round(float(down), 3)), open(os.path.join(L, 'list.json'), 'w'), indent=1); print(len(T), 'moments,', round(len(x) / SR, 1), 's, both turned down by', round(float(down), 3))
