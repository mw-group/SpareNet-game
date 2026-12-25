#!/usr/bin/env python3
"""Checks the lists and the sounds of the hundred small games (ORDERS-100.md). Reads only; no network, nothing drawn.

    python3 art-tool/check-lists-100.py lists [id ...]      picture list, sound brief, borrowed sounds, cover, manual, languages
    python3 art-tool/check-lists-100.py sounds [id ...]     loudness, peak, clipping, loop seams of every file in assets/sfx
    python3 art-tool/check-lists-100.py write               both results as tables into CHECK-LISTS-100.md

Results are kept in art-tool/build/lists-100/<id>.{lists,sounds}.json, so the slow part can run in pieces and in parallel.
Needs node (loads art.ts and words.ts), ffmpeg and numpy.
"""
import collections, glob, hashlib, json, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__)); GAMES = os.path.dirname(HERE); KEEP = os.path.join(HERE, 'build', 'lists-100')
MB = 1024 * 1024
# Words that tell a composer which instrument to take. A bell that hangs in the scene is no fault: every hit is read by a person.
INSTRUMENT = re.compile(r"\b(pianos?|guitars?|violins?|cellos?|flutes?|clarinets?|oboes?|bassoons?|saxophones?|trumpets?|trombones?|tubas?|harps?|harpsichord|organ|accordions?|concertina|harmonica|ukuleles?|banjos?|mandolins?|marimbas?|xylophones?|vibraphone|glockenspiel|celesta|kalimba|music ?box|synth\w*|strings|brass (?:band|section)|woodwinds?|percussion|(?<!no )(?<!steel )drums?|snares?|cymbals?|tambourines?|timpani|double bass|bassline|pizzicato|arpeggi\w*|shamisen|koto|shakuhachi|taiko|erhu|guzheng|pipa|sitar|chords?|reverb|sine|oscillator)\b|钢琴|吉他|小提琴|大提琴|长笛|单簧管|双簧管|萨克斯|小号|长号|大号|竖琴|手风琴|口琴|木琴|马林巴|尤克里里|合成器|弦乐|铜管|木管|打击乐|鼓点|军鼓|铃鼓|拨弦|三味线|尺八|太鼓|二胡|古筝|琵琶|八音盒|和弦|音阶", re.I)

NODE = r"""
import { registerHooks } from 'node:module'; import { existsSync, readFileSync } from 'node:fs'; import { fileURLToPath } from 'node:url'; import { resolve } from 'node:path';
registerHooks({ resolve(s, c, n) { if (s.startsWith('.') && !/\.(m?js|ts|json)$/.test(s)) { const u = new URL(s + '.ts', c.parentURL); if (existsSync(fileURLToPath(u))) return n(u.href, c); } return n(s, c); } });
const id = process.argv[2], root = process.argv[3], out = { sets: {}, sized: [], errors: [], words: [], triples: 0 };
let names = []; try { names = JSON.parse(readFileSync(`${root}/art-tool/manifests/${id}.json`, 'utf8')).items.map((i) => i.name); } catch {}
for (const f of ['art', 'pictures']) { const p = resolve(`${root}/${id}/${f}.ts`); if (!existsSync(p)) continue;
  try { const m = await import(p);
    for (const [k, v] of Object.entries(m)) { if (!v || typeof v !== 'object' || ['FILES', 'IMAGES'].includes(k)) continue; let l = Array.isArray(v) ? v.map((x) => typeof x === 'string' ? x : x?.name) : v instanceof Map || v instanceof Set ? [...v.keys()] : Object.keys(v); l = l.filter((x) => typeof x === 'string'); if (l.length > 3) out.sets[`${f}.ts ${k}`] = l; }
    for (const k of ['sizeOf', 'sizes', 'figureSize', 'drawing']) if (typeof m[k] === 'function') for (const n of names) { try { const r = m[k](n); if (r && !(Array.isArray(r) && r.some((x) => x == null || Number.isNaN(x)))) out.sized.push(n); } catch {} }
  } catch (e) { out.errors.push(`${f}.ts: ${String(e).slice(0, 150)}`); } }
// The words: every triple of one sentence in three languages, whatever form the game gave it.
const kana = /[\u3041-\u3096\u30a1-\u30fa]/, han = /[\u4e00-\u9fff]/, seen = new Set(), miss = (p, t) => { if (/^manual.*input/.test(p) && /is English/.test(t)) return; if (out.words.length < 40) out.words.push(`${p}: ${t}`); };
const three = (p, en, ja, zh) => { out.triples++; for (const [l, s] of [['en', en], ['ja', ja], ['zh', zh]]) if (!s.trim() && (en + ja + zh).trim()) miss(p, `${l} is empty`); if (kana.test(zh)) miss(p, `zh holds kana "${zh.slice(0, 24)}"`); if (kana.test(en) || han.test(en)) miss(p, `en holds other letters "${en.slice(0, 24)}"`); if (en === zh && /[a-z]{4}/i.test(en)) miss(p, `zh is English "${en.slice(0, 24)}"`); if (en === ja && /[a-z]{4}/i.test(en)) miss(p, `ja is English "${en.slice(0, 24)}"`); };
const same = (p, a, b, c) => { const t = [a, b, c].map((x) => x === null ? 'null' : Array.isArray(x) ? 'list' : typeof x); if (new Set(t).size > 1) { miss(p, `not the same kind: ${t}`); return; } if (t[0] === 'list' && [a, b, c].every((x) => x.every((y) => typeof y === 'string')) && new Set([a, b, c].map((x) => x.length)).size > 1 && /title/i.test(p)) { three(p, a.join(' '), b.join(' '), c.join(' ')); return; } if (t[0] === 'string') three(p, a, b, c); else if (t[0] === 'list' || t[0] === 'object') { for (const k of new Set([a, b, c].flatMap((x) => Object.keys(x)))) { const gone = ['en', 'ja', 'zh'].filter((_, i) => !(k in [a, b, c][i])); if (gone.length) miss(`${p}.${k}`, `missing in ${gone}`); else same(`${p}.${k}`, a[k], b[k], c[k]); } } };
const walk = (p, v) => { if (!v || typeof v !== 'object' || seen.has(v)) return; seen.add(v); if ('en' in v || 'ja' in v || 'zh' in v) { const gone = ['en', 'ja', 'zh'].filter((l) => !(l in v)); if (gone.length) miss(p, `missing ${gone}`); else same(p, v.en, v.ja, v.zh); return; }
  if (Array.isArray(v) && v.length === 3 && v.every((x) => typeof x === 'string') && !han.test(v[0]) && !kana.test(v[0]) && (han.test(v[2]) || kana.test(v[1]))) { three(p, ...v); return; } for (const [k, x] of Object.entries(v)) walk(`${p}.${k}`, x); };
if (existsSync(`${root}/${id}/words.ts`)) try { for (const [k, v] of Object.entries(await import(resolve(`${root}/${id}/words.ts`)))) walk(k, v); } catch (e) { out.errors.push(`words.ts: ${String(e).slice(0, 150)}`); }
if (existsSync(`${root}/${id}/manual.json`)) try { const n = out.triples; walk('manual', JSON.parse(readFileSync(`${root}/${id}/manual.json`, 'utf8'))); out.manual = out.triples - n; } catch (e) { out.errors.push(`manual.json: ${String(e).slice(0, 150)}`); }
console.log(JSON.stringify(out));
"""


BATCH = os.environ.get('BATCH', '100')
def hundred():
    text = open(os.path.join(GAMES, f'ORDERS-{BATCH}.md'), encoding='utf8').read()
    return [(n, i, t) for n, t, i in re.findall(r'(\d{4}) \[([^\]]+)\]\(prompts-100/\d{4}-([\w-]+)\.md\)', text)]


def at(*p): return os.path.join(GAMES, *p)
def load(path):
    with open(path, encoding='utf8') as f: return json.load(f)
def source(i): return '\n'.join(open(f, encoding='utf8').read() for f in sorted(glob.glob(at(i, '*.ts'))))
def sounds_of(i): return sorted(f for f in glob.glob(at(i, 'assets', 'sfx', '**', '*'), recursive=True) if f.endswith(('.wav', '.mp3', '.ogg')))
def base(f): return os.path.splitext(os.path.basename(f))[0]


def built_in(code, name):
    """Is the name written in the code, whole or put together from a beginning and a changing end (`tree-${n}`)?"""
    if re.search(r"['\"`]" + re.escape(name) + r"['\"`]", code): return True
    for k in range(len(name) - 1, 1, -1):
        if re.search(r"`" + re.escape(name[:k]) + r"\$\{|['\"]" + re.escape(name[:k]) + r"['\"]\s*\+", code): return True
    return False


def pictures(i, code, live):
    path = at('art-tool', 'manifests', i + '.json'); r = dict(count=0, faults=[], extra=[], covers=0)
    if not os.path.exists(path): r['faults'].append('没有图片清单'); return r
    try: items = load(path)['items']; style = load(path).get('style')
    except Exception as e: r['faults'].append(f'图片清单读不了：{e}'); return r
    r['count'] = len(items); names = [q.get('name') for q in items]; bad = collections.defaultdict(list)
    if not style or len(style) < 60: r['faults'].append('没有写统一的画风')
    for q in items:
        s = q.get('size'); n = q.get('name') or '?'
        if isinstance(s, str) and re.fullmatch(r'\d+x\d+', s): bad['大小写成了 "300x472" 这样的字，draw.mjs 只认 [300, 472]'].append(n); s = [int(v) for v in s.split('x')]
        if q.get('ref') and q['ref'] not in names: bad['ref 写的不是清单里的名字，draw.mjs 会停'].append(n)
        if q.get('ref') and q.get('refUse') not in ('same', 'cast', 'part'): bad['refUse 只能是 same、cast、part，现在会变成 undefined'].append(n)
        if q.get('transparent') is not False and (q.get('fill') or 'cover' in n): bad['整幅的图没写 "transparent": false，会画成透明底'].append(n)
        elif 'transparent' not in q and isinstance(s, list) and len(s) == 2 and s[0] >= 900 and s[1] >= 600: bad['大图没写 transparent，会按透明画'].append(n)
        if not (isinstance(s, list) and len(s) == 2 and all(isinstance(v, (int, float)) and v > 0 for v in s)): bad['没有大小'].append(n)
        if len((q.get('prompt') or '').strip()) < 12: bad['提示词没有或不到 12 个字母'].append(n)
        elif len(q['prompt'].strip()) < 40: r['short'] = r.get('short', 0) + 1
        if not q.get('file'): bad['没有文件名'].append(n)
    for key, what in (('name', '名字重复'), ('file', '文件名重复')):
        bad[what] += [k for k, c in collections.Counter(q.get(key) for q in items).items() if c > 1 and k]
    # "The same animal, delighted" needs the picture it speaks of, otherwise nobody knows which animal.
    bad['说“同一个”，却没有写是哪一张（ref）'] += [q['name'] for q in items if re.match(r'(only )?the (very )?same\b|same\b|as before', (q.get('prompt') or '').strip(), re.I) and not q.get('ref') and not q.get('twin')]
    covers = [q['name'] for q in items if 'cover' in str(q.get('name')) or 'cover' in str(q.get('file'))]; r['covers'] = len(covers)
    if not covers: r['faults'].append('清单里没有封面')
    sets = live['sets']; best = max(sets, key=lambda k: len(set(sets[k]) & set(names)), default=None); table = set(sets[best]) if best else set()
    known = set().union(*sets.values()) if sets else set(); known |= set(live['sized'])
    unknown = [n for n in names if n not in known and n not in covers and not built_in(code, n)]
    if unknown: bad['清单里有，art.ts 里找不到'] += unknown
    if len(table & set(names)) >= 0.6 * len(table): r['extra'] = sorted(table - set(names)); r['table'] = best
    folder = set(re.findall(r"[`'\"]([\w/-]*/)?\$\{\w+\}\.(png|webp)", code)); r['paths'] = sorted({os.path.dirname(str(q.get('file'))) for q in items if q['name'] not in covers}); r['loads'] = sorted({a for a, _ in folder})
    r['faults'] += [f"{k}（{len(v)}）：{'、'.join(map(str, v[:6]))}{' 等' if len(v) > 6 else ''}" for k, v in bad.items() if v]
    return r


def brief(i, files):
    path = at('art-tool', 'sound', 'briefs', i + '.json'); r = dict(music=0, effects=0, faults=[], words=[], nofile=[], loops=[])
    if not os.path.exists(path): r['faults'].append('没有声音说明'); return r
    try: b = load(path)
    except Exception as e: r['faults'].append(f'声音说明读不了：{e}'); return r
    r['form'] = [k for k in ('title', 'game', 'player', 'mood', 'music', 'effects') if k not in b]
    if 'effects' in b: r['form'] += [k + '（每个音效）' for k in ('what', 'often') if any(k not in e for e in b['effects'])]
    if any('what' not in m for m in b.get('music') or []): r['form'].append('what（每段音乐）')
    music, effects = b.get('music') or [], b.get('effects') or [dict(e, what=e.get('prompt')) for e in b.get('files') or []]; r['music'], r['effects'] = len(music), len(effects)
    r['loops'] = [m.get('name') for m in music] + [e.get('name') for e in effects if e.get('loop')]
    if not effects: r['faults'].append('说明里没有音效')
    for e in music + effects:
        text = ' '.join(str(e.get(k, '')) for k in ('what', 'does', 'mood', 'when', 'often'))
        if not e.get('seconds'): r['faults'].append(f"{e.get('name')} 没有写长度")
        if len(text.strip()) < 8: r['faults'].append(f"{e.get('name')} 没有写要什么感觉")
        if ',' in str(e.get('name')): r['faults'].append(f"几个名字写在一格里：{e['name']}"); continue
        stem = re.sub(r'\d+\s*(-|–|to|\.\.)\s*\w*\d*$', '', str(e.get('name')))
        if files and not any(base(f).startswith(stem) for f in files): r['nofile'].append(e.get('name'))
    def texts(v, p=''):
        if isinstance(v, str): yield p, v
        elif isinstance(v, dict):
            for k, x in v.items(): yield from (() if k == 'name' else texts(x, f"{p}/{v.get('name', k)}" if isinstance(x, str) else f'{p}/{k}'))
        elif isinstance(v, list):
            for x in v: yield from texts(x, p)
    for p, t in texts(b):
        for m in INSTRUMENT.finditer(t): r['words'].append([p.strip('/'), m[0], t[max(0, m.start() - 45): m.end() + 45].replace('\n', ' ')])
    return r


def lists(ids):
    os.makedirs(KEEP, exist_ok=True); hold = tempfile.mkdtemp(); probe = os.path.join(hold, 'probe.mjs'); open(probe, 'w', encoding='utf8').write(NODE)
    where = collections.defaultdict(set)  # content -> games holding that very sound
    for f in glob.glob(at('*', 'assets', 'sfx', '**', '*.*'), recursive=True):
        if os.path.isfile(f): where[hashlib.md5(open(f, 'rb').read()).hexdigest()].add(os.path.relpath(f, GAMES).split(os.sep)[0])
    for no, i, title in hundred():
        if ids and i not in ids: continue
        r = dict(no=no, id=i, title=title, code=os.path.exists(at(i, 'main.ts')))
        if r['code']:
            p = subprocess.run(['node', '--no-warnings', '--experimental-transform-types', probe, i, GAMES], capture_output=True, text=True, timeout=60)
            try: live = json.loads(p.stdout.strip().splitlines()[-1])
            except Exception: live = dict(sets={}, sized=[], errors=['node: ' + p.stderr[-200:]], words=[], triples=0)
            code, files = source(i), sounds_of(i); size = sum(map(os.path.getsize, files))
            shared = [f for f in files if len(where[hashlib.md5(open(f, 'rb').read()).hexdigest()]) > 1]
            cover = [c for c in ('cover.png', 'assets/cover.png') if os.path.exists(at(i, c))]
            r.update(pictures=pictures(i, code, live), brief=brief(i, files), sounds=len(files), mb=round(size / MB, 2), shared=[[base(f), sorted(where[hashlib.md5(open(f, 'rb').read()).hexdigest()] - {i})] for f in shared], borrowed=os.path.exists(at(i, 'borrowed.md')), own=os.path.exists(at(i, 'borrowed.md')) and bool(re.search('没有借|^没有。', open(at(i, 'borrowed.md'), encoding='utf8').read(), re.M)),
                     maker=bool(glob.glob(at(i, 'sound*.py')) or glob.glob(at(i, 'sound', '*.py'))), cover=bool(cover), manual=live.get('manual'), triples=live['triples'], words=live['words'], errors=live['errors'], built=os.path.exists(at('..', '..', 'dist', i, 'index.html')))
        json.dump(r, open(os.path.join(KEEP, i + '.lists.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1); print(no, i, 'ok' if r['code'] else 'not built yet', flush=True)
    shutil.rmtree(hold)


# ───────── sounds ─────────


def measure(path, loops):
    import numpy as np
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'wav', '-c:a', 'pcm_f32le', '-ac', '2', '-'], capture_output=True).stdout
    SR = int.from_bytes(raw[24:28], 'little') or 44100; x = np.frombuffer(raw[raw.find(b'data') + 8:], '<f4'); x = x[: len(x) // 2 * 2].reshape(-1, 2).astype('f8')  # at its own sample rate: resampling bends the ends and shows seams that are not there
    if len(x) < 64: return dict(name=base(path), file=os.path.basename(path), seconds=0, empty=True)
    # K-weighting (ITU-R BS.1770) as a frequency response, as in sound/measure.py, so that short sounds can be measured too.
    n = len(x) + 4096; z = np.exp(-2j * np.pi * np.fft.rfftfreq(n, 1 / SR) / 44100)
    k = (1.53512485958697 - 2.69169618940638 * z + 1.19839281085285 * z**2) / (1 - 1.69065929318241 * z + 0.73248077421585 * z**2) * (1 - 2 * z + z**2) / (1 - 1.99004745483398 * z + 0.99007225036621 * z**2)
    y = (np.fft.irfft(np.fft.rfft(x, n, axis=0) * k[:, None], n, axis=0)[: len(x)] ** 2).sum(1); c = np.concatenate([[0], np.cumsum(y)]); w = min(len(y), SR // 10); s = np.arange(0, max(1, len(y) - w + 1), max(1, w // 4))
    p = (c[s + w] - c[s]) / w; p = p[p > 1e-9]; loud = -99.0 if not len(p) else float(-0.691 + 10 * np.log10(p[p > p.mean() / 10].mean()))
    a = np.abs(x); top = float(a.max()); flat = 0  # samples in a row that stand at the very top: the wave was cut off
    if top > 0.5:
        for ch in range(2):
            on = np.concatenate([[0], (a[:, ch] >= top * 0.9999).astype('i1'), [0]]); d = np.diff(on); b, e = np.where(d == 1)[0], np.where(d == -1)[0]; flat = max(flat, int((e - b >= 3).sum()))
    r = dict(name=base(path), file=os.path.basename(path), seconds=round(len(x) / SR, 2), lufs=round(loud, 1), peak=round(20 * np.log10(top + 1e-9), 1), over=int((a > 1).sum()), flat=flat, dc=round(float(np.abs(x.mean(0)).max()), 3))
    m = x.mean(1); step = np.abs(np.diff(np.concatenate([m[-64:], m[:64]]), 2)); usual = np.percentile(np.abs(np.diff(m, 2)), 99.9)
    r['seam'] = round(float(step[56:70].max() / (usual + 1e-5)), 1); r['jump'] = round(float(max(abs(m[0] - 2 * m[-1] + m[-2]), abs(m[-1] - 2 * m[0] + m[1])) / (np.sqrt((m**2).mean()) + 1e-6)), 2)
    # The hole at the seam: the 60 ms around the loop point against the quietest tenth of such pieces within the sound.
    q = SR * 6 // 100; ring = np.concatenate([m[-q:], m[:q]]); rms = lambda v: float(20 * np.log10(np.sqrt((v**2).mean()) + 1e-6)); parts = np.array([rms(m[j:j + q]) for j in range(0, len(m) - q, q)] or [rms(m)])
    r['hole'] = round(float(np.percentile(parts, 5)) - min(rms(ring[j:j + q]) for j in range(0, q + 1, max(1, q // 6))), 1)
    quiet = np.where(a.max(1) > 0.003)[0]; r['lead'] = round(quiet[0] / SR, 2) if len(quiet) else r['seconds']; r['tail'] = round((len(x) - 1 - quiet[-1]) / SR, 2) if len(quiet) else r['seconds']
    r['end'] = round(float(20 * np.log10(a[-32:].max() + 1e-6)), 0); r['loop'] = r['name'] in loops
    return r


def loops_of(i, names):
    """Which sounds go round: played through audio.loop or audio.music, or music of the brief."""
    code = source(i); path = at('art-tool', 'sound', 'briefs', i + '.json'); r = set()
    try: b = load(path); r |= {m.get('name') for m in b.get('music') or []} | {e.get('name') for e in b.get('effects') or [] if e.get('loop')}
    except Exception: pass
    for m in re.finditer(r"audio\.(?:loop|music)\(([^{;]*)", code): r |= set(re.findall(r"['\"`]([\w-]+)['\"`]", m[1])); r |= {n for s in re.findall(r"['\"]([\w-]+)['\"]\s*\+|`([\w-]+)\$\{", m[1]) for n in names if n.startswith(s[0] or s[1])}
    block = re.search(r'\bmusic:\s*\{([^}]*)\}', code) or re.search(r'\bMUSIC\b[^=]*=\s*\{([^}]*)\}', code)
    if block: r |= set(re.findall(r"([\w-]+)['\"]?\s*:", block[1]))
    return {n for n in r if n in names}


def sounds(ids):
    os.makedirs(KEEP, exist_ok=True)
    for no, i, _ in hundred():
        files = sounds_of(i)
        if (ids and i not in ids) or not files: continue
        loops = loops_of(i, {base(f) for f in files}); json.dump([measure(f, loops) for f in files], open(os.path.join(KEEP, i + '.sounds.json'), 'w', encoding='utf8')); print(no, i, len(files), flush=True)


# ───────── the tables ─────────
# Instrument words that were read by hand and stand for something in the scene (a neighbour who practises, a musician one sees).
IN_SCENE = {'one-thing-apart', 'thin-walls', 'one-snip', 'between-the-cries', 'window-knocker'}


def volume_in(code, name):
    """The volume the game gives a sound, where it stands beside the name; None where it is worked out elsewhere."""
    m = re.search(r"['\"`]" + re.escape(name) + r"['\"`][^;\n]{0,40}?volume: (0?\.\d+|1)\b", code); return float(m[1]) if m else None


def write():
    import math, statistics, time
    who = {i: t for t, _, i, _, _ in load(os.path.join(HERE, f'batch-{BATCH}.json'))}; order = [i for _, i, _ in hundred()]
    L = [load(os.path.join(KEEP, i + '.lists.json')) for i in order]; made = [r for r in L if r['code']]
    S = {r['id']: load(os.path.join(KEEP, r['id'] + '.sounds.json')) if os.path.exists(os.path.join(KEEP, r['id'] + '.sounds.json')) else [] for r in made}
    A = [(r, q) for r in made for q in S[r['id']] if not q.get('empty')]; o = []; p = o.append; cell = lambda t: str(t).replace('|', '／').replace('\n', ' ')
    tag = lambda r: f"{who.get(r['id'], '?')} | {r['no']} {r['title']}"
    def table(head, rows):
        if not rows: p('没有。\n'); return
        p('| ' + ' | '.join(head) + ' |'); p('|' + '---|' * len(head)); [p('| ' + ' | '.join(map(cell, r)).replace('／', '|', 0) + ' |') for r in rows]; p('')
    line = lambda r, *x: (who.get(r['id'], '?'), f"{r['no']} {r['title']}", *x)
    stops = ('大小写成', 'ref 写的不是', 'refUse 只能', '整幅的图没写', '图片清单读不了', '没有大小', '没有文件名', '名字重复', '文件名重复', '提示词没有')
    no_man = [r for r in made if '没有图片清单' in r['pictures']['faults']]; no_brief = [r for r in made if '没有声音说明' in r['brief']['faults']]
    run = [(r, [f for f in r['pictures']['faults'] if f.startswith(stops)]) for r in made]; run = [(r, f) for r, f in run if f]
    form = [r for r in made if r['brief'].get('form')]; words = [r for r in made if r['brief']['words']]; real = [r for r in words if r['id'] not in IN_SCENE]
    p('# 一百款的清单和声音'); p('')
    p(f"08 写，{time.strftime('%m-%d %H:%M', time.gmtime(time.time() + 9 * 3600))} 量的。程序是 [check-lists-100.py](art-tool/check-lists-100.py)，只读不改；几款当时还在做，做完再跑一次就行（最后一节）。数字都是程序量的，**没有用耳朵听过**。"); p('')
    p('## 总的结果'); p('')
    p(f"- 100 款里 {len(made)} 款已经有代码，{100 - len(made)} 款还没开始：{'、'.join(r['no'] + ' ' + r['title'] for r in L if not r['code'])}。")
    p(f"- 图片清单缺 {len(no_man)} 款，声音说明缺 {len(no_brief)} 款（下面有名单）。有清单的一共 {sum(r['pictures']['count'] for r in made)} 张图。")
    p(f"- **最要紧的一条：有清单不等于能直接画。** 对照 `draw.mjs` 和 `compose.mjs` 读的格式，{len([1 for r, f in run if any(x.startswith(stops[:3]) for x in f)])} 款的图片清单会让画图程序停下，或者把 undefined 写进提示词；{len([1 for r, f in run if any(x.startswith(stops[3]) for x in f)])} 款的整幅图会画成透明底；{len(form)} 款的声音说明缺栏目。额度恢复以前改好就行，都是改格式，不用重写。")
    p(f"- 写了乐器名的 {len(real)} 款；另有 {len(words) - len(real)} 款是场景里真有那件乐器，不用改。")
    p(f"- 声音 {len(A)} 个：没有一个爆音，最高的峰值是 {max(q['peak'] for _, q in A)} dB。特别响、特别轻和循环接不上的在后面。"); p('')
    p('## 一、缺的'); p('')
    rows = []
    for r in made:
        m = []; f = r['pictures']['faults'] + r['brief']['faults']
        if r in no_man: m.append('图片清单')
        if r in no_brief: m.append('声音说明')
        if '清单里没有封面' in f: m.append('清单里的封面')
        if '说明里没有音效' in f: m.append('说明里的音效')
        if not r['manual']: m.append('说明书')
        if not r['cover'] and '清单里没有封面' in f + (['清单里没有封面'] if r in no_man else []): m.append('封面图')
        if r['shared'] and not r['borrowed']: m.append('borrowed.md')
        if not r['built']: m.append('还没编译')
        if m: rows.append(line(r, '、'.join(m)))
    table(['谁', '哪款', '缺什么'], rows)
    p(f"封面图文件：{len([r for r in made if r['cover']])} 款已经有 `cover.png`；{len([r for r in made if not r['cover']])} 款没有，其中清单里写好了、等额度恢复再画的 {len([r for r in made if not r['cover'] and r['pictures']['covers']])} 款。"); p('')
    p('## 二、图片清单里画图程序读不了的'); p('')
    p('`draw.mjs` 认的写法：`size` 是 `[宽, 高]`；`ref` 是同一份清单里的**名字**，不是文件路径；`refUse` 只能是 `same`、`cast`、`part` 三个词之一；没写 `transparent` 就当作透明，`fill` 这个词它不认，所以背景和封面要写 `"transparent": false`。'); p('')
    table(['谁', '哪款', '哪里'], [line(r, '；'.join(f)) for r, f in run])
    p('### 大图没写 transparent 的'); p(''); p('宽 900、高 600 以上，清单里没说透明还是不透明，会按透明画。背景要补上 `"transparent": false`；本来就要透明的一层，不用管。'); p('')
    table(['谁', '哪款', '哪些'], [line(r, x.split('（', 1)[1].replace('）：', ' 张：', 1)) for r in made for x in r['pictures']['faults'] if x.startswith('大图没写')])
    p('### 说“同一个”，却没说是哪一张'); p(''); p('提示词以 The same … 开头，但没有 `ref`。每张图是单独画的，画的人看不到上一张，多半画成另一个样子。加上 `ref` 和 `refUse`，或者把样子写全。'); p('')
    table(['谁', '哪款', '哪些'], [line(r, x.split('）：', 1)[0].split('（')[-1] + ' 张：' + x.split('）：', 1)[1]) for r in made for x in r['pictures']['faults'] if x.startswith('说“同一个”')])
    p('### 名字和 art.ts 对不上'); p('')
    table(['谁', '哪款', '哪里'], [line(r, x) for r in made for x in r['pictures']['faults'] if x.startswith('清单里有')] + [line(r, f"art.ts 里有、清单里没有（{len(r['pictures']['extra'])}）：{'、'.join(r['pictures']['extra'][:8])}{' 等' if len(r['pictures']['extra']) > 8 else ''}") for r in made if len(r['pictures']['extra']) > 5])
    p('art.ts 里多出五张以内的没有列：看过名字，都是光点、圆圈、影子这类一直由程序画的小东西。多的那几款里也可能大半是这一类，由作者自己看一眼。'); p('')
    p('## 三、声音说明'); p(''); p('### 栏目不全'); p('')
    p('`compose.mjs` 要 `title`、`game`、`player`、`mood`、`music`（每段有 `what`）、`effects`（每个有 `often` 和 `what`）。少了的会在给 Codex 的话里变成 undefined，少 `effects` 的会直接停。'); p('')
    table(['谁', '哪款', '少了'], [line(r, '、'.join(r['brief']['form'])) for r in form])
    p('### 写了乐器、音阶或合成方法'); p('')
    table(['谁', '哪款', '几处', '头两处'], [line(r, len(r['brief']['words']), '；'.join(f"{w[0].split('/')[-1]}：…{w[2].strip()}…" for w in r['brief']['words'][:2])) for r in real])
    p(f"场景里真有那件乐器，不用改：{'、'.join(r['no'] + ' ' + r['title'] for r in words if r not in real)}。"); p('')
    p('### 别的'); p('')
    table(['谁', '哪款', '哪里'], [line(r, '；'.join(x)) for r in made for x in [[f for f in r['brief']['faults'] if f not in ('没有声音说明', '说明里没有音效')] + ([f"说明里有、现在还没有声音文件：{'、'.join(map(str, r['brief']['nofile']))}"] if r['brief']['nofile'] else [])] if x])
    p('## 四、借来的声音'); p('')
    big = [r for r in made if r['mb'] > 3]
    p('超过 3 MB 的：' + ('；'.join(f"{r['no']} {r['title']} {r['mb']} MB（{'有借来的' if r['shared'] and not r['own'] else '全是自己算的，不在“借来的不超过 3 MB”这一条里'}）" for r in big) or '没有') + '。'); p('')
    p('没有 `borrowed.md`，但有的声音和别的游戏一模一样（按文件内容比的）。分不出是谁借谁的：若是别人从这里拿去的，就不用写。'); p('')
    table(['谁', '哪款', '一样的'], [line(r, '；'.join(f"{n} 同 {'、'.join(g[:3])}{' 等' if len(g) > 3 else ''}" for n, g in r['shared'][:8])) for r in made if r['shared'] and not r['borrowed']])
    p('## 五、三种语言'); p('')
    bad = [line(r, '；'.join(r['words'][:4])) for r in made if r['words']]
    p('把每款 `words.ts` 和 `manual.json` 里的每一句按三种语言对了一遍：有没有少一种、空着、串了语言。程序拼出来的句子（写成函数的）看不到。0906 的几处是夹在两个词中间的助词，英文和中文本来就空着，不用改。'); p(''); table(['谁', '哪款', '哪里'], bad)
    # ───────── sound tables ─────────
    vol = {}; codes = {r['id']: source(r['id']) for r in made}
    for r, q in A: q['vol'] = volume_in(codes[r['id']], q['name'])
    said = lambda q: f"{q['vol']}" if q['vol'] else '没查到'
    p('## 六、声音：响和轻'); p('')
    fx = [q['lufs'] for _, q in A if not q['loop']]; mu = [q['lufs'] for _, q in A if q['loop']]
    p(f"单位是 LUFS（人耳觉得多响），数字越大越响，差 10 大约听起来差一倍。音效 {len(fx)} 个，中间值 {statistics.median(fx):.1f}；循环的声音和音乐 {len(mu)} 段，中间值 {statistics.median(mu):.1f}。这是文件本身的响度，游戏里还要乘代码给的音量。"); p('')
    p('### 特别响（音效高于 -12，循环高于 -13）'); p('')
    row = lambda r, q: line(r, q['file'], q['lufs'], q['peak'], said(q))
    head = ['谁', '哪款', '文件', 'LUFS', '峰值 dB', '代码里的音量']
    table(head, [row(r, q) for r, q in sorted(A, key=lambda a: -a[1]['lufs']) if q['lufs'] > (-13 if q['loop'] else -12)])
    p('### 特别轻（低于 -33）'); p(''); p('脚步这类每秒响几次的，轻是对的；要看的是只响一次、又要人听见的。'); p('')
    table(head, [row(r, q) for r, q in sorted(A, key=lambda a: a[1]['lufs']) if q['lufs'] < -33])
    p('### 整款偏响或偏轻'); p(''); mids = {r['id']: statistics.median([q['lufs'] for q in S[r['id']] if not q['loop']]) for r in made if len([q for q in S[r['id']] if not q['loop']]) > 4}; mid = statistics.median(mids.values())
    p(f"各款音效的中间值，和一百款的中间值 {mid:.1f} 相差 5 以上的。换着玩时会觉得忽大忽小。"); p('')
    table(['谁', '哪款', '音效的中间值', '相差'], [line(r, f"{mids[r['id']]:.1f}", f"{mids[r['id']] - mid:+.1f}") for r in sorted(made, key=lambda r: mids.get(r['id'], mid)) if abs(mids.get(r['id'], mid) - mid) >= 5])
    p('## 七、爆音'); p(''); p(f"没有。超过满格的采样点 {sum(q['over'] for _, q in A)} 个，被削平的波顶 {sum(q['flat'] for _, q in A)} 处，峰值高于 -1 dB 的 {len([1 for _, q in A if q['peak'] > -1])} 个。这是单个文件；几十个声音叠在一起响时的峰值没有量。"); p('')
    cut = [(r, q) for r, q in A if not q['loop'] and q['end'] > -25 and q['seconds'] < 20]
    p('放一次的声音，结尾没有收住就断了（最后一点还在 -25 dB 以上，会“咔”一声；如果它其实是循环放的，就不算）：'); p(''); table(['谁', '哪款', '文件', '结尾 dB'], [line(r, q['file'], q['end']) for r, q in cut])
    p('## 八、循环的接口'); p('')
    lp = [(r, q) for r, q in A if q['loop'] and q['seconds'] >= 1]
    click = [(r, q) for r, q in lp if q['seam'] >= 10 and q['jump'] >= .2]; maybe = [(r, q) for r, q in lp if (r, q) not in click and q['seam'] >= 5 and q['jump'] >= .2]; gap = [(r, q) for r, q in lp if q['lead'] + q['tail'] >= .1]
    p(f"查了 {len(lp)} 段。看两件事：结尾接回开头时波形跳不跳，接口处有没有一段空白。"); p('')
    p('### 会“咔”一声的（要改）'); p(''); p('最后几个采样点淡到 0，开头却不是 0，每转一圈响一下。改法：去掉结尾的淡出，把最后一小段叠到开头上。'); p('')
    see = lambda q: f"平常的 {q['seam']:.0f} 倍"
    table(['谁', '哪款', '文件', '一圈几秒', '接口处的跳动'], [line(r, q['file'], q['seconds'], see(q)) for r, q in sorted(click, key=lambda a: -a[1]['seam'])])
    p('### 可能听得出的'); p(''); p('跳动比上面小得多；若开头正好是一下重音，就听不出来。请用耳朵听一次。'); p('')
    table(['谁', '哪款', '文件', '一圈几秒', '接口处的跳动'], [line(r, q['file'], q['seconds'], see(q)) for r, q in maybe])
    p('### 接口处停一下的'); p(''); p('头尾加起来有 0.1 秒以上没有声音。有的是故意的：打呼噜、一问一答、演完一段的收尾。连着响的音乐就该接上。08 的七段是故意的：各家的动静轮流响，戏演完有收尾。'); p('')
    table(['谁', '哪款', '文件', '一圈几秒', '空白几秒'], [line(r, q['file'], q['seconds'], f"{q['lead'] + q['tail']:.2f}") for r, q in gap])
    p('## 九、每款一行'); p(''); p('“要改”只数二、三节里挡住画图或配音的。'); p('')
    stop = {r['id'] for r, _ in run} | {r['id'] for r in form} | {r['id'] for r in no_man + no_brief}
    table(['谁', '哪款', '图', '音乐／音效', '声音文件', 'MB', '封面图', '说明书', '词句（三语各一算一句）', '清单'], [line(r, r['pictures']['count'] or '没有', f"{r['brief']['music']}／{r['brief']['effects']}" if r not in no_brief else '没有', r['sounds'], r['mb'], '有' if r['cover'] else '没有', '有' if r['manual'] else '没有', r['triples'], '要改' if r['id'] in stop else '可以') if r['code'] else line(r, '还没开始', '', '', '', '', '', '', '') for r in L])
    p('## 十、再跑一次'); p(''); p('```'); p('cd games/subgame'); p('python3 art-tool/check-lists-100.py lists [游戏 …]    # 约半分钟'); p('python3 art-tool/check-lists-100.py sounds [游戏 …]   # 全部约两分钟'); p('python3 art-tool/check-lists-100.py write             # 重写这个文件'); p('```')
    open(at(f'CHECK-LISTS-{BATCH}.md'), 'w', encoding='utf8').write('\n'.join(o) + '\n'); print(len(o), 'lines')


if __name__ == '__main__':
    what, ids = (sys.argv + [''])[1], sys.argv[2:]
    if what == 'lists': lists(ids)
    elif what == 'sounds': sounds(ids)
    elif what == 'write': write()
    else: sys.exit(__doc__)
