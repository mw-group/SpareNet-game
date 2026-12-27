// The second and third layer over an engine file whose inner names are already short (docs/引擎保护方案.md, step 6).
//
// Only the modules that do not run every frame get them (asking the platform, settings, ads, counting): their texts
// are taken out into a shuffled, encoded list and fetched by number, code that never runs is mixed in, and the order
// of their statements is broken up into a table of jumps. All of that costs speed. The modules that draw and move
// things stay as they are, with their short names: with nothing but the list of texts on them a busy 2D game spent
// half as much time again in every frame (measured 2026-12-27, 1.8 ms → 2.6 ms).
//
// What it must never do: change what the engine does, or make it fail when somebody reformats or inspects it. The
// options of the tool that do that (self defending, debug protection, console off) stay off.
//
// One seed gives one result, another seed a file that looks different all through. The tool is not part of the
// repository: npm i --prefix .tools/obfuscator javascript-obfuscator@5.12.3

import { createRequire } from 'node:module';
import { existsSync } from 'node:fs';
import { join } from 'node:path';

/** Modules that do not run every frame, by the fixed names tools/split.mjs gives them. */
const COLD = new Set(['mw.cocos.gate.js', 'mw.cocos.config.js', 'mw.cocos.ads.js', 'mw.cocos.analytics.js', 'mw.cocos.platform.js', 'mw.cocos.vibrate.js', 'mw.cocos.bindings.js']);

const BOTH = {
  compact: true, simplify: true, target: 'browser', sourceMap: false, log: false,
  identifierNamesGenerator: 'mangled-shuffled', renameGlobals: false, renameProperties: false,
  // Never: these make a copy misbehave on purpose.
  selfDefending: false, debugProtection: false, disableConsoleOutput: false,
  transformObjectKeys: false, numbersToExpressions: false, splitStrings: false, unicodeEscapeSequence: false,
  stringArray: true, stringArrayThreshold: 1, stringArrayRotate: true, stringArrayShuffle: true, stringArrayIndexShift: true,
  // What the engine says when something is wrong stays readable, for whoever has to find the fault.
  reservedStrings: ['^\\[mw\\]'],
};
const COLDER = { ...BOTH, stringArrayEncoding: ['base64'], stringArrayWrappersCount: 1, stringArrayWrappersType: 'function', stringArrayCallsTransform: true, stringArrayCallsTransformThreshold: 0.5,
  deadCodeInjection: true, deadCodeInjectionThreshold: 0.3, controlFlowFlattening: true, controlFlowFlatteningThreshold: 0.75 };

const NONE = '"mw:mix:none"';
const FREE = '"mw:engine:free"', HELD = '"mw:engine:held"';

/** The modules of an engine file, in order: [{ name, text }]. Joined again they are the file. */
export function modulesOf(text) {
  const starts = [...text.matchAll(/System\.register\("chunks:\/\/\/_virtual\/([^"]+)"/g)].map((m) => ({ at: m.index, name: m[1] }));
  if (!starts.length || starts[0].at !== 0) throw new Error('this is not an engine file as tools/split.mjs writes it');
  return starts.map((s, i) => ({ name: s.name, text: text.slice(s.at, starts[i + 1]?.at ?? text.length) }));
}

/** `text` (an engine file) with the two layers on, by `seed`. `toolDir` is where the tool was installed. */
export function mix(text, seed, { toolDir, held = false, stamp = '' }) {
  if (!existsSync(join(toolDir, 'node_modules', 'javascript-obfuscator'))) throw new Error(`the tool is not installed. Run: npm i --prefix ${toolDir} javascript-obfuscator@5.12.3`);
  const tool = createRequire(join(toolDir, 'package.json'))('javascript-obfuscator');
  const all = modulesOf(text);
  // `held`: the engine in this file runs only where the platform let it (engine/cocos/gate.ts, BOUND).
  if (held) {
    const gate = all.find((m) => m.name === 'mw.cocos.gate.js');
    if (!gate || gate.text.split(FREE).length !== 2) throw new Error('the engine file does not hold the mark of engine/cocos/gate.ts exactly once: it cannot be bound to the platform');
    gate.text = gate.text.replace(FREE, HELD);
  }
  // `stamp`: which file this is ("<engine hash>.<number>"), told along with every error the engine reports (engine/cocos/analytics.ts, MIX).
  if (stamp) {
    const notes = all.find((m) => m.name === 'mw.cocos.analytics.js');
    if (!notes || notes.text.split(NONE).length !== 2) throw new Error('the engine file does not hold the mark of engine/cocos/analytics.ts exactly once: its errors could not be read back');
    notes.text = notes.text.replace(NONE, JSON.stringify('mw:mix:' + stamp));
  }
  const parts = all.map((m, i) => {
    const cold = COLD.has(m.name);
    // Each module keeps its list under names of its own; all of them live inside one function, not in the page.
    return { name: m.name, cold, text: cold ? tool.obfuscate(m.text, { ...COLDER, seed: seed * 1000 + i, identifiersPrefix: 'q' + i.toString(36) }).getObfuscatedCode() : m.text };
  });
  return { text: `(function(){${parts.map((p) => p.text).join('\n')}\n})();\n`, modules: parts.length, cold: parts.filter((p) => p.cold).length };
}
