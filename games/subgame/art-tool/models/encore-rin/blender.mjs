import { existsSync, readFileSync, renameSync, writeFileSync } from 'node:fs';
const [script, ...rest] = process.argv.slice(2), id = 'jobs/' + Date.now() + '-' + process.pid;
if (!script || !existsSync(script)) { console.error('Usage: node blender.mjs script.py [arguments]'); process.exit(2); }
writeFileSync(id + '.part', JSON.stringify({ script, args: rest }));
renameSync(id + '.part', id + '.ask');
while (!existsSync(id + '.done')) await new Promise((r) => setTimeout(r, 200));
process.stdout.write(readFileSync(id + '.log', 'utf8'), () => process.exit(Number(readFileSync(id + '.done', 'utf8'))));
