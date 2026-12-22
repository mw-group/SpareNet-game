// Creator studio: make a game from one sentence, manage games and assets, see earnings.

import {
  Check, CircleDashed, Code2, Eye, FileAudio, FileImage, Film, Hammer, ImagePlus, Lightbulb, Loader, Music, Palette, Pencil,
  Play, Rocket, Search, Sparkles, Upload, Wand2, type LucideIcon,
} from 'lucide-react';
import { useEffect, useMemo, useState } from 'react';
import { ASSETS, ME, MY_GAMES, categoryName, statusName, type Asset, type Game, type GameStatus } from '../data';
import { compact, useT, type T } from '../i18n';
import { Link, navigate } from '../router';
import { Button, Card, Cover, Empty, Field, Modal, PageHead, Pager, Pill, Select, Stat, Table, cx, inputClass, toast, usePaged } from '../ui';

const STATUS_TONE: Record<GameStatus, 'neutral' | 'pri' | 'ok' | 'warn' | 'err'> = {
  draft: 'neutral', review: 'warn', live: 'ok', rejected: 'err', unlisted: 'neutral',
};

// ───────── New game ─────────

interface Step { icon: LucideIcon; title: string; detail: string; who: string }

function steps(t: T): Step[] {
  return [
    { icon: Lightbulb, title: t('Plan', '企画', '策划'), detail: t('Rules, goals, difficulty curve and what makes it fun', 'ルール、目標、難易度、面白さの芯', '规则、目标、难度曲线和好玩的核心'), who: 'Claude' },
    { icon: Palette, title: t('Art and sound', 'アートとサウンド', '美术与声音'), detail: t('Characters, backgrounds, effects and music', 'キャラクター、背景、効果音、音楽', '角色、背景、音效和音乐'), who: 'OpenAI' },
    { icon: Code2, title: t('Program', 'プログラム', '程序'), detail: t('Game code written against the platform engine', 'プラットフォームのエンジン向けのコード', '基于平台引擎编写的游戏代码'), who: 'Claude' },
    { icon: Hammer, title: t('Build', 'ビルド', '构建'), detail: t('Packaged for web, phone and tablet', 'Web・スマホ・タブレット向けにパッケージ', '打包成网页、手机和平板都能玩的版本'), who: t('Build server', 'ビルドサーバー', '构建服务器') },
    { icon: Play, title: t('Try it', '試遊', '试玩'), detail: t('Play it yourself, then ask for changes in plain words', '自分で遊んで、言葉で修正を依頼', '自己先玩一遍，再用一句话提修改'), who: t('You', 'あなた', '你') },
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
  const [idea, setIdea] = useState('');
  const [style, setStyle] = useState('auto');
  const [at, setAt] = useState(-1);
  const list = steps(t);
  const running = at >= 0 && at < list.length;
  const done = at >= list.length;

  // The first version only acts out the workflow so that its shape can be judged.
  useEffect(() => {
    if (!running) return;
    const id = setTimeout(() => setAt(at + 1), 1400);
    return () => clearTimeout(id);
  }, [at, running]);

  const start = () => {
    if (!idea.trim()) { toast(t('Describe your game first', 'まずゲームの内容を書いてください', '请先描述你的游戏'), true); return; }
    setAt(0);
  };

  return (
    <>
      <PageHead title={t('New game', '新しいゲーム', '新游戏')} sub={t('Describe it in one sentence. You can refine it as many times as you like afterwards.', '一文で説明してください。あとから何度でも調整できます。', '用一句话描述。之后可以反复修改。')} />
      <Card className="p-4 sm:p-5">
        <textarea value={idea} onChange={(e) => setIdea(e.target.value)} disabled={running} rows={3}
          placeholder={t('A game where…', 'こんなゲーム…', '一个……的游戏')}
          className="w-full resize-none rounded-xl border border-line bg-panel p-4 text-lg outline-none placeholder:text-mute focus:border-pri" />
        <div className="mt-3 flex flex-wrap gap-2">
          {IDEAS.map((x) => {
            const text = t(x[0], x[1], x[2]);
            return <button key={x[0]} type="button" disabled={running} onClick={() => setIdea(text)} className="rounded-full border border-line px-3 py-1.5 text-[13px] text-dim transition hover:border-pri hover:text-ink">{text}</button>;
          })}
        </div>
        <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
          <Select value={style} onChange={setStyle} label={t('Art style', '絵柄', '画风')} className="w-56" options={[
            { value: 'auto', label: t('Let the AI decide', 'AI におまかせ', '交给 AI 决定') },
            { value: 'pixel', label: t('Pixel art', 'ピクセルアート', '像素风') },
            { value: 'flat', label: t('Flat and clean', 'フラット', '扁平简洁') },
            { value: 'hand', label: t('Hand drawn', '手描き', '手绘') },
            { value: 'neon', label: t('Neon', 'ネオン', '霓虹') },
          ]} />
          <div className="flex items-center gap-3">
            <span className="text-[13px] text-dim">{t('Estimated cost', '見積もり', '预计花费')} <span className="num text-ink">$0.40 – $1.20</span></span>
            <Button kind="primary" size="lg" disabled={running} onClick={start}><Wand2 size={18} />{t('Generate', '生成する', '开始生成')}</Button>
          </div>
        </div>
      </Card>

      <h2 className="mb-3 mt-8 text-lg font-semibold">{t('How your game gets made', 'ゲームができるまで', '你的游戏是这样做出来的')}</h2>
      <div className="grid gap-3 md:grid-cols-5">
        {list.map((s, i) => {
          const state = at > i ? 'done' : at === i ? 'now' : 'wait';
          return (
            <Card key={s.title} className={cx('p-4 transition', state === 'now' && 'border-pri bg-pri-s', state === 'done' && 'border-ok/50')}>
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
      {done && (
        <Card className="mt-4 flex flex-wrap items-center justify-between gap-3 border-ok/50 p-4">
          <div className="flex items-center gap-3"><Rocket size={20} className="text-ok" /><span>{t('This run was a preview of the steps. Real generation is connected in the next version.', 'いまのは手順のプレビューです。実際の生成は次のバージョンでつながります。', '刚才是流程演示。真正的生成在下一版接通。')}</span></div>
          <div className="flex gap-2"><Button onClick={() => setAt(-1)}>{t('Again', 'もう一度', '再来一次')}</Button><Button kind="primary" onClick={() => navigate('/studio/games')}>{t('My games', 'マイゲーム', '我的游戏')}</Button></div>
        </Card>
      )}
    </>
  );
}

// ───────── My games ─────────

export function MyGamesPage() {
  const t = useT();
  const [status, setStatus] = useState('all');
  const [editing, setEditing] = useState<Game | null>(null);
  const rows = MY_GAMES.filter((x) => status === 'all' || x.status === status);
  const paged = usePaged(rows);
  return (
    <>
      <PageHead title={t('My games', 'マイゲーム', '我的游戏')} sub={t('Every game you make belongs to you.', 'つくったゲームはすべてあなたのものです。', '你创作的每个游戏版权都归你。')}>
        <Select value={status} onChange={setStatus} label={t('Status', '状態', '状态')} className="w-48" options={[
          { value: 'all', label: t('All', 'すべて', '全部') },
          ...(['draft', 'review', 'live', 'rejected', 'unlisted'] as GameStatus[]).map((s) => ({ value: s, label: statusName(s, t) })),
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
                      <Cover colors={x.cover} title="" className="h-11 w-16 shrink-0 rounded-lg" />
                      <div className="min-w-0"><div className="truncate font-medium">{x.title}</div><div className="truncate text-[13px] text-dim">{categoryName(x.category, t)}</div></div>
                    </div>
                  </td>
                  <td><Pill tone={STATUS_TONE[x.status]}>{statusName(x.status, t)}</Pill></td>
                  <td className="num text-right">{compact(x.plays)}</td>
                  <td className="num text-right">${(x.plays * 0.0006).toFixed(2)}</td>
                  <td className="num text-dim">{x.created}</td>
                  <td>
                    <div className="flex justify-end gap-1">
                      <Button size="sm" kind="ghost" onClick={() => navigate('/g/' + x.id)}><Eye size={15} />{t('Open', '開く', '打开')}</Button>
                      <Button size="sm" onClick={() => setEditing(x)}><Pencil size={15} />{t('Edit', '編集', '修改')}</Button>
                    </div>
                  </td>
                </tr>
              ))}
            </Table>
            <Pager {...paged} />
          </>
        ) : <div className="p-4"><Empty>{t('No games in this state.', 'この状態のゲームはありません。', '没有这个状态的游戏。')}</Empty></div>}
      </Card>
      {editing && <EditModal game={editing} onClose={() => setEditing(null)} />}
    </>
  );
}

function EditModal({ game, onClose }: { game: Game; onClose: () => void }) {
  const t = useT();
  const [ask, setAsk] = useState('');
  const send = () => { toast(t('Change requests are connected in the next version', '修正依頼は次のバージョンでつながります', '修改请求在下一版接通')); onClose(); };
  return (
    <Modal title={game.title} onClose={onClose} onSubmit={send} wide
      footer={<><Button onClick={onClose}>{t('Cancel', 'キャンセル', '取消')}</Button><Button kind="primary" type="submit">{t('Send to the AI', 'AI に依頼', '交给 AI 修改')}</Button></>}>
      <Field label={t('What should change?', '何を変えますか？', '想改什么？')} hint={t('Changes cost credit like a new game does, in proportion to the work.', '修正も新規作成と同じく、作業量に応じてクレジットを使います。', '修改和新建一样按工作量消耗额度。')}>
        <textarea value={ask} onChange={(e) => setAsk(e.target.value)} rows={4} autoFocus placeholder={t('Make the meteors slower at the start…', '最初は隕石をゆっくりに…', '开头的陨石慢一点……')} className={cx(inputClass, 'h-auto py-3')} />
      </Field>
      <div className="grid gap-3 sm:grid-cols-2">
        <Field label={t('Allow others to fork', 'フォークを許可', '允许别人 Fork')}><div className="flex h-10 items-center text-dim">{game.forkable ? t('Yes', 'はい', '允许') : t('No', 'いいえ', '不允许')}</div></Field>
        <Field label={t('Export project', 'プロジェクトを書き出す', '导出工程')}><div className="flex h-10 items-center text-dim">Cocos · Unity ({t('later', '今後', '后续')})</div></Field>
      </div>
    </Modal>
  );
}

// ───────── Assets ─────────

const KIND_ICON: Record<Asset['kind'], LucideIcon> = { image: FileImage, sheet: Film, sound: FileAudio, music: Music };

function kindName(k: Asset['kind'], t: T) {
  return k === 'image' ? t('Image', '画像', '图片') : k === 'sheet' ? t('Animation', 'アニメーション', '动画') : k === 'sound' ? t('Sound', '効果音', '音效') : t('Music', '音楽', '音乐');
}

export function AssetsPage() {
  const t = useT();
  const [kind, setKind] = useState('all');
  const [query, setQuery] = useState('');
  const [open, setOpen] = useState<Asset | null>(null);
  const rows = useMemo(() => ASSETS.filter((a) => (kind === 'all' || a.kind === kind) && a.name.toLowerCase().includes(query.toLowerCase())), [kind, query]);
  return (
    <>
      <PageHead title={t('Asset library', '素材ライブラリ', '素材管理器')} sub={t('One asset can be used in many of your games.', 'ひとつの素材を複数のゲームで使えます。', '一个素材可以用在你的多个游戏里。')}>
        <Button onClick={() => toast(t('Uploading is connected in the next version', 'アップロードは次のバージョンでつながります', '上传在下一版接通'))}><Upload size={17} />{t('Upload', 'アップロード', '上传')}</Button>
        <Button kind="primary" onClick={() => toast(t('Asset generation is connected in the next version', '素材の生成は次のバージョンでつながります', '素材生成在下一版接通'))}><ImagePlus size={17} />{t('Generate', '生成', '生成素材')}</Button>
      </PageHead>
      <div className="mb-4 flex flex-wrap items-center gap-2">
        <div className="flex h-10 min-w-52 flex-1 items-center gap-2 rounded-[10px] border border-line bg-panel px-3 focus-within:border-pri sm:max-w-xs">
          <Search size={16} className="text-mute" />
          <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder={t('Search assets', '素材を検索', '搜索素材')} className="w-full bg-transparent outline-none placeholder:text-mute" />
        </div>
        <Select value={kind} onChange={setKind} label={t('Type', '種類', '类型')} className="w-48" options={[
          { value: 'all', label: t('All', 'すべて', '全部') },
          ...(['image', 'sheet', 'sound', 'music'] as Asset['kind'][]).map((k) => ({ value: k, label: kindName(k, t) })),
        ]} />
      </div>
      {rows.length ? (
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4">
          {rows.map((a) => {
            const Icon = KIND_ICON[a.kind];
            return (
              <button key={a.id} type="button" onClick={() => setOpen(a)} className="group overflow-hidden rounded-2xl border border-line bg-card text-left transition hover:border-pri">
                <div className="relative"><Cover colors={a.cover} title="" className="aspect-[4/3] w-full" /><Icon size={34} className="absolute left-1/2 top-1/2 -translate-x-1/2 -translate-y-1/2 text-white/85" /></div>
                <div className="p-3">
                  <div className="truncate font-medium">{a.name}</div>
                  <div className="mt-1 flex items-center justify-between gap-2 text-[13px] text-dim"><span>{kindName(a.kind, t)} · {a.size}</span>
                    <Pill tone={a.usedBy.length ? 'pri' : 'neutral'}>{t(`${a.usedBy.length} games`, `${a.usedBy.length} 本`, `${a.usedBy.length} 个游戏`)}</Pill></div>
                </div>
              </button>
            );
          })}
        </div>
      ) : <Empty>{t('No assets match.', '該当する素材はありません。', '没有符合条件的素材。')}</Empty>}
      {open && (
        <Modal title={open.name} onClose={() => setOpen(null)} footer={<Button kind="primary" onClick={() => setOpen(null)}>{t('Close', '閉じる', '关闭')}</Button>}>
          <Cover colors={open.cover} title="" className="aspect-video w-full rounded-xl" />
          <div className="mt-4 text-[13px] text-dim">{kindName(open.kind, t)} · {open.size} · {open.created}</div>
          <div className="mt-4 font-medium">{t('Used in', '使用しているゲーム', '用在这些游戏里')}</div>
          {open.usedBy.length ? (
            <ul className="mt-2 space-y-1">
              {open.usedBy.map((id) => {
                const g = MY_GAMES.find((x) => x.id === id);
                return <li key={id}><Link to={'/g/' + id} className="flex items-center justify-between rounded-xl bg-soft px-3 py-2 hover:bg-line"><span>{g?.title ?? id}</span>{g && <Pill tone={STATUS_TONE[g.status]}>{statusName(g.status, t)}</Pill>}</Link></li>;
              })}
            </ul>
          ) : <div className="mt-2 text-dim">{t('Not used in any game yet.', 'まだどのゲームでも使われていません。', '还没有用在任何游戏里。')}</div>}
        </Modal>
      )}
    </>
  );
}

// ───────── Earnings ─────────

export function EarningsPage() {
  const t = useT();
  const rows = [
    { date: '2026-12-23', what: t('Generated "Star Catcher"', '「Star Catcher」を生成', '生成“Star Catcher”'), amount: -0.37 },
    { date: '2026-12-22', what: t('Ad revenue share (85%)', '広告収益の分配（85%）', '广告收益分成（85%）'), amount: 12.4 },
    { date: '2026-12-22', what: t('Invitation credit', '招待クレジット', '邀请赠送额度'), amount: 50 },
  ];
  return (
    <>
      <PageHead title={t('Credit and payouts', 'クレジットと支払い', '额度与结算')} sub={t('Creation credit pays for AI work. Earnings are yours and are paid out separately.', '制作クレジットは AI の作業に使います。収益はあなたのもので、別に支払われます。', '创作额度用来支付 AI 的工作。收益归你，单独结算。')} />
      <div className="grid gap-3 sm:grid-cols-3">
        <Stat label={t('Creation credit', '制作クレジット', '创作额度')} value={'$' + ME.credit.toFixed(2)} hint={t('Used for generating and changing games', 'ゲームの生成と修正に使用', '用于生成和修改游戏')} />
        <Stat label={t('Earned so far', 'これまでの収益', '累计收益')} value={'$' + ME.earned.toFixed(2)} hint={t('Your share is 85%', 'あなたの取り分は 85%', '你的分成是 85%')} />
        <Stat label={t('Next payout', '次回の支払い', '下次结算')} value="—" hint={t('Payouts start once payment accounts are connected', '決済アカウント接続後に開始', '支付账户接通后开始结算')} />
      </div>
      <Card className="mt-5">
        <div className="border-b border-line px-4 py-3 font-semibold">{t('History', '履歴', '明细')}</div>
        <Table head={<tr><th>{t('Date', '日付', '日期')}</th><th>{t('Item', '内容', '项目')}</th><th className="text-right">{t('Amount', '金額', '金额')}</th></tr>}>
          {rows.map((r, i) => (
            <tr key={i}><td className="num text-dim">{r.date}</td><td>{r.what}</td><td className={cx('num text-right', r.amount < 0 ? 'text-dim' : 'text-ok')}>{r.amount < 0 ? '−' : '+'}${Math.abs(r.amount).toFixed(2)}</td></tr>
          ))}
        </Table>
      </Card>
    </>
  );
}
