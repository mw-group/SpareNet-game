// Company admin: review queue, listing, featured slots, creators and invites.

import { ArrowDown, ArrowUp, Ban, Bot, Check, Eye, EyeOff, MailPlus, Search, ShieldAlert, ShieldCheck, Star, X } from 'lucide-react';
import { useMemo, useState } from 'react';
import { CREATORS, GAMES, MY_GAMES, REVIEW_QUEUE, categoryName, statusName, type Creator, type Game, type GameStatus, type ReviewItem } from '../data';
import { compact, useT, type T } from '../i18n';
import { navigate } from '../router';
import { Button, Card, Cover, Empty, Field, IconButton, Modal, PageHead, Pager, Pill, Select, Stat, Table, cx, inputClass, toast, usePaged } from '../ui';

const STATUS_TONE: Record<GameStatus, 'neutral' | 'pri' | 'ok' | 'warn' | 'err'> = {
  draft: 'neutral', review: 'warn', live: 'ok', rejected: 'err', unlisted: 'neutral',
};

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
      <Cover colors={game.cover} title="" className="h-11 w-16 shrink-0 rounded-lg" />
      <div className="min-w-0"><div className="truncate font-medium">{game.title}</div><div className="truncate text-[13px] text-dim">{categoryName(game.category, t)} · {game.creator}</div></div>
    </div>
  );
}

// ───────── Review queue ─────────

export function ReviewPage() {
  const t = useT();
  const [queue, setQueue] = useState<ReviewItem[]>(REVIEW_QUEUE);
  const [open, setOpen] = useState<ReviewItem | null>(null);
  const [reject, setReject] = useState(false);
  const [reason, setReason] = useState('offtopic');
  const [note, setNote] = useState('');
  const flagged = queue.filter((x) => x.auto === 'flag').length;

  const close = () => { setOpen(null); setReject(false); setNote(''); };
  const decide = (ok: boolean) => {
    if (!open) return;
    setQueue(queue.filter((x) => x !== open));
    toast(ok ? t(`"${open.game.title}" is now live`, `「${open.game.title}」を公開しました`, `“${open.game.title}”已上架`) : t(`"${open.game.title}" was sent back`, `「${open.game.title}」を差し戻しました`, `“${open.game.title}”已退回`));
    close();
  };

  return (
    <>
      <PageHead title={t('Review queue', '審査待ち', '待审核')} sub={t('The AI checks every game first. A person makes the final call.', 'まず AI がすべてのゲームを確認し、最終判断は人が行います。', '每个游戏先由 AI 检查，最后由人决定。')} />
      <div className="grid gap-3 sm:grid-cols-3">
        <Stat label={t('Waiting', '審査待ち', '等待审核')} value={String(queue.length)} />
        <Stat label={t('Flagged by AI', 'AI が指摘', 'AI 标记有问题')} value={String(flagged)} hint={t('Look at these first', '先に確認してください', '请优先查看')} />
        <Stat label={t('Live games', '公開中', '已上架游戏')} value={String(GAMES.length)} />
      </div>
      <Card className="mt-5">
        {queue.length ? (
          <Table head={<tr><th>{t('Game', 'ゲーム', '游戏')}</th><th>{t('AI check', 'AI チェック', 'AI 检查')}</th><th>{t('Submitted', '提出', '提交时间')}</th><th /></tr>}>
            {queue.map((x) => (
              <tr key={x.game.id}>
                <td><GameCell game={x.game} t={t} /></td>
                <td>
                  <Pill tone={x.auto === 'pass' ? 'ok' : 'err'}>{x.auto === 'pass' ? <ShieldCheck size={13} /> : <ShieldAlert size={13} />}{x.auto === 'pass' ? t('Passed', '問題なし', '通过') : t('Flagged', '要確認', '有问题')}</Pill>
                  <div className="mt-1 max-w-xs truncate text-[13px] text-dim">{x.note}</div>
                </td>
                <td className="num text-dim">{x.submitted}</td>
                <td><div className="flex justify-end"><Button size="sm" kind="primary" onClick={() => setOpen(x)}>{t('Review', '審査する', '审核')}</Button></div></td>
              </tr>
            ))}
          </Table>
        ) : <div className="p-4"><Empty>{t('Nothing is waiting for review.', '審査待ちはありません。', '没有待审核的游戏。')}</Empty></div>}
      </Card>

      {open && (
        <Modal title={open.game.title} onClose={close} wide
          footer={reject
            ? <><Button onClick={() => setReject(false)}>{t('Back', '戻る', '返回')}</Button><Button kind="danger" onClick={() => decide(false)}><X size={16} />{t('Send back', '差し戻す', '退回')}</Button></>
            : <><Button kind="danger" onClick={() => setReject(true)}><X size={16} />{t('Reject', '却下', '不通过')}</Button><Button kind="primary" onClick={() => decide(true)}><Check size={16} />{t('Approve and list', '承認して公開', '通过并上架')}</Button></>}>
          <div className="flex gap-4">
            <Cover colors={open.game.cover} title="" className="h-24 w-32 shrink-0 rounded-xl" />
            <div className="min-w-0">
              <div className="text-[13px] text-dim">{categoryName(open.game.category, t)} · {open.game.creator} · {open.submitted}</div>
              <p className="mt-1">{open.game.blurb}</p>
              <Button size="sm" className="mt-2" onClick={() => navigate('/g/' + open.game.id)}><Eye size={15} />{t('Play it', 'プレイする', '试玩')}</Button>
            </div>
          </div>
          <div className={cx('mt-4 flex gap-3 rounded-xl border p-3', open.auto === 'pass' ? 'border-ok/40 bg-ok/10' : 'border-err/40 bg-err/10')}>
            <Bot size={20} className={open.auto === 'pass' ? 'text-ok' : 'text-err'} />
            <div><div className="font-medium">{t('AI check', 'AI チェック', 'AI 检查')}: {open.auto === 'pass' ? t('Passed', '問題なし', '通过') : t('Flagged', '要確認', '有问题')}</div><div className="text-[14px] text-dim">{open.note}</div></div>
          </div>
          {reject && (
            <div className="mt-4">
              <Field label={t('Reason', '理由', '原因')}><Select value={reason} onChange={setReason} options={reasons(t)} className="w-full" /></Field>
              <Field label={t('Note to the creator', '作者へのメッセージ', '给创作者的说明')}><textarea value={note} onChange={(e) => setNote(e.target.value)} rows={3} className={cx(inputClass, 'h-auto py-3')} /></Field>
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
  const [games, setGames] = useState<Game[]>(() => [...GAMES, ...MY_GAMES.slice(1)]);
  const [status, setStatus] = useState('all');
  const [query, setQuery] = useState('');
  const [confirm, setConfirm] = useState<Game | null>(null);
  const rows = useMemo(() => games.filter((x) => (status === 'all' || x.status === status) && (x.title + x.creator).toLowerCase().includes(query.toLowerCase())), [games, status, query]);
  const paged = usePaged(rows);
  const patch = (id: string, change: Partial<Game>) => setGames(games.map((x) => (x.id === id ? { ...x, ...change } : x)));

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
          ...(['live', 'review', 'unlisted', 'rejected', 'draft'] as GameStatus[]).map((s) => ({ value: s, label: statusName(s, t) })),
        ]} />
      </div>
      <Card>
        {rows.length ? (
          <>
            <Table head={<tr><th>{t('Game', 'ゲーム', '游戏')}</th><th>{t('Status', '状態', '状态')}</th><th className="text-right">{t('Plays', 'プレイ数', '游玩次数')}</th><th className="text-right">{t('Rating', '評価', '评分')}</th><th>{t('Featured', 'おすすめ', '推荐')}</th><th /></tr>}>
              {paged.rows.map((x) => (
                <tr key={x.id}>
                  <td><GameCell game={x} t={t} /></td>
                  <td><Pill tone={STATUS_TONE[x.status]}>{statusName(x.status, t)}</Pill></td>
                  <td className="num text-right">{compact(x.plays)}</td>
                  <td className="num text-right">{x.rating ? x.rating.toFixed(1) : '—'}</td>
                  <td>
                    <IconButton label={x.featured ? t('Remove from featured', 'おすすめから外す', '取消推荐') : t('Feature', 'おすすめにする', '设为推荐')} disabled={x.status !== 'live'}
                      className={cx(x.featured && 'text-warn', x.status !== 'live' && 'opacity-30')} onClick={() => patch(x.id, { featured: !x.featured })}>
                      <Star size={19} fill={x.featured ? "currentColor" : "none"} />
                    </IconButton>
                  </td>
                  <td>
                    <div className="flex justify-end">
                      {x.status === 'live' && <Button size="sm" kind="danger" onClick={() => setConfirm(x)}><EyeOff size={15} />{t('Unlist', '非公開にする', '下架')}</Button>}
                      {x.status === 'unlisted' && <Button size="sm" onClick={() => { patch(x.id, { status: 'live' }); toast(t('Listed again', '再公開しました', '已重新上架')); }}><Eye size={15} />{t('List', '公開する', '上架')}</Button>}
                    </div>
                  </td>
                </tr>
              ))}
            </Table>
            <Pager {...paged} />
          </>
        ) : <div className="p-4"><Empty>{t('No games match.', '該当するゲームはありません。', '没有符合条件的游戏。')}</Empty></div>}
      </Card>
      {confirm && (
        <Modal title={t('Unlist this game?', 'このゲームを非公開にしますか？', '下架这个游戏？')} onClose={() => setConfirm(null)}
          onSubmit={() => { patch(confirm.id, { status: 'unlisted', featured: false }); toast(t('Unlisted', '非公開にしました', '已下架')); setConfirm(null); }}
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
  const [list, setList] = useState<Game[]>(() => GAMES.filter((x) => x.featured));
  const [add, setAdd] = useState('');
  const rest = GAMES.filter((x) => !list.includes(x));
  const move = (i: number, d: number) => {
    const next = [...list];
    [next[i], next[i + d]] = [next[i + d], next[i]];
    setList(next);
  };
  return (
    <>
      <PageHead title={t('Featured', 'おすすめ', '推荐位')} sub={t('These games appear at the top of the home page, in this order.', 'ここのゲームがこの順番でホームの一番上に表示されます。', '这些游戏按这个顺序显示在首页最上方。')}>
        <Select value={add} onChange={(v) => { const g = GAMES.find((x) => x.id === v); if (g) { setList([...list, g]); setAdd(''); } }}
          label={t('Add', '追加', '添加')} className="w-64" options={rest.map((x) => ({ value: x.id, label: x.title }))} />
      </PageHead>
      <Card className="divide-y divide-line/60">
        {list.map((x, i) => (
          <div key={x.id} className="flex items-center gap-3 p-3 sm:p-4">
            <span className="num w-6 text-center text-lg font-semibold text-pri">{i + 1}</span>
            <div className="min-w-0 flex-1"><GameCell game={x} t={t} /></div>
            <span className="num hidden text-dim sm:block">{compact(x.plays)}</span>
            <IconButton label={t('Move up', '上へ', '上移')} disabled={i === 0} className="disabled:opacity-30" onClick={() => move(i, -1)}><ArrowUp size={18} /></IconButton>
            <IconButton label={t('Move down', '下へ', '下移')} disabled={i === list.length - 1} className="disabled:opacity-30" onClick={() => move(i, 1)}><ArrowDown size={18} /></IconButton>
            <IconButton label={t('Remove', '外す', '移除')} onClick={() => setList(list.filter((y) => y !== x))}><X size={18} /></IconButton>
          </div>
        ))}
        {!list.length && <div className="p-4"><Empty>{t('No featured games. The home page then shows the most played game.', 'おすすめがありません。ホームには最もプレイされたゲームが表示されます。', '没有推荐游戏时，首页显示最多人玩的游戏。')}</Empty></div>}
      </Card>
    </>
  );
}

// ───────── Creators ─────────

function creatorTone(s: Creator['status']) {
  return s === 'active' ? 'ok' as const : s === 'invited' ? 'pri' as const : 'err' as const;
}

function creatorStatus(s: Creator['status'], t: T) {
  return s === 'active' ? t('Active', '利用中', '使用中') : s === 'invited' ? t('Invited', '招待済み', '已邀请') : t('Suspended', '停止中', '已停用');
}

export function CreatorsPage() {
  const t = useT();
  const [people, setPeople] = useState<Creator[]>(CREATORS);
  const [inviting, setInviting] = useState(false);
  const [email, setEmail] = useState('');
  const paged = usePaged(people);
  const invite = () => {
    if (!/^\S+@\S+\.\S+$/.test(email)) { toast(t('Enter an email address', 'メールアドレスを入力してください', '请输入邮箱地址'), true); return; }
    setPeople([{ name: email.split('@')[0], email: email[0] + '•••@' + email.split('@')[1], status: 'invited', games: 0, credit: 50, earned: 0, joined: '2026-12-23' }, ...people]);
    toast(t('Invitation recorded. Sending mail is connected in the next version.', '招待を記録しました。メール送信は次のバージョンでつながります。', '邀请已记录。发送邮件在下一版接通。'));
    setEmail(''); setInviting(false);
  };
  return (
    <>
      <PageHead title={t('Creators and invites', 'クリエイターと招待', '创作者与邀请')} sub={t('Creating is by invitation. Each invited creator starts with $50 of credit.', '制作は招待制です。招待されたクリエイターには $50 のクレジットが付きます。', '创作采用邀请制。每位受邀创作者初始赠送 50 美元额度。')}>
        <Button kind="primary" onClick={() => setInviting(true)}><MailPlus size={17} />{t('Invite a creator', 'クリエイターを招待', '邀请创作者')}</Button>
      </PageHead>
      <div className="grid gap-3 sm:grid-cols-3">
        <Stat label={t('Active', '利用中', '使用中')} value={String(people.filter((p) => p.status === 'active').length)} />
        <Stat label={t('Invited, not joined yet', '招待済み・未登録', '已邀请未加入')} value={String(people.filter((p) => p.status === 'invited').length)} />
        <Stat label={t('Paid to creators', 'クリエイターへの支払い', '已分给创作者')} value={'$' + people.reduce((s, p) => s + p.earned, 0).toFixed(2)} hint={t('85% of revenue', '収益の 85%', '收益的 85%')} />
      </div>
      <Card className="mt-5">
        <Table head={<tr><th>{t('Creator', 'クリエイター', '创作者')}</th><th>{t('Status', '状態', '状态')}</th><th className="text-right">{t('Games', 'ゲーム数', '游戏数')}</th><th className="text-right">{t('Credit left', '残りクレジット', '剩余额度')}</th><th className="text-right">{t('Earned', '収益', '收益')}</th><th>{t('Since', '登録日', '加入日期')}</th><th /></tr>}>
          {paged.rows.map((p) => (
            <tr key={p.name + p.joined}>
              <td><div className="font-medium">{p.name}</div><div className="text-[13px] text-dim">{p.email}</div></td>
              <td><Pill tone={creatorTone(p.status)}>{creatorStatus(p.status, t)}</Pill></td>
              <td className="num text-right">{p.games}</td>
              <td className="num text-right">${p.credit.toFixed(2)}</td>
              <td className="num text-right">${p.earned.toFixed(2)}</td>
              <td className="num text-dim">{p.joined}</td>
              <td>
                <div className="flex justify-end">
                  {p.status === 'active' && <Button size="sm" kind="ghost" onClick={() => { setPeople(people.map((x) => (x === p ? { ...x, status: 'suspended' } : x))); toast(t('Suspended', '停止しました', '已停用')); }}><Ban size={15} />{t('Suspend', '停止', '停用')}</Button>}
                  {p.status === 'suspended' && <Button size="sm" onClick={() => { setPeople(people.map((x) => (x === p ? { ...x, status: 'active' } : x))); toast(t('Restored', '再開しました', '已恢复')); }}>{t('Restore', '再開', '恢复')}</Button>}
                </div>
              </td>
            </tr>
          ))}
        </Table>
        <Pager {...paged} />
      </Card>
      {inviting && (
        <Modal title={t('Invite a creator', 'クリエイターを招待', '邀请创作者')} onClose={() => setInviting(false)} onSubmit={invite}
          footer={<><Button onClick={() => setInviting(false)}>{t('Cancel', 'キャンセル', '取消')}</Button><Button kind="primary" type="submit">{t('Invite', '招待する', '邀请')}</Button></>}>
          <Field label={t('Email', 'メール', '邮箱')} hint={t('Registrations from mainland China are not accepted.', '中国本土からの登録は受け付けていません。', '不接受来自中国大陆的注册。')}>
            <input value={email} onChange={(e) => setEmail(e.target.value)} autoFocus type="email" placeholder="name@example.com" className={inputClass} />
          </Field>
          <Field label={t('Starting credit', '初期クレジット', '初始额度')}><div className="num flex h-10 items-center">$50.00</div></Field>
        </Modal>
      )}
    </>
  );
}
