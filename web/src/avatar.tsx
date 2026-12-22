// A player's picture: the one they uploaded, else a drawn face that is always the same for the same player,
// else (while the face library is not there) the first letter of the name.

import { useEffect, useState } from 'react';
import Face, { genConfig } from 'virtual:faces';
import { cx } from './ui';

// The drawn faces come from react-nice-avatar, the library the other sites of the company use for this.
// "virtual:faces" gives it when it is installed and nothing when it is not (see vite.config.ts).

/** The address of a player's own picture. `version` is the time it was last changed. */
export const avatarUrl = (id: string, version: string) => `/api/users/${encodeURIComponent(id)}/avatar?v=${encodeURIComponent(version)}`;

export function Avatar({ id, name, avatar, size = 36, className }: { id?: string; name: string; avatar?: string | null; size?: number; className?: string }) {
  const [broken, setBroken] = useState(false);
  useEffect(() => { setBroken(false); }, [id, avatar]);
  const box = { width: size, height: size };
  if (id && avatar && !broken) {
    return <img src={avatarUrl(id, avatar)} alt="" width={size} height={size} draggable={false} onError={() => setBroken(true)} data-avatar="picture"
      className={cx('shrink-0 rounded-full bg-soft object-cover', className)} style={box} />;
  }
  if (Face && genConfig && id) {
    return <span className={cx('inline-block shrink-0 overflow-hidden rounded-full', className)} style={box} data-avatar="face"><Face style={box} {...genConfig(id)} /></span>;
  }
  return <span className={cx('inline-flex shrink-0 items-center justify-center rounded-full bg-pri-s font-semibold uppercase text-pri', className)} style={{ ...box, fontSize: Math.round(size * 0.42) }} data-avatar="letter">{[...name][0] ?? '?'}</span>;
}
