/** Page links under the list of guides. Real links, so crawlers and new tabs work too. */
import React from 'react';
import { Link } from 'react-router-dom';
import { guidesPagePath } from '@/content/guides/guidesIndex';

const GuidePagination: React.FC<{ page: number; pages: number }> = ({ page, pages }) => {
  if (pages < 2) return null;
  return (
    <nav className="gd-pages" aria-label="Pages of guides">
      {page > 1 && <Link to={guidesPagePath(page - 1)} rel="prev" className="gd-pages__step gd-pages__prev">Previous</Link>}
      <ol>
        {Array.from({ length: pages }, (_, i) => i + 1).map((n) => (
          <li key={n}>
            <Link to={guidesPagePath(n)} aria-label={`Page ${n}`} aria-current={n === page ? 'page' : undefined}>{n}</Link>
          </li>
        ))}
      </ol>
      {page < pages && <Link to={guidesPagePath(page + 1)} rel="next" className="gd-pages__step gd-pages__next">Next</Link>}
    </nav>
  );
};

export default GuidePagination;
