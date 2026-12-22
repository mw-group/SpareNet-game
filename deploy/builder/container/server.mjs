// HTTP server inside the build container. Builds one game at a time.
//
//   GET    /health
//   PUT    /in/<path>    store one source file (main.ts, assets/...)
//   POST   /build        build it; answers { ok, ms, files: [{ path, size }], error, log }
//   GET    /out/<path>   read one result file
//
// Only the Worker in ../src can reach it. The container has no internet access.

import { spawn } from 'node:child_process';
import { createReadStream, createWriteStream, existsSync, mkdirSync, readFileSync, readdirSync, rmSync, statSync, cpSync } from 'node:fs';
import { createServer } from 'node:http';
import { dirname, join, normalize, sep } from 'node:path';
import { pipeline } from 'node:stream/promises';

const APP = import.meta.dirname;
const IN = join(APP, 'job', 'game');
const OUT = join(APP, 'job', 'out');
const WORK = join(APP, 'work');
const LIMIT_MS = Number(process.env.BUILD_LIMIT_MS ?? 8 * 60_000);
const LOG_TAIL = 4000;

let building = false;

/** Resolve a request path below dir, or null when it would leave dir. */
function inside(dir, path) {
  const file = normalize(join(dir, decodeURIComponent(path)));
  return file.startsWith(dir + sep) ? file : null;
}

function listFiles(dir, prefix = '') {
  return readdirSync(dir, { withFileTypes: true }).flatMap((e) =>
    e.isDirectory() ? listFiles(join(dir, e.name), prefix + e.name + '/') : [{ path: prefix + e.name, size: statSync(join(dir, e.name)).size }]);
}

const tail = (text) => text.slice(-LOG_TAIL);

function runBuild() {
  // Always start from the clean project made with the image, so no game sees another one's files.
  rmSync(WORK, { recursive: true, force: true });
  // Keep file times: Cocos uses them to decide what must be compiled again.
  cpSync(join(APP, 'warm'), WORK, { recursive: true, preserveTimestamps: true });
  return new Promise((done) => {
    const child = spawn(process.execPath, [join(APP, 'tools', 'build.mjs'), join(IN, 'main.ts'), '--work', WORK, '--out', OUT], { detached: true });
    let output = '';
    let timedOut = false;
    child.stdout.on('data', (d) => { output += d; });
    child.stderr.on('data', (d) => { output += d; });
    // Kill the whole process group: the CLI starts Xvfb and its own workers.
    const timer = setTimeout(() => { timedOut = true; process.kill(-child.pid, 'SIGKILL'); }, LIMIT_MS);
    child.on('close', (code) => {
      clearTimeout(timer);
      const error = timedOut ? `build stopped after ${LIMIT_MS / 1000} s` : code === 0 ? undefined : output.trim() || `exit code ${code}`;
      done({ error });
    });
  });
}

function send(res, status, body) {
  res.writeHead(status, { 'content-type': 'application/json' }).end(JSON.stringify(body));
}

async function handle(req, res) {
  const path = req.url.split('?')[0];
  if (req.method === 'GET' && path === '/health') return send(res, 200, { ok: true, building });

  if (req.method === 'PUT' && path.startsWith('/in/')) {
    const file = inside(IN, path.slice(4));
    if (!file) return send(res, 400, { error: 'bad path' });
    mkdirSync(dirname(file), { recursive: true });
    await pipeline(req, createWriteStream(file));
    return send(res, 200, { ok: true });
  }

  if (req.method === 'POST' && path === '/build') {
    if (building) return send(res, 409, { error: 'a build is running' });
    if (!existsSync(join(IN, 'main.ts'))) return send(res, 400, { error: 'main.ts is missing' });
    building = true;
    const started = Date.now();
    try {
      const { error } = await runBuild();
      const ms = Date.now() - started;
      const logFile = join(WORK, 'build.log');
      const log = existsSync(logFile) ? tail(readFileSync(logFile, 'utf8')) : '';
      return send(res, 200, error ? { ok: false, ms, error: tail(error), log } : { ok: true, ms, files: listFiles(OUT) });
    } finally {
      building = false;
    }
  }

  if (req.method === 'GET' && path.startsWith('/out/')) {
    const file = inside(OUT, path.slice(5));
    if (!file || !existsSync(file) || !statSync(file).isFile()) return send(res, 404, { error: 'not found' });
    res.writeHead(200, { 'content-length': statSync(file).size });
    return pipeline(createReadStream(file), res);
  }

  send(res, 404, { error: 'not found' });
}

const server = createServer((req, res) => {
  handle(req, res).catch((error) => {
    console.error(error);
    if (!res.headersSent) send(res, 500, { error: String(error.message ?? error) });
    else res.destroy();
  });
});
// A build answers only when it is finished, which takes longer than Node's default limit.
server.requestTimeout = 0;
server.listen(8080, () => console.log('builder: listening on 8080'));
