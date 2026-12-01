import { useEffect } from 'react';
import { useNavigationType } from 'react-router-dom';

/**
 * Scroll position when a public page is opened by a link: the #section in the
 * URL if there is one, otherwise the top. React Router keeps the previous
 * page's scroll position and ignores the hash on its own. Back and forward are
 * left to the browser. Jumps at once, because the site's smooth scrolling
 * would otherwise run through the whole page.
 */
export function useArrivalScroll() {
  const navigationType = useNavigationType();

  useEffect(() => {
    const id = decodeURIComponent(window.location.hash.slice(1));
    if (id) document.getElementById(id)?.scrollIntoView({ behavior: 'instant' });
    else if (navigationType !== 'POP') window.scrollTo({ top: 0, behavior: 'instant' });
    // Only on arrival: later hash changes are in-page anchors the browser handles.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
}
