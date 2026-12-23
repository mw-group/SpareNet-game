import { useEffect, useState } from 'react';
import { Bluetooth, Cable, Gamepad2, type LucideIcon } from 'lucide-react';
import { useT, type Key } from '../i18n';
import { Button, Modal, cx } from '../ui';

/** The name of the first gamepad the browser shows to this page, or null. A pad stays hidden until one of its buttons is pressed. */
function usePadName(): string | null {
  const [name, setName] = useState<string | null>(null);
  useEffect(() => {
    const look = () => {
      const pads = typeof navigator.getGamepads === 'function' ? navigator.getGamepads() : [];
      const pad = Array.from(pads).find((p) => p && p.connected);
      // Browsers add ids in brackets after the name; people only need the name.
      setName(pad ? pad.id.replace(/\s*\(.*\)\s*$/, '').trim() || pad.id : null);
    };
    look();
    const timer = window.setInterval(look, 1000);
    window.addEventListener('gamepadconnected', look);
    window.addEventListener('gamepaddisconnected', look);
    return () => { window.clearInterval(timer); window.removeEventListener('gamepadconnected', look); window.removeEventListener('gamepaddisconnected', look); };
  }, []);
  return name;
}

function Part({ icon: Icon, title, lines }: { icon: LucideIcon; title: Key; lines: Key[] }) {
  const t = useT();
  return (
    <section>
      <h3 className="mb-2 flex items-center gap-2 font-semibold"><Icon size={17} className="text-pri" />{t(title)}</h3>
      <ol className="space-y-1.5">
        {lines.map((line, i) => (
          <li key={line} className="flex gap-3 text-[14px] text-dim">
            <span className="num mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-soft text-[12px] text-ink">{i + 1}</span>
            <span>{t(line)}</span>
          </li>
        ))}
      </ol>
    </section>
  );
}

/** How to connect a gamepad, opened from the bar of the game. Maker names are plain text: the site shows no third-party marks. */
export function PadGuideDialog({ onClose }: { onClose: () => void }) {
  const t = useT();
  const pad = usePadName();
  const pairing: [Key, Key][] = [
    ['pad.padPs', 'pad.pairPs'],
    ['pad.padXbox', 'pad.pairXbox'],
    ['pad.padSwitch', 'pad.pairSwitch'],
  ];
  return (
    <Modal title={t('pad.title')} onClose={onClose} wide footer={<Button kind="primary" onClick={onClose}>{t('manual.backToTheGame')}</Button>}>
      <div className="space-y-6" data-pad-guide>
        <div data-pad-state={pad ? 'on' : 'off'} className={cx('flex items-center gap-3 rounded-2xl border px-4 py-3', pad ? 'border-pri/50 bg-pri/10' : 'border-line bg-soft')}>
          <Gamepad2 size={22} className={pad ? 'text-pri' : 'text-mute'} />
          <span className="min-w-0">
            <span className="block font-medium">{pad ? t('pad.connected', { name: pad }) : t('pad.notFound')}</span>
            {!pad && <span className="block text-[13px] text-dim">{t('pad.pressAnyButton')}</span>}
          </span>
        </div>
        <Part icon={Bluetooth} title="pad.byBluetooth" lines={['pad.bluetooth1', 'pad.bluetooth2', 'pad.bluetooth3']} />
        <section>
          <h3 className="mb-2 font-semibold">{t('pad.pairingMode')}</h3>
          <dl className="divide-y divide-line rounded-2xl border border-line">
            {pairing.map(([name, how]) => (
              <div key={name} className="flex flex-col gap-0.5 px-4 py-2.5 sm:flex-row sm:gap-4">
                <dt className="shrink-0 font-medium sm:w-44">{t(name)}</dt>
                <dd className="text-[14px] text-dim">{t(how)}</dd>
              </div>
            ))}
          </dl>
        </section>
        <Part icon={Cable} title="pad.byCable" lines={['pad.cable1', 'pad.cable2']} />
        <Part icon={Gamepad2} title="pad.thenInTheGame" lines={['pad.game1', 'pad.game2', 'pad.game3']} />
        <section>
          <h3 className="mb-2 font-semibold">{t('pad.ifItFails')}</h3>
          <ul className="list-disc space-y-1 pl-5 text-[14px] text-dim">
            <li>{t('pad.fail1')}</li>
            <li>{t('pad.fail2')}</li>
            <li>{t('pad.fail3')}</li>
          </ul>
        </section>
      </div>
    </Modal>
  );
}
