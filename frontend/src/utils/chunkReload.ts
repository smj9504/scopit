/**
 * Recovery for "Failed to fetch dynamically imported module".
 *
 * Every deploy gives the lazy-loaded chunks new hashed names, and Vercel stops
 * serving the old ones. A tab opened before the deploy still runs the old
 * bundle, so the next lazy page it opens asks for a chunk that is now a 404.
 * Reloading picks up the new index.html and the chunks it points to.
 */

const CHUNK_ERROR_PATTERNS = [
  /Failed to fetch dynamically imported module/i, // Chrome, Edge
  /error loading dynamically imported module/i, // Firefox
  /Importing a module script failed/i, // Safari
  /Unable to preload CSS/i, // Vite's CSS preload for a chunk
];

export function isChunkLoadError(error: unknown): boolean {
  const message =
    error instanceof Error ? error.message : typeof error === 'string' ? error : '';
  return CHUNK_ERROR_PATTERNS.some((pattern) => pattern.test(message));
}

const RELOAD_KEY = 'scopit:chunk-reload-at';
const RELOAD_WINDOW_MS = 10_000;

/**
 * Reloads the page, unless it already did so in the last few seconds: a chunk
 * that is missing from the current deploy too must not cause a reload loop.
 * Returns whether it reloaded.
 */
export function reloadForNewDeploy(): boolean {
  try {
    const last = Number(sessionStorage.getItem(RELOAD_KEY) || 0);
    if (Date.now() - last < RELOAD_WINDOW_MS) return false;
    sessionStorage.setItem(RELOAD_KEY, String(Date.now()));
  } catch {
    // Without storage a first try can't be told from a loop, so don't auto-reload.
    return false;
  }
  window.location.reload();
  return true;
}
