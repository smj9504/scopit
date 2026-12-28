/**
 * Scopit - Landing Page
 * A toolkit of work tools for restoration contractors; estimates and invoices
 * are the home base every tool feeds. Sections live in ./landing.
 */
import React, { useRef } from 'react';
import { usePageSEO } from '@/hooks/usePageSEO';
import { useArrivalScroll } from '@/hooks/useArrivalScroll';
import SiteHeader from '@/components/site/SiteHeader';
import SiteFooter from '@/components/site/SiteFooter';
import HeroSection from './landing/HeroSection';
import JobTypeMatrix from './landing/JobTypeMatrix';
import ToolSections from './landing/ToolSections';
import EstimatesSection from './landing/EstimatesSection';
import { ProofSection, PricingSection, FaqSection, FinalCta } from './landing/ClosingSections';
import { useLandingMotion } from './landing/useLandingMotion';
import './landing/landing.css';

const LandingPage: React.FC = () => {
  const rootRef = useRef<HTMLDivElement>(null);

  usePageSEO({
    title: 'Restoration Estimating Software for Contractors | Scopit',
    description:
      'Price pack-outs, kitchen cabinets and bathrooms. Read roof reports, find line items, get documents signed. Every tool feeds your estimates and invoices.',
    path: '/',
  });

  useLandingMotion(rootRef);
  useArrivalScroll();

  return (
    <div id="top" className="lp" ref={rootRef}>
      <SiteHeader />
      <main>
        <HeroSection />
        <JobTypeMatrix />
        <ToolSections />
        <EstimatesSection />
        <ProofSection />
        <PricingSection />
        <FaqSection />
        <FinalCta />
      </main>
      <SiteFooter />
    </div>
  );
};

export default LandingPage;
