import { archiveStatus, volumeCards } from "#lib/server/pages.js";
import type { PageServerLoad } from "./$types";

export const load: PageServerLoad = () => ({
  status: archiveStatus(),
  volumes: volumeCards(),
});
