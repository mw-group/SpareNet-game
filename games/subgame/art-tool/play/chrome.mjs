// Starts Chrome without a window and speaks to it directly (DevTools protocol over a WebSocket). Needs Node 22 or newer and an
// installed Chrome or Chromium, nothing else. Another browser than the usual one: env CHROME=/path/to/chrome.
import { spawn } from 'node:child_process'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';

const PLACES = ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Chromium.app/Contents/MacOS/Chromium', '/opt/google/chrome/chrome', '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'];
export const wait = (ms) => new Promise((r) => setTimeout(r, ms));

/** One page of the given size. `begin` is a script that runs in the page before anything else. */
export async function openPage({ width, height, touch, lang, begin }) {
  const file = process.env.CHROME ?? PLACES.find((p) => fs.existsSync(p)); if (!file) throw new Error('no Chrome found; set CHROME to its path');
  const home = fs.mkdtempSync(path.join(os.tmpdir(), 'mw-play-'));
  // Without a graphics card (servers) the pictures are computed; on a Mac its own card is used.
  const soft = process.platform === 'linux' ? ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] : [];
  const root = process.platform === 'linux' && process.getuid?.() === 0 ? ['--no-sandbox'] : [];
  const child = spawn(file, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${home}`, '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--mute-audio', '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1', '--autoplay-policy=no-user-gesture-required', '--password-store=basic', '--use-mock-keychain', '--hide-scrollbars', ...soft, ...root, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
  let ended = false; const gone = new Promise((r) => child.once('exit', () => { ended = true; r(); }));
  const close = async () => { if (!ended) child.kill(); await Promise.race([gone, wait(4000)]); if (!ended) child.kill('SIGKILL'); try { fs.rmSync(home, { recursive: true, force: true, maxRetries: 3 }); } catch { /* the system clears its own temporary folder */ } };
  try {
    const address = await new Promise((ok, no) => { let text = ''; const late = setTimeout(() => no(new Error('Chrome did not start within 30 s')), 30000); child.once('error', no); child.once('exit', (c) => no(new Error(`Chrome ended at once (${c}): ${text.slice(-300)}`))); child.stderr.on('data', (d) => { text += d; const m = /DevTools listening on (ws:\S+)/.exec(text); if (m) { clearTimeout(late); ok(m[1]); } }); });
    const ws = new WebSocket(address); await new Promise((ok, no) => { ws.onopen = ok; ws.onerror = () => no(new Error('no connection to Chrome')); });
    let next = 1; const open = new Map(), ears = [];
    const fail = (e) => { for (const q of open.values()) q.no(e); open.clear(); };
    ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id) { const q = open.get(d.id); open.delete(d.id); if (q) d.error ? q.no(new Error(`${q.what}: ${d.error.message}`)) : q.ok(d.result); } else for (const f of ears) f(d.method, d.params); };
    ws.onclose = () => fail(new Error('Chrome has gone away'));
    const send = (method, params = {}, sessionId) => new Promise((ok, no) => {
      const id = next++, late = setTimeout(() => { open.delete(id); no(new Error(`${method}: no answer within 60 s`)); }, 60000);
      open.set(id, { what: method, ok: (v) => { clearTimeout(late); ok(v); }, no: (e) => { clearTimeout(late); no(e); } }); ws.send(JSON.stringify({ id, method, params, sessionId }));
    });
    const { targetId } = await send('Target.createTarget', { url: 'about:blank' }), { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
    const cdp = (m, p) => send(m, p, sessionId);
    await Promise.all(['Page.enable', 'Runtime.enable', 'Log.enable', 'Network.enable'].map((m) => cdp(m)));
    await cdp('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: touch });
    if (touch) await cdp('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 5 });
    await cdp('Emulation.setFocusEmulationEnabled', { enabled: true });
    await cdp('Network.setExtraHTTPHeaders', { headers: { 'Accept-Language': lang } });
    await cdp('Page.addScriptToEvaluateOnNewDocument', { source: `Object.defineProperty(navigator,'language',{get:()=>${JSON.stringify(lang)}});Object.defineProperty(navigator,'languages',{get:()=>[${JSON.stringify(lang)}]});\n${begin}` });
    return {
      cdp, close, on: (f) => ears.push(f),
      go: (url) => cdp('Page.navigate', { url }),
      /** Runs a function in the page and brings back what it returns. */
      run: async (fn, ...args) => { const r = await cdp('Runtime.evaluate', { expression: `(${fn})(...${JSON.stringify(args)})`, returnByValue: true, awaitPromise: true }); if (r.exceptionDetails) throw new Error('in the page: ' + (r.exceptionDetails.exception?.description ?? r.exceptionDetails.text).slice(0, 300)); return r.result.value; },
      picture: async (to) => { const r = await cdp('Page.captureScreenshot', { format: 'jpeg', quality: 72 }); fs.writeFileSync(to, Buffer.from(r.data, 'base64')); },
    };
  } catch (e) { await close(); throw e; }
}
