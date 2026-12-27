"""Puts the sounds made of real recordings into the game, or takes them out again.

    python3 swap.py make            makes what is not there yet (remake.py, loops.py) into made/; run `node ../../heavy.mjs` around it
    python3 swap.py sizes           how big the game's sounds are now, by kind
    python3 swap.py new <batch>     batch: body (his steps and blows, all foes), world (all the rest that is no music), or names of families
    python3 swap.py music <pieces>  pieces of score.py, e.g. boss1 boss2 boss3 title; `old music` or `old <piece>` takes them out
    python3 swap.py old [batch]     everything back as it was before

A family is a name of ear.ts with all its variants. Each new family is as loud as the one it replaces, so no volume in ear.ts has to change.
What was replaced by what stands in swap.json; the old files come back out of git, from the commit named there."""
import concurrent.futures as cf, glob, json, os, re, statistics, subprocess, sys, tempfile
import numpy as np
import mix, palette, remake as R
HERE = os.path.dirname(os.path.abspath(__file__)); GAME = os.path.normpath(os.path.join(HERE, '../../../soulwork')); SFX = os.path.join(GAME, 'assets/sfx'); LIST = os.path.join(GAME, 'sounds.ts'); NEW = os.path.join(HERE, 'listen/new'); MADE = os.path.join(HERE, 'made'); BOOK = os.path.join(HERE, 'swap.json'); FF = mix.FF
FOE = ('-ac', '1', '-ar', '44100', '-b:a', '64k'); OWN = ('-ac', '2', '-ar', '44100', '-b:a', '112k')
# family -> (recorded files, how many, stored as)
BODY = {'swing': ('swing', 6, OWN), 'swing-heavy': ('swing-heavy', 4, OWN), 'hit': ('hit', 6, OWN), 'hit-heavy': ('hit-heavy', 4, OWN), 'block': ('block', 4, OWN), 'parry': ('parry', 3, OWN), 'roll': ('roll', 3, OWN), 'hurt': ('hurt', 4, OWN), 'foe-down': ('falls', 3, FOE),
        'gate-step': ('sw-step', 4, FOE), 'gate-swipe': ('sw-swipe', 3, FOE), 'gate-slam': ('sw-slam', 3, FOE), 'gate-spill': ('sw-spill', 3, FOE), 'gate-drift': ('sw-drift', 3, FOE), 'gate-dies': ('sw-dies', 1, FOE), 'gate-voice': ('sw-full sw-empty', 4, FOE), 'slap': ('sw-slap', 3, FOE), 'slap-last': ('sw-slap-last', 1, FOE),
        **{n: ('sw-' + n, k, FOE) for n, k in (('belly-windup', 1), ('stamp-windup', 1), ('spew-windup', 1), ('gulp-windup', 1), ('swoop-windup', 2), ('slap-windup', 3), ('billow-windup', 1), ('drop-windup', 1))}, 'lead-step': ('step-lead-walk', 6, FOE)}
# ground -> which of today's floors it is as loud as. At a run and laden there are other steps than at a walk.
FLOORS = {'stone': 'stone', 'earth': 'earth', 'wood': 'wood', 'water': 'water', 'iron': 'iron', 'junk': 'junk', 'link': 'link', 'felt': 'felt', 'straw': 'straw', 'grass': 'grass', 'mud': 'earth', 'rope': 'earth', 'slate': 'stone', 'chalk': 'stone', 'paper': 'earth'}; LIKE = {}
for f, like in FLOORS.items():
    for gait, n in ('walk', 6), ('run', 6), ('laden', 4): name = f'step-{f}' + ('' if gait == 'walk' else '-' + gait); BODY[name] = (f"step-{'wood2' if f == 'wood' else f}-{gait}", n, FOE); LIKE[name] = 'step-' + like
# What is heard many times within a few seconds has more variants than it had: each further one is made after the envelope of one of the old ones, out of other recordings.
MORE = {'drop-fall': 3, 'drop-loose': 3, 'rummage-runs': 6, 'knot-walks': 4, 'hung-slides': 5, 'weigh-walks': 5}
NOTE = '// Since then real recordings have taken the place of most of them: art-tool/sound/recorded/swap.py (`new`, `old`, `sizes`). Run install.mjs only after `swap.py old`.\n'
fam = lambda n: re.sub(r'\d+$', '', n)


def table(s): return re.findall(r"^  '?([\w-]+)'?: '(sfx/[^']+)',$", s.split('export const MUSIC')[0], re.M)


def families(s):
    """Today's families in the list: name -> [(sound, file)]. `shelf-1` and its like are names of their own."""
    several = set(re.findall(r"'([\w-]+)': \d+", s[s.index('const SEVERAL'):].split('\n')[0])); o = {}
    for n, f in table(s): o.setdefault(fam(n) if fam(n) in several else n, []).append((n, f))
    return o


def write(s, name, files, after=None):
    """Puts a family into the list with these files, or takes it out (none)."""
    line = lambda n, f: f"  {n if re.fullmatch('[a-zA-Z]+[0-9]*', n) else chr(39) + n + chr(39)}: '{f}',\n"; old = families(s).get(name); block = ''.join(line(*q) for q in files)
    if old:
        first = line(*old[0]); assert s.count(first) == 1, first; s = s.replace(first, '\0', 1)
        for q in old[1:]: assert s.count(line(*q)) == 1, q; s = s.replace(line(*q), '', 1)
        s = s.replace('\0', block, 1)
    elif files: a = line(*families(s)[after][-1]); assert s.count(a) == 1; s = s.replace(a, a + block, 1)
    head = s.index('const SEVERAL'); end = s.index('\n', head); t = s[head:end]; pat = re.compile(rf"(, )?'{re.escape(name)}': \d+"); many = len(files) > 1
    if pat.search(t): t = pat.sub(lambda m: (m[1] or '') + f"'{name}': {len(files)}" if many else '', t, count=1).replace('{ , ', '{ ')
    elif many: t = t.replace(' };', f", '{name}': {len(files)} }};")
    return s[:head] + t + s[end:]


def sources(name):
    """The recorded files of a family and how they are stored."""
    if name in BODY: src, n, how = BODY[name]; l = [p for q in src.split() for p in sorted(glob.glob(os.path.join(NEW, q + '[0-9].wav')) + glob.glob(os.path.join(NEW, q + '.wav')))][:n]; return l, how, True
    if name in MORE: return [os.path.join(MADE, f'{name}{i + 1}.wav') for i in range(MORE[name])], FOE, False
    l = sorted((p for p in glob.glob(os.path.join(MADE, '*.wav')) if os.path.basename(p)[:-4] in NAMES.get(name, ())), key=lambda p: os.path.basename(p)); return l, FOE, False


def encode(q):
    src, out, how, gain = q
    if out.endswith('.wav'): return subprocess.run(['cp', src, out], check=True) and 0
    # The header with the exact beginning and length (xing) keeps the sound from starting 25 ms late.
    af = f'volume={gain:.5f},alimiter=limit=0.95:attack=1:release=30:level=0'; subprocess.run([FF, '-v', 'error', '-y', '-i', src, '-af', af, *how, '-c:a', 'libmp3lame', '-write_xing', '1', '-id3v2_version', '0', '-map_metadata', '-1', '-fflags', '+bitexact', out], check=True, stdin=subprocess.DEVNULL)


def lufs(p): return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', subprocess.run([FF, '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True, stdin=subprocess.DEVNULL).stderr)[-1])


def tunes(names):
    """Music: the file changes, its name stays. As loud as the piece it replaces, out of listen/music (score.py)."""
    b = book(); b['before'] = b['before'] or git('rev-parse', 'HEAD').decode().strip()
    for n in names:
        src = os.path.join(HERE, 'listen/music', n + '.wav'); to = os.path.join(SFX, n + '.mp3'); like = b.setdefault('music', {}).get(n)
        if like is None: like = lufs(to)
        encode((src, to, ('-ac', '2', '-ar', '44100', '-b:a', '96k'), 10 ** ((like - lufs(src)) / 20))); b['music'][n] = like; print(n, like, 'LUFS, now', lufs(to))
    store(b)


def loudness(p): return R.loud(R.read(p))
git = lambda *a: subprocess.run(['git', '-C', GAME, *a], capture_output=True, check=True).stdout
book = lambda: json.load(open(BOOK)) if os.path.exists(BOOK) else {'before': '', 'families': {}}
def store(b): json.dump(b, open(BOOK, 'w'), indent=0, ensure_ascii=False)


def new(which):
    global NAMES
    import loops
    s = open(LIST).read(); now = families(s); NAMES = {k: [n for n, _ in v] for k, v in now.items()}; b = book(); done = b['families']; b['before'] = b['before'] or git('rev-parse', 'HEAD').decode().strip(); foes_ = set(palette.FOES)
    body = [n for n in list(BODY) + [n for n in now if n in foes_ or fam(n) in foes_]]; world = [n for n in now if n not in body]; todo = [n for n in dict.fromkeys(body if which == ['body'] else world if which == ['world'] else which) if n not in done]; jobs = []; plan = []; pool = cf.ThreadPoolExecutor(4)
    dirty = git('status', '--porcelain', '--', 'assets/sfx').decode(); assert not dirty or done, 'something in assets/sfx is not committed:\n' + dirty[:300]
    for name in todo:
        src, how, level = sources(name); had = now.get(name, [])
        if not src or not level and len(src) != MORE.get(name, len(had)): print('nothing recorded for', name); continue
        gain = 1
        if level: like = done.get(LIKE.get(name, name), {}).get('loud') or statistics.median(pool.map(loudness, [os.path.join(GAME, 'assets', f) for _, f in now[LIKE.get(name, name)]])); gain = like / statistics.median(pool.map(loudness, src))
        else: like = 0
        ext = '.wav' if name in loops.LOOPS else '.mp3'; files = [((n := name + (str(i + 1) if len(src) > 1 else '')), f'sfx/{n}{ext}') for i in range(len(src))]; plan.append((name, had, files, like)); jobs += [(p, f, how, gain) for p, (_, f) in zip(src, files)]
    with tempfile.TemporaryDirectory() as t:
        os.makedirs(os.path.join(t, 'sfx')); list(pool.map(encode, [(p, os.path.join(t, f), how, g) for p, f, how, g in jobs]))   # all of them first, then the change in one go
        for name, had, files, like in plan:
            for _, f in had: os.remove(os.path.join(GAME, 'assets', f))
            for _, f in files: subprocess.run(['cp', os.path.join(t, f), os.path.join(GAME, 'assets', f)], check=True)
            s = write(s, name, files, None if had else LIKE[name]); done[name] = {'old': had, 'new': files, 'loud': like}
    if NOTE not in s: s = s.replace('import type', NOTE + 'import type', 1)
    open(LIST, 'w').write(s); store(b); print(len(plan), 'families,', len(jobs), 'files')


def old(which):
    s = open(LIST).read(); b = book(); done = b['families']; foes_ = set(palette.FOES); body = lambda n: n in BODY or n in foes_ or fam(n) in foes_; todo = [n for n in done if not which or n in which or which == ['body'] and body(n) or which == ['world'] and not body(n)]
    for name in reversed(todo):
        q = done.pop(name)
        for _, f in q['new']: os.remove(os.path.join(GAME, 'assets', f))
        for _, f in q['old']: open(os.path.join(GAME, 'assets', f), 'wb').write(git('show', f"{b['before']}:./assets/{f}"))
        s = write(s, name, [tuple(x) for x in q['old']])
    open(LIST, 'w').write(s if done else s.replace(NOTE, ''))
    for n in [n for n in b.get('music', {}) if not which or n in which or which == ['music']]: del b['music'][n]; open(os.path.join(SFX, n + '.mp3'), 'wb').write(git('show', f"{b['before']}:./assets/sfx/{n}.mp3")); print(n, 'back')
    if not done and not b.get('music'): os.remove(BOOK)
    else: store(b)
    print(len(todo), 'families back')


def sizes():
    s = open(LIST).read(); music = re.findall(r"'(sfx/[^']+)'", s.split('export const MUSIC')[1].split('};')[0]); done = {f for q in book()['families'].values() for _, f in q['new']}; all_ = [f for _, f in table(s)]; size = lambda l: (len(l), sum(os.path.getsize(os.path.join(GAME, 'assets', f)) for f in l) / 1e6)
    there = {'sfx/' + f for f in os.listdir(SFX)}; assert there == set(all_ + music), there ^ set(all_ + music)
    for n, l in ('new, steps', [f for f in done if 'step-' in f]), ('new, the rest', [f for f in done if 'step-' not in f and f.endswith('.mp3')]), ('new, without end', [f for f in done if f.endswith('.wav')]), ('as before', [f for f in all_ if f not in done]), ('music', music), ('together', all_ + music): print(f'{n:18} {size(l)[0]:5} files {size(l)[1]:6.2f} MB')


if __name__ == '__main__':
    what, *rest = sys.argv[1:] or ['sizes']
    if what == 'make':
        # Today's files as they were before the first swap, whatever is in the game now.
        t = os.path.join(HERE, 'made/.before'); os.makedirs(t, exist_ok=True); at_ = book()['before'] or 'HEAD'
        there = [os.path.basename(l) for l in git('ls-tree', '--name-only', at_, './assets/sfx/').decode().split()]
        for l in there: open(os.path.join(t, l), 'wb').write(git('show', f'{at_}:./assets/sfx/{l}'))
        for n, k in MORE.items():
            had = sorted(l for l in there if re.fullmatch(re.escape(n) + r'\d*\.\w+', l)); more = [f'{n}{i + 1}{os.path.splitext(had[0])[1]}' for i in range(k)]
            for i, l in enumerate(more):
                if l not in had: open(os.path.join(t, l), 'wb').write(open(os.path.join(t, had[i % len(had)]), 'rb').read())
        for p in 'remake.py', 'loops.py': subprocess.run([sys.executable, os.path.join(HERE, p), t, MADE, *rest], check=True)
    elif what == 'music': tunes(rest)
    elif what == 'new': new(rest or ['body'])
    elif what == 'old': old(rest)
    else: sizes()
