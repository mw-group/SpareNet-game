// The two buckets behind the generation pipeline.
import type { Builds, Store } from '../../gen/api';
import { contentType, worthPacking } from './mime';

/** Project files (bucket game-projects), by key. */
export function fileStore(bucket: R2Bucket): Store {
  return {
    async get(key) {
      const object = await bucket.get(key);
      return object ? new Uint8Array(await object.arrayBuffer()) : null;
    },
    async put(key, bytes) { await bucket.put(key, bytes, { httpMetadata: { contentType: contentType(key) } }); },
    async delete(key) { await bucket.delete(key); },
    async list(prefix) {
      const found: { path: string; bytes: number }[] = [];
      for (let cursor: string | undefined; ;) {
        const page = await bucket.list({ prefix, cursor });
        for (const o of page.objects) found.push({ path: o.key, bytes: o.size });
        if (!page.truncated) return found;
        cursor = page.cursor;
      }
    },
  };
}

/** Finished builds (bucket game-builds), stored the way upload.mjs does it and play/ serves it. */
export function buildStore(bucket: R2Bucket): Builds {
  return {
    async put(game, version, path, bytes) {
      const packed = worthPacking(path);
      const body = packed ? await new Response(new Blob([bytes]).stream().pipeThrough(new CompressionStream('gzip'))).arrayBuffer() : bytes;
      await bucket.put(`${game}/${version}/${path}`, body, { httpMetadata: { contentType: contentType(path), ...(packed ? { contentEncoding: 'gzip' } : {}) } });
    },
    /** Makes a version the one that is played. Last step of a build, so nobody sees a half-stored one. */
    async publish(game, version) {
      await bucket.put(`${game}/current`, version, { httpMetadata: { contentType: 'text/plain' } });
    },
  };
}
