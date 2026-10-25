#!/usr/bin/env python3
"""Check local course links and bind deliverables to a separate SHA256 receipt."""
import datetime
import hashlib
import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs = []
    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if k in ('href', 'src', 'poster') and v:
                self.refs.append(v)

def main():
    folders = [ROOT / 'guide', ROOT / 'deliverables/lessons', ROOT / 'deliverables/course']
    pages = [ROOT / 'index.html'] + sorted(p for d in folders for p in d.rglob('*.html') if 'qa' not in p.parts)
    errors, checked = [], 0
    for page in pages:
        parser = Links()
        parser.feed(page.read_text())
        for ref in parser.refs:
            uri = urlsplit(ref)
            if uri.scheme or uri.netloc or not uri.path:
                continue
            checked += 1
            target = (page.parent / unquote(uri.path)).resolve()
            if not target.exists():
                errors.append({'page': str(page.relative_to(ROOT)), 'reference': ref})
    manifests = []
    for d in sorted((ROOT / 'deliverables/lessons').iterdir()):
        if not d.is_dir():
            continue
        manifest = json.loads((d / 'bundle-manifest.json').read_text())
        source = ROOT / 'deliverables/source-pages' / d.name / 'explorer.html'
        expected = hashlib.sha256(source.read_bytes()).hexdigest()
        # The format exporter records the original interactive page's content hash.
        if manifest.get('sourceSha256') != expected:
            errors.append({'lesson': d.name, 'error': 'bundle source hash mismatch'})
        manifests.append({'lesson': d.name, 'sourceSha256': expected})
    files = []
    for d in [ROOT / 'src', ROOT / 'sources', ROOT / 'guide', ROOT / 'deliverables', ROOT / 'videos']:
        for p in sorted(d.rglob('*')):
            if p.is_file() and 'qa' not in p.parts:
                files.append({'path': str(p.relative_to(ROOT)), 'bytes': p.stat().st_size,
                              'sha256': hashlib.sha256(p.read_bytes()).hexdigest()})
    receipt = {'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
               'localReferencesChecked': checked, 'errors': errors, 'lessonCount': len(manifests),
               'sourceBindings': manifests, 'files': files,
               'receiptOutsideInventoriedTrees': True}
    (ROOT / 'evidence/final-inventory.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({'localReferencesChecked': checked, 'errors': errors,
                      'lessons': len(manifests), 'hashedFiles': len(files)}))
    return int(bool(errors) or len(manifests) != 20)

if __name__ == '__main__':
    raise SystemExit(main())
