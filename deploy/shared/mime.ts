const TYPES: Record<string, string> = {
  html: 'text/html; charset=utf-8', js: 'text/javascript', mjs: 'text/javascript', json: 'application/json', css: 'text/css',
  wasm: 'application/wasm', png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', webp: 'image/webp', svg: 'image/svg+xml', ico: 'image/x-icon',
  mp3: 'audio/mpeg', ogg: 'audio/ogg', wav: 'audio/wav', ttf: 'font/ttf', otf: 'font/otf',
};
/** Kinds of files that get much smaller when compressed. Pictures and MP3 are compressed already. */
const PACKED = new Set(['html', 'js', 'mjs', 'json', 'css', 'wasm', 'svg', 'txt', 'wav', 'ttf', 'otf', 'bin', 'cconb', 'ccon']);

const extension = (path: string) => path.slice(path.lastIndexOf('.') + 1).toLowerCase();
export const contentType = (path: string) => TYPES[extension(path)] ?? 'application/octet-stream';
export const worthPacking = (path: string) => PACKED.has(extension(path));
