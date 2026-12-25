// The terms of use and the privacy policy as pages anyone can read, and the links to them.
// The texts are long, so they stay out of the language files and are fetched when one of the pages is opened.

import { useEffect, useState, type ReactNode } from 'react';
import { ExternalLink } from 'lucide-react';
import { SITE_NAME } from '../brand';
import { useLang, useT, type Lang } from '../i18n';
import { Link } from '../router';
import { Empty, cx } from '../ui';

export type LegalDoc = 'terms' | 'privacy';
type Texts = Record<Lang, string>;

const sources: Record<LegalDoc, () => Promise<Texts>> = {
  terms: () => import('../legal/terms'),
  privacy: () => import('../legal/privacy'),
};

/** Turns the plain text into headings and paragraphs: "# " is the title, "## " a heading, a blank line ends a paragraph. */
function blocks(text: string): ReactNode[] {
  return text.split(/\n\s*\n/).map((part, i) => {
    const line = part.trim();
    if (line.startsWith('# ')) return <h1 key={i} className="text-2xl font-semibold">{line.slice(2)}</h1>;
    if (line.startsWith('## ')) return <h2 key={i} className="mt-9 text-[17px] font-semibold text-ink">{line.slice(3)}</h2>;
    return <p key={i} className="mt-3 leading-[1.9] text-dim">{line}</p>;
  });
}

export function LegalPage({ doc }: { doc: LegalDoc }) {
  const t = useT();
  const { lang } = useLang();
  const [texts, setTexts] = useState<Texts | null>(null);
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    let alive = true;
    setTexts(null);
    setFailed(false);
    sources[doc]().then((m) => { if (alive) setTexts(m); }, () => { if (alive) setFailed(true); });
    return () => { alive = false; };
  }, [doc]);
  if (failed) return <Empty>{t('api.theServerCannotBe')}</Empty>;
  if (!texts) return <Empty>{t('common.loading')}</Empty>;
  const tab = (to: LegalDoc, label: string) => (
    <Link to={'/' + to} className={cx('rounded-full px-3.5 py-1.5 text-[14px] transition', to === doc ? 'bg-soft font-medium text-ink' : 'text-dim hover:text-ink')}>{label}</Link>
  );
  return (
    <article className="mx-auto max-w-3xl pb-10" data-legal={doc} lang={lang}>
      <nav className="mb-6 flex gap-1" aria-label={t('legal.documents')}>{tab('terms', t('legal.terms'))}{tab('privacy', t('legal.privacy'))}</nav>
      {blocks(texts[lang].replaceAll('{name}', SITE_NAME))}
    </article>
  );
}

/** The two documents as links that open beside the page, for the places where a person is asked to agree. */
export function LegalLinks({ className }: { className?: string }) {
  const t = useT();
  const link = (to: LegalDoc, label: string) => (
    <a href={'/' + to} target="_blank" rel="noopener" className="inline-flex items-center gap-1 font-medium text-pri hover:underline">{label}<ExternalLink size={14} aria-hidden /></a>
  );
  return <div className={cx('flex flex-wrap gap-x-5 gap-y-1 text-[14px]', className)}>{link('terms', t('legal.terms'))}{link('privacy', t('legal.privacy'))}</div>;
}
