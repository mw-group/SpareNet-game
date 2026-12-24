// Checks the game prompts in this folder: fields, categories, tags, sections, the growth curve and doubles.
//
//   node check.mjs            all files
//   node check.mjs 03         the files whose number starts with 03
//   node check.mjs --index    all files, and writes README.md
import { readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { CATEGORIES, TAG_GROUPS, TAGS } from '../../../server/taxonomy.ts';

const here = dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2), index = args.includes('--index'), want = args.find((a) => /^\d+$/.test(a)) ?? '';
const SECTIONS = ['一句话', '核心玩法', '操作', '一局的流程', '内容清单', '成长曲线', '数据设计', '难度怎样上升', '目标和回来的理由', '头一周', '画面和声音', '文字', '做的顺序'];
const GROUPS = ['players', 'look', 'view', 'length', 'input', 'mood'];
/** Who writes what: thread, games per category, tags that must occur at least once. */
const SHARE = {
  '01': [{ racing: 4, party: 5, educational: 1 }, 'duo multi online gamepad funny'],
  '02': [{ shooter: 5, horror: 5 }, 'roguelike survival pixel thrilling realistic'],
  '03': [{ runner: 5, simulation: 5 }, 'idle clay 25d low-poly under-1'],
  '04': [{ dressup: 5, puzzle: 4, educational: 1 }, 'merge hand-drawn cute healing mouse'],
  '05': [{ board: 4, casual: 5, educational: 1 }, 'match clicker relaxing brainy min-3'],
  '06': [{ strategy: 5, arcade: 5 }, 'tower-defense physics top-down keyboard pixel'],
  '07': [{ raising: 5, sports: 4, educational: 1 }, 'idle coop cute clay duo'],
  '08': [{ rhythm: 5, action: 5 }, 'side thrilling online under-1 cartoon'],
  '09': [{ rpg: 5, adventure: 5 }, 'long hand-drawn roguelike healing pixel'],
  '10': [{ arpg: 5, sandbox: 5 }, '3d coop survival physics long'],
};
/** The second hundred: numbers 11 to 20 of each thread. `tag:n` = at least n of the ten games. */
const SHARE2 = {
  '01': [{ puzzle: 5, arcade: 5 }, 'match:2 merge:2 under-1:2 pixel:2 tower-defense physics'],
  '02': [{ party: 4, dressup: 4, educational: 2 }, 'multi:3 online:2 match merge funny'],
  '03': [{ arpg: 5, strategy: 5 }, 'tower-defense:2 roguelike:2 survival coop online 3d'],
  '04': [{ adventure: 5, simulation: 5 }, 'idle:2 survival:2 pixel clicker realistic'],
  '05': [{ runner: 5, sports: 5 }, 'online:2 under-1:2 multi coop realistic physics'],
  '06': [{ racing: 5, sandbox: 5 }, 'coop:2 online multi survival 3d physics realistic'],
  '07': [{ horror: 4, rhythm: 4, educational: 2 }, 'survival:2 realistic:2 pixel multi coop'],
  '08': [{ raising: 4, casual: 5, educational: 1 }, 'clicker:2 idle:2 merge:2 match:2'],
  '09': [{ shooter: 5, board: 5 }, 'roguelike:2 online:2 pixel:2 multi tower-defense duo'],
  '10': [{ action: 5, rpg: 5 }, 'roguelike:2 pixel:2 survival coop under-1 3d'],
};

const listed = new Map([...readFileSync(join(here, '../../../server/seed.ts'), 'utf8').matchAll(/^ {2}\{ id: '([^']+)', title: '((?:[^'\\]|\\.)*)'/gm)].map((m) => [m[1], m[2].replace(/\\'/g, "'")]));
const files = readdirSync(here).filter((f) => /^\d{4}-.+\.md$/.test(f)).sort();
const games = [], faults = [];
const count = (text) => [...text.replace(/\s/g, '')].length;
/** The parts of a text under its headings of the third level. */
const partsOf = (text) => new Map(text.split(/^### /m).slice(1).map((p) => { const cut = p.indexOf('\n'); return [p.slice(0, cut).trim(), p.slice(cut + 1).trim()]; }));

for (const file of files) {
  const text = readFileSync(join(here, file), 'utf8'), bad = (why) => faults.push([file, why]);
  let g;
  try { g = JSON.parse(text.match(/```json\n([\s\S]*?)\n```/)[1]); } catch (e) { bad(`the json block cannot be read: ${e.message}`); continue; }
  g.file = file; g.no = file.slice(0, 4); games.push(g);
  if (file !== `${g.no}-${g.id}.md`) bad('file name and id differ');
  for (const l of ['en', 'ja', 'zh']) if (!g.title?.[l]?.trim()) bad(`no title in ${l}`);
  if (!CATEGORIES.includes(g.category)) bad(`unknown category ${g.category}`);
  const tags = g.tags ?? [], odd = tags.filter((t) => !TAGS.includes(t));
  if (odd.length) bad(`unknown tags: ${odd.join(', ')}`);
  if (tags.length < 5 || tags.length > 10 || new Set(tags).size !== tags.length) bad(`${tags.length} tags, 5 to 10 different ones are wanted`);
  for (const k of GROUPS) if (!tags.some((t) => TAG_GROUPS[k].includes(t))) bad(`no tag of the group ${k}`);
  if (!['portrait', 'landscape'].includes(g.orientation)) bad('orientation is portrait or landscape');
  if (!['small', 'medium', 'large'].includes(g.scope)) bad('scope is small, medium or large');
  if (!(g.players >= 1 && g.minutes_per_round > 0 && g.hours_total > 0)) bad('players, minutes_per_round and hours_total must be numbers above 0');
  if (listed.has(g.id) || g.id === 'rooftop-encore') bad('this id is a game of ours already');

  const [head, full = ''] = text.split(/^## 完整提示词\s*$/m), short = (head.split(/^## 短提示词\s*$/m)[1] ?? '').trim();
  const s1 = [...short].length;
  if (s1 < 300 || s1 > 1900) bad(`短提示词 has ${s1} characters, 300 to 1900 are wanted`);
  const parts = partsOf(full);
  for (const s of SECTIONS) if (!parts.has(s)) bad(`section missing: ${s}`); else if (count(parts.get(s)) < 40) bad(`section nearly empty: ${s}`);
  const n = count(full);
  if (n < 3000 || n > 9000) bad(`完整提示词 has ${n} characters, 3000 to 7000 are wanted`);
  for (const s of ['内容清单', '数据设计', '头一周']) if (!/^\|.+\|\s*$/m.test(parts.get(s) ?? '')) bad(`no table in ${s}`);
  const vague = text.match(/丰富的内容|精美的画面|等等/g);
  if (vague) bad(`empty words: ${[...new Set(vague)].join(', ')}`);

  const c = g.curve ?? [];
  if (c.length < 8 || c.length > 20) { bad(`the curve has ${c.length} stages, 8 to 20 are wanted`); continue; }
  let got = 0, spent = 0; const ratios = [];
  c.forEach((s, i) => {
    const p = c[i - 1], at = `stage ${i + 1}`;
    if (s.stage !== i + 1) bad(`${at}: wrong number`);
    if (![s.minutes, s.power, s.challenge, s.income, s.spend].every((v) => Number.isFinite(v) && v >= 0) || !s.challenge) { bad(`${at}: a number is missing`); return; }
    if (p && s.minutes <= p.minutes) bad(`${at}: the minutes do not go on`);
    if (p && (s.power < p.power || s.challenge < p.challenge)) bad(`${at}: power or challenge goes down`);
    const r = s.power / s.challenge; ratios.push(r);
    if (r < 0.85 || r > 1.6) bad(`${at}: power / challenge is ${r.toFixed(2)}, 0.85 to 1.6 is wanted`);
    if (!i && r < 1.1) bad(`${at}: the start is too hard (${r.toFixed(2)})`);
    got += s.income; spent += s.spend;
    if (spent > got) bad(`${at}: ${spent} spent, only ${got} earned so far`);
    if (!s.new?.trim()) bad(`${at}: nothing new`);
  });
  if (spent < got / 2) bad(`only ${spent} of ${got} is ever spent`);
  if (new Set(c.map((s) => s.new)).size !== c.length) bad('two stages bring the same new thing');
  if (ratios.length === c.length && Math.max(...ratios) - Math.min(...ratios) < 0.1) bad('the curve is a straight line: no tight and easy moments');
  const last = c.at(-1).minutes / 60;
  if (last > g.hours_total * 1.05) bad(`the curve ends after ${last.toFixed(1)} h, hours_total is ${g.hours_total}`);
}

for (const [what, key] of [['id', (g) => g.id], ...['en', 'ja', 'zh'].map((l) => [`title ${l}`, (g) => g.title?.[l]?.toLowerCase()])]) {
  const seen = new Map();
  for (const g of games) { const k = key(g); if (k && seen.has(k)) faults.push([g.file, `same ${what} as ${seen.get(k)}`]); else seen.set(k, g.file); }
}
for (const g of games) for (const [id, title] of listed) if (title.toLowerCase() === g.title?.en?.toLowerCase()) faults.push([g.file, `same title as our game ${id}`]);

for (const [part, shares] of [['', SHARE], ['b', SHARE2]]) for (const [t, [share, tags]] of Object.entries(shares)) {
  if (want.length > 2 || !t.startsWith(want)) continue;
  const mine = games.filter((g) => g.no.startsWith(t) && (+g.no.slice(2) > 10) === !!part);
  console.log(`${t}${part}: ${mine.length} of 10 written`);
  if (mine.length < 10) continue;
  for (const [cat, n] of Object.entries(share)) { const have = mine.filter((g) => g.category === cat).length; if (have !== n) faults.push([t, `${have} games in ${cat}, ${n} are wanted`]); }
  for (const [tag, least = 1] of tags.split(' ').map((x) => x.split(':'))) { const have = mine.filter((g) => g.tags?.includes(tag)).length; if (have < +least) faults.push([t, `the tag ${tag} is used ${have} times, ${least} are wanted`]); }
  const small = mine.filter((g) => g.scope === 'small').length; if (small < 4) faults.push([t, `${small} small games, at least 4 are wanted`]);
}

const shown = faults.filter(([f]) => f.startsWith(want));
for (const [f, why] of shown) console.log(`${f}: ${why}`);
console.log(`${games.filter((g) => g.no.startsWith(want)).length} games read, ${shown.length} faults`);

if (index) {
  const lines = [`# ${games.length} 款新游戏的提示词`, '', `用户 12-24 要求写下并保留，只写不做。写法见 [要求.md](要求.md)。编号后两位 01–10 是第一批，11–20 是第二批。这一页由 \`node check.mjs --index\` 生成。`, '',
    '规模：小 = 后台有希望直接生成；中 = 要人盯着做；大 = 要分几次做。', ''];
  const zh = { arcade: '街机', action: '动作', shooter: '射击', puzzle: '益智', runner: '跑酷', racing: '竞速', sports: '体育', strategy: '策略', rpg: '角色扮演 RPG', arpg: '动作角色扮演 ARPG', adventure: '冒险', simulation: '模拟经营', board: '棋牌桌游', rhythm: '音乐节奏', dressup: '换装', raising: '养成', horror: '恐怖', sandbox: '沙盒', party: '派对', educational: '教育', casual: '休闲' };
  // The first sentences of the pitch, as many as fit into about 75 characters.
  const pitch = (file) => {
    const text = (readFileSync(join(here, file), 'utf8').split(/^### 一句话\s*$/m)[1] ?? '').trim().split('\n')[0].replace(/\|/g, '/');
    const parts = text.match(/[^。？！]+[。？！][”』」]?/g) ?? [text];
    let out = parts[0];
    for (const part of parts.slice(1)) { if (out.length + part.length > 75) break; out += part; }
    return out;
  };
  const size = { small: '小', medium: '中', large: '大' };
  for (const cat of CATEGORIES) {
    const of = games.filter((g) => g.category === cat); if (!of.length) continue;
    lines.push(`## ${zh[cat] ?? cat}（${of.length} 款）`, '', '| 编号 | 名字 | 好玩在哪 | 规模 | 一局 | 全部 |', '|---|---|---|---|---|---|');
    for (const g of of) lines.push(`| ${g.no} | [${g.title.zh}](${g.file})<br>${g.title.en}<br>${g.title.ja} | ${pitch(g.file)} | ${size[g.scope]} | ${g.minutes_per_round} 分钟 | ${g.hours_total} 小时 |`);
    lines.push('');
  }
  writeFileSync(join(here, 'README.md'), lines.join('\n'));
}
process.exitCode = shown.length ? 1 : 0;
