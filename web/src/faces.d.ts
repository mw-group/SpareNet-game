// See faces() in vite.config.ts: the face library when it is installed, null when it is not.
declare module 'virtual:faces' {
  import type { ComponentType } from 'react';
  const Face: ComponentType<Record<string, unknown>> | null;
  export default Face;
  export const genConfig: ((seed: string) => Record<string, unknown>) | null;
}
