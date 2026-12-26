// A player's picture: the one they uploaded, else a drawn face that is always the same for the same player,
// else (while the face library is not there) the first letter of the name.

import { Crown } from 'lucide-react';
import { useEffect, useState, type ReactNode } from 'react';
import Face, { genConfig } from 'virtual:faces';
import { cx } from './ui';

// The drawn faces come from react-nice-avatar, the library the other sites of the company use for this.
// "virtual:faces" gives it when it is installed and nothing when it is not (see vite.config.ts).

/** The address of a player's own picture. `version` is the time it was last changed. */
export const avatarUrl = (id: string, version: string) => `/api/users/${encodeURIComponent(id)}/avatar?v=${encodeURIComponent(version)}`;

/** `plus`: the player is a subscriber, and the picture wears a small crown. */
export function Avatar({ id, name, avatar, size = 36, className, plus }: { id?: string; name: string; avatar?: string | null; size?: number; className?: string; plus?: boolean | null }) {
  const [broken, setBroken] = useState(false);
  useEffect(() => { setBroken(false); }, [id, avatar]);
  const picture: ReactNode = <Picture id={id} name={name} avatar={avatar} size={size} className={className} broken={broken} setBroken={setBroken} />;
  if (!plus) return picture;
  // The crown sits on the upper right of the picture, tilted, and reaches a little over its rim.
  const c = Math.max(12, Math.round(size * 0.44));
  return (
    <span className="relative inline-block shrink-0 align-middle" style={{ width: size, height: size }} data-avatar-plus>
      {picture}
      <Crown size={c} color="#8a5a00" fill="#f8c93a" strokeWidth={1.6} aria-label="Nendory Plus"
        className="pointer-events-none absolute drop-shadow" style={{ top: -Math.round(c * 0.5), right: -Math.round(c * 0.28), transform: 'rotate(22deg)' }} />
    </span>
  );
}

function Picture({ id, name, avatar, size, className, broken, setBroken }: { id?: string; name: string; avatar?: string | null; size: number; className?: string; broken: boolean; setBroken: (b: boolean) => void }) {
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
