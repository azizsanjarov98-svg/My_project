#!/usr/bin/env python3
"""Build one self-contained HTML file from a site folder (CSS, JS, fonts and photos inlined).
The result opens offline on any computer or phone and can be shared via Telegram, WhatsApp or email,
so it works in Russia without VPN.

  python3 tools/build_single.py                 -> dist/money-tenses-test.html  (site in the repo root)
  python3 tools/build_single.py wish            -> dist/wish-if-only.html
  python3 tools/build_single.py wish2           -> dist/wish-practice.html
"""
import base64, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITES = {".": "money-tenses-test.html", "wish": "wish-if-only.html", "wish2": "wish-practice.html"}

def build(site):
    base = os.path.normpath(os.path.join(ROOT, site))
    read = lambda p: open(os.path.join(base, p), encoding="utf-8").read()
    b64 = lambda p: base64.b64encode(open(p, "rb").read()).decode()

    css_dir = os.path.join(base, "assets")
    css = read("assets/style.css")
    css = re.sub(r'url\("((?:\.\./)+fonts/[^"]+\.woff2)"\)',
                 lambda m: f'url(data:font/woff2;base64,{b64(os.path.normpath(os.path.join(css_dir, m.group(1))))})', css)

    app = read("assets/app.js")
    img = os.path.join(base, "img")
    photos = {f[:-4]: "data:image/jpeg;base64," + b64(os.path.join(img, f))
              for f in sorted(os.listdir(img)) if f.endswith(".jpg")} if os.path.isdir(img) else {}
    if photos:
        app = "const PHOTO_DATA=" + json.dumps(photos) + ";\n" + app.replace('src="img/${name}.jpg"', 'src="${PHOTO_DATA[name]||"img/"+name+".jpg"}"')

    html = read("index.html")
    html = re.sub(r'<link rel="preload"[^>]*>\n', "", html)
    html = html.replace('<link rel="stylesheet" href="assets/style.css">', f"<style>\n{css}\n</style>")
    html = html.replace('<script src="assets/data.js"></script>', f"<script>\n{read('assets/data.js')}\n</script>")
    html = html.replace('<script src="assets/app.js"></script>', f"<script>\n{app}\n</script>")
    os.makedirs(os.path.join(ROOT, "dist"), exist_ok=True)
    out = os.path.join(ROOT, "dist", SITES.get(site, site.strip("/").replace("/", "-") + ".html"))
    open(out, "w", encoding="utf-8").write(html)
    print(out, round(os.path.getsize(out) / 1024), "KB,", len(photos), "photos")

if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else ".")
