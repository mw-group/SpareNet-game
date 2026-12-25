// Asks for the R2 key that may write the bucket game-builds, tries it and keeps it on this computer
// (readable by this user only, outside the repository). What is typed is not shown.
//
//   node set-key.mjs

import { chmodSync, mkdirSync, writeFileSync } from 'node:fs';
import { dirname } from 'node:path';
import { createInterface } from 'node:readline';
import { Writable } from 'node:stream';
import { erase, KEY_FILE, store } from './shared/s3.mjs';

if (!process.stdin.isTTY) { console.error('set-key: run this in a terminal'); process.exit(1); }
const silent = new Writable({ write: (_chunk, _encoding, done) => done() });
const lines = createInterface({ input: process.stdin, output: silent, terminal: true });
lines.on('SIGINT', () => process.exit(1));
const ask = (what) => new Promise((done) => { process.stdout.write(`${what}（粘贴后按回车，不会显示）: `); lines.question('', (v) => { console.log(); done(v.trim()); }); });

const key = { id: await ask('Access Key ID'), secret: await ask('Secret Access Key') };
lines.close();
if (!/^[0-9a-f]{32}$/.test(key.id) || !/^[0-9a-f]{64}$/.test(key.secret)) {
  console.error('格式不对：Access Key ID 应该是 32 位，Secret Access Key 应该是 64 位。没有保存，请重新运行。');
  process.exit(1);
}
try {
  await store(key, '_key-test', Buffer.from('ok'), 'text/plain');
  await erase(key, '_key-test');
} catch (e) {
  console.error(`Cloudflare 没有接受这个密钥，没有保存。${e.message}`);
  process.exit(1);
}
mkdirSync(dirname(KEY_FILE), { recursive: true });
writeFileSync(KEY_FILE, JSON.stringify(key), { mode: 0o600 });
chmodSync(KEY_FILE, 0o600);
console.log('密钥可用，已保存。');
