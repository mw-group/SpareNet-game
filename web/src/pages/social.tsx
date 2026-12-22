// What players do with each other: comments under a game, friends, the friends leaderboard,
// and the company page where comments are let through or turned down.

import { Check, Copy, Eye, EyeOff, MessageSquare, Send, Trash2, Trophy, UserMinus, UserPlus, Users, X } from 'lucide-react';
import { useEffect, useState } from 'react';
import { useSession } from '../account';
import { api, errorText, useApi } from '../api';
import { day } from '../data';
import { useT } from '../i18n';
import { Link } from '../router';
import { Avatar } from '../avatar';
import { Button, Card, Empty, IconButton, Modal, PageHead, Pager, Pill, Place, Table, cx, inputClass, toast, usePaged } from '../ui';

const tabClass = (on: boolean) => cx('rounded-full px-3 py-1 text-[13px] font-medium', on ? 'bg-pri text-pri-ink' : 'text-dim hover:text-ink');

// ───────── Leaderboard of one game ─────────

interface RankRow { user: string; name: string; avatar: string | null; score: number; me: boolean }

export function RankCard({ gameId, turn }: { gameId: string; turn: number }) {
  const t = useT();
  const { me, signIn } = useSession();
  const [who, setWho] = useState<'all' | 'friends'>('all');
  const path = `/games/${encodeURIComponent(gameId)}/rank`;
  const rank = useApi<{ rank: RankRow[] }>(who === 'all' ? path : me ? path + '?friends=1' : null);
  // A new score was sent from the game: read the board again.
  useEffect(() => { if (turn) rank.reload(); }, [turn]);
  const rows = rank.data?.rank ?? [];
  return (
    <Card>
      <div className="flex items-center gap-2 border-b border-line px-4 py-3 font-semibold">
        <Trophy size={18} className="text-pri" /><span className="flex-1">{t('Leaderboard', 'リーダーボード', '排行榜')}</span>
        <span className="inline-flex rounded-full border border-line bg-card p-0.5 font-normal">
          <button type="button" className={tabClass(who === 'all')} onClick={() => setWho('all')}>{t('Everyone', '全員', '全部')}</button>
          <button type="button" className={tabClass(who === 'friends')} onClick={() => setWho('friends')}>{t('Friends', 'フレンド', '好友')}</button>
        </span>
      </div>
      {who === 'friends' && !me ? (
        <div className="px-4 py-6 text-center text-[14px] text-dim">
          <p>{t('Sign in to see how you stand among your friends.', 'ログインすると、フレンドとの順位が見られます。', '登录后可以看到你和好友之间的排名。')}</p>
          <Button kind="primary" className="mt-3" onClick={signIn}>{t('Sign in', 'ログイン', '登录')}</Button>
        </div>
      ) : rows.length ? (
        <ol className="p-2">
          {rows.slice(0, 10).map((x, i) => (
            <li key={x.name + i} className={cx('flex items-center gap-3 rounded-xl px-2 py-1.5', x.me && 'bg-pri-s')}>
              <Place n={i + 1} size={24} />
              <Link to={'/u/' + x.user} className="shrink-0"><Avatar id={x.user} name={x.name} avatar={x.avatar} size={26} /></Link>
              <span className="flex-1 truncate"><Link to={'/u/' + x.user} className="hover:underline">{x.name}</Link>{x.me && <span className="ml-1.5 text-[13px] text-dim">{t('(you)', '（あなた）', '（你）')}</span>}</span>
              <span className="num text-dim">{x.score.toLocaleString()}</span>
            </li>
          ))}
        </ol>
      ) : (
        <div className="px-4 py-6 text-center text-[14px] text-dim">
          {!rank.data ? (rank.error ? errorText(rank.error, t) : t('Loading…', '読み込み中…', '加载中…'))
            : who === 'all' ? t('No scores yet. Be the first.', 'まだスコアがありません。最初の一人になりましょう。', '还没有人上榜，来当第一个。')
            : t('Neither you nor your friends have a score here yet.', 'あなたもフレンドも、まだスコアがありません。', '你和好友在这个游戏里都还没有成绩。')}
        </div>
      )}
      {who === 'friends' && me && <div className="border-t border-line px-4 py-2.5 text-[13px]"><Link to="/friends" className="flex items-center gap-1.5 text-dim hover:text-ink"><UserPlus size={15} />{t('Add friends', 'フレンドを追加', '添加好友')}</Link></div>}
    </Card>
  );
}

// ───────── Comments under a game ─────────

interface Comment { id: number; user: string; avatar: string | null; name: string; body: string; status: 'pending' | 'shown' | 'hidden'; at: string; mine: boolean }
const MAX = 500;

export function Comments({ gameId, open }: { gameId: string; open: boolean }) {
  const t = useT();
  const { me, signIn } = useSession();
  const list = useApi<{ comments: Comment[] }>(`/games/${encodeURIComponent(gameId)}/comments`);
  const [text, setText] = useState('');
  const [busy, setBusy] = useState(false);
  const [removing, setRemoving] = useState<Comment | null>(null);
  const rows = list.data?.comments ?? [];
  const length = [...text.trim()].length;
  const send = async () => {
    if (!length || length > MAX || busy) return;
    setBusy(true);
    try {
      const r = await api<{ status: Comment['status'] }>(`/games/${gameId}/comments`, { text });
      setText('');
      toast(r.status === 'shown' ? t('Comment posted', 'コメントを投稿しました', '评论已发布')
        : r.status === 'hidden' ? t('This comment cannot be shown: it breaks the rules for comments.', 'このコメントはルールに合わないため表示できません。', '这条评论不符合评论规则，不能显示。')
        : t('Thanks. Your comment appears for everyone once it has been checked.', 'ありがとうございます。確認が済むと、みんなに表示されます。', '谢谢。评论审核通过后会显示给所有人。'), r.status === 'hidden');
      list.reload();
    } catch (e) { toast(errorText(e, t), true); }
    setBusy(false);
  };
  const remove = async () => {
    if (!removing) return;
    try { await api('/comments/' + removing.id, undefined, 'DELETE'); list.reload(); } catch (e) { toast(errorText(e, t), true); }
    setRemoving(null);
  };
  return (
    <section className="mt-8">
      <h2 className="flex items-center gap-2 text-lg font-semibold"><MessageSquare size={19} className="text-pri" />{t('Comments', 'コメント', '评论')}{rows.some((c) => c.status === 'shown') && <span className="num text-[14px] font-normal text-dim">{rows.filter((c) => c.status === 'shown').length}</span>}</h2>
      {!open ? null : me ? (
        <div className="mt-3 rounded-2xl border border-line bg-card p-3 focus-within:border-pri">
          <textarea value={text} onChange={(e) => setText(e.target.value)} rows={3} maxLength={MAX * 2} data-comment-box
            onKeyDown={(e) => { if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) { e.preventDefault(); send(); } }}
            placeholder={t('What did you think of this game?', 'このゲームはどうでしたか？', '这个游戏玩起来怎么样？')}
            className="block w-full resize-none bg-transparent outline-none placeholder:text-mute" />
          <div className="mt-2 flex items-center justify-between gap-3">
            <span className={cx('num text-[13px]', length > MAX ? 'text-err' : 'text-mute')}>{length} / {MAX}</span>
            <Button kind="primary" disabled={!length || length > MAX || busy} onClick={send}><Send size={16} />{t('Post', '投稿', '发布')}</Button>
          </div>
        </div>
      ) : (
        <div className="mt-3 flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-line bg-card px-4 py-3">
          <span className="text-dim">{t('Sign in to leave a comment.', 'コメントするにはログインしてください。', '登录后可以发表评论。')}</span>
          <Button kind="primary" onClick={signIn}>{t('Sign in', 'ログイン', '登录')}</Button>
        </div>
      )}
      <ul className="mt-4 space-y-3">
        {rows.map((c) => (
          <li key={c.id} className="flex gap-3" data-comment={c.status}>
            <Link to={'/u/' + c.user} className="shrink-0"><Avatar id={c.user} name={c.name} avatar={c.avatar} size={36} /></Link>
            <div className="min-w-0 flex-1">
              <div className="flex flex-wrap items-center gap-x-2 gap-y-1 text-[14px]">
                <Link to={'/u/' + c.user} className="font-medium hover:underline">{c.name}</Link>
                <span className="text-mute">{day(c.at)}</span>
                {c.status === 'pending' && <Pill tone="warn">{t('Being checked, only you see it', '確認中（あなただけに表示）', '审核中，只有你能看到')}</Pill>}
                {c.status === 'hidden' && <Pill tone="err">{t('Not shown to others', 'ほかの人には非表示', '未对他人显示')}</Pill>}
              </div>
              <p className="mt-0.5 whitespace-pre-wrap break-words text-ink/90">{c.body}</p>
            </div>
            {(c.mine || me?.role === 'admin') && <IconButton label={t('Delete', '削除', '删除')} className="h-9 w-9 shrink-0" onClick={() => setRemoving(c)}><Trash2 size={16} /></IconButton>}
          </li>
        ))}
      </ul>
      {list.data && !rows.length && <p className="mt-2 text-[14px] text-dim">{t('No comments yet.', 'まだコメントはありません。', '还没有评论。')}</p>}
      {removing && (
        <Modal title={t('Delete this comment?', 'このコメントを削除しますか？', '删除这条评论？')} onClose={() => setRemoving(null)} onSubmit={remove}
          footer={<><Button onClick={() => setRemoving(null)}>{t('Cancel', 'キャンセル', '取消')}</Button><Button kind="danger" type="submit">{t('Delete', '削除', '删除')}</Button></>}>
          <p className="whitespace-pre-wrap break-words text-dim">{removing.body}</p>
        </Modal>
      )}
    </section>
  );
}

// ───────── Friends ─────────

interface Person { id: string; name: string; avatar?: string | null; at?: string; since?: string }
interface FriendsData { code: string; friends: Person[]; incoming: Person[]; outgoing: Person[] }

function PersonRow({ p, note, children }: { p: Person; note?: string; children: React.ReactNode }) {
  return (
    <li className="flex items-center gap-3 px-4 py-2.5">
      <Link to={'/u/' + p.id} className="shrink-0"><Avatar id={p.id} name={p.name} avatar={p.avatar} size={36} /></Link>
      <span className="min-w-0 flex-1"><Link to={'/u/' + p.id} className="block truncate font-medium hover:underline">{p.name}</Link>{note && <span className="block truncate text-[13px] text-dim">{note}</span>}</span>
      {children}
    </li>
  );
}

export function FriendsPage() {
  const t = useT();
  const { me, signIn } = useSession();
  const data = useApi<FriendsData>(me ? '/friends' : null);
  const [code, setCode] = useState(() => new URLSearchParams(location.search).get('add') ?? '');
  const [busy, setBusy] = useState(false);
  const [leaving, setLeaving] = useState<Person | null>(null);
  if (me === null) {
    return (
      <Empty>
        <p>{t('Sign in to add friends and compare scores with them.', 'ログインすると、フレンドを追加してスコアを比べられます。', '登录后可以添加好友，并和好友比成绩。')}</p>
        <Button kind="primary" className="mt-4" onClick={signIn}>{t('Sign in', 'ログイン', '登录')}</Button>
      </Empty>
    );
  }
  const d = data.data;
  const pretty = (c: string) => c.slice(0, 4) + '-' + c.slice(4);
  const act = async (run: () => Promise<unknown>, done?: string) => {
    try { await run(); if (done) toast(done); data.reload(); } catch (e) { toast(errorText(e, t), true); }
  };
  const add = async () => {
    if (!code.trim() || busy) return;
    setBusy(true);
    try {
      const r = await api<{ name: string; friends: boolean }>('/friends', { code });
      setCode('');
      toast(r.friends ? t(`You and ${r.name} are friends now`, `${r.name} さんとフレンドになりました`, `你和 ${r.name} 已经是好友了`) : t(`Request sent to ${r.name}`, `${r.name} さんに申請を送りました`, `已向 ${r.name} 发出好友申请`));
      data.reload();
    } catch (e) { toast(errorText(e, t), true); }
    setBusy(false);
  };
  const copy = (text: string, said: string) => { navigator.clipboard?.writeText(text).catch(() => {}); toast(said); };
  return (
    <>
      <h1 className="flex items-center gap-2 text-2xl font-semibold tracking-tight"><Users size={24} className="text-pri" />{t('Friends', 'フレンド', '好友')}</h1>
      <p className="mt-1 text-dim">{t('Friends appear on the friends leaderboard of every game.', 'フレンドは、各ゲームのフレンドランキングに表示されます。', '好友会出现在每个游戏的好友排行榜里。')}</p>
      <div className="mt-5 grid gap-4 md:grid-cols-2">
        <Card className="p-4">
          <div className="text-[14px] text-dim">{t('Your friend code', 'あなたのフレンドコード', '你的好友码')}</div>
          <div className="mt-1 flex flex-wrap items-center gap-3">
            <span className="num text-2xl font-semibold tracking-[0.12em]" data-friend-code>{d ? pretty(d.code) : '····-····'}</span>
            {d && <Button onClick={() => copy(pretty(d.code), t('Code copied', 'コードをコピーしました', '好友码已复制'))}><Copy size={16} />{t('Copy', 'コピー', '复制')}</Button>}
            {d && <Button onClick={() => copy(`${location.origin}/friends?add=${d.code}`, t('Link copied', 'リンクをコピーしました', '链接已复制'))}>{t('Copy invite link', '招待リンクをコピー', '复制邀请链接')}</Button>}
          </div>
          <p className="mt-2 text-[13px] text-dim">{t('Give this code to a friend. They type it in on this page.', 'このコードをフレンドに伝えてください。相手がこのページで入力します。', '把这个码告诉朋友，对方在这个页面输入即可。')}</p>
        </Card>
        <Card className="p-4">
          <div className="text-[14px] text-dim">{t('Add a friend by code', 'コードでフレンドを追加', '用好友码添加好友')}</div>
          <form className="mt-2 flex gap-2" onSubmit={(e) => { e.preventDefault(); add(); }}>
            <input value={code} onChange={(e) => setCode(e.target.value)} maxLength={12} autoCapitalize="characters" autoComplete="off" spellCheck={false} data-friend-input
              placeholder="ABCD-2345" className={cx(inputClass, 'num uppercase tracking-[0.12em]')} />
            <Button kind="primary" type="submit" disabled={!code.trim() || busy}><UserPlus size={16} />{t('Add', '追加', '添加')}</Button>
          </form>
        </Card>
      </div>
      {!!d?.incoming.length && (
        <>
          <h2 className="mb-2 mt-6 font-semibold">{t('Requests to you', 'あなたへの申請', '收到的申请')}</h2>
          <Card><ul className="divide-y divide-line/60">{d.incoming.map((p) => (
            <PersonRow key={p.id} p={p} note={p.at && day(p.at)}>
              <Button kind="primary" onClick={() => act(() => api(`/friends/${p.id}/accept`, {}), t(`You and ${p.name} are friends now`, `${p.name} さんとフレンドになりました`, `你和 ${p.name} 已经是好友了`))}><Check size={16} />{t('Accept', '承認', '同意')}</Button>
              <IconButton label={t('Decline', '拒否', '拒绝')} onClick={() => act(() => api('/friends/' + p.id, undefined, 'DELETE'))}><X size={18} /></IconButton>
            </PersonRow>
          ))}</ul></Card>
        </>
      )}
      {!!d?.outgoing.length && (
        <>
          <h2 className="mb-2 mt-6 font-semibold">{t('Waiting for an answer', '返事待ち', '等待对方同意')}</h2>
          <Card><ul className="divide-y divide-line/60">{d.outgoing.map((p) => (
            <PersonRow key={p.id} p={p} note={p.at && day(p.at)}>
              <Button onClick={() => act(() => api('/friends/' + p.id, undefined, 'DELETE'))}>{t('Take back', '取り消す', '撤回')}</Button>
            </PersonRow>
          ))}</ul></Card>
        </>
      )}
      <h2 className="mb-2 mt-6 font-semibold">{t('Your friends', 'フレンド一覧', '我的好友')}{!!d?.friends.length && <span className="num ml-2 font-normal text-dim">{d.friends.length}</span>}</h2>
      {d?.friends.length ? (
        <Card><ul className="divide-y divide-line/60">{d.friends.map((p) => (
          <PersonRow key={p.id} p={p} note={p.since && t(`Friends since ${day(p.since)}`, `${day(p.since)} からフレンド`, `${day(p.since)} 成为好友`)}>
            <IconButton label={t('Remove friend', 'フレンドを解除', '删除好友')} onClick={() => setLeaving(p)}><UserMinus size={18} /></IconButton>
          </PersonRow>
        ))}</ul></Card>
      ) : <p className="text-[14px] text-dim">{d ? t('No friends yet. Share your code to start.', 'まだフレンドがいません。コードを伝えて始めましょう。', '还没有好友，把好友码发给朋友吧。') : data.error ? errorText(data.error, t) : t('Loading…', '読み込み中…', '加载中…')}</p>}
      {leaving && (
        <Modal title={t(`Remove ${leaving.name}?`, `${leaving.name} さんを解除しますか？`, `删除好友 ${leaving.name}？`)} onClose={() => setLeaving(null)}
          onSubmit={() => { const p = leaving; setLeaving(null); act(() => api('/friends/' + p.id, undefined, 'DELETE')); }}
          footer={<><Button onClick={() => setLeaving(null)}>{t('Cancel', 'キャンセル', '取消')}</Button><Button kind="danger" type="submit">{t('Remove', '解除', '删除')}</Button></>}>
          <p className="text-dim">{t('You disappear from each other\'s friends leaderboards. You can add each other again later.', 'お互いのフレンドランキングから外れます。あとでもう一度追加できます。', '你们会从彼此的好友排行榜里消失，之后可以重新添加。')}</p>
        </Modal>
      )}
    </>
  );
}

// ───────── Company admin: comments ─────────

interface AdminComment { id: number; game_id: string; game: string; name: string; email: string; body: string; status: Comment['status']; note: string | null; reviewed_by: string | null; at: string }

export function CommentsAdminPage() {
  const t = useT();
  const [status, setStatus] = useState<Comment['status']>('pending');
  const data = useApi<{ comments: AdminComment[] }>('/admin/comments?status=' + status);
  const rows = data.data?.comments ?? [];
  const paged = usePaged(rows);
  const decide = async (c: AdminComment, show: boolean) => {
    try { await api(`/admin/comments/${c.id}/review`, { show }); toast(show ? t('Shown', '表示しました', '已显示') : t('Hidden', '非表示にしました', '已隐藏')); data.reload(); } catch (e) { toast(errorText(e, t), true); }
  };
  const tabs: { id: Comment['status']; label: string }[] = [
    { id: 'pending', label: t('Waiting', '確認待ち', '待审核') },
    { id: 'shown', label: t('Shown', '表示中', '已显示') },
    { id: 'hidden', label: t('Hidden', '非表示', '已隐藏') },
  ];
  return (
    <>
      <PageHead title={t('Comments', 'コメント', '评论')} sub={t('A comment is shown to other players only after it was let through here. Automatic review is not connected yet.', 'コメントは、ここで通したものだけがほかのプレイヤーに表示されます。自動審査はまだ接続されていません。', '评论只有在这里放行后才会显示给其他玩家。自动审核还没有接上。')} />
      <div className="mb-4 inline-flex rounded-full border border-line bg-card p-1">
        {tabs.map((x) => <button key={x.id} type="button" onClick={() => setStatus(x.id)} className={cx('rounded-full px-4 py-1.5 text-[14px] font-medium', status === x.id ? 'bg-pri text-pri-ink' : 'text-dim hover:text-ink')}>{x.label}</button>)}
      </div>
      {rows.length ? (
        <>
          <Table head={<><th>{t('Comment', 'コメント', '评论')}</th><th>{t('Game', 'ゲーム', '游戏')}</th><th>{t('By', '投稿者', '发表人')}</th><th>{t('Date', '日付', '日期')}</th><th /></>}>
            {paged.rows.map((c) => (
              <tr key={c.id}>
                <td className="max-w-[420px] whitespace-pre-wrap break-words">{c.body}{c.note && <div className="mt-1 text-[13px] text-dim">{c.reviewed_by === 'ai' ? t('Automatic review: ', '自動審査：', '自动审核：') : ''}{c.note}</div>}</td>
                <td><Link to={'/g/' + c.game_id} className="hover:text-pri">{c.game}</Link></td>
                <td><div>{c.name}</div><div className="text-[13px] text-dim">{c.email}</div></td>
                <td className="num whitespace-nowrap text-dim">{day(c.at)}</td>
                <td className="whitespace-nowrap text-right">
                  {c.status !== 'shown' && <Button kind="primary" size="sm" onClick={() => decide(c, true)}><Eye size={15} />{t('Show', '表示', '显示')}</Button>}
                  {c.status !== 'hidden' && <Button size="sm" className="ml-2" onClick={() => decide(c, false)}><EyeOff size={15} />{t('Hide', '非表示', '隐藏')}</Button>}
                </td>
              </tr>
            ))}
          </Table>
          <Pager {...paged} />
        </>
      ) : <Empty>{data.loading ? t('Loading…', '読み込み中…', '加载中…') : data.error ? errorText(data.error, t) : t('Nothing here.', 'ここには何もありません。', '这里没有内容。')}</Empty>}
    </>
  );
}
