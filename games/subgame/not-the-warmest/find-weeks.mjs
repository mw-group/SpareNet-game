// Which weekly plans can an ordinary test player finish twice of three times, and a night without fire?
import { Night, think, weekly, WEEKKIT, NIGHTS } from './rules.ts';
const a = +process.argv[2], b = +process.argv[3], ok = [];
if (a < 0) { const kit = { coat: 3, candle: 3, sleeve: 1, wood: 2, spareCandle: 0, spareWood: 0 }; NIGHTS.forEach((p, i) => { let w = 0; for (let r = 0; r < 5; r++) { const n = new Night(p, kit, true); while (!n.over) if (!n.act(think(n, 60, 4, 30, Math.random))) n.act({ do: 'wait' }); w += n.over > 0 ? 1 : 0; } ok.push(i + 1 + ':' + w); }); }
else for (let s = a; s < b; s++) { const p = weekly(s), n0 = new Night(p, WEEKKIT); if (!p.floors.at(-1).includes('F') || n0.total < 3 || n0.far(0, n0.hall) > 50) continue; let w = 0, t = 0, body = 0; for (let r = 0; r < 3 && r - w < 2; r++) { const n = new Night(p, WEEKKIT); while (!n.over) if (!n.act(think(n, 40, 4, 40, Math.random))) n.act({ do: 'wait' }); if (n.over > 0) { w++; body += n.body; } t += n.touched; } if (w >= 2 && (t > 0 || body / w < 85)) ok.push(s); }
console.log(ok.join(','));
