// Replaces names inside the engine file by short ones that say nothing (docs/引擎保护方案.md, first layer).
// Which names: tools/names.mjs. Here only the replacing, in the built engine file.
//
// The build writes a class member in three ways: as a property (`x.paintSmall`), as an entry of an object
// (`{paintSmall: …}`) and as a text where it sets a class up (`{key:"paintSmall"}`, `define(this,"wasFrame",…)`).
// All three are replaced. That a text is such a name and nothing else is certain, because names that stand as a
// text anywhere in the engine's source are not on the list.

import { createRequire } from 'node:module';
import { join, resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');

/** A row of numbers that follows from the seed alone. */
function dice(seed) {
  let a = (seed >>> 0) || 1;
  return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

/**
 * `text` with every name of `names` replaced. Another seed gives other short names.
 * Returns the new text and the table old → new, which is what reads an error message of the new text back.
 */
export function shortNames(text, names, seed = 1, { cliDir = resolve(process.env.COCOS_CLI ?? join(root, '.tools', 'cocos-cli')) } = {}) {
  const { parse } = createRequire(join(cliDir, 'package.json'))('@babel/parser');
  const ast = parse(text, { sourceType: 'script', ranges: false });
  // Short names nobody uses yet: "$" and letters, in an order the seed decides.
  const taken = new Set(text.match(/\$[A-Za-z0-9_$]*/g) ?? []);
  const roll = dice(seed), letters = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789';
  const fresh = [];
  for (const a of letters) for (const b of letters) fresh.push('$' + a + b);
  for (let i = fresh.length - 1; i > 0; i--) { const j = Math.floor(roll() * (i + 1)); [fresh[i], fresh[j]] = [fresh[j], fresh[i]]; }
  const free = fresh.filter((n) => !taken.has(n));
  if (free.length < names.length) throw new Error('not enough short names');
  const table = new Map(names.map((n, i) => [n, free[i]]));
  const edits = [];
  const walk = (node) => {
    if (!node || typeof node.type !== 'string') return;
    if ((node.type === 'MemberExpression' || node.type === 'OptionalMemberExpression') && !node.computed && node.property.type === 'Identifier' && table.has(node.property.name)) edits.push([node.property.start, node.property.end, table.get(node.property.name)]);
    else if ((node.type === 'ObjectProperty' || node.type === 'ObjectMethod') && !node.computed && node.key.type === 'Identifier' && table.has(node.key.name)) {
      // `{name}` stands for `{name: name}`: only the first of the two is a member.
      edits.push(node.shorthand ? [node.key.start, node.key.end, `${table.get(node.key.name)}:${node.key.name}`] : [node.key.start, node.key.end, table.get(node.key.name)]);
      if (node.shorthand) { walkKids(node, true); return; }
    } else if (node.type === 'StringLiteral' && table.has(node.value)) edits.push([node.start, node.end, JSON.stringify(table.get(node.value))]);
    walkKids(node, false);
  };
  const walkKids = (node, skipValue) => {
    for (const key in node) {
      if (key === 'loc' || key === 'start' || key === 'end' || key === 'extra' || (skipValue && (key === 'value' || key === 'key'))) continue;
      const v = node[key];
      if (Array.isArray(v)) for (const item of v) walk(item);
      else if (v && typeof v === 'object') walk(v);
    }
  };
  walk(ast.program);
  edits.sort((a, b) => b[0] - a[0]);
  let out = text, last = Infinity, done = 0;
  for (const [from, to, by] of edits) {
    if (to > last) continue; // the same place found twice
    out = out.slice(0, from) + by + out.slice(to); last = from; done++;
  }
  return { text: out, table: Object.fromEntries(table), places: done };
}
