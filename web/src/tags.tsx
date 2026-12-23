import { TAG_GROUPS, MAX_TAGS, type Tag, type TagGroup } from '../../server/taxonomy';
import { useT, type Key, type T } from './i18n';
import { cx } from './ui';

// A key per tag and per group: a missing text is a compile error, as everywhere on the site.
const TAG_KEYS: Record<Tag, Key> = {
  solo: 'tags.solo', duo: 'tags.duo', multi: 'tags.multi', online: 'tags.online', coop: 'tags.coop',
  match: 'tags.match', merge: 'tags.merge', 'tower-defense': 'tags.towerDefense', idle: 'tags.idle', clicker: 'tags.clicker', survival: 'tags.survival', roguelike: 'tags.roguelike', physics: 'tags.physics',
  pixel: 'tags.pixel', cartoon: 'tags.cartoon', clay: 'tags.clay', 'hand-drawn': 'tags.handDrawn', realistic: 'tags.realistic', 'low-poly': 'tags.lowPoly',
  '2d': 'tags.d2', '25d': 'tags.d25', '3d': 'tags.d3', side: 'tags.side', 'top-down': 'tags.topDown',
  'under-1': 'tags.under1', 'min-3': 'tags.min3', 'min-5': 'tags.min5', long: 'tags.long',
  touch: 'tags.touch', mouse: 'tags.mouse', keyboard: 'tags.keyboard', gamepad: 'tags.gamepad',
  cute: 'tags.cute', healing: 'tags.healing', funny: 'tags.funny', thrilling: 'tags.thrilling', brainy: 'tags.brainy', relaxing: 'tags.relaxing',
};
const GROUP_KEYS: Record<TagGroup, Key> = {
  players: 'tagGroups.players', play: 'tagGroups.play', look: 'tagGroups.look', view: 'tagGroups.view', length: 'tagGroups.length', input: 'tagGroups.input', mood: 'tagGroups.mood',
};
export const tagName = (tag: Tag, t: T) => t(TAG_KEYS[tag]);

/** The look of one choice in a row of choices; the search page uses it for its other filters too. */
export const chipClass = (on: boolean) => cx('rounded-full border px-3 py-1.5 text-[13px] transition disabled:opacity-40', on ? 'border-pri bg-pri text-pri-ink' : 'border-line bg-card text-dim hover:text-ink');

/** All tags, group by group, to switch on and off. With `max`, no more than that many can be on. `stacked` puts each group's name above its tags, for a narrow column. */
export function TagPicker({ value, onChange, max, disabled, stacked }: { value: Tag[]; onChange: (tags: Tag[]) => void; max?: number; disabled?: boolean; stacked?: boolean }) {
  const t = useT();
  const full = max !== undefined && value.length >= max;
  const toggle = (tag: Tag) => onChange(value.includes(tag) ? value.filter((x) => x !== tag) : [...value, tag]);
  return (
    <div className="space-y-3" data-tag-picker>
      {(Object.keys(TAG_GROUPS) as TagGroup[]).map((group) => (
        <div key={group} className={cx('flex flex-col gap-1.5', !stacked && 'sm:flex-row sm:items-start sm:gap-3')}>
          <span className={cx('shrink-0 text-[13px] text-mute', !stacked && 'sm:w-20 sm:pt-1.5')}>{t(GROUP_KEYS[group])}</span>
          <div className="flex flex-wrap gap-1.5">
            {TAG_GROUPS[group].map((tag) => {
              const on = value.includes(tag);
              return <button key={tag} type="button" data-tag={tag} aria-pressed={on} disabled={disabled || (!on && full)} onClick={() => toggle(tag)} className={chipClass(on)}>{tagName(tag, t)}</button>;
            })}
          </div>
        </div>
      ))}
      {max !== undefined && <p className="num text-[13px] text-mute">{t('tags.count', { n: value.length, max })}</p>}
    </div>
  );
}

export { MAX_TAGS, type Tag };
