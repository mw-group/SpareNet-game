// 中间引擎接口（第 0 版，待审）
//
// 规则：
// 1. 游戏代码只能 import 这个文件里的东西，不能直接碰底座引擎（Cocos 等）。
// 2. 这里只有类型和入口函数的声明，没有任何底座的类型。换底座时这个文件不变。
// 3. 坐标：设计分辨率下的像素，原点在画面中心，x 向右，y 向上。角度用度，逆时针为正。
// 4. 时间单位是秒。

// ───────── 入口 ─────────

/** 一个游戏就是一份 GameDef。游戏文件写 `export default defineGame({...})`。 */
export interface GameDef {
  /** 设计分辨率和朝向。引擎负责在电脑、平板、手机上缩放和留边。 */
  screen: { width: number; height: number; orientation: 'landscape' | 'portrait' | 'any' };
  /** 游戏用到的素材，按名字引用。引擎负责加载和显示加载进度。 */
  assets: AssetList;
  /** 游戏用到的操作。游戏只认操作名，不认具体按键。 */
  actions: Record<string, ActionDef>;
  /** 场景表。 */
  scenes: Record<string, SceneDef>;
  /** 第一个场景的名字。 */
  start: string;
}

export declare function defineGame(def: GameDef): GameDef;

// ───────── 素材 ─────────

export interface AssetList {
  images?: Record<string, string>;                 // 名字 → 文件路径
  sheets?: Record<string, SheetDef>;               // 帧动画图集
  sounds?: Record<string, string>;                 // 短音效
  music?: Record<string, string>;                  // 背景音乐
  fonts?: Record<string, string>;
  data?: Record<string, string>;                   // JSON 数据（关卡等）
}

export interface SheetDef {
  file: string;
  frameWidth: number;
  frameHeight: number;
  /** 动画名 → 帧序号和速度 */
  anims?: Record<string, { frames: number[]; fps: number; loop?: boolean }>;
}

// ───────── 场景 ─────────

export interface SceneDef {
  /** 进入场景时调用一次，在这里创建角色和界面。data 是 goto 带过来的参数。 */
  enter(ctx: Ctx, data?: unknown): void;
  /** 每帧调用。dt 是这一帧的秒数（引擎已做上限保护）。 */
  update?(ctx: Ctx, dt: number): void;
  /** 离开场景时调用。场景里的角色和计时器由引擎自动清掉。 */
  leave?(ctx: Ctx): void;
}

/** 游戏能用到的全部功能都从这里拿。 */
export interface Ctx {
  readonly world: World;
  readonly input: Input;
  readonly audio: Audio;
  readonly ui: UI;
  readonly save: Save;
  readonly platform: Platform;
  readonly camera: Camera;
  readonly time: Time;
  readonly random: Random;
  readonly screen: { readonly width: number; readonly height: number };
  /** 切换场景。 */
  goto(scene: string, data?: unknown): void;
  /** 读取 assets.data 里的 JSON。 */
  data<T = unknown>(name: string): T;
}

// ───────── 角色 ─────────

export interface World {
  /** 创建一个角色。 */
  spawn(def: ActorDef): Actor;
  /** 按标签找角色。 */
  find(tag: string): Actor[];
  /** 两类标签的角色碰到时调用。返回的函数用来取消。 */
  onHit(tagA: string, tagB: string, fn: (a: Actor, b: Actor) => void): Off;
  /** 重力，像素/秒²。默认 {x:0, y:0}。 */
  gravity: Vec2;
  /** 用字符画或 JSON 数据铺一张格子地图。 */
  tilemap(def: TilemapDef): Tilemap;
}

export interface ActorDef {
  x: number;
  y: number;
  /** 外观，四选一；都不给就是看不见的角色（比如触发区）。 */
  image?: string;
  sheet?: { name: string; anim?: string };
  shape?: ShapeDef;
  text?: TextDef;
  /** 标签，用来查找和碰撞分组。 */
  tags?: string[];
  /** 碰撞体。不给就不参与碰撞。 */
  body?: BodyDef;
  /** 画面层次，大的在上。默认 0。 */
  layer?: number;
  /** 每帧调用。 */
  update?(self: Actor, dt: number): void;
}

export interface Actor {
  x: number;
  y: number;
  angle: number;
  scaleX: number;
  scaleY: number;
  alpha: number;
  visible: boolean;
  layer: number;
  /** 速度，像素/秒。有 body 时由引擎按速度和重力移动并处理阻挡。 */
  vx: number;
  vy: number;
  readonly tags: readonly string[];
  readonly alive: boolean;
  /** 脚下是否踩着实心物体（平台跳跃用）。 */
  readonly grounded: boolean;
  /** 游戏自己挂的数据（血量、分值等）。 */
  state: Record<string, unknown>;
  play(anim: string): void;
  setImage(name: string): void;
  setText(text: string): void;
  has(tag: string): boolean;
  /** 销毁。 */
  kill(): void;
  /** 这个角色被点击/触摸时调用。 */
  onTap(fn: () => void): Off;
  /** 补间动画：在 seconds 秒内把属性变到目标值。 */
  tween(to: Partial<Pick<Actor, 'x' | 'y' | 'angle' | 'scaleX' | 'scaleY' | 'alpha'>>, seconds: number, ease?: Ease): Promise<void>;
}

export type ShapeDef =
  | { kind: 'rect'; width: number; height: number; color: Color; radius?: number }
  | { kind: 'circle'; radius: number; color: Color };

export interface TextDef {
  text: string;
  size: number;
  color?: Color;
  font?: string;
  align?: 'left' | 'center' | 'right';
}

export interface BodyDef {
  /** solid：挡住别人也被挡（墙、地面、玩家）；sensor：只报告碰到，不阻挡（金币、子弹）。 */
  kind: 'solid' | 'sensor';
  /** 碰撞形状。不给就用外观的大小。 */
  shape?: { kind: 'rect'; width: number; height: number } | { kind: 'circle'; radius: number };
  /** 固定不动（地面、墙）。默认 false。 */
  fixed?: boolean;
  /** 受重力影响的倍数。默认 1。 */
  gravityScale?: number;
  /** 反弹，0 到 1。默认 0。 */
  bounce?: number;
}

export interface TilemapDef {
  /** 每格的像素大小。 */
  tile: number;
  /** 每行一个字符串，一个字符一格。 */
  rows: string[];
  /** 字符 → 这一格生成什么角色（位置由引擎填）。空格表示没有东西。 */
  legend: Record<string, Omit<ActorDef, 'x' | 'y'>>;
  /** 地图左上角的位置。默认让地图居中。 */
  x?: number;
  y?: number;
}

export interface Tilemap {
  readonly cols: number;
  readonly rows: number;
  /** 格子坐标 → 画面坐标（格子中心）。 */
  toWorld(col: number, row: number): Vec2;
  /** 画面坐标 → 格子坐标。 */
  toCell(x: number, y: number): { col: number; row: number };
}

// ───────── 输入 ─────────
// 游戏声明“操作”，引擎把键盘、鼠标、手柄、触屏虚拟按键接到操作上。
// 手机上虚拟按键由引擎画，玩家可以在设置里自己摆放，游戏不用管。

export type ActionDef =
  /** 按钮，比如跳、开火。 */
  | { kind: 'button'; label: string; keys?: Key[] }
  /** 方向，比如移动。电脑上是方向键/WASD，手机上是虚拟摇杆。 */
  | { kind: 'stick'; label: string; keys?: 'arrows' | 'wasd' | 'both'; axes?: 'both' | 'horizontal' | 'vertical' };

export type Key = string; // 例如 'Space'、'KeyZ'、'Enter'，用浏览器的 KeyboardEvent.code

export interface Input {
  /** 按钮现在是否按着。 */
  down(action: string): boolean;
  /** 按钮是否在这一帧刚按下。 */
  pressed(action: string): boolean;
  /** 按钮是否在这一帧刚松开。 */
  released(action: string): boolean;
  /** 方向，x 和 y 都在 -1 到 1 之间。 */
  stick(action: string): Vec2;
  /** 指针（鼠标或第一根手指）的位置和状态，画面坐标。点击类游戏用。 */
  readonly pointer: { readonly x: number; readonly y: number; readonly down: boolean; readonly pressed: boolean };
  /** 滑动手势（消除、2048 这类）。 */
  onSwipe(fn: (dir: 'up' | 'down' | 'left' | 'right') => void): Off;
}

// ───────── 声音 ─────────

export interface Audio {
  play(sound: string, opts?: { volume?: number; rate?: number }): void;
  music(name: string | null, opts?: { volume?: number; fade?: number }): void;
  // 总音量和静音由平台的设置界面管，游戏不用管。
}

// ───────── 界面 ─────────
// 贴在屏幕上、不跟镜头走的东西。位置用九宫格锚点加偏移，自动避开手机的刘海和虚拟按键。

export type Anchor = 'top-left' | 'top' | 'top-right' | 'left' | 'center' | 'right' | 'bottom-left' | 'bottom' | 'bottom-right';

export interface UI {
  text(def: { anchor: Anchor; dx?: number; dy?: number } & TextDef): UIText;
  button(def: { anchor: Anchor; dx?: number; dy?: number; label: string; onTap: () => void }): UIItem;
  bar(def: { anchor: Anchor; dx?: number; dy?: number; width: number; height: number; color: Color; value: number }): UIBar;
  /** 居中的提示框，带一到三个按钮。返回玩家点了第几个。游戏会暂停到玩家选择为止。 */
  dialog(def: { title: string; text?: string; buttons: string[] }): Promise<number>;
}

export interface UIItem { visible: boolean; remove(): void }
export interface UIText extends UIItem { set(text: string): void }
export interface UIBar extends UIItem { set(value: number): void } // 0 到 1

// ───────── 镜头 ─────────

export interface Camera {
  x: number;
  y: number;
  zoom: number;
  /** 跟随一个角色。bounds 是镜头不能超出的范围。 */
  follow(actor: Actor | null, opts?: { lerp?: number; bounds?: Rect }): void;
  shake(strength: number, seconds: number): void;
}

// ───────── 时间和随机 ─────────

export interface Time {
  /** 进入当前场景后经过的秒数。 */
  readonly now: number;
  after(seconds: number, fn: () => void): Off;
  every(seconds: number, fn: () => void): Off;
  wait(seconds: number): Promise<void>;
  /** 时间流速，1 是正常，0 是暂停。 */
  scale: number;
}

export interface Random {
  /** 0 到 1。 */
  next(): number;
  int(min: number, max: number): number;   // 含两端
  range(min: number, max: number): number;
  pick<T>(list: readonly T[]): T;
  shuffle<T>(list: T[]): T[];
  chance(p: number): boolean;
}

// ───────── 存档 ─────────
// 每个玩家每个游戏一份。没登录存在本机，登录后存到平台。

export interface Save {
  get<T>(key: string, fallback: T): T;
  set(key: string, value: unknown): void;
}

// ───────── 平台功能 ─────────
// 广告、付费、排行都是多态的：网页版接 AdSense / Stripe，App 里接 AdMob / 应用内购买，
// 导出的工程里是空实现。游戏代码一个字都不用改。

export interface Platform {
  readonly ads: Ads;
  readonly pay: Pay;
  readonly rank: Rank;
  /** 告诉平台游戏进行到哪了，用于统计和自动测试。 */
  event(name: 'level_start' | 'level_end' | 'game_over' | string, data?: Record<string, unknown>): void;
  /** 当前语言，例如 'ja'、'en'、'zh'。 */
  readonly lang: string;
}

export interface Ads {
  /** 在自然停顿处（过关、死亡后）调用。平台决定这次放不放。期间游戏自动暂停、静音。 */
  break(): Promise<void>;
  /** 激励广告。看完返回 true，没看完或没有广告返回 false。 */
  reward(): Promise<boolean>;
  /** 现在有没有激励广告可看（用来决定要不要显示“看广告复活”按钮）。 */
  readonly rewardReady: boolean;
}

export interface Pay {
  /** 商品在创作平台里配置，这里按编号购买。成功返回 true。 */
  buy(productId: string): Promise<boolean>;
  /** 玩家是否已拥有某个一次性商品。 */
  owns(productId: string): boolean;
}

export interface Rank {
  /** 提交分数。board 不给就用默认榜。 */
  submit(score: number, board?: string): void;
  /** 打开平台的排行榜界面。 */
  show(board?: string): void;
}

// ───────── 小类型 ─────────

export interface Vec2 { x: number; y: number }
export interface Rect { x: number; y: number; width: number; height: number }
/** '#rrggbb' 或 '#rrggbbaa' */
export type Color = string;
export type Ease = 'linear' | 'in' | 'out' | 'in-out' | 'back' | 'bounce';
/** 调用它就取消。 */
export type Off = () => void;
