import React, { useEffect, useState } from 'react';
import { useRouteError } from 'react-router-dom';
import { colors, fonts } from '@/styles/theme';
import { isChunkLoadError, reloadForNewDeploy } from '@/utils/chunkReload';

/**
 * Error screen for every route, in place of React Router's default
 * "Unexpected Application Error!". App.tsx imports it statically, not lazily,
 * so it still shows when loading a chunk is what failed.
 *
 * A missing chunk means the tab predates the latest deploy: reload once to get
 * the new build. By the time this renders, the page that failed is already
 * gone, so the reload loses nothing more.
 */
const RouteErrorPage: React.FC = () => {
  const error = useRouteError();
  const staleChunk = isChunkLoadError(error);
  const [autoReloadBlocked, setAutoReloadBlocked] = useState(false);

  useEffect(() => {
    if (staleChunk) {
      if (!reloadForNewDeploy()) setAutoReloadBlocked(true);
    } else {
      console.error(error);
    }
  }, [error, staleChunk]);

  const reloading = staleChunk && !autoReloadBlocked;
  const title = reloading
    ? 'Loading the latest version'
    : staleChunk
      ? 'Scopit was updated'
      : 'Something went wrong';
  const body = reloading
    ? 'Scopit was just updated. One moment…'
    : staleChunk
      ? 'This page couldn’t load the latest version of Scopit. Reload to continue.'
      : 'An unexpected error stopped this page. Reloading usually fixes it.';

  return (
    <div
      role="alert"
      style={{
        minHeight: '100vh',
        background: colors.bgLight,
        fontFamily: fonts.body,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        textAlign: 'center',
        padding: '24px',
      }}
    >
      <h1
        style={{
          fontFamily: fonts.heading,
          fontSize: 22,
          fontWeight: 700,
          color: colors.textPrimary,
          margin: '0 0 8px',
        }}
      >
        {title}
      </h1>
      <p style={{ fontSize: 15, color: colors.textSecondary, maxWidth: 420, margin: '0 0 24px' }}>
        {body}
      </p>
      {import.meta.env.DEV && !staleChunk && error instanceof Error && (
        <pre
          style={{
            fontSize: 12,
            color: colors.textSecondary,
            maxWidth: 640,
            whiteSpace: 'pre-wrap',
            textAlign: 'left',
            margin: '0 0 24px',
          }}
        >
          {error.message}
        </pre>
      )}
      {!reloading && (
        <div style={{ display: 'flex', gap: 16, alignItems: 'center' }}>
          <button
            type="button"
            onClick={() => window.location.reload()}
            style={{
              background: colors.primary,
              color: colors.textWhite,
              border: 'none',
              cursor: 'pointer',
              fontFamily: fonts.body,
              fontWeight: 600,
              fontSize: 15,
              padding: '10px 20px',
              borderRadius: 8,
            }}
          >
            Reload page
          </button>
          {/* A full page load, not a router Link: the app state that failed is not reused. */}
          <a href="/" style={{ color: colors.textPrimary, fontWeight: 600, fontSize: 15 }}>
            Go to homepage
          </a>
        </div>
      )}
    </div>
  );
};

export default RouteErrorPage;
