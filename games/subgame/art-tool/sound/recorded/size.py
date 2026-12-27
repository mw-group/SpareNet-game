"""How big the game's sounds would be if every one of today's were replaced: python3 size.py [today's sfx folder] [sounds.ts]
Writes SIZE.md. The new recordings that exist are really encoded; what does not exist yet is counted by today's lengths, made longer by the
same factor as those that do exist."""
import collections, concurrent.futures as cf, glob, os, re, shutil, subprocess, sys, tempfile, wave
HERE = os.path.dirname(os.path.abspath(__file__)); L = os.path.join(HERE, 'listen'); SFX = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '../../../soulwork/assets/sfx'); LIST = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, '../../../soulwork/sounds.ts'); FF = shutil.which('ffmpeg') or '/opt/homebrew/bin/ffmpeg'
# What each kind is stored as. A step and what a foe does lie somewhere in the room anyway: one channel. His own blows and the music keep two.
AS = {'step': ('-ac', '1', '-ar', '44100', '-b:a', '64k'), 'foe': ('-ac', '1', '-ar', '44100', '-b:a', '64k'), 'own': ('-ar', '44100', '-b:a', '112k'), 'music': ('-ar', '44100', '-b:a', '112k'), 'air': ('-ac', '1', '-ar', '32000', '-b:a', '64k')}


def size(p, kind):
    with tempfile.NamedTemporaryFile(suffix='.mp3') as t: subprocess.run([FF, '-v', 'error', '-y', '-i', p, *AS[kind], '-c:a', 'libmp3lame', '-write_xing', '0', '-id3v2_version', '0', t.name], check=True, stdin=subprocess.DEVNULL); return os.path.getsize(t.name)


def seconds(p):
    if p.endswith('.wav'):
        with wave.open(p) as w: return w.getnframes() / w.getframerate()
    r = subprocess.run([os.path.join(os.path.dirname(FF), 'ffprobe'), '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout; return float(r)


if __name__ == '__main__':
    music = set(re.findall(r"^  '?([\w-]+)'?:", open(LIST).read().split('export const MUSIC')[1].split('};')[0], re.M)); mb = lambda b: b / 1e6
    pool = cf.ThreadPoolExecutor(8); files = sorted(glob.glob(os.path.join(SFX, '*.*'))); secs = dict(zip(files, pool.map(seconds, files))); stem = lambda p: os.path.basename(p).rsplit('.', 1)[0]
    kind = lambda p: 'music' if stem(p) in music else 'air' if secs[p] >= 6 else 'step' if re.match(r'(step|land)-?', stem(p)) else 'own' if re.match(r'(swing|hit|block|parry|riposte|roll|hurt|maul|pole|on-|flask|gear)', stem(p)) else 'foe'
    now = collections.defaultdict(lambda: [0, 0, 0.0])
    for p in files: q = now[kind(p)]; q[0] += 1; q[1] += os.path.getsize(p); q[2] += secs[p]
    new = {'step': glob.glob(os.path.join(L, 'new', 'step-*.wav')), 'own': [p for p in glob.glob(os.path.join(L, 'new', '*.wav')) if 'step-' not in p], 'music': [os.path.join(L, 'music', n + '.wav') for n in ('boss1', 'boss2', 'boss3', 'title')]}
    new['step'] = [p for p in new['step'] if '-wood-' not in p]   # one of the two versions of wood
    done = {k: (len(v), sum(pool.map(lambda p: size(p, k), v)), sum(map(seconds, v))) for k, v in new.items()}; rate = lambda k: done[k][1] / done[k][2]
    # today's steps are all replaced; own blows: as many as today, as long as the new ones are against the old; music: every piece 97 s; foes 1.4 times as long as today, three of what comes often
    longer = (done['own'][2] / done['own'][0]) / (now['own'][2] / now['own'][0])
    plan = {'step': (done['step'][0], done['step'][1]), 'own': (now['own'][0], now['own'][2] * max(1, longer) * rate('own')), 'music': (now['music'][0], now['music'][0] * 97 * rate('music')), 'foe': (now['foe'][0], now['foe'][2] * 1.4 * rate('step')), 'air': (now['air'][0], now['air'][2] * 8000)}
    name = {'step': '脚步、落地', 'own': '主角自己的（挥、砍、挡、滚、挨打、瓶子）', 'foe': '怪、机关、别的短声音', 'air': '环境声，一直循环', 'music': '音乐'}
    how = {'step': '新的已经全部混好，真的压过', 'own': '混好的 28 个真的压过，其余按今天的个数、长度放大 %.1f 倍算' % max(1, longer), 'foe': '还没有混，按今天的长度放长四成算', 'air': '还没有换，只算改存法', 'music': '混好的 4 段真的压过，其余按每段 97 秒算'}
    fmt = {'step': '单声道 64 kbps', 'own': '双声道 112 kbps', 'foe': '单声道 64 kbps', 'air': '单声道 64 kbps', 'music': '双声道 112 kbps'}
    o = ['# 全部换掉以后有多大', '', '由 `size.py` 量出来。上限是今天的大小，新的不许更大。', '', '| | 今天 | | 换掉以后 | | 存成 | 怎么算的 |', '|---|---|---|---|---|---|---|'] + [f'| {name[k]} | {now[k][0]} 个 | {mb(now[k][1]):.1f} MB | {plan[k][0]} 个 | {mb(plan[k][1]):.1f} MB | {fmt[k]} | {how[k]} |' for k in name]
    a, b = sum(q[1] for q in now.values()), sum(q[1] for q in plan.values()); o += [f'| **一共** | {len(files)} 个 | **{mb(a):.1f} MB** | {sum(q[0] for q in plan.values())} 个 | **{mb(b):.1f} MB** | | |', '']
    per = {}
    for p in new['step']: per.setdefault(re.match(r'step-(\w+?)-', os.path.basename(p))[1], []).append(p)
    kb = {g: sum(pool.map(lambda p: size(p, 'step'), v)) / 1000 for g, v in per.items()}
    import ground
    areas = {'gate': '门外盘', 'field': '落物原', 'pillar': '大柱', 'street': '早秤街', 'foundry': '冷铸坊', 'low': '低盘', 'high': '高盘', 'chain': '吊链', 'mud': '泥床', 'beam': '大梁'}; looks = {'gate': 'mud rock roof stone planks steps tiles pan wood', 'field': 'earth stone roof mat wood cord steps junk planks plaster mud', 'pillar': 'tiles roof cord stone steps ledge wood planks beam', 'street': 'tiles roof street tread planks house pan slide', 'foundry': 'roof lead stone slide ledge steps planks', 'low': 'stone roof planks steps ledge lead', 'high': 'stone roof worn planks steps ledge', 'chain': 'wood roof ironstairs planks iron felt straw bright', 'mud': 'grass earth water stone lead mud', 'beam': 'roof planks stone steps paper pan iron ironstairs worn'}
    alias = {'wood': 'wood2'}; o += ['## 脚步按片取', '', '一种地面是走、跑、背重各 8 个。进哪一片只取那一片有的地面，出去就放掉。', '', '| 片 | 地面 | 要取 |', '|---|---|---|']; G = ground.GROUND
    for a_, n in areas.items():
        gs = list(dict.fromkeys(G.get(a_, {}).get(l) or G[''][l] for l in looks[a_].split())); o.append(f'| {n} | {"、".join(gs)} | {sum(kb[alias.get(g, g)] for g in gs):.0f} KB |')
    open(os.path.join(HERE, 'SIZE.md'), 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
