// Talking to the API. Every call goes to /api/ on the site's own address and carries the session cookie.

import { useCallback, useEffect, useState } from 'react';
import type { T } from './i18n';

export class ApiError extends Error {
  status: number;
  code: string;
  constructor(status: number, code: string, message: string) { super(message); this.status = status; this.code = code; }
}

/** GET when there is no body, POST when there is one, unless a method is given. */
export async function api<R = unknown>(path: string, body?: unknown, method?: 'GET' | 'POST' | 'DELETE'): Promise<R> {
  let res: Response;
  try {
    res = await fetch('/api' + path, {
      method: method ?? (body === undefined ? 'GET' : 'POST'),
      credentials: 'same-origin',
      headers: body === undefined ? undefined : { 'content-type': 'application/json' },
      body: body === undefined ? undefined : JSON.stringify(body),
    });
  } catch {
    throw new ApiError(0, 'offline', 'The server cannot be reached.');
  }
  let data: unknown = null;
  try { data = await res.json(); } catch { /* an empty or non-JSON answer is handled below */ }
  if (!res.ok) {
    const e = (data ?? {}) as { error?: string; message?: string };
    throw new ApiError(res.status, e.error ?? 'http_' + res.status, e.message ?? 'The request failed.');
  }
  return data as R;
}

/** What to show a person when a call fails, in their language where we have the words. */
export function errorText(e: unknown, t: T): string {
  if (!(e instanceof ApiError)) return t('Something went wrong.', '問題が発生しました。', '出了点问题。');
  switch (e.code) {
    case 'offline': return t('The server cannot be reached. Check your connection and try again.', 'サーバーに接続できません。接続を確認してもう一度お試しください。', '连不上服务器，请检查网络后重试。');
    case 'age_missing': return t('This game has an age rating. Please enter your year of birth first.', 'このゲームには年齢区分があります。先に生まれた年を入力してください。', '这个游戏有年龄分级，请先填写出生年月。');
    case 'too_young': return t('This game is for older players.', 'このゲームは対象年齢に達してから遊べます。', '这个游戏要到规定年龄才能玩。');
    case 'birth_set': return t('The year of birth is already set. Write to us if it is wrong.', '生まれた年はすでに登録されています。誤りがある場合はご連絡ください。', '出生年月已经填写过了，如有错误请联系我们。');
    case 'bad_birth': return t('Please choose the year and month you were born.', '生まれた年と月を選んでください。', '请选择你出生的年份和月份。');
    case 'bad_name': return t('A name has 2 to 24 characters.', '名前は 2〜24 文字です。', '昵称长度为 2 到 24 个字。');
    case 'bad_image': return t('The picture could not be used. Please choose another one.', 'この画像は使えません。別の画像を選んでください。', '这张图片不能用，请换一张。');
    case 'sign_in': return t('Please sign in first.', '先にログインしてください。', '请先登录。');
    case 'not_creator': return t('Creating games is by invitation for now.', 'ゲームの制作は現在招待制です。', '目前创作采用邀请制。');
    case 'not_admin': return t('This page is for the company only.', 'このページは社内専用です。', '这个页面仅限公司内部使用。');
    case 'banned': return t('This account has been suspended.', 'このアカウントは停止されています。', '这个账号已被停用。');
    case 'region': return t('Sign-up is not available in your region yet. You can still play every game.', 'お住まいの地域ではまだ登録できません。ゲームはすべて遊べます。', '你所在的地区暂时不能注册，但所有游戏都可以玩。');
    case 'bad_invite': return t('This invitation code is not valid or was already used.', 'この招待コードは無効か、すでに使われています。', '这个邀请码无效或已经被使用。');
    case 'no_credit': return t('Your creation credit is used up.', '制作クレジットを使い切りました。', '创作额度已经用完。');
    case 'not_built': return t('The game has to be built before it can be reviewed.', '審査の前にゲームのビルドが必要です。', '游戏要先构建出来才能提交审核。');
    case 'bad_token': return t('The sign-in has expired. Please sign in again.', 'ログインの有効期限が切れました。もう一度ログインしてください。', '登录已过期，请重新登录。');
    case 'bad_comment': return t('A comment has 1 to 500 characters.', 'コメントは 1〜500 文字です。', '评论长度为 1 到 500 个字。');
    case 'slow_down': return t('Too many requests. Please wait a moment and try again.', '操作が多すぎます。少し待ってからもう一度お試しください。', '操作太频繁了，请稍等一会儿再试。');
    case 'no_friend_code': return t('Nobody has this friend code. Check it and try again.', 'このフレンドコードは見つかりません。確認してもう一度お試しください。', '没有找到这个好友码，请核对后再试。');
    case 'own_code': return t('This is your own code.', 'これはあなた自身のコードです。', '这是你自己的好友码。');
    case 'friends_full': return t('Your friends list is full.', 'フレンドリストがいっぱいです。', '好友列表已满。');
    case 'no_request': return t('This request is no longer there.', 'この申請はもうありません。', '这条申请已经不存在了。');
    case 'internal': return t('Something went wrong on our side. Please try again.', 'こちら側で問題が発生しました。もう一度お試しください。', '我们这边出了问题，请再试一次。');
    default: return e.message;
  }
}

const CHANGED = 'mw-data-changed';
/** Tell every list on the page to load again, for example after signing in or out. */
export function refreshAll() {
  window.dispatchEvent(new Event(CHANGED));
}

/** Load a path and keep it. Pass null to load nothing. */
export function useApi<R>(path: string | null) {
  const [state, set] = useState<{ data?: R; error?: ApiError; loading: boolean }>({ loading: !!path });
  const [turn, setTurn] = useState(0);
  const reload = useCallback(() => setTurn((n) => n + 1), []);
  useEffect(() => {
    window.addEventListener(CHANGED, reload);
    return () => window.removeEventListener(CHANGED, reload);
  }, [reload]);
  useEffect(() => {
    if (!path) { set({ loading: false }); return; }
    let alive = true;
    // What is already on screen stays there while the new answer is on its way.
    set((s) => ({ ...s, loading: true }));
    api<R>(path).then(
      (data) => { if (alive) set({ data, loading: false }); },
      (error: ApiError) => { if (alive) set({ error, loading: false }); },
    );
    return () => { alive = false; };
  }, [path, turn]);
  return { ...state, reload };
}
