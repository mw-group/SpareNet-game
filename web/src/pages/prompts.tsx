// Company admin: every prompt of the projects made in the studio. Staff can read each one in full and
// mark it. The text itself can never be changed here.

import { Check, Flag, Search, Undo2 } from 'lucide-react';
import { useEffect, useState } from 'react';
import { api, errorText, useApi } from '../api';
import { useT, type T } from '../i18n';
import { Link } from '../router';
import { Button, Card, Empty, Field, Modal, PageHead, Pager, Pill, Select, Table, inputClass, toast, usePaged } from '../ui';

type Mark = '' | 'ok' | 'flagged';
interface PromptRow {
  id: number; game_id: string; game: string; game_status: string; user_id: string; name: string; email: string;
  version: number; job_id: number | null; source: 'creator' | 'pipeline'; step: string; model: string | null;
  head: string; size: number; mark: Mark; note: string | null; at: string;
}
interface PromptWhole extends Omit<PromptRow, 'head' | 'size'> { body: string; marked_at: string | null; marked_name: string | null }

/** Date and time in the reader's own time zone. */
function stamp(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  const two = (n: number) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${two(d.getMonth() + 1)}-${two(d.getDate())} ${two(d.getHours())}:${two(d.getMinutes())}`;
}

/** The step of the work a prompt belongs to. A step this page does not know shows under its own name. */
function stepName(step: string, t: T): string {
  switch (step) {
    case 'idea': return t('prompts.firstIdea');
    case 'edit': return t('prompts.changeRequest');
    case 'planner': return t('common.gameDesign');
    case 'art-director': return t('prompts.artDirection');
    case 'programmer': return t('common.program');
    case 'editor': return t('prompts.changeToTheProgram');
    case 'self-check': return t('prompts.selfCheck');
    case 'reviewer': return t('prompts.review');
    case 'image': return t('prompts.picture');
    case 'sound': return t('common.sound');
    default: return step;
  }
}

function MarkPill({ mark }: { mark: Mark }) {
  const t = useT();
  if (mark === 'flagged') return <Pill tone="err">{t('prompts.flagged')}</Pill>;
  if (mark === 'ok') return <Pill tone="ok">{t('prompts.readFine')}</Pill>;
  return <Pill>{t('prompts.notRead')}</Pill>;
}

export function PromptsPage() {
  const t = useT();
  const [game, setGame] = useState(() => new URLSearchParams(location.search).get('game') ?? '');
  const [typed, setTyped] = useState('');
  const [q, setQ] = useState('');
  const [source, setSource] = useState('all');
  const [mark, setMark] = useState('all');
  const [open, setOpen] = useState<number | null>(null);
  // The list is asked again a moment after typing stops, not on every key.
  useEffect(() => { const timer = setTimeout(() => setQ(typed.trim()), 300); return () => clearTimeout(timer); }, [typed]);

  const ask = new URLSearchParams();
  if (game) ask.set('game', game);
  if (q) ask.set('q', q);
  if (source !== 'all') ask.set('source', source);
  if (mark !== 'all') ask.set('mark', mark);
  const data = useApi<{ prompts: PromptRow[]; total: number; flagged: number }>('/admin/prompts?' + ask.toString());
  const rows = data.data?.prompts ?? [];
  const paged = usePaged(rows);

  return (
    <>
      <PageHead title={t('common.prompts')}
        sub={t('prompts.everyPromptOfEvery')} />
      <div className="mb-4 flex flex-wrap items-center gap-2">
        <label className="relative block w-full sm:w-80">
          <Search size={17} className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-mute" />
          <input value={typed} onChange={(e) => setTyped(e.target.value)} data-prompt-search className={inputClass + ' pl-9'}
            placeholder={t('prompts.wordsGameOrCreator')} />
        </label>
        <Select value={source} onChange={setSource} label={t('prompts.writtenBy')} className="w-56" options={[
          { value: 'all', label: t('common.all') },
          { value: 'creator', label: t('common.creator') },
          { value: 'pipeline', label: t('prompts.sentToAModel') },
        ]} />
        <Select value={mark} onChange={setMark} label={t('common.state')} className="w-56" options={[
          { value: 'all', label: t('common.all') },
          { value: 'open', label: t('prompts.notRead') },
          { value: 'flagged', label: t('prompts.flagged') },
          { value: 'ok', label: t('prompts.readFine') },
        ]} />
        {game && <Button size="sm" onClick={() => { setGame(''); history.replaceState(null, '', '/admin/prompts'); }}><Undo2 size={15} />{t('common.allGames')}</Button>}
        {data.data && <span className="ml-auto text-[13px] text-dim">{t('prompts.keptFlagged', { total: data.data.total, flagged: data.data.flagged })}</span>}
      </div>
      <Card>
        {rows.length ? (
          <>
            <Table head={<tr><th>{t('common.when')}</th><th>{t('common.game')}</th><th>{t('common.creator')}</th><th>{t('prompts.step')}</th><th>{t('prompts.prompt')}</th><th>{t('common.state')}</th></tr>}>
              {paged.rows.map((p) => (
                <tr key={p.id} data-prompt={p.id} className="cursor-pointer hover:bg-soft/60" onClick={() => setOpen(p.id)}>
                  <td className="num whitespace-nowrap text-dim">{stamp(p.at)}</td>
                  <td><div className="font-medium">{p.game}</div><div className="num text-[13px] text-dim">v{p.version}</div></td>
                  <td><div>{p.name}</div><div className="text-[13px] text-dim">{p.email}</div></td>
                  <td className="whitespace-nowrap"><div>{stepName(p.step, t)}</div><div className="text-[13px] text-dim">{p.source === 'creator' ? t('common.creator') : p.model ?? t('prompts.sentToAModel')}</div></td>
                  <td className="max-w-[420px]"><div className="line-clamp-2 break-words">{p.head}</div>{p.size > p.head.length && <div className="num text-[13px] text-dim">{t('prompts.characters', { size: p.size })}</div>}</td>
                  <td className="whitespace-nowrap"><MarkPill mark={p.mark} /></td>
                </tr>
              ))}
            </Table>
            <Pager {...paged} />
          </>
        ) : <div className="p-4"><Empty>{data.error ? errorText(data.error, t) : data.loading ? t('common.loading') : t('prompts.noPromptsHaveBeen')}</Empty></div>}
      </Card>
      {open !== null && <PromptDialog id={open} onClose={() => setOpen(null)} onChanged={data.reload} onGame={(id) => { setGame(id); setOpen(null); }} />}
    </>
  );
}

function PromptDialog({ id, onClose, onChanged, onGame }: { id: number; onClose: () => void; onChanged: () => void; onGame: (id: string) => void }) {
  const t = useT();
  const data = useApi<{ prompt: PromptWhole }>('/admin/prompts/' + id);
  const p = data.data?.prompt;
  const [note, setNote] = useState('');
  const [busy, setBusy] = useState(false);
  useEffect(() => { setNote(p?.note ?? ''); }, [p?.id, p?.note]);
  const set = async (mark: Mark) => {
    setBusy(true);
    try {
      await api(`/admin/prompts/${id}/mark`, { mark, note: note.trim() });
      toast(mark === 'flagged' ? t('prompts.flagged2') : mark === 'ok' ? t('prompts.markedAsRead') : t('prompts.markRemoved'));
      onChanged(); onClose();
    } catch (e) { toast(errorText(e, t), true); }
    setBusy(false);
  };
  return (
    <Modal wide title={p ? `${p.game} · v${p.version} · ${stepName(p.step, t)}` : t('prompts.prompt')} onClose={onClose}
      footer={p && <>
        {p.mark !== '' && <Button kind="ghost" disabled={busy} onClick={() => set('')}><Undo2 size={16} />{t('prompts.removeMark')}</Button>}
        <Button disabled={busy} onClick={() => set('flagged')} data-prompt-flag><Flag size={16} />{t('prompts.flag')}</Button>
        <Button kind="primary" disabled={busy} onClick={() => set('ok')} data-prompt-ok><Check size={16} />{t('prompts.readFine')}</Button>
      </>}>
      {p ? (
        <>
          <div className="mb-3 flex flex-wrap items-center gap-x-4 gap-y-1 text-[13px] text-dim">
            <span className="num">{stamp(p.at)}</span>
            <Link to={'/u/' + p.user_id} className="hover:text-ink">{p.name} · {p.email}</Link>
            <span>{p.source === 'creator' ? t('prompts.writtenByTheCreator') : t('prompts.sentToAModel')}{p.model ? ' · ' + p.model : ''}</span>
            <button type="button" className="hover:text-ink" onClick={() => onGame(p.game_id)}>{t('prompts.allPromptsOfThis')}</button>
            <MarkPill mark={p.mark} />
          </div>
          <pre data-prompt-body className="max-h-[46vh] overflow-auto whitespace-pre-wrap break-words rounded-xl border border-line bg-card p-4 font-sans text-[15px] leading-relaxed">{p.body}</pre>
          {p.marked_name && p.marked_at && <p className="mt-2 text-[13px] text-dim">{t('prompts.markedBy', { marked_name: p.marked_name, marked_at: stamp(p.marked_at) })}</p>}
          <div className="mt-4">
            <Field label={t('prompts.note')} hint={t('prompts.forStaffOnlyThe')}>
              <input value={note} onChange={(e) => setNote(e.target.value)} maxLength={500} className={inputClass} data-prompt-note />
            </Field>
          </div>
        </>
      ) : <Empty>{data.error ? errorText(data.error, t) : t('common.loading')}</Empty>}
    </Modal>
  );
}
