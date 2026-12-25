// Small Weather: the twelve weathers a cloud can become. Their words are in content/forms.ts, kept by the platform.
import type { FormId } from './rules';
import type { Line } from './words';

export interface Form { name: Line; hint: Line; end: Line; page: Line }
/** Filled by store.ts before a page of the book or the ending is shown. */
export const FORMS = {} as Record<FormId, Form>;
