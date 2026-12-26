// The congratulation a member sees once after joining Nendory Plus: fireworks over the whole page and a card
// that says what the membership brings.

import { Crown } from 'lucide-react';
import { useEffect, useRef } from 'react';
import { useT } from './i18n';
import { Button } from './ui';

interface Spark { x: number; y: number; vx: number; vy: number; life: number; age: number; hue: number; tail: boolean }

/** Fireworks on a canvas that covers its parent. Rockets rise from the lower edge and burst; nothing is drawn for people who asked for less motion. */
function Fireworks() {
  const canvas = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const c = canvas.current, g = c?.getContext('2d');
    if (!c || !g || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    let w = 0, h = 0, frame = 0, last = performance.now(), next = 0;
    const sparks: Spark[] = [];
    const fit = () => {
      const ratio = Math.min(2, devicePixelRatio || 1);
      w = c.clientWidth; h = c.clientHeight;
      c.width = Math.round(w * ratio); c.height = Math.round(h * ratio);
      g.setTransform(ratio, 0, 0, ratio, 0, 0);
    };
    fit();
    addEventListener('resize', fit);
    const burst = (x: number, y: number) => {
      const hue = Math.random() * 360, n = 70 + Math.floor(Math.random() * 40), power = 150 + Math.random() * 130;
      for (let i = 0; i < n; i++) {
        const a = (i / n) * Math.PI * 2 + Math.random() * 0.2, v = power * (0.45 + Math.random() * 0.55);
        sparks.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, life: 1.1 + Math.random() * 0.7, age: 0, hue: hue + (Math.random() < 0.25 ? 40 : 0), tail: false });
      }
    };
    const step = (now: number) => {
      const dt = Math.min(0.05, (now - last) / 1000);
      last = now;
      if (now >= next) {
        // A rocket: one bright spark that rises and bursts where it runs out.
        sparks.push({ x: w * (0.15 + Math.random() * 0.7), y: h + 10, vx: (Math.random() - 0.5) * 60, vy: -(h * (0.55 + Math.random() * 0.3)) / 0.9, life: 0.9, age: 0, hue: 45, tail: true });
        next = now + 350 + Math.random() * 500;
      }
      g.globalCompositeOperation = 'destination-out';
      g.fillStyle = 'rgba(0, 0, 0, 0.22)';
      g.fillRect(0, 0, w, h);
      g.globalCompositeOperation = 'lighter';
      for (let i = sparks.length - 1; i >= 0; i--) {
        const s = sparks[i];
        s.age += dt;
        if (s.age >= s.life) { if (s.tail) burst(s.x, s.y); sparks.splice(i, 1); continue; }
        if (!s.tail) { s.vx *= 1 - 1.6 * dt; s.vy = s.vy * (1 - 1.6 * dt) + 150 * dt; }
        s.x += s.vx * dt; s.y += s.vy * dt;
        const left = 1 - s.age / s.life;
        g.fillStyle = `hsla(${s.hue}, 95%, ${s.tail ? 85 : 62}%, ${s.tail ? 1 : left})`;
        g.beginPath();
        g.arc(s.x, s.y, s.tail ? 2.4 : 1.2 + 1.6 * left, 0, Math.PI * 2);
        g.fill();
      }
      frame = requestAnimationFrame(step);
    };
    frame = requestAnimationFrame(step);
    return () => { cancelAnimationFrame(frame); removeEventListener('resize', fit); };
  }, []);
  return <canvas ref={canvas} className="pointer-events-none absolute inset-0 h-full w-full" aria-hidden data-fireworks />;
}

export function PlusParty({ onClose }: { onClose: () => void }) {
  const t = useT();
  useEffect(() => {
    const key = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose(); };
    addEventListener('keydown', key);
    return () => removeEventListener('keydown', key);
  }, [onClose]);
  return (
    <div className="fixed inset-0 z-[80] flex items-center justify-center bg-black/75 p-5" role="dialog" aria-modal data-plus-party>
      <Fireworks />
      <div className="relative w-full max-w-md rounded-3xl border border-line bg-card px-7 py-8 text-center shadow-2xl">
        <div className="mx-auto flex h-20 w-20 items-center justify-center rounded-full" style={{ background: 'linear-gradient(135deg, #ffe38a, #f0a81e)' }}>
          <Crown size={44} color="#7a4a00" fill="#fff3c4" strokeWidth={1.8} />
        </div>
        <h2 className="mt-5 text-2xl font-bold">{t('plus.partyTitle')}</h2>
        <p className="mt-2 text-dim">{t('plus.partySub')}</p>
        <ul className="mx-auto mt-5 inline-block space-y-2 text-left text-[15px]">
          {[t('plus.partyVideo'), t('plus.noAds'), t('plus.partyCrown')].map((line) => (
            <li key={line} className="flex items-start gap-2"><Crown size={16} className="mt-1 shrink-0" color="#f0a81e" fill="#f5c542" /><span>{line}</span></li>
          ))}
        </ul>
        <div className="mt-7 flex justify-center"><Button kind="primary" onClick={onClose} data-action="party-close">{t('plus.partyGo')}</Button></div>
      </div>
    </div>
  );
}
