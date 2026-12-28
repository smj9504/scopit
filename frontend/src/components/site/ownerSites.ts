/**
 * Scopit's free sites for property owners. Each is built and deployed on its
 * own (../repair and ../claims), so link with a plain <a>, not the router.
 */
export const OWNER_SITES = [
  { name: 'Scopit Repair', url: 'https://repair.scopit.work/' },
  { name: 'Scopit Claims', url: 'https://claims.scopit.work/' },
] as const;
