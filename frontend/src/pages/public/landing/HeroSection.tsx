import React from 'react';
import { Link } from 'react-router-dom';
import { BoxIcon, CabinetIcon, BathtubIcon, HouseIcon, SearchIcon, PenIcon } from '@/components/site/icons';
import { BETA_END_LABEL } from './content';

// Same order as the app's Tools page (TOOL_ORDER in toolMeta.tsx).
const LAUNCHER_TOOLS = [
  { name: 'Packing & Moving', jobs: 'Interior · Moving', Icon: BoxIcon },
  { name: 'Cabinet Estimator', jobs: 'Interior', Icon: CabinetIcon },
  { name: 'Bathroom Estimator', jobs: 'Interior', Icon: BathtubIcon },
  { name: 'Roof Analyzer', jobs: 'Roofing', Icon: HouseIcon },
  { name: 'Item Recommender', jobs: 'All jobs', Icon: SearchIcon },
  { name: 'PDF & E-Sign', jobs: 'All jobs', Icon: PenIcon },
];

const HeroSection: React.FC = () => (
  <section className="lp-hero">
    <div className="lp-container lp-split">
      <div className="lp-hero__copy">
        <h1>Pack-outs, kitchens, baths, roofs. One toolkit.</h1>
        <p className="lp-hero__sub">
          Scopit is estimating and invoicing software for U.S. restoration contractors. Each tool works on its own, and everything lands in your estimates and invoices.
        </p>
        <div className="lp-hero__ctas">
          <Link to="/register" className="lp-btn lp-btn--lg">Get started free</Link>
          <Link to="/demo/packing" className="lp-link">Try the packing demo</Link>
        </div>
        <p className="lp-note">Free through {BETA_END_LABEL}. No credit card.</p>
      </div>

      {/* Product picture of the in-app tool launcher; decorative, the copy carries the meaning. */}
      <div className="lp-launcher" aria-hidden="true">
        <div className="lp-launcher__body">
          <div className="lp-launcher__side">
            <span className="is-logo">Scopit</span>
            <span>Estimates</span>
            <span>Invoices</span>
            <span>Customers</span>
            <span className="is-on">Tools</span>
          </div>
          <div className="lp-launcher__grid">
            {LAUNCHER_TOOLS.map(({ name, jobs, Icon }) => (
              <div key={name} className="lp-tool-card" data-anim="tool-card">
                <Icon />
                <b>{name}</b>
                <small>{jobs}</small>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  </section>
);

export default HeroSection;
