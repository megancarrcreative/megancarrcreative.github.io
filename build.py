#!/usr/bin/env python3
"""Builds the portfolio site into _site/.

    python3 build.py            build once
    python3 build.py --serve    build, then preview at http://localhost:8000

Content lives in content/:
  site.json        logo, menu, social links, and the gallery pages (Ads, Fun)
  pages/<slug>.html  one file per project page; first line is a comment holding
                   the page settings as JSON, e.g. <!-- {"title": "Take-5"} -->
Images live in assets/images/. Large images get smaller WebP copies (made with
Pillow when it is installed) so pages load fast; the full file is never altered.
"""
import hashlib, html, json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, '_site')
CACHE = os.path.join(ROOT, '.cache', 'images')
SITE_NAME = 'Megan Carr'
VARIANT_WIDTHS = (800, 1600, 2400)

try:
    from PIL import Image
except ImportError:
    Image = None

BACK_TO_TOP_SVG = ('<svg viewBox="0 0 26 26" aria-hidden="true"><path d="M13.8 1.3 21.6 9c.3.3.3.9 0 1.2-.3.3-.9.3-1.2 0'
                   'L14.2 5v19.1c0 .5-.4.9-.9.9h-.6c-.5 0-.9-.4-.9-.9V5l-5.7 5.7c-.3.3-.9.3-1.2 0-.3-.3-.3-.9 0-1.2'
                   'l7.7-7.8c.2-.2.5-.3.7-.3h.1c.2 0 .4.1.6.3z"/></svg>')


def read_page(path):
    raw = open(path, encoding='utf-8').read()
    m = re.match(r'\s*<!--\s*(\{.*?\})\s*-->\s*\n?', raw, re.S)
    meta = json.loads(m.group(1)) if m else {}
    return meta, raw[m.end():] if m else raw


# ---------- images ----------
_variant_cache = {}

def variants(src):
    """Return [(url, width)] smaller WebP copies of a local image, plus the original."""
    if src in _variant_cache:
        return _variant_cache[src]
    out = []
    path = os.path.join(ROOT, src.lstrip('/'))
    if Image and os.path.exists(path):
        with Image.open(path) as im:
            w, h = im.size
            for vw in VARIANT_WIDTHS:
                if vw >= w:
                    break
                rel = os.path.splitext(src.lstrip('/'))[0] + f'-{vw}.webp'
                cached = os.path.join(CACHE, rel)
                if not os.path.exists(cached) or os.path.getmtime(cached) < os.path.getmtime(path):
                    os.makedirs(os.path.dirname(cached), exist_ok=True)
                    small = im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB')
                    small = small.resize((vw, round(h * vw / w)), Image.LANCZOS)
                    small.save(cached, 'WEBP', quality=86, method=6)
                dest = os.path.join(OUT, rel)
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                shutil.copy2(cached, dest)
                out.append(('/' + rel, vw))
            out.append((src, w))
    _variant_cache[src] = out
    return out


def responsive(markup):
    """Add srcset to local <img> tags and point the lightbox at a web-sized copy."""
    def fix(m):
        tag = m.group(0)
        src = re.search(r'\ssrc="(/assets/images/[^"]+)"', tag)
        if not src or 'srcset=' in tag:
            return tag
        vs = variants(src.group(1))
        if len(vs) < 2:
            return tag
        srcset = ', '.join(f'{u} {w}w' for u, w in vs)
        # lightbox: the original if it is web-sized, otherwise the 2400px copy
        full = next(u for u, w in reversed(vs) if w <= VARIANT_WIDTHS[-1] or u == vs[0][0])
        tag = tag.replace(src.group(0), f' src="{full}" srcset="{srcset}" sizes="100vw"', 1)
        tag = re.sub(r'data-full="[^"]*"', f'data-full="{full}"', tag)
        return tag
    return re.sub(r'<img\b[^>]*>', fix, markup)


# ---------- page parts ----------
def nav_html(site, current):
    items = []
    for item in site['nav']:
        active = ' class="active"' if item['href'] == current else ''
        items.append(f'<div class="nav-item {item["type"]}-title"><a href="{item["href"]}"{active}>'
                     f'{html.escape(item["label"])}</a></div>')
    return '<nav>\n' + '\n'.join(items) + '\n</nav>'


def asset(path):
    """URL with a version tag, so browsers fetch the new file after each change."""
    data = open(os.path.join(ROOT, path.lstrip('/')), 'rb').read()
    return f'{path}?v={hashlib.md5(data).hexdigest()[:8]}'


def layout(site, slug, title, body, active, extra_css=''):
    nav = nav_html(site, active)
    full_title = f'{SITE_NAME} - {title}' if title else SITE_NAME
    new_tab = ' target="_blank" rel="noopener"'
    social = ''.join(f'<li><a href="{s["href"]}"{"" if s["href"].startswith("mailto:") else new_tab}>'
                     f'{s["svg"]}</a></li>' for s in site['social'])
    style = f'<style>{extra_css}</style>' if extra_css else ''
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full_title)}</title>
<meta property="og:title" content="{html.escape(full_title)}">
<link rel="stylesheet" href="{asset('/assets/css/fonts.css')}">
<link rel="stylesheet" href="{asset('/assets/css/site.css')}">
{style}
</head>
<body class="transition-enabled page-{slug}">
<div class="responsive-nav">
  <div class="close-responsive-click-area"><div class="close-responsive-button"></div></div>
  <div class="nav-container">{nav}</div>
</div>
<div class="site-wrap cfix">
  <div class="site-container">
    <div class="site-content">
      <header class="site-header">
        <div class="logo-container">
          <div class="logo-wrap">
            <div class="logo logo-image">
              <a href="{site["logo_link"]}" class="image-link"><img src="{site["logo"]}" alt="{SITE_NAME}"></a>
            </div>
          </div>
          <div class="hamburger-click-area" aria-label="Menu"><div class="hamburger"><i></i><i></i><i></i></div></div>
        </div>
        <div class="nav-container">{nav}</div>
      </header>
      <main>
{body}
      </main>
      <a class="back-to-top-fixed" href="#" aria-label="Back to top">{BACK_TO_TOP_SVG}</a>
      <footer class="site-footer"><div class="social"><ul>{social}</ul></div></footer>
    </div>
  </div>
</div>
<script src="{asset('/assets/js/site.js')}"></script>
</body>
</html>
'''


def gallery_body(page):
    out = ['<section class="project-covers">']
    for c in page['covers']:
        roll = ''
        has = ''
        if c.get('rollover'):
            roll = f'<div class="cover cover-rollover"><img src="{c["rollover"]}" alt=""></div>'
            has = ' has-rollover'
        out.append(
            f'<a class="project-cover{has}" href="{c["href"]}"><div class="cover-content-container">'
            f'<div class="cover-image-wrap"><div class="cover-image">{roll}'
            f'<div class="cover cover-normal{has}"><img src="{c["image"]}" alt="{html.escape(c["title"])}"></div>'
            f'</div></div><div class="details-wrap"><div class="details"><div class="details-inner">'
            f'<div class="title">{html.escape(c["title"])}</div></div></div></div></div></a>')
    out.append('</section>')
    return '\n'.join(out)


def project_body(content):
    # per-grid spacing saved as data-gap="N" becomes a CSS variable
    def merge_gap(m):
        tag = m.group(0)
        gap = re.search(r'\sdata-gap="(\d+)"', tag)
        tag = tag.replace(gap.group(0), '')
        if ' style="' in tag:
            return tag.replace(' style="', f' style="--gap:{gap.group(1)}px; ', 1)
        return tag[:-1] + f' style="--gap:{gap.group(1)}px">'
    content = re.sub(r'<[^>]*\sdata-gap="\d+"[^>]*>', merge_gap, content)
    return ('<div class="page-container"><section class="page standard-modules">'
            '<div class="page-content"><div class="modules content">'
            f'{content}</div></div></section></div>')


def write(rel, text):
    dest = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, 'w', encoding='utf-8').write(text)


def build():
    site = json.load(open(os.path.join(ROOT, 'content', 'site.json'), encoding='utf-8'))
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(os.path.join(ROOT, 'assets'), os.path.join(OUT, 'assets'))
    if os.path.exists(os.path.join(ROOT, 'CNAME')):
        shutil.copy2(os.path.join(ROOT, 'CNAME'), OUT)

    home = site.get('home', 'advertising')
    count = 0
    for slug, page in site['pages'].items():
        if page['type'] == 'gallery':
            body = gallery_body(page)
            meta = page
        else:
            meta, content = read_page(os.path.join(ROOT, 'content', 'pages', f'{slug}.html'))
            body = project_body(content)
        if meta.get('back_to_top_link'):
            body += ('\n<section class="back-to-top"><a href="#"><span class="arrow">&uarr;</span>'
                     '<span class="preserve-whitespace">Back to Top</span></a></section>')
        body = responsive(body)
        doc = layout(site, slug, meta.get('title', ''), body, f'/{slug}', meta.get('css', ''))
        write(f'{slug}/index.html', doc)
        if slug == home:
            write('index.html', layout(site, slug, '', body, f'/{slug}', meta.get('css', '')))
        count += 1

    # any page file not yet listed in site.json still gets built
    for f in sorted(os.listdir(os.path.join(ROOT, 'content', 'pages'))):
        slug = f[:-5]
        if f.endswith('.html') and slug not in site['pages']:
            meta, content = read_page(os.path.join(ROOT, 'content', 'pages', f))
            write(f'{slug}/index.html', layout(site, slug, meta.get('title', ''), responsive(project_body(content)), f'/{slug}', meta.get('css', '')))
            count += 1

    write('404.html', layout(site, '404', 'Not found',
                             '<div class="page-container"><section class="page standard-modules"><div class="modules content">'
                             '<div class="project-module text"><div class="rich-text"><div>That page doesn’t exist. '
                             '<a href="/">Go to the homepage</a>.</div></div></div></div></section></div>', ''))
    open(os.path.join(OUT, '.nojekyll'), 'w').close()
    print(f'Built {count} pages into _site/' + ('' if Image else ' (Pillow not installed: images not resized)'))


if __name__ == '__main__':
    build()
    if '--serve' in sys.argv:
        import http.server, functools
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=OUT)
        print('Preview: http://localhost:8000  (Ctrl+C to stop)')
        http.server.ThreadingHTTPServer(('127.0.0.1', 8000), handler).serve_forever()
