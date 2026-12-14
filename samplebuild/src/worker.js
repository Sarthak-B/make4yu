// samplebuild.make4yu.com
// - LeadScout pushes leads here (POST /api/ingest, header x-ingest-key)
// - The dashboard lists them and starts sample builds
// - A build = a GitHub Actions run (.github/workflows/sample-build.yml) that runs Claude Code
//   with the stunning-site-builder skill and uploads the finished index.html back here
// - Finished samples are NOT published anywhere: the dashboard (logged in) can preview them
//   and download the index.html. Nothing goes live on its own.

const JSON_H = { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" };
const json = (data, status = 200) => new Response(JSON.stringify(data), { status, headers: JSON_H });
const bad = (msg, status = 400) => json({ ok: false, error: msg }, status);
const now = () => new Date().toISOString();
const rid = (n = 10) => {
  const a = "abcdefghijkmnpqrstuvwxyz23456789", b = crypto.getRandomValues(new Uint8Array(n));
  return Array.from(b, x => a[x % a.length]).join("");
};
const slugify = s => String(s || "").toLowerCase().normalize("NFKD").replace(/[^\w\s-]/g, "").trim().replace(/[\s_]+/g, "-").replace(/-+/g, "-").slice(0, 40);

const SCHEMA = [
  `CREATE TABLE IF NOT EXISTS leads (
    id TEXT PRIMARY KEY, name TEXT NOT NULL, category TEXT, address TEXT, city TEXT, phone TEXT, email TEXT,
    rating REAL, review_count INTEGER, maps_url TEXT, website_url TEXT, website_status TEXT,
    lead_score INTEGER DEFAULT 0, score_label TEXT, source TEXT, search_query TEXT,
    analysis TEXT, extra TEXT, status TEXT DEFAULT 'NEW', notes TEXT, last_job TEXT,
    created_at TEXT, updated_at TEXT)`,
  `CREATE INDEX IF NOT EXISTS leads_score ON leads(lead_score DESC)`,
  `CREATE INDEX IF NOT EXISTS leads_updated ON leads(updated_at DESC)`,
  `CREATE TABLE IF NOT EXISTS jobs (
    id TEXT PRIMARY KEY, lead_id TEXT, title TEXT, prompt TEXT, status TEXT, stage TEXT, log TEXT,
    run_url TEXT, size INTEGER, error TEXT, created_at TEXT, updated_at TEXT, started_at TEXT, finished_at TEXT)`,
  `CREATE INDEX IF NOT EXISTS jobs_created ON jobs(created_at DESC)`,
  `CREATE INDEX IF NOT EXISTS jobs_lead ON jobs(lead_id)`,
];
const ADD_COLS = ["ALTER TABLE jobs ADD COLUMN in_tok INTEGER DEFAULT 0", "ALTER TABLE jobs ADD COLUMN out_tok INTEGER DEFAULT 0",
  "ALTER TABLE jobs ADD COLUMN cache_w INTEGER DEFAULT 0", "ALTER TABLE jobs ADD COLUMN cache_r INTEGER DEFAULT 0",
  "ALTER TABLE jobs ADD COLUMN cost_usd REAL DEFAULT 0", "ALTER TABLE jobs ADD COLUMN turns INTEGER DEFAULT 0", "ALTER TABLE jobs ADD COLUMN model TEXT",
  "CREATE TABLE IF NOT EXISTS kv (k TEXT PRIMARY KEY, v TEXT, at TEXT)","ALTER TABLE jobs ADD COLUMN run_id TEXT", "ALTER TABLE jobs ADD COLUMN cancel_req INTEGER DEFAULT 0",
  "ALTER TABLE jobs ADD COLUMN cancel_sent INTEGER DEFAULT 0", "ALTER TABLE jobs ADD COLUMN gh_at INTEGER DEFAULT 0", "ALTER TABLE jobs ADD COLUMN gh_state TEXT"];
let schemaReady = false;
async function ensureSchema(env) {
  if (schemaReady) return;
  await env.DB.batch(SCHEMA.map(s => env.DB.prepare(s)));
  for (const a of ADD_COLS) { try { await env.DB.prepare(a).run(); } catch (e) { /* column already there */ } }
  schemaReady = true;
}
const ACTIVE = ["queued", "running", "cancelling"];
const isActive = s => ACTIVE.includes(s);

// ---------- auth ----------
const enc = new TextEncoder();
async function hmac(key, msg) {
  const k = await crypto.subtle.importKey("raw", enc.encode(key), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const sig = await crypto.subtle.sign("HMAC", k, enc.encode(msg));
  return btoa(String.fromCharCode(...new Uint8Array(sig))).replace(/[+/=]/g, c => ({ "+": "-", "/": "_", "=": "" }[c]));
}
function safeEq(a, b) {
  a = String(a || ""); b = String(b || "");
  if (!a || a.length !== b.length) return false;
  let r = 0; for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return r === 0;
}
const sessionKey = env => "sb-session|" + (env.DASH_PASSWORD || "") + "|" + (env.BUILD_KEY || "");
async function makeSession(env) {
  const exp = Date.now() + 30 * 864e5;
  return exp + "." + await hmac(sessionKey(env), "s" + exp);
}
async function isAuthed(req, env) {
  const m = (req.headers.get("cookie") || "").match(/(?:^|;\s*)sb=([^;]+)/);
  if (!m) return false;
  const [exp, sig] = decodeURIComponent(m[1]).split(".");
  if (!exp || +exp < Date.now()) return false;
  return safeEq(sig, await hmac(sessionKey(env), "s" + exp));
}
const keyOk = (req, secret) => !!secret && safeEq(req.headers.get("x-api-key") || req.headers.get("x-ingest-key") || req.headers.get("x-build-key") || "", secret);

// ---------- leads ----------
const STATES = /^(india|andhra pradesh|arunachal pradesh|assam|bihar|chhattisgarh|goa|gujarat|haryana|himachal pradesh|jharkhand|karnataka|kerala|madhya pradesh|maharashtra|manipur|meghalaya|mizoram|nagaland|odisha|punjab|rajasthan|sikkim|tamil nadu|telangana|tripura|uttar pradesh|uttarakhand|west bengal|delhi|new delhi|chandigarh|jammu and kashmir|ladakh|puducherry|usa|united states|uk|united kingdom|uae|canada|australia)$/i;
function cityFrom(addr) {
  const parts = String(addr || "").split(",").map(s => s.replace(/\b\d{5,6}\b/g, "").trim()).filter(p => p && !STATES.test(p) && !/^[A-Z]{2}$/.test(p) && !/^\d+$/.test(p));
  return parts.length ? parts[parts.length - 1] : "";
}
const fallbackId = l => "lead_" + slugify(l.name) + "_" + slugify(l.address).slice(0, 20);
function normLead(l) {
  const id = String(l.place_id || l.placeId || l.id || l._id || "").slice(0, 200) || fallbackId(l);
  const a = l.analysis || null;
  const extra = {
    openingHours: l.openingHours || [], lat: l.lat, lng: l.lng, sourceUrl: l.sourceUrl, intentSignal: l.intentSignal,
    country: l.country, pitch: l.pitchPlaybook ? {
      summary: l.pitchPlaybook.summary, openingHook: l.pitchPlaybook.openingHook,
      valueProposition: l.pitchPlaybook.valueProposition, firstMessage: l.pitchPlaybook.firstMessage,
    } : undefined,
    pipelineStatus: l.pipelineStatus,
  };
  return {
    id, name: String(l.name || "").slice(0, 200), category: l.category || "", address: l.address || "",
    city: l.city || cityFrom(l.address), phone: l.phone || "", email: l.email || "",
    rating: typeof l.rating === "number" ? l.rating : null, review_count: l.reviewCount ?? l.review_count ?? null,
    maps_url: l.mapsUrl || l.maps_url || "", website_url: l.websiteUrl || l.website_url || "",
    website_status: l.websiteStatus || l.website_status || "UNCHECKED",
    lead_score: Math.round(l.leadScore ?? l.lead_score ?? 0), score_label: l.scoreLabel || l.score_label || "",
    source: l.source || "", search_query: l.searchQuery || l.search_query || "",
    analysis: a ? JSON.stringify({
      overallScore: a.overallScore, strengths: a.strengths, weaknesses: a.weaknesses, designImpression: a.designImpression,
      seoIssues: a.seoIssues, conversionIssues: a.conversionIssues, quickWins: a.quickWins,
      suggestedPitchAngle: a.suggestedPitchAngle, pageSpeed: a.pageSpeed,
    }) : null,
    extra: JSON.stringify(extra),
  };
}
async function ingest(req, env, trusted = false) {
  if (!trusted && !keyOk(req, env.INGEST_KEY)) return bad("bad ingest key", 401);
  let body; try { body = await req.json(); } catch { return bad("send JSON"); }
  const list = (Array.isArray(body) ? body : body.leads || (body.lead ? [body.lead] : [])).filter(l => l && l.name);
  if (!list.length) return json({ ok: true, saved: 0 });
  // A lead imported from a CSV has no Google place id yet. When LeadScout later sends the same
  // business with its place id, move the old row (and its samples) to the real id instead of duplicating it.
  const moves = list.filter(l => l.place_id || l.placeId).map(l => [String(l.place_id || l.placeId).slice(0, 200), fallbackId(l)]);
  for (let i = 0; i < moves.length; i += 40) {
    const part = moves.slice(i, i + 40);
    const { results } = await env.DB.prepare(`SELECT id FROM leads WHERE id IN (${part.map(() => "?").join(",")})`).bind(...part.map(m => m[1])).all();
    const have = new Set(results.map(r => r.id));
    const st = [];
    for (const [real, old] of part) if (have.has(old)) {
      st.push(env.DB.prepare("UPDATE leads SET id=? WHERE id=? AND NOT EXISTS (SELECT 1 FROM leads WHERE id=?)").bind(real, old, real));
      st.push(env.DB.prepare("UPDATE jobs SET lead_id=? WHERE lead_id=?").bind(real, old));
    }
    if (st.length) await env.DB.batch(st);
  }
  const t = now();
  const sql = `INSERT INTO leads (id,name,category,address,city,phone,email,rating,review_count,maps_url,website_url,website_status,
      lead_score,score_label,source,search_query,analysis,extra,status,created_at,updated_at)
    VALUES (?1,?2,?3,?4,?5,?6,?7,?8,?9,?10,?11,?12,?13,?14,?15,?16,?17,?18,'NEW',?19,?19)
    ON CONFLICT(id) DO UPDATE SET name=excluded.name, category=excluded.category, address=excluded.address, city=excluded.city,
      phone=COALESCE(NULLIF(excluded.phone,''),leads.phone), email=COALESCE(NULLIF(excluded.email,''),leads.email),
      rating=excluded.rating, review_count=excluded.review_count, maps_url=excluded.maps_url, website_url=excluded.website_url,
      website_status=excluded.website_status, lead_score=excluded.lead_score, score_label=excluded.score_label,
      source=excluded.source, search_query=excluded.search_query,
      analysis=COALESCE(excluded.analysis, leads.analysis), extra=excluded.extra, updated_at=excluded.updated_at`;
  const stmts = list.slice(0, 500).map(normLead).map(d => env.DB.prepare(sql).bind(
    d.id, d.name, d.category, d.address, d.city, d.phone, d.email, d.rating, d.review_count, d.maps_url, d.website_url,
    d.website_status, d.lead_score, d.score_label, d.source, d.search_query, d.analysis, d.extra, t));
  for (let i = 0; i < stmts.length; i += 50) await env.DB.batch(stmts.slice(i, i + 50));
  return json({ ok: true, saved: stmts.length });
}
const parseLead = r => r && ({ ...r, analysis: r.analysis ? JSON.parse(r.analysis) : null, extra: r.extra ? JSON.parse(r.extra) : {} });

async function listLeads(url, env) {
  const q = url.searchParams, where = [], args = [];
  const s = (q.get("q") || "").trim();
  if (s) { where.push("(name LIKE ? OR category LIKE ? OR address LIKE ? OR search_query LIKE ?)"); const v = "%" + s + "%"; args.push(v, v, v, v); }
  if (q.get("label")) { where.push("score_label = ?"); args.push(q.get("label")); }
  if (q.get("web")) { where.push("website_status = ?"); args.push(q.get("web")); }
  if (q.get("status")) { where.push("status = ?"); args.push(q.get("status")); }
  const order = q.get("sort") === "new" ? "updated_at DESC" : "lead_score DESC, review_count DESC";
  const limit = Math.min(500, +q.get("limit") || 300);
  const sql = `SELECT l.*, j.status AS job_status, j.stage AS job_stage FROM leads l LEFT JOIN jobs j ON j.id = l.last_job
    ${where.length ? "WHERE " + where.join(" AND ") : ""} ORDER BY ${order} LIMIT ${limit}`;
  const { results } = await env.DB.prepare(sql).bind(...args).all();
  const stats = await env.DB.prepare(`SELECT COUNT(*) total, SUM(score_label='HOT') hot, SUM(website_status IN ('NO_WEBSITE','SOCIAL_ONLY')) noweb,
    SUM(last_job IS NOT NULL) sampled, MAX(updated_at) last FROM leads`).first();
  return json({ ok: true, leads: results.map(parseLead), stats });
}

// ---------- jobs ----------
function briefFor(lead) {
  if (!lead) return "";
  const a = lead.analysis || {}, x = lead.extra || {};
  const lines = [
    `Business name: ${lead.name}`,
    lead.category && `Category: ${lead.category}`,
    lead.address && `Address: ${lead.address}`,
    lead.city && `City: ${lead.city}`,
    lead.phone && `Phone (use for call and WhatsApp buttons): ${lead.phone}`,
    lead.email && `Email: ${lead.email}`,
    lead.rating && `Google rating: ${lead.rating}★ from ${lead.review_count || 0} reviews (only state this exact figure)`,
    lead.maps_url && `Google Maps: ${lead.maps_url}`,
    `Current website: ${lead.website_status === "NO_WEBSITE" ? "none" : (lead.website_url || lead.website_status)}`,
    x.openingHours?.length && `Opening hours: ${x.openingHours.join("; ")}`,
    a.weaknesses?.length && `Problems with their current site: ${a.weaknesses.slice(0, 6).join("; ")}`,
    a.suggestedPitchAngle && `Pitch angle: ${a.suggestedPitchAngle}`,
  ];
  return lines.filter(Boolean).join("\n");
}
function gh(env, path, init = {}) {
  return fetch(`${env.GITHUB_API || "https://api.github.com"}/repos/${env.GITHUB_REPO}${path}`, {
    ...init,
    headers: { authorization: "Bearer " + env.GITHUB_TOKEN, accept: "application/vnd.github+json", "user-agent": "samplebuild", "x-github-api-version": "2022-11-28", "content-type": "application/json", ...(init.headers || {}) },
  });
}
async function dispatch(env, jobId) {
  if (env.DRY_RUN === "1") return null; // local testing: don't call GitHub
  if (!env.GITHUB_TOKEN) throw new Error("GITHUB_TOKEN secret is not set on the Worker");
  const path = `/actions/workflows/${env.GITHUB_WORKFLOW}/dispatches`;
  const base = { ref: env.GITHUB_REF || "main", inputs: { job_id: jobId } };
  let r = await gh(env, path, { method: "POST", body: JSON.stringify({ ...base, return_run_details: true }) });
  if (r.status === 422) r = await gh(env, path, { method: "POST", body: JSON.stringify(base) }); // older API: no run details
  if (r.status !== 204 && r.status !== 200) throw new Error("GitHub said " + r.status + ": " + (await r.text()).slice(0, 300));
  if (r.status === 200) { const d = await r.json().catch(() => ({})); return d.workflow_run_id ? String(d.workflow_run_id) : null; }
  return null;
}
// Find the GitHub run for a job (its run-name is "Sample build <job id>")
async function findRun(env, j) {
  const since = new Date(Date.parse(j.created_at) - 120e3).toISOString().slice(0, 19) + "Z";
  const r = await gh(env, `/actions/workflows/${env.GITHUB_WORKFLOW}/runs?event=workflow_dispatch&per_page=50&created=%3E%3D${since}`);
  if (!r.ok) return null;
  const d = await r.json();
  return (d.workflow_runs || []).find(x => x.display_title === "Sample build " + j.id || x.name === "Sample build " + j.id) || null;
}
async function setLeadAfter(env, leadId) {
  if (!leadId) return;
  const ok = await env.DB.prepare("SELECT 1 FROM jobs WHERE lead_id=? AND status='done' LIMIT 1").bind(leadId).first();
  await env.DB.prepare("UPDATE leads SET status=? WHERE id=? AND status='SAMPLING'").bind(ok ? "SAMPLE_READY" : "NEW", leadId).run();
}
async function cancelRun(env, j) {
  if (!j.run_id || !env.GITHUB_TOKEN) return false;
  const r = await gh(env, `/actions/runs/${j.run_id}/cancel`, { method: "POST" });
  if (r.status === 202 || r.status === 409) { // 409 = already finished
    await env.DB.prepare("UPDATE jobs SET cancel_sent=1 WHERE id=?").bind(j.id).run();
    return true;
  }
  return false;
}
// Bring one active job in line with its GitHub run (status, cancel both ways)
async function syncJob(env, j, force = false) {
  if (!isActive(j.status) || !env.GITHUB_TOKEN || env.DRY_RUN === "1") return j;
  const nowMs = Date.now();
  if (!force && j.gh_at && nowMs - j.gh_at < 4000) return j;
  await env.DB.prepare("UPDATE jobs SET gh_at=? WHERE id=?").bind(nowMs, j.id).run();
  let run = null;
  if (j.run_id) {
    const r = await gh(env, `/actions/runs/${j.run_id}`);
    if (r.ok) run = await r.json();
  } else {
    run = await findRun(env, j);
    if (run) {
      j.run_id = String(run.id); j.run_url = run.html_url;
      await env.DB.prepare("UPDATE jobs SET run_id=?, run_url=? WHERE id=?").bind(j.run_id, j.run_url, j.id).run();
    }
  }
  const t = now();
  if (!run) {
    if (j.cancel_req) { // cancelled before GitHub even created the run
      await env.DB.prepare("UPDATE jobs SET status='cancelled', stage='Cancelled', finished_at=?, updated_at=? WHERE id=?").bind(t, t, j.id).run();
      Object.assign(j, { status: "cancelled", stage: "Cancelled", finished_at: t }); await setLeadAfter(env, j.lead_id); return j;
    }
    if (nowMs - Date.parse(j.created_at) > 5 * 60e3) {
      const err = "GitHub never started this build. Check the workflow and its secrets.";
      await env.DB.prepare("UPDATE jobs SET status='failed', stage='Not started', error=COALESCE(error,?), finished_at=?, updated_at=? WHERE id=?").bind(err, t, t, j.id).run();
      Object.assign(j, { status: "failed", error: j.error || err }); await setLeadAfter(env, j.lead_id);
    }
    return j;
  }
  j.gh_state = run.status === "completed" ? run.conclusion : run.status;
  if (run.status !== "completed") {
    if (j.cancel_req && !j.cancel_sent) await cancelRun(env, j);
    let st = j.status, stage = j.stage;
    if (j.status === "cancelling") { /* wait for GitHub to finish cancelling */ }
    else if (run.status === "in_progress") { st = "running"; if (j.status === "queued") stage = "Starting on GitHub"; }
    else { st = "queued"; stage = "Waiting for a GitHub runner"; }
    await env.DB.prepare("UPDATE jobs SET status=?, stage=?, gh_state=?, run_url=COALESCE(run_url,?), started_at=COALESCE(started_at, CASE WHEN ?='running' THEN ? END) WHERE id=?")
      .bind(st, stage, j.gh_state, run.html_url, st, run.run_started_at || t, j.id).run();
    Object.assign(j, { status: st, stage });
    return j;
  }
  // finished on GitHub
  let st, stage, err = null;
  if (run.conclusion === "cancelled") { st = "cancelled"; stage = j.cancel_req ? "Cancelled" : "Cancelled on GitHub"; }
  else if (run.conclusion === "success") { st = "failed"; stage = "Finished without a sample"; err = "The run finished but no index.html arrived. Open the run log."; }
  else { st = "failed"; stage = "GitHub run " + (run.conclusion || "failed").replace(/_/g, " "); err = "The GitHub run " + (run.conclusion || "failed").replace(/_/g, " ") + ". Open the run log."; }
  await env.DB.prepare("UPDATE jobs SET status=?, stage=?, gh_state=?, error=CASE WHEN ? IS NULL THEN error ELSE COALESCE(error,?) END, finished_at=?, updated_at=? WHERE id=? AND status IN ('queued','running','cancelling')")
    .bind(st, stage, j.gh_state, err, err, t, t, j.id).run();
  Object.assign(j, { status: st, stage, error: j.error || err, finished_at: t });
  await setLeadAfter(env, j.lead_id);
  return j;
}
async function createJob(req, env) {
  let body = {}; try { body = await req.json(); } catch {}
  const prompt = String(body.prompt || "").trim().slice(0, 4000);
  let lead = null;
  if (body.lead_id) {
    lead = parseLead(await env.DB.prepare("SELECT * FROM leads WHERE id = ?").bind(body.lead_id).first());
    if (!lead) return bad("lead not found", 404);
    const busy = await env.DB.prepare("SELECT id FROM jobs WHERE lead_id=? AND status IN ('queued','running','cancelling') LIMIT 1").bind(lead.id).first();
    if (busy) return json({ ok: false, error: `A sample for ${lead.name} is already being built. Cancel it first or wait for it to finish.`, id: busy.id }, 409);
  } else if (!prompt) return bad("write a prompt or pick a lead");
  const title = lead ? lead.name : (body.title || prompt.split(/[.\n]/)[0]).slice(0, 80);
  const id = (slugify(title) || "sample") + "-" + rid(6);
  const t = now();
  await env.DB.prepare(`INSERT INTO jobs (id,lead_id,title,prompt,status,stage,created_at,updated_at) VALUES (?,?,?,?,'queued','Waiting for a GitHub runner',?,?)`)
    .bind(id, lead ? lead.id : null, title, prompt, t, t).run();
  if (lead) await env.DB.prepare("UPDATE leads SET last_job = ?, status = CASE WHEN status='NEW' THEN 'SAMPLING' ELSE status END WHERE id = ?").bind(id, lead.id).run();
  try {
    const runId = await dispatch(env, id);
    if (runId) await env.DB.prepare("UPDATE jobs SET run_id=?, run_url=? WHERE id=?").bind(runId, `https://github.com/${env.GITHUB_REPO}/actions/runs/${runId}`, id).run();
  }
  catch (e) {
    await env.DB.prepare("UPDATE jobs SET status='failed', error=?, stage='Could not start', updated_at=? WHERE id=?").bind(String(e.message || e), now(), id).run();
    if (lead) await setLeadAfter(env, lead.id);
    return json({ ok: false, error: String(e.message || e), id }, 502);
  }
  return json({ ok: true, id });
}
const JOB_COLS = "id,lead_id,title,prompt,status,stage,run_url,run_id,size,error,created_at,updated_at,started_at,finished_at,cancel_req,cancel_sent,gh_at,gh_state,in_tok,out_tok,cache_w,cache_r,cost_usd,turns,model";
async function listJobs(url, env) {
  const lead = url.searchParams.get("lead");
  const { results } = await (lead
    ? env.DB.prepare(`SELECT ${JOB_COLS} FROM jobs WHERE lead_id=? ORDER BY created_at DESC LIMIT 50`).bind(lead)
    : env.DB.prepare(`SELECT ${JOB_COLS} FROM jobs ORDER BY created_at DESC LIMIT 100`)).all();
  await Promise.all(results.filter(j => isActive(j.status)).map(j => syncJob(env, j).catch(() => j)));
  // without a GitHub token: a run that stopped reporting for 25 minutes is treated as failed
  if (!env.GITHUB_TOKEN) for (const j of results) if (isActive(j.status) && Date.parse(j.updated_at) < Date.now() - 25 * 60e3) {
    j.status = "failed"; j.error = j.error || "The build stopped reporting. Open the GitHub run to see why.";
    await env.DB.prepare("UPDATE jobs SET status='failed', error=? WHERE id=?").bind(j.error, j.id).run();
  }
  return json({ ok: true, jobs: results.map(({ gh_at, cancel_sent, ...j }) => j) });
}
async function cancelJob(id, env) {
  const j = await env.DB.prepare("SELECT * FROM jobs WHERE id=?").bind(id).first();
  if (!j) return bad("not found", 404);
  if (!isActive(j.status)) return json({ ok: true, status: j.status });
  const t = now();
  await env.DB.prepare("UPDATE jobs SET status='cancelling', stage='Cancelling on GitHub', cancel_req=1, updated_at=? WHERE id=?").bind(t, id).run();
  Object.assign(j, { status: "cancelling", cancel_req: 1 });
  if (env.DRY_RUN === "1" && !env.GITHUB_TOKEN) { // local testing without GitHub
    await env.DB.prepare("UPDATE jobs SET status='cancelled', stage='Cancelled', finished_at=? WHERE id=?").bind(t, id).run();
    await setLeadAfter(env, j.lead_id); return json({ ok: true, status: "cancelled" });
  }
  if (!j.run_id) { const run = await findRun(env, j).catch(() => null); if (run) { j.run_id = String(run.id); await env.DB.prepare("UPDATE jobs SET run_id=?, run_url=? WHERE id=?").bind(j.run_id, run.html_url, id).run(); } }
  await cancelRun(env, j).catch(() => false);
  const after = await syncJob(env, { ...j, gh_at: 0 }, true).catch(() => j);
  return json({ ok: true, status: after.status });
}
async function jobDetail(id, env) {
  const j = await env.DB.prepare("SELECT * FROM jobs WHERE id=?").bind(id).first();
  return j ? json({ ok: true, job: j }) : bad("not found", 404);
}
// called by the GitHub runner
async function jobSpec(id, req, env) {
  if (!keyOk(req, env.BUILD_KEY)) return bad("bad build key", 401);
  const j = await env.DB.prepare("SELECT * FROM jobs WHERE id=?").bind(id).first();
  if (!j) return bad("not found", 404);
  const lead = j.lead_id ? parseLead(await env.DB.prepare("SELECT * FROM leads WHERE id=?").bind(j.lead_id).first()) : null;
  return json({ ok: true, job: j, lead, brief: briefFor(lead) });
}
async function jobStatus(id, req, env) {
  if (!keyOk(req, env.BUILD_KEY)) return bad("bad build key", 401);
  const b = await req.json().catch(() => ({}));
  const cur = await env.DB.prepare("SELECT status, cancel_req FROM jobs WHERE id=?").bind(id).first();
  if (!cur) return bad("not found", 404);
  await saveUsage(env, id, b);
  if (cur.cancel_req || cur.status === "cancelled" || cur.status === "cancelling") {
    if (b.log) await env.DB.prepare("UPDATE jobs SET log=? WHERE id=?").bind(String(b.log).slice(-6000), id).run();
    return json({ ok: true, cancel: true });
  }
  const st = ["queued", "running", "done", "failed"].includes(b.status) ? b.status : "running";
  const t = now();
  await env.DB.prepare(`UPDATE jobs SET status=?, stage=COALESCE(?,stage), log=COALESCE(?,log), run_url=COALESCE(?,run_url), error=COALESCE(error,?),
      updated_at=?, started_at=COALESCE(started_at, CASE WHEN ?='running' THEN ? END), finished_at=CASE WHEN ? IN ('done','failed') THEN ? ELSE finished_at END WHERE id=?`)
    .bind(st, b.stage ? String(b.stage).slice(0, 300) : null, b.log ? String(b.log).slice(-6000) : null, b.run_url || null, b.error ? String(b.error).slice(0, 1000) : null,
      t, st, t, st, t, id).run();
  return json({ ok: true });
}
// Token usage reported by the runner (cumulative for the build) + the Claude plan's limits when available
async function saveUsage(env, id, b) {
  const u = b.usage;
  if (u && typeof u === "object") {
    const n = x => Math.max(0, Math.round(+x || 0));
    await env.DB.prepare("UPDATE jobs SET in_tok=?, out_tok=?, cache_w=?, cache_r=?, cost_usd=MAX(cost_usd,?), turns=?, model=COALESCE(?,model) WHERE id=?")
      .bind(n(u.input), n(u.output), n(u.cache_write), n(u.cache_read), Math.max(0, +u.cost_usd || 0), n(u.turns), u.model ? String(u.model).slice(0, 80) : null, id).run();
  }
  if (b.plan && typeof b.plan === "object") {
    await env.DB.prepare("INSERT INTO kv (k,v,at) VALUES ('plan',?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v, at=excluded.at").bind(JSON.stringify(b.plan).slice(0, 4000), now()).run();
  }
}
async function getKV(env, k) { const r = await env.DB.prepare("SELECT v, at FROM kv WHERE k=?").bind(k).first(); return r ? { ...JSON.parse(r.v), _at: r.at } : null; }
async function usage(env) {
  const tot = "COALESCE(SUM(in_tok+out_tok+cache_w+cache_r),0) AS tokens, COALESCE(SUM(in_tok),0) AS input, COALESCE(SUM(out_tok),0) AS output, COALESCE(SUM(cache_w),0) AS cache_write, COALESCE(SUM(cache_r),0) AS cache_read, COALESCE(SUM(cost_usd),0) AS cost, COUNT(*) AS builds, COALESCE(SUM(status='done'),0) AS samples";
  const d = new Date(), today = d.toISOString().slice(0, 10), month = today.slice(0, 7) + "-01";
  const week = new Date(Date.now() - 6 * 864e5).toISOString().slice(0, 10);
  const q = (where, ...a) => env.DB.prepare(`SELECT ${tot} FROM jobs WHERE ${where}`).bind(...a).first();
  const [t, w, m, all] = await Promise.all([q("created_at >= ?", today), q("created_at >= ?", week), q("created_at >= ?", month), q("1=1")]);
  const since = new Date(Date.now() - 13 * 864e5).toISOString().slice(0, 10);
  const { results: days } = await env.DB.prepare(`SELECT substr(created_at,1,10) AS day, ${tot} FROM jobs WHERE created_at >= ? GROUP BY day ORDER BY day`).bind(since).all();
  const { results: live } = await env.DB.prepare("SELECT id,title,status,in_tok,out_tok,cache_w,cache_r,cost_usd,turns,model,started_at FROM jobs WHERE status IN ('queued','running','cancelling') ORDER BY created_at DESC").all();
  const { results: models } = await env.DB.prepare(`SELECT COALESCE(model,'unknown') AS model, ${tot} FROM jobs WHERE created_at >= ? GROUP BY model ORDER BY tokens DESC`).bind(month).all();
  const settings = (await getKV(env, "settings")) || {};
  const plan = await getKV(env, "plan");
  return json({ ok: true, today: t, week: w, month: m, all, days, live, models, settings, plan, month_start: month });
}
async function saveSettings(req, env) {
  const b = await req.json().catch(() => ({}));
  const num = x => (x === "" || x == null || isNaN(+x) || +x < 0) ? null : +x;
  const v = { budget_usd: num(b.budget_usd), budget_tokens: num(b.budget_tokens), plan_name: b.plan_name ? String(b.plan_name).slice(0, 40) : null };
  await env.DB.prepare("INSERT INTO kv (k,v,at) VALUES ('settings',?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v, at=excluded.at").bind(JSON.stringify(v), now()).run();
  return json({ ok: true, settings: v });
}
async function jobResult(id, req, env) {
  if (!keyOk(req, env.BUILD_KEY)) return bad("bad build key", 401);
  const j = await env.DB.prepare("SELECT id, lead_id, status, cancel_req FROM jobs WHERE id=?").bind(id).first();
  if (!j) return bad("not found", 404);
  if (j.cancel_req || j.status === "cancelled") return json({ ok: false, error: "This build was cancelled", cancel: true }, 409);
  const html = await req.text();
  if (!/<html[\s>]/i.test(html)) return bad("that is not an HTML page");
  await env.SAMPLES.put("s:" + id, html, { metadata: { size: html.length, at: now() } });
  const t = now();
  await env.DB.prepare("UPDATE jobs SET status='done', stage='Sample ready', size=?, updated_at=?, finished_at=? WHERE id=?").bind(html.length, t, t, id).run();
  if (j.lead_id) await env.DB.prepare("UPDATE leads SET status = CASE WHEN status IN ('NEW','SAMPLING') THEN 'SAMPLE_READY' ELSE status END WHERE id=?").bind(j.lead_id).run();
  return json({ ok: true, size: html.length });
}
async function setLead(id, req, env) {
  const b = await req.json().catch(() => ({}));
  const ok = ["NEW", "SAMPLING", "SAMPLE_READY", "SENT", "REPLIED", "WON", "LOST"];
  if (b.status && !ok.includes(b.status)) return bad("unknown status");
  await env.DB.prepare("UPDATE leads SET status=COALESCE(?,status), notes=COALESCE(?,notes) WHERE id=?").bind(b.status || null, b.notes ?? null, id).run();
  return json({ ok: true });
}
async function delJob(id, env) {
  const j = await env.DB.prepare("SELECT status FROM jobs WHERE id=?").bind(id).first();
  if (j && isActive(j.status)) return bad("Cancel the build before deleting it", 409);
  await env.SAMPLES.delete("s:" + id);
  await env.DB.prepare("DELETE FROM jobs WHERE id=?").bind(id).run();
  return json({ ok: true });
}
// Private: only for the logged-in dashboard. ?download=1 saves it as index.html.
async function sampleHtml(id, url, env) {
  const html = await env.SAMPLES.get("s:" + id);
  if (!html) return new Response("<!doctype html><meta charset=utf-8><title>Not ready</title><body style='font:16px system-ui;padding:40px;background:#0b120f;color:#e6dac1'>This sample isn't ready yet.", { status: 404, headers: { "content-type": "text/html; charset=utf-8" } });
  const h = { "content-type": "text/html; charset=utf-8", "cache-control": "private, no-store", "x-robots-tag": "noindex, nofollow", "x-frame-options": "SAMEORIGIN" };
  if (url.searchParams.get("download")) h["content-disposition"] = 'attachment; filename="index.html"';
  return new Response(html, { headers: h });
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url), p = url.pathname, m = req.method;
    try {
      if (!p.startsWith("/api/")) return env.ASSETS.fetch(req);
      await ensureSchema(env);

      if (p === "/api/ingest" && m === "POST") return ingest(req, env);
      let mm;
      if ((mm = p.match(/^\/api\/runner\/([\w-]+)\/(spec|status|result)$/))) {
        if (mm[2] === "spec" && m === "GET") return jobSpec(mm[1], req, env);
        if (mm[2] === "status" && m === "POST") return jobStatus(mm[1], req, env);
        if (mm[2] === "result" && m === "PUT") return jobResult(mm[1], req, env);
      }
      if (p === "/api/login" && m === "POST") {
        const b = await req.json().catch(() => ({}));
        if (!env.DASH_PASSWORD) return bad("Set the DASH_PASSWORD secret on the Worker first", 500);
        if (!safeEq(b.password, env.DASH_PASSWORD)) return bad("Wrong password", 401);
        return new Response(JSON.stringify({ ok: true }), { headers: { ...JSON_H, "set-cookie": `sb=${encodeURIComponent(await makeSession(env))}; Path=/; Max-Age=2592000; HttpOnly; Secure; SameSite=Lax` } });
      }
      if (p === "/api/logout") return new Response(JSON.stringify({ ok: true }), { headers: { ...JSON_H, "set-cookie": "sb=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax" } });

      // everything below needs the dashboard login (or the ingest key, for scripts)
      if (!(await isAuthed(req, env)) && !keyOk(req, env.INGEST_KEY)) return bad("login", 401);
      if (p === "/api/import" && m === "POST") return ingest(req, env, true);
      if (p === "/api/usage" && m === "GET") return usage(env);
      if (p === "/api/usage/settings" && m === "POST") return saveSettings(req, env);
      if (p === "/api/me") return json({ ok: true, repo: env.GITHUB_REPO, ready: { github: !!env.GITHUB_TOKEN, build: !!env.BUILD_KEY, ingest: !!env.INGEST_KEY } });
      if (p === "/api/leads" && m === "GET") return listLeads(url, env);
      if ((mm = p.match(/^\/api\/leads\/(.+)$/)) && m === "POST") return setLead(decodeURIComponent(mm[1]), req, env);
      if (p === "/api/jobs" && m === "GET") return listJobs(url, env);
      if (p === "/api/jobs" && m === "POST") return createJob(req, env);
      if ((mm = p.match(/^\/api\/jobs\/([\w-]+)\/cancel$/)) && m === "POST") return cancelJob(mm[1], env);
      if ((mm = p.match(/^\/api\/jobs\/([\w-]+)\/html$/)) && m === "GET") {
        if (!(await isAuthed(req, env))) return bad("login", 401);
        return sampleHtml(mm[1], url, env);
      }
      if ((mm = p.match(/^\/api\/jobs\/([\w-]+)$/))) {
        if (m === "GET") return jobDetail(mm[1], env);
        if (m === "DELETE") return delJob(mm[1], env);
      }
      return bad("not found", 404);
    } catch (e) {
      return bad(String(e && e.message || e), 500);
    }
  },
};
