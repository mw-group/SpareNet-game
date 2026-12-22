// Company admin, running the service: models and prices, usage of the last 30 days, the staff log.

import { RotateCcw, Save } from 'lucide-react';
import { useEffect, useState } from 'react';
import { api, errorText, useApi } from '../api';
import { usd } from '../data';
import { useT, type T } from '../i18n';
import { Button, Card, Empty, Field, PageHead, Pager, Pill, Stat, Table, inputClass, toast, usePaged } from '../ui';

interface Setting { key: string; kind: 'text' | 'number'; value: string; standard: string; min: number | null; max: number | null }

/** Name and explanation of every setting the server knows. A key missing here still shows, under its own name. */
function settingText(key: string, t: T): { group: 'models' | 'prices'; label: string; hint: string } {
  switch (key) {
    case 'model_plan': return { group: 'models', label: t('Game design', '企画', '策划'), hint: t('Turns the creator\'s sentence into a design.', 'クリエイターの一文を企画にします。', '把创作者的一句话变成策划。') };
    case 'model_code': return { group: 'models', label: t('Program and fixes', 'プログラムと修正', '程序与修复'), hint: t('Writes the game, changes it, and repairs build errors.', 'ゲームを書き、変更し、ビルドエラーを直します。', '写游戏、改游戏、修复编译错误。') };
    case 'model_review': return { group: 'models', label: t('Review before listing', '公開前の審査', '上架前审核'), hint: t('Reads every game before a person decides.', '担当者が判断する前にすべてのゲームを確認します。', '在人做决定之前先看一遍每个游戏。') };
    case 'model_image': return { group: 'models', label: t('Pictures', '画像', '图片'), hint: t('Draws sprites and backgrounds.', 'スプライトや背景を描きます。', '画角色和背景。') };
    case 'model_sound': return { group: 'models', label: t('Sound', '音', '声音'), hint: t('Leave empty while sounds are made in code.', 'プログラムで音を作る間は空のままにします。', '声音由程序合成期间留空。') };
    case 'markup_percent': return { group: 'prices', label: t('Markup on cost (%)', '原価への上乗せ（%）', '成本加价（%）'), hint: t('Added to what a model or a build costs us before it is taken from a creator\'s credit. 0 = at cost.', 'モデルやビルドの原価に上乗せしてクリエイターのクレジットから引きます。0 は原価のまま。', '在模型或编译的成本上加价后再从创作者额度里扣。0 表示按成本。') };
    case 'build_micro_per_second': return { group: 'prices', label: t('Build cost per second (millionths of $)', 'ビルド 1 秒の原価（100 万分の 1 ドル）', '编译每秒成本（百万分之一美元）'), hint: t('What one second of the build container costs us.', 'ビルド用コンテナ 1 秒あたりの原価です。', '编译容器每秒花我们多少钱。') };
    case 'run_limit_usd': return { group: 'prices', label: t('Stop one generation at ($)', '1 回の生成の上限（$）', '单次生成上限（美元）'), hint: t('A single generation stops when it has cost this much.', '1 回の生成がこの金額に達すると止まります。', '一次生成花到这个数就停。') };
    case 'invite_credit_usd': return { group: 'prices', label: t('Credit for a new invitation ($)', '新しい招待のクレジット（$）', '新邀请赠送额度（美元）'), hint: t('Applies to invitations made from now on.', 'これから作る招待に適用されます。', '只对之后生成的邀请码生效。') };
    default: return { group: 'prices', label: key, hint: '' };
  }
}

export function SettingsPage() {
  const t = useT();
  const data = useApi<{ settings: Setting[] }>('/admin/settings');
  const [draft, setDraft] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState(false);
  const list = data.data?.settings ?? [];
  useEffect(() => { if (data.data) setDraft(Object.fromEntries(data.data.settings.map((s) => [s.key, s.value]))); }, [data.data]);
  const changed = list.filter((s) => (draft[s.key] ?? s.value) !== s.value);
  const save = async () => {
    setBusy(true);
    try {
      await api('/admin/settings', { values: Object.fromEntries(changed.map((s) => [s.key, draft[s.key]])) });
      toast(t('Saved', '保存しました', '已保存'));
      data.reload();
    } catch (e) { toast(errorText(e, t), true); }
    setBusy(false);
  };
  const group = (name: 'models' | 'prices') => list.filter((s) => settingText(s.key, t).group === name).map((s) => {
    const text = settingText(s.key, t);
    const value = draft[s.key] ?? s.value;
    return (
      <Field key={s.key} label={text.label} hint={text.hint + (value !== s.standard ? ' ' + t(`Standard: ${s.standard || 'empty'}.`, `標準: ${s.standard || '空'}。`, `默认值：${s.standard || '空'}。`) : '')}>
        <div className="flex gap-2">
          <input className={inputClass} value={value} inputMode={s.kind === 'number' ? 'decimal' : 'text'} spellCheck={false} autoComplete="off" aria-label={text.label}
            onChange={(e) => setDraft((d) => ({ ...d, [s.key]: e.target.value }))} />
          {value !== s.standard && <Button kind="ghost" onClick={() => setDraft((d) => ({ ...d, [s.key]: s.standard }))}><RotateCcw size={15} />{t('Standard', '標準', '默认')}</Button>}
        </div>
      </Field>
    );
  });
  return (
    <>
      <PageHead title={t('Models and prices', 'モデルと価格', '模型与价格')} sub={t('Which model does each step, and what creators are charged. Keys are never shown or stored here.', '各工程で使うモデルと、クリエイターへの請求額です。キーはここには表示も保存もされません。', '每一步用哪个模型，以及向创作者收多少。这里不显示也不保存任何密钥。')}>
        <Button kind="primary" disabled={busy || !changed.length} onClick={save}><Save size={17} />{changed.length ? t(`Save ${changed.length} change(s)`, `${changed.length} 件の変更を保存`, `保存 ${changed.length} 项修改`) : t('Nothing to save', '変更なし', '没有修改')}</Button>
      </PageHead>
      {list.length ? (
        <div className="grid gap-5 lg:grid-cols-2">
          <Card className="p-5"><h2 className="mb-4 text-lg font-semibold">{t('Models', 'モデル', '模型')}</h2>{group('models')}</Card>
          <Card className="p-5"><h2 className="mb-4 text-lg font-semibold">{t('Prices and limits', '価格と上限', '价格与上限')}</h2>{group('prices')}</Card>
        </div>
      ) : <Empty>{data.error ? errorText(data.error, t) : t('Loading…', '読み込み中…', '加载中…')}</Empty>}
      <p className="mt-4 text-[13px] text-mute">{t('The generation service is not connected yet, so these values are stored but nothing reads the models or the markup so far.', '生成サービスはまだ接続されていないため、値は保存されますが、モデルと上乗せはまだ使われていません。', '生成服务还没有接上，这些值会保存下来，但模型和加价目前还没有程序在读。')}</p>
    </>
  );
}

interface Usage {
  since: string;
  spent: { reason: string; n: number; micro: number }[];
  granted: { reason: string; n: number; micro: number }[];
  jobs: { kind: string; status: string; n: number }[];
  top: { name: string; email: string; micro: number }[];
}

function reasonName(reason: string, t: T): string {
  switch (reason) {
    case 'invite': return t('Invitation gift', '招待の特典', '邀请赠送');
    case 'topup': return t('Top-up', 'チャージ', '充值');
    case 'generate': return t('Generating games', 'ゲームの生成', '生成游戏');
    case 'edit': return t('Changing games', 'ゲームの変更', '修改游戏');
    case 'build': return t('Builds', 'ビルド', '编译');
    case 'export': return t('Project export', 'プロジェクトの書き出し', '导出工程');
    case 'refund': return t('Refund', '返金', '退款');
    case 'adjust': return t('Adjustment', '調整', '调整');
    default: return reason;
  }
}
function jobName(kind: string, t: T): string {
  return kind === 'generate' ? t('Generate', '生成', '生成') : kind === 'edit' ? t('Change', '変更', '修改') : kind === 'build' ? t('Build', 'ビルド', '编译') : kind === 'export' ? t('Export', '書き出し', '导出') : kind;
}
function jobStatus(status: string, t: T): { text: string; tone: 'neutral' | 'pri' | 'ok' | 'err' } {
  return status === 'queued' ? { text: t('Waiting', '待機中', '排队中'), tone: 'neutral' } : status === 'running' ? { text: t('Running', '実行中', '进行中'), tone: 'pri' }
    : status === 'done' ? { text: t('Done', '完了', '完成'), tone: 'ok' } : { text: t('Failed', '失敗', '失败'), tone: 'err' };
}

export function UsagePage() {
  const t = useT();
  const data = useApi<Usage>('/admin/usage');
  const u = data.data;
  if (!u) return <><PageHead title={t('Usage', '利用状況', '用量')} /><Empty>{data.error ? errorText(data.error, t) : t('Loading…', '読み込み中…', '加载中…')}</Empty></>;
  const sum = (rows: { micro: number }[]) => rows.reduce((a, r) => a + Number(r.micro), 0);
  const jobs = u.jobs.reduce((a, j) => a + Number(j.n), 0);
  const failed = u.jobs.filter((j) => j.status === 'failed').reduce((a, j) => a + Number(j.n), 0);
  return (
    <>
      <PageHead title={t('Usage', '利用状況', '用量')} sub={t('The last 30 days. Spending is credit taken from creators for work the service did.', '直近 30 日間。利用額は、サービスが行った作業に対してクリエイターのクレジットから引かれた額です。', '最近 30 天。消耗指服务干活后从创作者额度里扣掉的金额。')} />
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        <Stat label={t('Credit spent', '利用額', '额度消耗')} value={usd(sum(u.spent))} />
        <Stat label={t('Credit given or bought', '付与・購入', '赠送与充值')} value={usd(sum(u.granted))} />
        <Stat label={t('Jobs', 'ジョブ', '任务')} value={String(jobs)} />
        <Stat label={t('Failed jobs', '失敗したジョブ', '失败任务')} value={String(failed)} hint={jobs ? `${Math.round((failed / jobs) * 100)}%` : undefined} />
      </div>
      <div className="mt-5 grid gap-5 lg:grid-cols-2">
        <div>
          <h2 className="mb-3 text-lg font-semibold">{t('Where credit went', 'クレジットの使い道', '额度花在哪')}</h2>
          <Card>
            {u.spent.length ? (
              <Table head={<tr><th>{t('For', '用途', '用途')}</th><th className="text-right">{t('Times', '回数', '次数')}</th><th className="text-right">{t('Amount', '金額', '金额')}</th></tr>}>
                {u.spent.map((r) => <tr key={r.reason}><td>{reasonName(r.reason, t)}</td><td className="num text-right">{r.n}</td><td className="num text-right">{usd(r.micro)}</td></tr>)}
              </Table>
            ) : <div className="p-4"><Empty>{t('No credit has been spent yet.', 'まだ利用はありません。', '还没有任何消耗。')}</Empty></div>}
          </Card>
        </div>
        <div>
          <h2 className="mb-3 text-lg font-semibold">{t('Jobs', 'ジョブ', '任务')}</h2>
          <Card>
            {u.jobs.length ? (
              <Table head={<tr><th>{t('Kind', '種類', '类型')}</th><th>{t('State', '状態', '状态')}</th><th className="text-right">{t('Count', '件数', '数量')}</th></tr>}>
                {u.jobs.map((j) => { const s = jobStatus(j.status, t); return <tr key={j.kind + j.status}><td>{jobName(j.kind, t)}</td><td><Pill tone={s.tone}>{s.text}</Pill></td><td className="num text-right">{j.n}</td></tr>; })}
              </Table>
            ) : <div className="p-4"><Empty>{t('No jobs yet.', 'まだジョブはありません。', '还没有任务。')}</Empty></div>}
          </Card>
        </div>
      </div>
      <h2 className="mb-3 mt-8 text-lg font-semibold">{t('Creators who spent the most', '利用額の多いクリエイター', '消耗最多的创作者')}</h2>
      <Card>
        {u.top.length ? (
          <Table head={<tr><th>{t('Creator', 'クリエイター', '创作者')}</th><th className="text-right">{t('Amount', '金額', '金额')}</th></tr>}>
            {u.top.map((p) => <tr key={p.email}><td><div className="font-medium">{p.name}</div><div className="text-[13px] text-dim">{p.email}</div></td><td className="num text-right">{usd(p.micro)}</td></tr>)}
          </Table>
        ) : <div className="p-4"><Empty>{t('Nobody has spent credit yet.', 'まだ誰も利用していません。', '还没有人消耗额度。')}</Empty></div>}
      </Card>
    </>
  );
}

interface LogLine { id: number; at: string; action: string; target: string | null; detail: string | null; by_name: string | null; by_email: string | null }

function actionName(action: string, t: T): string {
  switch (action) {
    case 'sign_up': return t('New account', '新規アカウント', '新账号');
    case 'invite_made': return t('Invitation made', '招待を作成', '生成邀请码');
    case 'invite_used': return t('Invitation used', '招待を使用', '使用邀请码');
    case 'review_approve': return t('Review: approved', '審査: 承認', '审核：通过');
    case 'review_reject': return t('Review: rejected', '審査: 却下', '审核：退回');
    case 'list': return t('Listed', '公開', '上架');
    case 'unlist': return t('Taken down', '非公開', '下架');
    case 'feature': return t('Recommended', 'おすすめに追加', '加入推荐');
    case 'unfeature': return t('No longer recommended', 'おすすめから外す', '取消推荐');
    case 'feature_order': return t('Featured row reordered', 'おすすめの並び替え', '调整推荐顺序');
    case 'suspend': return t('Creator suspended', 'クリエイターを停止', '停用创作者');
    case 'restore': return t('Creator restored', 'クリエイターを再開', '恢复创作者');
    case 'setting': return t('Setting changed', '設定を変更', '修改设置');
    case 'prompt_flagged': return t('Prompt flagged', 'プロンプトを問題ありに', '提示词标为有问题');
    case 'prompt_ok': return t('Prompt read, fine', 'プロンプトを確認済みに', '提示词标为已看');
    case 'prompt_unmarked': return t('Prompt mark removed', 'プロンプトの印を外す', '取消提示词标记');
    default: return action;
  }
}
/** Date and time in the visitor's own time zone. */
function stamp(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  const two = (n: number) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${two(d.getMonth() + 1)}-${two(d.getDate())} ${two(d.getHours())}:${two(d.getMinutes())}`;
}

export function LogPage() {
  const t = useT();
  const data = useApi<{ log: LogLine[] }>('/admin/log');
  const lines = data.data?.log ?? [];
  const paged = usePaged(lines);
  return (
    <>
      <PageHead title={t('Log', '操作ログ', '操作日志')} sub={t('What staff and the system did, newest first. The last 500 entries.', 'スタッフとシステムが行った操作を新しい順に表示します。直近 500 件。', '员工和系统做过的操作，最新的在前。最近 500 条。')} />
      <Card>
        {lines.length ? (
          <>
            <Table head={<tr><th>{t('When', '日時', '时间')}</th><th>{t('Who', '担当', '谁')}</th><th>{t('What', '操作', '做了什么')}</th><th>{t('On', '対象', '对象')}</th><th>{t('Detail', '詳細', '详情')}</th></tr>}>
              {paged.rows.map((l) => (
                <tr key={l.id}>
                  <td className="num whitespace-nowrap text-dim">{stamp(l.at)}</td>
                  <td>{l.by_name ? <><div className="font-medium">{l.by_name}</div><div className="text-[13px] text-dim">{l.by_email}</div></> : <span className="text-dim">{t('System', 'システム', '系统')}</span>}</td>
                  <td>{actionName(l.action, t)}</td>
                  <td className="num break-all">{l.target ?? ''}</td>
                  <td className="max-w-[280px] break-words text-dim">{l.detail ?? ''}</td>
                </tr>
              ))}
            </Table>
            <Pager {...paged} />
          </>
        ) : <div className="p-4"><Empty>{data.error ? errorText(data.error, t) : data.loading ? t('Loading…', '読み込み中…', '加载中…') : t('Nothing has been recorded yet.', 'まだ記録はありません。', '还没有记录。')}</Empty></div>}
      </Card>
    </>
  );
}
