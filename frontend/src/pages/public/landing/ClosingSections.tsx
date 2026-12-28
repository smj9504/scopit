import React from 'react';
import { Link } from 'react-router-dom';
import CtaBand from '@/components/site/CtaBand';
import { CheckIcon } from '@/components/site/icons';
import { BETA_END_LABEL, FAQS, PROOF_STATS, TESTIMONIALS } from './content';

export const ProofSection: React.FC = () => {
  if (TESTIMONIALS.length === 0 && PROOF_STATS.length === 0) return null;
  return (
    <section className="lp-proof" aria-label="What beta users say">
      <div className="lp-container">
        {TESTIMONIALS.map((t) => (
          <figure className="lp-quote" key={t.quote}>
            <blockquote>{t.quote}</blockquote>
            <figcaption>{t.name}, {t.role}</figcaption>
          </figure>
        ))}
        {PROOF_STATS.map((s) => (
          <div className="lp-stat" key={s.label}>
            <b>{s.value}</b>
            <span>{s.label}</span>
          </div>
        ))}
      </div>
    </section>
  );
};

const PRICE_POINTS = ['Every tool included', 'Unlimited estimates and invoices', 'Your data stays when we launch'];

export const PricingSection: React.FC = () => (
  <section id="pricing" className="lp-pricing">
    <div className="lp-container">
      <h2 className="lp-h2">Free through {BETA_END_LABEL}</h2>
      <div className="lp-price-card">
        <span className="lp-price-card__amount">$0</span>
        <ul>
          {PRICE_POINTS.map((p) => (
            <li key={p}><CheckIcon size={18} strokeWidth={2.5} />{p}</li>
          ))}
        </ul>
        <Link to="/register" className="lp-btn lp-btn--lg">Get started free</Link>
      </div>
      <p className="lp-note">Beta users get special pricing at launch.</p>
    </div>
  </section>
);

export const FaqSection: React.FC = () => (
  <section id="faq" className="lp-faq">
    <div className="lp-container">
      <h2 className="lp-h2">Questions</h2>
      <dl>
        {FAQS.map((f) => (
          <div className="lp-faq__item" key={f.q}>
            <dt>{f.q}</dt>
            <dd>{f.a}</dd>
          </div>
        ))}
      </dl>
    </div>
  </section>
);

export const FinalCta: React.FC = () => (
  <CtaBand
    heading="Start with the tool you need today."
    primary={{ label: 'Get started free', to: '/register' }}
  />
);
