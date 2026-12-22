// A game's manual: what the goal is, how a round goes, what each input does, and a few tips.
// It is a file of the built game (manual.json, see tools/manual.mjs), so it travels with the game.

import { BookOpen } from 'lucide-react';
import { useEffect, useState } from 'react';
import { useLang, useT } from '../i18n';
import { Button, Modal, playUrl } from '../ui';

interface ManualText { goal: string; steps: string[]; controls?: { input: string; does: string }[]; tips?: string[] }
type ManualFile = Partial<Record<'en' | 'ja' | 'zh', ManualText>>;

/** Reads the manual of a game. undefined while loading, null when the game has none. */
export function useManual(id: string): ManualText | null | undefined {
  const { lang } = useLang();
  const [file, setFile] = useState<ManualFile | null | undefined>(undefined);
  useEffect(() => {
    let alive = true;
    setFile(undefined);
    fetch(playUrl(id, 'manual.json'))
      .then((r) => (r.ok ? r.json() : null))
      .then((j) => { if (alive) setFile(j && typeof j === 'object' && j.en?.goal ? j : null); })
      .catch(() => { if (alive) setFile(null); });
    return () => { alive = false; };
  }, [id]);
  if (!file) return file;
  return file[lang] ?? file.en ?? null;
}

function Body({ manual }: { manual: ManualText }) {
  const t = useT();
  const head = 'mb-2 text-[13px] font-semibold uppercase tracking-wide text-mute';
  return (
    <div className="space-y-5" data-manual>
      <section>
        <h3 className={head}>{t('Goal', '目的', '目标')}</h3>
        <p className="text-ink">{manual.goal}</p>
      </section>
      <section>
        <h3 className={head}>{t('How to play', '遊び方', '玩法')}</h3>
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
          <h3 className={head}>{t('Controls', '操作', '操作')}</h3>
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
          <h3 className={head}>{t('Tips', 'コツ', '小窍门')}</h3>
          <ul className="space-y-1.5">
            {manual.tips.map((s, i) => <li key={i} className="flex gap-2 text-dim"><span className="mt-[9px] h-1.5 w-1.5 shrink-0 rounded-full bg-pri" /><span className="min-w-0">{s}</span></li>)}
          </ul>
        </section>
      )}
    </div>
  );
}

/** The manual as a part of the game's page. Shows nothing for a game without one. */
export function ManualCard({ id }: { id: string }) {
  const t = useT();
  const manual = useManual(id);
  if (!manual) return null;
  return (
    <section className="mt-6 rounded-3xl border border-line bg-card p-4 sm:p-5">
      <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold"><BookOpen size={19} className="text-pri" />{t('Manual', '説明書', '游戏说明书')}</h2>
      <Body manual={manual} />
    </section>
  );
}

/** The manual in a dialog, opened from the bar of the game. */
export function ManualDialog({ id, onClose }: { id: string; onClose: () => void }) {
  const t = useT();
  const manual = useManual(id);
  return (
    <Modal title={t('Manual', '説明書', '游戏说明书')} onClose={onClose} wide footer={<Button kind="primary" onClick={onClose}>{t('Back to the game', 'ゲームに戻る', '回到游戏')}</Button>}>
      {manual === undefined ? <div className="py-8 text-center text-dim">{t('Loading…', '読み込み中…', '加载中…')}</div>
        : manual ? <Body manual={manual} />
        : <div className="py-8 text-center text-dim">{t('This game has no manual yet.', 'このゲームにはまだ説明書がありません。', '这个游戏还没有说明书。')}</div>}
    </Modal>
  );
}
