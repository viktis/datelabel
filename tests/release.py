# SPDX-License-Identifier: CC-BY-NC-SA-4.0
"""Validate the public source tree. Add --zip to write a local draft."""
import argparse
import hashlib
from pathlib import Path
import re
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = '''
.env.example .dockerignore .gitignore Dockerfile compose.public.yaml
app.py label.py usb_sink.py index.html datelabel.svg manifest.webmanifest icon-180.png icon-192.png icon-512.png LICENSE NOTICES.md
README.md README.ru.md API.md OPERATIONS.md CHANGELOG.md CONTRIBUTING.md SECURITY.md
docs/social-preview.html docs/images/printer.jpg docs/images/prepared.jpg docs/images/opened.jpg
tests/check.sh tests/screens.py tests/smoke.py tests/release.py
.github/workflows/checks.yml .github/pull_request_template.md
.github/ISSUE_TEMPLATE/bug.md .github/ISSUE_TEMPLATE/feature.md
'''.split()


SCREENS = [f'docs/images/{lang}-{view}.png' for lang in ('en', 'ru') for view in ('quick', 'editor')]


def screenshot_url(lang, view):
    name = f"docs/images/{lang}-{view}.png"
    digest = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()[:12]
    return f"{name}?v={digest}"


def refresh():
    for name in SCREENS:
        data = (ROOT / 'dist/screens' / Path(name).name).read_bytes()
        if not data.startswith(bytes.fromhex('89504e470d0a1a0a')):
            raise SystemExit(f'Invalid screenshot: {name}')
        (ROOT / name).write_bytes(data)
    for lang, filename, quick, editor in [
        ('en', 'README.md', 'One-tap printing', 'Custom label with preview'),
        ('ru', 'README.ru.md', 'Печать в одно нажатие', 'Своя этикетка с предпросмотром'),
    ]:
        path = ROOT / filename
        start, end = '<!-- mobile:start -->', '<!-- mobile:end -->'
        before, rest = path.read_text().split(start)
        _, after = rest.split(end)
        block = f'''<p align="center">
  <img src="{screenshot_url(lang, 'quick')}" width="42%" alt="{quick}">
  <img src="{screenshot_url(lang, 'editor')}" width="42%" alt="{editor}">
</p>'''
        path.write_text(before + start + chr(10) + block + chr(10) + end + after)


def check():
    if any((ROOT / n).exists() for n in SCREENS):
        PUBLIC.extend(SCREENS)
    files = {}
    for name in PUBLIC:
        path = ROOT / name
        if path.resolve() != path or not path.is_file():
            raise SystemExit(f'Missing or linked file: {name}')
        files[name] = path.read_bytes()
        if name.endswith('.md'):
            links = re.findall(r'\]\(([^)]+)\)', files[name].decode())
            links += re.findall(r'<img [^>]*src="([^"]+)"', files[name].decode())
            for link in links:
                target = link.split('#')[0].split('?')[0]
                if not target or target.startswith(('https://', 'http://')):
                    continue
                if str((path.parent / target).resolve().relative_to(ROOT)) not in PUBLIC:
                    raise SystemExit(f'{name}: unpublished link {link}')
    version = re.search(rb'FastAPI\(.*?version="([0-9.]+(?:-beta\.[0-9]+)?)"', files['app.py'])[1].decode()
    if f'## {version} '.encode() not in files['CHANGELOG.md']:
        raise SystemExit('Version missing from changelog')
    print(f'DateLabel {version}: {len(files)} source files checked')
    return version, files


def archive(version, files):
    out = ROOT / 'dist'
    out.mkdir(exist_ok=True)
    path = out / f'datelabel-{version}-source-draft.zip'
    with ZipFile(path, 'w', ZIP_DEFLATED) as z:
        for name, data in files.items():
            z.writestr(name, data)
    with ZipFile(path) as z:
        if z.namelist() != list(files) or any(z.read(n) != b for n, b in files.items()):
            raise SystemExit('Source archive mismatch')
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    path.with_suffix('.zip.sha256').write_text(f'{digest}  {path.name}\n')
    print(path.name, digest)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--zip', action='store_true')
    parser.add_argument('--screens', action='store_true')
    args = parser.parse_args()
    if args.screens:
        refresh()
    version, files = check()
    if args.zip:
        archive(version, files)
