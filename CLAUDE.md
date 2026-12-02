# ThinkAI website (www.thinkai.team)

## What this is

Marketing site for ThinkAI, an AI growth studio for service businesses (Port Richey, FL).
Plain static HTML, one CSS file, one JS file. No build step, no package manager, no
dependencies. The local folder is still called `thinkai-mockup` for historical reasons;
the GitHub repo is `thinkai-julia/thinkai-website`.

## How it runs

- **Hosting:** Render static site, publish path `./`, deployed from `main`. There is no
  `render.yaml` in the repo; the service is configured in the Render dashboard. Treat every
  push to `main` as a production deploy (the sibling repos `consumer-guards-website` and
  `profarma-direct-website` were cloned from this setup and document the same scheme).
- **Redirects:** `_redirects` maps the old flat URLs (`/service-*.html`, `/services.html`)
  to `/services/<slug>/`. The small `service-*.html` and `services.html` files in the root
  are meta-refresh fallbacks for the same URLs. Keep both in step; do not delete either.
- **Analytics:** GA4 tag `G-S3ER8BW5N4` in every page head, plus a Bing verification meta tag.
- **SEO files:** `sitemap.xml`, `robots.txt`, `llms.txt` are hand-maintained and must be
  updated whenever a page is added or removed.

## Automated content pipeline (lives outside this repo)

Claude Code cloud sessions commit straight to `main` as author `Claude <noreply@anthropic.com>`
with a `Claude-Session: https://claude.ai/code/session_...` trailer. Two jobs have been running:

- **Weekly blog post** (Mondays; ran 2026-10-26, 11-02, 11-09, 11-16, 11-30). Each post
  touches exactly four files: new `blog/<slug>/index.html`, a card in `blog/index.html`,
  one line in `llms.txt`, one `<url>` block in `sitemap.xml`.
- **AI Tools directory batches** (daily 2026-10-21 to 10-29, none since). Each adds
  `div.tool-card` entries inside the matching `section`/`h3.subcat-title` of `ai-tools/index.html`.

The schedules and prompts for these jobs live in claude.ai scheduled tasks, not here.
Do not restructure `blog/index.html`, `ai-tools/index.html`, `llms.txt` or `sitemap.xml`
without keeping those jobs in mind. Always `git pull` before working; the local checkout
falls behind as the pipeline pushes.

## Structure

```
index.html, about.html, contact.html, faq.html, privacy.html, terms.html
services/index.html + services/<slug>/index.html      8 service pages
blog/index.html + blog/<slug>/index.html               21 posts
ai-tools/index.html                                    one page, ~4,200 tool cards (1.4 MB)
css/site.css  js/site.js                               hand-maintained, shared by every page
assets/img  assets/video  assets/logo                  48 MB of brand media (webp, mp4, png)
_redirects, sitemap.xml, robots.txt, llms.txt
tools/check_links.py                                   pre-push check (see below)
```

## Conventions and Julia's rulings

- **Hyphens, never em dashes, in visible copy.** Commit b79c4b3 (2026-08-29): "Replace all em
  dashes with regular hyphens site-wide. Applies to visible copy across every HTML page,
  llms.txt, and the one user-facing string in js/site.js (the contact form's email subject
  line). Code comments in css/site.css and js/site.js are left as-is since they're not
  rendered content."
- **AI Tools directory:** only real tools with working URLs and accurate one-line descriptions
  (cleanup 3a7d27e). Tools are grouped into logical subcategories (`h3.subcat-title`) within
  category sections. Tools with a free tier carry a pink "Free Plan" badge (e555722).
- **Blog listing** is a 4-column card grid (f979252).
- **Footer** carries Instagram, Facebook, YouTube and LinkedIn links and the expanded tagline.
- **New page checklist:** canonical + OG/Twitter meta, GA4 snippet, entry in `sitemap.xml`,
  entry in `llms.txt`, nav/footer link where relevant.
- Every page is a complete standalone HTML file; there is no shared template. Site-wide
  changes (nav, footer) mean editing every page.

## Checks

```
python3 tools/check_links.py
```

Confirms every local href/src/poster, CSS `url()`, sitemap `<loc>` and llms.txt link
resolves to a file in the repo, and lists assets no page references. Exit code 1 on any
broken reference. Run it before pushing to `main`.

## Skills

No project-specific skills in `.claude/skills/`. The global skill `thinkai-instagram-growth`
(`~/.claude/skills/`) holds ThinkAI's brand positioning, voice and visual identity and is the
reference for on-brand copy.

## Open questions and not done

- The AI Tools batch job has been silent since 2026-10-29 and the blog job skipped
  2026-11-23. Check the scheduled tasks in claude.ai if that was not intended.
- `ai-tools/index.html` is one 1.4 MB page. Splitting it per category would help load time
  and SEO, but the batch job writes into it, so change both together.
- `assets/logo/lockup-light.png` and `assets/logo/social-light.png` are not referenced by
  any page. Kept as brand assets.
