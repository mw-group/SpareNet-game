// A player's profile: their own page to change name, picture, introduction and year of birth,
// and the page other people see.

import { Camera, Gamepad2, Trash2, Trophy } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import { useSession } from '../account';
import { api, errorText, useApi } from '../api';
import { Avatar } from '../avatar';
import { day, type Game } from '../data';
import { useT } from '../i18n';
import { Link } from '../router';
import { Button, Card, Empty, PageHead, Select, Switch, inputClass, toast } from '../ui';
import { GameCard } from './player';

const SIDE = 192;

/** The middle square of a picture, made small and returned as a JPEG data address the server takes. */
async function shrink(file: File): Promise<string> {
  const bitmap = await createImageBitmap(file);
  const cut = Math.min(bitmap.width, bitmap.height);
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = SIDE;
  const g = canvas.getContext('2d')!;
  g.imageSmoothingQuality = 'high';
  g.drawImage(bitmap, (bitmap.width - cut) / 2, (bitmap.height - cut) / 2, cut, cut, 0, 0, SIDE, SIDE);
  bitmap.close();
  // A photo of this size is 10 to 20 KB; step down if one comes out larger than the server takes.
  for (const q of [0.86, 0.7, 0.5]) {
    const url = canvas.toDataURL('image/jpeg', q);
    if (url.length <= 58_000) return url;
  }
  throw new Error('too large');
}

/** Year and month of birth, asked for once. Used on the profile page and in front of a rated game. */
export function BirthFields({ onDone }: { onDone: () => void }) {
  const t = useT();
  const [year, setYear] = useState('');
  const [month, setMonth] = useState('');
  const [busy, setBusy] = useState(false);
  const now = new Date().getFullYear();
  const save = async () => {
    setBusy(true);
    try { await api('/me/profile', { birth: `${year}-${month}` }); onDone(); } catch (e) { toast(errorText(e, t), true); }
    setBusy(false);
  };
  return (
    <div className="flex flex-wrap items-center gap-2" data-birth>
      <Select value={year} onChange={setYear} label={t('profile.year')} className="w-36" options={[{ value: '', label: t('profile.choose') }, ...Array.from({ length: 100 }, (_, i) => ({ value: String(now - i), label: String(now - i) }))]} />
      <Select value={month} onChange={setMonth} label={t('profile.month')} className="w-32" options={[{ value: '', label: t('profile.choose') }, ...Array.from({ length: 12 }, (_, i) => ({ value: String(i + 1).padStart(2, '0'), label: String(i + 1) }))]} />
      <Button kind="primary" disabled={!year || !month || busy} onClick={save}>{t('profile.save')}</Button>
    </div>
  );
}

export function ProfilePage() {
  const t = useT();
  const { me, signIn, reload } = useSession();
  const [name, setName] = useState('');
  const [bio, setBio] = useState('');
  const [busy, setBusy] = useState(false);
  const file = useRef<HTMLInputElement>(null);
  useEffect(() => { if (me) { setName(me.name); setBio(me.bio); } }, [me?.id]);
  if (me === undefined) return <div className="py-16 text-center text-dim">{t('common.loading')}</div>;
  if (!me) return <Empty><p>{t('profile.signInToSee')}</p><Button kind="primary" className="mt-3" onClick={signIn}>{t('common.signIn')}</Button></Empty>;

  const pick = async (f: File | undefined) => {
    if (!f) return;
    setBusy(true);
    try {
      await api('/me/avatar', { image: await shrink(f) });
      await reload();
      toast(t('profile.pictureChanged'));
    } catch (e) { toast(e instanceof Error && !('code' in e) ? t('profile.thisPictureCouldNot') : errorText(e, t), true); }
    setBusy(false);
    if (file.current) file.current.value = '';
  };
  const drop = async () => {
    try { await api('/me/avatar', undefined, 'DELETE'); await reload(); } catch (e) { toast(errorText(e, t), true); }
  };
  const save = async () => {
    setBusy(true);
    try { await api('/me/profile', { name, bio }); await reload(); toast(t('common.saved')); } catch (e) { toast(errorText(e, t), true); }
    setBusy(false);
  };
  const changed = name.trim() !== me.name || bio.trim() !== me.bio;
  const label = 'mb-1.5 block text-[14px] font-medium';
  return (
    <div className="mx-auto max-w-2xl">
      <PageHead title={t('common.profile')} sub={t('profile.whatOtherPlayersSee')}>
        <Link to={'/u/' + me.id} className="text-[14px] text-dim hover:text-ink">{t('profile.seeMyPublicPage')}</Link>
      </PageHead>
      <Card className="p-5">
        <div className="flex flex-wrap items-center gap-4">
          <Avatar id={me.id} name={me.name} avatar={me.avatar} plus={me.plus} size={96} />
          <div className="min-w-0">
            <div className="flex flex-wrap gap-2">
              <Button disabled={busy} onClick={() => file.current?.click()}><Camera size={17} />{t('profile.uploadAPicture')}</Button>
              {me.avatar && <Button kind="ghost" disabled={busy} onClick={drop}><Trash2 size={16} />{t('profile.useTheDrawnFace')}</Button>}
            </div>
            <p className="mt-2 text-[13px] text-dim">{t('profile.jpegPngOrWebp')}</p>
            <input ref={file} type="file" accept="image/jpeg,image/png,image/webp" className="hidden" data-avatar-file onChange={(e) => pick(e.target.files?.[0])} />
          </div>
        </div>
        <form className="mt-6 space-y-4" onSubmit={(e) => { e.preventDefault(); if (changed) save(); }}>
          <label className="block"><span className={label}>{t('profile.name')}</span>
            <input value={name} onChange={(e) => setName(e.target.value)} maxLength={24} className={inputClass} data-profile-name /></label>
          <label className="block"><span className={label}>{t('profile.aboutMe')}</span>
            <textarea value={bio} onChange={(e) => setBio(e.target.value)} maxLength={160} rows={3} className={inputClass + ' h-auto resize-none py-2'} placeholder={t('profile.aFewWordsAbout')} /></label>
          <div className="flex justify-end"><Button kind="primary" type="submit" disabled={!changed || busy || [...name.trim()].length < 2}>{t('profile.save')}</Button></div>
        </form>
      </Card>
      <Card className="mt-4 p-5">
        <h2 className="font-semibold">{t('profile.yearOfBirth')}</h2>
        <p className="mb-3 mt-1 text-[13px] text-dim">{t('profile.neededOnlyForGames')}</p>
        {me.birth
          ? <div className="num text-ink" data-birth-set>{me.birth.replace('-', ' / ')}<span className="ml-3 text-[13px] text-dim">{t('profile.yearsOld', { age: me.age ?? '' })}</span></div>
          : <BirthFields onDone={async () => { await reload(); toast(t('common.saved')); }} />}
      </Card>
      <Card className="mt-4 p-5">
        <h2 className="font-semibold">{t('profile.playRecords')}</h2>
        <p className="mb-3 mt-1 text-[13px] text-dim">{t('profile.playRecordsText')}</p>
        <Switch on={!me.hidePlays} label={t('profile.showMyPlays')} onChange={async (on) => {
          try { await api('/me/profile', { hidePlays: !on }); await reload(); toast(t('common.saved')); } catch (e) { toast(errorText(e, t), true); }
        }} />
      </Card>
    </div>
  );
}

interface PublicPlayer { id: string; name: string; bio: string; creator: boolean; joined: string; avatar: string | null; plus?: boolean }

export function PlayerPage({ id }: { id: string }) {
  const t = useT();
  const { me } = useSession();
  const page = useApi<{ player: PublicPlayer; games: Game[]; scores: { id: string; title: string; score: number; at: string }[] }>('/users/' + encodeURIComponent(id));
  if (!page.data) return page.error ? <Empty>{page.error.status === 404 ? t('profile.thisPlayerWasNot') : errorText(page.error, t)}</Empty> : <div className="py-16 text-center text-dim">{t('common.loading')}</div>;
  const { player, games, scores } = page.data;
  return (
    <div className="mx-auto max-w-5xl">
      <Card className="flex flex-wrap items-center gap-5 p-5">
        <Avatar id={player.id} name={player.name} avatar={player.avatar} plus={player.plus} size={96} />
        <div className="min-w-0 flex-1">
          <h1 className="truncate text-2xl font-semibold tracking-tight" data-player-name>{player.name}</h1>
          <div className="mt-1 text-[14px] text-dim">{player.creator ? t('common.creator') : t('common.player')} · {t('profile.hereSince', { joined: day(player.joined) })}</div>
          {player.bio && <p className="mt-2 whitespace-pre-wrap break-words text-ink/90">{player.bio}</p>}
        </div>
        {me?.id === player.id && <Link to="/profile"><Button>{t('profile.editProfile')}</Button></Link>}
      </Card>
      {!!games.length && (
        <section className="mt-8">
          <h2 className="mb-3 flex items-center gap-2 text-lg font-semibold"><Gamepad2 size={19} className="text-pri" />{t('profile.gamesMade')}</h2>
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4">{games.map((g) => <GameCard key={g.id} game={g} />)}</div>
        </section>
      )}
      <section className="mt-8">
        <h2 className="mb-3 flex items-center gap-2 text-lg font-semibold"><Trophy size={19} className="text-pri" />{t('profile.bestScores')}</h2>
        {scores.length ? (
          <Card><ul className="divide-y divide-line/60">{scores.map((s) => (
            <li key={s.id} className="flex items-center gap-3 px-4 py-2.5">
              <Link to={'/g/' + s.id} className="min-w-0 flex-1 truncate font-medium hover:underline">{s.title}</Link>
              <span className="text-[13px] text-mute">{day(s.at)}</span>
              <span className="num w-24 text-right text-ink">{Number(s.score).toLocaleString()}</span>
            </li>
          ))}</ul></Card>
        ) : <p className="text-[14px] text-dim">{t('profile.noScoresYet')}</p>}
      </section>
    </div>
  );
}
