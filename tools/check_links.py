#!/usr/bin/env python3
"""Pre-push check for the static site.

Verifies that every local href/src/poster in the HTML, every url() in the CSS,
every <loc> in sitemap.xml and every thinkai.team link in llms.txt resolves to a
file in this repo, and lists assets that no page references.

Usage (from the repo root):  python3 tools/check_links.py
Exit code 1 if anything is broken. No dependencies beyond the standard library.
"""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SITE = 'https://www.thinkai.team'
SKIP_DIRS = {'.git', 'node_modules', '.claude', 'tools'}


class RefParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs = []

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if not value:
                continue
            if key in ('href', 'src', 'poster'):
                self.refs.append(value)
            elif key == 'content' and (value.startswith('/') or value.startswith(SITE)):
                self.refs.append(value)  # og:image, twitter:image


def resolve(ref, base_file):
    """Return the local path a reference points at, or None if it is external."""
    ref = ref.split('#')[0].split('?')[0]
    if not ref or ref.startswith(('mailto:', 'tel:', 'javascript:', 'data:', '%23')):
        return None
    if ref.startswith(SITE):
        ref = ref[len(SITE):] or '/'
    elif re.match(r'^[a-z][a-z0-9+.-]*:', ref) or ref.startswith('//'):
        return None
    if ref.startswith('/'):
        target = os.path.join(ROOT, ref.lstrip('/'))
    else:
        target = os.path.join(os.path.dirname(base_file), ref)
    target = os.path.normpath(target)
    if os.path.isdir(target):
        target = os.path.join(target, 'index.html')
    return target


def main():
    html_files, css_files, all_files = [], [], []
    for folder, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            path = os.path.join(folder, name)
            all_files.append(path)
            if name.endswith('.html'):
                html_files.append(path)
            elif name.endswith('.css'):
                css_files.append(path)

    broken, used = [], set()

    def check(ref, base_file):
        target = resolve(ref, base_file)
        if target is None:
            return
        if os.path.exists(target):
            used.add(target)
        else:
            broken.append((os.path.relpath(base_file, ROOT), ref))

    for path in html_files:
        parser = RefParser()
        with open(path, encoding='utf-8', errors='replace') as fh:
            parser.feed(fh.read())
        for ref in parser.refs:
            check(ref, path)

    for path in css_files:
        with open(path, encoding='utf-8') as fh:
            for ref in re.findall(r'url\(\s*["\']?([^"\')]+)', fh.read()):
                check(ref, path)

    sitemap = os.path.join(ROOT, 'sitemap.xml')
    if os.path.exists(sitemap):
        with open(sitemap, encoding='utf-8') as fh:
            for loc in re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', fh.read()):
                check(loc, sitemap)

    llms = os.path.join(ROOT, 'llms.txt')
    if os.path.exists(llms):
        with open(llms, encoding='utf-8') as fh:
            for url in re.findall(r'\((' + re.escape(SITE) + r'[^)]*)\)', fh.read()):
                check(url, llms)

    assets_root = os.path.join(ROOT, 'assets')
    unused = sorted(
        os.path.relpath(f, ROOT) for f in all_files
        if f.startswith(assets_root) and f not in used and not f.endswith('.DS_Store')
    )

    print(f'html files checked: {len(html_files)}')
    print(f'broken local references: {len(broken)}')
    for where, ref in broken:
        print(f'  BROKEN  {where}  ->  {ref}')
    print(f'assets not referenced by any page: {len(unused)}')
    for item in unused:
        print(f'  UNUSED  {item}')
    return 1 if broken else 0


if __name__ == '__main__':
    sys.exit(main())
