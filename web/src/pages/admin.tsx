// Company admin: review queue, listing, featured row, creators and invitations.

import { ArrowDown, ArrowUp, Ban, Bot, Check, Copy, Eye, EyeOff, Languages, MailPlus, ShieldAlert, ShieldCheck, Star, Tags, X } from 'lucide-react';
import { useMemo, useState } from 'react';
import { useSession } from '../account';
import { api, errorText, refreshAll, useApi } from '../api';
import { CATEGORIES, STATUS_TONE, categoryName, day, statusName, usd, RATINGS, ratingName, type Game, type GameStatus, type GameTexts } from '../data';
import { MAX_TAGS, TagPicker, type Tag } from '../tags';
import { compact, useT, type T } from '../i18n';
import { SearchBox, useList } from '../list';
import { TrialModal } from './admin-staff';

/** Each language by its own name, as the language menu shows them. */
const LANG_NAMES = { en: 'English', ja: '日本語', zh: '中文' } as const;
import { Button, Card, Cover, Empty, Field, IconButton, Modal, PageHead, Pager, Pill, Select, Stat, Switch, Table, copyText, cx, inputClass, toast, usePaged } from '../ui';

type GameList = { games: Game[] };
interface Overview { review: number; listed: number; creators: number; players: number; plays: number }

function reasons(t: T) {
  return [
    { value: 'offtopic', label: t('admin.contentThatIsNot') },
    { value: 'defame', label: t('admin.attacksOrDefamesA') },
    { value: 'sexual', label: t('admin.sexualOrRevealingContent') },
    { value: 'broken', label: t('admin.doesNotRunOr') },
    { value: 'other', label: t('admin.other') },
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
  return <div className="p-4"><Empty>{from.error ? errorText(from.error, t) : from.loading ? t('common.loading') : empty}</Empty></div>;
}

/** The automatic check comes before a person looks. Until it is connected, the row says so instead of guessing. */
function AutoCheck({ game, t }: { game: Game; t: T }) {
  if (!game.auto) return <Pill><Bot size={13} />{t('admin.notChecked')}</Pill>;
  const ok = game.auto.verdict === 'approve';
  return <Pill tone={ok ? 'ok' : 'err'}>{ok ? <ShieldCheck size={13} /> : <ShieldAlert size={13} />}{ok ? t('admin.passed') : t('admin.flagged')}</Pill>;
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
  const [trying, setTrying] = useState<Game | null>(null);
  const rows = queue.data?.games ?? [];
  const flagged = rows.filter((x) => x.auto && x.auto.verdict !== 'approve').length;

  const close = () => { setOpen(null); setReject(false); setNote(''); };
  const decide = async (ok: boolean) => {
    if (!open) return;
    setBusy(true);
    try {
      const why = reasons(t).find((r) => r.value === reason)?.label ?? '';
      await api(`/admin/games/${open.id}/review`, ok ? { verdict: 'approve' } : { verdict: 'reject', note: note.trim() ? `${why}: ${note.trim()}` : why });
      toast(ok ? t('admin.isNowLive', { title: open.title }) : t('admin.wasSentBack', { title: open.title }));
      close();
      refreshAll();
    } catch (e) { toast(errorText(e, t), true); } finally { setBusy(false); }
  };

  return (
    <>
      <PageHead title={t('common.reviewQueue')} sub={t('admin.theAiChecksEvery')} />
      <div className="grid gap-3 sm:grid-cols-3">
        <Stat label={t('admin.waiting')} value={String(rows.length)} />
        <Stat label={t('admin.flaggedByAi')} value={String(flagged)} hint={t('admin.lookAtTheseFirst')} />
        <Stat label={t('admin.liveGames')} value={overview.data ? String(overview.data.listed) : '—'} />
      </div>
      <Card className="mt-5">
        {rows.length ? (
          <Table head={<tr><th>{t('common.game')}</th><th>{t('admin.aiCheck')}</th><th>{t('admin.submitted')}</th><th /></tr>}>
            {rows.map((x) => (
              <tr key={x.id}>
                <td><GameCell game={x} t={t} /></td>
                <td><AutoCheck game={x} t={t} />{x.auto?.note && <div className="mt-1 max-w-xs truncate text-[13px] text-dim">{x.auto.note}</div>}</td>
                <td className="num text-dim">{day(x.updated)}</td>
                <td><div className="flex justify-end"><Button size="sm" kind="primary" onClick={() => setOpen(x)}>{t('admin.review')}</Button></div></td>
              </tr>
            ))}
          </Table>
        ) : <Waiting from={queue} empty={t('admin.nothingIsWaitingFor')} />}
      </Card>

      {/* Trying the game takes the place of the review window and gives it back when closed. */}
      {trying && <TrialModal game={trying} onClose={() => setTrying(null)} />}
      {open && !trying && (
        <Modal title={open.title} onClose={close} wide
          footer={reject
            ? <><Button onClick={() => setReject(false)}>{t('admin.back')}</Button><Button kind="danger" disabled={busy} onClick={() => decide(false)}><X size={16} />{t('admin.sendBack')}</Button></>
            : <><Button kind="danger" onClick={() => setReject(true)}><X size={16} />{t('admin.reject')}</Button><Button kind="primary" disabled={busy} onClick={() => decide(true)}><Check size={16} />{t('admin.approveAndList')}</Button></>}>
          <div className="flex gap-4">
            <Cover id={open.id} colors={open.cover} title="" className="h-24 w-32 shrink-0 rounded-xl" />
            <div className="min-w-0">
              <div className="text-[13px] text-dim">{categoryName(open.category, t)} · {open.creator} · {day(open.updated)}</div>
              <p className="mt-1">{open.blurb || t('admin.noDescriptionYet')}</p>
              <Button size="sm" className="mt-2" data-action="try" onClick={() => setTrying(open)}><Eye size={15} />{t('admin.playIt')}</Button>
            </div>
          </div>
          <div className={cx('mt-4 flex gap-3 rounded-xl border p-3', !open.auto ? 'border-line bg-soft' : open.auto.verdict === 'approve' ? 'border-ok/40 bg-ok/10' : 'border-err/40 bg-err/10')}>
            <Bot size={20} className={!open.auto ? 'text-dim' : open.auto.verdict === 'approve' ? 'text-ok' : 'text-err'} />
            <div>
              <div className="font-medium">{t('admin.aiCheck')}: {!open.auto ? t('admin.notRun') : open.auto.verdict === 'approve' ? t('admin.passed') : t('admin.flagged')}</div>
              <div className="text-[14px] text-dim">{open.auto ? open.auto.note : t('admin.theAutomaticCheckIs')}</div>
            </div>
          </div>
          {reject && (
            <div className="mt-4">
              <Field label={t('admin.reason')}><Select value={reason} onChange={setReason} options={reasons(t)} className="w-full" /></Field>
              <Field label={t('admin.noteToTheCreator')}><textarea value={note} onChange={(e) => setNote(e.target.value)} rows={3} maxLength={400} className={cx(inputClass, 'h-auto py-3')} /></Field>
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
  const [confirm, setConfirm] = useState<Game | null>(null);
  const [tagging, setTagging] = useState<{ game: Game; tags: Tag[] } | null>(null);
  const [trying, setTrying] = useState<Game | null>(null);
  const [writing, setWriting] = useState<{ game: Game; texts: GameTexts } | null>(null);
  const shown = useMemo(() => (games.data?.games ?? []).filter((x) => status === 'all' || x.status === status), [games.data, status]);
  const list = useList(shown, { text: (x) => x.title + ' ' + x.creator + ' ' + x.id, sort: { title: (x) => x.title, status: (x) => x.status, genre: (x) => x.category, plays: (x) => x.plays, likes: (x) => x.likes } });
  const rows = list.found, paged = list.paged;
  const act = async (path: string, body: unknown, done?: string) => {
    try { await api(path, body); if (done) toast(done); refreshAll(); } catch (e) { toast(errorText(e, t), true); }
  };

  return (
    <>
      <PageHead title={t('common.allGames')} sub={t('admin.listUnlistAndRecommend')} />
      <div className="mb-4 flex flex-wrap items-center gap-2">
        <SearchBox value={list.query} onChange={list.setQuery} placeholder={t('admin.searchByTitleOr')} />
        <Select value={status} onChange={setStatus} label={t('common.status')} className="w-48" options={[
          { value: 'all', label: t('common.all') },
          ...(['listed', 'review', 'unlisted', 'rejected', 'draft'] as GameStatus[]).map((s) => ({ value: s, label: statusName(s, t) })),
        ]} />
      </div>
      <Card>
        {rows.length ? (
          <>
            <Table head={<tr>{list.th('title', t('common.game'))}{list.th('status', t('common.status'))}{list.th('genre', t('common.genre'))}<th>{t('common.tags')}</th><th>{t('common.ageRating')}</th>{list.th('plays', t('common.plays'), true)}{list.th('likes', t('admin.likes'), true)}<th>{t('admin.featured')}</th><th /></tr>}>
              {paged.rows.map((x) => (
                <tr key={x.id}>
                  <td><GameCell game={x} t={t} /></td>
                  <td><Pill tone={STATUS_TONE[x.status]}>{statusName(x.status, t)}</Pill></td>
                  <td><Select value={x.category} className="w-40" onChange={(category) => act(`/admin/games/${x.id}/category`, { category }, t('admin.genreChanged'))} options={CATEGORIES.map((c) => ({ value: c, label: categoryName(c, t) }))} /></td>
                  <td><Button size="sm" data-edit-tags={x.id} onClick={() => setTagging({ game: x, tags: x.tags ?? [] })}><Tags size={15} /><span className="num">{x.tags?.length ?? 0}</span></Button></td>
                  <td><Select value={x.rating} className="w-32" onChange={(rating) => act(`/admin/games/${x.id}/rating`, { rating }, t('admin.ratingChanged'))} options={RATINGS.map((r) => ({ value: r, label: ratingName(r, t) }))} /></td>
                  <td className="num text-right">{compact(x.plays)}</td>
                  <td className="num text-right">{compact(x.likes)}</td>
                  <td>
                    <IconButton label={x.featured ? t('admin.removeFromFeatured') : t('admin.feature')} disabled={x.status !== 'listed'}
                      className={cx(x.featured && 'text-warn', x.status !== 'listed' && 'opacity-30')} onClick={() => act(`/admin/games/${x.id}/featured`, { on: !x.featured })}>
                      <Star size={19} fill={x.featured ? 'currentColor' : 'none'} />
                    </IconButton>
                  </td>
                  <td>
                    <div className="flex justify-end gap-1">
                      {x.texts && <Button size="sm" kind="ghost" data-edit-texts={x.id} onClick={() => setWriting({ game: x, texts: x.texts! })}><Languages size={15} />{t('admin.texts')}</Button>}
                      <Button size="sm" kind="ghost" data-try={x.id} onClick={() => setTrying(x)}><Eye size={15} />{t('admin.playIt')}</Button>
                      {x.status === 'listed' && <Button size="sm" kind="danger" onClick={() => setConfirm(x)}><EyeOff size={15} />{t('admin.unlist')}</Button>}
                      {x.status === 'unlisted' && <Button size="sm" onClick={() => act(`/admin/games/${x.id}/status`, { status: 'listed' }, t('admin.listedAgain'))}>{t('admin.list')}</Button>}
                    </div>
                  </td>
                </tr>
              ))}
            </Table>
            <Pager {...paged} />
          </>
        ) : <Waiting from={games} empty={t('admin.noGamesMatch')} />}
      </Card>
      {trying && <TrialModal game={trying} onClose={() => setTrying(null)} />}
      {confirm && (
        <Modal title={t('admin.unlistThisGame')} onClose={() => setConfirm(null)}
          onSubmit={() => { act(`/admin/games/${confirm.id}/status`, { status: 'unlisted' }, t('admin.unlisted')); setConfirm(null); }}
          footer={<><Button onClick={() => setConfirm(null)}>{t('common.cancel')}</Button><Button kind="danger" type="submit">{t('admin.unlist')}</Button></>}>
          <p className="text-dim">{t('admin.playersWillNoLonger', { title: confirm.title })}</p>
        </Modal>
      )}
      {writing && (
        <Modal title={t('admin.textsOf', { title: writing.game.texts?.title.en ?? writing.game.title })} wide onClose={() => setWriting(null)}
          onSubmit={() => { act(`/admin/games/${writing.game.id}/texts`, writing.texts, t('admin.textsSaved')); setWriting(null); }}
          footer={<><Button onClick={() => setWriting(null)}>{t('common.cancel')}</Button><Button kind="primary" type="submit" disabled={!writing.texts.title.en.trim()}>{t('common.save')}</Button></>}>
          <p className="mb-4 text-[13px] text-dim">{t('admin.textsHint')}</p>
          {(['en', 'ja', 'zh'] as const).map((l) => (
            <div key={l} className="mb-5 last:mb-0" data-texts-lang={l}>
              <Field label={t('admin.titleIn', { lang: LANG_NAMES[l] })}>
                <input value={writing.texts.title[l]} maxLength={60} className={inputClass}
                  onChange={(e) => setWriting({ ...writing, texts: { ...writing.texts, title: { ...writing.texts.title, [l]: e.target.value } } })} />
              </Field>
              <Field label={t('admin.blurbIn', { lang: LANG_NAMES[l] })}>
                <textarea value={writing.texts.blurb[l]} maxLength={240} rows={2} className={cx(inputClass, 'h-auto resize-none py-2')}
                  onChange={(e) => setWriting({ ...writing, texts: { ...writing.texts, blurb: { ...writing.texts.blurb, [l]: e.target.value } } })} />
              </Field>
            </div>
          ))}
        </Modal>
      )}
      {tagging && (
        <Modal title={t('admin.tagsOf', { title: tagging.game.title })} wide onClose={() => setTagging(null)}
          onSubmit={() => { act(`/admin/games/${tagging.game.id}/tags`, { tags: tagging.tags }, t('admin.tagsChanged')); setTagging(null); }}
          footer={<><Button onClick={() => setTagging(null)}>{t('common.cancel')}</Button><Button kind="primary" type="submit">{t('common.save')}</Button></>}>
          <TagPicker value={tagging.tags} max={MAX_TAGS} onChange={(tags) => setTagging({ ...tagging, tags })} />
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
      <PageHead title={t('common.featured')} sub={t('admin.theseGamesAppearAt')}>
        <Select value="" onChange={(v) => save([...list.map((x) => x.id), v])} label={t('common.add')} className="w-64" options={rest.map((x) => ({ value: x.id, label: x.title }))} />
      </PageHead>
      <Card className="divide-y divide-line/60">
        {list.map((x, i) => (
          <div key={x.id} className="flex items-center gap-3 p-3 sm:p-4">
            <span className="num w-6 text-center text-lg font-semibold text-pri">{i + 1}</span>
            <div className="min-w-0 flex-1"><GameCell game={x} t={t} /></div>
            <span className="num hidden text-dim sm:block">{compact(x.plays)}</span>
            <IconButton label={t('admin.moveUp')} disabled={i === 0} className="disabled:opacity-30" onClick={() => move(i, -1)}><ArrowUp size={18} /></IconButton>
            <IconButton label={t('admin.moveDown')} disabled={i === list.length - 1} className="disabled:opacity-30" onClick={() => move(i, 1)}><ArrowDown size={18} /></IconButton>
            <IconButton label={t('admin.remove')} onClick={() => save(list.filter((y) => y !== x).map((y) => y.id))}><X size={18} /></IconButton>
          </div>
        ))}
        {!list.length && <Waiting from={featured} empty={t('admin.noFeaturedGamesThe')} />}
      </Card>
    </>
  );
}

// ───────── Creators ─────────

interface Creator { id: string; email: string; name: string; created_at: string; banned_at: string | null; games: number; credit_micro: number | null; earned_micro: number | null; markup_percent: number | null; can_upload: number; can_sell: number }
interface Invite { code: string; email: string | null; credit_micro: number | null; created_at: string; used_at: string | null }

export function CreatorsPage() {
  const t = useT();
  const data = useApi<{ creators: Creator[]; invites: Invite[]; markupPercent: number | null }>('/admin/creators');
  const [inviting, setInviting] = useState(false);
  const [email, setEmail] = useState('');
  const [made, setMade] = useState<string | null>(null);
  const people = data.data?.creators ?? [];
  const open = (data.data?.invites ?? []).filter((x) => !x.used_at);
  // Operations gets this list without the money: the server leaves those figures out.
  const money = data.data?.markupPercent !== null;
  const list = useList(people, { text: (p) => p.name + ' ' + p.email, sort: { name: (p) => p.name, games: (p) => p.games, credit: (p) => p.credit_micro, earned: (p) => p.earned_micro, since: (p) => p.created_at } });
  const paged = list.paged;
  const copy = (code: string) => copyText(code, t('admin.codeCopied'));
  const invite = async () => {
    if (email.trim() && !/^\S+@\S+\.\S+$/.test(email.trim())) { toast(t('admin.thatIsNotAn'), true); return; }
    try {
      const r = await api<{ code: string }>('/admin/invites', { email: email.trim() });
      setMade(r.code); setEmail(''); setInviting(false); data.reload();
    } catch (e) { toast(errorText(e, t), true); }
  };
  // What a creator is allowed is switched by the super admin and by operations, not by finance.
  const { me } = useSession();
  const mayAllow = me?.level === 'super' || me?.level === 'ops';
  const allow = async (p: Creator, what: { upload?: boolean; sell?: boolean }) => {
    try { await api(`/admin/creators/${p.id}/rights`, what); toast(t('admin.rightsSaved')); data.reload(); }
    catch (e) { toast(errorText(e, t), true); }
  };
  // One creator's own markup. An empty box with "use the site figure" on goes back to the site's.
  const site = data.data?.markupPercent ?? 0;
  const [rating, setRating] = useState<Creator | null>(null);
  const [percent, setPercent] = useState('');
  const [useSite, setUseSite] = useState(true);
  const rate = (p: Creator) => { setRating(p); setUseSite(p.markup_percent === null); setPercent(p.markup_percent === null ? '' : String(p.markup_percent)); };
  const saveRate = async () => {
    if (!rating) return;
    if (!useSite && !/^\d{1,3}$/.test(percent.trim())) { toast(t('admin.markupBad'), true); return; }
    try {
      await api(`/admin/creators/${rating.id}/markup`, { percent: useSite ? null : Number(percent) });
      toast(t('admin.markupSaved')); setRating(null); data.reload();
    } catch (e) { toast(errorText(e, t), true); }
  };
  const suspend = async (p: Creator, on: boolean) => {
    try { await api(`/admin/creators/${p.id}/suspend`, { on }); toast(on ? t('admin.suspended') : t('admin.restored')); data.reload(); } catch (e) { toast(errorText(e, t), true); }
  };
  return (
    <>
      <PageHead title={t('common.creatorsAndInvites')} sub={t('admin.creatingIsByInvitation')}>
        <Button kind="primary" onClick={() => setInviting(true)}><MailPlus size={17} />{t('admin.inviteACreator')}</Button>
      </PageHead>
      <div className={cx('grid gap-3', money ? 'sm:grid-cols-3' : 'sm:grid-cols-2')}>
        <Stat label={t('admin.creators')} value={String(people.filter((p) => !p.banned_at).length)} />
        <Stat label={t('admin.invitationsNotUsedYet')} value={String(open.length)} />
        {money && <Stat label={t('admin.earnedByCreators')} value={usd(people.reduce((s, p) => s + (p.earned_micro ?? 0), 0))} hint={t('admin.n85OfRevenue')} />}
      </div>
      <div className="mt-5 flex"><SearchBox value={list.query} onChange={list.setQuery} placeholder={t('staff.searchNameOrEmail')} /></div>
      <Card className="mt-4">
        {list.found.length ? (
          <>
            <Table head={<tr>{list.th('name', t('common.creator'))}<th>{t('common.status')}</th>{list.th('games', t('admin.games'), true)}{money && <>{list.th('credit', t('admin.creditLeft'), true)}<th className="text-right">{t('admin.markup')}</th>{list.th('earned', t('common.earned'), true)}</>}{mayAllow && <th>{t('admin.rights')}</th>}{list.th('since', t('admin.since'))}<th /></tr>}>
              {paged.rows.map((p) => (
                <tr key={p.id}>
                  <td><div className="font-medium">{p.name}</div><div className="text-[13px] text-dim">{p.email}</div></td>
                  <td><Pill tone={p.banned_at ? 'err' : 'ok'}>{p.banned_at ? t('admin.suspended2') : t('admin.active')}</Pill></td>
                  <td className="num text-right">{p.games}</td>
                  {money && <><td className="num text-right">{usd(p.credit_micro ?? 0)}</td>
                  <td className="text-right" data-markup={p.id}>
                    <button type="button" onClick={() => rate(p)} title={t('admin.markupSet')} className={cx('num rounded-md px-1.5 py-0.5 hover:bg-soft', p.markup_percent === null ? 'text-dim' : 'font-medium text-ok')}>
                      {p.markup_percent === null ? t('admin.markupSite', { percent: site }) : `${p.markup_percent}%`}
                    </button>
                  </td>
                  <td className="num text-right">{usd(p.earned_micro ?? 0)}</td></>}
                  {mayAllow && (
                    <td data-rights={p.id}>
                      <div className="flex flex-col gap-1.5">
                        <Switch on={p.can_upload > 0} onChange={(on) => void allow(p, { upload: on })} label={t('admin.rightUpload')} />
                        <Switch on={p.can_sell > 0} onChange={(on) => void allow(p, { sell: on })} label={t('admin.rightSell')} />
                      </div>
                    </td>
                  )}
                  <td className="num text-dim">{day(p.created_at)}</td>
                  <td>
                    <div className="flex justify-end">
                      {p.banned_at
                        ? <Button size="sm" onClick={() => suspend(p, false)}>{t('admin.restore')}</Button>
                        : <Button size="sm" kind="ghost" onClick={() => suspend(p, true)}><Ban size={15} />{t('admin.suspend')}</Button>}
                    </div>
                  </td>
                </tr>
              ))}
            </Table>
            <Pager {...paged} />
          </>
        ) : <Waiting from={data} empty={t('admin.noCreatorsYet')} />}
      </Card>

      <h2 className="mb-3 mt-8 text-lg font-semibold">{t('admin.invitationsNotUsedYet')}</h2>
      <Card>
        {open.length ? (
          <Table head={<tr><th>{t('admin.code')}</th><th>{t('admin.for')}</th>{money && <th className="text-right">{t('common.credit')}</th>}<th>{t('admin.made')}</th><th /></tr>}>
            {open.map((x) => (
              <tr key={x.code}>
                <td className="num font-medium">{x.code}</td>
                <td className="text-dim">{x.email ?? t('admin.anyoneWithTheCode')}</td>
                {money && <td className="num text-right">{usd(x.credit_micro ?? 0)}</td>}
                <td className="num text-dim">{day(x.created_at)}</td>
                <td><div className="flex justify-end"><Button size="sm" onClick={() => copy(x.code)}><Copy size={15} />{t('common.copy')}</Button></div></td>
              </tr>
            ))}
          </Table>
        ) : <div className="p-4"><Empty>{t('admin.everyInvitationHasBeen')}</Empty></div>}
      </Card>

      {inviting && (
        <Modal title={t('admin.inviteACreator')} onClose={() => setInviting(false)} onSubmit={invite}
          footer={<><Button onClick={() => setInviting(false)}>{t('common.cancel')}</Button><Button kind="primary" type="submit">{t('admin.makeTheCode')}</Button></>}>
          <Field label={t('admin.emailOptional')} hint={t('admin.withAnAddressOnly')}>
            <input value={email} onChange={(e) => setEmail(e.target.value)} autoFocus type="email" placeholder="name@example.com" className={inputClass} />
          </Field>
          {money && <Field label={t('admin.startingCredit')}><div className="num flex h-10 items-center">$50.00</div></Field>}
        </Modal>
      )}
      {rating && (
        <Modal title={t('admin.markupFor', { name: rating.name })} onClose={() => setRating(null)} onSubmit={saveRate}
          footer={<><Button onClick={() => setRating(null)}>{t('common.cancel')}</Button><Button kind="primary" type="submit">{t('common.save')}</Button></>}>
          <div className="mb-4"><Switch on={useSite} onChange={setUseSite} label={t('admin.markupUseSite')} /></div>
          {!useSite && (
            <Field label={t('admin.markupPercent')} hint={t('admin.markupHint', { percent: site })}>
              <input value={percent} onChange={(e) => setPercent(e.target.value)} autoFocus inputMode="numeric" className={cx(inputClass, 'num')} data-markup-input />
            </Field>
          )}
        </Modal>
      )}
      {made && (
        <Modal title={t('common.invitationCode')} onClose={() => setMade(null)}
          footer={<><Button onClick={() => copy(made)}><Copy size={16} />{t('common.copy')}</Button><Button kind="primary" onClick={() => setMade(null)}>{t('common.done')}</Button></>}>
          <div className="num rounded-xl bg-soft px-4 py-4 text-center text-2xl font-semibold tracking-wider">{made}</div>
          <p className="mt-3 text-dim">{t('admin.sendThisCodeTo')}</p>
        </Modal>
      )}
    </>
  );
}
