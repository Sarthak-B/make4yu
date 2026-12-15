# Sample Builds — samplebuild.make4yu.com

LeadScout leads land here. **Make sample** (or a free-text prompt) starts a GitHub Actions run that runs
**Claude Code** with the **stunning-site-builder** skill. The finished `index.html` is uploaded back to the
dashboard, where you can preview it (desktop / phone) and **download index.html**. Nothing is ever
deployed or published: samples are private to the logged-in dashboard.

```
LeadScout ──POST /api/ingest──▶ Worker (D1: leads, jobs · KV: sample HTML) ◀── dashboard (public/index.html)
                                   │ Make sample → GitHub workflow_dispatch(job_id)
                                   ▼
             .github/workflows/sample-build.yml → samplebuild/runner/run-build.mjs → claude -p (skill)
                                   │ progress → /api/runner/<id>/status · result → /api/runner/<id>/result
                                   ▼
              dashboard: Preview · Download index.html (private, never published)
```

## Files
- `src/worker.js` — API + serves samples. `public/index.html` — the dashboard.
- `runner/run-build.mjs` — what the GitHub run executes (prompt, progress, upload).
- `skill/stunning-site-builder/` — the skill Claude uses. **Edit it here** to change how samples are built.
- `../.github/workflows/sample-build.yml` — the build job (Claude Code, Playwright, Pillow, 120 min max).

## Set up (once)
1. **Cloudflare Worker**: Workers & Pages → Create → Import a repository → `Sarthak-B/make4yu`,
   root directory `samplebuild`. Deploy. The D1 database `samplebuild` and the KV namespace are created
   automatically, and the custom domain `samplebuild.make4yu.com` is attached from `wrangler.jsonc`.
2. **Worker secrets** (Settings → Variables and Secrets, type *Secret*):
   - `DASH_PASSWORD` — the dashboard password
   - `INGEST_KEY` — any long random string; LeadScout uses it to send leads
   - `BUILD_KEY` — another long random string; the GitHub run uses it to report back
   - `GITHUB_TOKEN` — fine-grained token, repository `Sarthak-B/make4yu`, permission **Actions: Read and write**
3. **GitHub repo secrets** (`Sarthak-B/make4yu` → Settings → Secrets and variables → Actions):
   - `BUILD_KEY` — same value as the Worker's
   - `CLAUDE_CODE_OAUTH_TOKEN` — run `claude setup-token` on your laptop (uses your Claude subscription),
     **or** `ANTHROPIC_API_KEY` from the Claude Console (pay per use)
   - Optional variables: `CLAUDE_MODEL`, `MAX_TURNS` (default 400), `SAMPLEBUILD_URL`
4. **LeadScout** (`server/.env` or Render): `SAMPLEBUILD_URL=https://samplebuild.make4yu.com` and
   `SAMPLEBUILD_INGEST_KEY=<INGEST_KEY>`.

Make random keys with: `node -e "console.log(require('crypto').randomBytes(24).toString('base64url'))"`

## API
- `POST /api/ingest` (header `x-ingest-key`) — `{ "leads": [ LeadScout lead objects ] }`, upserts by `place_id`
- `POST /api/jobs` (dashboard login) — `{ "lead_id": "…", "prompt": "optional extra brief" }` or `{ "prompt": "…" }`
- `GET /api/jobs/<id>/html` (dashboard login) — the finished index.html; add `?download=1` to save it

## Claude usage panel
- The runner counts tokens from Claude Code's stream (input, output, cache write, cache read) and reports them every
  few seconds; the cost (API-equivalent, from Claude Code's result) arrives when a build ends.
- Credits left: set a monthly USD and/or token budget in the dashboard (**Set budget**).
- Plan limits (5-hour / weekly %) are read with the subscription token at the start and end of each build. This uses
  an endpoint Claude Code itself uses, not a documented API, so the panel says so when it's unavailable.

## Local test
```
npm install
printf 'DASH_PASSWORD=test\nINGEST_KEY=i\nBUILD_KEY=b\nDRY_RUN=1\n' > .dev.vars
npx wrangler dev
```
`DRY_RUN=1` skips the GitHub call; run `runner/run-build.mjs` yourself with `JOB_ID`, `BUILD_KEY=b`,
`SAMPLEBUILD_URL=http://localhost:8787` to finish a job.


## Passcodes and daily limits
- **Build passcode**: every sample build (Make sample, prompt builds, remakes) asks for it. The admin sets it in the dashboard's Admin panel (shield icon). The admin passcode also works.
- **Admin passcode**: unlocks the Admin panel for 12 hours on that device. There you set builds per day, tokens per day, the build passcode, the monthly budget and a new admin passcode. Only the admin can change these.
- **Daily limits** reset at midnight India time (`TZ_OFFSET_MIN`). New builds are refused once a limit is used up, and a running build is stopped as soon as the day's tokens reach the limit.
- Passcodes are stored only as PBKDF2 hashes. 5 wrong tries from one address locks that address for 15 minutes.
- Forgot the admin passcode? Add an `ADMIN_PASSCODE` secret to the Worker in Cloudflare: it overrides the one set in the panel.

## Several Claude accounts (Claude 1, 2, 3…)
- Admin panel → **Claude accounts** → **Connect a Claude**. Two ways:
  - **From a terminal**: run `claude setup-token` on the computer signed in to that Claude account, then run the command the panel shows and paste the token. It uses a one-time code (15 min) and sends the token straight to the dashboard.
  - **Paste a token**: paste the `sk-ant-oat…` token (or an `sk-ant-api…` key) into the panel.
- Rename, reorder, replace the token or remove any Claude there. Tokens are encrypted (AES-GCM, key from `TOKEN_KEY` or `BUILD_KEY`) and never sent back to the browser; the runner gets the token only with the build key and masks it in the GitHub log.
- Pick the Claude under the prompt box or in the passcode window. Every build still needs the build passcode and counts toward the daily limits. With no Claude connected, builds use the repo's `CLAUDE_CODE_OAUTH_TOKEN` secret.
- The stunning-site-builder skill lives in `samplebuild/skill` and is loaded for every build, so a newly connected Claude needs nothing installed.

## What the team sees vs. the admin
- Build cards show only a simple status (Waiting for GitHub, Getting ready, Picking photos, Building the website, Testing on every screen, Saving the sample). Raw steps, file paths and logs are kept out of the dashboard API for non-admins.
- Admin panel → **Live runs** shows each running build step by step with its log (and builds from the last 30 minutes).

## Skills
- Admin panel → **Skills**: the built-in stunning-site-builder (from `samplebuild/skill`) plus any skill you import (a `SKILL.md`, or a `.zip` / `.skill` of the folder).
- **Make default** = the skill every build uses. While unlocked as admin, the **Skill** menu in the build bar picks a skill for a single build; everyone else always gets the default.
- Imported skills are stored in the Worker (KV) and written into `.claude/skills/<name>` on the runner for that build.

## Request access (no passcode)
- In the passcode window, **Request access** asks for a name and sends a request from that browser (a signed device cookie).
- The admin's browser shows a red badge on the Admin button and a toast. Admin panel → **Access requests**: set **Builds allowed** (e.g. 2) and Approve, or Decline.
- When approving, tick which Claudes they may use; the others show locked for them.
- An approved device starts builds without the passcode until it has used its builds (they can run at the same time). Then it locks and has to ask again. Admin can give **+2 builds** or **Remove access** any time. Daily limits still apply.
- Approved devices never get admin access; the admin panel still needs the admin passcode (optionally remembered for 30 days on the admin's browser).

## Files and links Claude analyses
- Prompt box and each business window: **Add files** (or drag-and-drop / paste): photos, logos, PDFs, Word, PowerPoint, Excel, text/CSV, HTML, audio, video, zip. Up to 20 files, 25 MB each (stored 30 days).
- Before Claude starts, the GitHub run prepares everything (`runner/prepare_inputs.py`):
  - links in the prompt or lead (Instagram, website, Google Maps, Facebook, YouTube, Zomato, JustDial…) are opened in real Chrome on desktop and phone: screen-by-screen screenshots, page text, and the page's own photos are saved
  - PDFs → text + page images; Word/PowerPoint/Excel/old Office/OpenDocument → text + embedded pictures; HEIC/AVIF/TIFF/BMP → JPG
  - audio and video → transcript (faster-whisper); video → 12 stills; zips are unpacked
  - `inputs/INDEX.md` lists it all, and the prompt tells Claude to go through every item first and to use the business's own photos before stock photos.
