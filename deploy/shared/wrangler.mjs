// Where Cloudflare's command line tool is: the one in deploy/ when it is installed there, otherwise the
// one the SpareNets website uses. Both share the login of this computer.

import { existsSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const deploy = resolve(dirname(fileURLToPath(import.meta.url)), '..');
/** The path of wrangler, or undefined when there is none. */
export const WRANGLER = [deploy, resolve(deploy, '..', '..', 'portal')].map((d) => resolve(d, 'node_modules', '.bin', 'wrangler')).find((f) => existsSync(f));
