// Who is signed in, and the sign-in dialog. Accounts live in a separate account system: the password
// goes straight from the browser to the account system, and this site's server only ever sees the
// short-lived token it gets back.

import { LogIn, LogOut, Heart, ShieldCheck, Sparkles, UserPlus, Users, UserRound, History } from 'lucide-react';
import { Avatar } from './avatar';
import { createContext, useCallback, useContext, useEffect, useRef, useState, type ReactNode } from 'react';
import { api, errorText, refreshAll } from './api';
import { useT } from './i18n';
import { navigate } from './router';
import { Button, Field, Modal, cx, inputClass, toast } from './ui';

export interface Me { id: string; email: string; name: string; role: 'player' | 'creator' | 'admin'; creditMicro: number; bio: string; birth: string | null; age: number | null; avatar: string | null }
interface Site { user: Me | null; devLogin: boolean; accounts: { url: string; key: string } | null }

interface Session {
  /** undefined while the first answer is on its way. */
  me: Me | null | undefined;
  site: Site | null;
  reload: () => Promise<void>;
  signIn: () => void;
  signOut: () => void;
}

const SessionContext = createContext<Session>({ me: undefined, site: null, reload: async () => {}, signIn: () => {}, signOut: () => {} });

export function useSession() {
  return useContext(SessionContext);
}

export function SessionProvider({ children }: { children: ReactNode }) {
  const t = useT();
  const [site, setSite] = useState<Site | null>(null);
  const [failed, setFailed] = useState(false);
  const [asking, setAsking] = useState(false);

  const reload = useCallback(async () => {
    try { setSite(await api<Site>('/me')); setFailed(false); } catch { setFailed(true); }
  }, []);

  useEffect(() => {
    // Coming back from Google or LINE, the account system puts the token after the # of the address.
    const hash = new URLSearchParams(location.hash.slice(1));
    const token = hash.get('access_token');
    const problem = hash.get('error_description');
    if (token || problem) history.replaceState(null, '', location.pathname + location.search);
    if (problem) toast(problem, true);
    (async () => {
      if (token) {
        try { await api('/auth/session', { token }); } catch (e) { toast(errorText(e, t), true); }
      }
      await reload();
      if (token) refreshAll();
    })();
  }, []);

  const signOut = async () => {
    try { await api('/auth/logout', {}); } catch { /* the cookie is cleared on the next answer anyway */ }
    await reload();
    refreshAll();
  };

  const me = site ? site.user : failed ? null : undefined;
  return (
    <SessionContext.Provider value={{ me, site, reload, signIn: () => setAsking(true), signOut }}>
      {children}
      {asking && site && <SignInModal site={site} onClose={() => setAsking(false)} onDone={async () => { setAsking(false); await reload(); refreshAll(); }} />}
    </SessionContext.Provider>
  );
}

function SignInModal({ site, onClose, onDone }: { site: Site; onClose: () => void; onDone: () => void }) {
  const t = useT();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [busy, setBusy] = useState(false);
  // 'in' signs in, 'up' makes a new account, 'sent' says that a confirmation mail is on its way.
  const [mode, setMode] = useState<'in' | 'up' | 'sent'>('in');
  const [name, setName] = useState('');
  const accounts = site.accounts;

  const finish = async (work: () => Promise<unknown>) => {
    setBusy(true);
    try { await work(); onDone(); } catch (e) { toast(e instanceof Error && !(e as { code?: string }).code ? e.message : errorText(e, t), true); } finally { setBusy(false); }
  };

  const withPassword = () => finish(async () => {
    if (!accounts) return;
    if (!email.trim() || !password) throw new Error(t('account.enterYourEmailAnd'));
    const res = await fetch(`${accounts.url}/auth/v1/token?grant_type=password`, {
      method: 'POST', headers: { apikey: accounts.key, 'content-type': 'application/json' }, body: JSON.stringify({ email: email.trim(), password }),
    }).catch(() => null);
    if (!res) throw new Error(t('account.theAccountServiceCannot'));
    if (!res.ok) throw new Error(t('account.theEmailOrPassword'));
    const { access_token } = (await res.json()) as { access_token: string };
    await api('/auth/session', { token: access_token });
  });

  const signUp = async () => {
    if (!accounts || busy) return;
    const say = (text: string) => toast(text, true);
    if (!/^\S+@\S+\.\S+$/.test(email.trim())) return say(t('account.thatIsNotAn'));
    if (password.length < 8) return say(t('account.useAPasswordOf'));
    setBusy(true);
    try {
      const res = await fetch(`${accounts.url}/auth/v1/signup?redirect_to=${encodeURIComponent(location.origin + location.pathname)}`, {
        method: 'POST', headers: { apikey: accounts.key, 'content-type': 'application/json' },
        body: JSON.stringify({ email: email.trim(), password, data: name.trim() ? { display_name: name.trim() } : {} }),
      }).catch(() => null);
      if (!res) return say(t('account.theAccountServiceCannot'));
      const data = (await res.json().catch(() => ({}))) as { access_token?: string; identities?: unknown[]; error_code?: string; code?: number | string; msg?: string };
      if (!res.ok) {
        const why = String(data.error_code ?? data.code ?? '');
        return say(why === 'user_already_exists' || why === 'email_exists' ? t('account.thisEmailAlreadyHas')
          : why === 'weak_password' ? t('account.thisPasswordIsToo')
          : res.status === 429 || why === 'over_email_send_rate_limit' ? t('account.tooManyTriesPlease')
          : t('account.theAccountCouldNot'));
      }
      // With a token the account is ready at once; without one a confirmation mail was sent.
      if (data.access_token) {
        try { await api('/auth/session', { token: data.access_token }); onDone(); } catch (e) { say(errorText(e, t)); }
      } else setMode('sent');
    } finally { setBusy(false); }
  };

  const withProvider = (provider: string) => {
    if (!accounts) return;
    // The account system sends the browser back to this same page when it is done.
    location.href = `${accounts.url}/auth/v1/authorize?provider=${encodeURIComponent(provider)}&redirect_to=${encodeURIComponent(location.origin + location.pathname)}`;
  };

  const up = mode === 'up';
  const linkClass = 'cursor-pointer font-medium text-pri hover:underline';
  return (
    <Modal title={mode === 'sent' ? t('account.checkYourMailbox') : up ? t('account.createAnAccount') : t('common.signIn')}
      onClose={onClose} onSubmit={mode === 'sent' ? onClose : up ? signUp : withPassword}
      footer={!accounts ? undefined : mode === 'sent' ? <Button kind="primary" type="submit">{t('account.ok')}</Button>
        : <><Button onClick={onClose}>{t('common.cancel')}</Button><Button kind="primary" type="submit" disabled={busy}>{up ? <UserPlus size={17} /> : <LogIn size={17} />}{up ? t('account.createAccount') : t('common.signIn')}</Button></>}>
      {accounts && mode === 'sent' ? (
        <p className="text-dim" data-signup-sent>{t('account.weSentAMail', { email: email.trim() })}</p>
      ) : accounts ? (
        <>
          <p className="mb-4 text-dim">{up ? t('account.anAccountKeepsYour') : t('account.playingNeedsNoAccount')}</p>
          {up && <Field label={t('account.nameShownToOthers')}><input value={name} onChange={(e) => setName(e.target.value)} maxLength={24} autoComplete="nickname" className={inputClass} /></Field>}
          <Field label={t('account.email')}><input value={email} onChange={(e) => setEmail(e.target.value)} type="email" autoComplete="username" autoFocus className={inputClass} /></Field>
          <Field label={t('account.password')} hint={up ? t('account.atLeast8Characters') : undefined}><input value={password} onChange={(e) => setPassword(e.target.value)} type="password" autoComplete={up ? 'new-password' : 'current-password'} className={inputClass} /></Field>
          <div className="mt-4 grid gap-2 sm:grid-cols-2">
            <Button onClick={() => withProvider('google')} disabled={busy}>{t('account.continueWithGoogle')}</Button>
            <Button onClick={() => withProvider('custom:line')} disabled={busy}>{t('account.continueWithLine')}</Button>
          </div>
          <p className="mt-4 text-center text-[14px] text-dim">
            {up ? t('account.alreadyHaveAnAccount') : t('account.noAccountYet')}{' '}
            <button type="button" className={linkClass} data-signup-switch onClick={() => setMode(up ? 'in' : 'up')}>{up ? t('common.signIn') : t('account.createOne')}</button>
          </p>
        </>
      ) : <p className="text-dim">{t('account.accountSignInIs')}</p>}
      {site.devLogin && (
        <div className="mt-5 rounded-xl border border-dashed border-line p-3">
          <div className="mb-2 text-[13px] text-dim">{t('account.trialAccountsOnThis')}</div>
          <div className="flex flex-wrap gap-2">
            {([['player@dev.local', t('common.player')], ['nova@dev.local', t('common.creator')], ['admin@dev.local', t('account.company')]] as const).map(([mail, label]) => (
              <Button key={mail} size="sm" disabled={busy} onClick={() => finish(() => api('/auth/dev-login', { email: mail }))}>{label}</Button>
            ))}
          </div>
        </div>
      )}
    </Modal>
  );
}

/** Top-bar button: "Sign in", or the person's initial with a small menu. */
export function AccountMenu() {
  const t = useT();
  const { me, signIn, signOut } = useSession();
  const [open, setOpen] = useState(false);
  const box = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!open) return;
    const away = (e: PointerEvent) => { if (!box.current?.contains(e.target as Node)) setOpen(false); };
    const key = (e: KeyboardEvent) => { if (e.key === 'Escape') setOpen(false); };
    document.addEventListener('pointerdown', away);
    document.addEventListener('keydown', key);
    return () => { document.removeEventListener('pointerdown', away); document.removeEventListener('keydown', key); };
  }, [open]);
  if (me === undefined) return <span className="h-10 w-10" />;
  if (!me) return <Button kind="soft" onClick={signIn}><LogIn size={17} /><span className="hidden sm:inline">{t('common.signIn')}</span></Button>;
  const go = (to: string) => { setOpen(false); navigate(to); };
  const item = 'flex w-full cursor-pointer items-center gap-2.5 rounded-lg px-3 py-2 text-left hover:bg-soft';
  return (
    <div ref={box} className="relative shrink-0">
      <button type="button" onClick={() => setOpen(!open)} aria-label={t('account.account')} title={me.name} aria-haspopup="menu" aria-expanded={open}
        className="flex h-10 w-10 items-center justify-center rounded-full transition hover:brightness-110"><Avatar id={me.id} name={me.name} avatar={me.avatar} size={40} /></button>
      {open && (
        <div role="menu" className="absolute right-0 top-full z-40 mt-1 w-60 rounded-xl border border-line bg-panel p-1 shadow-[0_16px_48px_rgba(0,0,0,.45)]">
          <div className="border-b border-line px-3 py-2"><div className="truncate font-medium">{me.name}</div><div className="truncate text-[13px] text-dim">{me.email}</div></div>
          <button type="button" role="menuitem" className={cx(item, 'mt-1')} onClick={() => go('/profile')}><UserRound size={17} />{t('common.profile')}</button>
          <button type="button" role="menuitem" className={item} onClick={() => go('/favorites')}><Heart size={17} />{t('common.savedGames')}</button>
          <button type="button" role="menuitem" className={item} onClick={() => go('/history')}><History size={17} />{t('common.playHistory')}</button>
          <button type="button" role="menuitem" className={item} onClick={() => go('/friends')}><Users size={17} />{t('common.friends')}</button>
          <button type="button" role="menuitem" className={item} onClick={() => go('/studio')}><Sparkles size={17} />{t('common.studio')}</button>
          {me.role === 'admin' && <button type="button" role="menuitem" className={item} onClick={() => go('/admin')}><ShieldCheck size={17} />{t('common.companyConsole')}</button>}
          <button type="button" role="menuitem" className={item} onClick={() => { setOpen(false); signOut(); }}><LogOut size={17} />{t('account.signOut')}</button>
        </div>
      )}
    </div>
  );
}
