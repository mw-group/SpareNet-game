// Draws the pictures of the launch games with the installed Codex CLI and its built-in image tool.
//
//   node games/subgame/art-tool/draw.mjs                          one trial picture (hyakki/hero), then stop
//   node games/subgame/art-tool/draw.mjs --game hyakki --all      every missing picture of one game
//   node games/subgame/art-tool/draw.mjs --game hyakki --limit 3  only the next 3 missing pictures
//   node games/subgame/art-tool/draw.mjs --game hyakki --only lantern,boss [--redo]
//   node games/subgame/art-tool/draw.mjs --list                   what exists and what is missing, free
//   node games/subgame/art-tool/draw.mjs --game hyakki --refit    finished files again from the originals, free
//   ... --wait   when another run is going, wait for its end instead of stopping; first come, first served
//
// Besides plain pictures and sheets a list may ask for: "skin": [left, top, right, bottom] (button, panel or bar
// whose edges stay and whose middle is stretched), "white": true (particle or mark, tinted by the game) and
// "wrap": true with "transparent": false (ground that repeats in both directions).
//
// Uses the ChatGPT login of Codex only. API keys are never read and never passed on. Originals and
// logs stay in art-tool/build (ignored by git); finished files go into the game's own folder.
import { spawn, spawnSync } from 'node:child_process';
import { copyFileSync, existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, renameSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { homedir, tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parseArgs } from 'node:util';
import { Reject, fit } from './fit.mjs';
import { readPng, rotate90, writePng } from './png.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const TESTED = '0.179.0';
const TRIAL = { game: 'hyakki', name: 'hero' };
const TIMEOUT = Number(process.env.ART_TIMEOUT_MS) || 10 * 60_000;
// The tests point these two at a scratch folder.
const gamesDir = resolve(process.env.ART_GAMES ?? join(here, '..'));
const buildDir = resolve(process.env.ART_BUILD ?? join(here, 'build'));

const stop = (text) => { console.error('\n停止：' + text); process.exit(1); };

// ───────── options and lists ─────────

let opt;
try {
  opt = parseArgs({ options: { game: { type: 'string' }, only: { type: 'string' }, limit: { type: 'string' }, all: { type: 'boolean' }, redo: { type: 'boolean' }, refit: { type: 'boolean' }, wait: { type: 'boolean' }, list: { type: 'boolean' } } }).values;
} catch (e) { stop('参数不对：' + e.message); }

const games = readdirSync(join(here, 'manifests')).filter((f) => f.endsWith('.json')).map((f) => f.slice(0, -5));
if (opt.game && !games.includes(opt.game)) stop(`没有这个游戏：${opt.game}。可以用：${games.join('、')}`);
if (opt.limit && !/^[1-9]\d*$/.test(opt.limit)) stop('--limit 后面要写一个正整数');
if (opt.redo && !opt.only) stop('--redo 要和 --only 一起用，避免把全部图重画一遍');
const wantsMany = opt.all || opt.limit || opt.only || opt.refit;
if (wantsMany && !opt.game) stop('要写明是哪个游戏，例如 --game hyakki');
if (opt.game && !wantsMany && !opt.list) stop('要写明画多少：--all、--limit 数量，或者 --only 名字');

function load(game) {
  const m = JSON.parse(readFileSync(join(here, 'manifests', game + '.json'), 'utf8'));
  return m.items.map((it) => ({
    ...it, game, text: [it.prompt, it.plain ? '' : 'Style: ' + m.style].filter(Boolean).join('\n'), // the thing itself first: what comes first decides the subject
    transparent: it.transparent ?? true, density: it.density ?? (it.sheet || it.tile || it.transparent === false ? 2 : 3),
    size: it.sheet ? [it.sheet.cell[0] * it.sheet.cols, it.sheet.cell[1] * it.sheet.rows] : it.size,
    out: join(gamesDir, game, it.file), raw: join(buildDir, game, it.name + '.png'), log: join(buildDir, game, it.name + '.log'),
  }));
}
const label = (it) => `${it.game}/${it.name}`;

// ───────── finished files ─────────

/** Makes the finished file from the original and reads it back. Throws Reject when unusable. */
function finish(it, all) {
  const peer = (name) => all.find((q) => q.name === name);
  let made;
  if (it.rotate) {
    const from = peer(it.rotate);
    if (!existsSync(from.out)) throw new Reject(`要先有 ${it.rotate}`);
    made = { img: rotate90(readPng(readFileSync(from.out))), notes: [] };
  } else {
    let img;
    try { img = readPng(readFileSync(it.raw)); } catch (e) { throw new Reject('图片文件读不出来：' + e.message); }
    const twin = it.twin && existsSync(peer(it.twin).raw) ? readPng(readFileSync(peer(it.twin).raw)) : null;
    made = fit(img, it, twin);
    made.notes.unshift(`原图 ${img.w}×${img.h}`);
  }
  const bytes = writePng(made.img, !it.transparent), back = readPng(bytes);
  if (!fits(it, back)) throw new Reject(`成品是 ${back.w}×${back.h}，和清单的 ${it.size.join('×')} 对不上`);
  made.notes.unshift(`成品 ${back.w}×${back.h}，游戏里显示 ${it.size.join('×')}`);
  mkdirSync(dirname(it.out), { recursive: true });
  writeFileSync(it.out + '.tmp', bytes);
  renameSync(it.out + '.tmp', it.out);
  return made.notes;
}

/** Whether a finished file has the shape of the list, at the listed size or up to `density` times larger. */
function fits(it, p) {
  const k = p.w / it.size[0];
  return k >= 1 && k <= it.density + 0.05 && Math.abs(p.h - it.size[1] * k) <= 1 + k;
}

function state(it) {
  if (!existsSync(it.out)) return existsSync(it.raw) ? 'original' : 'missing';
  try { const p = readPng(readFileSync(it.out)); return fits(it, p) ? 'done' : 'wrong'; } catch { return 'wrong'; }
}

// ───────── Codex ─────────

/** Only what a program needs to run. Everything else, API keys above all, is left out. */
const childEnv = Object.fromEntries(Object.entries(process.env).filter(([k]) =>
  /^(HOME|PATH|USER|LOGNAME|SHELL|LANG|LC_\w+|TERM|TMPDIR|CODEX_HOME|https?_proxy|no_proxy|all_proxy|SSL_CERT_FILE|SSL_CERT_DIR|FAKE_\w+)$/i.test(k)));
const codexHome = process.env.CODEX_HOME || join(homedir(), '.codex');
let codex = '';
/** The Codex processes of this run. */
const running = new Set();

function checkCodex() {
  const run = (...args) => spawnSync(codex, args, { env: childEnv, encoding: 'utf8', timeout: 30_000 });
  for (codex of [process.env.ART_CODEX, 'codex', join(homedir(), '.local', 'bin', 'codex')].filter(Boolean)) if (!run('--version').error) break;
  const version = run('--version');
  if (version.error || version.status) stop('找不到 codex 命令，或者它启动不了。');
  const number = /\d+\.\d+\.\d+\S*/.exec(version.stdout)?.[0];
  if (number !== TESTED) console.log(`注意：codex 是 ${number}，这个工具按 ${TESTED} 写的。`);
  const login = run('login', 'status'), said = (login.stdout + login.stderr).trim();
  if (!/Logged in using ChatGPT/i.test(said)) stop(`codex 不是用 ChatGPT 登录的，没有画图。它的回答：${said || '（空）'}`);
}

/** Where Codex keeps its login is the one personal setting still needed when the rest is ignored. */
function loginStore() {
  try { return /^\s*cli_auth_credentials_store\s*=\s*"(\w+)"/m.exec(readFileSync(join(codexHome, 'config.toml'), 'utf8'))?.[1]; } catch { return undefined; }
}

// A reference is copied, subject and all, even when the text says it is there for style only. So one is
// passed only when the new picture really shows the same thing.
const REF = {
  same: 'this is the same thing in another state. Keep its position, size, outline, colours and drawing style exactly; change only what is described above.',
  cast: 'the main character as it looks in the game. Draw this character in the new picture described above, in the pose described there.',
  part: 'it contains the thing to draw. Draw only that thing, as described above, in the same shape and colours, and leave everything else out.',
};

function brief(it, refs) {
  const [w, h] = it.size, ratio = w / h, shape = ratio > 1.15 ? 'landscape' : ratio < 0.87 ? 'portrait' : 'square';
  const lines = [it.text, ''];
  if (it.white) lines.push(`Layout: ${shape} canvas, the shape centred with a small empty space on all sides, proportions about ${w}:${h} wide to high. Pure white and light grey only: brightness is used as opacity, so soft parts are darker grey. No colour, no outline, no frame.`);
  else if (it.skin) lines.push(`Layout: one single flat plate for a game interface, seen exactly from the front, ${w}:${h} wide to high, filling the canvas from edge to edge with only a thin empty margin. Left and right half mirror each other, all four corners alike. Ornament only at the corners and along the thin rim; the whole middle is calm, even material without any mark, because it will be stretched and text will be printed on it. No text, no letters, no icon, no symbol, no shadow outside the plate.`);
  else if (it.wrap) lines.push('Layout: square canvas filled completely, seen exactly from above, lit evenly, an all-over texture for tiling: no centre, no border, no single striking object, no light or dark corner, details of similar size everywhere.');
  else if (it.sheet) {
    const { cols, rows, cell } = it.sheet;
    lines.push(`Layout: one sprite sheet with exactly ${cols} columns and ${rows} row${rows > 1 ? 's' : ''}, ${cols * rows} frames, every cell the same size, each cell ${cell[0]}:${cell[1]} wide to high. One pose in the middle of each cell with wide empty space around it; nothing touches or crosses into a neighbouring cell. Same character, same size, same colours and same direction in every frame, feet at the same height within a row. No grid lines, no frame numbers.`);
  } else if (it.tile) lines.push(`Layout: one very wide low horizontal strip, about ${ratio.toFixed(1)}:1, reaching from the left edge to the right edge of a landscape canvas, straight bottom, transparent above. The left and right ends match in height and colour.`);
  else if (it.transparent) lines.push(`Layout: ${shape} canvas, the complete subject centred with a small empty space on all sides, proportions about ${w}:${h} wide to high.`);
  else lines.push(`Layout: ${shape} canvas, as close to ${w}:${h} as possible. The picture will be cropped to exactly ${w}:${h} around its centre, so keep everything important well inside that area.`);
  if (it.transparent) lines.push('Background: fully transparent, real alpha. No backdrop, no checkerboard pattern, no glow filling the canvas.');
  if (refs.length) lines.push('Reference image: ' + REF[it.refUse]);
  return `Create one image with the built-in image generation tool (image_gen). Rules:
- Call the tool exactly once. Use the text between the lines as its prompt, unchanged.
- transparent_background: ${it.transparent}
- ${refs.length ? `referenced_image_paths: ${JSON.stringify(refs)}` : 'No reference images: leave out referenced_image_paths and num_last_images_to_include.'}
- Use no other tool. Write no files, run no commands, never use an API key or a command line image script.
- If the call fails, do not try again. Answer with the error text.
- When it has worked, answer only: done
----------
${lines.join('\n').trim()}
----------
`;
}

/** One Codex run. Resolves to { file } or { error, fatal, hopeless }. */
function generate(it, all) {
  const cwd = mkdtempSync(join(tmpdir(), 'art-'));
  const refs = (it.ref ? [it.ref] : []).map((name, i) => { const to = join(cwd, `reference${i + 1}.png`); copyFileSync(all.find((q) => q.name === name).raw, to); return to; });
  const store = loginStore();
  const off = ['shell_tool', 'unified_exec', 'apps', 'plugins', 'remote_plugin', 'hooks', 'browser_use', 'computer_use', 'goals', 'tool_suggest'];
  const args = ['exec', '--json', '--ephemeral', '--ignore-user-config', '--ignore-rules', '--skip-git-repo-check', '--no-subagents',
    '--sandbox', 'read-only', '--cd', cwd, ...refs.flatMap((r) => ['--image', r]), '--enable', 'image_generation', ...off.flatMap((f) => ['--disable', f]),
    '-c', 'approval_policy="never"', '-c', 'web_search="disabled"', '-c', 'project_doc_max_bytes=0', ...(store ? ['-c', `cli_auth_credentials_store="${store}"`] : []), '-'];
  const prompt = brief(it, refs);
  return new Promise((done) => {
    const child = spawn(codex, args, { env: childEnv, cwd, stdio: ['pipe', 'pipe', 'pipe'] });
    running.add(child);
    let out = '', err = '', late = false;
    const timer = setTimeout(() => { late = true; child.kill('SIGTERM'); setTimeout(() => child.kill('SIGKILL'), 5000).unref(); }, TIMEOUT);
    child.stdout.setEncoding('utf8').on('data', (d) => { out += d; });
    child.stderr.setEncoding('utf8').on('data', (d) => { err += d; });
    child.stdin.on('error', () => {});
    child.stdin.end(prompt);
    let over = false;
    const end = (code, problem) => {
      if (over) return;
      over = true;
      running.delete(child);
      clearTimeout(timer);
      rmSync(cwd, { recursive: true, force: true });
      mkdirSync(dirname(it.log), { recursive: true });
      writeFileSync(it.log, `$ codex ${args.join(' ')}\n\n${prompt}\n--- stdout\n${out}\n--- stderr\n${err}\n--- exit ${code}\n`);
      done(judge(code, problem ?? (late ? `超过 ${Math.round(TIMEOUT / 60_000)} 分钟没有画完` : null), out, err));
    };
    child.on('error', (e) => end(null, e.message));
    child.on('close', (code) => end(code));
  });
}

const QUOTA = /usage_limit|usage limit|out of credits|spend cap|rate.?limit|too many requests|\b429\b|insufficient_quota/i;
const LOGIN = /not logged in|unauthorized|\b401\b|refresh token|oauth\/token|log ?in again|sign in again|token (is|has) (expired|revoked)/i;

function judge(code, problem, out, err) {
  const events = out.split('\n').flatMap((l) => { try { return [JSON.parse(l)]; } catch { return []; } });
  const id = events.find((e) => e.type === 'thread.started')?.thread_id;
  const dir = id && join(codexHome, 'generated_images', id);
  const files = dir && existsSync(dir) ? readdirSync(dir).filter((f) => /\.(png|gif)$/.test(f)).map((f) => join(dir, f)).sort((a, b) => statSync(a).mtimeMs - statSync(b).mtimeMs) : [];
  if (files.length) return { file: files.at(-1), count: files.length };
  // A failed image call still ends with exit code 0; only stderr and the answer tell why.
  const failed = events.find((e) => e.type === 'turn.failed')?.error?.message;
  const tool = err.split('\n').filter((l) => /image generation|imagegen|ERROR codex_core::tools|^Error|not logged in/i.test(l)).join('\n');
  const answer = events.filter((e) => e.item?.type === 'agent_message').at(-1)?.item.text;
  const why = [problem, failed, tool, answer].filter(Boolean).join('\n') || `codex 没有给出图片（退出码 ${code}）`;
  const short = why.replace(/\s+/g, ' ').slice(0, 400);
  if (QUOTA.test(why)) return { error: '额度用完或请求太多：' + short, fatal: true };
  if (LOGIN.test(why)) return { error: '登录有问题：' + short, fatal: true };
  return { error: '没有出图：' + short, hopeless: /moderation|safety system|content policy/i.test(why) };
}

// ───────── one picture ─────────

/** Draws and finishes one picture. `tries` is 1 for the trial and 2 otherwise. */
async function draw(it, all, tries) {
  for (let n = 1; ; n++) {
    const from = Date.now();
    const got = await generate(it, all);
    const seconds = Math.round((Date.now() - from) / 1000);
    let error = got.error;
    if (got.file) {
      mkdirSync(dirname(it.raw), { recursive: true });
      copyFileSync(got.file, it.raw);
      try {
        const notes = finish(it, all);
        if (got.count > 1) notes.push(`codex 这次画了 ${got.count} 张，用了最后一张`);
        return { ok: true, seconds, notes };
      } catch (e) {
        if (!(e instanceof Reject)) throw e;
        // Kept for looking at, but out of the way, so the next run draws again.
        const bad = it.raw.replace(/\.png$/, `.rejected-${Date.now()}.png`);
        renameSync(it.raw, bad);
        error = `画出来了但不能用：${e.message}\n    原图留在 ${bad}`;
      }
    }
    console.log(`  ${it.name} 第 ${n} 次失败（${seconds} 秒）：${error}`);
    if (got.fatal) return { fatal: true };
    if (n >= tries || got.hopeless) return {};
    console.log(`  ${it.name} 再试一次`);
  }
}

// ───────── main ─────────

if (opt.list) {
  for (const g of opt.game ? [opt.game] : games) {
    const items = load(g), word = { done: '完成', original: '有原图，没有成品', missing: '没有', wrong: '尺寸不对' };
    console.log(`\n${g}：${items.filter((i) => state(i) === 'done').length} / ${items.length}`);
    for (const it of items) console.log(`  ${word[state(it)]}  ${it.name}  ${it.size.join('×')}  ${it.file}`);
  }
  process.exit(0);
}

const all = load(opt.game ?? TRIAL.game);
if (opt.refit) {
  let bad = 0;
  for (const it of all) {
    if (!it.rotate && !existsSync(it.raw)) continue;
    try { console.log(`${label(it)}  ${finish(it, all).join('；')}`); } catch (e) { if (!(e instanceof Reject)) throw e; bad++; console.log(`${label(it)}  不能用：${e.message}`); }
  }
  process.exit(bad ? 1 : 0);
}

let list = all;
if (!wantsMany) list = all.filter((i) => i.name === TRIAL.name);
if (opt.only) {
  const names = opt.only.split(',').map((s) => s.trim()).filter(Boolean), odd = names.filter((n) => !all.some((i) => i.name === n));
  if (odd.length) stop('清单里没有：' + odd.join('、'));
  list = all.filter((i) => names.includes(i.name));
}
if (!opt.redo) {
  const before = list.length;
  for (const it of list) if (state(it) === 'wrong') stop(`${it.out} 已经存在，但尺寸不对。没有动它。要重画请用 --only ${it.name} --redo`);
  list = list.filter((i) => state(i) !== 'done');
  if (before > list.length) console.log(`跳过已经完成的 ${before - list.length} 张。`);
}
if (opt.limit) list = list.slice(0, Number(opt.limit));
if (!list.length) { console.log('没有要画的图。'); process.exit(0); }

// Up to PLACES runs draw side by side, but never two of the same game: they would draw, and pay for, the same pictures twice.
mkdirSync(buildDir, { recursive: true });
const PLACES = Number(process.env.ART_PLACES) || 4, me = opt.game ?? TRIAL.game;
const places = Array.from({ length: PLACES }, (_, i) => join(buildDir, i ? `running-${i + 1}.pid` : 'running.pid'));
let lock = '';
const alive = (pid) => { try { process.kill(pid, 0); return pid > 0; } catch (e) { return e.code === 'EPERM'; } };
/** Who draws at this place, or null. What a run left behind that was ended by force is cleared away. */
const drawing = (place) => {
  let text = '';
  try { text = readFileSync(place, 'utf8'); } catch { return null; }
  // First line: the process. Second line: what it draws, for whoever has to wait.
  const pid = parseInt(text, 10);
  if (alive(pid)) { const what = text.split('\n')[1] || '（没有写是哪个游戏）'; return { game: what.split('，')[0], text: `${what}，进程 ${pid}` }; }
  rmSync(place, { force: true });
  return null;
};
/** Everybody who draws now, the free places, and whether this game may begin. */
const look = () => {
  const now = places.map(drawing), busy = now.filter(Boolean);
  return { who: busy.map((b) => b.text).join('；'), free: places.filter((_, i) => !now[i]), games: new Set(busy.map((b) => b.game)) };
};
// Who waits takes a ticket, a file named after the time and the process: first come, first served.
const queue = join(buildDir, 'queue'), ticket = `${String(Date.now()).padStart(15, '0')}-${process.pid}-${me}`;
const waiting = () => (existsSync(queue) ? readdirSync(queue) : []).sort().filter((t) => {
  if (alive(parseInt(t.split('-')[1], 10))) return true;
  rmSync(join(queue, t), { force: true });
  return false;
});
const begin = (place) => {
  // 'wx' fails when another run was faster by a moment.
  try { writeFileSync(place, `${process.pid}\n${me}，${list.length} 张，${new Date().toLocaleTimeString('sv')} 开始\n`, { flag: 'wx' }); lock = place; return true; } catch { return false; }
};
if (opt.wait) {
  mkdirSync(queue, { recursive: true });
  writeFileSync(join(queue, ticket), '');
  const leave = () => rmSync(join(queue, ticket), { force: true });
  process.on('exit', leave);
  const quitQueue = () => process.exit(130);
  for (const s of ['SIGINT', 'SIGTERM']) process.on(s, quitQueue);
  for (let told = ''; ; ) {
    const { who, free, games } = look(), all = waiting(), ahead = all.slice(0, Math.max(0, all.indexOf(ticket)));
    // Somebody ahead who waits for his own game's other run does not hold up the rest. Tickets without a name are from
    // the older tool, which knows only the first place.
    const old = ahead.some((t) => t.split('-').length === 2), before = ahead.length;
    const next = new Set(ahead.map((t) => t.split('-').slice(2).join('-')).filter((g) => g && !games.has(g)));
    const place = next.size < free.length && free.find((f) => f !== places[0] || !old);
    if (place && !games.has(me) && !next.has(me) && begin(place)) break;
    const now = `排队：前面还有 ${before} 个在等${who ? `，正在画：${who}` : ''}`;
    if (now !== told) console.log((told = now));
    await new Promise((r) => setTimeout(r, Number(process.env.ART_WAIT_MS) || 2000));
  }
  leave();
  for (const s of ['SIGINT', 'SIGTERM']) process.off(s, quitQueue);
} else {
  const { who, free, games } = look(), n = waiting().length;
  if (!free.length || games.has(me)) stop(`已经有一次画图在进行：${who}。\n这次什么都没有画，也没有花额度。等它结束再运行，或者加上 --wait 排队。不要删 running.pid，也不要结束那个进程。`);
  if (n) stop(`有 ${n} 个画图在排队。这次什么都没有画，也没有花额度。加上 --wait 排在后面。`);
  if (!free.some(begin)) stop('另一次画图刚好先开始了。这次什么都没有画，请再运行一次。');
}
process.on('exit', () => rmSync(lock, { force: true })); // only the own place
for (const s of ['SIGINT', 'SIGTERM']) process.on(s, () => { for (const child of running) child.kill('SIGTERM'); console.error('\n已中断。画好的图都保留，再运行同一条命令会接着画。'); process.exit(130); });

if (list.some((i) => !i.rotate && (opt.redo || !existsSync(i.raw)))) checkCodex();
// The pictures are made on the server, so several at a time cost this computer next to nothing.
const EACH = Math.min(list.length, Number(process.env.ART_EACH) || 3);
console.log(`要做 ${list.length} 张，${EACH > 1 ? `同时画 ${EACH} 张` : '一张一张来'}。`);
const begun = Date.now(), failed = [], left = [...list], busy = new Map();
let made = 0, inRow = 0, quit = '', begunOnes = 0;
async function one(it) {
  const at = `[${++begunOnes}/${list.length}] ${label(it)}`, need = it.ref ?? it.twin;
  console.log(`\n${at}`);
  let result;
  if (need && !existsSync(all.find((q) => q.name === need).raw)) { console.log(`  ${it.name} 跳过：要先画好 ${need}`); failed.push(it.name); return; }
  if (it.rotate || (!opt.redo && existsSync(it.raw))) {
    try { result = { ok: true, seconds: 0, notes: finish(it, all) }; } catch (e) { if (!(e instanceof Reject)) throw e; console.log(`  ${it.name} 不能用：${e.message}`); result = {}; }
  } else result = await draw(it, all, wantsMany ? 2 : 1);
  if (result.ok) {
    made++; inRow = 0;
    console.log(`  ${it.name} 完成，${result.seconds} 秒\n    成品 ${it.out}`);
    if (!it.rotate) console.log(`    原图 ${it.raw}`);
    for (const note of result.notes) console.log('    ' + note);
    return;
  }
  failed.push(it.name);
  if (result.fatal) quit = '额度或登录的问题，不再往下画。解决后运行同一条命令会接着画。';
  else if (++inRow >= 2) quit ||= '连续两张都失败，不再往下画。';
}
while (busy.size || (left.length && !quit)) {
  // A picture that is made after another one waits until that one is done. Those already begun are always finished: they are paid for.
  const waits = (it) => { const need = it.ref ?? it.twin; return need && (busy.has(need) || left.some((q) => q !== it && q.name === need)); };
  while (!quit && busy.size < EACH) {
    const n = left.findIndex((it) => !waits(it));
    if (n < 0) break;
    const [it] = left.splice(n, 1);
    busy.set(it.name, one(it).finally(() => busy.delete(it.name)));
  }
  // Two that wait for each other: skipped with a message instead of standing still.
  if (!busy.size && left.length && !quit) { await one(left.shift()); continue; }
  await Promise.race(busy.values());
}
console.log(`\n画好 ${made} 张，失败 ${failed.length} 张${failed.length ? `（${failed.join('、')}）` : ''}，用时 ${Math.round((Date.now() - begun) / 1000)} 秒。`);
if (quit) stop(quit);
if (failed.length) process.exit(1);
if (!wantsMany) console.log('这是试画，只画一张。请看一下成品，再决定要不要画其余的。');
