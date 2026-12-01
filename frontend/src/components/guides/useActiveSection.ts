import { useEffect, useState } from 'react';
import type { GuideTocItem } from 'virtual:guides';

/** A heading counts as reached once it is this close to the top, just under the sticky header. */
const REACHED_AT = 140;

/** Id of the section being read: the last heading scrolled past. null above the first one. */
export function useActiveSection(sections: GuideTocItem[], bodyReady: boolean): string | null {
  const [active, setActive] = useState<string | null>(null);

  useEffect(() => {
    if (!bodyReady) return;
    let frame = 0;
    const update = () => {
      frame = 0;
      let current: string | null = null;
      for (const { id } of sections) {
        const heading = document.getElementById(id);
        if (!heading || heading.getBoundingClientRect().top > REACHED_AT) break;
        current = id;
      }
      setActive(current);
    };
    const schedule = () => {
      if (!frame) frame = requestAnimationFrame(update);
    };
    update();
    window.addEventListener('scroll', schedule, { passive: true });
    window.addEventListener('resize', schedule);
    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener('scroll', schedule);
      window.removeEventListener('resize', schedule);
    };
  }, [sections, bodyReady]);

  return active;
}
