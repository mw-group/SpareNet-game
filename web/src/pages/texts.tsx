// The two texts a game page shows to players, on the workbench: the manual and the description. The creator
// reads what was written for the game, changes it in any of the three languages, and confirms it. Both have to
// be confirmed before the game can be sent for review.

import { Check, Plus, X } from 'lucide-react';
import { useState } from 'react';
import { api, errorText } from '../api';
import type { ManualFile, ManualText } from '../data';
import { useLang, useT } from '../i18n';
import { Button, Modal, cx, inputClass, toast } from '../ui';

export type TextLang = 'en' | 'ja' | 'zh';
export interface BoardTexts { manual: ManualFile; about: Partial<Record<TextLang, string>>; manualOk: boolean; aboutOk: boolean }
export type TextKind = 'manual' | 'about';

const LANG_NAMES: Record<TextLang, string> = { en: 'English', ja: '日本語', zh: '中文' };
const ORDER: TextLang[] = ['en', 'ja', 'zh'];
/** A manual while it is being written: lists as text, one entry a line. */
interface Draft { goal: string; steps: string; controls: { input: string; does: string }[]; tips: string }
const toDraft = (m?: ManualText): Draft => ({ goal: m?.goal ?? '', steps: (m?.steps ?? []).join('\n'), controls: (m?.controls ?? []).map((c) => ({ ...c })), tips: (m?.tips ?? []).join('\n') });
const lines = (text: string) => text.split('\n').map((x) => x.trim()).filter(Boolean);
const fromDraft = (d: Draft): ManualText => ({ goal: d.goal.trim(), steps: lines(d.steps), controls: d.controls.map((c) => ({ input: c.input.trim(), does: c.does.trim() })).filter((c) => c.input && c.does), tips: lines(d.tips) });

/**
 * The window in which one of the two texts is read and changed. `locked`: the game is in review or listed, so
 * the text can only be read. `onSaved` is called after every save, so that the board reads the game again.
 */
export function TextsModal({ gameId, which, texts, locked, onClose, onSaved }: { gameId: string; which: TextKind; texts: BoardTexts; locked: boolean; onClose: () => void; onSaved: () => void }) {
  const t = useT();
  const site = useLang().lang as TextLang;
  // Opens in the reader's language when the text exists in it.
  const [lang, setLang] = useState<TextLang>(() => (which === 'manual' ? texts.manual[site] : texts.about[site]) ? site : ORDER.find((l) => (which === 'manual' ? texts.manual[l] : texts.about[l])) ?? site);
  const [manual, setManual] = useState<Record<TextLang, Draft>>(() => ({ en: toDraft(texts.manual.en), ja: toDraft(texts.manual.ja), zh: toDraft(texts.manual.zh) }));
  const [about, setAbout] = useState<Record<TextLang, string>>(() => ({ en: texts.about.en ?? '', ja: texts.about.ja ?? '', zh: texts.about.zh ?? '' }));
  const [busy, setBusy] = useState(false);
  const draft = manual[lang];
  const edit = (change: Partial<Draft>) => setManual((m) => ({ ...m, [lang]: { ...m[lang], ...change } }));
  const written = (l: TextLang) => (which === 'manual' ? !!manual[l].goal.trim() && lines(manual[l].steps).length > 0 : !!about[l].trim());
  const confirmed = which === 'manual' ? texts.manualOk : texts.aboutOk;

  const save = async (confirm: boolean) => {
    if (!ORDER.some(written)) { toast(t(which === 'manual' ? 'texts.needManual' : 'texts.needAbout'), true); return; }
    const value = which === 'manual'
      ? Object.fromEntries(ORDER.filter(written).map((l) => [l, fromDraft(manual[l])]))
      : Object.fromEntries(ORDER.filter(written).map((l) => [l, about[l].trim()]));
    setBusy(true);
    try {
      await api(`/studio/games/${gameId}/texts`, { which, value, confirm });
      toast(t(confirm ? 'texts.confirmedNow' : 'texts.saved'));
      onSaved();
      onClose();
    } catch (e) { toast(errorText(e, t), true); } finally { setBusy(false); }
  };

  const area = cx(inputClass, 'mt-1.5 h-auto w-full resize-y py-2');
  const label = 'block text-[13px] font-medium';
  return (
    <Modal title={t(which === 'manual' ? 'texts.manual' : 'texts.about')} onClose={onClose} wide footer={locked ? <Button onClick={onClose}>{t('common.close')}</Button> : (
      <>
        <Button onClick={onClose}>{t('common.cancel')}</Button>
        <Button disabled={busy} data-action="texts-save" onClick={() => void save(false)}>{t('texts.save')}</Button>
        <Button kind="primary" disabled={busy} data-action="texts-confirm" onClick={() => void save(true)}><Check size={16} />{t('texts.confirm')}</Button>
      </>
    )}>
      <div data-texts={which}>
        <p className="text-[13px] text-dim">{t(locked ? 'texts.locked' : which === 'manual' ? 'texts.manualNote' : 'texts.aboutNote')}</p>
        <div className="mt-3 flex flex-wrap items-center gap-1.5" role="tablist">
          {ORDER.map((l) => (
            <button key={l} type="button" role="tab" aria-selected={lang === l} data-texts-lang={l} onClick={() => setLang(l)}
              className={cx('flex items-center gap-1.5 rounded-full border px-3 py-1 text-[13px] transition', lang === l ? 'border-pri bg-pri-s text-ink' : 'border-line text-dim hover:text-ink')}>
              {LANG_NAMES[l]}{written(l) && <Check size={13} className="text-ok" />}
            </button>
          ))}
          <span className="ml-auto text-xs text-mute">{t(confirmed ? 'texts.stateConfirmed' : 'texts.stateOpen')}</span>
        </div>
        <fieldset disabled={locked} className="mt-4 space-y-4">
          {which === 'about' ? (
            <div>
              <label className={label} htmlFor="texts-about">{t('texts.about')}</label>
              <textarea id="texts-about" data-texts-about value={about[lang]} onChange={(e) => setAbout((a) => ({ ...a, [lang]: e.target.value }))} rows={10} maxLength={2000} className={area} />
              <p className="mt-1 text-right text-xs text-mute num">{about[lang].length} / 2000</p>
            </div>
          ) : (
            <>
              <div>
                <label className={label} htmlFor="texts-goal">{t('manual.goal')}</label>
                <textarea id="texts-goal" data-texts-goal value={draft.goal} onChange={(e) => edit({ goal: e.target.value })} rows={2} maxLength={300} className={area} />
              </div>
              <div>
                <label className={label} htmlFor="texts-steps">{t('manual.howToPlay')}</label>
                <textarea id="texts-steps" data-texts-steps value={draft.steps} onChange={(e) => edit({ steps: e.target.value })} rows={5} className={area} />
                <p className="mt-1 text-xs text-mute">{t('texts.oneALine', { n: 8 })}</p>
              </div>
              <div>
                <div className={label}>{t('manual.controls')}</div>
                <div className="mt-1.5 space-y-2">
                  {draft.controls.map((c, i) => (
                    <div key={i} className="flex items-center gap-2">
                      <input aria-label={t('texts.input')} placeholder={t('texts.input')} value={c.input} maxLength={120} onChange={(e) => edit({ controls: draft.controls.map((x, k) => (k === i ? { ...x, input: e.target.value } : x)) })} className={cx(inputClass, 'min-w-0 flex-1')} />
                      <input aria-label={t('texts.does')} placeholder={t('texts.does')} value={c.does} maxLength={200} onChange={(e) => edit({ controls: draft.controls.map((x, k) => (k === i ? { ...x, does: e.target.value } : x)) })} className={cx(inputClass, 'min-w-0 flex-1')} />
                      <button type="button" aria-label={t('texts.removeRow')} title={t('texts.removeRow')} onClick={() => edit({ controls: draft.controls.filter((_, k) => k !== i) })} className="inline-flex h-10 w-10 shrink-0 items-center justify-center rounded-[10px] border border-line text-dim hover:text-ink"><X size={16} /></button>
                    </div>
                  ))}
                  {draft.controls.length < 12 && <Button size="sm" onClick={() => edit({ controls: [...draft.controls, { input: '', does: '' }] })}><Plus size={15} />{t('texts.addRow')}</Button>}
                </div>
              </div>
              <div>
                <label className={label} htmlFor="texts-tips">{t('manual.tips')}</label>
                <textarea id="texts-tips" data-texts-tips value={draft.tips} onChange={(e) => edit({ tips: e.target.value })} rows={3} className={area} />
                <p className="mt-1 text-xs text-mute">{t('texts.oneALine', { n: 6 })}</p>
              </div>
            </>
          )}
        </fieldset>
      </div>
    </Modal>
  );
}
