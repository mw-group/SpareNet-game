// Which names inside the middle engine may be replaced by short ones (docs/引擎保护方案.md, first layer).
// The list is worked out from the source, never kept by hand: node tools/names.mjs prints how it came about.
//
// A name is on the list only when it is certain that nobody outside the engine's own classes knows it:
// - it is declared as a member of a class in engine/cocos, and
// - every place in the engine where that name stands as a property is such a member (the type checker says so;
//   one place that it cannot tell, or that means something else, takes the name off the list), and
// - it is not a word of the engine's interface (engine/api), of the base engine, of the browser or of the language,
//   does not stand anywhere in the engine as a text, is not something a module hands out, and is not used by the
//   few engine files that are built into each game.
// What is sent to a server, kept in a save or read from a file is written as plain objects, not as class
// members, so it never gets on the list.

import { createRequire } from 'node:module';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
/** Engine files that are built into each game (see tools/split.mjs): what they use keeps its name. */
const WITH_GAME = ['boot.ts', 'gameid.ts', 'extras.ts'];

export function internalNames({ cliDir = resolve(process.env.COCOS_CLI ?? join(root, '.tools', 'cocos-cli')) } = {}) {
  const ts = createRequire(join(cliDir, 'package.json'))('typescript');
  const types = join(cliDir, 'packages', 'engine', 'bin', '.declarations', 'cc.d.ts');
  if (!existsSync(types)) throw new Error(`the base engine's type file is missing (${types})`);
  const list = (part) => readdirSync(join(root, 'engine', part)).filter((f) => f.endsWith('.ts')).map((f) => join(root, 'engine', part, f));
  const inner = list('cocos').filter((f) => !WITH_GAME.some((g) => f.endsWith('/' + g))), api = list('api');
  const env = join(root, 'tools', 'names.env.d.ts');
  const host = ts.createCompilerHost({});
  const read = host.readFile.bind(host), there = host.fileExists.bind(host);
  // Build-time switches of the base engine that the middle engine reads.
  const ENV = 'declare module "cc/env" { export const DEV: boolean; export const EDITOR: boolean; export const PREVIEW: boolean; export const BUILD: boolean; export const TEST: boolean; export const NATIVE: boolean; export const HTML5: boolean; export const JSB: boolean; }\n';
  host.readFile = (f) => (f === env ? ENV : read(f));
  host.fileExists = (f) => f === env || there(f);
  const program = ts.createProgram({
    rootNames: [env, ...inner, ...api],
    options: { strict: true, noEmit: true, target: ts.ScriptTarget.ES2020, module: ts.ModuleKind.ESNext, moduleResolution: ts.ModuleResolutionKind.Bundler, skipLibCheck: true, lib: ['lib.es2020.d.ts', 'lib.dom.d.ts'], experimentalDecorators: true, baseUrl: root, paths: { cc: [types], 'cc/env': [env] } },
    host,
  });
  const checker = program.getTypeChecker();
  const mine = new Set(inner);
  const isMember = (d) => (ts.isPropertyDeclaration(d) || ts.isMethodDeclaration(d) || ts.isGetAccessorDeclaration(d) || ts.isSetAccessorDeclaration(d) || (ts.isParameter(d) && ts.isConstructorDeclaration(d.parent) && !!ts.getModifiers(d)?.length))
    && ts.isClassLike(ts.isParameter(d) ? d.parent.parent : d.parent) && mine.has(d.getSourceFile().fileName) && !ts.getModifiers(d)?.some((m) => m.kind === ts.SyntaxKind.StaticKeyword);
  const declared = new Set(), spoiled = new Map();
  const spoil = (name, why) => { if (!spoiled.has(name)) spoiled.set(name, why); };
  const texts = new Set();
  for (const file of [...inner, ...api]) {
    const source = program.getSourceFile(file);
    const visit = (node) => {
      if (ts.isStringLiteralLike(node)) texts.add(node.text);
      let name = null;
      if (ts.isPropertyAccessExpression(node) && ts.isIdentifier(node.name)) name = node.name;
      else if ((ts.isPropertyAssignment(node) || ts.isPropertySignature(node) || ts.isMethodSignature(node) || ts.isPropertyDeclaration(node) || ts.isMethodDeclaration(node) || ts.isGetAccessorDeclaration(node) || ts.isSetAccessorDeclaration(node) || ts.isEnumMember(node)) && node.name && ts.isIdentifier(node.name)) name = node.name;
      else if (ts.isShorthandPropertyAssignment(node)) spoil(node.name.text, 'written as a short entry of a plain object');
      else if (ts.isBindingElement(node) && ts.isObjectBindingPattern(node.parent)) spoil((node.propertyName ?? node.name).getText(source), 'taken out of an object by name');
      else if (ts.isParameter(node) && ts.isConstructorDeclaration(node.parent) && ts.getModifiers(node)?.length && ts.isIdentifier(node.name)) name = node.name;
      else if (ts.isQualifiedName(node)) spoil(node.right.text, 'part of a type name');
      if (name) {
        const symbol = checker.getSymbolAtLocation(name), found = symbol?.declarations ?? [];
        if (!found.length) spoil(name.text, 'the type checker cannot tell what it is in ' + file.slice(root.length + 1));
        else if (found.every(isMember)) declared.add(name.text);
        else spoil(name.text, 'also something else than a member of an engine class (' + found.find((d) => !isMember(d)).getSourceFile().fileName.replace(root + '/', '').replace(/^.*\/(cc\.d\.ts|lib\.[^/]+)$/, '$1') + ')');
      }
      ts.forEachChild(node, visit);
    };
    visit(source);
  }
  // Every word of the base engine, of the browser and of the language, and of what stays with each game.
  const words = new Set();
  const take = (text) => { for (const m of text.matchAll(/[A-Za-z_$][\w$]*/g)) words.add(m[0]); };
  take(readFileSync(types, 'utf8'));
  for (const f of program.getSourceFiles()) if (program.isSourceFileDefaultLibrary(f)) take(f.text);
  for (const g of WITH_GAME) take(readFileSync(join(root, 'engine', 'cocos', g), 'utf8'));
  for (const f of api) take(readFileSync(f, 'utf8'));
  const handed = new Set();
  for (const file of inner) for (const s of checker.getExportsOfModule(checker.getSymbolAtLocation(program.getSourceFile(file)) ?? { exports: new Map() }) ?? []) handed.add(s.name);
  const names = [], left = {};
  for (const n of [...declared].sort()) {
    const why = spoiled.get(n) ?? (words.has(n) ? 'a word of the interface, the base engine, the browser or the language' : texts.has(n) ? 'stands as a text in the engine' : handed.has(n) ? 'handed out by a module' : n.length < 3 ? 'too short to matter' : null);
    if (why) left[n] = why; else names.push(n);
  }
  return { names, left, declared: declared.size };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const r = internalNames();
  console.log(`${r.declared} names are members of engine classes; ${r.names.length} of them may be replaced, ${Object.keys(r.left).length} keep their name.`);
  if (process.argv.includes('--why')) for (const [n, why] of Object.entries(r.left)) console.log(`  ${n}: ${why}`);
  if (process.argv.includes('--list')) console.log(r.names.join(' '));
}
