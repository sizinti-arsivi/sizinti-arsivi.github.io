import { resolve } from '$app/paths';

/**
 * `resolve()` with a trailing slash. Pages are written as /path/index.html (trailingSlash: 'always'),
 * so a link to /path would cost a redirect on static hosts; /path/ is served directly.
 */
export const href = ((...args: Parameters<typeof resolve>) => {
	const url: string = resolve(...args);
	return url.endsWith('/') ? url : `${url}/`;
}) as typeof resolve;
