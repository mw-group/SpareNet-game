// A game's manual: what the goal is, how a round goes, what each input does, and a few tips.
// A game made on the workbench keeps its manual with the site, where its creator can change it; a game from
// before keeps it as a file of its build (manual.json, see tools/manual.mjs).

import { BookOpen } from 'lucide-react';
import { useEffect, useState } from 'react';
import { useLang, useT } from '../i18n';
import { inLang, type ManualFile, type ManualText } from '../data';
import { Button, Modal, playUrl } from '../ui';

/** Reads the manual of a game: `own` when the site keeps it, otherwise the file of its build. undefined while loading, null when the game has none. */
export function useManual(id: string, own?: ManualFile | null): ManualText | null | undefined {
  const { lang } = useLang();
  const [file, setFile] = useState<ManualFile | null | undefined>(own ?? undefined);
  useEffect(() => {
    if (own) { setFile(own); return; }
    let alive = true;
    setFile(undefined);
    fetch(playUrl(id, 'manual.json'))
      .then((r) => (r.ok ? r.json() : null))
      .then((j) => { if (alive) setFile(j && typeof j === 'object' && j.en?.goal ? j : null); })
      .catch(() => { if (alive) setFile(null); });
    return () => { alive = false; };
  }, [id, own]);
  if (!file) return file;
  return inLang(file, lang) ?? null;
}

/** A manual as players read it. */
export function ManualBody({ manual }: { manual: ManualText }) {
  const t = useT();
  const head = 'mb-2 text-[13px] font-semibold uppercase tracking-wide text-mute';
  return (
    <div className="space-y-5" data-manual>
      <section>
        <h3 className={head}>{t('manual.goal')}</h3>
        <p className="text-ink">{manual.goal}</p>
      </section>
      <section>
        <h3 className={head}>{t('manual.howToPlay')}</h3>
        <ol className="space-y-2">
          {manual.steps.map((s, i) => (
            <li key={i} className="flex gap-3">
              <span className="num mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-pri/15 text-[13px] font-semibold text-pri">{i + 1}</span>
              <span className="min-w-0 text-dim">{s}</span>
            </li>
          ))}
        </ol>
      </section>
      {!!manual.controls?.length && (
        <section>
          <h3 className={head}>{t('manual.controls')}</h3>
          <div className="overflow-hidden rounded-2xl border border-line">
            {manual.controls.map((c, i) => (
              <div key={i} className="flex flex-col gap-0.5 border-b border-line px-3 py-2 last:border-b-0 sm:flex-row sm:items-baseline sm:gap-4">
                <span className="shrink-0 font-medium text-ink sm:w-52">{c.input}</span>
                <span className="min-w-0 text-dim">{c.does}</span>
              </div>
            ))}
          </div>
        </section>
      )}
      {!!manual.tips?.length && (
        <section>
          <h3 className={head}>{t('manual.tips')}</h3>
          <ul className="space-y-1.5">
            {manual.tips.map((s, i) => <li key={i} className="flex gap-2 text-dim"><span className="mt-[9px] h-1.5 w-1.5 shrink-0 rounded-full bg-pri" /><span className="min-w-0">{s}</span></li>)}
          </ul>
        </section>
      )}
    </div>
  );
}

/** The manual in a dialog, opened from the bar of the game. */
export function ManualDialog({ id, own, onClose }: { id: string; own?: ManualFile | null; onClose: () => void }) {
  const t = useT();
  const manual = useManual(id, own);
  return (
    <Modal title={t('common.manual')} onClose={onClose} wide footer={<Button kind="primary" onClick={onClose}>{t('manual.backToTheGame')}</Button>}>
      {manual === undefined ? <div className="py-8 text-center text-dim">{t('common.loading')}</div>
        : manual ? <ManualBody manual={manual} />
        : <div className="py-8 text-center text-dim">{t('manual.thisGameHasNo')}</div>}
    </Modal>
  );
}
