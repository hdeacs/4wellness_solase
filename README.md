# 4wellness website redesign concept

A redesign concept for the whole [4wellness](https://www.4wellness.co.uk) website, built to the 4wellness Brand Guidelines v1.3 and aimed at HR, people and wellbeing teams in large organisations.

It is a plain static website with no dependencies, and Vercel needs no build step: every page is a finished HTML file in the repository. Keyword research and the SEO work are in [SEO.md](SEO.md).

## Pages

| Address | Page |
|---|---|
| `/` | Homepage (`index.html`, written by hand) |
| `/speakers/` | Speaker network, with a filter for speakers and musicians |
| `/speakers/philippa-forrester/` and the other speakers | A profile page for each speaker |
| `/speakers/coming-soon/` | More speakers coming soon, and becoming a presenter |
| `/blog/` | The blog |
| `/blog/wellness-the-origin-and-meaning/` | The first article |
| `/go-global/` | International work: the offer, a map of current conversations, presenter languages and local times |
| `404.html` | Shown for any address that doesn't exist |

The old site's addresses (`/speakers/profile/?speaker=…` and `/blog/post/?slug=…`) redirect permanently to the new ones, set in `vercel.json`.

## Add a speaker or an article

The speaker pages, blog pages, Go global page and `sitemap.xml` are written by `build_pages.py` from the files in `content/`:

- **Speakers:** `content/speakers.json`. Each speaker has a name, a `slug` (the page address), `kind` (`speaker` or `musician`), a role, themes separated by ` · `, a photo in `assets/` (square, 720 × 720 works well), the photo's description for screen readers, a description, and `published`.
- **Articles:** `content/blogs.json`. Each article has a title, slug, date (`YYYY-MM-DD`), author (`Name - Role`), a one-line excerpt, the body as HTML, and `published`. Optional extras: `timeline` (the "at a glance" panel), `pullquote` (a quotation from the article to show large) and `art` (the cover wording).

After changing anything in `content/`, the page text in `build_pages.py`, or the header or footer in `index.html`, run:

```bash
python3 build_pages.py
```

Then commit the changed files. The header, menu and footer of every page are copied from the blocks marked `shared:header` and `shared:footer` in `index.html`, so change them there.

## Put it on GitHub

**Using the GitHub website**

1. Unzip the download.
2. Open your repository on github.com and choose **Add file → Upload files**.
3. Drag in everything inside the `4wellness` folder, including the `assets`, `content`, `speakers`, `blog` and `go-global` folders.
4. Press **Commit changes**.

**Using the terminal**, from inside the unzipped `4wellness` folder:

```bash
git init -b main
git add .
git commit -m "Add 4wellness website redesign concept"
git remote add origin https://github.com/YOUR-ACCOUNT/YOUR-REPO.git
git push -u origin main
```

## Deploy on Vercel

1. Go to [vercel.com/new](https://vercel.com/new) and import the GitHub repository.
2. Leave **Framework Preset** as **Other**, and leave the build command and output directory empty.
3. Press **Deploy**.

Every push to `main` deploys again automatically.

## Edit the text

Press **Edit text** in the toolbar at the bottom of any page, click any text and type. Select words and press ⌘ or Ctrl + I for the coloured italic. Changes are saved in that browser only, and text that appears on several pages, such as the footer, changes everywhere it appears. **Copy edits** gives a list of the changes on that page to paste into `index.html`, `content/` or `build_pages.py`, and **Reset** puts the page's original text back.

## Before this becomes the live site

- **Search engines:** the `*.vercel.app` addresses are kept out of Google by a "noindex" header in `vercel.json`. Once you connect www.4wellness.co.uk in Vercel, that domain can be indexed with no changes. See the launch checklist in [SEO.md](SEO.md), especially the part about keeping the old site's pages.
- **Edit toolbar:** it hides itself on 4wellness.co.uk. To remove it everywhere, add `hidden` to `<div class="ed-ui" data-ed>` in `index.html` and run `python3 build_pages.py`.
- **The quote form has no backend.** It shows a summary and opens a ready-written email to info@4wellness.co.uk. Connect it to a form service or CRM.
- **Content to confirm:** presenter tier names, the calendar ideas and dates, the example wellness-day agenda, and the new wording on the inner pages: the three "how we match a speaker" steps, the presenter checklist ("Helpful to include") and the Planning an event card on the coming-soon page.
- **Go global map:** the pins show the five countries the current site lists. Update `PINS`, `COUNTRIES` and `CLOCKS` in `build_pages.py` as conversations change.
- **Photos:** speaker portraits stand in for event photos in the wellness-day section.
- **Ripple statement:** it uses the wording proposed in section 13 of the brand guidelines, which is marked for consideration.
- **Still to add:** testimonials and client logos, and FAQ answers on insurance, accessibility and cancellation.

## Single-file preview

`4wellness-demo.html` is the homepage with every image built in, so it can be emailed or opened without the `assets` folder. Its links to the other pages only work next to the rest of the site. After changing `index.html` or `assets`, rebuild it with:

```bash
python3 build.py
```

## Files

- `index.html`: the homepage
- `speakers/`, `blog/`, `go-global/` and `404.html`: the other pages, written by `build_pages.py`
- `assets/css/site.css`: the styles every page shares; `assets/css/pages.css`: styles for the pages other than the homepage
- `assets/js/site.js`: the scripts every page shares (motion, menu, edit toolbar, quote form); `assets/js/pages.js`: the speaker filter, counters, local times and share buttons
- `assets/`: images, icons, the share image (`og-image.jpg`) and the Poppins font files (`assets/fonts`, SIL Open Font Licence)
- `robots.txt` and `sitemap.xml`: for search engines
- `vercel.json`: hosting settings (addresses end in `/`, redirects from the old site's addresses, noindex on vercel.app addresses, caching)
- `.vercelignore`: keeps the files below off the website
- `README.md`, `SEO.md`, `build.py`, `build_pages.py`, `content/` and `4wellness-demo.html`: project files, not deployed

## What's on the homepage

1. Hero with the Reflect, Connect, Discover arch and a sprout of leaves from the 4wellness emblem growing from the word *feel*
2. For organisations: three principles
3. Experiences, and on-site vs online formats
4. Festival-style wellness days, with an example agenda
5. Speakers, as an image accordion
6. Wellbeing calendar of awareness dates across the year
7. Our belief, then a three-breath pause and the ripple statement
8. How it starts, and an FAQ
9. Enquire for a quote: a four-step form covering what affects the price
10. Resources: concept of the month and the blog

## What's on the other pages

- **Speakers:** a fan of speaker portraits in the hero; arch-shaped cards that turn from the brand's teal to full colour on hover, with a filter for speakers and musicians; a card for speakers coming soon; how a speaker is matched, in three steps.
- **Speaker profiles:** a large arch portrait with the sun behind it, the speaker's role, themes and description, an email button that names the speaker, the availability note, three booking steps and more voices from the network.
- **Coming soon:** the 4wellness leaves growing in the hero; one card for organisations planning an event and one for people who would like to present, with what to include when they get in touch.
- **Blog:** a slowly turning badge, the latest article, and the titles coming next.
- **Article:** a cover where "well + ness" joins into one word, a readable column with a drop cap and pull quote, an "at a glance" timeline, share buttons and the author.
- **Go global:** the five countries orbiting the emblem; the three formats; a dotted world map with lines drawing out from the UK; greetings in the nine presenter languages; live local times in each country.
- **Not found:** "This page hasn't grown yet", with links back into the site.

Every page ends with a panel leading to the quote form.
