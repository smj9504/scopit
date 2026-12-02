/**
 * Photo picker behaviour (components/forms/PhotoPicker.astro).
 *
 * Every photo is redrawn on a canvas before it leaves the browser: that
 * shrinks it (longest side 1600 px, plus a 640 px thumbnail), turns it the
 * right way up, and drops everything but the pixels, including GPS location.
 * Phones that send HEIC usually convert it to JPEG on pick; if a browser
 * can't read a file, the picker says so instead of sending it.
 */

export interface PickedPhoto {
  id: string;
  /** Shrunk photo and thumbnail, ready to upload. */
  full: Blob;
  thumb: Blob;
  width: number;
  height: number;
  previewUrl: string;
  caption: string;
}

const FULL_SIDE = 1600;
const THUMB_SIDE = 640;
const QUALITY = 0.82;

function canvasBlob(canvas: HTMLCanvasElement, quality: number): Promise<Blob> {
  return new Promise((resolve, reject) =>
    canvas.toBlob((b) => (b ? resolve(b) : reject(new Error('Could not process the photo.'))), 'image/jpeg', quality),
  );
}

function draw(source: ImageBitmap | HTMLImageElement | HTMLCanvasElement, w: number, h: number, longSide: number) {
  const scale = Math.min(1, longSide / Math.max(w, h));
  const canvas = document.createElement('canvas');
  canvas.width = Math.max(1, Math.round(w * scale));
  canvas.height = Math.max(1, Math.round(h * scale));
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('Could not process the photo.');
  // White behind transparent PNGs, so they don't turn black as JPEG.
  ctx.fillStyle = '#ffffff';
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.imageSmoothingQuality = 'high';
  ctx.drawImage(source, 0, 0, canvas.width, canvas.height);
  return canvas;
}

async function decode(file: File): Promise<{ source: ImageBitmap | HTMLImageElement; width: number; height: number; close: () => void }> {
  if ('createImageBitmap' in window) {
    try {
      const bmp = await createImageBitmap(file, { imageOrientation: 'from-image' });
      return { source: bmp, width: bmp.width, height: bmp.height, close: () => bmp.close() };
    } catch {
      /* fall back to <img> */
    }
  }
  const url = URL.createObjectURL(file);
  try {
    const img = new Image();
    img.decoding = 'async';
    img.src = url;
    await img.decode();
    return { source: img, width: img.naturalWidth, height: img.naturalHeight, close: () => URL.revokeObjectURL(url) };
  } catch {
    URL.revokeObjectURL(url);
    throw new Error(`“${file.name}” can’t be opened here. Use a JPEG or PNG photo.`);
  }
}

export async function shrinkPhoto(file: File): Promise<Omit<PickedPhoto, 'id' | 'caption'>> {
  const { source, width, height, close } = await decode(file);
  try {
    const fullCanvas = draw(source, width, height, FULL_SIDE);
    const full = await canvasBlob(fullCanvas, QUALITY);
    const thumb = await canvasBlob(draw(fullCanvas, fullCanvas.width, fullCanvas.height, THUMB_SIDE), 0.78);
    return { full, thumb, width: fullCanvas.width, height: fullCanvas.height, previewUrl: URL.createObjectURL(thumb) };
  } finally {
    close();
  }
}

export interface PickerOptions {
  max: number;
  /** Count of photos already saved elsewhere (project editor), which share the limit. */
  existing?: () => number;
  /** Show a caption box under each photo. */
  captions?: boolean;
  onChange?: () => void;
}

export class PhotoPicker {
  readonly items: PickedPhoto[] = [];
  private pending = 0;
  private readonly list: HTMLUListElement;
  private readonly input: HTMLInputElement;
  private readonly error: HTMLElement | null;
  private seq = 0;

  constructor(
    root: HTMLElement,
    private readonly opts: PickerOptions,
  ) {
    this.list = root.querySelector<HTMLUListElement>('[data-list]')!;
    this.input = root.querySelector<HTMLInputElement>('[data-input]')!;
    this.error = root.querySelector<HTMLElement>('#photos-error');
    const drop = root.querySelector<HTMLElement>('[data-drop]')!;

    this.input.addEventListener('change', () => {
      void this.add([...(this.input.files ?? [])]);
      this.input.value = '';
    });
    drop.addEventListener('dragover', (e) => {
      e.preventDefault();
      drop.classList.add('is-over');
    });
    drop.addEventListener('dragleave', () => drop.classList.remove('is-over'));
    drop.addEventListener('drop', (e) => {
      e.preventDefault();
      drop.classList.remove('is-over');
      void this.add([...(e.dataTransfer?.files ?? [])].filter((f) => f.type.startsWith('image/') || /\.(heic|heif)$/i.test(f.name)));
    });
  }

  get busy(): boolean {
    return this.pending > 0;
  }

  private room(): number {
    return this.opts.max - (this.opts.existing?.() ?? 0) - this.items.length - this.pending;
  }

  private say(message: string) {
    if (this.error) this.error.textContent = message;
  }

  async add(files: File[]) {
    this.say('');
    const room = this.room();
    if (room <= 0) {
      this.say(`You can add up to ${this.opts.max} photos.`);
      return;
    }
    if (files.length > room) this.say(`Only the first ${room} ${room === 1 ? 'photo was' : 'photos were'} added. The limit is ${this.opts.max}.`);
    for (const file of files.slice(0, room)) {
      const id = `p${++this.seq}`;
      const li = this.placeholder(id, file.name);
      this.pending++;
      try {
        const shrunk = await shrinkPhoto(file);
        const item: PickedPhoto = { id, caption: '', ...shrunk };
        this.items.push(item);
        this.fill(li, item);
      } catch (err) {
        li.remove();
        this.say(err instanceof Error ? err.message : 'One photo could not be added.');
      } finally {
        this.pending--;
      }
      this.opts.onChange?.();
    }
  }

  private placeholder(id: string, name: string): HTMLLIElement {
    const li = document.createElement('li');
    li.className = 'photo-item';
    li.dataset.id = id;
    const box = document.createElement('div');
    box.className = 'photo-item__img';
    const state = document.createElement('span');
    state.className = 'photo-item__state';
    state.textContent = 'Preparing…';
    box.append(state);
    li.append(box);
    li.setAttribute('aria-label', name);
    this.list.append(li);
    return li;
  }

  private fill(li: HTMLLIElement, item: PickedPhoto) {
    const box = li.querySelector<HTMLElement>('.photo-item__img')!;
    box.innerHTML = '';
    const img = document.createElement('img');
    img.src = item.previewUrl;
    img.alt = '';
    box.append(img);
    const tools = document.createElement('div');
    tools.className = 'photo-item__tools';
    const remove = document.createElement('button');
    remove.type = 'button';
    remove.className = 'icon-btn';
    remove.textContent = 'Remove';
    remove.addEventListener('click', () => this.remove(item.id));
    tools.append(remove);
    li.append(tools);
    if (this.opts.captions) {
      const caption = document.createElement('input');
      caption.className = 'input';
      caption.type = 'text';
      caption.maxLength = 140;
      caption.placeholder = 'Caption (optional)';
      caption.setAttribute('aria-label', 'Caption for this photo (optional)');
      caption.addEventListener('input', () => (item.caption = caption.value));
      li.append(caption);
    }
    li.removeAttribute('aria-label');
  }

  remove(id: string) {
    const i = this.items.findIndex((x) => x.id === id);
    if (i >= 0) {
      URL.revokeObjectURL(this.items[i]!.previewUrl);
      this.items.splice(i, 1);
    }
    this.list.querySelector(`[data-id="${id}"]`)?.remove();
    this.say('');
    this.opts.onChange?.();
  }

  /** Marks one queued photo as uploading, done, or failed (project editor). */
  setState(id: string, text: string | null, error = false) {
    const box = this.list.querySelector<HTMLElement>(`[data-id="${id}"] .photo-item__img`);
    if (!box) return;
    box.querySelector('.photo-item__state')?.remove();
    if (text) {
      const s = document.createElement('span');
      s.className = `photo-item__state${error ? ' photo-item__state--error' : ''}`;
      s.textContent = text;
      box.append(s);
    }
  }

  clear() {
    for (const item of this.items) URL.revokeObjectURL(item.previewUrl);
    this.items.length = 0;
    this.list.innerHTML = '';
    this.opts.onChange?.();
  }
}
