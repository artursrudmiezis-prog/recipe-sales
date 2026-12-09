"""Build the report HTML from tools/template.html and a data JSON.

Usage: python3 build.py data.json out.html [--pwa]
data.json: {"clients":[{id,n,a,r,nv?}], "overview":{id:{year:[[qty,sum]x12]}},
            "manuf":{id:{year:{KEY:[[qty,sum]x12]}}}, "products":{id:[{n,m,y:{year:[[qty,sum]x12]}}]}}
--pwa adds manifest/icon tags and enables the service worker + install hint (for GitHub Pages).
"""
import sys, json, gzip, base64, pathlib
here = pathlib.Path(__file__).parent
t = (here / 'template.html').read_text(encoding='utf8')
data, out = sys.argv[1], sys.argv[2]
pwa = '--pwa' in sys.argv
blob = base64.b64encode(gzip.compress(json.dumps(json.load(open(data, encoding='utf8')), ensure_ascii=False, separators=(',', ':')).encode('utf8'), 9)).decode()
head = '''<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" type="image/png" sizes="192x192" href="icon-192.png">
<link rel="apple-touch-icon" href="icon-180.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="Recipe Sales">
<meta name="robots" content="noindex, nofollow">'''
html = (t.replace('__PWA_HEAD__', head if pwa else '')
         .replace('const PWA=__PWA__;', 'const PWA=%s;' % ('true' if pwa else 'false'))
         .replace('__DATA__', blob))
pathlib.Path(out).write_text(html, encoding='utf8')
print(out, len(html))
