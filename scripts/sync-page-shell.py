"""Generate the shared header and footer for the static site."""
from html import escape
from pathlib import Path
import re
import argparse
import json


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'src'
CONFIG = json.loads((ROOT / 'config/lessons.json').read_text(encoding='utf-8'))
LESSONS = CONFIG['lessons']
RELATED = CONFIG['related']
QUIZ_HINTS = CONFIG['quiz_hints']
PAGES = {path.stem: path for path in SOURCE.rglob('*.html')}
CHECK = False
CHANGED = []

ASSETS = '<link rel="stylesheet" href="site-shell.css">\n<script src="site-shell.js" defer></script>\n'


def update(page, icon, name, brand_url, links, hint, current, layout):
    path = PAGES[page]
    original = path.read_text(encoding='utf-8')
    html = original
    html = re.sub(r'(<body\b)(?: data-site-layout="[^"]*")?', rf'\1 data-site-layout="{layout}"', html, count=1)
    nav = []
    for url, title in links:
        active = ' aria-current="page"' if url == current else ''
        nav.append(f'    <a href="{escape(url)}"{active}>{escape(title)}</a>')
    navigation = '\n'.join(nav)
    header = f'''<header class="site-header">
  <a class="site-brand" href="{escape(brand_url)}"><span class="site-logo" aria-hidden="true">{icon}</span><span class="site-brand-name">{escape(name)}</span><span class="site-brand-sub">數學探索室</span></a>
  <nav class="site-nav" aria-label="頁面導覽">
{navigation}
  </nav>
  <button class="site-fullscreen" type="button" hidden><span aria-hidden="true">⛶</span> <span class="site-fullscreen-text">全螢幕</span></button>
</header>'''
    footer = f'''<footer class="site-footer">
  <span>小小數學所 · 把抽象的數學，變成看得見的發現。</span>
  <span>{escape(hint)}</span>
</footer>'''
    html, header_count = re.subn(r'<header\b[^>]*>.*?</header>', lambda _: header, html, flags=re.S)
    html, footer_count = re.subn(r'\s*<footer\b[^>]*>.*?</footer>\s*', '', html, flags=re.S)
    assert header_count == footer_count == 1, path
    assert html.count('</main>') == 1, path
    html = html.replace('</main>', f'</main>\n{footer}\n')
    if ASSETS not in html:
        html = html.replace('</head>', ASSETS + '</head>')
    if html != original:
        CHANGED.append(str(path.relative_to(ROOT)))
        if not CHECK:
            with path.open('w', encoding='utf-8', newline='\n') as output:
                output.write(html)


def main():
    global CHECK
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Report stale page shells without writing')
    CHECK = parser.parse_args().check
    update('index', '＋', '小小數學所', './', [('./', '數學入口'), ('#grades', '找我的年級')],
           '國小一年級 — 六年級', './', 'portal')
    for slug, icon, name, nav_name, grade, hint, quiz in LESSONS:
        lesson_url = f'{slug}.html'
        links = [(f'./#grade-{grade}', '數學入口'), (lesson_url, nav_name)]
        if quiz:
            links.append((f'{quiz}.html', '隨機練習'))
        if slug in RELATED:
            links.append(RELATED[slug])
        update(slug, icon, name, lesson_url, links, hint, lesson_url, 'lesson')
        if quiz:
            quiz_hint = QUIZ_HINTS.get(quiz, '每一次練習，都是新的發現。')
            update(quiz, icon, name, lesson_url, links, quiz_hint, f'{quiz}.html', 'quiz')

    if CHECK and CHANGED:
        raise SystemExit('Page shells need updating: ' + ', '.join(CHANGED))
    print(f'Checked {len(PAGES)} page shells; {len(CHANGED)} changes' + (' needed.' if CHECK else ' written.'))


if __name__ == '__main__':
    main()
