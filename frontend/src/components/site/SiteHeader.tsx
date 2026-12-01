/** Header shared by the landing page and the guides. */
import React, { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { GUIDES_INDEX } from '@/content/guides/guidesIndex';
import HomeSectionLink from './HomeSectionLink';
import { MenuIcon, CloseIcon } from './icons';
import './site.css';

const HOME_SECTIONS = [
  { section: 'tools', label: 'Tools' },
  { section: 'estimates', label: 'Estimates & invoices' },
  { section: 'pricing', label: 'Pricing' },
  { section: 'faq', label: 'FAQ' },
];

const SiteHeader: React.FC = () => {
  const { pathname } = useLocation();
  const [menuOpen, setMenuOpen] = useState(false);
  const close = () => setMenuOpen(false);

  const navLinks = (
    <>
      {HOME_SECTIONS.map((s) => (
        <HomeSectionLink key={s.section} section={s.section} onClick={close}>{s.label}</HomeSectionLink>
      ))}
      <Link
        to={GUIDES_INDEX.path}
        onClick={close}
        className={pathname.startsWith(GUIDES_INDEX.path) ? 'is-current' : undefined}
        aria-current={pathname === GUIDES_INDEX.path ? 'page' : undefined}
      >
        Guides
      </Link>
    </>
  );

  return (
    <header className="lp-header">
      <div className="lp-container lp-header__bar">
        {pathname === '/' ? (
          <a href="#top" className="lp-logo">Scopit</a>
        ) : (
          <Link to="/" className="lp-logo">Scopit</Link>
        )}
        <nav className="lp-nav" aria-label="Primary">{navLinks}</nav>
        <div className="lp-header__actions">
          <Link to="/login" className="lp-header__login">Log in</Link>
          <Link to="/register" className="lp-btn lp-btn--sm">Get started</Link>
          <button
            type="button"
            className="lp-menu-btn"
            aria-label={menuOpen ? 'Close menu' : 'Open menu'}
            aria-expanded={menuOpen}
            aria-controls="lp-mobile-nav"
            onClick={() => setMenuOpen((o) => !o)}
          >
            {menuOpen ? <CloseIcon /> : <MenuIcon />}
          </button>
        </div>
      </div>
      {menuOpen && (
        <nav id="lp-mobile-nav" className="lp-mobile-nav" aria-label="Mobile">
          {navLinks}
          <Link to="/login" onClick={close}>Log in</Link>
        </nav>
      )}
    </header>
  );
};

export default SiteHeader;
