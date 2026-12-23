#!/usr/bin/env node
// Generate a game from one sentence. The work is done by the pipeline in gen/; this file only keeps the
// old command alive:
//
//   node tools/generate.mjs "<idea>" [options of gen/cli.ts]

import { spawnSync } from 'node:child_process';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const cli = join(dirname(fileURLToPath(import.meta.url)), '..', 'gen', 'cli.ts');
process.exit(spawnSync(process.execPath, [cli, ...process.argv.slice(2)], { stdio: 'inherit' }).status ?? 1);
