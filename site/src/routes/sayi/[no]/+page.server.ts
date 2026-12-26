import { error } from '@sveltejs/kit';
import { issueEntries, issuePage } from '#lib/server/pages.js';
import type { EntryGenerator, PageServerLoad } from './$types';

export const entries: EntryGenerator = () => issueEntries();

export const load: PageServerLoad = ({ params }) => issuePage(Number(params.no)) ?? error(404, 'Sayı bulunamadı');
