// Stores files in the bucket game-builds through R2's S3 interface, which does not count toward the 1,200 calls
// in five minutes of Cloudflare's own API. Needs a key that may write this one bucket; set-key.mjs keeps it in
// a file of this computer's user, outside the repository.

import { createHash, createHmac } from 'node:crypto';
import { existsSync, readFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';

export const KEY_FILE = join(homedir(), '.sparenet', 'r2-game-builds.json');
const HOST = 'c660a7835d84aca1559e6ae1d2cafaa8.r2.cloudflarestorage.com';
const BUCKET = 'game-builds';
const ATTEMPTS = 5;

/** The saved key { id, secret }, or null when there is none on this computer. */
export const savedKey = () => (existsSync(KEY_FILE) ? JSON.parse(readFileSync(KEY_FILE, 'utf8')) : null);

const hex = (data) => createHash('sha256').update(data).digest('hex');
const mac = (key, text) => createHmac('sha256', key).update(text).digest();
const escaped = (path) => path.split('/').map((s) => encodeURIComponent(s).replace(/[!'()*]/g, (c) => '%' + c.charCodeAt(0).toString(16).toUpperCase())).join('/');

/** The headers of a signed request (AWS Signature Version 4). `headers` are the ones to send besides. */
export function signed(key, method, host, path, headers, body, date = new Date(), query = '') {
  const at = date.toISOString().replace(/[-:]|\.\d+/g, ''), day = at.slice(0, 8);
  const all = { ...headers, host, 'x-amz-content-sha256': hex(body), 'x-amz-date': at };
  const names = Object.keys(all).sort();
  const request = [method, path, query, ...names.map((n) => `${n}:${all[n]}`), '', names.join(';'), all['x-amz-content-sha256']].join('\n');
  const scope = `${day}/auto/s3/aws4_request`;
  const signature = createHmac('sha256', ['auto', 's3', 'aws4_request'].reduce(mac, mac('AWS4' + key.secret, day)))
    .update(['AWS4-HMAC-SHA256', at, scope, hex(request)].join('\n')).digest('hex');
  const { host: _, ...sent } = all;
  return { ...sent, authorization: `AWS4-HMAC-SHA256 Credential=${key.id}/${scope}, SignedHeaders=${names.join(';')}, Signature=${signature}` };
}

async function ask(key, method, name, headers, body) {
  const path = `/${BUCKET}/${escaped(name)}`;
  let fault = '';
  for (let i = 0; i < ATTEMPTS; i++) {
    if (i) await new Promise((r) => setTimeout(r, 1000 * 2 ** i));
    try {
      const r = await fetch(`https://${HOST}${path}`, { method, headers: signed(key, method, HOST, path, headers, body), body: method === 'PUT' ? body : undefined, signal: AbortSignal.timeout(120_000) });
      const text = await r.text();
      if (r.ok) return text;
      fault = `${r.status} ${/<Message>(.*?)<\/Message>/.exec(text)?.[1] ?? text.slice(0, 200)}`;
      // A wrong key or a wrong request stays wrong.
      if (r.status < 500 && r.status !== 429 && r.status !== 408) break;
    } catch (e) { fault = e.cause?.message ?? e.message; }
  }
  throw new Error(`${name}: ${fault}`);
}

export const store = (key, name, body, type, encoding) => ask(key, 'PUT', name, { 'content-type': type, ...(encoding ? { 'content-encoding': encoding } : {}) }, body);
export const erase = (key, name) => ask(key, 'DELETE', name, {}, '');

/** Every object whose name begins with `prefix`: [{ name, size }]. */
export async function list(key, prefix) {
  const found = [];
  for (let next = ''; ;) {
    const query = Object.entries({ ...(next ? { 'continuation-token': next } : {}), 'list-type': '2', prefix }).map(([k, v]) => `${k}=${encodeURIComponent(v)}`).join('&');
    const r = await fetch(`https://${HOST}/${BUCKET}?${query}`, { headers: signed(key, 'GET', HOST, `/${BUCKET}`, {}, '', new Date(), query), signal: AbortSignal.timeout(60_000) });
    const text = await r.text();
    if (!r.ok) throw new Error(`the list of ${prefix || 'the bucket'} was not given: ${r.status} ${/<Message>(.*?)<\/Message>/.exec(text)?.[1] ?? ''}`);
    for (const m of text.matchAll(/<Contents>(.*?)<\/Contents>/gs)) found.push({ name: /<Key>(.*?)<\/Key>/s.exec(m[1])[1].replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;|&apos;/g, "'").replace(/&amp;/g, '&'), size: Number(/<Size>(\d+)<\/Size>/.exec(m[1])[1]) });
    next = /<IsTruncated>true/.test(text) ? /<NextContinuationToken>(.*?)<\/NextContinuationToken>/.exec(text)[1] : '';
    if (!next) return found;
  }
}
export const read = (key, name) => ask(key, 'GET', name, {}, '');
