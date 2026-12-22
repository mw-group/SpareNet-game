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
    if (!email.trim() || !password) throw new Error(t('Enter your email and password.', 'メールとパスワードを入力してください。', '请输入邮箱和密码。'));
    const res = await fetch(`${accounts.url}/auth/v1/token?grant_type=password`, {
      method: 'POST', headers: { apikey: accounts.key, 'content-type': 'application/json' }, body: JSON.stringify({ email: email.trim(), password }),
    }).catch(() => null);
    if (!res) throw new Error(t('The account service cannot be reached.', 'アカウントサービスに接続できません。', '连不上账号服务。'));
    if (!res.ok) throw new Error(t('The email or password is not right.', 'メールまたはパスワードが違います。', '邮箱或密码不正确。'));
    const { access_token } = (await res.json()) as { access_token: string };
    await api('/auth/session', { token: access_token });
  });

  const signUp = async () => {
    if (!accounts || busy) return;
    const say = (text: string) => toast(text, true);
    if (!/^\S+@\S+\.\S+$/.test(email.trim())) return say(t('That is not an email address.', 'メールアドレスの形式が正しくありません。', '邮箱地址格式不对。'));
    if (password.length < 8) return say(t('Use a password of at least 8 characters.', 'パスワードは 8 文字以上にしてください。', '密码至少要 8 位。'));
    setBusy(true);
    try {
      const res = await fetch(`${accounts.url}/auth/v1/signup?redirect_to=${encodeURIComponent(location.origin + location.pathname)}`, {
        method: 'POST', headers: { apikey: accounts.key, 'content-type': 'application/json' },
        body: JSON.stringify({ email: email.trim(), password, data: name.trim() ? { display_name: name.trim() } : {} }),
      }).catch(() => null);
      if (!res) return say(t('The account service cannot be reached.', 'アカウントサービスに接続できません。', '连不上账号服务。'));
      const data = (await res.json().catch(() => ({}))) as { access_token?: string; identities?: unknown[]; error_code?: string; code?: number | string; msg?: string };
      if (!res.ok) {
        const why = String(data.error_code ?? data.code ?? '');
        return say(why === 'user_already_exists' || why === 'email_exists' ? t('This email already has an account. Sign in instead.', 'このメールアドレスは登録済みです。ログインしてください。', '这个邮箱已经注册过了，请直接登录。')
          : why === 'weak_password' ? t('This password is too easy to guess. Choose a longer one.', 'このパスワードは推測されやすいです。もっと長いものにしてください。', '这个密码太容易被猜到，请换一个更长的。')
          : res.status === 429 || why === 'over_email_send_rate_limit' ? t('Too many tries. Please wait a few minutes.', '試行回数が多すぎます。数分待ってからお試しください。', '尝试次数太多，请过几分钟再试。')
          : t('The account could not be made. Please try again.', 'アカウントを作成できませんでした。もう一度お試しください。', '账号没有创建成功，请再试一次。'));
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
    <Modal title={mode === 'sent' ? t('Check your mailbox', 'メールを確認してください', '请查收邮件') : up ? t('Create an account', 'アカウント作成', '注册账号') : t('Sign in', 'ログイン', '登录')}
      onClose={onClose} onSubmit={mode === 'sent' ? onClose : up ? signUp : withPassword}
      footer={!accounts ? undefined : mode === 'sent' ? <Button kind="primary" type="submit">{t('OK', 'OK', '好的')}</Button>
        : <><Button onClick={onClose}>{t('Cancel', 'キャンセル', '取消')}</Button><Button kind="primary" type="submit" disabled={busy}>{up ? <UserPlus size={17} /> : <LogIn size={17} />}{up ? t('Create account', '登録する', '注册') : t('Sign in', 'ログイン', '登录')}</Button></>}>
      {accounts && mode === 'sent' ? (
        <p className="text-dim" data-signup-sent>{t(`We sent a mail to ${email.trim()}. Open the link in it to finish, then sign in here.`, `${email.trim()} にメールを送りました。メール内のリンクを開いて登録を完了し、ここでログインしてください。`, `我们给 ${email.trim()} 发了一封邮件。点开里面的链接完成注册，然后回到这里登录。`)}</p>
      ) : accounts ? (
        <>
          <p className="mb-4 text-dim">{up ? t('An account keeps your likes, saved games, scores and friends.', 'アカウントがあると、いいね、保存、スコア、フレンドが残ります。', '有了账号，点赞、收藏、成绩和好友都会保存下来。') : t('Playing needs no account; liking, saving and rankings do.', '遊ぶだけならアカウントは不要です。いいね、保存、ランキングにはログインが必要です。', '只是玩游戏不需要账号；点赞、收藏和上排行榜需要登录。')}</p>
          {up && <Field label={t('Name shown to others (optional)', '表示名（任意）', '显示给别人的名字（可不填）')}><input value={name} onChange={(e) => setName(e.target.value)} maxLength={24} autoComplete="nickname" className={inputClass} /></Field>}
          <Field label={t('Email', 'メール', '邮箱')}><input value={email} onChange={(e) => setEmail(e.target.value)} type="email" autoComplete="username" autoFocus className={inputClass} /></Field>
          <Field label={t('Password', 'パスワード', '密码')} hint={up ? t('At least 8 characters.', '8 文字以上。', '至少 8 位。') : undefined}><input value={password} onChange={(e) => setPassword(e.target.value)} type="password" autoComplete={up ? 'new-password' : 'current-password'} className={inputClass} /></Field>
          <div className="mt-4 grid gap-2 sm:grid-cols-2">
            <Button onClick={() => withProvider('google')} disabled={busy}>{t('Continue with Google', 'Google で続ける', '用 Google 继续')}</Button>
            <Button onClick={() => withProvider('custom:line')} disabled={busy}>{t('Continue with LINE', 'LINE で続ける', '用 LINE 继续')}</Button>
          </div>
          <p className="mt-4 text-center text-[14px] text-dim">
            {up ? t('Already have an account?', 'アカウントをお持ちですか？', '已经有账号了？') : t('No account yet?', 'アカウントをお持ちでないですか？', '还没有账号？')}{' '}
            <button type="button" className={linkClass} data-signup-switch onClick={() => setMode(up ? 'in' : 'up')}>{up ? t('Sign in', 'ログイン', '登录') : t('Create one', '新規登録', '注册一个')}</button>
          </p>
        </>
      ) : <p className="text-dim">{t('Account sign-in is not set up on this server.', 'このサーバーではアカウントログインが設定されていません。', '这台服务器还没有配置账号登录。')}</p>}
      {site.devLogin && (
        <div className="mt-5 rounded-xl border border-dashed border-line p-3">
          <div className="mb-2 text-[13px] text-dim">{t('Trial accounts, on this computer only', 'お試しアカウント（このコンピューターのみ）', '试用账号（仅这台电脑有效）')}</div>
          <div className="flex flex-wrap gap-2">
            {([['player@dev.local', t('Player', 'プレイヤー', '玩家')], ['nova@dev.local', t('Creator', 'クリエイター', '创作者')], ['admin@dev.local', t('Company', '運営', '公司管理员')]] as const).map(([mail, label]) => (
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
  if (!me) return <Button kind="soft" onClick={signIn}><LogIn size={17} /><span className="hidden sm:inline">{t('Sign in', 'ログイン', '登录')}</span></Button>;
  const go = (to: string) => { setOpen(false); navigate(to); };
  const item = 'flex w-full cursor-pointer items-center gap-2.5 rounded-lg px-3 py-2 text-left hover:bg-soft';
  return (
    <div ref={box} className="relative shrink-0">
      <button type="button" onClick={() => setOpen(!open)} aria-label={t('Account', 'アカウント', '账号')} title={me.name} aria-haspopup="menu" aria-expanded={open}
        className="flex h-10 w-10 items-center justify-center rounded-full transition hover:brightness-110"><Avatar id={me.id} name={me.name} avatar={me.avatar} size={40} /></button>
      {open && (
        <div role="menu" className="absolute right-0 top-full z-40 mt-1 w-60 rounded-xl border border-line bg-panel p-1 shadow-[0_16px_48px_rgba(0,0,0,.45)]">
          <div className="border-b border-line px-3 py-2"><div className="truncate font-medium">{me.name}</div><div className="truncate text-[13px] text-dim">{me.email}</div></div>
          <button type="button" role="menuitem" className={cx(item, 'mt-1')} onClick={() => go('/profile')}><UserRound size={17} />{t('Profile', 'プロフィール', '个人资料')}</button>
          <button type="button" role="menuitem" className={item} onClick={() => go('/favorites')}><Heart size={17} />{t('Saved games', '保存したゲーム', '我的收藏')}</button>
          <button type="button" role="menuitem" className={item} onClick={() => go('/history')}><History size={17} />{t('Play history', 'プレイ履歴', '游玩历史')}</button>
          <button type="button" role="menuitem" className={item} onClick={() => go('/friends')}><Users size={17} />{t('Friends', 'フレンド', '好友')}</button>
          <button type="button" role="menuitem" className={item} onClick={() => go('/studio')}><Sparkles size={17} />{t('Studio', 'スタジオ', '创作台')}</button>
          {me.role === 'admin' && <button type="button" role="menuitem" className={item} onClick={() => go('/admin')}><ShieldCheck size={17} />{t('Company console', '管理コンソール', '公司管理台')}</button>}
          <button type="button" role="menuitem" className={item} onClick={() => { setOpen(false); signOut(); }}><LogOut size={17} />{t('Sign out', 'ログアウト', '退出登录')}</button>
        </div>
      )}
    </div>
  );
}
