# CVN-1701: where we left off (2026-12-06, ~2am)

## Live right now
- https://aimana.org/1701/ (campaign) and https://aimana.org/1701/press/ (press kit)
- Home page card links to /1701/
- https://cvn1701.com and www → **302** redirect to aimana.org/1701 + path (Cloudflare redirect rule plus placeholder A/AAAA records)
- press@cvn1701.com and stories@cvn1701.com forward to Gmail (Cloudflare Email Routing). The site already uses these addresses.
- **Not tested yet:** send one email to each address from a non-Gmail account and confirm both arrive.

## Step 2: make cvn1701.com the campaign's own site

### Decisions
1. ~~Repo public or private?~~ **Private** (decided 2026-12-06). `drafts/` moves into the new repo.
2. ~~Top-left?~~ **"Number Her 1701"** as the site name, with "by Aiman Al-Khazaali" in the footer (decided 2026-12-06).

All decisions made. Next session: run the plan below.
3. ~~www vs. bare?~~ **Bare domain**: cvn1701.com is the main address and www redirects to it (decided 2026-12-06).

### Plan
1. New repo `aimana007/cvn1701` at `~/git/cvn1701`
   - `1701/index.html` → `/index.html`, `1701/press/index.html` → `/press/index.html`
   - Copy `images/og-1701.jpg`, the favicons, and the fonts and styles the pages use
   - Its own `sitemap.xml`, `robots.txt`, `wrangler.jsonc` (assets dir = repo root), and `.assetsignore` (hide .git, config files, drafts)
   - Move `drafts/` there (unless the repo is public)
2. New Worker `cvn1701` with Workers Builds deploying from `main`. **Manual step:** connect the repo in the Cloudflare dashboard (about two clicks).
3. DNS switchover on cvn1701.com (zone `f23f912311c39e78035d80e91cf66607`):
   - Delete the redirect rule (dynamic redirect ruleset) and the four placeholder A/AAAA records
   - Add cvn1701.com and www as custom domains on the new Worker
   - **Don't touch** the MX/SPF records (email routing)
4. Switch every URL to https://cvn1701.com/: canonical, og:url, og:image, the share-button text, the press kit links and the home page card on aimana.org
5. aimana.org cleanup:
   - `_redirects`: `/1701` → https://cvn1701.com/ 301 and `/1701/*` → https://cvn1701.com/:splat 301
   - Remove the `1701/` folder and `images/og-1701.jpg`
   - Remove the /1701 entries from the sitemap
6. Preview locally, push, then verify: domain, www, redirects, link previews (LinkedIn Post Inspector / Facebook Sharing Debugger), and email still forwarding

## Other open items (not urgent)
- [ ] Fix the Substack article: it says SECNAV assigns hull numbers; the page and letters say the CNO handles classification (Navy Regs Art. 0406)
- [ ] Register cvn1701.org and claim the @cvn1701 social handles
- [ ] Consider a Google Voice number on /hire instead of your real phone number before any press
- [ ] Sponsor line: Ungated or the comic shop? (keep it small either way)
- [ ] Reply-from press@: set up a sending service (SES + Gmail "Send mail as") if you want to answer from that address
- [ ] January: reword the "America's 250th / Star Trek's 60th / shuttle's 50th" headline once 2026 ends
- [ ] Line up 2–3 CVN-65 veterans before pitching press
- [ ] Find a Hampton Roads / Virginia congressional office as a champion
- [ ] If Hung Cao is confirmed, update the SECNAV letter ("Acting")
