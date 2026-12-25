// A creator's own pictures and sounds: turning a chosen file into what the games use, sending it, and putting
// one in place of a picture or sound of a game. Shared by the asset library and the workbench.

import { Check, ImagePlus, Upload, Volume2 } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import { api, errorText, useApi } from '../api';
import { useT } from '../i18n';
import { Button, Field, Modal, Switch, cx, inputClass, toast } from '../ui';

export interface OwnLimits { imageBytes: number; soundBytes: number; perCreator: number }
export interface LibraryAsset { id: number; name: string; kind: 'image' | 'sheet' | 'sound' | 'music' | 'data'; bytes: number; used: number; created_at: string; game: string; preview: boolean; own: boolean }
export interface Library { assets: LibraryAsset[]; limits: OwnLimits; mayUpload: boolean }

/** The longest side of an uploaded picture. Larger ones are made smaller: a game has no use for more. */
const MAX_SIDE = 2048;

/** Any picture the browser can read, as a PNG. With a box it is fitted inside that size on a clear ground. */
export async function asPng(source: Blob, box?: { w: number; h: number }): Promise<Blob> {
  const bitmap = await createImageBitmap(source);
  const shrink = Math.min(1, MAX_SIDE / Math.max(bitmap.width, bitmap.height));
  const w = box?.w ?? Math.max(1, Math.round(bitmap.width * shrink)), h = box?.h ?? Math.max(1, Math.round(bitmap.height * shrink));
  const canvas = document.createElement('canvas');
  canvas.width = w; canvas.height = h;
  const scale = Math.min(w / bitmap.width, h / bitmap.height);
  const dw = bitmap.width * scale, dh = bitmap.height * scale;
  canvas.getContext('2d')!.drawImage(bitmap, (w - dw) / 2, (h - dh) / 2, dw, dh);
  bitmap.close();
  return new Promise((done, fail) => canvas.toBlob((b) => (b ? done(b) : fail(new Error('no picture'))), 'image/png'));
}

/**
 * Any sound the browser can read, as a WAV the games play: one channel, 16-bit. It keeps 44100 Hz where that
 * fits under `most` bytes and goes down to 22050 Hz where it does not. Null when it is too long even then.
 */
export async function asWav(source: Blob, most: number): Promise<Blob | null> {
  const Offline = window.OfflineAudioContext;
  const probe = new Offline(1, 1, 44100);
  const heard = await probe.decodeAudioData(await source.arrayBuffer());
  const rate = [44100, 22050].find((r) => 44 + Math.ceil(heard.duration * r) * 2 <= most);
  if (!rate) return null;
  const frames = Math.max(1, Math.ceil(heard.duration * rate));
  const ctx = new Offline(1, frames, rate);
  const from = ctx.createBufferSource();
  from.buffer = heard;
  from.connect(ctx.destination);
  from.start();
  const samples = (await ctx.startRendering()).getChannelData(0);
  const out = new DataView(new ArrayBuffer(44 + samples.length * 2));
  const word = (at: number, s: string) => { for (let i = 0; i < s.length; i++) out.setUint8(at + i, s.charCodeAt(i)); };
  word(0, 'RIFF'); out.setUint32(4, 36 + samples.length * 2, true); word(8, 'WAVE'); word(12, 'fmt ');
  out.setUint32(16, 16, true); out.setUint16(20, 1, true); out.setUint16(22, 1, true);
  out.setUint32(24, rate, true); out.setUint32(28, rate * 2, true); out.setUint16(32, 2, true); out.setUint16(34, 16, true);
  word(36, 'data'); out.setUint32(40, samples.length * 2, true);
  for (let i = 0; i < samples.length; i++) out.setInt16(44 + i * 2, Math.round(Math.max(-1, Math.min(1, samples[i])) * 32767), true);
  return new Blob([out.buffer], { type: 'audio/wav' });
}

const megabytes = (bytes: number) => Math.round(bytes / 1048576);
export const ownFile = (id: number) => `/api/studio/assets/${id}/file`;
/** Plays a sound of the library once. */
export function hear(id: number, sorry: string) { void new Audio(ownFile(id)).play().catch(() => toast(sorry, true)); }

/** Choosing one own picture or sound, naming it, saying it is one's own, and sending it. */
export function UploadModal({ limits, onClose, onDone }: { limits: OwnLimits; onClose: () => void; onDone: () => void }) {
  const t = useT();
  const pick = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [name, setName] = useState('');
  const [mine, setMine] = useState(false);
  const [busy, setBusy] = useState(false);
  const [look, setLook] = useState<string | null>(null);
  const kind = file ? (file.type.startsWith('audio/') || /\.(wav|mp3)$/i.test(file.name) ? 'sound' : 'image') : null;
  // The chosen picture is shown before it is sent. The address is given back when another is chosen.
  useEffect(() => {
    if (!file || kind !== 'image') { setLook(null); return; }
    const url = URL.createObjectURL(file);
    setLook(url);
    return () => URL.revokeObjectURL(url);
  }, [file, kind]);
  const choose = (f: File | undefined) => {
    if (!f) return;
    const sound = f.type.startsWith('audio/') || /\.(wav|mp3)$/i.test(f.name);
    if (f.size > (sound ? limits.soundBytes : limits.imageBytes)) { toast(t('own.tooLarge', { image: megabytes(limits.imageBytes), sound: megabytes(limits.soundBytes) }), true); return; }
    setFile(f);
    if (!name.trim()) setName(f.name.replace(/\.[^.]+$/, '').slice(0, 60));
  };
  const send = async () => {
    if (!file || !kind) { toast(t('own.chooseFirst'), true); return; }
    if (!name.trim()) { toast(t('own.nameFirst'), true); return; }
    if (!mine) { toast(t('own.declareFirst'), true); return; }
    setBusy(true);
    try {
      let ready: Blob | null;
      try { ready = kind === 'image' ? await asPng(file) : await asWav(file, limits.soundBytes); }
      catch { toast(t('own.cannotRead'), true); return; }
      if (!ready) { toast(t('own.tooLong'), true); return; }
      if (ready.size > (kind === 'image' ? limits.imageBytes : limits.soundBytes)) { toast(t('own.tooLarge', { image: megabytes(limits.imageBytes), sound: megabytes(limits.soundBytes) }), true); return; }
      await api(`/studio/assets?kind=${kind}&name=${encodeURIComponent(name.trim())}&mine=1`, ready);
      toast(t('own.uploaded'));
      onDone();
    } catch (e) { toast(errorText(e, t), true); } finally { setBusy(false); }
  };
  return (
    <Modal title={t('own.uploadTitle')} onClose={onClose} onSubmit={() => void send()}
      footer={<><Button onClick={onClose}>{t('common.cancel')}</Button><Button kind="primary" type="submit" disabled={busy} data-action="own-send"><Upload size={16} />{t(busy ? 'own.sending' : 'studio.upload')}</Button></>}>
      <p className="text-[13px] text-dim">{t('own.what', { image: megabytes(limits.imageBytes), sound: megabytes(limits.soundBytes) })}</p>
      <input ref={pick} type="file" accept="image/png,image/jpeg,audio/wav,audio/mpeg,.png,.jpg,.jpeg,.wav,.mp3" className="hidden" data-own-file onChange={(e) => { choose(e.target.files?.[0]); e.target.value = ''; }} />
      <div className="mt-3 flex items-center gap-3 rounded-xl border border-line p-3">
        <div className="flex h-16 w-16 shrink-0 items-center justify-center overflow-hidden rounded-lg bg-soft text-dim">
          {look ? <img src={look} alt="" className="h-full w-full object-contain" /> : kind === 'sound' ? <Volume2 size={22} /> : <ImagePlus size={22} />}
        </div>
        <div className="min-w-0 flex-1">
          <div className="truncate text-[14px]" data-own-chosen>{file ? file.name : t('own.nothingChosen')}</div>
          <Button size="sm" className="mt-1.5" onClick={() => pick.current?.click()}>{t(file ? 'own.chooseAnother' : 'own.choose')}</Button>
        </div>
      </div>
      <div className="mt-4">
        <Field label={t('own.name')}>
          <input value={name} onChange={(e) => setName(e.target.value)} maxLength={60} className={inputClass} data-own-name />
        </Field>
      </div>
      <div className="mt-4"><Switch on={mine} onChange={setMine} label={t('own.mine')} /></div>
    </Modal>
  );
}

/**
 * The creator's own files of one kind, to put one in place of a picture or sound of a game. A picture is fitted
 * to the size of the one it replaces, so the game draws it as before.
 */
export function OwnPicker({ gameId, kind, name, current, disabled, onUsed }: {
  gameId: string; kind: 'image' | 'sound' | 'music'; name: string; current?: string; disabled: boolean; onUsed: () => void;
}) {
  const t = useT();
  const library = useApi<Library>('/studio/assets');
  const [busy, setBusy] = useState(false);
  const mine = (library.data?.assets ?? []).filter((a) => a.own && a.kind === (kind === 'image' ? 'image' : 'sound'));
  const use = async (a: LibraryAsset) => {
    setBusy(true);
    try {
      let body: Blob = new Blob([]);
      if (kind === 'image' && current) {
        const [now, own] = await Promise.all([fetch(current).then((r) => r.blob()).then(createImageBitmap), fetch(ownFile(a.id)).then((r) => r.blob())]);
        body = await asPng(own, { w: now.width, h: now.height });
        now.close();
      }
      await api(`/studio/games/${gameId}/own?kind=${kind}&name=${encodeURIComponent(name)}&asset=${a.id}`, body);
      onUsed();
    } catch (e) { toast(errorText(e, t), true); } finally { setBusy(false); }
  };
  return (
    <div className="mt-5 border-t border-line pt-4" data-own-picker>
      <div className="text-[13px] font-medium">{t('own.useMine')}</div>
      {mine.length ? (
        <ul className="mt-2 grid gap-2 sm:grid-cols-2">
          {mine.map((a) => (
            <li key={a.id} className="flex items-center gap-3 rounded-xl border border-line p-2">
              {a.kind === 'image'
                ? <img src={ownFile(a.id)} alt="" loading="lazy" className="h-12 w-12 shrink-0 rounded-lg bg-soft object-contain" />
                : <button type="button" aria-label={t('board.listen')} onClick={() => hear(a.id, t('board.cannotPlaySound'))} className="inline-flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-pri-s text-pri hover:bg-pri hover:text-pri-ink"><Volume2 size={16} /></button>}
              <span className="min-w-0 flex-1 truncate text-[13px]">{a.name}</span>
              <Button size="sm" data-action="use-own" disabled={disabled || busy} onClick={() => void use(a)}><Check size={15} />{t('board.useThisOne')}</Button>
            </li>
          ))}
        </ul>
      ) : <p className={cx('mt-2 text-[13px] text-dim')}>{library.loading ? t('common.loading') : t(kind === 'image' ? 'own.noPictures' : 'own.noSounds')}</p>}
      <p className="mt-2 text-xs text-mute">{t('own.useIsFree')}</p>
    </div>
  );
}
