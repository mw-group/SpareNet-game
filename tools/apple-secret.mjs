// Makes the client secret that the account system needs for "Sign in with Apple": a token signed with the
// sign-in key from the Apple developer account. Apple accepts such a token for at most six months, so this
// is run again before it runs out; the day it ends is printed.
//
//   node tools/apple-secret.mjs ~/keys/AuthKey_<key id>.p8
//
// The secret is never printed: it goes to the clipboard (macOS), to be pasted into the account system's
// settings. `--out <file>` writes it into a file instead.

import { createPrivateKey, sign } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import { basename } from 'node:path';

const TEAM = '57XWVPXC9U', CLIENT = 'group.metaware.nendory.web', DAYS = 180;

const args = process.argv.slice(2), outAt = args.indexOf('--out'), out = outAt < 0 ? null : args[outAt + 1];
const file = args.find((a, i) => !a.startsWith('--') && (outAt < 0 || i !== outAt + 1));
const keyId = /AuthKey_([A-Z0-9]{10})\.p8$/.exec(basename(file ?? ''))?.[1];
if (!file || !keyId) { console.error('usage: node tools/apple-secret.mjs <AuthKey_XXXXXXXXXX.p8> [--out <file>]'); process.exit(1); }

const b64 = (x) => Buffer.from(x).toString('base64url');
const now = Math.floor(Date.now() / 1000), until = now + DAYS * 86_400;
const head = b64(JSON.stringify({ alg: 'ES256', kid: keyId })), body = b64(JSON.stringify({ iss: TEAM, iat: now, exp: until, aud: 'https://appleid.apple.com', sub: CLIENT }));
const mark = sign('sha256', Buffer.from(`${head}.${body}`), { key: createPrivateKey(readFileSync(file)), dsaEncoding: 'ieee-p1363' });
const secret = `${head}.${body}.${b64(mark)}`;

if (out) writeFileSync(out, secret + '\n', { mode: 0o600 });
else execFileSync('pbcopy', { input: secret });
console.log(`The secret for ${CLIENT} (key ${keyId}) is ${out ? 'in ' + out : 'on the clipboard'}. It is good until ${new Date(until * 1000).toISOString().slice(0, 10)}.`);
