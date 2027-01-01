#!/usr/bin/env python3
"""Bundle src/ into ../docs/learn.html, one file that also works offline.
First time: npm install. After changing a board: python3 export_boards.py (needs KiCad, cairosvg, shapely)."""
import base64, os, subprocess
H = os.path.dirname(os.path.abspath(__file__))
js = subprocess.run(['npx', 'esbuild', 'src/main.js', '--bundle', '--minify', '--format=iife', '--loader:.svg=dataurl',
                     '--log-level=warning', '--legal-comments=inline'], cwd=H, check=True, capture_output=True).stdout.decode()
read = lambda f: open(os.path.join(H, 'src', f), 'rb').read()
html = read('page.html').decode().replace('%FONT%', 'data:font/woff2;base64,' + base64.b64encode(read('HankenGrotesk-latin.woff2')).decode())
html = html.replace('%JS%', js.replace('</script', '<\\/script'))
open(os.path.join(H, '..', 'docs', 'learn.html'), 'w').write(html)
print(len(html) // 1024, 'KB')
