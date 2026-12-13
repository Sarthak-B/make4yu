# Sample Builds — samplebuild.make4yu.com

LeadScout leads land here. **Make sample** (or a free-text prompt) starts a GitHub Actions run that runs
**Claude Code** with the **stunning-site-builder** skill, then the finished `index.html` is served at
`https://samplebuild.make4yu.com/s/<id>` with preview, copy link and "Send on WhatsApp".

```
LeadScout ──POST /api/ingest──▶ Worker (D1: leads, jobs · KV: sample HTML) ◀── dashboard (public/index.html)
                                   │ Make sample → GitHub workflow_dispatch(job_id)
                                   ▼
             .github/workflows/sample-build.yml → samplebuild/runner/run-build.mjs → claude -p (skill)
                                   │ progress → /api/runner/<id>/status · result → /api/runner/<id>/result
                                   ▼
                         https://samplebuild.make4yu.com/s/<id>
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
- `GET /s/<id>` — the finished sample (public, `noindex`)

## Local test
```
npm install
printf 'DASH_PASSWORD=test\nINGEST_KEY=i\nBUILD_KEY=b\nDRY_RUN=1\n' > .dev.vars
npx wrangler dev
```
`DRY_RUN=1` skips the GitHub call; run `runner/run-build.mjs` yourself with `JOB_ID`, `BUILD_KEY=b`,
`SAMPLEBUILD_URL=http://localhost:8787` to finish a job.
