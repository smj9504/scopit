/**
 * The card above a bathroom estimate that switches between the job's
 * bathrooms (first row) and the open bathroom's estimates (second row).
 * Each row is a label, a run of compact chips (name and total on one line)
 * and the row's quiet actions. Self-contained — its own CSS and the antd
 * theme's primary colour — so it is the same in Scopit and MJ Estimate.
 */

import React from 'react';
import { theme } from 'antd';
import './beSwitcher.css';

export const SwitcherCard: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { token } = theme.useToken();
  return (
    <div
      className="be-switcher"
      style={{ '--be-sw-primary': token.colorPrimary } as React.CSSProperties}
    >
      {children}
    </div>
  );
};

interface SwitcherRowProps {
  label: React.ReactNode;
  children: React.ReactNode;
  /** Sits at the row's far end */
  end?: React.ReactNode;
}

export const SwitcherRow: React.FC<SwitcherRowProps> = ({ label, children, end }) => (
  <div className="be-switcher-row">
    <div className="be-switcher-label">{label}</div>
    <div className="be-switcher-main">{children}</div>
    {end && <div className="be-switcher-end">{end}</div>}
  </div>
);

export interface SwitcherChip {
  value: string;
  name: React.ReactNode;
  /** The total, or why there is none; muted beside the name */
  meta?: React.ReactNode;
}

interface SwitcherChipsProps {
  'aria-label': string;
  value?: string;
  chips: SwitcherChip[];
  onChange: (value: string) => void;
}

export const SwitcherChips: React.FC<SwitcherChipsProps> = ({ value, chips, onChange, ...rest }) => (
  <div className="be-switcher-chips" role="radiogroup" aria-label={rest['aria-label']}>
    {chips.map((c) => {
      const active = c.value === value;
      return (
        <button
          key={c.value}
          type="button"
          role="radio"
          aria-checked={active}
          className={`be-switcher-chip${active ? ' is-active' : ''}`}
          onClick={() => { if (!active) onChange(c.value); }}
        >
          <span className="be-switcher-chip-name">{c.name}</span>
          {c.meta && <span className="be-switcher-chip-meta">{c.meta}</span>}
        </button>
      );
    })}
  </div>
);
