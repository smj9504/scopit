import React from 'react';
import ReactDOM from 'react-dom/client';
import { HelmetProvider } from 'react-helmet-async';
import App from './App';
import { nudgeBackend } from './utils/warmupBackend';
import { startWebAnalytics } from './utils/webAnalytics';

nudgeBackend();
startWebAnalytics();

ReactDOM.createRoot(document.getElementById('root')!).render(
  <HelmetProvider>
    <App />
  </HelmetProvider>
);
