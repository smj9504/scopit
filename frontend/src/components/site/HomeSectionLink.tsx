import React from 'react';
import { Link, useLocation } from 'react-router-dom';

interface HomeSectionLinkProps {
  /** Id of a landing page section, e.g. "pricing". */
  section: string;
  onClick?: () => void;
  children: React.ReactNode;
}

/**
 * Link to a landing page section from any public page: a plain in-page anchor
 * on the landing page, a route change to "/#section" everywhere else (the
 * landing page scrolls to it, see useArrivalScroll).
 */
const HomeSectionLink: React.FC<HomeSectionLinkProps> = ({ section, onClick, children }) => {
  const { pathname } = useLocation();
  return pathname === '/' ? (
    <a href={`#${section}`} onClick={onClick}>{children}</a>
  ) : (
    <Link to={`/#${section}`} onClick={onClick}>{children}</Link>
  );
};

export default HomeSectionLink;
