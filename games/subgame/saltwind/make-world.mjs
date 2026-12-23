#!/usr/bin/env node
// Writes blender/world.json, the numbers from world.ts that blender/isles.py builds the islands from.
//
//   node games/subgame/saltwind/make-world.mjs

import { writeFileSync } from 'node:fs';
import { registerHooks } from 'node:module';

registerHooks({ resolve: (name, context, next) => next(/^\.\/\w+$/.test(name) ? name + '.ts' : name, context) });
const w = await import('./world.ts');
const isles = w.ISLES.map((i) => { const g = w.gridOf(i); return { id: i.id, x: i.x, z: i.z, rx: i.rx, rz: i.rz, seed: i.seed, cliff: !!i.cliff, lagoon: !!i.lagoon, trees: i.trees, x0: g.x0, z0: g.z0, n: g.n, m: g.m, h: [...g.h].map((v) => Math.round(v * 100) / 100) }; });
const out = { cell: w.CELL, fields: w.FIELDS.map((f) => ({ ...f, apron: w.apron(f) })), posts: w.POSTS, isles };
writeFileSync(new URL('./blender/world.json', import.meta.url), JSON.stringify(out));
console.log('world.json:', isles.length, 'islands');
