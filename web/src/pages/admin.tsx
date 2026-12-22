// Company admin: review queue, listing, featured row, creators and invitations.

import { ArrowDown, ArrowUp, Ban, Bot, Check, Copy, Eye, EyeOff, MailPlus, Search, ShieldAlert, ShieldCheck, Star, X } from 'lucide-react';
import { useMemo, useState } from 'react';
import { api, errorText, refreshAll, useApi } from '../api';
import { STATUS_TONE, categoryName, day, statusName, usd, RATINGS, ratingName, type Game, type GameStatus } from '../data';
import { compact, useT, type T } from '../i18n';
import { navigate } from '../router';
import { Button, Card, Cover, Empty, Field, IconButton, Modal, PageHead, Pager, Pill, Select, Stat, Table, cx, inputClass, toast, usePaged } from '../ui';

type GameList = { games: Game[] };
interface Overview { review: number; listed: number; creators: number; players: number; plays: number }

function reasons(t: T) {
  return [
    { value: 'offtopic', label: t('Content that is not part of the game (ads, promotion)', 'ゲーム以外の内容（広告・宣伝）', '游戏以外的信息（广告、推广）') },
    { value: 'defame', label: t('Attacks or defames a person or group', '個人や団体への中傷', '诋毁他人') },
    { value: 'sexual', label: t('Sexual or revealing content', '性的・露出の多い表現', '色情或暴露内容') },
    { value: 'broken', label: t('Does not run or cannot be finished', '動かない・クリアできない', '无法运行或无法通关') },
    { value: 'other', label: t('Other', 'その他', '其他') },
  ];
}

function GameCell({ game, t }: { game: Game; t: T }) {
  return (
    <div className="flex items-center gap-3">
      <Cover id={game.id} colors={game.cover} title="" className="h-11 w-16 shrink-0 rounded-lg" />
      <div className="min-w-0"><div className="truncate font-medium">{game.title}</div><div className="truncate text-[13px] text-dim">{categoryName(game.category, t)} · {game.creator}</div></div>
    </div>
  );
}

function Waiting({ from, empty }: { from: { error?: unknown; loading: boolean }; empty: string }) {
  const t = useT();
  return <div className="p-4"><Empty>{from.error ? errorText(from.error, t) : from.loading ? t('Loading…', '読み込み中…', '加载中…') : empty}</Empty></div>;
}

/** The automatic check comes before a person looks. Until it is connected, the row says so instead of guessing. */
function AutoCheck({ game, t }: { game: Game; t: T }) {
  if (!game.auto) return <Pill><Bot size={13} />{t('Not checked', '未チェック', '未检查')}</Pill>;
  const ok = game.auto.verdict === 'approve';
  return <Pill tone={ok ? 'ok' : 'err'}>{ok ? <ShieldCheck size={13} /> : <ShieldAlert size={13} />}{ok ? t('Passed', '問題なし', '通过') : t('Flagged', '要確認', '有问题')}</Pill>;
}

// ───────── Review queue ─────────

export function ReviewPage() {
  const t = useT();
  const queue = useApi<GameList>('/admin/games?status=review');
  const overview = useApi<Overview>('/admin/overview');
  const [open, setOpen] = useState<Game | null>(null);
  const [reject, setReject] = useState(false);
  const [reason, setReason] = useState('offtopic');
  const [note, setNote] = useState('');
  const [busy, setBusy] = useState(false);
  const rows = queue.data?.games ?? [];
  const flagged = rows.filter((x) => x.auto && x.auto.verdict !== 'approve').length;

  const close = () => { setOpen(null); setReject(false); setNote(''); };
  const decide = async (ok: boolean) => {
    if (!open) return;
    setBusy(true);
    try {
      const why = reasons(t).find((r) => r.value === reason)?.label ?? '';
      await api(`/admin/games/${open.id}/review`, ok ? { verdict: 'approve' } : { verdict: 'reject', note: note.trim() ? `${why}: ${note.trim()}` : why });
      toast(ok ? t(`"${open.title}" is now live`, `「${open.title}」を公開しました`, `“${open.title}”已上架`) : t(`"${open.title}" was sent back`, `「${open.title}」を差し戻しました`, `“${open.title}”已退回`));
      close();
      refreshAll();
    } catch (e) { toast(errorText(e, t), true); } finally { setBusy(false); }
  };

  return (
    <>
      <PageHead title={t('Review queue', '審査待ち', '待审核')} sub={t('The AI checks every game first. A person makes the final call.', 'まず AI がすべてのゲームを確認し、最終判断は人が行います。', '每个游戏先由 AI 检查，最后由人决定。')} />
      <div className="grid gap-3 sm:grid-cols-3">
        <Stat label={t('Waiting', '審査待ち', '等待审核')} value={String(rows.length)} />
        <Stat label={t('Flagged by AI', 'AI が指摘', 'AI 标记有问题')} value={String(flagged)} hint={t('Look at these first', '先に確認してください', '请优先查看')} />
        <Stat label={t('Live games', '公開中', '已上架游戏')} value={overview.data ? String(overview.data.listed) : '—'} />
      </div>
      <Card className="mt-5">
        {rows.length ? (
          <Table head={<tr><th>{t('Game', 'ゲーム', '游戏')}</th><th>{t('AI check', 'AI チェック', 'AI 检查')}</th><th>{t('Submitted', '提出', '提交时间')}</th><th /></tr>}>
            {rows.map((x) => (
              <tr key={x.id}>
                <td><GameCell game={x} t={t} /></td>
                <td><AutoCheck game={x} t={t} />{x.auto?.note && <div className="mt-1 max-w-xs truncate text-[13px] text-dim">{x.auto.note}</div>}</td>
                <td className="num text-dim">{day(x.updated)}</td>
                <td><div className="flex justify-end"><Button size="sm" kind="primary" onClick={() => setOpen(x)}>{t('Review', '審査する', '审核')}</Button></div></td>
              </tr>
            ))}
          </Table>
        ) : <Waiting from={queue} empty={t('Nothing is waiting for review.', '審査待ちはありません。', '没有待审核的游戏。')} />}
      </Card>

      {open && (
        <Modal title={open.title} onClose={close} wide
          footer={reject
            ? <><Button onClick={() => setReject(false)}>{t('Back', '戻る', '返回')}</Button><Button kind="danger" disabled={busy} onClick={() => decide(false)}><X size={16} />{t('Send back', '差し戻す', '退回')}</Button></>
            : <><Button kind="danger" onClick={() => setReject(true)}><X size={16} />{t('Reject', '却下', '不通过')}</Button><Button kind="primary" disabled={busy} onClick={() => decide(true)}><Check size={16} />{t('Approve and list', '承認して公開', '通过并上架')}</Button></>}>
          <div className="flex gap-4">
            <Cover id={open.id} colors={open.cover} title="" className="h-24 w-32 shrink-0 rounded-xl" />
            <div className="min-w-0">
              <div className="text-[13px] text-dim">{categoryName(open.category, t)} · {open.creator} · {day(open.updated)}</div>
              <p className="mt-1">{open.blurb || t('No description yet.', '説明はまだありません。', '还没有简介。')}</p>
              <Button size="sm" className="mt-2" onClick={() => navigate('/g/' + open.id)}><Eye size={15} />{t('Play it', 'プレイする', '试玩')}</Button>
            </div>
          </div>
          <div className={cx('mt-4 flex gap-3 rounded-xl border p-3', !open.auto ? 'border-line bg-soft' : open.auto.verdict === 'approve' ? 'border-ok/40 bg-ok/10' : 'border-err/40 bg-err/10')}>
            <Bot size={20} className={!open.auto ? 'text-dim' : open.auto.verdict === 'approve' ? 'text-ok' : 'text-err'} />
            <div>
              <div className="font-medium">{t('AI check', 'AI チェック', 'AI 检查')}: {!open.auto ? t('not run', '未実行', '未运行') : open.auto.verdict === 'approve' ? t('Passed', '問題なし', '通过') : t('Flagged', '要確認', '有问题')}</div>
              <div className="text-[14px] text-dim">{open.auto ? open.auto.note : t('The automatic check is not connected yet. Please play the game before deciding.', '自動チェックはまだつながっていません。判断の前に実際に遊んでください。', '自动检查还没有接通，请先亲自试玩再决定。')}</div>
            </div>
          </div>
          {reject && (
            <div className="mt-4">
              <Field label={t('Reason', '理由', '原因')}><Select value={reason} onChange={setReason} options={reasons(t)} className="w-full" /></Field>
              <Field label={t('Note to the creator', '作者へのメッセージ', '给创作者的说明')}><textarea value={note} onChange={(e) => setNote(e.target.value)} rows={3} maxLength={400} className={cx(inputClass, 'h-auto py-3')} /></Field>
            </div>
          )}
        </Modal>
      )}
    </>
  );
}

// ───────── All games ─────────

export function AllGamesPage() {
  const t = useT();
  const games = useApi<GameList>('/admin/games');
  const [status, setStatus] = useState('all');
  const [query, setQuery] = useState('');
  const [confirm, setConfirm] = useState<Game | null>(null);
  const rows = useMemo(() => (games.data?.games ?? []).filter((x) => (status === 'all' || x.status === status) && (x.title + ' ' + x.creator).toLowerCase().includes(query.toLowerCase())), [games.data, status, query]);
  const paged = usePaged(rows);
  const act = async (path: string, body: unknown, done?: string) => {
    try { await api(path, body); if (done) toast(done); refreshAll(); } catch (e) { toast(errorText(e, t), true); }
  };

  return (
    <>
      <PageHead title={t('All games', 'すべてのゲーム', '全部游戏')} sub={t('List, unlist and recommend games.', 'ゲームの公開・非公開・おすすめを管理します。', '管理游戏的上架、下架和推荐。')} />
      <div className="mb-4 flex flex-wrap items-center gap-2">
        <div className="flex h-10 min-w-52 flex-1 items-center gap-2 rounded-[10px] border border-line bg-panel px-3 focus-within:border-pri sm:max-w-xs">
          <Search size={16} className="text-mute" />
          <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder={t('Search by title or creator', 'タイトルまたは作者で検索', '按标题或作者搜索')} className="w-full bg-transparent outline-none placeholder:text-mute" />
        </div>
        <Select value={status} onChange={setStatus} label={t('Status', '状態', '状态')} className="w-48" options={[
          { value: 'all', label: t('All', 'すべて', '全部') },
          ...(['listed', 'review', 'unlisted', 'rejected', 'draft'] as GameStatus[]).map((s) => ({ value: s, label: statusName(s, t) })),
        ]} />
      </div>
      <Card>
        {rows.length ? (
          <>
            <Table head={<tr><th>{t('Game', 'ゲーム', '游戏')}</th><th>{t('Status', '状態', '状态')}</th><th className="text-right">{t('Plays', 'プレイ数', '游玩次数')}</th><th className="text-right">{t('Likes', 'いいね', '点赞')}</th><th>{t('Age rating', '年齢区分', '年龄分级')}</th><th>{t('Featured', 'おすすめ', '推荐')}</th><th /></tr>}>
              {paged.rows.map((x) => (
                <tr key={x.id}>
                  <td><GameCell game={x} t={t} /></td>
                  <td><Pill tone={STATUS_TONE[x.status]}>{statusName(x.status, t)}</Pill></td>
                  <td><Select value={x.rating} className="w-32" onChange={(rating) => act(`/admin/games/${x.id}/rating`, { rating }, t('Rating changed', '年齢区分を変更しました', '年龄分级已修改'))} options={RATINGS.map((r) => ({ value: r, label: ratingName(r, t) }))} /></td>
                  <td className="num text-right">{compact(x.plays)}</td>
                  <td className="num text-right">{compact(x.likes)}</td>
                  <td>
                    <IconButton label={x.featured ? t('Remove from featured', 'おすすめから外す', '取消推荐') : t('Feature', 'おすすめにする', '设为推荐')} disabled={x.status !== 'listed'}
                      className={cx(x.featured && 'text-warn', x.status !== 'listed' && 'opacity-30')} onClick={() => act(`/admin/games/${x.id}/featured`, { on: !x.featured })}>
                      <Star size={19} fill={x.featured ? 'currentColor' : 'none'} />
                    </IconButton>
                  </td>
                  <td>
                    <div className="flex justify-end gap-1">
                      <Button size="sm" kind="ghost" onClick={() => navigate('/g/' + x.id)}><Eye size={15} />{t('Open', '開く', '打开')}</Button>
                      {x.status === 'listed' && <Button size="sm" kind="danger" onClick={() => setConfirm(x)}><EyeOff size={15} />{t('Unlist', '非公開にする', '下架')}</Button>}
                      {x.status === 'unlisted' && <Button size="sm" onClick={() => act(`/admin/games/${x.id}/status`, { status: 'listed' }, t('Listed again', '再公開しました', '已重新上架'))}>{t('List', '公開する', '上架')}</Button>}
                    </div>
                  </td>
                </tr>
              ))}
            </Table>
            <Pager {...paged} />
          </>
        ) : <Waiting from={games} empty={t('No games match.', '該当するゲームはありません。', '没有符合条件的游戏。')} />}
      </Card>
      {confirm && (
        <Modal title={t('Unlist this game?', 'このゲームを非公開にしますか？', '下架这个游戏？')} onClose={() => setConfirm(null)}
          onSubmit={() => { act(`/admin/games/${confirm.id}/status`, { status: 'unlisted' }, t('Unlisted', '非公開にしました', '已下架')); setConfirm(null); }}
          footer={<><Button onClick={() => setConfirm(null)}>{t('Cancel', 'キャンセル', '取消')}</Button><Button kind="danger" type="submit">{t('Unlist', '非公開にする', '下架')}</Button></>}>
          <p className="text-dim">{t(`Players will no longer find "${confirm.title}". The creator keeps the game and can ask for a new review.`, `「${confirm.title}」はプレイヤーから見えなくなります。ゲームは作者の手元に残り、再審査を依頼できます。`, `玩家将不再能找到“${confirm.title}”。游戏仍归创作者所有，可以重新申请审核。`)}</p>
        </Modal>
      )}
    </>
  );
}

// ───────── Featured ─────────

export function FeaturedPage() {
  const t = useT();
  const featured = useApi<GameList>('/games?featured=1');
  const all = useApi<GameList>('/games?limit=100');
  const list = featured.data?.games ?? [];
  const rest = (all.data?.games ?? []).filter((x) => !list.some((y) => y.id === x.id));
  const save = async (ids: string[]) => {
    try { await api('/admin/featured', { ids }); refreshAll(); } catch (e) { toast(errorText(e, t), true); }
  };
  const move = (i: number, d: number) => {
    const ids = list.map((x) => x.id);
    [ids[i], ids[i + d]] = [ids[i + d], ids[i]];
    save(ids);
  };
  return (
    <>
      <PageHead title={t('Featured', 'おすすめ', '推荐位')} sub={t('These games appear at the top of the home page, in this order.', 'ここのゲームがこの順番でホームの一番上に表示されます。', '这些游戏按这个顺序显示在首页最上方。')}>
        <Select value="" onChange={(v) => save([...list.map((x) => x.id), v])} label={t('Add', '追加', '添加')} className="w-64" options={rest.map((x) => ({ value: x.id, label: x.title }))} />
      </PageHead>
      <Card className="divide-y divide-line/60">
        {list.map((x, i) => (
          <div key={x.id} className="flex items-center gap-3 p-3 sm:p-4">
            <span className="num w-6 text-center text-lg font-semibold text-pri">{i + 1}</span>
            <div className="min-w-0 flex-1"><GameCell game={x} t={t} /></div>
            <span className="num hidden text-dim sm:block">{compact(x.plays)}</span>
            <IconButton label={t('Move up', '上へ', '上移')} disabled={i === 0} className="disabled:opacity-30" onClick={() => move(i, -1)}><ArrowUp size={18} /></IconButton>
            <IconButton label={t('Move down', '下へ', '下移')} disabled={i === list.length - 1} className="disabled:opacity-30" onClick={() => move(i, 1)}><ArrowDown size={18} /></IconButton>
            <IconButton label={t('Remove', '外す', '移除')} onClick={() => save(list.filter((y) => y !== x).map((y) => y.id))}><X size={18} /></IconButton>
          </div>
        ))}
        {!list.length && <Waiting from={featured} empty={t('No featured games. The home page then starts with the categories.', 'おすすめがありません。ホームはカテゴリから始まります。', '没有推荐游戏时，首页从分类开始显示。')} />}
      </Card>
    </>
  );
}

// ───────── Creators ─────────

interface Creator { id: string; email: string; name: string; created_at: string; banned_at: string | null; games: number; credit_micro: number; earned_micro: number }
interface Invite { code: string; email: string | null; credit_micro: number; created_at: string; used_at: string | null }

export function CreatorsPage() {
  const t = useT();
  const data = useApi<{ creators: Creator[]; invites: Invite[] }>('/admin/creators');
  const [inviting, setInviting] = useState(false);
  const [email, setEmail] = useState('');
  const [made, setMade] = useState<string | null>(null);
  const people = data.data?.creators ?? [];
  const open = (data.data?.invites ?? []).filter((x) => !x.used_at);
  const paged = usePaged(people);
  const copy = (code: string) => { navigator.clipboard?.writeText(code).catch(() => {}); toast(t('Code copied', 'コードをコピーしました', '邀请码已复制')); };
  const invite = async () => {
    if (email.trim() && !/^\S+@\S+\.\S+$/.test(email.trim())) { toast(t('That is not an email address', 'メールアドレスの形式が正しくありません', '邮箱地址格式不对'), true); return; }
    try {
      const r = await api<{ code: string }>('/admin/invites', { email: email.trim() });
      setMade(r.code); setEmail(''); setInviting(false); data.reload();
    } catch (e) { toast(errorText(e, t), true); }
  };
  const suspend = async (p: Creator, on: boolean) => {
    try { await api(`/admin/creators/${p.id}/suspend`, { on }); toast(on ? t('Suspended', '停止しました', '已停用') : t('Restored', '再開しました', '已恢复')); data.reload(); } catch (e) { toast(errorText(e, t), true); }
  };
  return (
    <>
      <PageHead title={t('Creators and invites', 'クリエイターと招待', '创作者与邀请')} sub={t('Creating is by invitation. Each invited creator starts with $50 of credit.', '制作は招待制です。招待されたクリエイターには $50 のクレジットが付きます。', '创作采用邀请制。每位受邀创作者初始赠送 50 美元额度。')}>
        <Button kind="primary" onClick={() => setInviting(true)}><MailPlus size={17} />{t('Invite a creator', 'クリエイターを招待', '邀请创作者')}</Button>
      </PageHead>
      <div className="grid gap-3 sm:grid-cols-3">
        <Stat label={t('Creators', 'クリエイター', '创作者')} value={String(people.filter((p) => !p.banned_at).length)} />
        <Stat label={t('Invitations not used yet', '未使用の招待', '尚未使用的邀请')} value={String(open.length)} />
        <Stat label={t('Earned by creators', 'クリエイターの収益', '创作者累计收益')} value={usd(people.reduce((s, p) => s + p.earned_micro, 0))} hint={t('85% of revenue', '収益の 85%', '收益的 85%')} />
      </div>
      <Card className="mt-5">
        {people.length ? (
          <>
            <Table head={<tr><th>{t('Creator', 'クリエイター', '创作者')}</th><th>{t('Status', '状態', '状态')}</th><th className="text-right">{t('Games', 'ゲーム数', '游戏数')}</th><th className="text-right">{t('Credit left', '残りクレジット', '剩余额度')}</th><th className="text-right">{t('Earned', '収益', '收益')}</th><th>{t('Since', '登録日', '加入日期')}</th><th /></tr>}>
              {paged.rows.map((p) => (
                <tr key={p.id}>
                  <td><div className="font-medium">{p.name}</div><div className="text-[13px] text-dim">{p.email}</div></td>
                  <td><Pill tone={p.banned_at ? 'err' : 'ok'}>{p.banned_at ? t('Suspended', '停止中', '已停用') : t('Active', '利用中', '使用中')}</Pill></td>
                  <td className="num text-right">{p.games}</td>
                  <td className="num text-right">{usd(p.credit_micro)}</td>
                  <td className="num text-right">{usd(p.earned_micro)}</td>
                  <td className="num text-dim">{day(p.created_at)}</td>
                  <td>
                    <div className="flex justify-end">
                      {p.banned_at
                        ? <Button size="sm" onClick={() => suspend(p, false)}>{t('Restore', '再開', '恢复')}</Button>
                        : <Button size="sm" kind="ghost" onClick={() => suspend(p, true)}><Ban size={15} />{t('Suspend', '停止', '停用')}</Button>}
                    </div>
                  </td>
                </tr>
              ))}
            </Table>
            <Pager {...paged} />
          </>
        ) : <Waiting from={data} empty={t('No creators yet.', 'まだクリエイターがいません。', '还没有创作者。')} />}
      </Card>

      <h2 className="mb-3 mt-8 text-lg font-semibold">{t('Invitations not used yet', '未使用の招待', '尚未使用的邀请')}</h2>
      <Card>
        {open.length ? (
          <Table head={<tr><th>{t('Code', 'コード', '邀请码')}</th><th>{t('For', '宛先', '指定邮箱')}</th><th className="text-right">{t('Credit', 'クレジット', '额度')}</th><th>{t('Made', '作成日', '创建日期')}</th><th /></tr>}>
            {open.map((x) => (
              <tr key={x.code}>
                <td className="num font-medium">{x.code}</td>
                <td className="text-dim">{x.email ?? t('Anyone with the code', 'コードを持つ人なら誰でも', '任何拿到邀请码的人')}</td>
                <td className="num text-right">{usd(x.credit_micro)}</td>
                <td className="num text-dim">{day(x.created_at)}</td>
                <td><div className="flex justify-end"><Button size="sm" onClick={() => copy(x.code)}><Copy size={15} />{t('Copy', 'コピー', '复制')}</Button></div></td>
              </tr>
            ))}
          </Table>
        ) : <div className="p-4"><Empty>{t('Every invitation has been used.', '未使用の招待はありません。', '没有尚未使用的邀请。')}</Empty></div>}
      </Card>

      {inviting && (
        <Modal title={t('Invite a creator', 'クリエイターを招待', '邀请创作者')} onClose={() => setInviting(false)} onSubmit={invite}
          footer={<><Button onClick={() => setInviting(false)}>{t('Cancel', 'キャンセル', '取消')}</Button><Button kind="primary" type="submit">{t('Make the code', 'コードを作る', '生成邀请码')}</Button></>}>
          <Field label={t('Email (optional)', 'メール（任意）', '邮箱（可不填）')} hint={t('With an address, only that account can use the code. You send the code to the person yourself. Registrations from mainland China are not accepted.', 'アドレスを入れると、そのアカウントだけがコードを使えます。コードはご自身で相手に送ってください。中国本土からの登録は受け付けていません。', '填了邮箱，就只有那个账号能用这个邀请码。邀请码需要你自己发给对方。不接受来自中国大陆的注册。')}>
            <input value={email} onChange={(e) => setEmail(e.target.value)} autoFocus type="email" placeholder="name@example.com" className={inputClass} />
          </Field>
          <Field label={t('Starting credit', '初期クレジット', '初始额度')}><div className="num flex h-10 items-center">$50.00</div></Field>
        </Modal>
      )}
      {made && (
        <Modal title={t('Invitation code', '招待コード', '邀请码')} onClose={() => setMade(null)}
          footer={<><Button onClick={() => copy(made)}><Copy size={16} />{t('Copy', 'コピー', '复制')}</Button><Button kind="primary" onClick={() => setMade(null)}>{t('Done', '完了', '完成')}</Button></>}>
          <div className="num rounded-xl bg-soft px-4 py-4 text-center text-2xl font-semibold tracking-wider">{made}</div>
          <p className="mt-3 text-dim">{t('Send this code to the person. They sign in, open the studio and enter it. It works once.', 'このコードを相手に送ってください。相手はログインしてスタジオを開き、コードを入力します。使えるのは一度だけです。', '把这个邀请码发给对方。对方登录后打开创作台输入即可，只能用一次。')}</p>
        </Modal>
      )}
    </>
  );
}
