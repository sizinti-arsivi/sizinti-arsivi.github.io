import { error } from '@sveltejs/kit';
import { categoryEntries, categoryPage } from '#lib/server/pages.js';
import type { EntryGenerator, PageServerLoad } from './$types';

export const entries: EntryGenerator = () => categoryEntries();

export const load: PageServerLoad = ({ params }) => categoryPage(params.slug) ?? error(404, 'Konu bulunamadı');
