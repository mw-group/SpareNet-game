// Notices to the phones that have the app: sent through Firebase Cloud Messaging to a topic the app follows
// ("all", or "lang_<language>"; app/lib/notes.dart). No list of devices is kept here.
//
// The sender signs in to Google as a service account of the Firebase project. Its key (the JSON file Firebase
// hands out under "service accounts") is read at each call through `read` and never printed.

export interface Notices {
  /** Sends one notice to everyone who follows `topic`. Throws when the service refuses it. */
  send(topic: string, title: string, text: string): Promise<void>;
}

export interface NoticeKey { project_id: string; client_email: string; private_key: string }

const b64 = (bytes: Uint8Array | string) => Buffer.from(bytes).toString('base64url');

/** A short-lived pass for the messaging service, signed with the service account's key. */
async function pass(key: NoticeKey, now: Date, ask: typeof fetch): Promise<string> {
  const at = Math.floor(now.getTime() / 1000);
  const head = b64(JSON.stringify({ alg: 'RS256', typ: 'JWT' }));
  const body = b64(JSON.stringify({ iss: key.client_email, scope: 'https://www.googleapis.com/auth/firebase.messaging', aud: 'https://oauth2.googleapis.com/token', iat: at, exp: at + 600 }));
  const der = Buffer.from(key.private_key.replace(/-----[A-Z ]+-----/g, '').replace(/\s+/g, ''), 'base64');
  const signer = await crypto.subtle.importKey('pkcs8', der, { name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-256' }, false, ['sign']);
  const mark = new Uint8Array(await crypto.subtle.sign('RSASSA-PKCS1-v1_5', signer, new TextEncoder().encode(`${head}.${body}`)));
  const res = await ask('https://oauth2.googleapis.com/token', {
    method: 'POST', headers: { 'content-type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({ grant_type: 'urn:ietf:params:oauth:grant-type:jwt-bearer', assertion: `${head}.${body}.${b64(mark)}` }).toString(),
  });
  if (!res.ok) throw new Error(`the notice service did not let us in (${res.status})`);
  return String(((await res.json()) as { access_token?: string }).access_token ?? '');
}

export function firebaseNotices(read: () => NoticeKey | Promise<NoticeKey>, ask: typeof fetch = fetch, clock: () => Date = () => new Date()): Notices {
  return {
    async send(topic, title, text) {
      const key = await read();
      const token = await pass(key, clock(), ask);
      const res = await ask(`https://fcm.googleapis.com/v1/projects/${encodeURIComponent(key.project_id)}/messages:send`, {
        method: 'POST', headers: { authorization: `Bearer ${token}`, 'content-type': 'application/json' },
        body: JSON.stringify({ message: { topic, notification: { title, body: text } } }),
      });
      if (!res.ok) throw new Error(`the notice service refused the notice (${res.status})`);
    },
  };
}

/** A stand-in that only remembers what it was asked to send. */
export function fakeNotices(): Notices & { sent: { topic: string; title: string; text: string }[] } {
  const sent: { topic: string; title: string; text: string }[] = [];
  return { sent, async send(topic, title, text) { sent.push({ topic, title, text }); } };
}
