// Talking to the API. Every call goes to /api/ on the site's own address and carries the session cookie.

import { useCallback, useEffect, useState } from 'react';
import type { T } from './i18n';
import { useSettings } from './store/settings';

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
      // The language of the site goes along, so that names of games come back in it. A file goes as it is; everything else as JSON.
      headers: { 'x-lang': useSettings.getState().lang, ...(body === undefined ? {} : { 'content-type': body instanceof Blob ? 'application/octet-stream' : 'application/json' }) },
      body: body === undefined ? undefined : body instanceof Blob ? body : JSON.stringify(body),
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
  if (!(e instanceof ApiError)) return t('api.somethingWentWrong');
  switch (e.code) {
    case 'offline': return t('api.theServerCannotBe');
    case 'age_missing': return t('api.thisGameHasAn');
    case 'too_young': return t('api.thisGameIsFor');
    case 'birth_set': return t('api.theYearOfBirth');
    case 'bad_birth': return t('api.pleaseChooseTheYear');
    case 'bad_name': return t('api.aNameHas2');
    case 'bad_image': return t('api.thePictureCouldNot');
    case 'sign_in': return t('api.pleaseSignInFirst');
    case 'not_creator': return t('api.creatingGamesIsBy');
    case 'not_admin': return t('api.thisPageIsFor');
    case 'banned': return t('api.thisAccountHasBeen');
    case 'region': return t('api.signUpIsNot');
    case 'bad_invite': return t('api.thisInvitationCodeIs');
    case 'bad_category': return t('api.chooseOneOfTheGenres');
    case 'bad_voucher': return t('api.thisVoucherIsNot');
    case 'voucher_expired': return t('api.thisVoucherHasExpired');
    case 'no_credit': return t('api.yourCreationCreditIs');
    case 'not_built': return t('api.theGameHasTo');
    case 'bad_token': return t('api.theSignInHas');
    case 'bad_comment': return t('api.aCommentHas1');
    case 'slow_down': return t('api.tooManyRequestsPlease');
    case 'no_ring': return t('call.noRing');
    case 'not_friends': return t('call.notFriends');
    case 'call_full': return t('call.full');
    case 'call_busy': return t('call.busy');
    case 'call_closed': return t('call.closed');
    case 'notices_closed': return t('notice.closed');
    case 'bad_notice': return t('notice.bad');
    case 'notice_failed': return t('notice.failed');
    case 'call_failed': return t('call.couldNotConnect');
    case 'bad_call': return t('call.badInvitation');
    case 'plus_already': return t('plus.already');
    case 'pay_closed': return t('plus.notOpen');
    case 'agree_first': return t('legal.agreeFirst');
    case 'terms_changed': return t('legal.changed');
    case 'no_friend_code': return t('api.nobodyHasThisFriend');
    case 'own_code': return t('api.thisIsYourOwn');
    case 'friends_full': return t('api.yourFriendsListIs');
    case 'no_request': return t('api.thisRequestIsNo');
    case 'busy': return t('board.waitForThisRun');
    case 'texts_unconfirmed': return t('texts.neededFirst');
    case 'no_text': return t('texts.needOne');
    case 'texts_locked': return t('texts.locked');
    case 'no_upload_right': return t('own.noRight');
    case 'bad_file': return t('own.cannotRead');
    case 'too_many': return t('own.tooMany');
    case 'asset_in_use': return t('own.inUse');
    case 'not_declared': return t('own.declareFirst');
    case 'bad_amount': return t('api.chooseAnAmount');
    case 'pay_closed': return t('api.payIsClosed');
    case 'pay_failed': return t('api.payFailed');
    case 'bad_percent': return t('admin.markupBad');
    case 'no_right': return t('staff.notForYourLevel');
    case 'admin_ip': return t('staff.onlyFromCompany');
    case 'admin_no_create': return t('staff.noCreating');
    case 'own_ip': return t('staff.listMustHoldYours');
    case 'bad_level': return t('staff.chooseALevel');
    case 'is_creator': return t('staff.creatorCannot');
    case 'is_super': return t('staff.superNotHere');
    case 'no_user': return t('staff.noSuchAccount');
    case 'internal': return t('api.somethingWentWrongOn');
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
  // Answers carry names in the reader's language, so another language asks again.
  const lang = useSettings((s) => s.lang);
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
  }, [path, turn, lang]);
  return { ...state, reload };
}
