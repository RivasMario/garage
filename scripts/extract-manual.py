#!/usr/bin/env python3
"""Extract torque specs, fluid capacities, fuse/bulb/ground info, and a wiring
diagram index from a local folder of vehicle service manuals (PDF, TXT, MD, ZIP).

Output is meant for your private vehicle Notes folder (never commit copyrighted
manual excerpts into git).

Usage:
    python scripts/extract-manual.py PATH_TO_MANUALS --out OUT.md [--title "1994 Plymouth Voyager"]
    python scripts/extract-manual.py PATH_TO_MANUALS --out OUT.md --max 120
"""
import argparse
import io
import logging
import os
import re
import sys
import zipfile
from collections import OrderedDict

try:
    from pypdf import PdfReader
    logging.getLogger('pypdf').setLevel(logging.ERROR)
except ImportError:
    PdfReader = None

TEXT_EXTS = {'.txt', '.md', '.csv', '.log'}
IMG_EXTS = {'.png', '.jpg', '.jpeg', '.webp', '.tif', '.tiff', '.bmp', '.gif'}
SKIP_DIRS = {'.git', '__pycache__', 'node_modules'}

RE_TORQUE = re.compile(
    r'(\d+(?:\.\d+)?(?:\s*[-–to]+\s*\d+(?:\.\d+)?)?\s*(?:ft\.?-?\s*lbs?\.?|lb\.?-?\s*ft|in\.?-?\s*lbs?\.?|lb\.?-?\s*in|n[·.\s-]*m\b))',
    re.I,
)
RE_FLUID = re.compile(
    r'\b(?:capacity|capacities|crankcase|coolant|antifreeze|dexron|atf|mercon|toyota\s+ws|'
    r'dot\s*[345]|gl-?[45]|r-?134a|r-?12|sae\s*\d+w-?\d+|0w-?20|5w-?30|10w-?30|80w-?90|75w-?90|'
    r'\d+(?:\.\d+)?\s*(?:qts?\.?|quarts?|liters?|litres?|gals?\.?|gallons?|pints?|oz\.?))\b',
    re.I,
)
RE_ELEC = re.compile(
    r'\b(?:fuse\s*#?\d+|fuse\s+block|fusible\s+link|relay|ground\s+g\d+|g[1-4]\d{2}\b|'
    r'splice\s+s\d+|s[1-4]\d{2}\b|900[4567]\b|3157\w*\b|3057\b|1157\b|194\b|h[147]\b|bulb\s+chart|'
    r'\d+\s*amp(?:s|ere)?\b|\d+a\s+fuse)\b',
    re.I,
)
RE_WIRING = re.compile(
    r'\b(?:wiring\s+diagram|electrical\s+diagram|schematic|fig\.?\s*\d+|harness|pinout|'
    r'connector\s+(?:view|face|c\d+)|circuit\s+\d+|ground\s+distribution|power\s+distribution)\b',
    re.I,
)


def clean_line(line):
    return re.sub(r'\s+', ' ', line).strip()


def record(bucket, key, line, limit):
    if len(bucket) >= limit:
        return
    norm = line.lower()
    if norm not in bucket:
        bucket[norm] = (key, line)


def scan_text(label, text, buckets, limit):
    wiring_hit = False
    for raw in text.splitlines():
        line = clean_line(raw)
        if len(line) < 6 or len(line) > 220:
            continue
        if RE_TORQUE.search(line):
            record(buckets['torque'], label, line, limit)
        if RE_FLUID.search(line):
            record(buckets['fluid'], label, line, limit)
        if RE_ELEC.search(line):
            record(buckets['elec'], label, line, limit)
        if RE_WIRING.search(line):
            wiring_hit = True
            record(buckets['wiring'], label, line, limit)
    return wiring_hit


def scan_pdf_bytes(rel_name, data, inventory, scanned_pdfs, buckets, limit):
    if PdfReader is None:
        inventory.append((rel_name, 'PDF (install pypdf to extract text)'))
        return
    try:
        reader = PdfReader(io.BytesIO(data))
    except Exception as exc:
        inventory.append((rel_name, f'PDF unreadable ({exc})'))
        return
    total_pages = len(reader.pages)
    text_pages = 0
    wiring_pages = []
    for idx, page in enumerate(reader.pages, 1):
        try:
            txt = page.extract_text() or ''
        except Exception:
            txt = ''
        if len(txt.strip()) >= 25:
            text_pages += 1
            if scan_text(f'{rel_name} p.{idx}', txt, buckets, limit):
                wiring_pages.append(idx)
    status = f'PDF, {total_pages} pages ({text_pages} with text)'
    if wiring_pages:
        sample = ', '.join(str(p) for p in wiring_pages[:15])
        if len(wiring_pages) > 15:
            sample += f', ... ({len(wiring_pages)} total)'
        status += f'; wiring hits on p. {sample}'
    inventory.append((rel_name, status))
    if total_pages > 0 and text_pages == 0:
        scanned_pdfs.append((rel_name, total_pages))


def walk_source(src, inventory, scanned_pdfs, images, buckets, limit):
    if os.path.isfile(src):
        entries = [(os.path.basename(src), src)]
    else:
        entries = []
        for root, dirs, files in os.walk(src):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
            for fname in sorted(files):
                full = os.path.join(root, fname)
                rel = os.path.relpath(full, src).replace('\\', '/')
                entries.append((rel, full))

    for rel, full in entries:
        ext = os.path.splitext(rel)[1].lower()
        if ext == '.pdf':
            with open(full, 'rb') as fh:
                scan_pdf_bytes(rel, fh.read(), inventory, scanned_pdfs, buckets, limit)
        elif ext in TEXT_EXTS:
            try:
                txt = open(full, 'r', encoding='utf-8', errors='replace').read()
            except Exception as exc:
                inventory.append((rel, f'text unreadable ({exc})'))
                continue
            inventory.append((rel, f'text ({len(txt.splitlines())} lines)'))
            scan_text(rel, txt, buckets, limit)
        elif ext in IMG_EXTS:
            images.append(rel)
        elif ext == '.zip':
            try:
                with zipfile.ZipFile(full) as zf:
                    names = [n for n in sorted(zf.namelist()) if not n.endswith('/')]
                    inventory.append((rel, f'zip ({len(names)} files)'))
                    for inner in names:
                        iext = os.path.splitext(inner)[1].lower()
                        tag = f'{rel}!{inner}'
                        if iext == '.pdf':
                            scan_pdf_bytes(tag, zf.read(inner), inventory, scanned_pdfs, buckets, limit)
                        elif iext in TEXT_EXTS:
                            txt = zf.read(inner).decode('utf-8', errors='replace')
                            scan_text(tag, txt, buckets, limit)
                        elif iext in IMG_EXTS:
                            images.append(tag)
            except Exception as exc:
                inventory.append((rel, f'zip unreadable ({exc})'))


def format_report(title, inventory, scanned_pdfs, images, buckets):
    lines = [
        f'# Manual Extract: {title}',
        '',
        '> Private working reference generated by `scripts/extract-manual.py`.',
        '> Keep this file in your local Notes / Google Drive folder — never commit copyrighted manual text to git.',
        '',
        '## 1. Source Inventory',
        '',
    ]
    if inventory:
        for name, desc in inventory:
            lines.append(f'- `{name}` — {desc}')
    else:
        lines.append('- No PDF, text, or zip manual files found.')

    if scanned_pdfs:
        lines += [
            '',
            '## 2. Image-Only / Scanned PDFs (inspect visually with page images)',
            '',
        ]
        for name, pages in scanned_pdfs:
            lines.append(f'- `{name}` ({pages} pages — no embedded text; read visually for diagrams/torques)')

    if images:
        lines += ['', '## 3. Diagram & Photo Files', '']
        for name in images[:150]:
            lines.append(f'- `{name}`')
        if len(images) > 150:
            lines.append(f'- ... and {len(images) - 150} more image files')

    sections = [
        ('4. Torque Specs Found', 'torque'),
        ('5. Fluid Capacities & Grades', 'fluid'),
        ('6. Fuses, Relays, Grounds & Bulbs', 'elec'),
        ('7. Wiring Diagram & Harness References', 'wiring'),
    ]
    for heading, key in sections:
        lines += ['', f'## {heading}', '']
        items = list(buckets[key].values())
        if not items:
            lines.append('- None extracted from embedded text (check scanned PDFs or diagram images above).')
        else:
            for src_label, text in items:
                lines.append(f'- **[{src_label}]** {text}')
    lines.append('')
    return '\n'.join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('source', help='Folder or single file containing vehicle manuals/diagrams')
    ap.add_argument('--out', required=True, help='Output markdown file path (put in private Notes/ folder)')
    ap.add_argument('--title', default='', help='Vehicle title for the heading')
    ap.add_argument('--max', type=int, default=120, help='Max unique hits per section (default: 120)')
    args = ap.parse_args()

    src = os.path.abspath(args.source)
    if not os.path.exists(src):
        sys.exit(f'Source not found: {src}')
    title = args.title or os.path.basename(src.rstrip('/\\'))

    inventory, scanned_pdfs, images = [], [], []
    buckets = {k: OrderedDict() for k in ('torque', 'fluid', 'elec', 'wiring')}
    walk_source(src, inventory, scanned_pdfs, images, buckets, args.max)

    report = format_report(title, inventory, scanned_pdfs, images, buckets)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, 'w', encoding='utf-8') as fh:
        fh.write(report)
    print(
        f'Wrote {args.out}: {len(inventory)} sources, {len(scanned_pdfs)} scanned PDFs, '
        f'{len(images)} images, {len(buckets["torque"])} torque hits, '
        f'{len(buckets["fluid"])} fluid hits, {len(buckets["elec"])} electrical hits, '
        f'{len(buckets["wiring"])} wiring hits'
    )


if __name__ == '__main__':
    main()
