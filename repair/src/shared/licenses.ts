/**
 * Official places to check a contractor's license, shown next to every
 * license number in the directory. Each link was opened and checked on
 * 2026-12-02; see docs/SOURCES.md.
 */
import type { StateCode } from './constants';

export interface LicenseLookup {
  state: StateCode;
  /** Who issues the license, as a short name for "Check it with …". */
  agency: string;
  label: string;
  url: string;
  /** When a license is needed, quoted from the agency. */
  rule: string;
  ruleSource: string;
}

export const LICENSE_LOOKUPS: Record<StateCode, LicenseLookup> = {
  VA: {
    state: 'VA',
    agency: 'Virginia DPOR',
    label: 'Virginia DPOR License Lookup',
    url: 'https://dporweb.dpor.virginia.gov/LicenseLookup/',
    rule: 'If the work you are considering is valued at $1,000 or more, a valid Virginia Contractor’s License is required for the license category in which the contractor is to work.',
    ruleSource: 'Virginia DPOR, What You Should Know Before You Hire A Contractor',
  },
  MD: {
    state: 'MD',
    agency: 'the Maryland Home Improvement Commission',
    label: 'Maryland Home Improvement Commission license search',
    url: 'https://www.dllr.state.md.us/cgi-bin/ElectronicLicensing/OP_search/OP_search.cgi?calling_app=HIC::HIC_qselect',
    rule: 'It is a criminal offense to do home improvements without a license, and there is no protection from the Guaranty Fund for the homeowner who uses an unlicensed contractor.',
    ruleSource: 'Maryland Home Improvement Commission, Consumer Advice',
  },
  DC: {
    state: 'DC',
    agency: 'DC DLCP',
    label: 'DC business license search (DLCP)',
    url: 'https://boss.dc.gov/homepage/business-license-search',
    rule: 'All home improvement contractors are legally required to have a Home Improvement Contractor (HIC) and a Home Improvement Salesperson (HIS) License (or a designated salesperson).',
    ruleSource: 'DC Department of Licensing and Consumer Protection, May 21, 2026',
  },
};

export function licenseLookup(state: string | null | undefined): LicenseLookup | null {
  if (!state) return null;
  return LICENSE_LOOKUPS[state as StateCode] ?? null;
}
