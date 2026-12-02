#!/usr/bin/env python3
"""
seo-aeo-geo-audit: check one page for search (SEO), answer-engine (AEO)
and generative-engine (GEO) readiness. Standard library only.

    python3 audit.py https://example.com/
    python3 audit.py https://example.com/ --json
"""
import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser

UA = "seo-aeo-geo-audit/1.0 (+https://github.com/devanshkaushal/seo-aeo-geo-audit)"
AI_BOTS = {
    "search": ["OAI-SearchBot", "ChatGPT-User", "PerplexityBot", "Claude-SearchBot"],
    "training": ["GPTBot", "ClaudeBot", "Google-Extended", "CCBot"],
}


def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read(3_000_000).decode(r.headers.get_content_charset() or "utf-8", "replace")
            return r.status, dict(r.headers), body, r.geturl()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers or {}), "", url
    except Exception as e:  # network errors
        return 0, {}, str(e), url


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title, self.meta, self.links, self.jsonld = "", {}, [], []
        self.h1, self.h2, self.imgs, self.html_lang = [], [], [], ""
        self.canonical, self.rel_me = "", []
        self.text, self._stack, self._buf = [], [], ""
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag == "html":
            self.html_lang = a.get("lang", "")
        elif tag == "meta":
            key = (a.get("name") or a.get("property") or "").lower()
            if key:
                self.meta[key] = a.get("content", "")
        elif tag == "link":
            rel = a.get("rel", "").lower().split()
            if "canonical" in rel:
                self.canonical = a.get("href", "")
            if "me" in rel:
                self.rel_me.append(a.get("href", ""))
        elif tag == "a":
            self.links.append(a.get("href", ""))
            if "me" in a.get("rel", "").lower().split():
                self.rel_me.append(a.get("href", ""))
        elif tag == "img":
            self.imgs.append(a)
        elif tag == "script" and a.get("type", "").lower() == "application/ld+json":
            self._stack.append("jsonld")
            self._buf = ""
            return
        if tag in ("script", "style", "noscript", "svg"):
            self._skip += 1
        if tag in ("title", "h1", "h2"):
            self._stack.append(tag)
            self._buf = ""

    def handle_endtag(self, tag):
        if self._stack and (self._stack[-1] == tag or (tag == "script" and self._stack[-1] == "jsonld")):
            kind = self._stack.pop()
            t = re.sub(r"\s+", " ", self._buf).strip()
            if kind == "title":
                self.title = t
            elif kind == "h1":
                self.h1.append(t)
            elif kind == "h2":
                self.h2.append(t)
            elif kind == "jsonld":
                self.jsonld.append(self._buf)
                return
        if tag in ("script", "style", "noscript", "svg") and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if self._stack:
            self._buf += data
        if not self._skip:
            self.text.append(data)


def schema_types(blocks):
    types, nodes, errors = set(), [], 0
    for raw in blocks:
        try:
            data = json.loads(raw)
        except Exception:
            errors += 1
            continue
        stack = data if isinstance(data, list) else [data]
        while stack:
            n = stack.pop()
            if isinstance(n, dict):
                if "@graph" in n:
                    stack.extend(n["@graph"])
                t = n.get("@type")
                for x in (t if isinstance(t, list) else [t]):
                    if x:
                        types.add(x)
                if t:
                    nodes.append(n)
                for v in n.values():
                    if isinstance(v, (dict, list)):
                        stack.extend(v if isinstance(v, list) else [v])
            elif isinstance(n, list):
                stack.extend(n)
    return types, nodes, errors


def robots_rules(txt):
    """Map user-agent -> list of (directive, path)."""
    rules, agents, last_was_agent = {}, [], False
    for line in txt.splitlines():
        line = line.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        k, v = [s.strip() for s in line.split(":", 1)]
        k = k.lower()
        if k == "user-agent":
            if not last_was_agent:
                agents = []
            agents.append(v.lower())
            rules.setdefault(v.lower(), [])
            last_was_agent = True
        elif k in ("allow", "disallow"):
            for a in agents:
                rules[a].append((k, v))
            last_was_agent = False
    return rules


def blocked_root(rules, bot):
    r = rules.get(bot.lower(), rules.get("*", []))
    return any(k == "disallow" and v == "/" for k, v in r) and not any(k == "allow" and v == "/" for k, v in r)


class Report:
    def __init__(self):
        self.items = []

    def add(self, area, check, ok, detail="", weight=1):
        status = "pass" if ok is True else ("warn" if ok is None else "fail")
        self.items.append({"area": area, "check": check, "status": status, "detail": detail, "weight": weight})

    def score(self):
        total = sum(i["weight"] for i in self.items)
        got = sum(i["weight"] * (1 if i["status"] == "pass" else 0.5 if i["status"] == "warn" else 0) for i in self.items)
        return round(100 * got / total) if total else 0


def audit(url):
    rep = Report()
    status, headers, body, final = fetch(url)
    origin = "{0.scheme}://{0.netloc}".format(urllib.parse.urlparse(final))
    rep.add("Technical", "Page loads (HTTP 200)", status == 200, f"HTTP {status}" if status else f"could not connect: {body[:120]}", 3)
    if status != 200:
        return rep, {"url": url}
    rep.add("Technical", "Served over HTTPS", final.startswith("https://"), final, 2)

    p = Page()
    p.feed(body)
    text = re.sub(r"\s+", " ", " ".join(p.text)).strip()
    words = len(text.split())

    # --- SEO basics
    tl = len(p.title)
    rep.add("SEO", "Title tag 30–65 characters", True if 30 <= tl <= 65 else (None if tl else False), f"{tl} chars: {p.title[:80]}", 2)
    d = p.meta.get("description", "")
    rep.add("SEO", "Meta description 70–160 characters", True if 70 <= len(d) <= 160 else (None if d else False), f"{len(d)} chars", 2)
    rep.add("SEO", "Exactly one H1", len(p.h1) == 1, f"{len(p.h1)} found" + (f": {p.h1[0][:60]}" if p.h1 else ""), 2)
    rep.add("SEO", "Canonical URL set", bool(p.canonical), p.canonical or "missing", 2)
    robots_meta = p.meta.get("robots", "")
    rep.add("SEO", "Page is indexable", "noindex" not in robots_meta.lower(), robots_meta or "no robots meta (indexable)", 3)
    rep.add("SEO", "<html lang> set", bool(p.html_lang), p.html_lang or "missing", 1)
    rep.add("SEO", "Viewport meta (mobile)", "viewport" in p.meta, "", 1)
    no_alt = [i for i in p.imgs if not i.get("alt") and i.get("role") != "presentation" and i.get("alt") != ""]
    rep.add("SEO", "Images have alt text", True if not no_alt else (None if len(no_alt) <= 2 else False), f"{len(no_alt)} of {len(p.imgs)} missing alt", 1)
    rep.add("SEO", "Open Graph title and image", bool(p.meta.get("og:title") and p.meta.get("og:image")), "", 1)

    # --- AEO: answerable, structured content
    types, nodes, bad = schema_types(p.jsonld)
    rep.add("AEO", "Structured data (JSON-LD) present", bool(types), ", ".join(sorted(types)) or "none", 3)
    rep.add("AEO", "JSON-LD parses without errors", bad == 0, f"{bad} invalid block(s)" if bad else "", 2)
    rep.add("AEO", "FAQ or Q&A markup", True if {"FAQPage", "QAPage"} & types else None, "optional, helps answer engines", 1)
    article = {"Article", "BlogPosting", "NewsArticle", "TechArticle"} & types
    if article:
        an = next(n for n in nodes if (set(n["@type"]) if isinstance(n["@type"], list) else {n["@type"]}) & article)
        rep.add("AEO", "Article has author and dates", bool(an.get("author") and an.get("datePublished")), "", 2)
        rep.add("AEO", "Article shows a modified date", bool(an.get("dateModified")), "", 1)
    rep.add("AEO", "Breadcrumb markup", True if "BreadcrumbList" in types else None, "", 1)
    rep.add("AEO", "Enough text to answer from (300+ words)", True if words >= 300 else None, f"{words} words", 1)
    q_heads = [h for h in p.h2 if h.endswith("?")]
    rep.add("AEO", "Question-style subheadings", True if q_heads else None, f"{len(q_heads)} of {len(p.h2)} H2s are questions", 1)

    # --- GEO: entity and AI-crawler readiness
    ent = [n for n in nodes if n.get("@type") in ("Person", "Organization") or (isinstance(n.get("@type"), list) and {"Person", "Organization"} & set(n["@type"]))]
    same = [s for n in ent for s in (n.get("sameAs") or [])]
    rep.add("GEO", "Person or Organization entity in schema", bool(ent), ent[0].get("name", "") if ent else "missing", 3)
    rep.add("GEO", "Entity lists profiles in sameAs", True if len(same) >= 2 else (None if same else False), f"{len(same)} profile(s)", 2)
    rep.add("GEO", 'Visible rel="me" profile links', True if p.rel_me else None, f"{len(p.rel_me)} found", 1)

    rs, _, rtxt, _ = fetch(origin + "/robots.txt")
    rep.add("GEO", "robots.txt exists", rs == 200, f"HTTP {rs}", 1)
    rules = robots_rules(rtxt if rs == 200 else "")
    blocked_search = [b for b in AI_BOTS["search"] if blocked_root(rules, b)]
    blocked_train = [b for b in AI_BOTS["training"] if blocked_root(rules, b)]
    rep.add("GEO", "AI search crawlers allowed", not blocked_search, ("blocked: " + ", ".join(blocked_search)) if blocked_search else "allowed", 3)
    stated = any(b.lower() in rules for b in AI_BOTS["training"])
    rep.add("GEO", "AI training policy stated", True if stated else None,
            ("blocked: " + ", ".join(blocked_train)) if blocked_train else ("allowed explicitly" if stated else "no explicit rules (allowed by default)"), 1)
    rep.add("GEO", "Sitemap declared in robots.txt", "sitemap:" in rtxt.lower(), "", 1)
    ls, lh, ltxt, _ = fetch(origin + "/llms.txt")
    rep.add("GEO", "/llms.txt available", True if ls == 200 and ltxt.lstrip().startswith("#") else None, f"HTTP {ls}", 1)

    return rep, {"url": final, "title": p.title, "words": words, "schema_types": sorted(types)}


def main():
    ap = argparse.ArgumentParser(description="Audit a page for SEO, AEO and GEO readiness.")
    ap.add_argument("url")
    ap.add_argument("--json", action="store_true", help="print JSON instead of a table")
    args = ap.parse_args()
    url = args.url if re.match(r"^https?://", args.url) else "https://" + args.url
    rep, info = audit(url)
    if args.json:
        print(json.dumps({"score": rep.score(), **info, "checks": rep.items}, indent=2))
        return
    icon = {"pass": "✓", "warn": "!", "fail": "✗"}
    print(f"\n{info.get('url', url)}\nScore: {rep.score()}/100\n")
    area = None
    for i in rep.items:
        if i["area"] != area:
            area = i["area"]
            print(f"\n{area}")
        print(f"  {icon[i['status']]} {i['check']}" + (f"  ({i['detail']})" if i["detail"] else ""))
    fails = [i for i in rep.items if i["status"] == "fail"]
    print(f"\n{len(fails)} to fix, {sum(i['status'] == 'warn' for i in rep.items)} worth a look.\n")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
