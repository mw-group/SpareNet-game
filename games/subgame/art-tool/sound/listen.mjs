// Puts a game on the listening page dist/_listen/index.html: every sound as it was and as Codex made it, side by side.
//
//   node games/subgame/art-tool/sound/listen.mjs <game> <commit before the new sounds>
//
// The files are copied to dist/_listen/<game>/old and /new (dist is not in git). The page gets one line of data per game
// and keeps what others wrote in it.
import { spawnSync } from 'node:child_process';
import { copyFileSync, existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { basename, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url)), [game, before] = process.argv.slice(2), root = join(here, '../../../..');
const page = join(root, 'dist/_listen/index.html'), home = join(root, 'dist/_listen', game), folder = `games/subgame/${game}/assets`;
const git = (...a) => spawnSync('git', a, { cwd: root, maxBuffer: 1 << 28 }).stdout;
const brief = JSON.parse(readFileSync(join(here, 'briefs', game + '.json'), 'utf8'));
for (const d of ['old', 'new']) mkdirSync(join(home, d), { recursive: true });
for (const f of git('ls-tree', '-r', '--name-only', before, folder).toString().split('\n')) if (/\.(wav|mp3)$/.test(f)) writeFileSync(join(home, 'old', basename(f)), git('show', `${before}:${f}`));
const now = existsSync(join(root, folder, 'sfx')) ? join(root, folder, 'sfx') : join(root, folder);
for (const f of readdirSync(now)) if (/\.(wav|mp3)$/.test(f)) copyFileSync(join(now, f), join(home, 'new', f));

/** The files of a sound, its variants included. */
const files = (dir, name) => readdirSync(join(home, dir)).filter((f) => new RegExp(`^${name}\\d*\\.(wav|mp3)$`).test(f)).sort();
const rows = [...brief.music.map((m) => [m, 1]), ...brief.effects.map((e) => [e, 0])].map(([e, loop]) => [e.zh ?? e.name, files('old', e.name), files('new', e.name), loop]);
const line = `more(${JSON.stringify(game)},${JSON.stringify(brief.zh ?? brief.title)},${JSON.stringify(rows)});`;

let html = readFileSync(page, 'utf8');
// Each game is one line "more(...)" before the end of the script; more() draws a table like the first one.
if (!html.includes('function more(')) html = html.replace('</script></html>', `function more(game,name,rows){const h=document.createElement('h1'),t=document.createElement('table');h.textContent=name;h.style.marginTop='56px';t.innerHTML='<tr><th>声音<th>现在的<th>Codex 新做的</tr>'.replace('现在的','以前的');document.body.append(h,t);
for(const [label,o,n,loop] of rows){const tr=t.insertRow();tr.insertCell().textContent=label;for(const [d,l] of [['old',o],['new',n]]){const c=tr.insertCell();if(!l.length){c.textContent='没有';continue}const b=document.createElement('button');b.textContent='播放';b.onclick=()=>playFiles(b,l.map(f=>game+'/'+d+'/'+f),loop);c.append(b)}}}
async function playFiles(b,list,loop){const same=btn===b;stop();if(same)return;const id=run;btn=b;b.classList.add('on');await cx.resume();
for(const u of list){const a=await load(u);if(id!==run)return;src=cx.createBufferSource();src.buffer=a;src.loop=!!loop;src.connect(cx.destination);src.start();if(loop)return;await new Promise(r=>setTimeout(r,a.duration*1000+80));if(id!==run)return}stop()}
</script></html>`);
const old = html.split('\n').findIndex((l) => l.startsWith(`more(${JSON.stringify(game)},`)), lines = html.split('\n');
if (old >= 0) lines[old] = line; else lines.splice(lines.findIndex((l) => l.startsWith('</script></html>')), 0, line);
writeFileSync(page, lines.join('\n'));
console.log(`${game}: ${rows.length} rows, not found: ${rows.filter((r) => !r[2].length).map((r) => r[0]).join(', ') || 'none'}`);
