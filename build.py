"""Inline the images and fonts into one self-contained file for previewing and sharing.
Usage: python3 build.py  ->  writes 4wellness-demo.html next to index.html
The website itself (index.html + assets/) needs no build step."""
import base64, pathlib, re

here = pathlib.Path(__file__).parent
html = (here / "index.html").read_text(encoding="utf-8")

MIME = {".webp": "image/webp", ".png": "image/png", ".jpg": "image/jpeg", ".woff2": "font/woff2"}


def data_uri(rel_path):
    path = here / rel_path
    return "data:%s;base64,%s" % (MIME[path.suffix], base64.b64encode(path.read_bytes()).decode())


# Images and fonts used in the CSS, then the favicon links
out = re.sub(r'url\("(assets/[^"]+)"\)', lambda m: 'url("%s")' % data_uri(m.group(1)), html)
out = re.sub(r'href="(assets/[^"]+\.png)"', lambda m: 'href="%s"' % data_uri(m.group(1)), out)
# Font preloads point at files, which the single file does not need
out = re.sub(r'<link rel="preload" href="assets/fonts/[^"]+" as="font"[^>]*>\n', "", out)

(here / "4wellness-demo.html").write_text(out, encoding="utf-8")
print("wrote 4wellness-demo.html", len(out) // 1024, "KB")
