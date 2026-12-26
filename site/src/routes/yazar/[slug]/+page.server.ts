import { error } from '@sveltejs/kit';
import { authorEntries, authorPage } from '#lib/server/pages.js';
import type { EntryGenerator, PageServerLoad } from './$types';

export const entries: EntryGenerator = () => authorEntries();

export const load: PageServerLoad = ({ params }) => authorPage(params.slug) ?? error(404, 'Yazar bulunamadı');
