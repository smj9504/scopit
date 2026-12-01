import React from 'react';
import { Link } from 'react-router-dom';
import HeadingText from './HeadingText';
import './site.css';

interface CtaLink {
  label: string;
  to: string;
}

interface CtaBandProps {
  heading: string;
  body?: string;
  primary: CtaLink;
  secondary?: CtaLink;
}

/** Full-width dark call to action, shared by the landing page and the guides. */
const CtaBand: React.FC<CtaBandProps> = ({ heading, body, primary, secondary }) => (
  <section className="lp-final">
    <div className="lp-container">
      <h2><HeadingText text={heading} /></h2>
      {body && <p className="lp-final__body">{body}</p>}
      <div className="lp-final__ctas">
        <Link to={primary.to} className="lp-btn lp-btn--lg lp-btn--light">{primary.label}</Link>
        {secondary && <Link to={secondary.to} className="lp-link lp-link--light">{secondary.label}</Link>}
      </div>
    </div>
  </section>
);

export default CtaBand;
