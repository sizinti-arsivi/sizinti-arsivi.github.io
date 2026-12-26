import { issueCards, volumeCards } from '#lib/server/pages.js';
import type { PageServerLoad } from './$types';

export const load: PageServerLoad = () => ({ issues: issueCards(), volumes: volumeCards() });
