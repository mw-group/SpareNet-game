// Put into the page of a game that has no engine of its own (tools/split.mjs, gatedPage). Plain old script: it runs
// before anything else of the game. window.__mwEngine settles when the engine file has run; the game starts after it.
(function () {
  var HASH = "__HASH__", GAME = "__GAME__", PLAIN = "__PLAIN__", KEY = 'mw.engine.' + HASH;
  var WORDS = { ja: ['ゲームを読み込めませんでした', 'もう一度'], zh: ['游戏没有加载成功', '再试一次'], en: ['The game could not be loaded', 'Try again'] };

  function add(src) {
    return new Promise(function (ok, bad) {
      var s = document.createElement('script');
      s.src = src; s.charset = 'utf-8'; s.crossOrigin = 'anonymous';
      s.onload = function () { ok(); };
      s.onerror = function () { if (s.parentNode) s.parentNode.removeChild(s); bad(new Error('the engine file was not given')); };
      document.head.appendChild(s);
    });
  }
  // The pass is kept until shortly before it ends: the same address again, which the browser still has.
  function kept() { try { var k = JSON.parse(localStorage.getItem(KEY) || 'null'); return k && typeof k.src === 'string' && k.until > Date.now() + 60000 ? k : null; } catch (e) { return null; } }
  function keep(k) { try { if (k) localStorage.setItem(KEY, JSON.stringify(k)); else localStorage.removeItem(KEY); } catch (e) { /* a browser without storage asks every time */ } }
  function fresh(gate) {
    return fetch(gate + '/engine', { method: 'POST', body: JSON.stringify({ game: GAME, hash: HASH }), headers: { 'content-type': 'text/plain' }, credentials: 'omit' })
      .then(function (r) { if (!r.ok) throw new Error('the gate answered ' + r.status); return r.json(); })
      .then(function (b) { var k = { src: gate + b.path + '?t=' + encodeURIComponent(b.t), until: Date.now() + b.minutes * 60000 }; keep(k); return k; });
  }
  function once() {
    return fetch(new URL('../config.json', location.href).href).then(function (r) { return r.ok ? r.json() : {}; }).catch(function () { return {}; }).then(function (c) {
      var said = c && c.gate && c.gate.url;
      if (typeof said !== 'string' || !said) return add(PLAIN);
      var gate = new URL(said, location.href).href.replace(/\/+$/, ''), had = kept();
      var get = function (k) { return add(k.src); };
      // A kept pass that is refused (the key behind it was replaced, the settings changed) is thrown away for a new one.
      return had && had.src.indexOf(gate + '/') === 0 ? get(had).catch(function () { keep(null); return fresh(gate).then(get); }) : fresh(gate).then(get);
    });
  }
  function tell(again) {
    var lang = (navigator.language || 'en').slice(0, 2), w = WORDS[lang] || WORDS.en;
    var box = document.createElement('div'), p = document.createElement('p'), b = document.createElement('button');
    box.style.cssText = 'position:fixed;inset:0;z-index:2147483600;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;background:#0b0c10;color:#e8e8ee;font:16px/1.5 system-ui,sans-serif;text-align:center;padding:24px';
    b.style.cssText = 'font:inherit;color:#fff;background:#8b6cff;border:0;border-radius:10px;padding:10px 22px;cursor:pointer';
    p.textContent = w[0]; b.textContent = w[1];
    b.onclick = function () { if (box.parentNode) box.parentNode.removeChild(box); again(); };
    box.appendChild(p); box.appendChild(b); document.body.appendChild(box);
  }
  window.__mwEngine = new Promise(function (done) {
    (function go() { once().then(done, function (e) { console.warn('[mw] the engine did not arrive: ' + (e && e.message)); tell(go); }); })();
  });
})();
