// Voice and video between friends who play together, carried by a LiveKit server that is shared with other
// products. This file signs the passes and looks after our rooms there; sound and pictures never pass through us.
// Plain HTTPS calls and the web's own crypto, so the same file runs under Node and on Cloudflare Workers. The
// address and the keys are handed in as a function and read at the moment of a call; they are never kept in
// code or printed.
//
// Rules of the shared server, kept here and in server/app.ts:
//   - our rooms are named "game_<code>"; rooms without that beginning belong to others and are never touched
//   - four people per room, twenty rooms at once
//   - everyone may speak; a camera needs the subscription, and the pass itself says so, so the server refuses the rest

/** Every room of ours begins with this. */
export const CALL_PREFIX = 'game_';
/** The most people one call holds, and the most calls at once. */
export const CALL_MAX_PEOPLE = 4;
export const CALL_MAX_ROOMS = 20;
/** Seconds an empty room is kept before the server closes it. */
const EMPTY_S = 60;
/** Seconds a pass can be used to enter. Once inside, the connection goes on. */
const PASS_S = 300;

export interface Calls {
  /** The address browsers connect to (wss://...). */
  url(): string;
  /** Our rooms that exist right now, with how many people are in each. */
  rooms(): Promise<{ name: string; people: number }[]>;
  /** Opens a room of ours. Opening one that exists does no harm. */
  open(name: string): Promise<void>;
  /** Who is in a room, by identity. */
  people(name: string): Promise<string[]>;
  /** A pass into one room for one person. `camera` says whether this person may send a picture. */
  pass(o: { room: string; identity: string; name: string; camera: boolean }): Promise<string>;
}

const b64 = (bytes: Uint8Array) => btoa(String.fromCharCode(...bytes)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const text = (s: string) => new TextEncoder().encode(s);

/** A signed token (JWT, HS256) as LiveKit reads them. */
export async function sign(key: string, secret: string, claims: Record<string, unknown>, seconds: number, now = Date.now()): Promise<string> {
  const at = Math.floor(now / 1000);
  const head = b64(text(JSON.stringify({ alg: 'HS256', typ: 'JWT' })));
  const body = b64(text(JSON.stringify({ iss: key, nbf: at - 5, exp: at + seconds, ...claims })));
  const k = await crypto.subtle.importKey('raw', text(secret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  return `${head}.${body}.${b64(new Uint8Array(await crypto.subtle.sign('HMAC', k, text(`${head}.${body}`))))}`;
}

export function livekitCalls(env: () => { url: string; key: string; secret: string }, send: typeof fetch = fetch): Calls {
  const ours = (name: string) => { if (!name.startsWith(CALL_PREFIX)) throw new Error('not a room of ours'); return name; };
  /** One call of the server's room service, with a token that allows exactly this. */
  const ask = async (what: string, grant: Record<string, unknown>, body: Record<string, unknown>) => {
    const { url, key, secret } = env();
    const res = await send(`${url.replace(/^ws/, 'http').replace(/\/+$/, '')}/twirp/livekit.RoomService/${what}`, {
      method: 'POST',
      headers: { authorization: `Bearer ${await sign(key, secret, { video: grant }, 60)}`, 'content-type': 'application/json' },
      body: JSON.stringify(body),
    });
    if (!res.ok) throw new Error(`the call server did not answer ${what} (${res.status})`);
    return await res.json() as Record<string, any>;
  };
  return {
    url: () => env().url,
    async rooms() {
      const all = (await ask('ListRooms', { roomList: true }, {})).rooms ?? [];
      return (all as Record<string, any>[]).filter((r) => typeof r.name === 'string' && r.name.startsWith(CALL_PREFIX))
        .map((r) => ({ name: String(r.name), people: Number(r.numParticipants ?? r.num_participants ?? 0) }));
    },
    async open(name) {
      await ask('CreateRoom', { roomCreate: true }, { name: ours(name), emptyTimeout: EMPTY_S, maxParticipants: CALL_MAX_PEOPLE });
    },
    async people(name) {
      const list = (await ask('ListParticipants', { roomAdmin: true, room: ours(name) }, { room: name })).participants ?? [];
      return (list as Record<string, any>[]).map((p) => String(p.identity));
    },
    async pass(o) {
      const { key, secret } = env();
      return sign(key, secret, {
        sub: o.identity, name: o.name,
        video: {
          room: ours(o.room), roomJoin: true, canSubscribe: true, canPublish: true, canPublishData: false,
          // A subscriber may show a camera and the picture of the game they play.
          canPublishSources: o.camera ? ['microphone', 'camera', 'screen_share'] : ['microphone'],
        },
        roomConfig: { maxParticipants: CALL_MAX_PEOPLE, emptyTimeout: EMPTY_S },
      }, PASS_S);
    },
  };
}

/** A stand-in for rehearsals and tests: rooms are kept in memory, a pass is plain text that says what it allows. */
export function fakeCalls(): Calls & { live: Map<string, Set<string>>; enter(room: string, identity: string): void } {
  const live = new Map<string, Set<string>>();
  return {
    live,
    enter(room, identity) { live.get(room)?.add(identity); },
    url: () => 'wss://calls.test',
    rooms: async () => [...live].map(([name, people]) => ({ name, people: people.size })),
    open: async (name) => { if (!name.startsWith(CALL_PREFIX)) throw new Error('not a room of ours'); if (!live.has(name)) live.set(name, new Set()); },
    people: async (name) => [...(live.get(name) ?? [])],
    pass: async (o) => JSON.stringify(o),
  };
}
