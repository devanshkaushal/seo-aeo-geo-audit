# SEO · AEO · GEO audit

A one-file, no-dependency Python tool that checks a web page for three things at once:

- **SEO**: will search engines index and rank it?
- **AEO** (answer engine optimization): is it structured so Google can lift a direct answer from it?
- **GEO** (generative engine optimization): can ChatGPT, Perplexity, Gemini and Claude crawl it, understand who it's about, and cite it?

It runs up to 28 checks, from title length and canonical tags to JSON-LD entities, `sameAs` profiles, AI-crawler rules in robots.txt and `/llms.txt`, and gives a score out of 100 with what to fix.

## Usage

Requires Python 3.8+. Nothing to install.

```bash
python3 audit.py https://example.com/
python3 audit.py example.com/blog/my-post --json   # machine-readable
```

It exits with code `1` when any check fails, so you can run it in CI after a deploy.

## Example output

```
https://example.com/
Score: 84/100

SEO
  ✓ Title tag 30–65 characters  (52 chars: Example Studio | Brand identity for food startups)
  ! Meta description 70–160 characters  (41 chars)
  ✓ Exactly one H1  (1 found: Brand identity for food startups)
  ✓ Canonical URL set  (https://example.com/)
  ...

AEO
  ✓ Structured data (JSON-LD) present  (Organization, WebSite, FAQPage)
  ! Question-style subheadings  (0 of 4 H2s are questions)
  ...

GEO
  ✓ Person or Organization entity in schema  (Example Studio)
  ✗ Entity lists profiles in sameAs  (0 profile(s))
  ✓ AI search crawlers allowed  (allowed)
  ! /llms.txt available  (HTTP 404)

1 to fix, 3 worth a look.
```

`✓` pass · `!` worth a look · `✗` fix this

## What it checks

| Area | Checks |
|---|---|
| Technical | HTTP 200, HTTPS |
| SEO | Title and meta description length, one H1, canonical, indexable, `lang`, viewport, image alt text, Open Graph |
| AEO | JSON-LD present and valid, FAQ/Q&A markup, article author and dates, breadcrumbs, enough text, question-style headings |
| GEO | Person/Organization entity, `sameAs` profiles, `rel="me"` links, robots.txt, AI search crawlers allowed, training-crawler policy, sitemap, `/llms.txt` |

The full manual checklist, including what a script can't check (content quality, links, consistency across profiles), is in **[CHECKLIST.md](CHECKLIST.md)**.

## Related

- [llms-txt-wp](https://github.com/devanshkaushal/llms-txt-wp): WordPress plugin for `/llms.txt` and AI-crawler rules
- [entity-schema-wp](https://github.com/devanshkaushal/entity-schema-wp): WordPress plugin for Person/Organization schema with `sameAs`

## Limits

- It reads the HTML the server sends and doesn't run JavaScript, so content rendered only in the browser isn't seen (search crawlers have the same problem).
- It checks one page at a time.
- A high score means the basics are in place, not that a page will rank: content and links still decide that.

## License

MIT.

---

Made by **[Devansh Kaushal](https://devanshkaushal.com)**, search and audience strategist.
