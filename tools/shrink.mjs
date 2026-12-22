// Makes the pictures of a built game smaller: every PNG in dist becomes a WebP of the same size in pixels,
// with its see-through parts kept exactly. The game's own files are not touched. A picture that would not
// get clearly smaller stays a PNG. Uses the picture library that comes with the Cocos CLI, nothing else.
//
// Used by build.mjs; also runs alone on a finished build:  node tools/shrink.mjs dist/<game>

import { existsSync, readFileSync, readdirSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

/** Position of '.webp' in the engine's list of picture formats (cc.ImageAsset.extnames). */
const WEBP = '4';

function files(dir, out = []) {
  for (const e of readdirSync(dir, { withFileTypes: true })) {
    const p = join(dir, e.name);
    if (e.isDirectory()) files(p, out); else out.push(p);
  }
  return out;
}

/**
 * @param {string} dist  folder of one built game
 * @param {{ cli: string, quality?: number }} o  `cli` is the cocos-cli folder; quality 1-100, default 90
 * @returns {Promise<{ before: number, after: number, changed: number, kept: number }>} bytes of all pictures
 */
export async function shrink(dist, o) {
  const sharp = createRequire(join(o.cli, 'package.json'))('sharp');
  const quality = o.quality ?? 90;
  const total = { before: 0, after: 0, changed: 0, kept: 0 };
  const assets = join(dist, 'assets');
  if (!existsSync(assets)) return total;
  for (const bundle of readdirSync(assets)) {
    const native = join(assets, bundle, 'native');
    if (!existsSync(native)) continue;
    // What the engine reads to learn a picture's format: one small file per picture, named after it.
    const notes = files(join(assets, bundle, 'import')).filter((f) => f.endsWith('.json'));
    for (const png of files(native).filter((f) => f.endsWith('.png'))) {
      const before = statSync(png).size;
      total.before += before;
      const id = png.slice(png.lastIndexOf('/') + 1, -4);
      const note = notes.find((f) => f.endsWith('/' + id + '.json'));
      const text = note ? readFileSync(note, 'utf8') : '';
      // Only a picture whose note we understand is changed; anything else stays as the build made it.
      const data = note && text.includes('"cc.ImageAsset"') && text.includes('"fmt":"0"')
        ? await sharp(png).webp({ quality, alphaQuality: 100, effort: 5, smartSubsample: true }).toBuffer()
        : null;
      if (!data || data.length > before * 0.85) { total.after += before; total.kept++; continue; }
      writeFileSync(png.slice(0, -4) + '.webp', data);
      rmSync(png);
      writeFileSync(note, text.replace('"fmt":"0"', `"fmt":"${WEBP}"`));
      total.after += data.length;
      total.changed++;
    }
  }
  return total;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const dist = process.argv[2];
  if (!dist || !existsSync(dist)) { console.error('usage: node tools/shrink.mjs dist/<game>'); process.exit(1); }
  const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
  const cli = resolve(process.env.COCOS_CLI ?? join(root, '.tools', 'cocos-cli'));
  const t = await shrink(resolve(dist), { cli });
  const mb = (n) => (n / 1048576).toFixed(1) + ' MB';
  console.log(`shrink: ${t.changed} pictures made smaller, ${t.kept} left as they were: ${mb(t.before)} → ${mb(t.after)}`);
}
