# SEO and keyword research

Keyword research and on-page SEO for the 4wellness website, December 2026.

**How the research was done:** I searched the UK results for each service 4wellness sells on 22 December 2026, and noted who ranks and how crowded each search is. I didn't use a keyword-volume tool, so the priorities below are based on buyer intent and competition, not on measured search volumes. Before you invest in new pages, check volumes in Google Keyword Planner (free with a Google Ads account). Once the site is live, use Search Console.

## What the search results show

- **Broad terms are owned by insurers and big health providers.** "Workplace wellbeing workshops" and similar searches are led by AXA Health, Westfield Health, Vitality and Health Assured. A new homepage won't outrank them quickly.
- **"Wellbeing speakers" is owned by speaker agencies,** such as Speaker Agency, Speakers Corner, PepTalk, A-Speakers and Champions. The way in is individual speaker pages, which can rank for people searching the speakers' names.
- **Festival-style wellbeing days are wide open.** The results are a mix of event agencies, listicles and one university's own news story about its staff wellbeing festival. No provider owns this search, and it's what makes 4wellness different.
- **Music-led wellbeing at work is a fragmented niche,** with choirs, sound baths and small music workshops. Few rivals combine credible wellbeing talks with live music.
- **2027 wellbeing calendars barely exist yet.** Most results are still 2026 calendars, so a 2027 page published early has a real chance.
- **Pricing searches get answers from rivals.** Several London providers publish "from £" prices, and agencies explain what affects speaker fees. An FAQ that explains the price factors meets that need without publishing prices.

## Keyword map

| Theme | Example searches | What the searcher wants | Competition | Priority | Where it's targeted now |
|---|---|---|---|---|---|
| Wellness days | staff wellbeing day, wellness day for employees, corporate wellness day, staff wellbeing festival, wellbeing day ideas for staff | To book or plan a day | Low to medium | **Highest opportunity** | Wellness days section, H1, title, FAQ, structured data |
| Awareness days and calendar | wellbeing calendar 2027, Mental Health Awareness Week ideas for work, Time to Talk Day ideas for work, Stress Awareness Month activities | Ideas, seasonal | Low for 2027 | **High, time-sensitive** | Calendar section, new awareness-day FAQ |
| Music and wellbeing | live music wellbeing workshop, music wellbeing session for teams | To book something different | Low to medium | **High, unique angle** | Belief section, wellness days, speakers |
| Wellbeing workshops | workplace wellbeing workshops, employee wellbeing workshops, online wellbeing workshops, on-site wellbeing workshops | To book | High | High (core service), slow to win | Title, H1, experiences, online and on-site cards, structured data |
| Talks and speakers | wellbeing speakers UK, inspirational speakers, wellbeing keynote, mental health speakers for companies | To book | High | Medium. Win with speaker pages | Speakers section, H1, structured data |
| Cost | how much does a wellbeing workshop cost, wellbeing speaker fees | Research before buying | Medium | Medium | First FAQ, quote form |
| London | wellbeing workshops London, corporate wellbeing London | To book locally | Medium (marketplaces) | Medium, needs the service area confirmed | Address in structured data |
| Brand | 4wellness | To find you | Low | Protect | Title, site name, structured data |

UK buyers write "wellbeing" as one word and use "wellness" mostly for "wellness day". The copy follows that.

## What I changed on the site

- **Page title:** Workplace Wellbeing Workshops, Talks & Wellness Days | 4wellness.
- **Meta description:** rewritten around workshops, talks, wellness days, online or on-site, speakers and live music, at 144 characters.
- **Main heading (H1):** the small label above the tagline is now the H1: "Workplace wellbeing talks, workshops and wellness days". The tagline "Wellbeing people feel, remember and act on." looks exactly the same.
- **Section labels and headings:** reworded around the keyword map. For example, "Workplace wellbeing experiences", "Wellbeing and inspirational speakers", "Workplace wellbeing calendar", "On-site wellbeing sessions" and "Online wellbeing sessions".
- **FAQ:** the cost question now matches how people search ("How much does a wellbeing workshop or wellness day cost?"). A new question covers awareness days.
- **Structured data (JSON-LD):** describes 4wellness as an organisation, with its address, phone, email and four services, plus the website, the page and the FAQ. The FAQ data is built from the visible text, so the two match. Google now shows FAQ rich results mainly for government and health sites, but the data still helps search engines and AI answers understand the page. If you edit an FAQ in the page, edit it in the JSON-LD block too.
- **Canonical address:** set to https://www.4wellness.co.uk/.
- **Share previews:** Open Graph and X (Twitter) tags, with a 1200 × 630 share image (`assets/og-image.jpg`).
- **robots.txt and sitemap.xml:** added.
- **No duplicate in Google:** the `*.vercel.app` addresses send a "noindex" header (set in `vercel.json`). Only the real domain can appear in Google, and it needs no change when you connect it.
- **Speed:** the Poppins font is now served from the site instead of Google Fonts. The three fonts used at the top of the page are preloaded, and fonts and images are cached. This also means visitors' browsers no longer contact Google, which suits UK privacy rules.
- **Edit toolbar:** hidden automatically on 4wellness.co.uk, so it never appears on the live site.

### The other pages

- **One address per page.** The old site built its speaker and article pages in the browser from one address each (`/speakers/profile/?speaker=…`, `/blog/post/?slug=…`), so search engines saw little on them. Each speaker and article now has its own address and a complete page that loads without JavaScript, for example `/speakers/philippa-forrester/`.
- **Titles and descriptions** for every page, written around the keyword map: for example "Wellbeing Speakers and Musicians for Workplace Events" for `/speakers/` and "Global Corporate Wellbeing for International Teams" for `/go-global/`.
- **Structured data:** `ProfilePage` and `Person` for each speaker, `Blog` and `BlogPosting` for the blog and the article, a list of speakers on `/speakers/`, and breadcrumbs on every page.
- **Breadcrumbs** at the top of every page, and the current page marked in the menu.
- **Redirects:** the old addresses send visitors and search engines to the new pages with a permanent redirect, so existing rankings carry over.
- **sitemap.xml** lists all ten pages. `build_pages.py` writes it.
- **Not found page:** `404.html`, kept out of search results.

Lighthouse (mobile) on the new pages: performance 97–99, accessibility 96, best practices 100, SEO 100. Accessibility is 96 for the same brand-colour reason as the homepage.

### Lighthouse scores (mobile)

| | Before | After |
|---|---|---|
| SEO | 60 | **100** |
| Performance | 92 | **98** |
| First content shown | 2.4 s | **1.5 s** |
| Largest content shown | 2.4 s | **2.0 s** |
| Layout shift | 0.039 | **0** |
| Accessibility | 96 | 96 |
| Best practices | 100 | 100 |

Accessibility stays at 96 because white text on the brand teal (#148F77) has a contrast ratio of 4.0:1, below the 4.5:1 that small text needs. It doesn't affect ranking. Using the brand's Deep Teal (#006B5A) behind small white text would fix it, so it's a brand decision.

## Before the site goes live on 4wellness.co.uk

1. **Your existing pages are kept.** Every page the current site has (`/speakers/`, the four speaker profiles, `/speakers/coming-soon/`, `/blog/`, the first article and `/go-global/`) is rebuilt on the new site. The old profile and article addresses (`/speakers/profile/?speaker=…` and `/blog/post/?slug=…`) redirect permanently to the new ones, set in `vercel.json`. Before switching the domain, crawl the current site once more in case pages have been added since 23 December 2026.
2. **Set up Google Search Console** for the domain, submit `https://www.4wellness.co.uk/sitemap.xml`, and request indexing of the homepage.
3. **Create a Google Business Profile** for the Paul Street office. That's how you appear in map results for searches like "wellbeing workshops London".
4. **Confirm the service area** (London, UK-wide, international online?). Then say it in the copy and add it to the structured data as `areaServed`.
5. **Add social profiles** (LinkedIn and others) to the structured data as `sameAs`.
6. **Connect the quote form** to a form service or CRM.
7. **Add analytics with cookie consent** if you want measurement. The footer currently says "no tracking cookies".
8. **Remove the "Prototype website" label** from the footer.
9. **Check the site address.** If the live address isn't `https://www.4wellness.co.uk/`, find and replace it in `index.html`, `build_pages.py` (`SITE`), `robots.txt` and this file, then run `python3 build_pages.py`.

## Content to create next, in priority order

1. **A wellness days page** (`/wellness-days/`, made the same way as the other pages in `build_pages.py`) with example agendas, photos from real events, and an FAQ. This targets the biggest opening.
2. **A 2027 workplace wellbeing calendar page** (`/wellbeing-calendar-2027/`). Publish it in January, check every date with the organisers, and update it each year.
3. **Seasonal idea posts**, published 6–8 weeks before each date: Time to Talk Day (early February), Stress Awareness Month (April), Mental Health Awareness Week (May) and World Mental Health Day (10 October).
4. **A workshops page** (`/workshops/`) covering topics, group size (25–30), and online and on-site delivery.
5. **A music and wellbeing at work page**, built around the live-music angle no rival owns.
6. **A cost guide**: "How much does a workplace wellbeing workshop cost?" It can explain the price factors without publishing prices.

Each new page needs its own title, description, H1, canonical address and a line in `sitemap.xml`.

## Getting other sites to link to you

- List 4wellness on event-supplier marketplaces that rank for London wellbeing searches, such as Hire Space and Add to Event.
- Partner with speaker agencies so your speakers' agency profiles link back to you.
- After each event, publish a short case study and share it on LinkedIn, with the client's permission.
- Collect testimonials and Google reviews once events have run. Never publish made-up ones.

## Sources

- Workplace wellbeing workshops: [AXA Health](https://axahealth.co.uk/business/wellbeing), [Westfield Health](https://www.westfieldhealth.com/business/our-solutions/wellbeing-workshops-and-webinars), [Health Assured](https://healthassured.org/corporate-wellbeing-workshops), [Vitality](https://www.vitality.co.uk/business/at-work/optional-services/workshops/buzz/), [British Safety Council](https://www.britsafe.org/p/workplace-wellbeing-course-for-employees)
- Wellbeing days and festivals: [Eventurous](https://www.eventurous.co.uk/corporate-wellbeing-activities/), [University of Sussex staff wellbeing festival](https://staff.sussex.ac.uk/news/article/65120-sunshine-and-smiles-celebrating-our-inaugural-all-staff-wellbeing-festival-2024), [National Grid](https://www.nationalgrid.com/stories/community-spirit-stories/looking-after-workplace-wellbeing-wfh-world), [Perkbox](https://perkbox.com/resources/blog/wellbeing-days)
- Speakers: [Speaker Agency](https://speakeragency.co.uk/wellbeing-speakers), [Speakers Corner](https://www.speakerscorner.co.uk/health-wellbeing), [PepTalk](https://getapeptalk.com/topic/workplace-wellbeing), [A-Speakers](https://www.a-speakers.com/topic/workplace-wellbeing), [Champions Speakers](https://champions-speakers.co.uk/node/22360)
- Calendars and awareness days: [awarenessdays.com](https://www.awarenessdays.com/awareness-days-calendar/world-wellbeing-week/), [Howden 2026 calendar](https://www.howdengroup.com/uk-en/employee-wellbeing-calendar-2026), [Retail Trust](https://www.retailtrust.org.uk/wellbeing-calendar-2026/2070.article), [Mental Health Foundation workplace hub](https://www.mentalhealth.org.uk/mhaw/workplace-supporter), [Mind Time to Talk Day pack](https://www.mind.org.uk/media/v23hzqfx/time-to-talk-day-2026-employers-pack.pdf)
- Music and wellbeing: [Music in Offices](https://www.musicinoffices.com/workshops), [Rock Choir](https://rockchoir.com/?p=8809), [ClassBento workplace sound bath](https://classbento.co.uk/c/zy3x)
- Pricing in London: [Hire Space](https://hirespace.com/c/suppliers/event-experiences/team-pamper), [Add to Event](https://addtoevent.co.uk/suppliers/the-holistic-workshop), [ClassBento](https://classbento.co.uk/health-and-wellbeing-classes-london)
