# Preview and blog PR checks (Phase 4, step blog-pr)

2026-12-13. Post branch post/gemini-decision-2-label-review at da9e79c, worktree
~/project/bzantium.github.io-d2, local only.

## Preview

- Local Jekyll (`jekyll serve --future`, port 4000), also on the tailnet:
  https://<tailnet-host>:8443/posts/gemini-decision-2-label-review/
- The shareable Cloudflare preview (`scripts/preview.sh`) was not used: its URL is unlisted, not
  private, and the embargo keeps the post on this machine.
- Screenshots (headless Chrome through CDP, prefers-color-scheme emulated, lazy images forced to
  load): desktop-light.jpg, desktop-dark.jpg (1280 px), phone-light.jpg, phone-dark.jpg (390 px,
  mobile emulation).
- Light and dark: cover, example strip, table, code block and both figures render; figures switch
  to their -dark files in dark mode; text and links readable in both.
- Phone width: no horizontal page overflow (scrollWidth 390); title, subtitle, cover, table and TOC
  menu fit; the code block scrolls sideways inside its box, as on other posts. The two figures
  are legible only zoomed at 390 px (axis and value labels about 5 px tall); this matches the
  other plotkit posts and is left as is.

## "Review and publish" (blog-post step 8), done locally

Pre-publish checklist (style.md):
- No `<!-- FINAL -->` markers; numbers traced in Phase 3 and repo reviews (results.md, lr_bars).
- Code block ran as written (prints 0.069, docs/journal.md Phase 3 entry).
- Verification stated once (the "How it was measured" paragraph); the word grep counts 22, most
  of them "both hands" and "same episode" inside labels.
- No middot or em dash.
- External links: all 200. The two repo links (github.com/bzantium/gemini-decision-2-label-review
  and its #reproduce anchor, a README heading) 404 until the repo exists.
- Light and dark figures with finding-style alt text: yes.
- Preview checked in light, dark and phone width: yes (above).
- Link preview: title, subtitle, description, cover fine; og:image shows http://0.0.0.0:4000 only
  under `jekyll serve` (production url set in _config.yml).
- Date: 2026-12-13 21:00 +0900. Must not be later than the merge time; the merge waits for launch,
  so it is earlier, but the date should be moved to the launch day when it is merged.

`/code-review` (low) on origin/main...post/gemini-decision-2-label-review: no findings.

## Not done (run constraints, docs/brief.md)

- No push, no blog PR: nothing leaves this machine until launch. The branch is ready to push and
  open as a PR as it stands.
- Unchosen cover candidates img/posts/20261213/cover_checklist.png and cover_zoom.png are on the
  branch for Gate B; drop them from the PR once the owner confirms the cover.
