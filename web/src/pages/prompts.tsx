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
    case 'idea': return t('First idea', '最初のアイデア', '最初的想法');
    case 'edit': return t('Change request', '変更の依頼', '修改要求');
    case 'planner': return t('Game design', '企画', '策划');
    case 'art-director': return t('Art direction', 'アート設計', '美术设计');
    case 'programmer': return t('Program', 'プログラム', '程序');
    case 'editor': return t('Change to the program', 'プログラムの変更', '修改程序');
    case 'self-check': return t('Self check', '自己点検', '自检');
    case 'reviewer': return t('Review', '審査', '审核');
    case 'image': return t('Picture', '画像', '图片');
    case 'sound': return t('Sound', '音', '声音');
    default: return step;
  }
}

function MarkPill({ mark }: { mark: Mark }) {
  const t = useT();
  if (mark === 'flagged') return <Pill tone="err">{t('Flagged', '問題あり', '有问题')}</Pill>;
  if (mark === 'ok') return <Pill tone="ok">{t('Read, fine', '確認済み', '已看，没问题')}</Pill>;
  return <Pill>{t('Not read', '未確認', '未看')}</Pill>;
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
      <PageHead title={t('Prompts', 'プロンプト記録', '提示词记录')}
        sub={t('Every prompt of every project made in the studio: what the creator wrote, and what was sent to a model at each step. Nothing here can be edited or deleted.', 'スタジオで作られたすべてのプロジェクトのプロンプトです。クリエイターが書いた文と、各工程でモデルに送った文を記録します。編集や削除はできません。', '创作台里每个项目的每一步提示词：创作者写的话，以及每个步骤发给模型的内容。这里的内容不能修改，也不能删除。')} />
      <div className="mb-4 flex flex-wrap items-center gap-2">
        <label className="relative block w-full sm:w-80">
          <Search size={17} className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-mute" />
          <input value={typed} onChange={(e) => setTyped(e.target.value)} data-prompt-search className={inputClass + ' pl-9'}
            placeholder={t('Words, game or creator', '語句・ゲーム・クリエイター', '词语、游戏或创作者')} />
        </label>
        <Select value={source} onChange={setSource} label={t('Written by', '書いた側', '来源')} className="w-56" options={[
          { value: 'all', label: t('All', 'すべて', '全部') },
          { value: 'creator', label: t('Creator', 'クリエイター', '创作者') },
          { value: 'pipeline', label: t('Sent to a model', 'モデルへ送信', '发给模型的') },
        ]} />
        <Select value={mark} onChange={setMark} label={t('State', '状態', '状态')} className="w-56" options={[
          { value: 'all', label: t('All', 'すべて', '全部') },
          { value: 'open', label: t('Not read', '未確認', '未看') },
          { value: 'flagged', label: t('Flagged', '問題あり', '有问题') },
          { value: 'ok', label: t('Read, fine', '確認済み', '已看，没问题') },
        ]} />
        {game && <Button size="sm" onClick={() => { setGame(''); history.replaceState(null, '', '/admin/prompts'); }}><Undo2 size={15} />{t('All games', 'すべてのゲーム', '全部游戏')}</Button>}
        {data.data && <span className="ml-auto text-[13px] text-dim">{t(`${data.data.total} kept, ${data.data.flagged} flagged`, `記録 ${data.data.total} 件、問題あり ${data.data.flagged} 件`, `共 ${data.data.total} 条，有问题 ${data.data.flagged} 条`)}</span>}
      </div>
      <Card>
        {rows.length ? (
          <>
            <Table head={<tr><th>{t('When', '日時', '时间')}</th><th>{t('Game', 'ゲーム', '游戏')}</th><th>{t('Creator', 'クリエイター', '创作者')}</th><th>{t('Step', '工程', '步骤')}</th><th>{t('Prompt', 'プロンプト', '提示词')}</th><th>{t('State', '状態', '状态')}</th></tr>}>
              {paged.rows.map((p) => (
                <tr key={p.id} data-prompt={p.id} className="cursor-pointer hover:bg-soft/60" onClick={() => setOpen(p.id)}>
                  <td className="num whitespace-nowrap text-dim">{stamp(p.at)}</td>
                  <td><div className="font-medium">{p.game}</div><div className="num text-[13px] text-dim">v{p.version}</div></td>
                  <td><div>{p.name}</div><div className="text-[13px] text-dim">{p.email}</div></td>
                  <td className="whitespace-nowrap"><div>{stepName(p.step, t)}</div><div className="text-[13px] text-dim">{p.source === 'creator' ? t('Creator', 'クリエイター', '创作者') : p.model ?? t('Sent to a model', 'モデルへ送信', '发给模型的')}</div></td>
                  <td className="max-w-[420px]"><div className="line-clamp-2 break-words">{p.head}</div>{p.size > p.head.length && <div className="num text-[13px] text-dim">{t(`${p.size} characters`, `${p.size} 文字`, `${p.size} 个字符`)}</div>}</td>
                  <td className="whitespace-nowrap"><MarkPill mark={p.mark} /></td>
                </tr>
              ))}
            </Table>
            <Pager {...paged} />
          </>
        ) : <div className="p-4"><Empty>{data.error ? errorText(data.error, t) : data.loading ? t('Loading…', '読み込み中…', '加载中…') : t('No prompts have been recorded for this choice.', 'この条件のプロンプトはまだありません。', '这个条件下还没有提示词记录。')}</Empty></div>}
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
      toast(mark === 'flagged' ? t('Flagged', '問題ありにしました', '已标为有问题') : mark === 'ok' ? t('Marked as read', '確認済みにしました', '已标为已看') : t('Mark removed', '印を外しました', '已取消标记'));
      onChanged(); onClose();
    } catch (e) { toast(errorText(e, t), true); }
    setBusy(false);
  };
  return (
    <Modal wide title={p ? `${p.game} · v${p.version} · ${stepName(p.step, t)}` : t('Prompt', 'プロンプト', '提示词')} onClose={onClose}
      footer={p && <>
        {p.mark !== '' && <Button kind="ghost" disabled={busy} onClick={() => set('')}><Undo2 size={16} />{t('Remove mark', '印を外す', '取消标记')}</Button>}
        <Button disabled={busy} onClick={() => set('flagged')} data-prompt-flag><Flag size={16} />{t('Flag', '問題あり', '标为有问题')}</Button>
        <Button kind="primary" disabled={busy} onClick={() => set('ok')} data-prompt-ok><Check size={16} />{t('Read, fine', '確認済み', '已看，没问题')}</Button>
      </>}>
      {p ? (
        <>
          <div className="mb-3 flex flex-wrap items-center gap-x-4 gap-y-1 text-[13px] text-dim">
            <span className="num">{stamp(p.at)}</span>
            <Link to={'/u/' + p.user_id} className="hover:text-ink">{p.name} · {p.email}</Link>
            <span>{p.source === 'creator' ? t('Written by the creator', 'クリエイターが記入', '创作者写的') : t('Sent to a model', 'モデルへ送信', '发给模型的')}{p.model ? ' · ' + p.model : ''}</span>
            <button type="button" className="hover:text-ink" onClick={() => onGame(p.game_id)}>{t('All prompts of this game', 'このゲームの全プロンプト', '这个游戏的全部提示词')}</button>
            <MarkPill mark={p.mark} />
          </div>
          <pre data-prompt-body className="max-h-[46vh] overflow-auto whitespace-pre-wrap break-words rounded-xl border border-line bg-card p-4 font-sans text-[15px] leading-relaxed">{p.body}</pre>
          {p.marked_name && p.marked_at && <p className="mt-2 text-[13px] text-dim">{t(`Marked by ${p.marked_name}, ${stamp(p.marked_at)}`, `${p.marked_name} が記録、${stamp(p.marked_at)}`, `${p.marked_name} 标记于 ${stamp(p.marked_at)}`)}</p>}
          <div className="mt-4">
            <Field label={t('Note', 'メモ', '备注')} hint={t('For staff only. The creator does not see it.', 'スタッフ専用です。クリエイターには見えません。', '只有员工能看到，创作者看不到。')}>
              <input value={note} onChange={(e) => setNote(e.target.value)} maxLength={500} className={inputClass} data-prompt-note />
            </Field>
          </div>
        </>
      ) : <Empty>{data.error ? errorText(data.error, t) : t('Loading…', '読み込み中…', '加载中…')}</Empty>}
    </Modal>
  );
}
