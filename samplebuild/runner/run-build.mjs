// Runs inside GitHub Actions (.github/workflows/sample-build.yml).
// 1. asks samplebuild.make4yu.com what to build (job + lead)
// 2. runs Claude Code headless with the stunning-site-builder skill
// 3. streams progress back to the dashboard
// 4. uploads out/index.html as the finished sample
//
// env: SAMPLEBUILD_URL, BUILD_KEY, JOB_ID, CLAUDE_MODEL (optional), MAX_TURNS (optional)
import { spawn } from "node:child_process";
import { readFileSync, existsSync, mkdirSync, writeFileSync, statSync } from "node:fs";
import { join, resolve, dirname } from "node:path";

const BASE = (process.env.SAMPLEBUILD_URL || "https://samplebuild.make4yu.com").replace(/\/$/, "");
const KEY = process.env.BUILD_KEY;
const JOB = process.env.JOB_ID;
const WORK = resolve(process.env.WORK_DIR || "build");
const OUT = join(WORK, "out", "index.html");
const RUN_URL = process.env.GITHUB_RUN_ID ? `${process.env.GITHUB_SERVER_URL}/${process.env.GITHUB_REPOSITORY}/actions/runs/${process.env.GITHUB_RUN_ID}` : "";
if (!KEY || !JOB) { console.error("BUILD_KEY and JOB_ID are required"); process.exit(1); }

const H = { "x-build-key": KEY };
let cancelled = false, child = null, ALLOW = null; // ALLOW = tokens this build may still use today (daily limit)
function stopForCancel(why = "Cancelled from the dashboard") {
  if (cancelled) return;
  cancelled = true;
  console.log(why + ": stopping Claude Code.");
  if (child) { child.kill("SIGTERM"); setTimeout(() => child && child.kill("SIGKILL"), 5000); }
}
async function post(status, extra = {}) {
  try {
    const r = await fetch(`${BASE}/api/runner/${JOB}/status`, { method: "POST", headers: { ...H, "content-type": "application/json" }, body: JSON.stringify({ status, run_url: RUN_URL, ...extra }) });
    const j = await r.json().catch(() => ({}));
    if (j.allow_tokens !== undefined) ALLOW = j.allow_tokens;
    if (j.cancel) stopForCancel(j.limit ? "Daily token limit reached" : undefined);
  } catch (e) { console.log("status post failed:", e.message); }
}

const specRes = await fetch(`${BASE}/api/runner/${JOB}/spec`, { headers: H });
if (!specRes.ok) {
  const t = await specRes.text(); let e = ""; try { e = JSON.parse(t).error || ""; } catch {}
  console.error("spec failed", specRes.status, e || t.slice(0, 300));
  if (e) await post("failed", { stage: "Could not start", error: e });
  process.exit(1);
}
const spec = await specRes.json();
// The Claude picked in the dashboard: its token comes from the dashboard, masked so it never shows in the public log.
if (spec.claude && spec.claude.token) {
  console.log("::add-mask::" + spec.claude.token);
  if (spec.claude.kind === "api") { process.env.ANTHROPIC_API_KEY = spec.claude.token; delete process.env.CLAUDE_CODE_OAUTH_TOKEN; }
  else { process.env.CLAUDE_CODE_OAUTH_TOKEN = spec.claude.token; delete process.env.ANTHROPIC_API_KEY; }
  console.log("Building with " + spec.claude.name);
  spec.claude.token = undefined;
} else console.log("Building with the repo's default Claude secret");
const { job, lead, brief } = spec;
if (job.cancel_req || job.status === "cancelled" || job.status === "cancelling") { console.log("This build was cancelled before it started."); process.exit(0); }
ALLOW = spec.allow_tokens ?? null;
if (ALLOW !== null && ALLOW <= 0) { console.log("Daily token limit already reached."); await post("running", { usage: { input: 0, output: 0, cache_write: 0, cache_read: 0 } }); process.exit(0); }
console.log("Building:", job.title);
await post("running", { stage: "Starting Claude Code", plan: await planUsage() });

mkdirSync(join(WORK, "out"), { recursive: true });

// The skill for this run: the built-in one (copied from the repo by the workflow) or one imported in the admin panel
const SK = spec.skill || { name: "stunning-site-builder", builtin: true };
const skillName = String(SK.name || "skill").replace(/[^\w-]/g, "-");
const skillDir = ".claude/skills/" + (SK.builtin ? "stunning-site-builder" : skillName);
if (!SK.builtin && SK.files) {
  for (const [rel, b64] of Object.entries(SK.files)) {
    const safe = rel.split("/").filter(x => x && x !== "." && x !== "..").join("/");
    if (!safe) continue;
    const dest = join(skillDir, safe);
    mkdirSync(dirname(dest), { recursive: true });
    writeFileSync(dest, Buffer.from(b64, "base64"));
  }
  console.log(`Skill: ${skillName} (${Object.keys(SK.files).length} files, imported in the dashboard)`);
} else console.log("Skill: stunning-site-builder (from the repo)");
const skillIntro = SK.builtin
  ? `FIRST read ${skillDir}/SKILL.md and ${skillDir}/references/studio-build.md in full, then follow the skill exactly (it is the "stunning-site-builder" skill). Use ${skillDir}/scripts/site_engine.py and copy structure from ${skillDir}/examples/.`
  : `FIRST read ${skillDir}/SKILL.md in full, then follow that skill exactly (it is the "${skillName}" skill). Read any reference files it points to inside ${skillDir}.`;
// ---------- material given with this build: uploaded files + links in the prompt/lead ----------
const INPUTS = join(WORK, "inputs");
const atts = Array.isArray(spec.attachments) ? spec.attachments : [];
const linkText = [job.prompt || "", brief || "", lead && lead.website_url || "", lead && lead.maps_url || ""].join("\n");
const links = [...new Set((linkText.match(/\bhttps?:\/\/[^\s<>"')\]]+|\b(?:www\.)?(?:instagram\.com|facebook\.com|fb\.com|youtube\.com|youtu\.be|linkedin\.com|x\.com|twitter\.com|maps\.app\.goo\.gl|goo\.gl\/maps|g\.page|wa\.me|zomato\.com|swiggy\.com|justdial\.com|behance\.net|pinterest\.com)\/[^\s<>"')\]]+/gi) || [])
  .map(u => u.replace(/[.,;:!?]+$/, "")).map(u => /^https?:/i.test(u) ? u : "https://" + u))].slice(0, 8);
let haveInputs = false;
const preLog = []; // shown in the admin log once the main log starts
if (atts.length || links.length) {
  await post("running", { stage: `Reading your files and links (${atts.length} file${atts.length === 1 ? "" : "s"}, ${links.length} link${links.length === 1 ? "" : "s"})` });
  mkdirSync(join(INPUTS, "files"), { recursive: true });
  const used = new Set();
  for (const a of atts) {
    try {
      const r = await fetch(`${BASE}/api/runner/${JOB}/upload/${a.id}`, { headers: { "x-build-key": KEY } });
      if (!r.ok) { console.log("Couldn't download", a.name, r.status); continue; }
      let name = String(a.name || a.id).replace(/[^\w.\- ()&+,@]/g, "_").slice(-100) || a.id;
      while (used.has(name.toLowerCase())) name = "1-" + name;
      used.add(name.toLowerCase());
      writeFileSync(join(INPUTS, "files", name), Buffer.from(await r.arrayBuffer()));
      console.log("Got file:", name);
    } catch (e) { console.log("Couldn't download", a.name, e.message); }
  }
  writeFileSync(join(INPUTS, "links.json"), JSON.stringify(links));
  await new Promise(res => {
    const cp = spawn("python3", [join(dirname(new URL(import.meta.url).pathname), "prepare_inputs.py"), INPUTS], { stdio: ["ignore", "pipe", "pipe"] });
    const out = d => String(d).split("\n").filter(Boolean).forEach(l => { console.log(l); if (/^\[inputs\]/.test(l)) preLog.push(l.replace("[inputs] ", "→ ")); });
    cp.stdout.on("data", out); cp.stderr.on("data", d => process.stderr.write(d));
    const t = setTimeout(() => cp.kill("SIGKILL"), 25 * 60e3);
    cp.on("close", () => { clearTimeout(t); res(); });
  });
  haveInputs = existsSync(join(INPUTS, "INDEX.md"));
}
const material = haveInputs ? `

MATERIAL GIVEN FOR THIS WEBSITE (this comes first, before any design decision):
Everything is in ${INPUTS}. Start by reading ${INPUTS}/INDEX.md, then work through ALL of it:
- Images: open EVERY image it lists with the Read tool (that shows you the picture). These are the business's own photos, logo, products, menus or screenshots. Use them as the site's main imagery wherever they fit (crop and compress copies into ${WORK}/src), take the brand colours, fonts and mood from the logo and photos, and only fill gaps with Unsplash photos that match them.
- Documents: read every PDF (Read tool, plus its .txt) and every extracted .txt in full. Use the exact business name, services, products, menu items, prices, timings, contact details and wording from them.
- Audio and video: read the transcripts and look at the stills.
- Links: each link was already opened in a real Chrome browser for you, desktop and phone. Look at every screenshot, read page.txt and use the downloaded images (they are the business's own posts and photos). Do NOT try to fetch those links again yourself (Instagram and similar sites block automated reads); everything that could be read is already there. If a page only showed a login wall, rely on its screenshots, description and the other material.
- What this material says beats anything you would otherwise invent. If something couldn't be read, carry on with the rest.` : "";
const task = lead
  ? `Build a sample website for this real local business so we can pitch it to them.\n\n${brief}` +
    (job.prompt ? `\n\nExtra instructions from Arman (follow these first):\n${job.prompt}` : "")
  : `Build a sample website from this brief:\n\n${job.prompt}`;

const prompt = `You are building a make4yu sample website, unattended. Nobody will answer questions, so make confident decisions and keep going until the site is finished.

${skillIntro}

${task}${material}

Rules for this run:
- Work only inside ${WORK}. Put your generator, images and scratch files in ${WORK}/src.${haveInputs ? ` Read from ${INPUTS} but don't change it.` : ""}
- The ONLY deliverable is ONE fully self-contained HTML file (all images embedded) at ${OUT}. Keep it under 8 MB.
- Use the business's real name. Never invent ratings, review counts, awards, degrees or years in business; only use facts given above, otherwise write neutral copy.
- Use real photos: ${haveInputs ? "the business's own photos from the material first, then " : ""}photos from images.unsplash.com${SK.builtin ? " as the skill explains" : ""}. Check every photo.
- If a phone number is given, use it for the call and WhatsApp buttons; otherwise use make4yu's number 916397988191.
- Test it the way the skill says (Playwright, every viewport, both themes, no overflow, no script errors) and fix what you find.
- Do NOT deploy or publish the site anywhere (no Cloudflare, Vercel, Netlify, GitHub Pages, tunnels or file hosts), and do not commit, push or open pull requests. Any "delivery", "deploy" or "publish" steps in the skill do not apply here: the only output is the index.html file. Do not touch files outside ${WORK} and ${skillDir}.
- When ${OUT} is final, reply with one line: SAMPLE_DONE`;

writeFileSync(join(WORK, "prompt.txt"), prompt);

const args = ["-p", prompt, "--output-format", "stream-json", "--verbose", "--permission-mode", "bypassPermissions",
  "--max-turns", String(process.env.MAX_TURNS || 400)];
// model + effort picked in the dashboard (no fallback model: if the plan lacks it we say so instead of switching quietly)
const MODEL = job.req_model || process.env.CLAUDE_MODEL || "";
if (MODEL) args.push("--model", MODEL);
if (job.req_effort) args.push("--effort", job.req_effort);
console.log(`Model: ${MODEL || "plan default"} · effort: ${job.req_effort || "default"}`);
let errText = "";

const log = [];
// token usage for this build (cumulative). Each API call's usage is counted once (by message id).
const U = { input: 0, output: 0, cache_write: 0, cache_read: 0, cost_usd: 0, turns: 0, model: null };
const seenMsg = new Map();
function addUsage(msg) {
  const u = msg.usage; if (!u) return;
  const prev = seenMsg.get(msg.id) || { i: 0, o: 0, w: 0, r: 0 };
  const cur = { i: u.input_tokens || 0, o: u.output_tokens || 0, w: u.cache_creation_input_tokens || 0, r: u.cache_read_input_tokens || 0 };
  U.input += cur.i - prev.i; U.output += cur.o - prev.o; U.cache_write += cur.w - prev.w; U.cache_read += cur.r - prev.r;
  seenMsg.set(msg.id, cur); U.turns = seenMsg.size; if (msg.model) U.model = msg.model;
}
// Claude plan limits (subscription token only). Best effort: not a documented API, so failures are ignored.
async function planUsage() {
  const tok = process.env.CLAUDE_CODE_OAUTH_TOKEN;
  if (!tok) return null;
  try {
    const r = await fetch("https://api.anthropic.com/api/oauth/usage", { headers: { authorization: "Bearer " + tok, "anthropic-beta": "oauth-2025-04-20", "user-agent": "samplebuild-runner" }, signal: AbortSignal.timeout(8000) });
    if (!r.ok) return null;
    const d = await r.json();
    const pick = x => x && typeof x === "object" ? { utilization: x.utilization ?? null, resets_at: x.resets_at ?? null } : null;
    return { five_hour: pick(d.five_hour), seven_day: pick(d.seven_day), seven_day_opus: pick(d.seven_day_opus) };
  } catch { return null; }
}
let stage = "Reading the skill", lastPost = 0, turns = 0;
const push = line => { log.push(line); if (log.length > 60) log.shift(); console.log(line); };
preLog.slice(-20).forEach(l => log.push(l));
function describeTool(t) {
  const i = t.input || {};
  const f = s => String(s || "").replace(WORK + "/", "").replace(/^.*\.claude\/skills\/[^/]+\//, "skill/");
  switch (t.name) {
    case "Read": return "Reading " + f(i.file_path);
    case "Write": return "Writing " + f(i.file_path);
    case "Edit": case "MultiEdit": return "Editing " + f(i.file_path);
    case "WebSearch": return "Searching: " + String(i.query || "").slice(0, 80);
    case "WebFetch": return "Opening " + String(i.url || "").replace(/^https?:\/\//, "").slice(0, 70);
    case "Bash": {
      const c = String(i.command || "");
      if (/unsplash/.test(c)) return "Downloading photos";
      if (/playwright|vshot|screenshot/i.test(c)) return "Testing on every screen size";
      if (/PIL|Image\.|webp/i.test(c)) return "Cropping and compressing photos";
      if (/python3? .*\.py/.test(c)) return "Building the page";
      return "Running: " + (i.description || c.split("\n")[0]).slice(0, 80);
    }
    case "TodoWrite": case "TaskCreate": case "TaskUpdate": return "Planning";
    case "Skill": return "Loading skill " + (i.skill || "");
    default: return t.name;
  }
}

const code = await new Promise(res => {
  const cp = spawn("claude", args, { cwd: process.cwd(), env: process.env, stdio: ["ignore", "pipe", "pipe"] });
  child = cp;
  // ask the dashboard every 15 s, so a cancel there stops the build even if GitHub's cancel is slow
  const beat = setInterval(() => { if (Date.now() - lastPost > 12000) { lastPost = Date.now(); post("running", { stage, log: log.join("\n"), usage: U }); } }, 15000);
  cp.on("close", () => clearInterval(beat));
  let buf = "";
  cp.stdout.on("data", d => {
    buf += d;
    let i;
    while ((i = buf.indexOf("\n")) >= 0) {
      const line = buf.slice(0, i).trim(); buf = buf.slice(i + 1);
      if (!line) continue;
      let ev; try { ev = JSON.parse(line); } catch { push(line.slice(0, 300)); continue; }
      if (ev.type === "assistant" && ev.message) {
        addUsage(ev.message);
        // never go past the daily token limit: stop right here and let the dashboard record it
        if (ALLOW !== null && !cancelled && U.input + U.output + U.cache_write + U.cache_read >= ALLOW) {
          stopForCancel("Daily token limit reached"); lastPost = Date.now(); post("running", { stage: "Stopped at daily token limit", log: log.join("\n"), usage: U });
        }
      }
      if (ev.type === "assistant" && ev.message && Array.isArray(ev.message.content)) {
        turns++;
        for (const c of ev.message.content) {
          if (c.type === "tool_use") { stage = describeTool(c); push("→ " + stage); }
          else if (c.type === "text" && c.text.trim()) push(c.text.trim().slice(0, 400));
        }
      } else if (ev.type === "result") {
        if (ev.is_error || /error/.test(ev.subtype || "")) errText += " " + String(ev.result || ev.error || ev.subtype || "");
        if (ev.usage) { U.input = ev.usage.input_tokens ?? U.input; U.output = ev.usage.output_tokens ?? U.output; U.cache_write = ev.usage.cache_creation_input_tokens ?? U.cache_write; U.cache_read = ev.usage.cache_read_input_tokens ?? U.cache_read; }
        if (ev.total_cost_usd) U.cost_usd = ev.total_cost_usd;
        if (ev.num_turns) U.turns = ev.num_turns;
        push(`Finished: ${ev.subtype || ""} · ${ev.num_turns || turns} turns${ev.total_cost_usd ? " · $" + ev.total_cost_usd.toFixed(2) : ""}`);
      }
      if (Date.now() - lastPost > 8000) { lastPost = Date.now(); post("running", { stage, log: log.join("\n"), usage: U }); }
    }
  });
  cp.stderr.on("data", d => { errText += " " + String(d).slice(0, 2000); push(String(d).trim().slice(0, 400)); });
  cp.on("close", res);
});

child = null;
await post(cancelled ? "running" : "running", { stage: cancelled ? "Stopped" : "Claude finished", usage: U, plan: await planUsage() });
if (cancelled) { console.log("Build cancelled."); process.exit(0); }
const MODEL_ERR = /issue with the selected model|selected model .*(not exist|access)|not_found_error[^]*model|model[^.\n]{0,80}(not available|not found|does not exist|isn't available|not supported|no access|permission)|invalid model/i;
if (!existsSync(OUT) && MODEL && MODEL_ERR.test(errText)) {
  const nice = { "claude-fable-5-2": "Fable 5.2", "claude-opus-5-5": "Opus 5.5", "claude-sonnet-5-5": "Sonnet 5.5", "claude-haiku-5-5": "Haiku 5.5" }[MODEL] || MODEL;
  await post("failed", { usage: U, model_unavailable: true, stage: "Model not available", error: `${nice} is not available on ${spec.claude ? spec.claude.name + "'s" : "this"} plan. Pick another model and remake it.`, log: log.join("\n") });
  process.exit(1);
}
if (!existsSync(OUT)) {
  await post("failed", { usage: U, stage: "No index.html was produced", error: `Claude Code exited with code ${code} without writing out/index.html. Open the run log for details.`, log: log.join("\n") });
  process.exit(1);
}
const size = statSync(OUT).size;
await post("running", { stage: `Uploading sample (${(size / 1048576).toFixed(1)} MB)`, log: log.join("\n") });
const up = await fetch(`${BASE}/api/runner/${JOB}/result`, { method: "PUT", headers: { ...H, "content-type": "text/html; charset=utf-8" }, body: readFileSync(OUT) });
const upj = await up.json().catch(() => ({}));
if (upj.cancel) { console.log("Build was cancelled; the sample was not saved."); process.exit(0); }
if (!up.ok || !upj.ok) {
  await post("failed", { stage: "Upload failed", error: upj.error || "Upload failed with " + up.status, log: log.join("\n") });
  process.exit(1);
}
await post("done", { stage: "Sample ready", log: log.join("\n"), usage: U });
console.log("Sample uploaded to the dashboard (not published anywhere).");
