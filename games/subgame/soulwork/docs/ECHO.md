# 每个地方的回声：方案（08 写，12-27）

**已经做了（12-27）**：用户 11:57 点了“开始，两个都加”。引擎 2024db20（音高，`soundPitch`）、6f5eeb9a（回声），魂系在 `sound/ear.ts` 的 `ECHO`、`ANSWERS`。和下面方案不同的地方：
- 音高有自己的开关，不跟着回声走。
- 多大是用魂系自己的脚步和刀声量了定的：石厅 0.55，井 0.5，铁 0.6，小屋 0.9，雾里 0.55。尾巴比声音本身低：石厅约 8 分贝，井 6，铁 10，小屋 11，雾里 15。触屏上再低 1 到 5。
- 低盘下面的老街、铸坊的低路算石厅，绳井算井，家具堆里、高盘的空屋算小屋；院子、拐角、断口没有。
- 平台暂停时单发声音停住，暂停中再放的走老路。
- 真手机、Safari、人的耳朵都还没有试过。下面是当时的方案，留作参考。

一句话：同一声脚步，在石厅里拖长，在井里闷着转，在墙外干干地没了，在雾里连尾巴也没有。现在每个地方只有底噪不同，动作的声音到哪里都一样干。

## 一、先说一个查出来的毛病（和回声无关，也要动引擎）

`ctx.audio.play(name, { rate })` 的 `rate` 引擎从来没有用上：说明里写了（`engine/api/core.ts` 的 `Audio.play`），`engine/cocos/runtime.ts` 里只用了 `volume`。底层引擎的单发声音没有音高这一项。

所以魂系里这些**写了但没有听见**：同一声连着响时的高低变化、连招一下比一下低、刮锈的第二刀高一点、瓶子每升一级高一点、影子起手的声音拉长到打中那一刻（现在是按原速放，会早结束）。`check-ear.mjs` 只查规则叫了什么，查不出这个。

回声要用的那条新路顺手就能把它修好，所以一起写。只想修这个、不要回声，也可以。

## 二、听起来是什么样

五种，加上“没有”。数字是起点，做出来听了再调。

| 种类 | 用在哪（`ear.ts` 里的 air） | 尾巴 | 亮暗 | 多大 |
|---|---|---|---|---|
| 石厅 `hall` | 大厅、柱子的楼梯、泥床上面的老街、圆顶、低盘的压房 | 2.0 秒 | 中 | 0.28 |
| 井 `well` | 坑、柱子中间的空洞、土井、铸坊围着的井 | 3.0 秒 | 暗，先静 0.06 秒 | 0.34 |
| 铁 `iron` | 吊链的环里（铁地）、铸坊 | 1.4 秒 | 亮 | 0.22 |
| 小屋 `room` | 屋檐下、门廊、高盘的屋里、家具堆里 | 0.4 秒 | 中 | 0.16 |
| 雾里 `fog` | 泥床、大梁 | 0.25 秒 | 很暗 | 0.10 |
| 没有 | 露天、悬崖、坠物原、早秤街上、毡子和草上、纸屋、家里 | | | 0 |

露天不放回声是有意的：从厅里走出来，一下子空了，这就是露天的声音。

**不进回声的**：音乐、菜单和纸条的声音、一直响的底噪和灯火（本来就是那个地方的声音）、影子抱下来以后的寂静。要紧的预备声干的那一份不变，回声只加在后面，所以什么时候该躲不会变得难听出来。

## 三、怎么做

浏览器自带的“卷积”节点（`ConvolverNode`），给它一小段渐弱的尾巴，它就把每一声都拖成那样。尾巴是第一次走到那种地方时算出来的一段渐弱的沙沙声，**它自己从来不响**，只决定别的声音怎么拖，所以不用下载文件，包不变大。以后想换成 CC0 的真实石厅录音，只换这一段，别的不变。

```
单发声音 ─┬─ 干的 ───────────────→ 喇叭
          └─ 送一份 → 线甲（现在的地方）→ 喇叭
                     → 线乙（要去的地方，只在换的几秒里有）
```

**麻烦在哪**：单发声音今天走底层引擎自己的出口，外面插不进回声。所以开了回声的游戏，单发声音改由 `engine/cocos/loops.ts` 放（循环声和 `track` 早就走这里）。底层引擎的源码一个字不改。解开的声音不存第二份，从底层引擎手里借：在 `AudioClip` 里面找那个 `AudioBuffer`，按类型认，打包以后名字前面会多几个字母，也找得到（在打好的一款游戏里试过，每个声音都找到了）。底层引擎换大版本时要再试一次。找不到就照今天的老路放，没有回声，也不会没有声音。

### 游戏里的写法

```ts
ctx.audio.echo({ seconds: 2, bright: 3500, level: 0.28, wait: 0 }, 1.5);  // 1.5 秒里淡过去
ctx.audio.echo(null, 1.5);                                                // 淡到没有
ctx.audio.play('ui-slip', { echo: 0 });                                   // 这一声不要；0 到 1，不写是 1
```

**默认关**：不调用 `echo` 的游戏一个节点也不会多，走的还是老路。

### 引擎加的行（约 75 行，两个文件，外加说明）

`engine/api/core.ts`，约 12 行：

```ts
export interface Echo { seconds: number; bright: number; level: number; wait?: number }
// Audio 里：
play(sound: string, opts?: { volume?: number; rate?: number; echo?: number }): void;
echo(place: Echo | null, fade?: number): void;
```

`engine/cocos/runtime.ts`，约 14 行：

```ts
/** The decoded sound inside a clip, two players deep. By its kind, and by how a name ends: the build puts letters before the names. */
const heardIn = (o: unknown, deep = 3): AudioBuffer | null => {
  if (o instanceof AudioBuffer) return o; if (!deep || !o || typeof o !== 'object') return null;
  for (const v of Object.values(o)) { if (v instanceof AudioBuffer) return v; }
  for (const [k, v] of Object.entries(o)) if (k.endsWith('_player')) return heardIn(v, deep - 1); return null;
};
play: (name, opts) => rt.clip('sounds', name, (c) => {
  const b = rt.loops.echoes ? heardIn(c) : null, v = opts?.volume ?? 1;
  if (!b || !rt.loops.once(b, v, opts?.rate ?? 1, opts?.echo ?? 1)) rt.audio.playOneShot(c, v * rt.bindings.sound);
  rt.live.sound(c, v);
}),
echo: (place, fade) => { rt.loops.levels(rt.bindings.sound, rt.bindings.music); rt.loops.echo(place, fade ?? 1.5); },
```

`engine/cocos/loops.ts`，约 50 行：

```ts
/** One place: what is sent into it comes out drawn out. */
interface Line { send: GainNode; wait: DelayNode; conv: ConvolverNode; out: GainNode; seconds: number }
echoes = false; private line: Line | null = null; private shots: AudioBufferSourceNode[] = []; private tails = new Map<string, AudioBuffer>();

/** A sound once, with the echo of the place. False: it could not be played here. */
once(b: AudioBuffer, volume: number, rate: number, echo: number): boolean {
  const ac = this.context(); if (!ac || !this.out || ac.state !== 'running') return false;
  const src = ac.createBufferSource(), g = ac.createGain(); src.buffer = b; src.playbackRate.value = clamp(rate, 0.25, 4); g.gain.value = clamp(volume, 0, 1);
  src.connect(g); g.connect(this.out); let s: GainNode | null = null;
  if (this.line && echo > 0) { s = ac.createGain(); s.gain.value = echo; g.connect(s); s.connect(this.line.send); }
  // As many at once as the base engine allows; the oldest gives way.
  if (this.shots.length >= 24) this.shots.shift()!.stop(); this.shots.push(src);
  src.onended = () => { src.disconnect(); g.disconnect(); s?.disconnect(); const i = this.shots.indexOf(src); if (i >= 0) this.shots.splice(i, 1); };
  src.start(); return true;
}
/** The place changes: new sounds go into the new one, what still rings in the old one rings out by itself. */
echo(p: Echo | null, fade: number) {
  const ac = this.context(); if (!ac || !this.out) return; this.echoes = true; const now = ac.currentTime, was = this.line; this.line = null;
  if (was) { was.send.gain.setTargetAtTime(0, now, fade / 3); setTimeout(() => { was.send.disconnect(); was.wait.disconnect(); was.conv.disconnect(); was.out.disconnect(); was.conv.buffer = null; }, (fade + was.seconds + 0.2) * 1000); }
  if (!p) return;
  const send = ac.createGain(), wait = ac.createDelay(0.2), conv = ac.createConvolver(), out = ac.createGain();
  conv.buffer = this.tail(ac, p); wait.delayTime.value = p.wait ?? 0; send.gain.value = 0; send.gain.setTargetAtTime(1, now, fade / 3); out.gain.value = p.level;
  send.connect(wait); wait.connect(conv); conv.connect(out); out.connect(this.out); this.line = { send, wait, conv, out, seconds: p.seconds };
}
/** The dying away itself: a hiss that sinks and grows dull. It is never heard, it only shapes what is. */
private tail(ac: AudioContext, p: Echo): AudioBuffer {
  const small = matchMedia('(pointer: coarse)').matches, sec = small ? Math.min(1, p.seconds) : p.seconds, key = `${sec} ${p.bright}`, had = this.tails.get(key); if (had) return had;
  const n = Math.round(sec * ac.sampleRate), b = ac.createBuffer(small ? 1 : 2, n, ac.sampleRate);
  for (let c = 0; c < b.numberOfChannels; c++) { const d = b.getChannelData(c); let y = 0; for (let i = 0; i < n; i++) { const k = i / n; y += (Math.random() * 2 - 1 - y) * (1 - Math.exp(-6.283 * p.bright * (1 - 0.7 * k) / ac.sampleRate)); d[i] = y * Math.exp(-6.9 * k); } }
  this.tails.set(key, b); return b;
}
```

魂系这边约 15 行，只在 `sound/ear.ts`：一张 air 到种类的表，`changes(air)` 里叫一次 `ctx.audio.echo`；`sounds.ts` 的 `hear` 让 `ui-` 开头的不进回声；`stop()` 时关掉。

试过的：在副本里严格编译通过；在云端浏览器里，一款打好的游戏的页面上，放一声短响，不开回声 0.2 秒后完全没有声音，石厅里还在响，0.6 秒多落到听不见，井里更久；关掉以后又是干的；半速放时长加倍；一次放四十声，留二十四声，放完全部拆掉。
**没有试过的**：没有接进魂系，没有人听过，没有真手机，没有 Safari。多大（`level`）只是起点，照量出来的看，石厅大概要再大一些。

## 四、花多少

在云端的无界面浏览器里量的：32000 采样率，每秒四声，放 60 秒，五次取中间。手机没有量过。

| | 60 秒声音要算多久 | 比不开多占一个核 |
|---|---|---|
| 不开 | 0.83 秒 | |
| 小屋 0.4 秒 | 1.35 秒 | 0.9% |
| 石厅 2 秒 | 1.99 秒 | 1.9% |
| 井 3 秒 | 2.49 秒 | 2.8% |
| 手机用的：1 秒，一个声道 | 1.23 秒 | 0.7% |
| 只用两条延时线（备用） | 0.95 秒 | 0.2% |

- 这份活在浏览器自己的声音线程里，不占画画面的时间。换地方的几秒里两条线都在，两份相加，最多大约 5%，只有几秒。
- **内存**：石厅的尾巴 0.5 兆，井 0.75 兆，五种全算出来约 1.8 兆；浏览器里面还要再留几份，估计合起来 5 到 8 兆（估的，没有量）。声音文件不多存。
- **算尾巴**：最长的一段 9 毫秒，走到那种地方才算，算一次。
- 包的大小：几乎不变。

## 五、手机上怎么降

1. 用手指玩的设备自动用短的：最长 1 秒，一个声道。听起来还是厅和井的分别，尾巴短。
2. 没有卷积、出口没醒、借不到声音：照老路放，没有回声，声音不少。
3. 真手机上如果还是有杂音：把 `tail` 换成两条延时线，约 10 行，只要 0.2%，声音粗一点。先不做，等真机试了再说。
4. 不自动测快慢：浏览器没有可靠的办法告诉游戏声音线程忙不忙。

## 六、换地方时

- 不剪断：新的声音 1.5 秒里慢慢改送新的那条线，旧的线上还在响的自己响完，响完就拆掉。
- 换得比 air 快不了：`ear.ts` 本来就要站进去两秒才换，在门口来回走不会来回跳。
- 传送、死了醒来：0.3 秒换过去。
- 引擎暂停时声音和尾巴一起停住，回来接着响。

## 七、会碰到什么

- 开了回声的游戏，单发声音换了出口：今天暂停菜单里的单发声音照样响，换了以后平台暂停时会停住。魂系自己的菜单不走平台暂停，不受影响。
- 围观的人听不到回声，听到的和今天一样。
- 音高一旦真的起作用，刀声、影子的起手会和今天听惯的不一样。规则是按有音高写的，应该更对；音量要重新听一遍。

## 八、做的次序（用户点头以后）

1. 引擎加上面的行，单独一个提交，默认关（约半小时）。
2. 魂系接上 `hall` 和 `well`，打一个试玩包，第一片走一遍，听石厅、坑、露天三处。
3. 用户听了说行，再接其余三种。
4. 真手机上试一次，看要不要换第五节第 3 条。

## 九、要用户定的

1. 要不要加回声。
2. 音高的毛病要不要一起修（建议一起，同一段代码）。
