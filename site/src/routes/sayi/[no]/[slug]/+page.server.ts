import { error } from '@sveltejs/kit';
import { articleEntries, articlePage } from '#lib/server/pages.js';
import type { EntryGenerator, PageServerLoad } from './$types';

export const entries: EntryGenerator = () => articleEntries();

export const load: PageServerLoad = ({ params }) =>
	articlePage(Number(params.no), params.slug) ?? error(404, 'Yazı bulunamadı');
