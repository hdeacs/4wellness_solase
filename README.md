# 4wellness homepage redesign concept

A homepage redesign concept for [4wellness](https://www.4wellness.co.uk), built to the 4wellness Brand Guidelines v1.3 and aimed at HR, people and wellbeing teams in large organisations.

## View it

- `4wellness-demo.html` is a single self-contained file with the images built in. Open it in any browser.
- `index.html` is the source. It loads its images from `assets/`.

## Edit the text

Press **Edit text** in the toolbar at the bottom of the page, click any text and type. Select words and press ⌘ or Ctrl + I for the coloured italic. Changes are saved in your browser. **Copy edits** gives you a list of every change, and **Reset** puts the original text back.

## Rebuild the single file

After changing `index.html` or anything in `assets/`, run:

```bash
python3 build.py
```

## What's on the page

1. Hero with the Reflect, Connect, Discover arch and a sprout of leaves from the 4wellness emblem growing from the word *feel*
2. For organisations: three principles
3. Experiences, and on-site vs online formats
4. Festival-style wellness days, with an example agenda
5. Speakers, as an image accordion
6. Wellbeing calendar of awareness dates across the year
7. Our belief, then a three-breath pause and the ripple statement
8. How it starts, and an FAQ
9. Enquire for a quote, a four-step form covering what affects the price
10. Resources: concept of the month and the blog

## Before this goes live

- **The quote form has no backend.** It shows a summary and opens a ready-written email to info@4wellness.co.uk. Connect it to a real form handler or CRM.
- **Illustrative content to confirm:** the presenter tier names, the calendar ideas and dates, and the example wellness-day agenda.
- **Speaker portraits stand in for event photos** in the wellness-day section. Replace them with real event photography.
- **The ripple statement** uses the wording proposed in section 13 of the brand guidelines, which is marked for consideration.
- **Still to add:** testimonials and client logos once available, and FAQ answers on insurance, accessibility and cancellation.
