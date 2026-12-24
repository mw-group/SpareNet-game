// The models behind the generation pipeline. The pipeline only knows the Models interface, so the same
// steps run against the real providers, or against gen/fake.ts in tests and dry runs.
//
// Keys are read from files on the machine that runs the worker and are handed to the provider only:
// they are never logged, never stored in the database and never sent to a browser.

import { existsSync, readFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';
import { imageCostMicro, textCostMicro } from './prices.ts';

/** One turn of a conversation. An assistant turn carries the content exactly as a call returned it (`raw`). */
export interface Turn { role: 'user' | 'assistant'; content: unknown }

export interface TextRequest { model: string; system: string; turns: Turn[]; maxTokens: number; effort?: 'low' | 'medium' | 'high' | 'xhigh' }
export interface TextAnswer { text: string; raw: unknown; model: string; costMicro: number }

export interface ImageRequest { model: string; prompt: string; width: number; height: number; transparent: boolean }
export interface ImageAnswer { png: Uint8Array; costMicro: number }

export interface Models {
  text(req: TextRequest): Promise<TextAnswer>;
  /** Missing when no image provider is set up: games are then drawn with shapes only. */
  image?(req: ImageRequest): Promise<ImageAnswer>;
}

/** The provider would not do what was asked, for reasons of content. Trying again does not help. */
export class Declined extends Error {
  constructor(what: string) { super(what); this.name = 'Declined'; }
}

export const KEY_FILES = {
  anthropic: process.env.GAME_ANTHROPIC_KEY_FILE ?? join(homedir(), 'keys', 'game-anthropic.key'),
  openai: process.env.GAME_OPENAI_KEY_FILE ?? join(homedir(), 'keys', 'game-openai.key'),
};

/**
 * The hosted worker holds no keys: it is given the addresses of a relay (ANTHROPIC_BASE_URL, OPENAI_BASE_URL)
 * that adds the real key on the way out. With such an address set the key file is not read.
 */
const RELAY: Record<string, string | undefined> = { [KEY_FILES.anthropic]: process.env.ANTHROPIC_BASE_URL, [KEY_FILES.openai]: process.env.OPENAI_BASE_URL };
const hasKey = (file: string) => !!RELAY[file] || existsSync(file);
const keyOf = (file: string): string => {
  if (RELAY[file]) return 'set-by-the-relay';
  const key = existsSync(file) ? readFileSync(file, 'utf8').trim() : '';
  if (!key) throw new Error(`the key file is missing or empty: ${file}`);
  return key;
};

/** Text from Claude through the official SDK. The system prompt is cached, since a fix round repeats it. */
export async function anthropicText(keyFile = KEY_FILES.anthropic): Promise<Models['text']> {
  const { default: Anthropic } = await import('@anthropic-ai/sdk');
  const workspace = process.env.ANTHROPIC_WORKSPACE_ID;
  const client = new Anthropic({ apiKey: keyOf(keyFile), ...(RELAY[keyFile] ? { baseURL: RELAY[keyFile] } : {}), ...(workspace ? { defaultHeaders: { 'anthropic-workspace-id': workspace } } : {}) });
  return async (req) => {
    const message = await client.beta.messages.stream({
      model: req.model,
      max_tokens: req.maxTokens,
      betas: ['server-side-fallback-2026-07-01'],
      fallbacks: 'default',
      output_config: { effort: req.effort ?? 'high' },
      system: [{ type: 'text', text: req.system, cache_control: { type: 'ephemeral' } }],
      messages: req.turns as never,
    } as never).finalMessage();
    if (message.stop_reason === 'refusal') throw new Declined('the model declined this request');
    if (message.stop_reason === 'max_tokens') throw new Error(`the answer was cut off at the length limit of ${req.maxTokens} tokens`);
    const u = message.usage as unknown as Record<string, number | null | undefined>;
    return {
      text: message.content.filter((b) => b.type === 'text').map((b) => (b as { text: string }).text).join(''),
      raw: message.content,
      model: message.model,
      costMicro: textCostMicro(message.model, {
        input: u.input_tokens ?? 0, output: u.output_tokens ?? 0,
        cacheRead: u.cache_read_input_tokens ?? 0, cacheWrite: u.cache_creation_input_tokens ?? 0,
      }),
    };
  };
}

/** The standard picture size nearest to the shape that was asked for. */
export function imageSize(width: number, height: number): string {
  const shape = width / Math.max(1, height);
  return shape > 1.25 ? '1536x1024' : shape < 0.8 ? '1024x1536' : '1024x1024';
}

/** Pictures from the OpenAI Images API, by plain HTTP. */
export function openaiImage(keyFile = KEY_FILES.openai): NonNullable<Models['image']> {
  const key = keyOf(keyFile);
  return async (req) => {
    const res = await fetch(`${(RELAY[keyFile] ?? 'https://api.openai.com/v1').replace(/\/+$/, '')}/images/generations`, {
      method: 'POST',
      headers: { authorization: `Bearer ${key}`, 'content-type': 'application/json' },
      body: JSON.stringify({
        model: req.model, prompt: req.prompt, n: 1, size: imageSize(req.width, req.height), quality: 'medium',
        background: req.transparent ? 'transparent' : 'opaque', output_format: 'png',
      }),
    });
    const body = (await res.json().catch(() => ({}))) as {
      data?: { b64_json?: string }[]; error?: { message?: string; code?: string };
      usage?: { input_tokens?: number; output_tokens?: number; input_tokens_details?: { text_tokens?: number; image_tokens?: number } };
    };
    if (!res.ok) {
      const why = body.error?.message ?? `status ${res.status}`;
      if (res.status === 400 && /moderation|safety|policy/i.test(`${body.error?.code} ${why}`)) throw new Declined(why);
      throw new Error(`the image service answered ${res.status}: ${why}`);
    }
    const b64 = body.data?.[0]?.b64_json;
    if (!b64) throw new Error('the image service sent no picture');
    const u = body.usage ?? {};
    return {
      png: new Uint8Array(Buffer.from(b64, 'base64')),
      costMicro: imageCostMicro({
        textIn: u.input_tokens_details?.text_tokens ?? u.input_tokens ?? 0,
        imageIn: u.input_tokens_details?.image_tokens ?? 0,
        imageOut: u.output_tokens ?? 0,
      }),
    };
  };
}

/** The real providers, as far as their key files exist. Null when not even the text key is there. */
export async function realModels(): Promise<Models | null> {
  if (!hasKey(KEY_FILES.anthropic)) return null;
  return { text: await anthropicText(), ...(hasKey(KEY_FILES.openai) ? { image: openaiImage() } : {}) };
}
