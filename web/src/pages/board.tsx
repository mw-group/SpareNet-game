// The workbench of one game: everything that was done to make it, laid out on a canvas the creator can move
// around. The first generation: the words and the design on top; under the design the three things that are made
// from it at the same time, side by side: the art, the sound and the program; under the art its pictures, each
// class in a frame of its own; at the bottom the build, the game itself and its review. Every later change is one
// short row below. Curved lines with arrow heads show the order. The program itself is never shown, only what was
// done to it.

import { AppWindow, BookOpen, Check, CircleAlert, CircleDashed, Code2, File, Folder, Hammer, Image as ImageIcon, Lightbulb, Loader, MessageSquareText, Music, Palette, PanelRightClose, PanelRightOpen, Pause, Pencil, Play, RefreshCw, RotateCw, Send, ShieldCheck, StepForward, Undo2, Volume2, type LucideIcon } from 'lucide-react';
import { useCallback, useEffect, useMemo, useRef, useState, type ReactNode } from 'react';
import { useSession } from '../account';
import { ApiError, api, errorText } from '../api';
import { Canvas, GRIP, OWN_WHEEL, type CanvasEdge, type CanvasNode, type CanvasTitle } from '../canvas';
import { STATUS_TONE, statusName, usd, type Game } from '../data';
import { DEVICES, screenOf } from '../devices';
import { useLang, useT, type T } from '../i18n';
import { navigate } from '../router';
import { useBoards } from '../store/board';
import { Button, Empty, Meter, Modal, Pill, Select, Switch, cx, inputClass, playUrl, toast } from '../ui';
import { ERROR_TEXT, eventText, type JobEvent } from './studio';
import { OwnPicker } from './own';
import { TextsModal, type BoardTexts, type TextKind } from './texts';

type Texts = Partial<Record<string, string>>;
interface Run { id: number; kind: 'generate' | 'edit'; status: 'queued' | 'running' | 'done' | 'failed'; step: string | null; error: string | null; ask: string; redo: { kind: Kind | 'store' | 'texts'; name: string; use: number | null } | null; costMicro: number; events: JobEvent[]; build: { p: number; s: string } | null }
type Kind = 'image' | 'sound' | 'music';
/** The two pictures for the shop window: the wide one every list shows, and the icon nobody has to make. */
type Shop = 'cover' | 'icon';
/** An earlier take of a picture or sound that was made again. */
interface Old { kind: Kind; name: string; k: number; prompt: string; file: string }
interface Board {
  game: Game; now: string; texts: BoardTexts; cover?: boolean; icon?: boolean; store?: { cover: string; icon: string }; creditMicro: number; jobs: Run[];
  plan: { title?: Texts; blurb?: Texts; loop?: string; end?: string; score?: string; difficulty?: string; actions: { name?: string; does?: string }[]; scenes: { name?: string; what?: string }[]; pictures?: Item[]; sounds?: Item[] } | null;
  art: { style?: string; view?: string; palette: { hex?: string; role?: string }[]; images: Item[]; sounds: Item[]; music: Item | null } | null;
  assets: { kind: string; name: string; file: string; placeholder?: boolean }[];
  old: Old[];
  redo: { imageMicro: number; soundLowMicro: number; soundHighMicro: number };
  /** How the first generation stands between its steps. */
  flow: { job: number | null; auto: boolean; wait: Gate | null; soon: { part: Gate; leftMs: number } | null; stale: Part[]; notes: { plan: string; art: string; sound: string; code: string } };
}
type Part = 'plan' | 'art' | 'sound' | 'code' | 'build';
/** Where a generation waits for the creator: before art, sound and program, which start together, and before the build. */
type Gate = 'lines' | 'build';
/** The steps a creator can open, read and have made again. */
type Open = Part;
/** The stages of a build, as the build tool names them (tools/build.mjs; `upload` is the hand-over to the play address). */
const BUILD_STAGE: Record<string, Parameters<T>[0]> = { check: 'board.buildStage.check', bundles: 'board.buildStage.start', scripts: 'board.buildStage.scripts', assets: 'board.buildStage.assets',
  settings: 'board.buildStage.settings', files: 'board.buildStage.files', pictures: 'board.buildStage.pictures', upload: 'board.buildStage.upload', done: 'board.buildStage.done' };
const PART_NAME: Record<Part | Gate, Parameters<T>[0]> = { plan: 'studio.plan', art: 'board.partArt', sound: 'common.sound', code: 'common.program', build: 'studio.build', lines: 'board.assets' };
interface Item { name: string; for?: string; prompt?: string; class?: 'game' | 'ui' | 'fx' }
type Tone = NonNullable<CanvasNode['tone']>;


const STAGES = ['plan', 'art', 'sound', 'code', 'build'] as const;
type Stage = (typeof STAGES)[number];
// One set of sizes and gaps for the whole canvas: cards of a kind are all the same size, cards in a block stand GAP apart, blocks BLOCK apart.
const GAP = 40, BLOCK = 140, TITLE = 60;
// Cards that stand one under the other in a column of the first run keep this much air between them.
const AIR = 48;
const CARD = { ask: { w: 300, h: 220 }, plan: { w: 360, h: 420 }, art: { w: 340, h: 420 }, code: { w: 340, h: 300 }, build: { w: 340, h: 300 }, review: { w: 300, h: 280 }, store: { w: 360, h: 312 }, icon: { w: 300, h: 250 }, texts: { w: 300, h: 230 } };
const TILE = { w: 160, h: 170 }, SOUND = { w: 260, h: 56 };
const TILES_WIDE = 3 * TILE.w + 2 * GAP;
// The first run stands in columns; its middle column (art, sound, program) is this wide, and pictures stand four in a line inside the art card.
const COLUMN = 420, MINI = 100;
// The classes of pictures, each under its own name inside the art card.
const GROUPS: { id: 'game' | 'ui' | 'fx'; name: Parameters<T>[0]; cols: number }[] = [
  { id: 'game', name: 'board.gameArt', cols: 4 }, { id: 'ui', name: 'board.uiArt', cols: 3 }, { id: 'fx', name: 'board.effects', cols: 2 },
];
const TILE_BORDER: Record<Tone, string> = { wait: 'border-line', now: 'border-pri', done: 'border-line', bad: 'border-err' };
// A card is given its size, not measured (so the canvas can draw at once). The height a text needs is worked out
// from its length: kana and kanji are a full letter wide, other letters about half.
const LINE_TALL = 21, HEAD_TALL = 49, PAD = 24;
const rowsOf = (text: string | undefined, width: number, size = 13) => (text ?? '').split('\n').reduce((n, line) => {
  let units = 0;
  for (const ch of line) units += ch.charCodeAt(0) > 0x2e7f ? 1 : 0.56;
  return n + Math.max(1, Math.ceil((units * size) / width));
}, 0);
/** The height of one labelled fact on a card of this inner width; nothing when it has no text. */
const factTall = (text: string | undefined, width: number) => (text ? 8 + 18 + rowsOf(text, width) * LINE_TALL : 0);
const clamp = (v: number, low: number, high: number) => Math.max(low, Math.min(high, v));
/** A screen size as its ratio, 540 by 960 as "9:16". */
const bytesText = (n: number) => (n < 1024 ? `${n} B` : n < 1048576 ? `${(n / 1024).toFixed(1)} KB` : `${(n / 1048576).toFixed(1)} MB`);

/** The project's files as folders and names with their sizes. Nothing here opens: a creator sees the layout, not the contents. */
function Tree({ files }: { files: { path: string; bytes: number }[] | null }) {
  const t = useT();
  // Folders first, then files, each level in order of name; a folder's line comes before what is in it.
  const rows = useMemo(() => {
    interface Dir { dirs: Map<string, Dir>; files: { name: string; bytes: number }[] }
    const root: Dir = { dirs: new Map(), files: [] };
    for (const f of files ?? []) {
      const parts = f.path.split('/');
      let at = root;
      for (const p of parts.slice(0, -1)) { if (!at.dirs.has(p)) at.dirs.set(p, { dirs: new Map(), files: [] }); at = at.dirs.get(p)!; }
      at.files.push({ name: parts[parts.length - 1], bytes: f.bytes });
    }
    const out: { key: string; name: string; depth: number; bytes: number | null }[] = [];
    const walk = (d: Dir, depth: number, base: string) => {
      for (const [name, sub] of [...d.dirs].sort((a, b) => a[0].localeCompare(b[0]))) { out.push({ key: base + name + '/', name, depth, bytes: null }); walk(sub, depth + 1, base + name + '/'); }
      for (const f of d.files.sort((a, b) => a.name.localeCompare(b.name))) out.push({ key: base + f.name, name: f.name, depth, bytes: f.bytes });
    };
    walk(root, 0, '');
    return out;
  }, [files]);
  return (
    <div className="min-h-0 flex-1 overflow-y-auto p-3 text-[13px]" data-file-tree>
      <p className="mb-2 text-xs text-mute">{t('board.filesNote')}</p>
      {files === null ? <Waiting text={t('common.loading')} /> : rows.length === 0 ? <p className="text-dim">{t('board.filesNone')}</p> : (
        <>
          <ul>
            {rows.map((r) => (
              <li key={r.key} className="flex items-center gap-2 py-1" style={{ paddingLeft: r.depth * 16 }} data-file={r.key}>
                {r.bytes === null ? <Folder size={15} className="shrink-0 text-pri" /> : <File size={15} className="shrink-0 text-mute" />}
                <span className={cx('min-w-0 flex-1 truncate', r.bytes === null ? 'font-medium' : 'text-dim')}>{r.name}</span>
                {r.bytes !== null && <span className="num shrink-0 text-xs text-mute">{bytesText(r.bytes)}</span>}
              </li>
            ))}
          </ul>
          <p className="mt-3 border-t border-line pt-2 text-xs text-mute" data-file-total>{t('board.filesCount', { n: files.length, size: bytesText(files.reduce((n, f) => n + f.bytes, 0)) })}</p>
        </>
      )}
    </div>
  );
}

/** How long each part of a run takes when all goes as usual, in seconds; measured on real runs. A share of the bar each. */
const USUAL = { plan: 65, art: 25, sound: 55, code: 300, change: 70, build: 25, review: 20 };
/** A part that cannot count itself is shown by the time it has been running: quick at first, ever slower, never full. */
const byTime = (seconds: number, usual: number) => Math.min(0.95, 1 - Math.exp((-1.6 * Math.max(0, seconds)) / usual));
/** Is the build tool itself at work now (and not a repair or the review after it)? */
const buildingNow = (r: Run) => { const last = r.events.filter((e) => e.step === 'build').pop(); return r.status === 'running' && !!last && (last.code === 'start' || last.code === 'rebuild'); };

/**
 * How far a run is as a whole, 0 to 1, and which of its parts are being made now. Pictures and the build count
 * themselves; the design, the sounds, the program and the review are shown by how long they have been running.
 * `nowMs` is the server's time, `built` the count of the build, 0 to 100.
 */
function progressOf(r: Run, tone: Record<Stage, Tone>, nowMs: number, built: number): { part: number; now: Stage[]; reviewing: boolean } {
  const last = (step: string, code: string) => r.events.filter((e) => e.step === step && e.code === code).pop();
  const since = (step: string, code: string) => { const e = last(step, code); return e ? (nowMs - Date.parse(e.at)) / 1000 : 0; };
  const timed = (stage: Stage, usual: number, from = 'start') => (tone[stage] === 'done' ? 1 : tone[stage] === 'now' ? byTime(since(stage, from), usual) : 0);
  const first = r.kind === 'generate';
  // The build: the tool's own count while it runs, full once the review after it has begun.
  const reviewing = r.events.some((e) => e.step === 'build' && e.code === 'review') && !r.events.some((e) => e.step === 'build' && e.code === 'reviewed');
  const reviewed = r.events.some((e) => e.step === 'build' && (e.code === 'review' || e.code === 'reviewed'));
  const build = tone.build === 'done' || reviewed ? 1 : tone.build === 'now' ? built / 100 : 0;
  const review = tone.build === 'done' ? 1 : reviewing ? byTime(since('build', 'review'), USUAL.review) : reviewed ? 1 : 0;
  const now = STAGES.filter((s) => tone[s] === 'now' && (first || s !== 'sound'));
  if (!first) {
    const change = tone.code === 'done' ? 1 : r.events.some((e) => e.step === 'code' && e.code === 'files') ? 0.92 : byTime(r.events.length ? (nowMs - Date.parse(r.events[0].at)) / 1000 : 0, USUAL.change);
    const sum = USUAL.change + USUAL.build;
    return { part: r.status === 'done' ? 1 : (change * USUAL.change + build * USUAL.build) / sum, now, reviewing };
  }
  // Pictures: the words for them first, then one picture after the other.
  const drawn = r.events.filter((e) => e.step === 'art' && (e.code === 'image' || e.code === 'image_failed')).pop();
  const art = tone.art === 'done' ? 1 : tone.art !== 'now' ? 0 : drawn ? 0.3 + 0.7 * (Number(drawn.data.i) / Math.max(1, Number(drawn.data.n))) : last('art', 'listed') ? 0.3 : 0.3 * byTime(since('art', 'start'), USUAL.art);
  const code = tone.code === 'done' ? 1 : tone.code !== 'now' ? 0 : last('code', 'files') ? 0.92 : 0.9 * byTime(since('code', 'start'), USUAL.code);
  // Art, sound and program are made side by side; together they take as long as the program, which is the longest.
  const lines = 0.15 * art + 0.1 * timed('sound', USUAL.sound) + 0.75 * code;
  const sum = USUAL.plan + USUAL.code + USUAL.build + USUAL.review;
  return { part: r.status === 'done' ? 1 : (timed('plan', USUAL.plan) * USUAL.plan + lines * USUAL.code + build * USUAL.build + review * USUAL.review) / sum, now, reviewing };
}

/** A size as a ratio people know: 9:16, 4:3; a size that has no short form is counted against a short side of 9 (9:19.6). */
const ratioOf = (w: number, h: number) => {
  const gcd = (a: number, b: number): number => (b ? gcd(b, a % b) : a);
  const g = gcd(w, h) || 1;
  if (Math.max(w, h) / g <= 21) return `${w / g}:${h / g}`;
  const long = Math.round((Math.max(w, h) / Math.min(w, h)) * 90) / 10;
  return w <= h ? `9:${long}` : `${long}:9`;
};
const active = (r: Run) => r.status === 'queued' || r.status === 'running';

/** How far a run is: the tone of each of its stages. */
function tones(r: Run): Record<Stage, Tone> {
  const has = (step: string, code: string) => r.events.some((e) => e.step === step && e.code === code);
  const out = {} as Record<Stage, Tone>;
  if (r.kind !== 'generate') {
    // A change goes through its steps one after the other.
    const order = ['plan', 'art', 'code', 'build'] as const;
    const done = [has('plan', 'done') || has('plan', 'read'), has('code', 'start') || has('code', 'kept'), has('build', 'start'), r.status === 'done'];
    if (r.status === 'done') done.fill(true);
    const at = done.indexOf(false);
    order.forEach((s, i) => { out[s] = done[i] ? 'done' : i === at && r.status === 'failed' ? 'bad' : i === at && r.status === 'running' ? 'now' : 'wait'; });
    out.sound = out.art;
    return out;
  }
  // The first generation: after the design the art, the sound and the program are made at the same time, and the
  // build waits for all three.
  const all = r.status === 'done';
  // A run from before art and sound were steps of their own noted both under the art step, and one from before
  // they were made beside the program started its program only when they were there.
  const together = all || has('art', 'made') || has('build', 'start') || (has('code', 'start') && !has('art', 'making'));
  const split = r.events.some((e) => e.step === 'sound');
  const done = {
    plan: all || has('plan', 'done'), art: split ? all || has('art', 'made') || has('build', 'start') : together,
    sound: split ? all || has('sound', 'made') || has('build', 'start') : together,
    code: all || has('code', 'done') || has('build', 'start'), build: all,
  };
  const tone = (ok: boolean, ready: boolean): Tone => (ok ? 'done' : !ready ? 'wait' : r.status === 'failed' ? 'bad' : r.status === 'running' ? 'now' : 'wait');
  out.plan = tone(done.plan, true);
  out.art = tone(done.art, done.plan); out.sound = tone(done.sound, done.plan); out.code = tone(done.code, done.plan);
  out.build = tone(done.build, done.art && done.sound && done.code);
  return out;
}

/** The top line of a box: what it is, and how it stands. */
function Head({ icon: Icon, title, tone, right }: { icon: LucideIcon; title: string; tone: Tone; right?: ReactNode }) {
  return (
    <div className={cx(GRIP, 'flex cursor-grab items-center gap-2 border-b border-line px-3 py-2.5 active:cursor-grabbing')}>
      <span className={cx('inline-flex h-7 w-7 shrink-0 items-center justify-center rounded-lg', tone === 'done' ? 'bg-ok/20 text-ok' : tone === 'now' ? 'bg-pri text-pri-ink' : tone === 'bad' ? 'bg-err/20 text-err' : 'bg-soft text-dim')}><Icon size={16} /></span>
      <span className="min-w-0 flex-1 truncate font-medium">{title}</span>
      {right}
      {tone === 'done' ? <Check size={16} className="shrink-0 text-ok" /> : tone === 'now' ? <Loader size={16} className="shrink-0 animate-spin text-pri" style={{ animationDuration: '2.4s' }} />
        : tone === 'bad' ? <CircleAlert size={16} className="shrink-0 text-err" /> : <CircleDashed size={16} className="shrink-0 text-mute" />}
    </div>
  );
}
const Body = ({ children, className, onOpen }: { children: ReactNode; className?: string; onOpen?: () => void }) => (
  // A card that can be opened is opened by a press anywhere on it but on its buttons.
  <div onClick={onOpen && ((e) => { if (!(e.target as HTMLElement).closest('button, a, textarea')) onOpen(); })}
    className={cx(OWN_WHEEL, 'h-[calc(100%-49px)] select-text overflow-y-auto p-3 text-[13px] leading-relaxed', onOpen ? 'cursor-pointer' : 'cursor-auto', className)}>{children}</div>
);
const Waiting = ({ text }: { text: string }) => <div className="text-mute">{text}</div>;
function Fact({ label, children }: { label: string; children: ReactNode }) {
  if (!children) return null;
  return <div className="mt-2 first:mt-0"><div className="text-xs text-mute">{label}</div><div className="text-dim">{children}</div></div>;
}
/** What the steps of one stage said so far, oldest first. */
function Lines({ run, steps }: { run: Run; steps: string[] }) {
  const t = useT();
  const lang = useLang().lang;
  const lines = run.events.filter((e) => steps.includes(e.step)).map((e) => ({ id: e.id, text: e.code === 'files' ? t('board.wroteFiles', e.data) : e.code === 'kept' ? t('board.programKept') : eventText(e, t, lang) })).filter((l) => l.text);
  return <ol className="space-y-1">{lines.map((l, i) => <li key={l.id} className={i === lines.length - 1 ? 'text-ink' : 'text-dim'}>{l.text}</li>)}</ol>;
}

export function BoardPage({ id }: { id: string }) {
  const t = useT();
  const lang = useLang().lang;
  const { reload: reloadMe, me } = useSession();
  const [board, setBoard] = useState<Board | null>(null);
  const [error, setError] = useState<ApiError | null>(null);
  const [turn, setTurn] = useState(0);
  const [ask, setAsk] = useState('');
  const [busy, setBusy] = useState(false);
  // The picture or sound that is open in the window where it can be looked at and made again.
  const [shown, setShown] = useState<{ kind: Kind; item: Item } | null>(null);
  const [shop, setShop] = useState<Shop | null>(null);
  // The manual or the description, open in the window where it is read, changed and confirmed.
  const [text, setText] = useState<TextKind | null>(null);
  const tab = useBoards((s) => s.tab), setTab = useBoards((s) => s.setTab);
  const [tree, setTree] = useState<{ path: string; bytes: number }[] | null>(null);
  const [words, setWords] = useState('');
  const askBox = useRef<HTMLTextAreaElement>(null);
  // The step that is open in the window where it can be read and made again, with the words added to it.
  const [detail, setDetail] = useState<Open | null>(null);
  const [note, setNote] = useState('');
  const auto = useBoards((s) => s.auto), setAuto = useBoards((s) => s.setAuto);
  const chat = useBoards((s) => s.chat), setChat = useBoards((s) => s.setChat);
  // The screen the game is tried on: its own size, or a phone, tablet or monitor with its edges.
  const deviceId = useBoards((s) => s.device), turned = useBoards((s) => s.turned), setDevice = useBoards((s) => s.setDevice);
  const device = DEVICES.find((d) => d.id === deviceId) ?? DEVICES[0];
  const gameFrame = useRef<HTMLIFrameElement>(null);
  const [frameTurn, setFrameTurn] = useState(0);
  // The card the canvas is asked to bring into view, from a press on a line of the requests.
  const [look, setLook] = useState<{ id: string; n: number } | null>(null);
  const see = useCallback((card: string) => setLook((l) => ({ id: card, n: (l?.n ?? 0) + 1 })), []);
  const talk = useRef<HTMLDivElement>(null);
  // When the step that was announced starts by itself, by this device's clock.
  const [startsAt, setStartsAt] = useState(0);
  const [, tick] = useState(0);
  // How far the server's clock is ahead of this device's, in milliseconds.
  const ahead = useRef(0);
  const open = useCallback((kind: Kind, item: Item) => { setShown({ kind, item }); setWords(item.prompt ?? ''); }, []);

  // Asked again every moment while something is being made, and once more whenever something was sent.
  useEffect(() => {
    let alive = true, timer: ReturnType<typeof setTimeout> | undefined;
    const load = async () => {
      let again = false, every = 1500;
      try {
        const b = await api<Board>(`/studio/games/${id}/board`);
        if (!alive) return;
        setBoard(b); setError(null);
        ahead.current = Date.parse(b.now) - Date.now();
        setStartsAt(b.flow.soon ? Date.now() + b.flow.soon.leftMs : 0);
        again = b.jobs.some(active);
        // A run that waits for the creator changes only when they act, so it is asked about less often.
        every = b.flow.wait ? 4000 : 1500;
      } catch (e) { if (alive) { setError(e as ApiError); again = (e as ApiError).status === 0; } }
      if (alive && again) timer = setTimeout(load, every);
    };
    void load();
    return () => { alive = false; clearTimeout(timer); };
  }, [id, turn]);
  // The seconds of the countdown.
  useEffect(() => {
    if (!startsAt) return;
    const timer = setInterval(() => tick((n) => n + 1), 250);
    return () => clearInterval(timer);
  }, [startsAt]);

  const working = !!board?.jobs.some(active);
  // The build tool counts in jumps: a long check, a long compile. Between two jumps the bar creeps on a little, so
  // that it does not look stuck; it never moves back.
  const crept = useRef({ job: 0, p: -1, at: 0, shown: 0 });
  const builtOf = (run: Run): number => {
    const c = crept.current, p = run.build?.p ?? 0, now = Date.now();
    if (c.job !== run.id || p < c.p) Object.assign(c, { job: run.id, p: -1, shown: 0 });
    if (p !== c.p) { c.p = p; c.at = now; }
    c.shown = Math.max(c.shown, p, Math.min(99, p + 24 * byTime((now - c.at) / 1000, 14)));
    return Math.floor(c.shown);
  };
  // The progress of a run moves with the seconds.
  useEffect(() => {
    if (!working) return;
    const timer = setInterval(() => tick((n) => n + 1), 1000);
    return () => clearInterval(timer);
  }, [working]);
  // The game is told how much of each edge the chosen screen takes, in the points of its own frame. It listens only
  // once it has started, so it is told a few times after the frame loaded or the screen changed.
  const screenNow = board ? screenOf(device, (board.game.screen[0] >= board.game.screen[1]) !== turned) : null;
  const frameScale = screenNow ? (screenNow.w >= screenNow.h ? 560 : 320) / screenNow.w : 1;
  const told = screenNow ? [screenNow.edges.top, screenNow.edges.right, screenNow.edges.bottom, screenNow.edges.left].map((v) => Math.round(v * frameScale * 10) / 10).join(',') : '0,0,0,0';
  useEffect(() => {
    const [top, right, bottom, left] = told.split(',').map(Number);
    const say = () => gameFrame.current?.contentWindow?.postMessage({ mw: 'safe_area', top, right, bottom, left }, '*');
    say();
    const timers = [300, 1000, 2500, 5000].map((ms) => setTimeout(say, ms));
    return () => timers.forEach(clearTimeout);
  }, [told, frameTurn]);
  // The list of files is fetched when its tab is shown, and again whenever a run has changed the game.
  const done = board?.jobs.filter((j) => j.status === 'done').length ?? 0;
  useEffect(() => {
    if (tab !== 'files' || !chat) return;
    let live = true;
    api<{ files: { path: string; bytes: number }[] }>(`/studio/games/${id}/tree`).then((r) => { if (live) setTree(r.files); }).catch(() => { if (live) setTree([]); });
    return () => { live = false; };
  }, [tab, chat, id, done]);
  // The newest request is kept in view.
  const asked = board?.jobs.length ?? 0;
  useEffect(() => { if (chat && talk.current) talk.current.scrollTop = talk.current.scrollHeight; }, [asked, chat]);
  const lastStatus = board?.jobs[board.jobs.length - 1]?.status;
  // The credit in the page frame follows once a run has been paid for.
  useEffect(() => { if (lastStatus === 'done') reloadMe(); }, [lastStatus, reloadMe]);

  const send = useCallback(async () => {
    if (ask.trim().length < 4) { toast(t('studio.sayWhatShouldChange'), true); return; }
    setBusy(true);
    try { await api(`/studio/games/${id}/edit`, { ask: ask.trim() }); setAsk(''); setTurn((n) => n + 1); }
    catch (e) { toast(errorText(e, t), true); } finally { setBusy(false); }
  }, [ask, id, t]);
  const again = useCallback(async (what: { kind: Kind | 'store' | 'texts'; name: string; prompt?: string; use?: number }) => {
    if (what.kind !== 'texts' && what.use === undefined && (what.prompt ?? '').trim().length < 4) { toast(t('board.sayHowItShouldBe'), true); return; }
    setBusy(true);
    try { await api(`/studio/games/${id}/redo`, what); setShown(null); setShop(null); setTurn((n) => n + 1); }
    catch (e) { toast(errorText(e, t), true); } finally { setBusy(false); }
  }, [id, t]);
  const flowDo = useCallback(async (what: Record<string, unknown>) => {
    setBusy(true);
    try { await api(`/studio/games/${id}/flow`, what); setDetail(null); setTurn((n) => n + 1); }
    catch (e) { toast(errorText(e, t), true); } finally { setBusy(false); }
  }, [id, t]);
  const switchAuto = useCallback((on: boolean) => { setAuto(on); void flowDo({ do: 'auto', on }); }, [setAuto, flowDo]);
  const rerun = useCallback(async (part: Open, words: string) => {
    if (part === 'plan' && words.trim().length < 4) { toast(t('studio.describeYourGameFirst'), true); return; }
    setBusy(true);
    try { await api(`/studio/games/${id}/rerun`, { part, note: words.trim() }); setDetail(null); setTurn((n) => n + 1); }
    catch (e) { toast(errorText(e, t), true); } finally { setBusy(false); }
  }, [id, t]);
  const retry = useCallback(async () => {
    setBusy(true);
    try { await api(`/studio/games/${id}/retry`, {}); setTurn((n) => n + 1); }
    catch (e) { toast(errorText(e, t), true); } finally { setBusy(false); }
  }, [id, t]);
  const submit = useCallback(async () => {
    try { await api(`/studio/games/${id}/submit`, {}); toast(t('studio.sentForReview')); setTurn((n) => n + 1); } catch (e) { toast(errorText(e, t), true); }
  }, [id, t]);

  // The address carries the number of the newest run, so that a picture made again is fetched again.
  const stamp = board?.jobs.filter((j) => j.status === 'done').pop()?.id ?? 0;
  const file = useCallback((path: string, from: 'assets' | 'old' = 'assets') => `/api/studio/games/${id}/files/${from}/${path}?v=${stamp}`, [id, stamp]);
  const listen = useCallback((path: string, from: 'assets' | 'old' = 'assets') => { void new Audio(file(path, from)).play().catch(() => toast(t('board.cannotPlaySound'), true)); }, [file, t]);

  const { nodes, edges, titles } = useMemo(() => {
    const nodes: CanvasNode[] = [], edges: CanvasEdge[] = [], titles: CanvasTitle[] = [];
    if (!board || board.jobs.length === 0) return { nodes, edges, titles };
    const { game, plan, art, flow } = board;
    const stale = (part: Part) => flow.stale.includes(part);
    const old = (part: Part) => (stale(part) ? <Pill tone="warn">{t('board.stale')}</Pill> : null);
    const see = (part: Open, first: boolean) => (first ? () => { setDetail(part); setNote(part === 'plan' ? flow.notes.plan || board.jobs[0].ask : part === 'build' ? '' : flow.notes[part]); } : undefined);
    const say = (v?: Texts) => v?.[lang] ?? v?.en ?? '';
    const made = (kind: string, name: string) => board.assets.find((a) => a.name === name && (kind === 'image' ? a.kind === 'image' : a.kind !== 'image'));

    // What each run has to show, before anything gets a place: the places depend on all the runs together.
    const rows = board.jobs.map((run, index) => {
      const tone = tones(run), first = run.kind === 'generate';
      // The pictures of this run: the whole list for the first one, later only what a change added.
      const drawn = new Set(run.events.filter((e) => e.step === 'art' && e.code === 'image').map((e) => String(e.data.name)));
      const failed = new Set(run.events.filter((e) => e.step === 'art' && e.code === 'image_failed').map((e) => String(e.data.name)));
      const listed = run.events.find((e) => e.step === 'art' && e.code === 'listed');
      const again = run.redo;
      // The first run shows everything the design asks for from the moment the design is there; a change only what it added.
      const pictures = art?.images.length ? art.images : plan?.pictures ?? [];
      const wanted = first ? pictures : pictures.filter((i) => drawn.has(i.name) || failed.has(i.name) || (again?.kind === 'image' && again.name === i.name));
      const all = art?.sounds.length || art?.music ? [...(art?.sounds ?? []), ...(art?.music ? [art.music] : [])] : plan?.sounds ?? [];
      // A run that made one sound again shows that sound.
      const sounds = first ? all : again && again.kind !== 'image' ? all.filter((x) => x.name === again.name) : [];
      return { run, index, tone, first, failed, listed, wanted, sounds };
    });

    // The game is shown on the chosen screen, held the way the game is made for unless it was turned. The card is as
    // wide as before; the edges of the screen are scaled with it.
    const [gw, gh] = game.screen;
    const sideways = (gw >= gh) !== turned;
    const on = screenOf(device, sideways);
    const playW = (on ? on.w >= on.h : gw >= gh) ? 560 : 320, shownH = Math.round(on ? (playW * on.h) / on.w : (playW * gh) / gw), playH = shownH + HEAD_TALL;
    const scale = on ? playW / on.w : 1;
    const inset = on ? { top: on.edges.top * scale, right: on.edges.right * scale, bottom: on.edges.bottom * scale, left: on.edges.left * scale } : null;
    const hasEdges = !!inset && inset.top + inset.right + inset.bottom + inset.left > 0;
    const step = (w: number) => w + BLOCK;

    const lastRun = board.jobs[board.jobs.length - 1];
    let y = 0;
    for (const { run, index, tone, first, failed, listed, wanted, sounds } of rows) {
      const k = `r${run.id}-`;
      const line = (from: string, to: string) => { const target = nodes.find((n) => n.id === k + to); edges.push({ from: k + from, to: k + to, tone: target?.tone === 'done' ? 'done' : target?.tone === 'now' ? 'now' : 'wait' }); };
      const small = first ? 0 : 1;
      const edge = (v: Tone): CanvasEdge['tone'] => (v === 'done' ? 'done' : v === 'now' ? 'now' : 'wait');
      // The pictures of the first run, class by class; they are shown inside the art card.
      const groups = first ? GROUPS.map((g) => ({ ...g, items: wanted.filter((i) => (i.class ?? 'game') === g.id) })).filter((g) => g.items.length > 0) : [];
      const soundOn = first && sounds.length > 0;
      // Where the cards of this run stand. The first run: four columns from left to right, the idea over the design,
      // then art, sound and program one under the other, then the build over the game, then the review.
      // A change: one row.
      // How tall each card of the first run has to be for what it shows.
      const say0 = (v?: Texts) => v?.[lang] ?? v?.en ?? '';
      const inner = (w: number) => w - PAD - 8;
      const linesOf = (stage: string) => run.events.filter((e) => e.step === stage).length;
      const faultTall = (stage: Stage) => (tone[stage] === 'bad' ? 120 : 0);
      const askTall = clamp(HEAD_TALL + PAD + rowsOf(run.ask, inner(CARD.ask.w)) * LINE_TALL + 34, 130, 360);
      const planTall = !plan || tone.plan !== 'done' ? 200 + faultTall('plan') : clamp(HEAD_TALL + PAD + 26 + rowsOf(say0(plan.title), inner(CARD.plan.w), 16) * 2 + rowsOf(say0(plan.blurb), inner(CARD.plan.w)) * LINE_TALL
        + [plan.loop, plan.end, plan.difficulty, plan.actions.map((a) => a.does).filter(Boolean).join(' / '), ' '].reduce((n, text) => n + factTall(text, inner(CARD.plan.w)), 0) + 12, 220, 680);
      const artReady = !!art && (!!listed || tone.art === 'done' || stale('art'));
      const artTall = !artReady ? 200 + faultTall('art') : clamp(HEAD_TALL + PAD + factTall(art!.style, inner(COLUMN)) + factTall(art!.view, inner(COLUMN)) + (art!.palette.length ? 38 : 0) + (wanted.length === 0 ? 30 : 0)
        + groups.reduce((n, g) => n + 34 + Math.ceil(g.items.length / 4) * (MINI + 8), 0) + faultTall('art') + 12, 200, 820);
      const codeTall = clamp(HEAD_TALL + PAD + Math.max(1, linesOf('code')) * 26 + 52 + faultTall('code'), 150, 420);
      const buildTall = clamp(HEAD_TALL + PAD + Math.max(1, linesOf('build')) * 26 + 24 + faultTall('build'), 150, 420);
      const soundTall = clamp(49 + 28 + sounds.length * 52, 160, 420);
      const X = { ask: 0, plan: 0, art: 0, tiles: 0, code: 0, build: 0, play: 0, review: 0 };
      const Y = { ask: y, plan: y, art: y, sound: y, code: y, build: y, play: y };
      if (first) {
        Y.plan = y + askTall + AIR;
        X.art = X.code = Math.max(CARD.ask.w, CARD.plan.w) + BLOCK;
        Y.sound = y + artTall + AIR;
        Y.code = soundOn ? Y.sound + soundTall + AIR : Y.sound;
        X.build = X.play = X.art + COLUMN + BLOCK;
        Y.play = y + buildTall + AIR;
        X.review = X.play + Math.max(CARD.build.w, playW) + BLOCK;
      } else {
        X.plan = step(CARD.ask.w);
        X.art = X.plan + step(CARD.plan.w);
        X.tiles = X.art + step(CARD.art.w);
        X.code = wanted.length + sounds.length > 0 ? X.tiles + step(TILES_WIDE) : X.tiles;
        X.build = X.code + step(CARD.code.w);
        X.play = X.build + step(CARD.build.w);
        X.review = X.play + step(playW);
      }
      const canRetry = first && run.status === 'failed' && !working;
      // What went wrong, on the card of the step it went wrong in, with the way to go on from there.
      const fault = (stage: Stage) => tone[stage] === 'bad' && (
        <div className="mt-3">
          <div className="text-err" data-run-error>{t(ERROR_TEXT[run.error ?? ''] ?? 'studio.theGenerationFailedNothing')}</div>
          {canRetry && <Button kind="primary" size="sm" className="mt-2" data-action="retry" disabled={busy} onClick={() => void retry()}><RefreshCw size={15} />{t('board.retryFromHere')}</Button>}
          {canRetry && <p className="mt-1.5 text-xs text-mute">{t('board.retryKeeps')}</p>}
        </div>
      );

      nodes.push({ id: k + 'ask', x: X.ask, y, w: CARD.ask.w, h: first ? askTall : CARD.ask.h, tone: 'done', content: (
        <>
          <Head icon={first ? Lightbulb : run.redo ? (run.redo.use === null ? RefreshCw : Undo2) : Pencil} tone="done"
            title={first ? t('board.idea') : run.redo ? t(run.redo.use === null ? 'board.madeAgain' : 'board.broughtBack', { name: run.redo.kind === 'texts' ? t('texts.both') : run.redo.kind === 'store' ? t(run.redo.name === 'icon' ? 'board.icon' : 'board.store') : run.redo.name }) : t('board.change', { n: index + 1 })} />
          <Body>
            <div className="whitespace-pre-wrap text-ink">{run.ask}</div>
            <div className="num mt-2 text-xs text-mute" data-run-cost>{t('board.spent', { cost: usd(run.costMicro) })}</div>
          </Body>
        </>
      ) });

      nodes.push({ id: k + 'plan', x: X.plan, y: Y.plan, w: CARD.plan.w, h: small ? CARD.ask.h : planTall, tone: tone.plan, content: (
        <>
          <Head icon={MessageSquareText} title={t('studio.plan')} tone={tone.plan} />
          <Body onOpen={plan ? see('plan', first) : undefined}>
            {!first ? <Lines run={run} steps={['plan']} /> : tone.plan !== 'done' || !plan ? <Waiting text={tone.plan === 'now' ? t('job.planStart') : t('board.notYet')} /> : (
              <>
                <div className="text-base font-semibold text-ink">{say(plan.title)}</div>
                <div className="text-dim">{say(plan.blurb)}</div>
                <Fact label={t('board.howToPlay')}>{plan.loop}</Fact>
                <Fact label={t('board.howItEnds')}>{plan.end}</Fact>
                <Fact label={t('board.difficulty')}>{plan.difficulty}</Fact>
                <Fact label={t('board.controls')}>{plan.actions.length ? plan.actions.map((a) => a.does).filter(Boolean).join(' / ') : null}</Fact>
                <Fact label={t('board.needed')}>{t('board.listCounts', { images: wanted.length, sounds: sounds.length })}</Fact>
              </>
            )}
            {fault('plan')}
          </Body>
        </>
      ) });
      if (first) edges.push({ from: k + 'ask', to: k + 'plan', tone: edge(tone.plan), down: true }); else line('ask', 'plan');

      // How the pictures and sounds of this run are getting on, and how one of them is drawn: inside the art and
      // sound cards for the first run, as cards of their own in the row of a change.
      const making: Tone = first ? tone.art : tone.code !== 'wait' ? 'done' : tone.art;
      const sounding: Tone = first ? tone.sound : making;
      const pictureTone = (item: (typeof wanted)[number]): Tone => { const a = made('image', item.name); return (failed.has(item.name) && !a) || a?.placeholder ? 'bad' : a ? 'done' : making === 'now' ? 'now' : 'wait'; };
      const picture = (item: (typeof wanted)[number], grip = false) => {
        const a = made('image', item.name), bad = pictureTone(item) === 'bad';
        return (
          <button type="button" data-tile="image" data-class={item.class ?? 'game'} data-stand-in={a?.placeholder ? '' : undefined} disabled={!a} title={a?.placeholder ? t('board.standIn') : item.for} onClick={() => open('image', item)} className={cx(grip && GRIP, 'flex h-full w-full flex-col text-left')}>
            <span className="flex min-h-0 flex-1 items-center justify-center bg-soft">
              {a?.placeholder ? <CircleAlert size={22} className="text-err" /> : a ? <img src={file(`img/${item.name}.png`)} alt={item.name} className="fade-in max-h-full max-w-full object-contain" /> : bad ? <CircleAlert size={22} className="text-err" /> : <CircleDashed size={22} className="text-mute" />}
            </span>
            <span className="truncate px-2 py-1.5 text-xs text-dim">{item.name}</span>
          </button>
        );
      };
      const soundTone = (item: (typeof sounds)[number]): Tone => { const a = made('sound', item.name); return a?.placeholder ? 'bad' : a ? 'done' : sounding === 'now' ? 'now' : 'wait'; };
      const sound = (item: (typeof sounds)[number], grip = false) => {
        const a = made('sound', item.name);
        return (
          <div className={cx(grip && GRIP, 'flex h-full items-center gap-2 px-2')} data-tile="sound">
            <button type="button" aria-label={t('board.listen')} title={item.prompt} disabled={!a} onClick={() => a && listen(a.file)}
              className={cx('inline-flex h-8 w-8 shrink-0 items-center justify-center rounded-full', a ? 'bg-pri-s text-pri hover:bg-pri hover:text-pri-ink' : 'bg-soft text-mute')}>{a?.kind === 'music' ? <Music size={15} /> : <Volume2 size={15} />}</button>
            <span className="min-w-0 shrink-0 truncate text-[13px] text-ink">{item.name}</span>
            <span className="min-w-0 flex-1 truncate text-xs text-mute">{item.for}</span>
            <button type="button" data-action="redo-sound" aria-label={t('board.makeAgain')} title={t('board.makeAgain')} disabled={!a} onClick={() => a && open(a.kind as Kind, item)}
              className="inline-flex h-8 w-8 shrink-0 items-center justify-center rounded-lg text-dim hover:bg-soft hover:text-ink disabled:opacity-40"><Pencil size={15} /></button>
          </div>
        );
      };

      nodes.push({ id: k + 'art', x: X.art, y: Y.art, w: first ? COLUMN : CARD.art.w, h: first ? artTall : CARD.ask.h, tone: tone.art, content: (
        <>
          <Head icon={Palette} title={t(first ? 'board.partArt' : 'studio.artAndSound')} tone={tone.art} right={first ? old('art') : null} />
          <Body onOpen={art ? see('art', first) : undefined}>
            {!first ? <Lines run={run} steps={['art']} /> : !art || (!listed && !stale('art') && tone.art !== 'done') ? <Waiting text={tone.art === 'now' ? t('job.artStart') : t('board.notYet')} /> : (
              <>
                <Fact label={t('board.style')}>{art.style}</Fact>
                <Fact label={t('board.view')}>{art.view}</Fact>
                {art.palette.length > 0 && <div className="mt-2 flex flex-wrap gap-1.5">{art.palette.map((c, i) => <span key={i} title={c.role} className="h-6 w-6 rounded-md border border-line" style={{ background: /^#[0-9a-f]{3,8}$/i.test(c.hex ?? '') ? c.hex : 'transparent' }} />)}</div>}
                {wanted.length === 0 && <div className="mt-2 text-mute">{t('board.drawnWithShapes')}</div>}
              </>
            )}
            {groups.map((g) => (
              <div key={g.id} className="mt-3" data-group={g.id}>
                <div className="mb-1.5 text-xs font-medium text-mute">{t(g.name, { n: g.items.length })}</div>
                <div className="grid grid-cols-4 gap-2">{g.items.map((item) => <div key={item.name} className={cx('overflow-hidden rounded-lg border', TILE_BORDER[pictureTone(item)])} style={{ height: MINI }}>{picture(item)}</div>)}</div>
              </div>
            ))}
            {fault('art')}
          </Body>
        </>
      ) });
      line('plan', 'art');

      // The sounds of the first run: one card under the art, every sound a line in it.
      if (soundOn) {
        nodes.push({ id: k + 'sound', x: X.art, y: Y.sound, w: COLUMN, h: soundTall, tone: sounding, content: (
          <>
            <Head icon={Volume2} title={t('board.sounds', { n: sounds.length })} tone={sounding} right={old('sound')} />
            <Body onOpen={see('sound', true)}>
              <div className="space-y-2">{sounds.map((item) => <div key={item.name} className={cx('h-11 rounded-lg border', TILE_BORDER[soundTone(item)])}>{sound(item)}</div>)}</div>
              {fault('sound')}
            </Body>
          </>
        ) });
        edges.push({ from: k + 'plan', to: k + 'sound', tone: edge(tone.sound) });
      }
      // A change shows the few pictures and sounds it made as cards of their own in its row.
      const imagesTall = first ? 0 : Math.ceil(wanted.length / 3) * (TILE.h + GAP);
      if (!first) {
        wanted.forEach((item, i) => nodes.push({ id: `${k}img-${item.name}`, x: X.tiles + (i % 3) * (TILE.w + GAP), y: y + Math.floor(i / 3) * (TILE.h + GAP), ...TILE, tone: pictureTone(item), content: picture(item, true) }));
        sounds.forEach((item, i) => nodes.push({ id: `${k}snd-${item.name}`, x: X.tiles + (i % 2) * (SOUND.w + GAP), y: y + imagesTall + Math.floor(i / 2) * (SOUND.h + GAP / 2), ...SOUND, tone: soundTone(item), content: sound(item, true) }));
      }
      const tilesTall = first ? 0 : Math.max(0, imagesTall + Math.ceil(sounds.length / 2) * (SOUND.h + GAP / 2) - (sounds.length ? GAP / 2 : GAP));
      const tiles = nodes.filter((n) => n.id.startsWith(k + 'img-') || n.id.startsWith(k + 'snd-')).map((n) => n.id.slice(k.length));

      nodes.push({ id: k + 'code', x: X.code, y: Y.code, w: first ? COLUMN : CARD.code.w, h: first ? codeTall : CARD.code.h, tone: tone.code, content: (
        <>
          <Head icon={Code2} title={t('common.program')} tone={tone.code} right={first ? old('code') : null} />
          <Body onOpen={plan ? see('code', first) : undefined}>
            {tone.code === 'wait' ? <Waiting text={t('board.notYet')} /> : <Lines run={run} steps={['code']} />}
            {run.id === lastRun.id && game.playable && !working && <Button size="sm" className="mt-3" data-action="change-program" onClick={() => { setChat(true); setTimeout(() => askBox.current?.focus(), 50); }}><Pencil size={15} />{t('board.changeProgram')}</Button>}
            {fault('code')}
          </Body>
        </>
      ) });
      nodes.push({ id: k + 'build', x: X.build, y: Y.build, w: CARD.build.w, h: first ? buildTall : CARD.build.h, tone: tone.build, content: (
        <>
          <Head icon={Hammer} title={t('studio.build')} tone={tone.build} />
          <Body onOpen={plan ? see('build', first) : undefined}>
            {/* While the build tool runs, its own count; during a repair or the review, which cannot be counted, the gliding bar. */}
            {tone.build === 'now' && (buildingNow(run) && run.build
              ? <div className="mb-3" data-build-progress={builtOf(run)}><Meter value={builtOf(run) / 100} /><div className="num mt-1.5 flex justify-between text-xs text-dim"><span>{t(BUILD_STAGE[run.build.s] ?? 'board.buildStage.start')}</span><span>{builtOf(run)}%</span></div></div>
              : <div className="mb-3 h-1.5 overflow-hidden rounded-full bg-line"><div className="calm-bar h-full w-2/5 rounded-full bg-pri" /></div>)}
            {tone.build === 'wait' ? <Waiting text={t('board.notYet')} /> : <Lines run={run} steps={['build']} />}
            {fault('build')}
          </Body>
        </>
      ) });
      if (first) {
        // The program starts from the design like the art and the sound; all three lead into the build.
        edges.push({ from: k + 'plan', to: k + 'code', tone: edge(tone.code) });
        for (const id of ['art', soundOn ? 'sound' : '', 'code'].filter(Boolean)) edges.push({ from: k + id, to: k + 'build', tone: edge(tone.build) });
      } else {
        const after: CanvasEdge['tone'] = tone.code === 'wait' ? 'wait' : 'done';
        for (const tile of tiles) { line('art', tile); edges.push({ from: k + tile, to: k + 'code', tone: after }); }
        if (tiles.length === 0) line('art', 'code');
        line('code', 'build');
      }

      let tall = first ? Math.max(Y.plan + planTall + (index === 0 ? AIR + CARD.store.h : 0), Y.code + codeTall) - y : Math.max(CARD.ask.h, CARD.code.h, tilesTall);
      if (index === 0) {
        // The game and its review belong to the whole board, so they stand at the end of the first row; the newest build leads to them.
        const ready = game.playable && lastRun.status !== 'running';
        nodes.push({ id: 'play', x: X.play, y: Y.play, w: playW, h: playH, tone: ready ? 'done' : 'wait', content: (
          <>
            <Head icon={Play} title={t('studio.tryIt')} tone={ready ? 'done' : 'wait'} right={<><span className="num rounded-full bg-soft px-2 py-0.5 text-xs text-dim" data-ratio>{on ? ratioOf(on.w, on.h) : ratioOf(gw, gh)}</span>{ready ? <button type="button" className="text-xs text-pri hover:underline" onClick={() => navigate('/g/' + game.id)}>{t('board.openGamePage')}</button> : null}</>} />
            <div className={cx(OWN_WHEEL, 'nodrag relative h-[calc(100%-49px)] overflow-hidden bg-black')} data-device={device.id} style={{ borderRadius: device.look === 'phone' ? playW * (sideways ? 0.06 : 0.11) : device.look === 'tablet' ? 18 : undefined }}>
              {ready ? <iframe ref={gameFrame} onLoad={() => setFrameTurn((n) => n + 1)} key={lastRun.id + lastRun.status} data-board-game src={playUrl(game.id, 'index.html') + '?v=' + lastRun.id} title={game.title} allow="fullscreen; gamepad; autoplay" sandbox="allow-scripts allow-same-origin allow-pointer-lock" className="h-full w-full border-0" />
                : <div className="flex h-full items-center justify-center p-4 text-center text-[13px] text-mute">{working ? t('board.playWhenBuilt') : t('studio.notBuiltYet')}</div>}
              {/* What the screen itself takes away, drawn over the game: the camera island and the home bar of a phone, and the line of the safe area. Presses go through to the game. */}
              {hasEdges && inset && <div className="pointer-events-none absolute border border-dashed border-white/50" data-safe-line style={{ top: inset.top, right: inset.right, bottom: inset.bottom, left: inset.left }} />}
              {device.look === 'phone' && (sideways
                ? <><div className="pointer-events-none absolute rounded-full bg-black ring-1 ring-white/15" data-island style={{ left: 14 * scale, top: '50%', width: 37 * scale, height: 126 * scale, marginTop: -63 * scale }} />
                  <div className="pointer-events-none absolute rounded-full bg-white/70" style={{ bottom: 6 * scale, left: '50%', width: 220 * scale, height: 5 * scale, marginLeft: -110 * scale }} /></>
                : <><div className="pointer-events-none absolute rounded-full bg-black ring-1 ring-white/15" data-island style={{ top: 14 * scale, left: '50%', width: 126 * scale, height: 37 * scale, marginLeft: -63 * scale }} />
                  <div className="pointer-events-none absolute rounded-full bg-white/70" style={{ bottom: 8 * scale, left: '50%', width: 140 * scale, height: 5 * scale, marginLeft: -70 * scale }} /></>)}
            </div>
          </>
        ) });
        // The game stands under the first build; the build of a later change reaches it from its row.
        edges.push({ from: `r${lastRun.id}-build`, to: 'play', tone: ready ? 'done' : 'wait', down: lastRun.id === run.id });
        // The store picture hangs under the design: it is drawn from it, together with the art.
        const coverFailed = !board.cover && run.events.some((e) => e.step === 'art' && e.code === 'cover_failed');
        const storeTone: Tone = board.cover ? 'done' : coverFailed ? 'bad' : tone.art === 'now' ? 'now' : 'wait';
        const storeY = first ? Y.plan + planTall + AIR : y + Math.max(CARD.ask.h, CARD.code.h, tilesTall) + AIR;
        nodes.push({ id: 'store', x: X.plan, y: storeY, ...CARD.store, tone: storeTone, content: (
          <>
            <Head icon={ImageIcon} title={t('board.store')} tone={storeTone} right={<span className="num rounded-full bg-soft px-2 py-0.5 text-xs text-dim">16:9</span>} />
            <Body onOpen={plan ? () => { setShop('cover'); setWords(board.store?.cover ?? ''); } : undefined}>
              {board.cover
                ? <img src={`/api/studio/games/${id}/files/cover.png?v=${stamp}`} alt="" data-cover draggable={false} className="aspect-video w-full rounded-lg border border-line object-cover" />
                : <div className="flex aspect-video w-full items-center justify-center rounded-lg border border-dashed border-line p-3 text-center text-mute" data-cover-none>{t(storeTone === 'now' || !plan || working ? 'board.storeWaiting' : 'board.storeMissing')}</div>}
            </Body>
          </>
        ) });
        edges.push({ from: k + 'plan', to: 'store', tone: edge(storeTone), down: first });
        if (!first) tall = Math.max(tall, storeY - y + CARD.store.h);
        // The icon hangs under the design too, beside the store picture: both are drawn from it. Nobody has to make one, so nothing waits for it.
        const iconTone: Tone = board.icon ? 'done' : 'wait';
        nodes.push({ id: 'icon', x: X.plan - CARD.icon.w - GAP, y: storeY, ...CARD.icon, tone: iconTone, content: (
          <>
            <Head icon={AppWindow} title={t('board.icon')} tone={iconTone} right={<span className="rounded-full bg-soft px-2 py-0.5 text-xs text-dim">{t('board.iconOptional')}</span>} />
            <Body>
              {board.icon
                ? <div className="flex items-center gap-3"><img src={`/api/studio/games/${id}/files/icon.png?v=${stamp}`} alt="" data-icon draggable={false} className="h-24 w-24 shrink-0 rounded-[22%] border border-line object-cover" />
                  <Button size="sm" disabled={!plan} onClick={() => { setShop('icon'); setWords(board.store?.icon ?? ''); }}><RefreshCw size={15} />{t('board.makeAgain')}</Button></div>
                : <><div className="text-dim">{t('board.iconNote')}</div>
                  <Button size="sm" className="mt-3" data-action="make-icon" disabled={!plan || !game.playable} onClick={() => { setShop('icon'); setWords(board.store?.icon ?? ''); }}><AppWindow size={15} />{t('board.iconMake')}</Button></>}
            </Body>
          </>
        ) });
        edges.push({ from: k + 'plan', to: 'icon', tone: iconTone, down: true });
        // What the game page tells players stands above the review: the manual and the description are written from
        // the finished game, and both have to be confirmed before the game can be sent in.
        const texts = board.texts, hasManual = Object.keys(texts.manual).length > 0, hasAbout = Object.keys(texts.about).length > 0;
        const writing = board.jobs.some((j) => active(j) && j.events.some((e) => e.step === 'texts' && e.code === 'start') && !j.events.some((e) => e.step === 'texts' && e.code !== 'start'));
        const textsReady = hasManual && hasAbout && texts.manualOk && texts.aboutOk;
        const textsTone: Tone = textsReady ? 'done' : writing ? 'now' : 'wait';
        const locked = game.status === 'review' || game.status === 'listed';
        const textRow = (which: TextKind, has: boolean, ok: boolean) => (
          <div className="flex items-center justify-between gap-2 rounded-lg border border-line px-2.5 py-2" data-text-row={which}>
            <div className="min-w-0">
              <div className="truncate font-medium text-ink">{t(which === 'manual' ? 'texts.manual' : 'texts.about')}</div>
              <div className={cx('text-xs', ok ? 'text-ok' : 'text-mute')} data-text-state>{t(!has ? 'texts.stateNone' : ok ? 'texts.stateConfirmed' : 'texts.stateOpen')}</div>
            </div>
            <Button size="sm" data-action={'open-' + which} disabled={writing} onClick={() => setText(which)}>{t(locked ? 'texts.read' : has ? 'texts.readAndChange' : 'texts.write')}</Button>
          </div>
        );
        const reviewY = Math.max(Y.play, y + CARD.texts.h + AIR);
        nodes.push({ id: 'texts', x: X.review, y: reviewY - AIR - CARD.texts.h, ...CARD.texts, tone: textsTone, content: (
          <>
            <Head icon={BookOpen} title={t('texts.both')} tone={textsTone} />
            <Body>
              {writing ? <Waiting text={t('texts.writing')} /> : (
                <div className="space-y-2">
                  {textRow('manual', hasManual, texts.manualOk)}
                  {textRow('about', hasAbout, texts.aboutOk)}
                  {!locked && game.playable && <button type="button" className="text-xs text-pri hover:underline disabled:opacity-50" data-action="make-texts" disabled={working || busy} onClick={() => void again({ kind: 'texts', name: 'texts' })}>{t(hasManual || hasAbout ? 'texts.writeAgain' : 'texts.writeForMe')}</button>}
                </div>
              )}
            </Body>
          </>
        ) });
        edges.push({ from: `r${lastRun.id}-build`, to: 'texts', tone: textsTone });
        edges.push({ from: 'texts', to: 'review', tone: textsTone, down: true });
        const reviewable = game.playable && !working && (game.status === 'draft' || game.status === 'rejected' || game.status === 'unlisted');
        const reviewTone = game.status === 'listed' ? 'done' : game.status === 'review' ? 'now' : game.status === 'rejected' ? 'bad' : 'wait';
        nodes.push({ id: 'review', x: X.review, y: reviewY, ...CARD.review, tone: reviewTone, content: (
          <>
            <Head icon={ShieldCheck} title={t('board.review')} tone={reviewTone} />
            <Body>
              <Pill tone={STATUS_TONE[game.status]}>{statusName(game.status, t)}</Pill>
              {game.status === 'rejected' && game.reviewNote && <div className="mt-2 text-dim">{game.reviewNote}</div>}
              <div className="mt-2 text-dim">{t(game.status === 'review' ? 'board.inReview' : game.status === 'listed' ? 'board.isListed' : 'board.whenHappy')}</div>
              {reviewable && <Button kind="primary" size="sm" className="mt-3" data-action="submit" disabled={!textsReady} onClick={submit}><Send size={15} />{t('studio.submit')}</Button>}
              {reviewable && !textsReady && <div className="mt-2 text-xs text-warn" data-texts-needed>{t('texts.neededFirst')}</div>}
            </Body>
          </>
        ) });
        edges.push({ from: 'play', to: 'review', tone: reviewTone === 'bad' ? 'wait' : reviewTone });
        tall = Math.max(tall, Y.play - y + playH, reviewY - y + CARD.review.h);
      }
      y += tall + BLOCK;
    }

    return { nodes, edges, titles };
  }, [board, lang, t, file, listen, submit, working, open, busy, retry, setChat, device, turned, again]);

  if (!board) {
    if (!error) return <Empty>{t('common.loading')}</Empty>;
    // "Not found" alone tells a creator nothing: say what could not be opened and offer the way back.
    return (
      <Empty>
        <div data-board-missing>{error.status === 404 ? t('board.cannotOpen') : errorText(error, t)}</div>
        <Button size="sm" className="mt-3" onClick={() => navigate('/studio/games')}>{t('common.myGames')}</Button>
      </Empty>
    );
  }
  const total = board.jobs.reduce((n, r) => n + r.costMicro, 0);
  const left = startsAt ? Math.max(0, Math.ceil((startsAt - Date.now()) / 1000)) : 0;
  const main = board.jobs[0];
  const running = board.jobs.find(active);
  return (
    <div className="flex h-[calc(100dvh-7.5rem)] min-h-[520px] flex-col gap-3 max-sm:h-auto" data-board>
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="min-w-0">
          <h1 className="truncate text-xl font-semibold tracking-tight">{board.game.title}</h1>
          <p className="text-[13px] text-dim">{t('board.sub')}</p>
        </div>
        <div className="flex flex-wrap items-center gap-2 text-[13px]">
          {/* The switch of a run that is under way belongs to that run; between runs it is the creator's own setting. */}
          <span data-board-auto><Switch on={board.flow.job && board.jobs.some(active) ? board.flow.auto : auto} onChange={switchAuto} label={t('board.auto')} title={t('board.autoHint')} disabled={busy} /></span>
          <span className="flex items-center gap-1" data-board-device>
            <Select value={device.id} onChange={(v) => setDevice(v)} label={t('board.device')} className="w-80" options={DEVICES.map((d) => ({ value: d.id, label: d.name || t('board.deviceOwn', { ratio: ratioOf(board.game.screen[0], board.game.screen[1]) }) }))} />
            <button type="button" aria-label={t('board.deviceTurn')} title={t('board.deviceTurn')} disabled={!device.size} onClick={() => setDevice(device.id, !turned)} data-action="turn" className="inline-flex h-10 w-10 items-center justify-center rounded-[10px] border border-line text-dim hover:text-ink disabled:opacity-40"><RotateCw size={16} /></button>
          </span>
          <Pill tone={STATUS_TONE[board.game.status]}>{statusName(board.game.status, t)}</Pill>
          <span className="num rounded-full bg-soft px-3 py-1 text-dim" data-board-total>{t('board.spentInAll', { cost: usd(total) })}</span>
          <Button size="sm" onClick={() => navigate('/studio/games')}>{t('common.myGames')}</Button>
        </div>
      </div>
      {screenNow && told !== '0,0,0,0' && <p className="-mt-1 text-xs text-mute" data-device-note>{t('board.deviceSafe')}{device.rough ? ' ' + t('board.deviceRough') : ''}</p>}
      {running && (() => {
        // One bar for the whole run. A run that waits for the creator keeps its place and stands still.
        const tone = tones(running), far = progressOf(running, tone, Date.now() + ahead.current, buildingNow(running) ? builtOf(running) : 0), percent = Math.floor(far.part * 100);
        const what = running.status === 'queued' ? t(board.flow.wait ? 'board.progressWaiting' : 'board.progressQueued')
          : far.reviewing ? t('board.progressReview') : far.now.length ? t('board.progressNow', { steps: far.now.map((x) => t(PART_NAME[x])).join(t('board.progressAnd')) }) : t('board.progressStarting');
        return (
          <div className="rounded-xl border border-line bg-card px-4 py-2.5" data-board-progress={percent}>
            <div className="mb-1.5 flex items-baseline justify-between gap-3 text-[13px]"><span className="min-w-0 truncate text-dim" data-progress-text>{what}</span><span className="num shrink-0 font-semibold text-ink">{percent}%</span></div>
            <Meter value={far.part} />
          </div>
        );
      })()}
      {(board.flow.wait || (board.flow.soon && left > 0)) && (
        <div className="flex flex-wrap items-center gap-3 rounded-xl border border-pri/50 bg-pri-s px-4 py-2.5 text-[14px]" data-board-next>
          <StepForward size={17} className="shrink-0 text-pri" />
          <span className="min-w-0 flex-1" data-next-text>
            {board.flow.wait ? t('board.nextWaits', { step: t(PART_NAME[board.flow.wait]) }) : t('board.nextSoon', { step: t(PART_NAME[board.flow.soon!.part]), n: left })}
          </span>
          {board.flow.wait
            ? <Button kind="primary" size="sm" data-action="go" disabled={busy} onClick={() => void flowDo({ do: 'go' })}><Play size={15} />{t('board.start')}</Button>
            : <>
              <Button size="sm" data-action="pause" disabled={busy} onClick={() => void flowDo({ do: 'pause' })}><Pause size={15} />{t('board.pause')}</Button>
              <Button kind="primary" size="sm" data-action="go" disabled={busy} onClick={() => void flowDo({ do: 'go' })}><Play size={15} />{t('board.startNow')}</Button>
            </>}
        </div>
      )}
      <div className="flex min-h-0 flex-1 gap-3 max-lg:flex-col">
        <Canvas id={'game6:' + id} nodes={nodes} edges={edges} titles={titles} look={look ?? undefined} className="min-h-0 min-w-0 flex-1 max-lg:min-h-[420px]" />
        {chat ? (
          <aside className="flex w-[360px] shrink-0 flex-col overflow-hidden rounded-2xl border border-line bg-card max-lg:max-h-[70vh] max-lg:w-full" data-board-chat>
            <div className="flex items-center justify-between gap-2 border-b border-line px-3 py-2.5">
              <div className="flex gap-1" role="tablist">
                {(['chat', 'files'] as const).map((x) => (
                  <button key={x} type="button" role="tab" aria-selected={tab === x} onClick={() => setTab(x)} data-tab={x}
                    className={cx('rounded-lg px-2.5 py-1.5 text-[13px] font-medium', tab === x ? 'bg-pri-s text-ink' : 'text-dim hover:bg-soft hover:text-ink')}>{t(x === 'chat' ? 'board.chat' : 'board.files')}</button>
                ))}
              </div>
              <button type="button" aria-label={t('board.chatHide')} title={t('board.chatHide')} onClick={() => setChat(false)} className="inline-flex h-8 w-8 items-center justify-center rounded-lg text-dim hover:bg-soft hover:text-ink" data-action="chat-hide"><PanelRightClose size={17} /></button>
            </div>
            {tab === 'files' && <Tree files={tree} />}
            {/* Everything that was asked for this game, oldest first: the idea, each step made again, each change. */}
            <div ref={talk} className={cx('min-h-0 flex-1 space-y-4 overflow-y-auto p-3 text-[13px]', tab === 'files' && 'hidden')} data-chat-list>
              {board.jobs.map((run, index) => {
                const first = run.kind === 'generate';
                const again = first ? (['plan', 'art', 'sound', 'code'] as const).filter((part) => board.flow.notes[part]) : [];
                return (
                  <div key={run.id} className="space-y-2" data-chat-run={run.id}>
                    <button type="button" title={t('board.chatShowOnBoard')} onClick={() => see(`r${run.id}-ask`)} className="ml-6 block rounded-2xl rounded-br-md bg-pri-s px-3 py-2 text-left hover:bg-pri/25" data-chat-ask>
                      <span className="block text-xs text-mute">{first ? t('board.idea') : run.redo ? t(run.redo.use === null ? 'board.madeAgain' : 'board.broughtBack', { name: run.redo.kind === 'texts' ? t('texts.both') : run.redo.kind === 'store' ? t(run.redo.name === 'icon' ? 'board.icon' : 'board.store') : run.redo.name }) : t('board.change', { n: index + 1 })}</span>
                      <span className="whitespace-pre-wrap break-words text-ink">{run.ask}</span>
                    </button>
                    {again.map((part) => (
                      <button key={part} type="button" title={t('board.chatShowOnBoard')} onClick={() => see(`r${run.id}-${part}`)} className="ml-6 block rounded-2xl rounded-br-md bg-pri-s px-3 py-2 text-left hover:bg-pri/25" data-chat-step={part}>
                        <span className="block text-xs text-mute">{t('board.chatStep', { step: t(PART_NAME[part]) })}</span>
                        <span className="whitespace-pre-wrap break-words text-ink">{board.flow.notes[part]}</span>
                      </button>
                    ))}
                    <div className="mr-6 flex flex-wrap items-center gap-2" data-chat-result>
                      <Pill tone={run.status === 'done' ? 'ok' : run.status === 'failed' ? 'err' : run.status === 'running' ? 'pri' : 'neutral'}>{t(run.status === 'done' ? 'board.chatDone' : run.status === 'failed' ? 'board.chatFailed' : run.status === 'running' ? 'board.chatRunning' : 'board.chatWaiting')}</Pill>
                      <span className="num text-xs text-mute">{usd(run.costMicro)}</span>
                      {run.status === 'failed' && <span className="basis-full text-err">{t(ERROR_TEXT[run.error ?? ''] ?? 'studio.theGenerationFailedNothing')}</span>}
                    </div>
                  </div>
                );
              })}
            </div>
            <form className={cx('space-y-2 border-t border-line p-3', tab === 'files' && 'hidden')} onSubmit={(e) => { e.preventDefault(); void send(); }}>
              <textarea ref={askBox} value={ask} onChange={(e) => setAsk(e.target.value)} rows={3} maxLength={2000} disabled={working || busy || !board.game.playable} data-board-ask
                onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) { e.preventDefault(); void send(); } }}
                placeholder={working ? t('board.waitForThisRun') : board.game.playable ? t('board.askForAChange') : t('board.changeAfterFirstBuild')} className={cx(inputClass, 'h-auto w-full resize-none py-2')} />
              <Button kind="primary" type="submit" className="w-full" disabled={working || busy || !board.game.playable}><Send size={16} />{t('studio.sendToTheAi')}</Button>
            </form>
          </aside>
        ) : (
          <button type="button" aria-label={t('board.chatShow')} title={t('board.chatShow')} onClick={() => setChat(true)} data-action="chat-show"
            className="inline-flex w-10 shrink-0 items-start justify-center rounded-2xl border border-line bg-card pt-3 text-dim hover:text-ink max-lg:h-10 max-lg:w-full max-lg:items-center max-lg:pt-0"><PanelRightOpen size={17} /></button>
        )}
      </div>
      {detail && (() => {
        const { plan, art, flow } = board;
        const waiting = !!flow.wait, free = !working || waiting;
        const say = (v?: Texts) => v?.[lang] ?? v?.en ?? '';
        return (
          <Modal title={t(PART_NAME[detail])} onClose={() => setDetail(null)} wide footer={<Button onClick={() => setDetail(null)}>{t('common.close')}</Button>}>
            <div data-detail={detail}>
              {flow.stale.includes(detail) && <p className="mb-3"><Pill tone="warn">{t('board.stale')}</Pill> <span className="text-[13px] text-dim">{t('board.staleHint')}</span></p>}
              {detail === 'plan' && plan && (
                <div className="text-[14px]">
                  <div className="text-lg font-semibold">{say(plan.title)}</div>
                  <div className="text-dim">{say(plan.blurb)}</div>
                  <Fact label={t('board.howToPlay')}>{plan.loop}</Fact>
                  <Fact label={t('board.howItEnds')}>{plan.end}</Fact>
                  <Fact label={t('board.scoring')}>{plan.score}</Fact>
                  <Fact label={t('board.difficulty')}>{plan.difficulty}</Fact>
                  <Fact label={t('board.controls')}>{plan.actions.length ? <ul className="list-disc pl-5">{plan.actions.map((a, i) => <li key={i}>{a.does}</li>)}</ul> : null}</Fact>
                  <Fact label={t('board.scenes')}>{plan.scenes.length ? <ul className="list-disc pl-5">{plan.scenes.map((s, i) => <li key={i}><span className="text-ink">{s.name}</span> {s.what}</li>)}</ul> : null}</Fact>
                  <Fact label={t('board.needed')}>{(plan.pictures?.length ?? 0) + (plan.sounds?.length ?? 0) > 0 ? <ul className="list-disc pl-5" data-needed>{[...(plan.pictures ?? []), ...(plan.sounds ?? [])].map((x) => <li key={x.name}><span className="text-ink">{x.name}</span> {x.for}</li>)}</ul> : null}</Fact>
                </div>
              )}
              {detail === 'art' && art && (
                <div className="text-[14px]">
                  <Fact label={t('board.style')}>{art.style}</Fact>
                  <Fact label={t('board.view')}>{art.view}</Fact>
                  {art.palette.length > 0 && <div className="mt-2 flex flex-wrap gap-1.5">{art.palette.map((c, i) => <span key={i} title={c.role} className="h-6 w-6 rounded-md border border-line" style={{ background: /^#[0-9a-f]{3,8}$/i.test(c.hex ?? '') ? c.hex : 'transparent' }} />)}</div>}
                  {art.images.length > 0 && (
                    <ul className="mt-3 max-h-[30vh] space-y-2 overflow-y-auto rounded-xl border border-line p-3 text-[13px]">
                      {art.images.map((x) => <li key={x.name}><span className="font-medium text-ink">{x.name}</span> <span className="text-mute">{x.for}</span><div className="text-dim">{x.prompt}</div></li>)}
                    </ul>
                  )}
                </div>
              )}
              {detail === 'sound' && art && (
                <ul className="max-h-[36vh] space-y-2 overflow-y-auto rounded-xl border border-line p-3 text-[13px]">
                  {[...art.sounds, ...(art.music ? [art.music] : [])].map((x) => <li key={x.name}><span className="font-medium text-ink">{x.name}</span> <span className="text-mute">{x.for}</span><div className="text-dim">{x.prompt}</div></li>)}
                </ul>
              )}
              {(detail === 'code' || detail === 'build') && main && <div className="rounded-xl border border-line p-3 text-[13px]"><Lines run={main} steps={[detail]} /></div>}

              {detail !== 'build' && (
                <>
                  <label className="mt-4 block text-[13px] font-medium" htmlFor="step-words">{t(detail === 'plan' ? 'board.wordsForPlan' : detail === 'art' ? 'board.wordsForArt' : detail === 'sound' ? 'board.wordsForSounds' : 'board.wordsForCode')}</label>
                  <textarea id="step-words" data-step-words value={note} onChange={(e) => setNote(e.target.value)} rows={detail === 'plan' ? 4 : 3} maxLength={2000} className={cx(inputClass, 'mt-1.5 h-auto w-full resize-y py-2')} />
                </>
              )}
              <div className="mt-3 flex flex-wrap items-center gap-2">
                <Button kind="primary" size="sm" data-action="rerun" disabled={busy || !free} onClick={() => void rerun(detail, note)}><RefreshCw size={15} />{t(detail === 'build' ? 'board.buildAgain' : 'board.makeStepAgain')}</Button>
              </div>
              <p className="mt-1.5 text-xs text-mute">{t(!free ? 'board.waitForThisRun' : detail === 'build' ? 'board.buildAgainHint' : 'board.makeStepAgainHint')}</p>
              {detail === 'code' && <p className="mt-1 text-xs text-mute">{t('board.smallChangesBelow')}</p>}
            </div>
          </Modal>
        );
      })()}
      {text && <TextsModal gameId={id} which={text} texts={board.texts} locked={board.game.status === 'review' || board.game.status === 'listed'} onClose={() => setText(null)} onSaved={() => setTurn((n) => n + 1)} />}
      {shop && (
        <Modal title={t(shop === 'cover' ? 'board.store' : 'board.icon')} onClose={() => setShop(null)} wide footer={<Button onClick={() => setShop(null)}>{t('common.close')}</Button>}>
          {(shop === 'cover' ? board.cover : board.icon) && (
            <div className="flex justify-center rounded-xl bg-soft p-4">
              <img src={`/api/studio/games/${id}/files/${shop}.png?v=${stamp}`} alt="" className={cx('max-h-[36vh] max-w-full object-contain', shop === 'icon' && 'rounded-[22%]')} />
            </div>
          )}
          <p className="mt-3 text-dim">{t(shop === 'cover' ? 'board.storeNote' : 'board.iconNote')}</p>
          <label className="mt-4 block text-[13px] font-medium" htmlFor="shop-words">{t('board.storeWords')}</label>
          <textarea id="shop-words" data-shop-words value={words} onChange={(e) => setWords(e.target.value)} rows={6} maxLength={2000} className={cx(inputClass, 'mt-1.5 h-auto w-full resize-y py-2')} />
          <div className="mt-2 flex flex-wrap items-center gap-3">
            <Button kind="primary" size="sm" data-action="shop-make" disabled={working || busy} onClick={() => void again({ kind: 'store', name: shop, prompt: words.trim() })}><RefreshCw size={15} />{t((shop === 'cover' ? board.cover : board.icon) ? 'board.makeAgain' : 'board.make')}</Button>
            <span className="text-[13px] text-dim">{t('board.costPicture', { cost: usd(board.redo.imageMicro) })}</span>
          </div>
          {working && <p className="mt-1.5 text-xs text-mute">{t('board.waitForThisRun')}</p>}
        </Modal>
      )}
      {shown && (() => {
        const { kind, item } = shown;
        const now = board.assets.find((a) => a.name === item.name && (kind === 'image' ? a.kind === 'image' : a.kind !== 'image'));
        const olds = board.old.filter((o) => o.kind === kind && o.name === item.name);
        const blocked = working || busy;
        return (
          <Modal title={item.name} onClose={() => setShown(null)} wide footer={<Button onClick={() => setShown(null)}>{t('common.close')}</Button>}>
            {kind === 'image'
              ? <div className="flex justify-center rounded-xl bg-soft p-4"><img src={file(`img/${item.name}.png`)} alt={item.name} className="max-h-[36vh] max-w-full object-contain" /></div>
              : now && <Button size="sm" onClick={() => listen(now.file)}><Volume2 size={15} />{t('board.listen')}</Button>}
            {now?.placeholder && <p className="mt-3 text-[13px] text-err" data-stand-in-note>{t('board.standIn')}</p>}
            {item.for && <p className="mt-3 text-dim">{item.for}</p>}

            <label className="mt-4 block text-[13px] font-medium" htmlFor="redo-words">{t(kind === 'image' ? 'board.wordsForPicture' : 'board.wordsForSound')}</label>
            <textarea id="redo-words" data-redo-words value={words} onChange={(e) => setWords(e.target.value)} rows={4} maxLength={1000} className={cx(inputClass, 'mt-1.5 h-auto w-full resize-y py-2')} />
            <div className="mt-2 flex flex-wrap items-center gap-3">
              <Button kind="primary" size="sm" data-action="redo" disabled={blocked} onClick={() => void again({ kind, name: item.name, prompt: words.trim() })}><RefreshCw size={15} />{t('board.makeAgain')}</Button>
              <span className="text-[13px] text-dim" data-redo-cost>
                {kind === 'image' ? t('board.costPicture', { cost: usd(board.redo.imageMicro) }) : t('board.costSound', { low: usd(board.redo.soundLowMicro), high: usd(board.redo.soundHighMicro) })}
              </span>
            </div>
            <p className="mt-1.5 text-xs text-mute">{t(working ? 'board.waitForThisRun' : 'board.redoKeepsOld')}</p>

            {me?.rights?.upload && <OwnPicker gameId={id} kind={kind} name={item.name} current={kind === 'image' ? file(`img/${item.name}.png`) : undefined} disabled={blocked} onUsed={() => { setShown(null); setTurn((n) => n + 1); }} />}

            {olds.length > 0 && (
              <div className="mt-5 border-t border-line pt-4" data-old-takes>
                <div className="text-[13px] font-medium">{t('board.earlierTakes')}</div>
                <ul className="mt-2 space-y-2">
                  {olds.map((o) => (
                    <li key={o.k} className="flex items-center gap-3 rounded-xl border border-line p-2">
                      {kind === 'image'
                        ? <img src={file(o.file, 'old')} alt="" className="h-14 w-14 shrink-0 rounded-lg bg-soft object-contain" />
                        : <button type="button" aria-label={t('board.listen')} onClick={() => listen(o.file, 'old')} className="inline-flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-pri-s text-pri hover:bg-pri hover:text-pri-ink"><Volume2 size={16} /></button>}
                      <span className="min-w-0 flex-1 text-[13px] text-dim">{o.prompt}</span>
                      <Button size="sm" data-action="use-old" disabled={working || busy} onClick={() => void again({ kind, name: item.name, use: o.k })}><Undo2 size={15} />{t('board.useThisOne')}</Button>
                    </li>
                  ))}
                </ul>
                <p className="mt-2 text-xs text-mute">{t('board.useOldIsFree')}</p>
              </div>
            )}
          </Modal>
        );
      })()}
    </div>
  );
}
