# Builds the static site: index.html (trainer with every bases/*.txt embedded),
# search/index.html (file search with the same parser), sw.js (offline cache), icons.
# Run: python3 build.py   — then commit the generated files; Vercel serves them as-is.
import hashlib, pathlib, re

d = pathlib.Path(__file__).parent
PWA_HEAD = '''<link rel="manifest" href="/manifest.webmanifest">
<meta name="theme-color" content="#00a862">
<link rel="icon" href="/icons/icon-192.png">
<link rel="apple-touch-icon" href="/icons/apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Сессия">
</head>'''
SW_REG = "<script>if('serviceWorker' in navigator)navigator.serviceWorker.register('/sw.js').catch(()=>{})</script>\n</body>"

def pwa(html):
    assert html.count('</head>') == 1 and html.count('</body>') == 1
    return html.replace('</head>', PWA_HEAD).replace('</body>', SW_REG)

trainer = (d / 'src/trainer.html').read_text(encoding='utf-8')
blocks = ''.join(
    f'<script type="text/plain" id="base-{p.stem}">\n'
    + re.sub('</script', '<\\\\/script', p.read_text(encoding='utf-8-sig'), flags=re.I)
    + '\n</script>\n'
    for p in sorted((d / 'bases').glob('*.txt')))
index = pwa(trainer.replace('<!--DATA-->', blocks))

parse = re.search(r'// Format:.*?\nfunction parse\(txt\)\{.*?\n\}\n', trainer, re.S).group(0)
search = pwa((d / 'src/search.html').read_text(encoding='utf-8').replace('<!--PARSE-->', parse))

(d / 'index.html').write_text(index, encoding='utf-8')
(d / 'search').mkdir(exist_ok=True)
(d / 'search/index.html').write_text(search, encoding='utf-8')

# icons, drawn once
icons = d / 'icons'
icons.mkdir(exist_ok=True)
for name, size in [('icon-192.png', 192), ('icon-512.png', 512), ('apple-touch-icon.png', 180)]:
    if (icons / name).exists():
        continue
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (size, size), '#00a862')
    dr = ImageDraw.Draw(im)
    w = max(4, size // 11)
    dr.line([(size * .27, size * .52), (size * .44, size * .69), (size * .75, size * .33)], fill='white', width=w, joint='curve')
    im.save(icons / name)

# a new version string on every content change makes phones fetch the update
ver = hashlib.sha1((index + search).encode()).hexdigest()[:10]
(d / 'sw.js').write_text((d / 'src/sw.js').read_text().replace('__VERSION__', ver), encoding='utf-8')
print('built', ver)
