// The site's name in one place. A build can set another one: VITE_SITE_NAME="..." npm run build.

export const SITE_NAME = ((import.meta.env.VITE_SITE_NAME as string | undefined) ?? '').trim() || 'SpareNets Game';

/** The name split for the logo: the last word is shown in the accent colour. */
export const SITE_NAME_PARTS: [string, string] = (() => {
  const at = SITE_NAME.lastIndexOf(' ');
  return at < 0 ? ['', SITE_NAME] : [SITE_NAME.slice(0, at), SITE_NAME.slice(at + 1)];
})();
