#!/usr/bin/env python3
"""Update canonical, sharing, structured data and sitemap URLs before hosting."""
from pathlib import Path
from urllib.parse import urlsplit
import re
import sys

def main():
    root = Path(__file__).resolve().parent
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python configure_domain.py https://your-domain.com')
    base = sys.argv[1].strip().rstrip('/')
    parsed = urlsplit(base)
    if parsed.scheme != 'https' or not parsed.netloc or parsed.username or parsed.password or parsed.query or parsed.fragment or any(c.isspace() for c in base):
        raise SystemExit('Please enter the final public HTTPS site URL, without query or fragment.')
    home = root / 'index.html'
    if not home.exists():
        raise SystemExit('Keep this script beside index.html in the extracted website folder.')
    found = re.search(r'<link rel="canonical" href="([^"]+)"', home.read_text(encoding='utf-8'))
    if not found:
        raise SystemExit('Could not identify the existing canonical URL. No files were changed.')
    old_base = found.group(1).rstrip('/')
    updates = []
    for path in root.rglob('*'):
        if path.is_file() and path.suffix in {'.html', '.xml', '.txt', '.vcf'}:
            original = path.read_bytes()
            updated = original.replace(old_base.encode(), base.encode())
            if updated != original:
                updates.append((path, updated))
    for path, data in updates:
        path.write_bytes(data)
    print(f'Updated {len(updates)} files. Site base URL: {base}/')
    print('Upload the complete folder, then submit sitemap.xml in Google Search Console.')

if __name__ == '__main__':
    main()
