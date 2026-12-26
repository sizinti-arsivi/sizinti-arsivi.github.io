import { error } from '@sveltejs/kit';
import { volumeEntries, volumePage } from '#lib/server/pages.js';
import type { EntryGenerator, PageServerLoad } from './$types';

export const entries: EntryGenerator = () => volumeEntries();

export const load: PageServerLoad = ({ params }) => volumePage(Number(params.no)) ?? error(404, 'Cilt bulunamadı');
