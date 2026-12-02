# SEO, AEO and GEO checklist

A practical checklist for making a site rank in search and get cited by AI assistants. Items marked **(auto)** are checked by `audit.py`.

- **SEO** (search engine optimization): rank in Google and Bing.
- **AEO** (answer engine optimization): be the answer in featured snippets, People Also Ask and voice results.
- **GEO** (generative engine optimization): be understood and cited by ChatGPT, Perplexity, Gemini, Claude and Google's AI Overviews.

## 1. Technical foundation

- [ ] Every page returns HTTP 200 and is served over HTTPS **(auto)**
- [ ] Mobile-friendly layout with a viewport meta tag **(auto)**
- [ ] Core Web Vitals in the green (check PageSpeed Insights)
- [ ] XML sitemap submitted in Google Search Console and Bing Webmaster Tools
- [ ] Sitemap declared in robots.txt **(auto)**
- [ ] No important page blocked by robots.txt or `noindex` **(auto)**
- [ ] One canonical URL per page **(auto)**; no duplicate http/https or www/non-www versions

## 2. On-page SEO

- [ ] Unique title, 30–65 characters, main topic first **(auto)**
- [ ] Unique meta description, 70–160 characters, written to be clicked **(auto)**
- [ ] One H1 that says what the page is about **(auto)**
- [ ] Descriptive URL slugs (`/work/nutriflow/`, not `/?p=123`)
- [ ] Alt text on every meaningful image **(auto)**
- [ ] Open Graph title, description and image for link previews **(auto)**
- [ ] Internal links from related pages, with descriptive anchor text

## 3. Answer engines (AEO)

- [ ] Lead each page with a 1–2 sentence direct answer or summary ("In short")
- [ ] Use question-style H2s that match how people ask **(auto)**
- [ ] Answer each question in the first 40–60 words under its heading
- [ ] FAQ sections with `FAQPage` markup where they genuinely help **(auto)**
- [ ] Tables and lists for comparisons, steps and specs
- [ ] Articles marked up with author, `datePublished` and `dateModified` **(auto)**
- [ ] Breadcrumb markup **(auto)**

## 4. Generative engines (GEO)

- [ ] A `Person` or `Organization` entity in structured data on the homepage **(auto)**
- [ ] The entity lists every official profile in `sameAs` **(auto)**
- [ ] Visible `rel="me"` links to those profiles **(auto)**, and each profile links back
- [ ] Same name, photo and one-line description everywhere
- [ ] AI search crawlers (OAI-SearchBot, PerplexityBot, Claude-SearchBot…) allowed **(auto)**
- [ ] A deliberate policy for training crawlers (GPTBot, ClaudeBot, Google-Extended…) **(auto)**
- [ ] `/llms.txt` listing your key pages with one-line descriptions **(auto)**
- [ ] Specific, checkable facts: numbers with dates and sources, named tools, named people
- [ ] Cite your sources on the page; link to primary data
- [ ] Show who wrote it and why they're credible (author box, About page)
- [ ] Keep facts consistent between your site, profiles and press

## 5. Authority

- [ ] Earned links from trusted sites: your university, employers, press, partners
- [ ] Profiles on the platforms your audience uses, all linking to your site
- [ ] Original work others can reference: data, tools, case studies
- [ ] Update key pages at least yearly and show the updated date

## 6. Measure

- [ ] Google Search Console: impressions, clicks and queries for your name and topics
- [ ] Ask ChatGPT, Perplexity and Gemini about you or your topic each month; note which sources they cite
- [ ] Re-run `audit.py` after every redesign
