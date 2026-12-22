# 4wellness homepage redesign concept

A homepage redesign concept for [4wellness](https://www.4wellness.co.uk), built to the 4wellness Brand Guidelines v1.3 and aimed at HR, people and wellbeing teams in large organisations.

It is a plain static website, `index.html` plus the `assets` folder, with no build step and no dependencies. Keyword research and the SEO work are in [SEO.md](SEO.md).

## Put it on GitHub

**Using the GitHub website**

1. Unzip the download.
2. Open your repository on github.com and choose **Add file → Upload files**.
3. Drag in everything inside the `4wellness` folder: `index.html`, the `assets` folder, `4wellness-demo.html`, `build.py` and this `README.md`.
4. Press **Commit changes**.

**Using the terminal**, from inside the unzipped `4wellness` folder:

```bash
git init -b main
git add .
git commit -m "Add 4wellness homepage redesign concept"
git remote add origin https://github.com/YOUR-ACCOUNT/YOUR-REPO.git
git push -u origin main
```

## Deploy on Vercel

1. Go to [vercel.com/new](https://vercel.com/new) and import the GitHub repository.
2. Leave **Framework Preset** as **Other**, and leave the build command and output directory empty.
3. Press **Deploy**.

Every push to `main` deploys again automatically.

## Edit the text

Press **Edit text** in the toolbar at the bottom of the page, click any text and type. Select words and press ⌘ or Ctrl + I for the coloured italic. Changes are saved in that browser only. **Copy edits** gives a list of every change to paste into `index.html`, and **Reset** puts the original text back.

## Before this becomes the live site

- **Search engines:** the `*.vercel.app` addresses are kept out of Google by a "noindex" header in `vercel.json`. Once you connect www.4wellness.co.uk in Vercel, that domain can be indexed with no changes. See the launch checklist in [SEO.md](SEO.md), especially the part about keeping the old site's pages.
- **Edit toolbar:** it hides itself on 4wellness.co.uk. To remove it everywhere, add `hidden` to `<div class="ed-ui" data-ed>` in `index.html`.
- **The quote form has no backend.** It shows a summary and opens a ready-written email to info@4wellness.co.uk. Connect it to a form service or CRM.
- **Content to confirm:** presenter tier names, the calendar ideas and dates, and the example wellness-day agenda.
- **Photos:** speaker portraits stand in for event photos in the wellness-day section.
- **Ripple statement:** it uses the wording proposed in section 13 of the brand guidelines, which is marked for consideration.
- **Still to add:** testimonials and client logos, and FAQ answers on insurance, accessibility and cancellation.

## Single-file preview

`4wellness-demo.html` has every image built in, so it can be emailed or opened without the `assets` folder. After changing `index.html` or `assets`, rebuild it with:

```bash
python3 build.py
```

## Files

- `index.html`: the page, with its styles and scripts
- `assets/`: images, icons, the share image (`og-image.jpg`) and the Poppins font files (`assets/fonts`, SIL Open Font Licence)
- `robots.txt` and `sitemap.xml`: for search engines
- `vercel.json`: hosting settings (noindex on vercel.app addresses, caching)
- `.vercelignore`: keeps the files below off the website
- `README.md`, `SEO.md`, `build.py` and `4wellness-demo.html`: project files, not deployed

## What's on the page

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
