/** Footer shared by the landing page and the guides. */
import React from 'react';
import { Link } from 'react-router-dom';
import { GUIDES_INDEX } from '@/content/guides/guidesIndex';
import HomeSectionLink from './HomeSectionLink';
import { OWNER_SITES } from './ownerSites';
import './site.css';

const SiteFooter: React.FC = () => (
  <footer className="lp-footer">
    <div className="lp-container">
      <div className="lp-footer__cols">
        <div className="lp-footer__brand"><span className="lp-logo" style={{ fontSize: 20 }}>Scopit</span></div>
        <nav aria-label="Tools">
          <b>Tools</b>
          <HomeSectionLink section="packing">Packing &amp; Moving</HomeSectionLink>
          <HomeSectionLink section="cabinets">Cabinet Estimator</HomeSectionLink>
          <HomeSectionLink section="bathrooms">Bathroom Estimator</HomeSectionLink>
          <HomeSectionLink section="roof">Roof Analyzer</HomeSectionLink>
          <HomeSectionLink section="items">Item Recommender</HomeSectionLink>
          <HomeSectionLink section="esign">PDF &amp; E-Sign</HomeSectionLink>
        </nav>
        <nav aria-label="Guides">
          <b>Guides</b>
          <Link to={GUIDES_INDEX.path}>Estimating guides</Link>
          <Link to="/packing-calculator">Packing calculator</Link>
          <Link to="/pack-out-estimate">Pack-out estimate</Link>
          <Link to="/insurance-packing-estimate">Insurance packing estimate</Link>
          <Link to="/packing-report">Packing report</Link>
          <Link to="/kitchen-cabinet-estimate">Kitchen cabinet estimate</Link>
          <Link to="/bathroom-estimate">Bathroom estimate</Link>
        </nav>
        <nav aria-label="For property owners">
          <b>For property owners</b>
          {OWNER_SITES.map((s) => <a key={s.url} href={s.url}>{s.name}</a>)}
        </nav>
        <nav aria-label="Company">
          <b>Company</b>
          <Link to="/privacy">Privacy</Link>
          <Link to="/terms">Terms</Link>
          <a href="mailto:hello@scopit.work">hello@scopit.work</a>
        </nav>
      </div>
      <p className="lp-footer__copy">© 2026 Scopit</p>
    </div>
  </footer>
);

export default SiteFooter;
