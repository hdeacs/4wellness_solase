"""Inline the images into one self-contained file for previewing and sharing.
Usage: python3 build.py  ->  writes 4wellness-demo.html next to index.html"""
import base64, pathlib, re
here = pathlib.Path(__file__).parent
html = (here / "index.html").read_text(encoding="utf-8")
def inline(m):
    path = here / m.group(1)
    mime = "image/webp" if path.suffix == ".webp" else "image/png"
    return 'url("data:%s;base64,%s")' % (mime, base64.b64encode(path.read_bytes()).decode())
out = re.sub(r'url\("(assets/[^"]+)"\)', inline, html)
(here / "4wellness-demo.html").write_text(out, encoding="utf-8")
print("wrote 4wellness-demo.html", len(out) // 1024, "KB")
