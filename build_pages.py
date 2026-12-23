"""Build the inner pages of the 4wellness site.

Usage:  python3 build_pages.py

Writes speakers/, blog/, go-global/, 404.html and sitemap.xml from:
  - content/speakers.json and content/blogs.json: the speakers and the articles
  - the page text in this file
  - the header, menu and footer marked "shared" in index.html, so every page matches the homepage

index.html is written by hand and is not changed. Run this again after editing any of the above,
then commit the files it writes: the website itself needs no build step.
"""
import datetime
import html
import json
import math
import pathlib
import re
from html.parser import HTMLParser
from urllib.parse import quote

SITE = "https://www.4wellness.co.uk/"
HERE = pathlib.Path(__file__).parent
TODAY = datetime.date.today().isoformat()
EMAIL = "info@4wellness.co.uk"
PHONE, PHONE_TEL = "020 7206 2728", "+442072062728"
ORG = {"@id": SITE + "#organization"}

HOME = (HERE / "index.html").read_text(encoding="utf-8")
SPEAKERS = [s for s in json.loads((HERE / "content/speakers.json").read_text(encoding="utf-8")) if s.get("published")]
POSTS = sorted((p for p in json.loads((HERE / "content/blogs.json").read_text(encoding="utf-8")) if p.get("published")),
               key=lambda p: p["date"], reverse=True)
# Titles the blog says are on the way (from "Upcoming titles of our blogs" in the first article)
UPCOMING = ["Emotional chaos is timeless", "The <em>reason</em> wellness exists (life gets messy)"]
KIND = {"speaker": ("Speaker", "speakers"), "musician": ("Musician", "musicians")}

SITEMAP = [SITE]


def e(s):
    return html.escape(str(s), quote=True)


# ---------------------------------------------------------------- shared parts

def shared(name):
    m = re.search(r"<!-- shared:%s[^>]*-->\n(.*?)<!-- /shared:%s -->\n" % (name, name), HOME, re.S)
    if not m:
        raise SystemExit("index.html has no <!-- shared:%s --> block" % name)
    return m.group(1)


HEADER, FOOTER = shared("header"), shared("footer")
SECTIONS = ("speakers/", "blog/", "go-global/")


def relink(block, root, path):
    """Point the homepage's links at the right place from another page, and mark the current page."""
    def fix(m):
        before, href = m.group(1), m.group(2)
        if href.startswith(("mailto:", "tel:", "http://", "https://")):
            return m.group(0)
        new = (root or "./") if href == "#top" else root + href
        current = ""
        if not href.startswith("#"):
            if href == path:
                current = ' aria-current="page"'
            elif href in SECTIONS and path.startswith(href):
                current = ' aria-current="true"'
        return '%shref="%s"%s' % (before, new, current)
    return re.sub(r'(<a\b[^>]*?)href="([^"]*)"', fix, block)


ARROW_UP = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" '
            'stroke-linejoin="round"><path d="M7 17 17 7M8 7h9v9"/></svg>')
ARROW_R = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" '
           'stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>')
WAVE = ('<svg class="wave" viewBox="0 0 1440 70" preserveAspectRatio="none" aria-hidden="true">'
        '<path d="M0 70V40C180 10 380 0 560 18s380 48 560 40 240-30 320-40v52Z"/></svg>')
RIPPLES = '<span class="p-ripples" aria-hidden="true">' + "".join('<span style="--i:%d"></span>' % i for i in range(4)) + "</span>"
EQ = ('<span class="eq" aria-hidden="true"><i style="--dl:-.2s"></i><i style="--dl:-.7s"></i><i style="--dl:-.4s"></i>'
      '<i style="--dl:-1s"></i><i style="--dl:-.55s"></i></span>')
MIC = ('<span class="mic" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
       'stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="3" width="6" height="11" rx="3"/>'
       '<path d="M5 11a7 7 0 0 0 14 0M12 18v3"/></svg></span>')
# The leaves of the 4wellness emblem (the same shapes as the sprout on the homepage)
LEAVES = "".join(
    '<g transform="rotate(%d 50 66)"><path class="leaf" style="--k:%d" d="%s"/></g>' % (a, k, d) for a, k, d in [
        (-86, 3, "M50 57C39 50.4 40.6 35.2 51.5 24C59.9 36.5 58.8 50.4 50 57Z"),
        (-43, 1, "M50 57C38.5 49.6 40.2 32.6 51.5 20C60.4 34.1 59.2 49.6 50 57Z"),
        (0, 0, "M50 57C38 48.8 39.8 29.9 51.5 16C60.8 31.6 59.6 48.8 50 57Z"),
        (43, 2, "M50 57C38.5 49.6 40.2 32.6 51.5 20C60.4 34.1 59.2 49.6 50 57Z"),
        (86, 4, "M50 57C39 50.4 40.6 35.2 51.5 24C59.9 36.5 58.8 50.4 50 57Z")])
GROW = ('<div class="phero-art" aria-hidden="true">' + RIPPLES + '<span class="p-sun"></span><span class="grow-disc"></span>'
        '<svg class="grow" viewBox="0 0 100 100"><g class="sway">' + LEAVES + '<circle class="bud" cx="50" cy="66" r="7.5"/></g></svg>'
        '<span class="seed s1"></span><span class="seed s2"></span><span class="seed s3"></span></div>')


def btn(label, href, colour="teal", attrs=""):
    return ('<a class="btn btn-%s" href="%s"%s><span class="roll" data-text="%s"><span>%s</span></span>'
            '<span class="btn-ico" aria-hidden="true">%s%s</span></a>' % (colour, e(href), attrs, e(label), e(label), ARROW_UP, ARROW_UP))


def tlink(label, href, arrow="→", down=False):
    return '<a class="tlink" href="%s">%s <span class="arr%s" aria-hidden="true">%s</span></a>' % (
        e(href), label, " down" if down else "", arrow)


def mailto(subject):
    return "mailto:%s?subject=%s" % (EMAIL, quote(subject))


def crumbs(items, root):
    """items: (label, path) pairs from Home to this page; the last one is this page."""
    lis = []
    for i, (label, path) in enumerate(items):
        if i == len(items) - 1:
            lis.append('<li aria-current="page">%s</li>' % e(label))
        else:
            lis.append('<li><a href="%s">%s</a></li>' % (e(root + path if path else (root or "./")), e(label)))
    return '<nav class="crumbs" aria-label="Breadcrumb" data-rise style="--d:0ms"><ol>%s</ol></nav>' % "".join(lis)


def crumbs_ld(items, url):
    return {"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": label, "item": SITE + path} for i, (label, path) in enumerate(items)]}


def webpage(url, title, desc, kind="WebPage", **extra):
    node = {"@type": kind, "@id": url + "#webpage", "url": url, "name": title, "description": desc,
            "inLanguage": "en-GB", "isPartOf": {"@id": SITE + "#website"}, "breadcrumb": {"@id": url + "#breadcrumb"}}
    node.update(extra)
    return node


def cta(root, *, eyebrow="Plan an experience", title="Ready to plan something your people will <em>remember?</em>",
        paras=("Tell us about your audience, your goals and your dates. We’ll come back with ideas, the right voices and a clear quote.",),
        actions=None, id_=""):
    actions = actions or (btn("Get a quote", root + "#quote", "yellow")
                          + tlink(EMAIL, "mailto:" + EMAIL, "↗")
                          + '<small>Or call <a href="tel:%s">%s</a></small>' % (PHONE_TEL, PHONE))
    return ('<section class="pcta-wrap"%s><div class="shell"><div class="pcta grain" data-reveal>'
            '<div class="pcta-copy"><p class="eyebrow eyebrow-light">%s</p><h2>%s</h2>%s</div>'
            '<div class="pcta-actions">%s</div></div></div></section>' % (
                ' id="%s"' % id_ if id_ else "", eyebrow, title, "".join("<p>%s</p>" % p for p in paras), actions))


def page(path, title, desc, body, *, graph, root=None, image="assets/og-image.jpg", og_type="website",
         head_extra="", noindex=False):
    """Write one page. path is its address under the site, such as "speakers/" or "404.html"."""
    root = ("../" * path.count("/")) if root is None else root
    url = SITE + path
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1).replace("</", "<\\/")
    seo = ('<meta name="robots" content="noindex">' if noindex else '<link rel="canonical" href="%s">' % url)
    doc = f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#148f77">
{seo}
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="4wellness">
<meta property="og:locale" content="en_GB">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}{image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{SITE}{image}">
{head_extra}<link rel="icon" type="image/png" href="{root}assets/favicon.png">
<link rel="apple-touch-icon" href="{root}assets/apple-touch-icon.png">
<link rel="preload" href="{root}assets/fonts/poppins-500-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{root}assets/fonts/poppins-400-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}assets/css/site.css">
<link rel="stylesheet" href="{root}assets/css/pages.css">
<script>document.documentElement.classList.add('js');setTimeout(function(){{if(!window.__fw)document.documentElement.classList.remove('js')}},4000)</script>
<script type="application/ld+json">
{ld}
</script>
</head>

<body>
<a class="skip-link" href="#main">Skip to content</a>

<!-- Header, menu and footer: copied from index.html by build_pages.py -->
{relink(HEADER, root, path)}
<main id="main">
{body}
</main>

{relink(FOOTER, root, path)}
<script src="{root}assets/js/site.js"></script>
<script src="{root}assets/js/pages.js"></script>
</body>
</html>
"""
    out = HERE / (path + "index.html" if path.endswith("/") else path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")
    if not noindex:
        SITEMAP.append(url)
    print("wrote", out.relative_to(HERE))


# ---------------------------------------------------------------- speakers

def first_name(s):
    return s["name"].split()[0]


def themes(s):
    return [t.strip().capitalize() for t in s["themes"].split("·")]


def scard(s, root, delay=0):
    label = KIND[s["kind"]][0]
    return f"""<li class="scard" data-kind="{s['kind']}" data-reveal style="--d:{delay}ms">
  <a href="{root}speakers/{s['slug']}/">
    <div class="scard-media"><img src="{root}{s['image']}" alt="{e(s['image_alt'])}" width="720" height="720" loading="lazy" decoding="async"><span class="scard-kind">{label}</span><span class="scard-go" aria-hidden="true">{ARROW_R}</span></div>
    <div class="scard-body"><p class="scard-themes">{e(s['themes'])}</p><h3>{e(s['name'])}</h3><p class="scard-role">{e(s['role'])}</p></div>
  </a>
</li>"""


def speakers_page():
    path, root = "speakers/", "../"
    url = SITE + path
    title = "Wellbeing Speakers and Musicians for Workplace Events | 4wellness"
    desc = ("Meet the 4wellness network of wellbeing speakers and musicians, bringing nature, music, resilience, "
            "creativity and self-belief to talks, workshops and wellness days.")
    items = [("Home", ""), ("Speakers", path)]
    n = len(SPEAKERS)
    counts = {k: sum(1 for s in SPEAKERS if s["kind"] == k) for k in KIND}
    chips = ['<button type="button" class="chip" data-filter="all" data-label="voices" aria-pressed="true">All voices <span>%d</span></button>' % n]
    chips += ['<button type="button" class="chip" data-filter="%s" data-label="%s" data-one="%s" aria-pressed="false">%s <span>%d</span></button>'
              % (k, KIND[k][1], KIND[k][0].lower(), KIND[k][1].capitalize(), c) for k, c in counts.items() if c]
    angles = [round(-24 + 48 * i / max(1, min(n, 4) - 1)) for i in range(min(n, 4))]
    stack = [1, 3, 4, 2][:len(angles)]
    fan = "".join('<span class="fan-card" style="--r:%ddeg;--d:%dms;background-image:url(\'%s%s\');z-index:%d"></span>'
                  % (a, 300 + i * 140, root, s["image"], z) for i, (a, s, z) in enumerate(zip(angles, SPEAKERS, stack)))
    cards = "\n".join(scard(s, root, (i % 3) * 110) for i, s in enumerate(SPEAKERS))
    soon = f"""<li class="scard scard-soon" data-reveal style="--d:{(n % 3) * 110}ms">
  <a href="coming-soon/">
    <span class="logo" aria-hidden="true"></span>
    <p class="eyebrow">Growing the network</p>
    <h3>More speakers coming soon</h3>
    <p>New expert and creative voices are joining the network. Planning an event now? Tell us what your audience needs.</p>
    <span class="tlink">Find out more <span class="arr" aria-hidden="true">→</span></span>
  </a>
</li>"""
    body = f"""
  <section class="phero">
    <div class="shell phero-grid">
      <div class="phero-copy">
        {crumbs(items, root)}
        <p class="eyebrow" data-rise style="--d:60ms">Speaker network</p>
        <h1 class="ptitle" data-split="hero" style="--d:120ms">Meet the <em>voices</em> behind the experience.</h1>
        <p class="plede" data-rise style="--d:420ms">Explore the people bringing nature, music, resilience, creativity and self-belief into 4wellness experiences.</p>
        <div class="pactions" data-rise style="--d:560ms">
          {btn("Ask about a speaker", root + "#quote")}
          {tlink("Browse the network", "#directory", "↓", down=True)}
        </div>
      </div>
      <div class="phero-art" aria-hidden="true">{RIPPLES}<span class="p-sun"></span><div class="fan">{fan}</div></div>
    </div>
  </section>

  <section class="section dir" id="directory">
    <div class="shell">
      <div class="dir-top">
        <h2 class="title" data-split>Different voices. <em>One human purpose.</em></h2>
        <div class="filters" role="group" aria-label="Show">{"".join(chips)}</div>
      </div>
      <p class="filter-status" data-filter-status aria-live="polite"></p>
      <ul class="dir-grid" data-dir-grid data-count="{n}">
{cards}
{soon}
      </ul>
    </div>
  </section>

  <section class="section match">
    {WAVE}
    <div class="shell">
      <div class="match-top">
        <div><p class="eyebrow">How we match a speaker</p><h2 class="title" data-split>The right voice for <em>your people.</em></h2></div>
        <p>We start with your audience, not a catalogue. Speaker participation and availability are confirmed for each engagement.</p>
      </div>
      <ol class="path" data-reveal>
        <li style="--k:0"><span class="path-n">1</span><h3>Tell us about your people</h3><p>Who they are, what they’re facing and what you’d like them to take away.</p></li>
        <li style="--k:1"><span class="path-n">2</span><h3>We suggest the right voices</h3><p>A shortlist of speakers and musicians who suit your theme, your audience and your format.</p></li>
        <li style="--k:2"><span class="path-n">3</span><h3>We confirm and shape it</h3><p>We check availability, agree the format and logistics, and shape the session with you.</p></li>
      </ol>
    </div>
  </section>

  {cta(root)}
"""
    graph = [webpage(url, title, desc, "CollectionPage", mainEntity={"@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": SITE + "speakers/%s/" % s["slug"], "name": s["name"]}
        for i, s in enumerate(SPEAKERS)]}), crumbs_ld(items, url)]
    page(path, title, desc, body, graph=graph)


def profile_page(s):
    path, root = "speakers/%s/" % s["slug"], "../../"
    url = SITE + path
    first, label = first_name(s), KIND[s["kind"]][0]
    title = "%s | %s | 4wellness" % (s["name"], "Wellbeing speaker" if s["kind"] == "speaker" else "Live music for wellbeing events")
    desc = "%s Ask 4wellness about %s for your next wellbeing event." % (s["description"], first)
    items = [("Home", ""), ("Speakers", "speakers/"), (s["name"], path)]
    others = [o for o in SPEAKERS if o["slug"] != s["slug"]]
    icon = EQ if s["kind"] == "musician" else MIC
    body = f"""
  <section class="phero">
    <div class="shell phero-grid">
      <div class="phero-copy">
        {crumbs(items, root)}
        <p class="eyebrow" data-rise style="--d:60ms">{label} · 4wellness speaker network</p>
        <h1 class="ptitle" data-split="hero" style="--d:120ms">{e(s['name'])}</h1>
        <p class="profile-role" data-rise style="--d:380ms">{e(s['role'])}</p>
        <ul class="themes" aria-label="Themes" data-rise style="--d:470ms">{"".join("<li>%s</li>" % e(t) for t in themes(s))}</ul>
        <p class="plede" data-rise style="--d:560ms">{e(s['description'])}</p>
        <div class="pactions" data-rise style="--d:680ms">
          {btn("Ask about " + first, mailto("Enquiry about " + s["name"]))}
          {tlink("Get a quote", root + "#quote")}
        </div>
        <p class="avail" data-rise style="--d:780ms">Speaker participation and availability are confirmed for each engagement.</p>
      </div>
      <figure class="portrait">
        {RIPPLES}<span class="p-sun" aria-hidden="true"></span>
        <div class="portrait-arch"><div class="portrait-img"><img src="{root}{s['image']}" alt="{e(s['image_alt'])}" width="720" height="720" fetchpriority="high"></div></div>
        <figcaption>{icon}<span>{label} · 4wellness network</span></figcaption>
      </figure>
    </div>
  </section>

  <section class="section match">
    {WAVE}
    <div class="shell">
      <div class="match-top">
        <div><p class="eyebrow">Working with {e(first)}</p><h2 class="title" data-split>Bring {e(first)} to <em>your people.</em></h2></div>
        <p>Every booking starts with a conversation about your people, your goals and your event.</p>
      </div>
      <ol class="path" data-reveal>
        <li style="--k:0"><span class="path-n">1</span><h3>Tell us about your audience</h3><p>Who they are, what they’re facing and what you’d like them to take away.</p></li>
        <li style="--k:1"><span class="path-n">2</span><h3>We check {e(first)}’s availability</h3><p>Participation is confirmed for each engagement, so we check dates before anything is booked.</p></li>
        <li style="--k:2"><span class="path-n">3</span><h3>We shape the session together</h3><p>We agree the format, timings and logistics that suit your event and your people.</p></li>
      </ol>
    </div>
  </section>

  <section class="section more">
    <div class="shell">
      <div class="more-top">
        <div><p class="eyebrow">More from the network</p><h2 class="title" data-split>More <em>voices.</em></h2></div>
        {tlink("View all speakers", "../")}
      </div>
      <ul class="dir-grid">
{"".join(scard(o, root, i * 110) for i, o in enumerate(others[:3]))}
      </ul>
    </div>
  </section>

  {cta(root)}
"""
    person = {"@type": "Person", "@id": url + "#person", "name": s["name"], "description": s["description"],
              "jobTitle": s["role"].rstrip("."), "image": SITE + s["image"], "url": url, "knowsAbout": themes(s)}
    graph = [webpage(url, title, desc, "ProfilePage", mainEntity={"@id": url + "#person"}), person, crumbs_ld(items, url)]
    page(path, title, desc, body, graph=graph, image=s["image"])


def presenters_page():
    path, root = "speakers/coming-soon/", "../../"
    url = SITE + path
    title = "Become a Presenter | More Speakers Coming Soon | 4wellness"
    desc = ("The 4wellness speaker network is growing. Planning an event now? Tell us what your audience needs. "
            "Would you like to be a presenter? We’d love to hear from you.")
    items = [("Home", ""), ("Speakers", "speakers/"), ("Coming soon", path)]
    roster = "".join('<li><a href="../%s/"><img src="%s%s" alt="" width="38" height="38" loading="lazy">%s</a></li>'
                     % (s["slug"], root, s["image"], e(s["name"])) for s in SPEAKERS)
    body = f"""
  <section class="phero">
    <div class="shell phero-grid">
      <div class="phero-copy">
        {crumbs(items, root)}
        <p class="eyebrow" data-rise style="--d:60ms">Growing the network</p>
        <h1 class="ptitle" data-split="hero" style="--d:120ms">More speakers are <em>coming soon.</em></h1>
        <p class="plede" data-rise style="--d:420ms">We’re developing the 4wellness speaker network with more expert and creative voices. If you’re planning an event now, tell us what your audience needs and we’ll discuss the right options with you.</p>
        <div class="pactions" data-rise style="--d:560ms">
          {btn("Start a conversation", mailto("4wellness speaker enquiry"))}
          {tlink("View current speakers", "../")}
        </div>
      </div>
      {GROW}
    </div>
  </section>

  <section class="section duo-wrap" id="presenters">
    <div class="shell">
      <div class="duo">
        <article class="duo-card" data-reveal>
          <p class="eyebrow">For organisations</p>
          <h2>Planning an event <em>now?</em></h2>
          <p>Our current speakers and musicians are ready to help. Tell us what your audience needs and we’ll suggest the right options for your dates, format and budget.</p>
          <ul class="ticks"><li>Talks, interactive workshops and wellness days</li><li>Online or on-site</li><li>From small workshops to festival-style days</li></ul>
          {btn("Get a quote", root + "#quote")}
        </article>
        <article class="duo-card teal" data-reveal style="--d:120ms">
          <p class="eyebrow eyebrow-light">Join our presenter network</p>
          <h2>Would you like to be a <em>presenter?</em></h2>
          <p>We’re growing a network of experienced practitioners and creative performers who connect wellbeing to everyday life, through nature, music, resilience, identity and creativity. If that sounds like you, we’d love to hear about your work.</p>
          <p class="mini-h">Helpful to include</p>
          <ul class="ticks"><li>A little about you and your work</li><li>The themes you speak or perform on</li><li>Links to video, audio or your website</li><li>Where you’re based, and whether you work online</li></ul>
          {btn("Contact us here", mailto("I would like to be a 4wellness presenter"), "yellow")}
        </article>
      </div>
      <div class="roster" data-reveal><p>Already in the network</p><ul>{roster}</ul></div>
    </div>
  </section>
"""
    graph = [webpage(url, title, desc), crumbs_ld(items, url)]
    page(path, title, desc, body, graph=graph)


# ---------------------------------------------------------------- blog

class Clean(HTMLParser):
    """Keep only simple article markup from the blog content: no styles, scripts or unknown tags."""
    KEEP = {"h2", "h3", "p", "em", "strong", "ul", "ol", "li", "a", "blockquote", "br"}
    RENAME = {"h1": "h2", "h4": "h3", "b": "strong", "i": "em"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        tag = self.RENAME.get(tag, tag)
        if tag in ("script", "style"):
            self.skip += 1
        elif tag in self.KEEP and not self.skip:
            href = dict(attrs).get("href", "") if tag == "a" else ""
            ok = href.startswith(("https://", "http://", "mailto:", "/"))
            self.out.append('<a href="%s">' % e(href) if tag == "a" and ok else "<%s>" % tag if tag != "a" else "<a>")

    def handle_endtag(self, tag):
        tag = self.RENAME.get(tag, tag)
        if tag in ("script", "style"):
            self.skip -= 1
        elif tag in self.KEEP and tag != "br" and not self.skip:
            self.out.append("</%s>" % tag)

    def handle_data(self, data):
        if not self.skip:
            self.out.append(e(data).replace("&#x27;", "’").replace("&quot;", '"'))


def prepare(post):
    """Tidy the article body for the page: clean markup, headings in order, a drop cap, the credit line."""
    c = Clean()
    c.feed(post["body"].replace("&nbsp;", " "))
    body = re.sub(r"[ \t]+", " ", "".join(c.out))
    # Headings in the article sit under the page title (h1): h3 -> h2, and no bold inside headings
    body = re.sub(r"<h3>(.*?)</h3>", lambda m: "<h2>%s</h2>" % re.sub(r"</?strong>", "", m.group(1)).strip(), body)
    # A paragraph that is only bold text is a subheading
    body = re.sub(r"<p>\s*<strong>([^<]*)</strong>\s*</p>", lambda m: "<h3>%s</h3>" % m.group(1).strip().rstrip("-: "), body)
    body = re.sub(r"<li>\s*<p>(.*?)</p>\s*</li>", r"<li>\1</li>", body)
    body = re.sub(r"<p>\s*-\s*(Written[^<]*)</p>", r'<p class="credit">\1</p>', body)
    body = body.replace("<p>", '<p class="dropcap">', 1)
    quote_ = post.get("pullquote")
    if quote_:
        i = body.find(e(quote_["text"]).replace("&#x27;", "’"))
        end = body.find("</p>", i) + 4 if i >= 0 else -1
        if end > 3:
            fig = '<figure class="pull"><blockquote>%s</blockquote><figcaption>%s</figcaption></figure>' % (
                e(quote_["text"]), e(quote_["cite"]))
            body = body[:end] + fig + body[end:]
    words = len(re.sub(r"<[^>]+>", " ", body).split())
    return body.replace("</p><", "</p>\n<").replace("</h2><", "</h2>\n<").replace("</h3><", "</h3>\n<"), words


def nice_date(d):
    return datetime.date.fromisoformat(d).strftime("%-d %B %Y")


def author(post):
    name, _, role = post["author"].partition(" - ")
    return name.strip(), role.strip()


def wordplay(post, cls="wordplay"):
    art = post.get("art")
    if not art:
        return '<div class="%s" aria-hidden="true" style="z-index:1"><span class="logo" style="width:96px;height:96px"></span></div>' % cls
    return ('<div class="%s" aria-hidden="true" style="z-index:1"><div class="wp-row"><span>%s</span><span class="plus">+</span>'
            '<span class="ness">%s</span></div><small>%s</small></div>' % (cls, e(art["left"]), e(art["right"]), e(art["note"])))


def blog_page():
    path, root = "blog/", "../"
    url = SITE + path
    title = "The 4wellness Blog | Ideas and Stories About Wellbeing at Work"
    desc = "Practical ideas, thoughtful perspectives and human stories about wellbeing at work, from the 4wellness team."
    items = [("Home", ""), ("Blog", path)]
    cards = []
    for i, p in enumerate(POSTS):
        _, words = prepare(p)
        name, _ = author(p)
        cards.append(f"""<a class="blog-card" href="{p['slug']}/" data-reveal>
        <div style="position:relative;z-index:1">
          <p class="eyebrow">{"Latest article" if i == 0 else "Article"}</p>
          <p class="blog-meta"><time datetime="{p['date']}">{nice_date(p['date'])}</time> · {e(name)} · {max(1, math.ceil(words / 200))} min read</p>
          <h2>{e(p['title'])}</h2>
          <p class="ex">{e(p['excerpt'])}</p>
          <span class="tlink">Read the article <span class="arr" aria-hidden="true">→</span></span>
        </div>
        {wordplay(p)}
      </a>""")
    upnext = "".join('<article class="soon-card" data-reveal style="--d:%dms"><small>Coming soon</small><h3>%s</h3></article>'
                     % (i * 120, t) for i, t in enumerate(UPCOMING))
    body = f"""
  <section class="phero">
    <div class="shell phero-grid">
      <div class="phero-copy">
        {crumbs(items, root)}
        <p class="eyebrow" data-rise style="--d:60ms">Ideas and stories</p>
        <h1 class="ptitle" data-split="hero" style="--d:120ms">The 4wellness <em>blog.</em></h1>
        <p class="plede" data-rise style="--d:400ms">Practical ideas, thoughtful perspectives and human stories about wellbeing at work.</p>
        <div class="pactions" data-rise style="--d:540ms">{tlink("Read the latest article", "#latest", "↓", down=True)}</div>
      </div>
      <div class="phero-art" aria-hidden="true">{RIPPLES}<span class="p-sun"></span>
        <div class="bigbadge"><svg viewBox="0 0 120 120"><defs><path id="circ-blog" d="M60 60m-45 0a45 45 0 1 1 90 0a45 45 0 1 1-90 0"/></defs><circle cx="60" cy="60" r="59" style="fill:var(--deep)"/><text style="fill:var(--yellow)" font-family="Poppins, sans-serif" font-size="9.4" font-weight="600" letter-spacing="2.2"><textPath href="#circ-blog" textLength="280" lengthAdjust="spacing">IDEAS · STORIES · WELLBEING AT WORK · </textPath></text></svg><span class="logo"></span></div>
      </div>
    </div>
  </section>

  <section class="section blog-list" id="latest">
    <div class="shell">
      {"".join(cards)}
      <p class="upnext-h">Coming next</p>
      <div class="upnext">{upnext}</div>
    </div>
  </section>

  {cta(root)}
"""
    graph = [webpage(url, title, desc, "CollectionPage", mainEntity={"@id": url + "#blog"}),
             {"@type": "Blog", "@id": url + "#blog", "name": "The 4wellness blog", "url": url, "publisher": ORG,
              "blogPost": [{"@id": SITE + "blog/%s/#article" % p["slug"]} for p in POSTS]},
             crumbs_ld(items, url)]
    page(path, title, desc, body, graph=graph)


def post_page(p):
    path, root = "blog/%s/" % p["slug"], "../../"
    url = SITE + path
    body_html, words = prepare(p)
    minutes = max(1, math.ceil(words / 200))
    name, role = author(p)
    title = "%s | 4wellness blog" % p["title"]
    desc = p["excerpt"]
    items = [("Home", ""), ("Blog", "blog/"), (p["title"], path)]
    share_url = quote(url, safe="")
    glance = ""
    if p.get("timeline"):
        glance = '<div class="glance"><h2>Wellness at a glance</h2><ol class="tl">%s</ol></div>' % "".join(
            "<li><b>%s</b><span>%s</span></li>" % (e(t["when"]), e(t["what"])) for t in p["timeline"])
    by = '<div class="author"><span class="logo" aria-hidden="true"></span><span><b>%s</b><small>%s, 4wellness</small></span></div>' % (e(name), e(role))
    cover = wordplay(p, "acover").replace('style="z-index:1"', 'data-rise style="--d:300ms"')
    body = f"""
  <article>
    <header class="ahero">
      <div class="shell">
        <div class="ahero-inner">
          {crumbs(items, root)}
          <p class="ameta" data-rise style="--d:60ms"><span><time datetime="{p['date']}">{nice_date(p['date'])}</time></span><span>{minutes} min read</span></p>
          <h1 class="ptitle" data-split="hero" style="--d:120ms">{e(p['title'])}</h1>
          <p class="alede" data-rise style="--d:400ms">{e(p['excerpt'])}</p>
          <div data-rise style="--d:520ms">{by}</div>
        </div>
        {cover}
      </div>
    </header>
    <div class="abody">
      <div class="shell abody-grid">
        <div class="prose">
{body_html}
        </div>
        <aside class="aside" aria-label="About this article">
          {glance}
          <div class="share"><h2>Share this article</h2>
            <div class="share-row">
              <button type="button" class="sbtn" data-copy-link aria-label="Copy the link"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 14a5 5 0 0 0 7 0l3-3a5 5 0 0 0-7-7l-1 1"/><path d="M14 10a5 5 0 0 0-7 0l-3 3a5 5 0 0 0 7 7l1-1"/></svg></button>
              <a class="sbtn" href="https://www.linkedin.com/sharing/share-offsite/?url={share_url}" target="_blank" rel="noopener" aria-label="Share on LinkedIn"><svg viewBox="0 0 24 24" fill="currentColor"><path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5ZM3 9.5h4V21H3V9.5Zm6.5 0h3.8v1.6h.1c.5-1 1.8-2 3.8-2 4 0 4.8 2.6 4.8 6V21h-4v-5.1c0-1.2 0-2.8-1.7-2.8s-2 1.3-2 2.7V21h-4V9.5Z"/></svg></a>
              <a class="sbtn" href="mailto:?subject={quote(p['title'])}&amp;body={share_url}" aria-label="Share by email"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg></a>
            </div>
            <p class="share-note" data-share-note aria-live="polite"></p>
          </div>
        </aside>
      </div>
      <div class="shell"><div class="aend">{by}{tlink("More from the blog", "../")}</div></div>
    </div>
  </article>

  {cta(root)}
"""
    article = {"@type": "BlogPosting", "@id": url + "#article", "headline": p["title"], "description": p["excerpt"],
               "datePublished": p["date"], "dateModified": p.get("updated", p["date"]), "inLanguage": "en-GB",
               "wordCount": words, "image": SITE + "assets/og-image.jpg", "mainEntityOfPage": {"@id": url + "#webpage"},
               "author": {"@type": "Person", "name": name, "jobTitle": role, "worksFor": ORG}, "publisher": ORG,
               "isPartOf": {"@id": SITE + "blog/#blog"}}
    graph = [webpage(url, title, desc), article, crumbs_ld(items, url)]
    head = '<meta property="article:published_time" content="%s">\n' % p["date"]
    page(path, title, desc, body, graph=graph, og_type="article", head_extra=head)


# ---------------------------------------------------------------- go global

# Places on the map (viewBox 1200 x 480, the same projection as the map on the old site).
# name, x, y, label box (x, y, width), the home base
PINS = [("UK", 593.3, 102.6, (475, 60, 50), True), ("USA", 270.0, 152.3, (180, 210, 60), False),
        ("Italy", 641.7, 140.7, (515, 230, 76), False), ("Lebanon", 719.3, 169.2, (790, 115, 100), False),
        ("UAE", 780.0, 201.9, (890, 240, 60), False)]
COUNTRIES = [("United Kingdom", "Home base"), ("United States", ""), ("Italy", ""), ("United Arab Emirates", ""), ("Lebanon", "")]
LANGS = [("Italian", "it", "Ciao"), ("French", "fr", "Bonjour"), ("Chinese", "zh", "你好"), ("Arabic", "ar", "مرحبا"),
         ("English", "en", "Hello"), ("German", "de", "Hallo"), ("Spanish", "es", "Hola"), ("Latvian", "lv", "Sveiki"),
         ("Romanian", "ro", "Bună")]
CLOCKS = [("United Kingdom", "London", "Europe/London"), ("United States", "New York", "America/New_York"),
          ("Italy", "Rome", "Europe/Rome"), ("Lebanon", "Beirut", "Asia/Beirut"), ("United Arab Emirates", "Dubai", "Asia/Dubai")]
SUN_I = ('<svg class="sun-i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">'
         '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>')
MOON_I = ('<svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
          'stroke-linejoin="round"><path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5Z"/></svg>')


def world_map():
    dots = (HERE / "content/world-dots.txt").read_text(encoding="utf-8").strip()
    hx, hy = PINS[0][1], PINS[0][2]
    arcs, pins = [], []
    for k, (name, x, y, (lx, ly, lw), hub) in enumerate(PINS):
        if not hub:
            mx, my = (hx + x) / 2, (hy + y) / 2
            lift = math.hypot(x - hx, y - hy) * 0.32 + 18
            arcs.append('<path pathLength="1" style="--k:%d" d="M%.1f %.1fQ%.1f %.1f %.1f %.1f"/>' % (k, hx, hy, mx, my - lift, x, y))
        cx, cy = lx + lw / 2, ly + 16
        pins.append(
            '<g class="pin%s" style="--k:%d;--dl:%.1fs"><path class="leader" d="M%.1f %.1fL%.1f %.1f"/>'
            '<circle class="halo" cx="%.1f" cy="%.1f" r="8"/><circle cx="%.1f" cy="%.1f" r="6"/>'
            '<g class="pin-label"><rect x="%d" y="%d" width="%d" height="32" rx="16"/><text x="%.1f" y="%d" text-anchor="middle">%s</text></g></g>'
            % (" hub" if hub else "", k, -0.7 * k, x, y, cx, cy, x, y, x, y, lx, ly, lw, cx, ly + 21, name))
    return ('<svg viewBox="0 0 1200 480" role="img" aria-labelledby="gmap-t gmap-d"><title id="gmap-t">Our growing global conversations</title>'
            '<desc id="gmap-d">A dotted world map linking the 4wellness home base in the United Kingdom with current conversations '
            'in the United States, Italy, Lebanon and the United Arab Emirates.</desc>'
            '<path class="gmap-dots" d="%s"/><g class="gmap-arcs">%s</g>%s</svg>' % (dots, "".join(arcs), "".join(pins)))


def global_page():
    path, root = "go-global/", "../"
    url = SITE + path
    title = "Global Corporate Wellbeing for International Teams | 4wellness"
    desc = ("Corporate wellbeing worldwide: keynotes, interactive workshops and multi-session programmes for companies "
            "with teams in one country or many, with presenters in nine languages.")
    items = [("Home", ""), ("Go global", path)]
    ring1 = ['<span class="pill" style="--a:%ddeg"><b>%s</b></span>' % (a, n) for a, n in [(200, "UK"), (20, "USA")]]
    ring2 = ['<span class="pill" style="--a:%ddeg"><b>%s</b></span>' % (a, n) for a, n in [(90, "Italy"), (210, "UAE"), (330, "Lebanon")]]
    orbit = ('<div class="phero-art orbit" aria-hidden="true">' + RIPPLES + '<span class="p-sun"></span>'
             '<span class="ring r2">' + "".join(ring2) + '</span><span class="ring r1">' + "".join(ring1) + '</span>'
             '<span class="orbit-core"><span class="logo"></span></span></div>')
    offer = [("Keynote presentation", "A fresh perspective on a wellbeing theme that matters to your organisation, brought to life through credible ideas and human stories.",
              "Take away new perspectives and practical ideas to reflect on."),
             ("Interactive workshop", "Space to take part through guided reflection, discussion and activities that help colleagues explore a topic together.",
              "Practise tools to use in everyday working life."),
             ("Multi-session programme", "A connected series that builds on learning over time, with themes and sessions shaped around different teams and locations.",
              "Build a shared wellbeing focus across your organisation.")]
    ocards = "".join('<article class="ocard" data-reveal style="--d:%dms"><span class="num">%02d</span><h3>%s</h3><p>%s</p><p class="outcome">%s</p></article>'
                     % (i * 110, i + 1, h, d, o) for i, (h, d, o) in enumerate(offer))
    countries = "".join("<li>%s%s</li>" % (n, " <small>%s</small>" % s if s else "") for n, s in COUNTRIES)
    langs = "".join('<li class="lang" data-reveal style="--d:%dms"><b lang="%s"%s>%s</b><span>%s</span></li>'
                    % (i * 60, code, ' dir="rtl"' if code == "ar" else "", hello, name) for i, (name, code, hello) in enumerate(LANGS))
    clocks = "".join('<li data-tz="%s"><span class="c-ico" aria-hidden="true">%s%s</span><span><b>%s</b><small>%s · <span class="c-state">Local time</span></small></span><time>--:--</time></li>'
                     % (tz, SUN_I, MOON_I, country, city) for country, city, tz in CLOCKS)
    contact_actions = (btn("Contact us here", mailto("4wellness global enquiry"), "yellow")
                       + tlink(EMAIL, "mailto:" + EMAIL, "↗")
                       + '<small>Or call <a href="tel:%s">%s</a>, or <a href="%s#quote">get a quote online</a></small>' % (PHONE_TEL, PHONE, root))
    body = f"""
  <section class="phero">
    <div class="shell phero-grid">
      <div class="phero-copy">
        {crumbs(items, root)}
        <p class="eyebrow" data-rise style="--d:60ms">Go global</p>
        <h1 class="ptitle" data-split="hero" style="--d:120ms">Corporate wellbeing.<br><em>Worldwide.</em></h1>
        <p class="plede" data-rise style="--d:400ms">For companies around the world and teams across multiple locations.</p>
        <p class="plede" data-rise style="--d:470ms">Bring your people together through engaging wellbeing experiences, shaped around their needs.</p>
        <div class="pactions" data-rise style="--d:580ms">
          {btn("Plan a global experience", "#contact")}
          {tlink("Explore the offer", "#global-offer", "↓", down=True)}
        </div>
        <p class="gtag" data-rise style="--d:700ms">Reflect, Connect, Discover.</p>
      </div>
      {orbit}
    </div>
  </section>

  <section class="section offer" id="global-offer">
    <div class="shell">
      <div class="section-top">
        <div><p class="eyebrow">Our international offer</p><h2 class="title" data-split>Three ways to support <em>your people.</em></h2></div>
        <p>From a single event to a programme across your organisation, we tailor the topic, presenter and format to your audience.</p>
      </div>
      <div class="offer-grid">{ocards}</div>
      <div class="sound" data-reveal>{EQ}<span><b>Optional live music.</b> Add moments for reflection and connection where they support your goals, or choose a session centred on presentation and participation.</span></div>
    </div>
  </section>

  <section class="section reach" id="global-reach">
    {WAVE}
    <div class="shell">
      <div class="section-top">
        <div><p class="eyebrow">Connecting across borders</p><h2 class="title" data-split>Our growing global <em>conversations.</em></h2></div>
        <p>We’re currently speaking with organisations in five countries. Wherever your company is based, we welcome the opportunity to work with you.</p>
      </div>
      <figure class="gmap" data-reveal>{world_map()}</figure>
      <div class="reach-foot">
        <div>
          <ul class="countries" aria-label="Conversations underway">{countries}</ul>
          <p class="reach-note">These countries reflect current conversations, not the limits of where we can work.</p>
        </div>
        <div class="stats">
          <div class="stat"><b data-count-to="5">5</b><span>countries in conversation</span></div>
          <div class="stat"><b data-count-to="9">9</b><span>presenter languages, with more to come</span></div>
        </div>
      </div>
    </div>
  </section>

  <section class="section langs-wrap" id="languages">
    <div class="shell langs-grid">
      <div>
        <p class="eyebrow">Presenter languages</p>
        <h2 class="title" data-split>Different languages.<br><em>A shared connection.</em></h2>
        <p style="margin-top:24px;max-width:460px">Tell us the languages your teams use and we’ll explore the right presenter and session options for your audience.</p>
        <p class="langs-note">Nine presenter languages, with more to come.</p>
      </div>
      <ul class="langs" aria-label="Presenter languages">{langs}</ul>
    </div>
  </section>

  <section class="section locs">
    {WAVE}
    <div class="shell locs-grid">
      <div class="locs-copy">
        <p class="eyebrow">International organisations</p>
        <h2 class="title" data-split>One organisation.<br><em>Many locations.</em></h2>
        <p class="lede">A shared wellbeing goal can connect teams across borders.</p>
        <p>We work with companies globally, from organisations based in one country to international businesses with teams across multiple locations.</p>
        <p>We can shape a coordinated approach across countries and offices, taking account of different audiences, languages, cultural contexts and time zones.</p>
        <p>For multilingual teams, we can discuss separate sessions or a combination of languages, subject to presenter availability and the agreed format.</p>
      </div>
      <div class="clocks" data-clocks data-reveal>
        <p class="clocks-h"><span class="live" aria-hidden="true"></span>Right now across our conversations</p>
        <ul>{clocks}</ul>
        <p class="clocks-note">Different time zones, one plan: sessions are scheduled around your teams.</p>
      </div>
    </div>
  </section>

  {cta(root, eyebrow="Let’s explore the possibilities", title="Interested in working <em>with us?</em>",
       paras=("Tell us where your people are, what matters to them and what you would like to achieve. One team or multiple locations, we’d love to hear from you.",
              "Presenter and partnership enquiries are welcome too."),
       actions=contact_actions, id_="contact")}
"""
    graph = [webpage(url, title, desc), crumbs_ld(items, url)]
    page(path, title, desc, body, graph=graph)


# ---------------------------------------------------------------- not found

def not_found_page():
    body = f"""
  <section class="phero">
    <div class="shell phero-grid">
      <div class="phero-copy">
        <p class="eyebrow" data-rise style="--d:0ms">Page not found</p>
        <h1 class="ptitle" data-split="hero" style="--d:120ms">This page hasn’t <em>grown yet.</em></h1>
        <p class="plede" data-rise style="--d:400ms">The page you’re looking for may have moved, or the link may be out of date. Try one of these instead.</p>
        <div class="nf-links" data-rise style="--d:540ms"><a href="/">Home</a><a href="/speakers/">Speakers</a><a href="/go-global/">Go global</a><a href="/blog/">Blog</a><a href="/#quote">Get a quote</a></div>
      </div>
      {GROW}
    </div>
  </section>
"""
    page("404.html", "Page not found | 4wellness", "This page could not be found.", body, graph=[], root="/", noindex=True)


def sitemap():
    rows = "".join("  <url><loc>%s</loc><lastmod>%s</lastmod></url>\n" % (u, TODAY) for u in SITEMAP)
    (HERE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' % rows, encoding="utf-8")
    print("wrote sitemap.xml with", len(SITEMAP), "addresses")


if __name__ == "__main__":
    speakers_page()
    for s in SPEAKERS:
        profile_page(s)
    presenters_page()
    blog_page()
    for p in POSTS:
        post_page(p)
    global_page()
    not_found_page()
    sitemap()
