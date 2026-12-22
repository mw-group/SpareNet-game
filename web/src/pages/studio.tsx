// Creator studio: make a game from one sentence, manage games and assets, see credit and earnings.

import {
  Check, CircleDashed, Code2, Eye, EyeOff, FileAudio, FileImage, FileJson, Film, Hammer, ImagePlus, Lightbulb, Loader, Music, Palette, Pencil,
  Play, Search, Send, Sparkles, Upload, Wand2, type LucideIcon,
} from 'lucide-react';
import { useEffect, useMemo, useState } from 'react';
import { useSession } from '../account';
import { api, errorText, useApi } from '../api';
import { CATEGORIES, STATUS_TONE, categoryName, day, statusName, usd, type Game, type GameStatus } from '../data';
import { compact, useT, type T } from '../i18n';
import { navigate } from '../router';
import { Button, Card, Cover, Empty, Field, Modal, PageHead, Pager, Pill, Select, Stat, Table, cx, inputClass, toast, usePaged } from '../ui';

interface Job { id: number; game_id: string; kind: string; status: 'queued' | 'running' | 'done' | 'failed'; step: string | null; error: string | null }

// ───────── New game ─────────

interface Step { id: string; icon: LucideIcon; title: string; detail: string; who: string }

function steps(t: T): Step[] {
  return [
    { id: 'plan', icon: Lightbulb, title: t('Plan', '企画', '策划'), detail: t('Rules, goals, difficulty curve and what makes it fun', 'ルール、目標、難易度、面白さの芯', '规则、目标、难度曲线和好玩的核心'), who: 'Claude' },
    { id: 'art', icon: Palette, title: t('Art and sound', 'アートとサウンド', '美术与声音'), detail: t('Characters, backgrounds, effects and music', 'キャラクター、背景、効果音、音楽', '角色、背景、音效和音乐'), who: 'OpenAI' },
    { id: 'code', icon: Code2, title: t('Program', 'プログラム', '程序'), detail: t('Game code written against the platform engine', 'プラットフォームのエンジン向けのコード', '基于平台引擎编写的游戏代码'), who: 'Claude' },
    { id: 'build', icon: Hammer, title: t('Build', 'ビルド', '构建'), detail: t('Packaged for web, phone and tablet', 'Web・スマホ・タブレット向けにパッケージ', '打包成网页、手机和平板都能玩的版本'), who: t('Build server', 'ビルドサーバー', '构建服务器') },
    { id: 'try', icon: Play, title: t('Try it', '試遊', '试玩'), detail: t('Play it yourself, then ask for changes in plain words', '自分で遊んで、言葉で修正を依頼', '自己先玩一遍，再用一句话提修改'), who: t('You', 'あなた', '你') },
  ];
}

const IDEAS = [
  ['A fox that climbs a tower of clouds', '雲の塔を登るキツネ', '一只爬云朵高塔的小狐狸'],
  ['Run a cafe where the staff are all cats', '店員が全員ネコのカフェ経営', '经营一家店员全是猫的咖啡馆'],
  ['Dodge meteors and collect stars', '隕石をよけて星を集める', '躲避陨石、收集星星'],
  ['A 2048-style puzzle about growing a garden', '庭を育てる 2048 風パズル', '种花园的 2048 式益智游戏'],
] as const;

export function CreatePage() {
  const t = useT();
  const { reload } = useSession();
  // A sentence typed on the home page waits here, once.
  const [idea, setIdea] = useState(() => { try { const kept = sessionStorage.getItem('mw.idea') ?? ''; sessionStorage.removeItem('mw.idea'); return kept; } catch { return ''; } });
  const [category, setCategory] = useState('casual');
  const [orientation, setOrientation] = useState('portrait');
  const [busy, setBusy] = useState(false);
  const [job, setJob] = useState<Job | null>(null);
  const list = steps(t);

  // While a job is under way the page asks for its state every few seconds.
  useEffect(() => {
    if (!job || job.status === 'done' || job.status === 'failed') return;
    const id = setTimeout(() => { api<{ job: Job }>(`/studio/jobs/${job.id}`).then((r) => setJob(r.job), () => setJob({ ...job })); }, 3000);
    return () => clearTimeout(id);
  }, [job]);

  const start = async () => {
    if (idea.trim().length < 4) { toast(t('Describe your game first', 'まずゲームの内容を書いてください', '请先描述你的游戏'), true); return; }
    setBusy(true);
    try {
      const made = await api<{ id: string; job: number }>('/studio/games', { idea: idea.trim(), category, orientation });
      setJob((await api<{ job: Job }>(`/studio/jobs/${made.job}`)).job);
      reload();
    } catch (e) { toast(errorText(e, t), true); } finally { setBusy(false); }
  };

  const at = !job ? -1 : job.status === 'done' ? list.length - 1 : Math.max(0, list.findIndex((s) => s.id === job.step));
  const locked = busy || (!!job && job.status !== 'failed' && job.status !== 'done');

  return (
    <>
      <PageHead title={t('New game', '新しいゲーム', '新游戏')} sub={t('Describe it in one sentence. You can refine it as many times as you like afterwards.', '一文で説明してください。あとから何度でも調整できます。', '用一句话描述。之后可以反复修改。')} />
      <Card className="p-4 sm:p-5">
        <textarea value={idea} onChange={(e) => setIdea(e.target.value)} disabled={locked} rows={3} maxLength={2000}
          placeholder={t('A game where…', 'こんなゲーム…', '一个……的游戏')}
          className="w-full resize-none rounded-xl border border-line bg-panel p-4 text-lg outline-none placeholder:text-mute focus:border-pri" />
        <div className="mt-3 flex flex-wrap gap-2">
          {IDEAS.map((x) => {
            const text = t(x[0], x[1], x[2]);
            return <button key={x[0]} type="button" disabled={locked} onClick={() => setIdea(text)} className="rounded-full border border-line px-3 py-1.5 text-[13px] text-dim transition hover:border-pri hover:text-ink">{text}</button>;
          })}
        </div>
        <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
          <div className="flex flex-wrap gap-2">
            <Select value={category} onChange={setCategory} label={t('Type', 'ジャンル', '类型')} className="w-56" options={CATEGORIES.map((c) => ({ value: c, label: categoryName(c, t) }))} />
            <Select value={orientation} onChange={setOrientation} label={t('Screen', '画面', '屏幕')} className="w-48" options={[
              { value: 'portrait', label: t('Portrait', '縦向き', '竖屏') },
              { value: 'landscape', label: t('Landscape', '横向き', '横屏') },
            ]} />
          </div>
          <div className="flex items-center gap-3">
            <span className="max-w-56 text-[13px] text-dim">{t('The cost is taken from your credit by the work actually done.', '費用は実際の作業量に応じてクレジットから引かれます。', '费用按实际工作量从额度里扣。')}</span>
            <Button kind="primary" size="lg" disabled={locked} onClick={start}><Wand2 size={18} />{t('Generate', '生成する', '开始生成')}</Button>
          </div>
        </div>
        <p className="mt-3 text-[13px] text-mute" data-prompt-notice>{t('What you write here and in later change requests is kept, and the company may read it when reviewing games.', 'ここに書いた内容と、その後の変更依頼は記録され、ゲームの審査のために運営が確認することがあります。', '你在这里写的内容和之后的修改要求都会被记录，公司在审核游戏时可能会查看。')}</p>
      </Card>

      {job && (
        <Card className={cx('mt-4 flex flex-wrap items-center justify-between gap-3 p-4', job.status === 'failed' ? 'border-err/50' : job.status === 'done' ? 'border-ok/50' : 'border-pri/50')}>
          <div className="flex min-w-0 items-center gap-3">
            {job.status === 'done' ? <Check size={20} className="shrink-0 text-ok" /> : job.status === 'failed' ? <CircleDashed size={20} className="shrink-0 text-err" /> : <Loader size={20} className="shrink-0 animate-spin text-pri" />}
            <span>
              {job.status === 'queued' && t('Your game is saved as a draft and is waiting in the queue. The generation service is not connected to this server yet, so it stays there for now.', 'ゲームは下書きとして保存され、順番待ちです。このサーバーにはまだ生成サービスがつながっていないため、当面はこのままです。', '游戏已存为草稿，正在排队。这台服务器还没有接上生成服务，所以暂时会一直停在排队。')}
              {job.status === 'running' && t('Your game is being made.', 'ゲームを制作中です。', '正在制作你的游戏。')}
              {job.status === 'done' && t('Your game is ready to try.', 'ゲームができました。遊んでみましょう。', '游戏做好了，可以试玩。')}
              {job.status === 'failed' && (job.error ?? t('The generation failed. Nothing was charged.', '生成に失敗しました。料金はかかっていません。', '生成失败，没有扣费。'))}
            </span>
          </div>
          <div className="flex gap-2">
            {job.status === 'done' && <Button kind="primary" onClick={() => navigate('/g/' + job.game_id)}><Play size={16} />{t('Play', 'プレイ', '试玩')}</Button>}
            <Button onClick={() => navigate('/studio/games')}>{t('My games', 'マイゲーム', '我的游戏')}</Button>
          </div>
        </Card>
      )}

      <h2 className="mb-3 mt-8 text-lg font-semibold">{t('How your game gets made', 'ゲームができるまで', '你的游戏是这样做出来的')}</h2>
      <div className="grid gap-3 md:grid-cols-5">
        {list.map((s, i) => {
          const live = !!job && job.status === 'running';
          const state = job?.status === 'done' || (live && at > i) ? 'done' : live && at === i ? 'now' : 'wait';
          return (
            <Card key={s.id} className={cx('p-4 transition', state === 'now' && 'border-pri bg-pri-s', state === 'done' && 'border-ok/50')}>
              <div className="flex items-center justify-between">
                <span className={cx('inline-flex h-10 w-10 items-center justify-center rounded-xl', state === 'wait' ? 'bg-soft text-dim' : state === 'now' ? 'bg-pri text-pri-ink' : 'bg-ok/20 text-ok')}><s.icon size={20} /></span>
                {state === 'done' ? <Check size={18} className="text-ok" /> : state === 'now' ? <Loader size={18} className="animate-spin text-pri" /> : <CircleDashed size={18} className="text-mute" />}
              </div>
              <div className="mt-3 font-medium"><span className="num mr-1.5 text-mute">{i + 1}</span>{s.title}</div>
              <div className="mt-1 text-[13px] text-dim">{s.detail}</div>
              <div className="mt-3 text-xs text-mute">{s.who}</div>
            </Card>
          );
        })}
      </div>
    </>
  );
}

// ───────── My games ─────────

export function MyGamesPage() {
  const t = useT();
  const { reload: reloadMe } = useSession();
  const games = useApi<{ games: Game[] }>('/studio/games');
  const [status, setStatus] = useState('all');
  const [editing, setEditing] = useState<Game | null>(null);
  const [takingDown, setTakingDown] = useState<Game | null>(null);
  const rows = useMemo(() => (games.data?.games ?? []).filter((x) => status === 'all' || x.status === status), [games.data, status]);
  const paged = usePaged(rows);

  const act = async (path: string, done: string) => {
    try { await api(path, {}); toast(done); games.reload(); } catch (e) { toast(errorText(e, t), true); }
  };

  return (
    <>
      <PageHead title={t('My games', 'マイゲーム', '我的游戏')} sub={t('Every game you make belongs to you.', 'つくったゲームはすべてあなたのものです。', '你创作的每个游戏版权都归你。')}>
        <Select value={status} onChange={setStatus} label={t('Status', '状態', '状态')} className="w-48" options={[
          { value: 'all', label: t('All', 'すべて', '全部') },
          ...(['draft', 'review', 'listed', 'rejected', 'unlisted'] as GameStatus[]).map((s) => ({ value: s, label: statusName(s, t) })),
        ]} />
        <Button kind="primary" onClick={() => navigate('/studio')}><Sparkles size={17} />{t('New game', '新しいゲーム', '新游戏')}</Button>
      </PageHead>
      <Card>
        {rows.length ? (
          <>
            <Table head={<tr><th>{t('Game', 'ゲーム', '游戏')}</th><th>{t('Status', '状態', '状态')}</th><th className="text-right">{t('Plays', 'プレイ数', '游玩次数')}</th><th className="text-right">{t('Earned', '収益', '收益')}</th><th>{t('Updated', '更新', '更新')}</th><th /></tr>}>
              {paged.rows.map((x) => (
                <tr key={x.id}>
                  <td>
                    <div className="flex items-center gap-3">
                      <Cover id={x.id} colors={x.cover} title="" className="h-11 w-16 shrink-0 rounded-lg" />
                      <div className="min-w-0"><div className="truncate font-medium">{x.title}</div><div className="truncate text-[13px] text-dim">{categoryName(x.category, t)}</div></div>
                    </div>
                  </td>
                  <td>
                    <Pill tone={STATUS_TONE[x.status]}>{statusName(x.status, t)}</Pill>
                    {x.status === 'rejected' && x.reviewNote && <div className="mt-1 max-w-xs text-[13px] text-dim">{x.reviewNote}</div>}
                    {x.status === 'draft' && !x.playable && <div className="mt-1 text-[13px] text-mute">{t('Not built yet', '未ビルド', '还没构建')}</div>}
                  </td>
                  <td className="num text-right">{compact(x.plays)}</td>
                  <td className="num text-right">{usd(x.earnedMicro ?? 0)}</td>
                  <td className="num text-dim">{day(x.updated)}</td>
                  <td>
                    <div className="flex justify-end gap-1">
                      <Button size="sm" kind="ghost" onClick={() => navigate('/g/' + x.id)}><Eye size={15} />{t('Open', '開く', '打开')}</Button>
                      <Button size="sm" onClick={() => setEditing(x)}><Pencil size={15} />{t('Edit', '編集', '修改')}</Button>
                      {x.playable && (x.status === 'draft' || x.status === 'rejected' || x.status === 'unlisted') && (
                        <Button size="sm" kind="primary" onClick={() => act(`/studio/games/${x.id}/submit`, t('Sent for review', '審査に提出しました', '已提交审核'))}><Send size={15} />{t('Submit', '審査に出す', '提交审核')}</Button>
                      )}
                      {x.status === 'listed' && <Button size="sm" kind="danger" onClick={() => setTakingDown(x)}><EyeOff size={15} />{t('Take down', '公開をやめる', '下架')}</Button>}
                    </div>
                  </td>
                </tr>
              ))}
            </Table>
            <Pager {...paged} />
          </>
        ) : (
          <div className="p-4">
            <Empty>{games.error ? errorText(games.error, t) : games.loading ? t('Loading…', '読み込み中…', '加载中…') : status === 'all' ? t('You have not made a game yet.', 'まだゲームをつくっていません。', '你还没有做过游戏。') : t('No games in this state.', 'この状態のゲームはありません。', '没有这个状态的游戏。')}</Empty>
          </div>
        )}
      </Card>
      {editing && <EditModal game={editing} onClose={() => setEditing(null)} onSent={() => { setEditing(null); games.reload(); reloadMe(); }} />}
      {takingDown && (
        <Modal title={t('Take this game down?', 'このゲームの公開をやめますか？', '下架这个游戏？')} onClose={() => setTakingDown(null)}
          onSubmit={() => { act(`/studio/games/${takingDown.id}/unlist`, t('Taken down', '公開をやめました', '已下架')); setTakingDown(null); }}
          footer={<><Button onClick={() => setTakingDown(null)}>{t('Cancel', 'キャンセル', '取消')}</Button><Button kind="danger" type="submit">{t('Take down', '公開をやめる', '下架')}</Button></>}>
          <p className="text-dim">{t(`Players will no longer find "${takingDown.title}". To list it again it goes through review once more.`, `「${takingDown.title}」はプレイヤーから見えなくなります。再公開にはもう一度審査が必要です。`, `玩家将不再能找到“${takingDown.title}”。重新上架需要再审核一次。`)}</p>
        </Modal>
      )}
    </>
  );
}

function EditModal({ game, onClose, onSent }: { game: Game; onClose: () => void; onSent: () => void }) {
  const t = useT();
  const [ask, setAsk] = useState('');
  const [busy, setBusy] = useState(false);
  const history = useApi<{ versions: { n: number; prompt: string; created_at: string }[]; job: Job | null }>(`/studio/games/${game.id}/versions`);
  const send = async () => {
    if (ask.trim().length < 4) { toast(t('Say what should change first', 'まず変更内容を書いてください', '请先写想改什么'), true); return; }
    setBusy(true);
    try {
      await api(`/studio/games/${game.id}/edit`, { ask: ask.trim() });
      toast(t('Change request queued', '修正依頼を受け付けました', '修改请求已排队'));
      onSent();
    } catch (e) { toast(errorText(e, t), true); } finally { setBusy(false); }
  };
  return (
    <Modal title={game.title} onClose={onClose} onSubmit={send} wide
      footer={<><Button onClick={onClose}>{t('Cancel', 'キャンセル', '取消')}</Button><Button kind="primary" type="submit" disabled={busy}>{t('Send to the AI', 'AI に依頼', '交给 AI 修改')}</Button></>}>
      <Field label={t('What should change?', '何を変えますか？', '想改什么？')} hint={t('Changes cost credit like a new game does, in proportion to the work.', '修正も新規作成と同じく、作業量に応じてクレジットを使います。', '修改和新建一样按工作量消耗额度。')}>
        <textarea value={ask} onChange={(e) => setAsk(e.target.value)} rows={4} autoFocus maxLength={2000} placeholder={t('Make the meteors slower at the start…', '最初は隕石をゆっくりに…', '开头的陨石慢一点……')} className={cx(inputClass, 'h-auto py-3')} />
      </Field>
      <div className="mt-4 text-[13px] text-dim">{t('Versions', 'バージョン', '版本记录')}</div>
      <ol className="mt-2 space-y-1.5">
        {(history.data?.versions ?? []).map((v) => (
          <li key={v.n} className="flex gap-3 rounded-xl bg-soft px-3 py-2">
            <span className="num shrink-0 text-mute">v{v.n}</span>
            <span className="min-w-0 flex-1 break-words">{v.prompt}</span>
            <span className="num shrink-0 text-[13px] text-mute">{day(v.created_at)}</span>
          </li>
        ))}
      </ol>
      {history.data?.job && history.data.job.status !== 'done' && (
        <p className="mt-3 text-[13px] text-mute">{history.data.job.status === 'failed' ? t('The last job failed.', '前回の処理は失敗しました。', '上一次处理失败了。') : t('The last request is still waiting in the queue.', '前回の依頼はまだ順番待ちです。', '上一次请求还在排队。')}</p>
      )}
    </Modal>
  );
}

// ───────── Assets ─────────

interface Asset { id: number; name: string; kind: 'image' | 'sheet' | 'sound' | 'music' | 'data'; bytes: number; created_at: string; used: number }

const KIND_ICON: Record<Asset['kind'], LucideIcon> = { image: FileImage, sheet: Film, sound: FileAudio, music: Music, data: FileJson };

function kindName(k: Asset['kind'], t: T) {
  return k === 'image' ? t('Image', '画像', '图片') : k === 'sheet' ? t('Animation', 'アニメーション', '动画') : k === 'sound' ? t('Sound', '効果音', '音效') : k === 'music' ? t('Music', '音楽', '音乐') : t('Data', 'データ', '数据');
}

function size(bytes: number): string {
  return bytes >= 1048576 ? (bytes / 1048576).toFixed(1) + ' MB' : bytes >= 1024 ? Math.round(bytes / 1024) + ' KB' : bytes + ' B';
}

export function AssetsPage() {
  const t = useT();
  const assets = useApi<{ assets: Asset[] }>('/studio/assets');
  const [kind, setKind] = useState('all');
  const [query, setQuery] = useState('');
  const rows = useMemo(() => (assets.data?.assets ?? []).filter((a) => (kind === 'all' || a.kind === kind) && a.name.toLowerCase().includes(query.toLowerCase())), [assets.data, kind, query]);
  const later = () => toast(t('This needs file storage, which is connected when the site goes online.', 'これにはファイル保管が必要で、サイト公開時につながります。', '这需要文件存储，网站上线时接通。'));
  return (
    <>
      <PageHead title={t('Asset library', '素材ライブラリ', '素材管理器')} sub={t('One asset can be used in many of your games.', 'ひとつの素材を複数のゲームで使えます。', '一个素材可以用在你的多个游戏里。')}>
        <Button onClick={later}><Upload size={17} />{t('Upload', 'アップロード', '上传')}</Button>
        <Button kind="primary" onClick={later}><ImagePlus size={17} />{t('Generate', '生成', '生成素材')}</Button>
      </PageHead>
      <div className="mb-4 flex flex-wrap items-center gap-2">
        <div className="flex h-10 min-w-52 flex-1 items-center gap-2 rounded-[10px] border border-line bg-panel px-3 focus-within:border-pri sm:max-w-xs">
          <Search size={16} className="text-mute" />
          <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder={t('Search assets', '素材を検索', '搜索素材')} className="w-full bg-transparent outline-none placeholder:text-mute" />
        </div>
        <Select value={kind} onChange={setKind} label={t('Type', '種類', '类型')} className="w-48" options={[
          { value: 'all', label: t('All', 'すべて', '全部') },
          ...(['image', 'sheet', 'sound', 'music', 'data'] as Asset['kind'][]).map((k) => ({ value: k, label: kindName(k, t) })),
        ]} />
      </div>
      {rows.length ? (
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4">
          {rows.map((a) => {
            const Icon = KIND_ICON[a.kind];
            return (
              <div key={a.id} className="overflow-hidden rounded-2xl border border-line bg-card">
                <div className="flex aspect-[4/3] items-center justify-center bg-soft"><Icon size={34} className="text-dim" /></div>
                <div className="p-3">
                  <div className="truncate font-medium">{a.name}</div>
                  <div className="mt-1 flex items-center justify-between gap-2 text-[13px] text-dim"><span>{kindName(a.kind, t)} · {size(a.bytes)}</span>
                    <Pill tone={a.used ? 'pri' : 'neutral'}>{t(`${a.used} games`, `${a.used} 本`, `${a.used} 个游戏`)}</Pill></div>
                </div>
              </div>
            );
          })}
        </div>
      ) : <Empty>{assets.error ? errorText(assets.error, t) : assets.loading ? t('Loading…', '読み込み中…', '加载中…') : assets.data?.assets.length ? t('No assets match.', '該当する素材はありません。', '没有符合条件的素材。') : t('No assets yet. The pictures and sounds of your games will appear here.', 'まだ素材がありません。ゲームの画像や音がここに並びます。', '还没有素材。你的游戏用到的图片和声音会出现在这里。')}</Empty>}
    </>
  );
}

// ───────── Earnings ─────────

function reasonName(reason: string, t: T): string {
  switch (reason) {
    case 'invite': return t('Invitation credit', '招待クレジット', '邀请赠送额度');
    case 'topup': return t('Top-up', 'チャージ', '充值');
    case 'generate': return t('Generated a game', 'ゲームを生成', '生成游戏');
    case 'edit': return t('Changed a game', 'ゲームを修正', '修改游戏');
    case 'build': return t('Build', 'ビルド', '构建');
    case 'export': return t('Project export', 'プロジェクト書き出し', '导出工程');
    case 'refund': return t('Refund', '返金', '退回');
    case 'ad': return t('Ad revenue share (85%)', '広告収益の分配（85%）', '广告收益分成（85%）');
    case 'pay': return t('Payment share (85%)', '課金収益の分配（85%）', '付费收益分成（85%）');
    case 'payout': return t('Paid out', '支払い済み', '已结算');
    default: return t('Adjustment', '調整', '调整');
  }
}

export function EarningsPage() {
  const t = useT();
  const credit = useApi<{ balanceMicro: number; ledger: { delta_micro: number; reason: string; ref: string | null; at: string }[] }>('/studio/credit');
  const earned = useApi<{ unpaidMicro: number; ledger: { title: string; source: string; share_micro: number; at: string }[] }>('/studio/earnings');
  const rows = useMemo(() => [
    ...(credit.data?.ledger ?? []).map((r) => ({ at: r.at, what: reasonName(r.reason, t), kind: t('Credit', 'クレジット', '额度'), amount: r.delta_micro })),
    ...(earned.data?.ledger ?? []).map((r) => ({ at: r.at, what: `${reasonName(r.source, t)} · ${r.title}`, kind: t('Earnings', '収益', '收益'), amount: r.share_micro })),
  ].sort((a, b) => b.at.localeCompare(a.at)), [credit.data, earned.data, t]);
  const paged = usePaged(rows);
  const failed = credit.error ?? earned.error;
  return (
    <>
      <PageHead title={t('Credit and payouts', 'クレジットと支払い', '额度与结算')} sub={t('Creation credit pays for AI work. Earnings are yours and are paid out separately.', '制作クレジットは AI の作業に使います。収益はあなたのもので、別に支払われます。', '创作额度用来支付 AI 的工作。收益归你，单独结算。')} />
      <div className="grid gap-3 sm:grid-cols-3">
        <Stat label={t('Creation credit', '制作クレジット', '创作额度')} value={credit.data ? usd(credit.data.balanceMicro) : '—'} hint={t('Used for generating and changing games', 'ゲームの生成と修正に使用', '用于生成和修改游戏')} />
        <Stat label={t('Earnings not yet paid out', '未払いの収益', '尚未结算的收益')} value={earned.data ? usd(earned.data.unpaidMicro) : '—'} hint={t('Your share is 85%', 'あなたの取り分は 85%', '你的分成是 85%')} />
        <Stat label={t('Next payout', '次回の支払い', '下次结算')} value="—" hint={t('Payouts start once payment accounts are connected', '決済アカウント接続後に開始', '支付账户接通后开始结算')} />
      </div>
      <Card className="mt-5">
        <div className="border-b border-line px-4 py-3 font-semibold">{t('History', '履歴', '明细')}</div>
        {rows.length ? (
          <>
            <Table head={<tr><th>{t('Date', '日付', '日期')}</th><th>{t('Item', '内容', '项目')}</th><th>{t('Account', '区分', '账户')}</th><th className="text-right">{t('Amount', '金額', '金额')}</th></tr>}>
              {paged.rows.map((r, i) => (
                <tr key={i}><td className="num text-dim">{day(r.at)}</td><td>{r.what}</td><td className="text-dim">{r.kind}</td><td className={cx('num text-right', r.amount < 0 ? 'text-dim' : 'text-ok')}>{r.amount < 0 ? '−' : '+'}{usd(Math.abs(r.amount))}</td></tr>
              ))}
            </Table>
            <Pager {...paged} />
          </>
        ) : <div className="p-4"><Empty>{failed ? errorText(failed, t) : credit.loading || earned.loading ? t('Loading…', '読み込み中…', '加载中…') : t('Nothing here yet.', 'まだ履歴はありません。', '还没有明细。')}</Empty></div>}
      </Card>
    </>
  );
}
