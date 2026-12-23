"""Inline the styles, script, images and fonts into one self-contained copy of the homepage,
for previewing and sharing.
Usage: python3 build.py  ->  writes 4wellness-demo.html next to index.html
The website itself (index.html, the other pages and assets/) needs no build step.
The single file holds the homepage only, so its links to the other pages will not open."""
import base64, pathlib, re

here = pathlib.Path(__file__).parent
html = (here / "index.html").read_text(encoding="utf-8")

MIME = {".webp": "image/webp", ".png": "image/png", ".jpg": "image/jpeg", ".woff2": "font/woff2"}


def data_uri(rel_path):
    path = here / rel_path
    return "data:%s;base64,%s" % (MIME[path.suffix], base64.b64encode(path.read_bytes()).decode())


# The shared stylesheet and script, inlined (their asset paths are relative to assets/css)
css = (here / "assets/css/site.css").read_text(encoding="utf-8").replace('url("../', 'url("assets/')
js = (here / "assets/js/site.js").read_text(encoding="utf-8")
out = html.replace('<link rel="stylesheet" href="assets/css/site.css">', "<style>\n" + css + "</style>", 1)
out = out.replace('<script src="assets/js/site.js"></script>', "<script>\n" + js + "</script>", 1)

# Images and fonts used in the CSS, then the favicon links
out = re.sub(r'url\("(assets/[^"]+)"\)', lambda m: 'url("%s")' % data_uri(m.group(1)), out)
out = re.sub(r'href="(assets/[^"]+\.png)"', lambda m: 'href="%s"' % data_uri(m.group(1)), out)
# Font preloads point at files, which the single file does not need
out = re.sub(r'<link rel="preload" href="assets/fonts/[^"]+" as="font"[^>]*>\n', "", out)

(here / "4wellness-demo.html").write_text(out, encoding="utf-8")
print("wrote 4wellness-demo.html", len(out) // 1024, "KB")
