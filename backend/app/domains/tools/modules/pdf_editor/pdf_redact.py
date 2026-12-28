"""
Scopit - PDF Editor: redaction

Applying redactions takes what's under each marked area out of the PDF for
good, then paints the area over:

  * glyphs that reach into an area are dropped from the content stream
    (their advance stays, so the rest of the line doesn't move) -- invisible
    text too, like a scan's OCR layer;
  * images lose the pixels under it; one entirely inside an area is removed;
  * a path's subpaths with any point inside an area are removed (see
    _Redactor.path);
  * PDF annotations (links, form fields, comments) touching it are removed;
  * text that stands in for what's printed -- /ActualText, /Alt and /E, in
    marked content and in the structure tree of a tagged PDF -- is removed
    from the whole redacted page: it's what text extraction and screen
    readers use, so it would otherwise still say what was under the area.

Then the file is written with only the objects its trailer still reaches
(catalog, pages, info), so nothing the pages no longer use -- the old
content streams, an image's unredacted original -- is left anywhere in it.
Only the marked pages are walked; an image is only decoded when an area
cuts across it. Areas are in the editor's geometry (pdf.js viewport at
scale 1, see pdf_geometry), like the annotations that mark them.
"""

from __future__ import annotations

import logging
from io import BytesIO
from typing import Optional

from pypdf import PdfReader, PdfWriter
from pypdf.errors import PdfReadError
from pypdf.generic import (
    ArrayObject,
    ContentStream,
    DecodedStreamObject,
    DictionaryObject,
    IndirectObject,
    NameObject,
    NumberObject,
    StreamObject,
)

from app.domains.tools.modules.pdf_editor.pdf_geometry import invert, page_view
from app.domains.tools.modules.pdf_editor.pdf_page_content import image_pixels
from app.domains.tools.modules.pdf_editor.pdf_text_edit import (
    DROP,
    UNREADABLE_STREAM,
    ContentWalker,
    _apply,
    _name,
    _Region,
    _resolve,
    append_content,
    quad,
    rewrite_page,
)

logger = logging.getLogger(__name__)


class DamagedPageError(PdfReadError):
    """A page to redact has content that can't be read, so what it shows
    can't be checked. `page` is its one-based number."""

    def __init__(self, page: int):
        super().__init__(f"Page {page} is damaged and can't be redacted")
        self.page = page

# Marked-content / structure-element entries that hold text standing in
# for what's printed
_REPLACEMENT_TEXT_KEYS = ("/ActualText", "/Alt", "/E")

# The part of a glyph that has to reach into an area for it to go: the
# middle of its advance, from just above the baseline to about x-height.
# Grazing the edge of a letter on the next line doesn't take it.
_GLYPH_CORE = (0.15, 0.85)
_GLYPH_CORE_RISE = (0.1, 0.6)


def _overlap(a: list, b: list) -> bool:
    """Whether two convex polygons (lists of points) overlap."""
    for poly in (a, b):
        for i in range(len(poly)):
            x0, y0 = poly[i]
            x1, y1 = poly[(i + 1) % len(poly)]
            nx, ny = y0 - y1, x1 - x0
            if not nx and not ny:
                continue
            pa = [px * nx + py * ny for px, py in a]
            pb = [px * nx + py * ny for px, py in b]
            if max(pa) < min(pb) or max(pb) < min(pa):
                return False
    return True


def _rgb(hex_color: Optional[str]) -> tuple[float, float, float]:
    h = (hex_color or "").lstrip("#")
    try:
        return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) if len(h) == 6 else (0.0, 0.0, 0.0)
    except ValueError:
        return 0.0, 0.0, 0.0


class _Redactor(ContentWalker):
    track_paths = True

    def __init__(self, areas: list[_Region], to_view, writer: PdfWriter, fill: tuple):
        super().__init__(to_view, writer)
        self.areas = areas
        self.polygons = [a.corners() for a in areas]
        # Each area's bounds, and whether it's upright (then a box inside
        # its bounds is inside it): most glyphs are settled by these alone
        self.bounds = [
            (min(x for x, _ in p), min(y for _, y in p), max(x for x, _ in p), max(y for _, y in p))
            for p in self.polygons
        ]
        self.upright = [abs(a.sin) < 1e-9 or abs(a.cos) < 1e-9 for a in areas]
        self.fill = fill
        # Images that touched an area but couldn't be edited, so went whole
        self.removed_images = 0

    def _touches(self, m, u0: float, v0: float, u1: float, v1: float) -> bool:
        """Whether the box [u0, u1] x [v0, v1] of a local space, mapped by m,
        overlaps an area. It runs for every glyph on the page, so the box's
        bounds come straight from m; its corners only when it's near one."""
        a, b, c, d, e, f = m
        au0, au1, cv0, cv1 = a * u0, a * u1, c * v0, c * v1
        bu0, bu1, dv0, dv1 = b * u0, b * u1, d * v0, d * v1
        x0 = e + min(au0, au1) + min(cv0, cv1)
        x1 = e + max(au0, au1) + max(cv0, cv1)
        y0 = f + min(bu0, bu1) + min(dv0, dv1)
        y1 = f + max(bu0, bu1) + max(dv0, dv1)
        points = None
        for (ax0, ay0, ax1, ay1), upright, poly in zip(self.bounds, self.upright, self.polygons):
            # (a hair of slack: a box that just touches an area is _overlap's to judge)
            if x1 < ax0 - 1e-6 or x0 > ax1 + 1e-6 or y1 < ay0 - 1e-6 or y0 > ay1 + 1e-6:
                continue  # apart
            if upright and ax0 <= x0 and x1 <= ax1 and ay0 <= y0 and y1 <= ay1:
                return True  # inside
            points = points or quad(m, u0, v0, u1, v1)
            if _overlap(points, poly):
                return True
        return False

    def glyph(self, base, x, width, ts, code, n) -> bool:
        (c0, c1), (r0, r1) = _GLYPH_CORE, _GLYPH_CORE_RISE
        return self._touches(base, x + c0 * width, ts.rise + r0 * ts.fs, x + c1 * width, ts.rise + r1 * ts.fs)

    def opaque_text(self, base, advance, ts) -> bool:
        # Where its glyphs are isn't known: all of it goes if any could be in
        lo, hi = sorted((0.0, advance))
        bottom, top = sorted((ts.rise - 0.25 * ts.fs, ts.rise + 0.95 * ts.fs))
        return self._touches(base, lo, bottom, hi, top)

    def path(self, points) -> bool:
        # A subpath with a point (or control point) inside an area goes, all
        # of it: what it draws under the area isn't implied by what's left
        # showing (text drawn as outlines, a signature, a chart line ending
        # there). One with every point outside -- a table rule across the
        # area, a background behind it -- stays: every segment is fixed by
        # its points, so the part under the paint is no secret, and dropping
        # it would cut tables and page backgrounds apart.
        return any(a.contains(px, py, slack=0.01) for a in self.areas for px, py in points)

    def unreadable_form(self, exc):
        # What it draws can't be checked, and a viewer may be able to show
        # it: better no redacted copy than one that may still hold the words
        raise PdfReadError("Can't redact a page with a damaged form XObject") from exc

    def marked_content(self, operands, resources):
        # Replacement text in marked content goes on the whole page (a
        # property list in the page's or a form's resources is cleaned
        # where it is)
        if len(operands) < 2:
            return None
        props = operands[1]
        if isinstance(props, DictionaryObject):
            if any(k in props for k in _REPLACEMENT_TEXT_KEYS):
                kept = DictionaryObject({k: v for k, v in props.items() if k not in _REPLACEMENT_TEXT_KEYS})
                return [operands[0], kept]
        elif isinstance(props, NameObject):
            named = _resolve(resources.get("/Properties")) if resources else None
            plist = _resolve(named.get(props)) if hasattr(named, "get") else None
            if isinstance(plist, DictionaryObject):
                for key in _REPLACEMENT_TEXT_KEYS:
                    if key in plist:
                        del plist[key]
        return None

    def image(self, m, xobj):
        square = quad(m, 0.0, 0.0, 1.0, 1.0)
        hits = [a for a, poly in zip(self.areas, self.polygons) if _overlap(square, poly)]
        if not hits:
            return None
        if any(all(a.contains(px, py, slack=0.01) for px, py in square) for a in hits):
            return DROP
        if xobj is None:  # an inline image: small, and not worth splitting
            self.removed_images += 1
            return DROP
        try:
            return self._redacted_image(xobj, m, hits)
        except Exception:
            logger.warning("Couldn't redact inside an image; removing it", exc_info=True)
            self.removed_images += 1
            return DROP

    def _redacted_image(self, xobj: StreamObject, m, areas: list[_Region]) -> StreamObject:
        """A copy of the image with the areas' pixels painted over (opaque,
        so its soft mask doesn't keep their shape either)."""
        from PIL import Image, ImageDraw

        is_mask = bool(_resolve(xobj.get("/ImageMask")))
        img = image_pixels(xobj)
        w, h = img.size
        to_unit = invert(m)

        def pixel_polygon(area: _Region):
            return [
                (u * w, (1 - v) * h)
                for u, v in (_apply(to_unit, px, py) for px, py in area.corners())
            ]

        r, g, b = (round(c * 255) for c in self.fill)
        draw = ImageDraw.Draw(img)
        for area in areas:
            # A stencil mask can't hold a color: it just stops painting there
            # (the area is painted over on top anyway)
            if is_mask:
                fill = (0, 0, 0, 0)
            elif img.mode == "RGBA":
                fill = (r, g, b, 255)
            elif img.mode == "L":
                fill = round(0.299 * r + 0.587 * g + 0.114 * b)
            else:
                fill = (r, g, b)
            draw.polygon(pixel_polygon(area), fill=fill)

        if is_mask:
            # Back to a stencil: samples of 0 paint (no /Decode)
            stencil = Image.new("L", img.size, 255)
            stencil.paste(0, mask=img.getchannel("A").point(lambda a: 255 if a >= 128 else 0))
            return self._image_stream(stencil.convert("1"), xobj, mask=True)
        if img.mode == "RGBA":
            smask = self._image_stream(img.getchannel("A"), xobj, smask=True)
            return self._image_stream(img.convert("RGB"), xobj, soft_mask=self.writer._add_object(smask))
        return self._image_stream(img, xobj)

    @staticmethod
    def _image_stream(img, original: StreamObject, mask=False, smask=False, soft_mask=None) -> StreamObject:
        stream = DecodedStreamObject()
        entries = {
            "/Type": NameObject("/XObject"),
            "/Subtype": NameObject("/Image"),
            "/Width": NumberObject(img.size[0]),
            "/Height": NumberObject(img.size[1]),
        }
        if mask:
            entries["/ImageMask"] = original["/ImageMask"]
            entries["/BitsPerComponent"] = NumberObject(1)
            stream.set_data(img.tobytes())
        else:
            entries["/ColorSpace"] = NameObject("/DeviceGray" if img.mode == "L" else "/DeviceRGB")
            entries["/BitsPerComponent"] = NumberObject(8)
            filters = _resolve(original.get("/Filter"))
            names = [_name(f) for f in filters] if isinstance(filters, list) else [_name(filters)]
            if not smask and "DCTDecode" in names:
                # A photo stays a JPEG
                buf = BytesIO()
                img.save(buf, "JPEG", quality=90)
                stream.set_data(buf.getvalue())
                entries["/Filter"] = NameObject("/DCTDecode")
            else:
                stream.set_data(img.tobytes())
            if soft_mask is not None:
                entries["/SMask"] = soft_mask
            if "/Interpolate" in original:
                entries["/Interpolate"] = original["/Interpolate"]
        for key, value in entries.items():
            stream[NameObject(key)] = value
        return stream if "/Filter" in entries else stream.flate_encode()


def _drop_annotations(page, areas: list[_Region], to_view) -> set[int]:
    """Remove the page's PDF annotations that touch an area -- and the
    pop-ups of those that go. Returns the ids of the removed objects."""
    annots = _resolve(page.get("/Annots"))
    if not annots:
        return set()
    polygons = [a.corners() for a in areas]
    gone: set[int] = set()
    for ref in annots:
        annot = _resolve(ref)
        rect = _resolve(annot.get("/Rect")) if hasattr(annot, "get") else None
        if not rect or len(rect) != 4:
            continue
        x0, y0, x1, y1 = (float(_resolve(v)) for v in rect)
        corners = [_apply(to_view, x, y) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        if any(_overlap(corners, poly) for poly in polygons):
            gone.add(id(annot))
    if not gone:
        return gone

    def stays(ref) -> bool:
        annot = _resolve(ref)
        parent = _resolve(annot.get("/Parent")) if hasattr(annot, "get") else None
        if parent is not None and id(parent) in gone:
            gone.add(id(annot))
        return id(annot) not in gone

    kept = ArrayObject(ref for ref in annots if stays(ref))
    if kept:
        page[NameObject("/Annots")] = kept
    else:
        del page["/Annots"]
    return gone


def _drop_form_fields(writer: PdfWriter, gone: set[int]) -> None:
    """Take removed widgets out of the form's field tree, which would
    otherwise keep them -- and the values typed into them -- in the file.
    A field left with no widgets goes too."""
    form = _resolve(writer._root_object.get("/AcroForm"))
    if not form or not gone:
        return

    def prune(refs) -> ArrayObject:
        kept = ArrayObject()
        for ref in refs or []:
            field = _resolve(ref)
            if id(field) in gone:
                continue
            kids = _resolve(field.get("/Kids")) if hasattr(field, "get") else None
            if kids:
                remaining = prune(kids)
                if not remaining:
                    continue
                field[NameObject("/Kids")] = remaining
            kept.append(ref)
        return kept

    form[NameObject("/Fields")] = prune(_resolve(form.get("/Fields")))


def _drawn_xobjects(operations, resources, writer, depth: int = 0) -> set[str]:
    """Names of the XObjects these operations draw from `resources` --
    including what's drawn by a form that has no resources of its own (it
    draws from the same ones)."""
    xobjects = _resolve(resources.get("/XObject")) if resources else None
    names: set[str] = set()
    for operands, op in operations:
        if op != b"Do" or not operands:
            continue
        name = str(operands[0])
        if name in names:
            continue
        names.add(name)
        form = _resolve(xobjects.get(name)) if xobjects else None
        if (
            isinstance(form, StreamObject) and _name(form.get("/Subtype")) == "Form"
            and "/Resources" not in form and depth < 8
        ):
            ops = ContentStream(form, writer).operations
            names |= _drawn_xobjects(ops, resources, writer, depth + 1)
    return names


def _prune_xobjects(owner, operations, writer, depth: int = 0, seen=None) -> None:
    """Drop the XObjects `owner` (a page, or a form with its own resources)
    lists but no longer draws. A redacted form or image is drawn from an
    edited copy; its original would otherwise stay in the file, reachable
    through the resources. Resource dictionaries can be shared, so a pruned
    one is a copy."""
    seen = set() if seen is None else seen
    resources = _resolve(owner.get("/Resources"))
    xobjects = _resolve(resources.get("/XObject")) if resources else None
    if not xobjects or id(owner) in seen or depth > 8:
        return
    seen.add(id(owner))
    used = _drawn_xobjects(operations, resources, writer)
    kept = DictionaryObject({NameObject(k): xobjects.raw_get(k) for k in xobjects if k in used})
    if len(kept) != len(xobjects):
        pruned = DictionaryObject(resources.items())
        pruned[NameObject("/XObject")] = kept
        owner[NameObject("/Resources")] = pruned
    for name in kept:
        form = _resolve(kept.raw_get(name))
        if isinstance(form, StreamObject) and _name(form.get("/Subtype")) == "Form" and "/Resources" in form:
            _prune_xobjects(form, ContentStream(form, writer).operations, writer, depth + 1, seen)


def _strip_structure_text(writer: PdfWriter, pages: list) -> None:
    """Remove /ActualText, /Alt and /E from the structure elements (tagged
    PDF) with content on any of `pages` -- and from their ancestors, whose
    text may sum up their children's."""
    tree = _resolve(writer._root_object.get("/StructTreeRoot"))
    if not isinstance(tree, DictionaryObject):
        return
    targets = {id(_resolve(p)) for p in pages}
    seen: dict[int, bool] = {}

    def on_target(page_ref) -> bool:
        # Content whose page isn't known could be on one of them
        return page_ref is None or id(_resolve(page_ref)) in targets

    def visit(node, page_ref, depth: int) -> bool:
        """Whether node has content on a target page (stripping it if so)."""
        node = _resolve(node)
        if isinstance(node, (int, float)):  # a marked-content id on page_ref
            return on_target(page_ref)
        if isinstance(node, ArrayObject):
            return any([visit(kid, page_ref, depth) for kid in node])
        if not isinstance(node, DictionaryObject):
            return False
        if id(node) in seen:
            return seen[id(node)]
        seen[id(node)] = False  # (a cycle doesn't count)
        own_page = node.get("/Pg")
        if own_page is not None:
            page_ref = own_page
        if _name(node.get("/Type")) in ("MCR", "OBJR"):
            touches = on_target(page_ref)
        elif depth > 64:
            touches = True  # too deep to follow: strip it to be safe
        else:
            # (the kids are always walked: they're cleaned too)
            kids = node.get("/K")
            touches = kids is not None and visit(kids, page_ref, depth + 1)
            touches = touches or (own_page is not None and on_target(own_page))
            if touches:
                for key in _REPLACEMENT_TEXT_KEYS:
                    if key in node:
                        del node[key]
        seen[id(node)] = touches
        return touches

    visit(tree.get("/K"), None, 0)


def _fill_content(areas: list[_Region], to_user, fill: tuple) -> bytes:
    def n(v: float) -> str:
        s = f"{v:.4f}".rstrip("0").rstrip(".")
        return "0" if s in ("", "-0") else s

    parts = [f"q {n(fill[0])} {n(fill[1])} {n(fill[2])} rg"]
    for area in areas:
        points = [_apply(to_user, x, y) for x, y in area.corners()]
        (x0, y0), *rest = points
        parts.append(f"{n(x0)} {n(y0)} m " + " ".join(f"{n(x)} {n(y)} l" for x, y in rest) + " h f")
    parts.append("Q")
    return "\n".join(parts).encode("ascii")


def _reachable(writer: PdfWriter) -> set[int]:
    """Numbers of the writer's objects the trailer reaches -- through the
    catalog (pages, forms, outlines, ...), the info dictionary and the
    encryption dictionary."""
    info = writer._info
    encrypt = getattr(writer, "_encrypt_entry", None)
    # The file ID: pypdf 7.2 renamed its private _ID to _file_identifiers
    file_id = writer._file_identifiers if hasattr(writer, "_file_identifiers") else writer._ID
    stack = [
        writer._root_object.indirect_reference,
        file_id,
        info.indirect_reference if info is not None else None,
        encrypt.indirect_reference if encrypt is not None else None,
    ]
    seen: set[int] = set()
    while stack:
        obj = stack.pop()
        if isinstance(obj, IndirectObject):
            if obj.pdf is not writer or obj.idnum in seen or not 0 < obj.idnum <= len(writer._objects):
                continue
            seen.add(obj.idnum)
            obj = writer._objects[obj.idnum - 1]
        if isinstance(obj, DictionaryObject):  # streams too
            stack.extend(obj.values())
        elif isinstance(obj, ArrayObject):
            stack.extend(obj)
    return seen


def _without_unused_objects(writer: PdfWriter, remove_metadata: bool) -> bytes:
    """Write the document out with only what the trailer still reaches. A
    writer keeps every object it was given, so the old content of a
    redacted page (or an image's unredacted original) would otherwise
    still be in the file. Everything else is dropped before the one write
    -- the same file as writing it, reading it back and copying out what
    its catalog reaches, at a third of the work."""
    if remove_metadata:
        writer.metadata = None
        root = writer._root_object
        if "/Metadata" in root:
            del root["/Metadata"]
    reachable = _reachable(writer)
    for i in range(len(writer._objects)):
        if i + 1 not in reachable:
            writer._objects[i] = None
    out = BytesIO()
    writer.write(out)
    return out.getvalue()


def apply_redactions(
    pdf_data: bytes,
    areas_by_page: dict[int, list[dict]],
    fill_color: str = "#000000",
    remove_metadata: bool = False,
) -> tuple[bytes, int]:
    """Redact the areas (annotation-like boxes, by one-based page number)
    out of the PDF. Returns the new PDF and how many images had to be
    removed whole because their pixels couldn't be edited. DamagedPageError
    if a page's content can't be read: no copy is made."""
    reader = PdfReader(BytesIO(pdf_data))
    writer = PdfWriter(clone_from=reader)
    fill = _rgb(fill_color)
    removed_images = 0
    removed_annots: set[int] = set()
    redacted_pages = []
    for page_number, boxes in sorted(areas_by_page.items()):
        if not 1 <= page_number <= len(writer.pages):
            raise IndexError(page_number)
        areas = [_Region(b) for b in boxes]
        if not areas:
            continue
        page = writer.pages[page_number - 1]
        redacted_pages.append(page)
        view = page_view(page)
        to_view = invert(view.to_user)
        redactor = _Redactor(areas, to_view, writer, fill)
        try:
            new_ops = rewrite_page(page, redactor)
        except UNREADABLE_STREAM as exc:
            raise DamagedPageError(page_number) from exc
        if new_ops is not None:
            _prune_xobjects(page, new_ops, writer)
        removed_images += redactor.removed_images
        removed_annots |= _drop_annotations(page, areas, to_view)
        if "/Thumb" in page:
            del page["/Thumb"]  # a picture of the page as it was
        append_content(page, _fill_content(areas, view.to_user, fill))
    _drop_form_fields(writer, removed_annots)
    _strip_structure_text(writer, redacted_pages)
    if remove_metadata:
        writer.metadata = None
    return _without_unused_objects(writer, remove_metadata), removed_images
