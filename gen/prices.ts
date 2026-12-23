// What a model call costs us, in millionths of a US dollar. Prices are per million tokens and must be
// kept in step with the providers' price pages; a model that is not listed is charged at the dearest
// listed price, so that an unknown model is never given away below cost.

export interface TextUsage { input: number; output: number; cacheRead: number; cacheWrite: number }

interface TextPrice { input: number; output: number; cacheRead: number; cacheWrite: number }

const TEXT: Record<string, TextPrice> = {
  'claude-fable-5-2': { input: 8, output: 40, cacheRead: 0.2, cacheWrite: 10 },
  'claude-opus-5-6': { input: 4, output: 20, cacheRead: 0.2, cacheWrite: 5 },
  'claude-opus-5-5': { input: 4, output: 20, cacheRead: 0.2, cacheWrite: 5 },
  'claude-opus-5': { input: 5, output: 25, cacheRead: 0.5, cacheWrite: 6.25 },
  'claude-opus-4-8': { input: 5, output: 25, cacheRead: 0.5, cacheWrite: 6.25 },
  'claude-sonnet-5-6': { input: 2, output: 10, cacheRead: 0.1, cacheWrite: 2.5 },
  'claude-sonnet-5-5': { input: 2, output: 10, cacheRead: 0.1, cacheWrite: 2.5 },
  'claude-sonnet-5': { input: 2, output: 10, cacheRead: 0.2, cacheWrite: 2.5 },
  'claude-haiku-5-5': { input: 0.1, output: 0.5, cacheRead: 0.01, cacheWrite: 0.125 },
};
const DEAREST: TextPrice = { input: 10, output: 50, cacheRead: 1, cacheWrite: 12.5 };

/**
 * The most a text call can cost before it is made: the words going in, counted generously, plus the longest
 * answer allowed. Null for a model without a listed price: such a model is not called at all.
 */
export function textCeilingMicro(model: string, inputChars: number, maxTokens: number): number | null {
  const p = TEXT[model];
  // Two characters a token is on the safe side for English and code, and about right for Japanese and Chinese.
  return p ? Math.ceil((inputChars / 2) * Math.max(p.input, p.cacheWrite) + maxTokens * p.output) : null;
}

/** Cost of one text call. `model` is the model that answered, which can differ from the one asked. */
export function textCostMicro(model: string, u: TextUsage): number {
  const p = TEXT[model] ?? DEAREST;
  return Math.ceil(u.input * p.input + u.output * p.output + u.cacheRead * p.cacheRead + u.cacheWrite * p.cacheWrite);
}

// Image models are charged by tokens too: the words of the request, and the picture that comes back.
const IMAGE = { textIn: 5, imageIn: 8, imageOut: 30 };

/** The most one picture is expected to cost, held back before it is asked for. */
export const IMAGE_CEILING_MICRO = 200_000;

export function imageCostMicro(u: { textIn: number; imageIn: number; imageOut: number }): number {
  return Math.ceil(u.textIn * IMAGE.textIn + u.imageIn * IMAGE.imageIn + u.imageOut * IMAGE.imageOut);
}
