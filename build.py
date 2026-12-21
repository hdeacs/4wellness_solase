"""Inline the images into one self-contained file for previewing and sharing.
Usage: python3 build.py  ->  writes 4wellness-demo.html next to index.html
The website itself (index.html + assets/) needs no build step."""
import base64, pathlib, re

here = pathlib.Path(__file__).parent
html = (here / "index.html").read_text(encoding="utf-8")


def data_uri(rel_path):
    path = here / rel_path
    mime = "image/webp" if path.suffix == ".webp" else "image/png"
    return "data:%s;base64,%s" % (mime, base64.b64encode(path.read_bytes()).decode())


# Images used in the CSS, then the favicon links
out = re.sub(r'url\("(assets/[^"]+)"\)', lambda m: 'url("%s")' % data_uri(m.group(1)), html)
out = re.sub(r'href="(assets/[^"]+\.png)"', lambda m: 'href="%s"' % data_uri(m.group(1)), out)

(here / "4wellness-demo.html").write_text(out, encoding="utf-8")
print("wrote 4wellness-demo.html", len(out) // 1024, "KB")
