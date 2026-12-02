/**
 * Photo checks. The browser shrinks every photo (and drops its location
 * data) before upload; the server still checks the file really is an image
 * of an allowed type and size, by its first bytes, not its name.
 */
export type ImageType = 'image/jpeg' | 'image/png' | 'image/webp';

export function sniffImage(bytes: Uint8Array): ImageType | null {
  if (bytes.length >= 3 && bytes[0] === 0xff && bytes[1] === 0xd8 && bytes[2] === 0xff) return 'image/jpeg';
  if (
    bytes.length >= 8 &&
    bytes[0] === 0x89 &&
    bytes[1] === 0x50 &&
    bytes[2] === 0x4e &&
    bytes[3] === 0x47 &&
    bytes[4] === 0x0d &&
    bytes[5] === 0x0a &&
    bytes[6] === 0x1a &&
    bytes[7] === 0x0a
  ) {
    return 'image/png';
  }
  if (
    bytes.length >= 12 &&
    bytes[0] === 0x52 &&
    bytes[1] === 0x49 &&
    bytes[2] === 0x46 &&
    bytes[3] === 0x46 &&
    bytes[8] === 0x57 &&
    bytes[9] === 0x45 &&
    bytes[10] === 0x42 &&
    bytes[11] === 0x50
  ) {
    return 'image/webp';
  }
  return null;
}

export function extFor(type: ImageType): string {
  return type === 'image/jpeg' ? 'jpg' : type === 'image/png' ? 'png' : 'webp';
}

export type PhotoRead = { ok: true; bytes: Uint8Array; type: ImageType } | { ok: false; error: string };

/** Read one uploaded file from a multipart form and check it. */
export async function readPhoto(value: FormDataEntryValue | null, maxBytes: number): Promise<PhotoRead> {
  if (!value || typeof value === 'string') return { ok: false, error: 'No photo was received.' };
  if (value.size === 0) return { ok: false, error: 'One of the photos is empty.' };
  if (value.size > maxBytes) return { ok: false, error: 'One of the photos is too large. Try a smaller photo.' };
  const bytes = new Uint8Array(await value.arrayBuffer());
  const type = sniffImage(bytes);
  if (!type) return { ok: false, error: 'Photos must be JPEG, PNG, or WebP images.' };
  return { ok: true, bytes, type };
}

/** Width or height sent by the browser, kept to a sane range. */
export function dimension(value: unknown): number | null {
  const n = Number(value);
  return Number.isInteger(n) && n >= 16 && n <= 6000 ? n : null;
}
