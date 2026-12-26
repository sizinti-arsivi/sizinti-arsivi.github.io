import { authorIndex } from '#lib/server/pages.js';
import type { PageServerLoad } from './$types';

export const load: PageServerLoad = () => ({ authors: authorIndex() });
