/**
 * Plain-text email bodies. Short, factual, no marketing.
 */
import {
  INQUIRY_RETENTION_DAYS,
  SIGN_IN_LINK_MINUTES,
  contactMethodLabel,
  payPlanLabel,
  propertyTypeLabel,
} from '../shared/constants';
import { formatPhone } from '../shared/format';
import { getService } from '../shared/services';
import type { InquiryInput, JoinInput } from './validate';

export interface Composed {
  subject: string;
  text: string;
}

const SIGN_OFF = ['---', 'Scopit Repair (repair.scopit.work), run by Scopit. Scopit is not a contractor and does not do or guarantee any work.'];

export function problemsLine(input: Pick<InquiryInput, 'problems' | 'problemOther'>): string {
  const names = input.problems.map((p) => getService(p)?.problem ?? p);
  if (input.problemOther) names.push(input.problemOther);
  return names.join(', ');
}

export function inquiryToContractor(
  input: InquiryInput,
  contractor: { businessName: string; contactName: string },
  photoNames: string[],
  project: { title: string; url: string } | null = null,
): Composed {
  const problems = problemsLine(input);
  const lines = [
    `Hello ${contractor.contactName},`,
    '',
    `Someone found ${contractor.businessName} on Scopit Repair and sent you this message.`,
    input.email ? 'Reply to this email to reach them directly.' : 'They did not give an email address. Please call or text them.',
    ...(project ? ['', `They were looking at your project “${project.title}”:`, project.url] : []),
    '',
    `Name: ${input.name}`,
    `Prefers: ${contactMethodLabel(input.preferredContact)}${input.bestTime ? ` (${input.bestTime})` : ''}`,
    `Email: ${input.email ?? 'not given'}`,
    `Phone: ${input.phone ? formatPhone(input.phone) : 'not given'}`,
    `Location: ${input.location ?? 'not given'}`,
    `Property: ${input.propertyType ? propertyTypeLabel(input.propertyType) : 'not given'}`,
    `Paying: ${input.payPlan ? payPlanLabel(input.payPlan) : 'not given'}`,
    `What needs work: ${problems || 'not chosen'}`,
    `Photos: ${photoNames.length ? `${photoNames.length} attached` : 'none'}`,
    '',
    'Message:',
    input.message,
    '',
    'This person chose to contact only you. Please reply even if you can’t take the job, so they can move on.',
    ...SIGN_OFF,
  ];
  const what = problems ? problems.split(', ')[0]!.toLowerCase() : 'a repair';
  return {
    subject: `New request from Scopit Repair: ${what}${input.location ? ` in ${input.location}` : ''}`,
    text: lines.join('\n'),
  };
}

export function inquiryCopy(input: InquiryInput, businessName: string, photoCount: number): Composed {
  const lines = [
    `Hello ${input.name},`,
    '',
    `Your message was sent to ${businessName}${photoCount ? `, with ${photoCount} photo${photoCount === 1 ? '' : 's'}` : ''}.`,
    `You asked to be contacted by ${contactMethodLabel(input.preferredContact).toLowerCase()}. They will reply to you directly.`,
    'Scopit did not send your information to anyone else and will not contact you about this message again.',
    '',
    'A copy of your message:',
    input.message,
    '',
    'Before you hire anyone: get a written estimate, check the license, and never pay the full price before the work is done.',
    '',
    `We keep a record of this message for ${INQUIRY_RETENTION_DAYS} days, then delete it. Photos are not stored.`,
    ...SIGN_OFF,
  ];
  return { subject: `Your message to ${businessName} was sent (Scopit Repair)`, text: lines.join('\n') };
}

export function confirmAndSignIn(contactName: string, businessName: string, link: string): Composed {
  const lines = [
    `Hello ${contactName},`,
    '',
    `Thanks for listing ${businessName} on Scopit Repair. Open this link to confirm your email address and sign in:`,
    link,
    '',
    `The link works once and expires in ${SIGN_IN_LINK_MINUTES} minutes. If it expires, ask for a new one on the sign-in page.`,
    '',
    'What happens next:',
    '  1. Add your first project: photos, the city, and about what it cost.',
    '  2. We review the listing, usually within two business days.',
    '  3. Once it is approved, your profile and projects appear in the directory.',
    '',
    'If you did not sign up, ignore this email and nothing will be listed.',
    ...SIGN_OFF,
  ];
  return { subject: 'Confirm your email to finish your listing (Scopit Repair)', text: lines.join('\n') };
}

export function signInLink(contactName: string, link: string): Composed {
  const lines = [
    `Hello ${contactName},`,
    '',
    'Open this link to sign in to your Scopit Repair account:',
    link,
    '',
    `The link works once and expires in ${SIGN_IN_LINK_MINUTES} minutes. If you did not ask to sign in, ignore this email.`,
    ...SIGN_OFF,
  ];
  return { subject: 'Your sign-in link (Scopit Repair)', text: lines.join('\n') };
}

export function joinAdminNotice(input: JoinInput, adminUrl: string): Composed {
  const lines = [
    `New contractor: ${input.businessName}`,
    `Contact: ${input.contactName} <${input.email}>, ${formatPhone(input.phone)}`,
    `Based in: ${input.baseCity}, ${input.baseState}`,
    `Trades: ${input.trades.map((t) => getService(t)?.label ?? t).join(', ')}`,
    `Areas: ${input.serviceAreas.join('; ')}`,
    `License: ${input.licenseNumber ? `${input.licenseState} ${input.licenseNumber}` : 'not given'}`,
    '',
    `Review: ${adminUrl}`,
  ];
  return { subject: `[Scopit Repair] New contractor: ${input.businessName}`, text: lines.join('\n') };
}

export function listingLive(contactName: string, businessName: string, profileUrl: string, accountUrl: string): Composed {
  const lines = [
    `Hello ${contactName},`,
    '',
    `The listing for ${businessName} is approved and live:`,
    profileUrl,
    '',
    'Homeowners and building owners can now see your projects and send you messages, which arrive at this email address.',
    `Add a project whenever you finish a job: ${accountUrl}`,
    'Profiles with recent projects are shown first.',
    ...SIGN_OFF,
  ];
  return { subject: 'Your listing is live (Scopit Repair)', text: lines.join('\n') };
}
