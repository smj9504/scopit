import React from 'react';

const MONTHS = [
  'January', 'February', 'March', 'April', 'May', 'June',
  'July', 'August', 'September', 'October', 'November', 'December',
];

/** "2026-11-26" -> "November 26, 2026", without Date (no timezone drift in SSR). */
function formatGuideDate(iso: string): string {
  const [y, m, d] = iso.split('-').map(Number);
  return `${MONTHS[m - 1]} ${d}, ${y}`;
}

const GuideDate: React.FC<{ iso: string }> = ({ iso }) => (
  <span>Updated <time dateTime={iso}>{formatGuideDate(iso)}</time></span>
);

export default GuideDate;
