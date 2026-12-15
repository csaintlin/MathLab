"""Build the structured source tree into the existing, flat public URLs."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import argparse
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'src'
OUTPUT = ROOT / 'dist'


def source_files():
    files = {}
    for path in sorted(SOURCE.rglob('*')):
        if not path.is_file():
            continue
        if path.is_symlink() or not path.resolve().is_relative_to(SOURCE.resolve()):
            raise ValueError(f'Unsupported source link: {path}')
        if path.name in files:
            raise ValueError(f'Duplicate public filename: {files[path.name]} and {path}')
        files[path.name] = path
    if 'index.html' not in files:
        raise ValueError('Missing src/portal/index.html')
    return files


class References(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ('href', 'src') and value:
                self.links.append(value)


def check_links(files):
    count = 0
    for name, path in files.items():
        if path.suffix not in ('.html', '.js', '.css'):
            continue
        content = path.read_text(encoding='utf-8')
        links = []
        if path.suffix == '.html':
            parser = References()
            parser.feed(content)
            links = parser.links
            count += 1
        elif path.suffix == '.js':
            links = re.findall(r'(?:from\s*|import\s*\(?\s*)[\"\'](\.[^\"\']+)[\"\']', content)
        elif path.suffix == '.css':
            links = re.findall(r'url\([\"\']?([^\)\"\']+)', content)
        for link in links:
            parsed = urlsplit(link)
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            target = unquote(parsed.path)
            if target in ('.', './'):
                target = 'index.html'
            target = target.removeprefix('./')
            if target not in files:
                raise ValueError(f'{name}: missing local reference {link}')
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Validate source and output without writing files')
    args = parser.parse_args()
    files = source_files()
    pages = check_links(files)
    if OUTPUT.is_symlink() or OUTPUT.resolve() != ROOT / 'dist':
        raise ValueError('dist must be a regular directory within the project')
    if OUTPUT.exists() and any(path.is_symlink() or path.is_dir() for path in OUTPUT.iterdir()):
        raise ValueError('dist must contain only regular generated files')
    if args.check:
        actual = {p.name for p in OUTPUT.iterdir() if p.is_file()} if OUTPUT.exists() else set()
        if actual != set(files):
            raise ValueError('dist file list differs from src; run the build first')
        for name, path in files.items():
            if (OUTPUT / name).read_bytes() != path.read_bytes():
                raise ValueError(f'dist/{name} is out of date; run the build first')
        print(f'Checked {pages} pages and {len(files)} files; local links and build output are valid.')
    else:
        OUTPUT.mkdir(exist_ok=True)
        # Only remove stale generated files directly in this known output directory.
        for path in OUTPUT.iterdir():
            if path.is_file() and path.name not in files:
                path.unlink()
        for name, path in files.items():
            shutil.copyfile(path, OUTPUT / name)
        print(f'Built {pages} pages and {len(files)} files in dist/.')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError) as error:
        sys.exit(str(error))
