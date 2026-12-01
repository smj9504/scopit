/** Guides as rows in one card, like the landing page's tool table. */
import React from 'react';
import { Link } from 'react-router-dom';
import type { GuideMeta, GuideTopic } from 'virtual:guides';
import { BathtubIcon, BoxIcon, CabinetIcon, EstimateIcon } from '@/components/site/icons';
import HeadingText from '@/components/site/HeadingText';
import GuideDate from './GuideDate';
import './guides.css';

// The tool icons are the ones the landing page and the app use.
const TOPICS: Record<GuideTopic, { label: string; Icon: React.FC<{ size?: number }> }> = {
  packing: { label: 'Pack-outs', Icon: BoxIcon },
  cabinets: { label: 'Kitchen cabinets', Icon: CabinetIcon },
  bathrooms: { label: 'Bathrooms', Icon: BathtubIcon },
  estimates: { label: 'Writing estimates', Icon: EstimateIcon },
};

interface GuideListProps {
  guides: GuideMeta[];
  /** Which text goes under each title: the dek, or the one-line card summary. */
  summary: 'dek' | 'cardSummary';
}

const GuideList: React.FC<GuideListProps> = ({ guides, summary }) => (
  <ul className="gd-list">
    {guides.map((g) => {
      const { label, Icon } = TOPICS[g.topic];
      return (
        <li key={g.slug}>
          <article className="gd-row">
            <span className="gd-row__icon"><Icon size={24} /></span>
            <div className="gd-row__text">
              <h3><Link to={g.path}><HeadingText text={g.h1} /></Link></h3>
              <p>{g[summary]}</p>
            </div>
            <p className="gd-row__meta">
              <b>{label}</b>
              <span>{g.readingMinutes} min read</span>
              <GuideDate iso={g.updated} />
            </p>
          </article>
        </li>
      );
    })}
  </ul>
);

export default GuideList;
