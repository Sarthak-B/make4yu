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
  "ALTER TABLE jobs ADD COLUMN cancel_sent INTEGER DEFAULT 0", "ALTER TABLE jobs ADD COLUMN gh_at INTEGER DEFAULT 0", "ALTER TABLE jobs ADD COLUMN gh_state TEXT",
  `CREATE TABLE IF NOT EXISTS claudes (id TEXT PRIMARY KEY, name TEXT NOT NULL, kind TEXT, token_enc TEXT, hint TEXT, sort INTEGER DEFAULT 0,
    plan TEXT, plan_at TEXT, last_used TEXT, created_at TEXT, updated_at TEXT)`,
  "ALTER TABLE jobs ADD COLUMN claude_id TEXT", "ALTER TABLE jobs ADD COLUMN claude_name TEXT",
  "ALTER TABLE claudes ADD COLUMN model TEXT", "ALTER TABLE claudes ADD COLUMN effort TEXT", "ALTER TABLE claudes ADD COLUMN models TEXT", "ALTER TABLE claudes ADD COLUMN models_at TEXT",
  "ALTER TABLE jobs ADD COLUMN req_model TEXT", "ALTER TABLE jobs ADD COLUMN req_effort TEXT",
  "ALTER TABLE jobs ADD COLUMN deleted INTEGER DEFAULT 0", "ALTER TABLE jobs ADD COLUMN cancel_at INTEGER",
  "CREATE TABLE IF NOT EXISTS skills (id TEXT PRIMARY KEY, name TEXT, description TEXT, files INTEGER, size INTEGER, created_at TEXT, updated_at TEXT)",
  "ALTER TABLE jobs ADD COLUMN skill_id TEXT", "ALTER TABLE jobs ADD COLUMN skill_name TEXT",
  `CREATE TABLE IF NOT EXISTS access (id TEXT PRIMARY KEY, name TEXT, note TEXT, status TEXT, quota INTEGER DEFAULT 0, used INTEGER DEFAULT 0,
    ua TEXT, ip TEXT, requested_at TEXT, decided_at TEXT, updated_at TEXT)`,
  "ALTER TABLE jobs ADD COLUMN device_id TEXT", "ALTER TABLE jobs ADD COLUMN by_name TEXT",
  "ALTER TABLE access ADD COLUMN claude_ids TEXT",
  "CREATE TABLE IF NOT EXISTS uploads (id TEXT PRIMARY KEY, name TEXT, type TEXT, size INTEGER, job_id TEXT, created_at TEXT)",
  "ALTER TABLE jobs ADD COLUMN attachments TEXT"];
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

// ---------- passcodes (stored as PBKDF2 hashes, never in plain text) ----------
const b64u = buf => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/[+/=]/g, c => ({ "+": "-", "/": "_", "=": "" }[c]));
const unb64u = s => Uint8Array.from(atob(s.replace(/-/g, "+").replace(/_/g, "/") + "===".slice((s.length + 3) % 4)), c => c.charCodeAt(0));
async function pbkdf2(pass, salt, iter) {
  const k = await crypto.subtle.importKey("raw", enc.encode(pass), "PBKDF2", false, ["deriveBits"]);
  return b64u(await crypto.subtle.deriveBits({ name: "PBKDF2", hash: "SHA-256", salt, iterations: iter }, k, 256));
}
async function hashPass(pass) {
  const salt = crypto.getRandomValues(new Uint8Array(16));
  return `pbkdf2$100000$${b64u(salt)}$${await pbkdf2(pass, salt, 100000)}`;
}
async function verifyPass(pass, stored) {
  const [alg, iter, salt, hash] = String(stored || "").split("$");
  if (alg !== "pbkdf2" || !pass) return false;
  return safeEq(await pbkdf2(String(pass), unb64u(salt), +iter), hash);
}
async function getRaw(env, k) { const r = await env.DB.prepare("SELECT v FROM kv WHERE k=?").bind(k).first(); return r ? JSON.parse(r.v) : null; }
async function setRaw(env, k, v) { await env.DB.prepare("INSERT INTO kv (k,v,at) VALUES (?,?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v, at=excluded.at").bind(k, JSON.stringify(v), now()).run(); }
// Admin passcode: the ADMIN_PASSCODE secret (if set) wins and is the recovery route; otherwise the one set in the
// admin panel; otherwise the starter hash in wrangler.jsonc (ADMIN_HASH).
async function adminRef(env) {
  if (env.ADMIN_PASSCODE) return { plain: env.ADMIN_PASSCODE, id: "secret|" + env.ADMIN_PASSCODE };
  const h = (await getRaw(env, "admin_pass"))?.hash || env.ADMIN_HASH || "";
  return h ? { hash: h, id: h } : null;
}
async function adminPassOk(env, pass) {
  const a = await adminRef(env);
  if (!a || !pass) return false;
  return a.plain ? safeEq(pass, a.plain) : verifyPass(pass, a.hash);
}
async function adminSessKey(env) { const a = await adminRef(env); return a ? "sb-admin|" + a.id + "|" + sessionKey(env) : null; }
async function isAdmin(req, env) {
  const m = (req.headers.get("cookie") || "").match(/(?:^|;\s*)sba=([^;]+)/);
  if (!m) return false;
  const [exp, sig] = decodeURIComponent(m[1]).split(".");
  const key = await adminSessKey(env);
  if (!key || !exp || +exp < Date.now()) return false;
  return safeEq(sig, await hmac(key, "a" + exp));
}
// 5 wrong passcodes from one address = locked for 15 minutes
async function lockedMins(env, req, kind) {
  const r = await getRaw(env, `fail:${kind}:${req.headers.get("cf-connecting-ip") || "-"}`);
  return r && r.until > Date.now() ? Math.ceil((r.until - Date.now()) / 6e4) : 0;
}
async function noteFail(env, req, kind) {
  const k = `fail:${kind}:${req.headers.get("cf-connecting-ip") || "-"}`, r = await getRaw(env, k);
  const fresh = !r || Date.now() - (r.first || 0) > 15 * 60e3;
  const n = fresh ? 1 : (r.n || 0) + 1;
  await setRaw(env, k, { n, first: fresh ? Date.now() : r.first, until: n >= 5 ? Date.now() + 15 * 60e3 : 0 });
  return 5 - n;
}
const clearFail = (env, req, kind) => env.DB.prepare("DELETE FROM kv WHERE k=?").bind(`fail:${kind}:${req.headers.get("cf-connecting-ip") || "-"}`).run();

// ---------- device access: someone without the passcode asks, the admin approves N builds for that browser ----------
async function deviceOf(req, env) {
  const m = (req.headers.get("cookie") || "").match(/(?:^|;\s*)sbd=([^;]+)/);
  if (!m) return null;
  const [id, sig] = decodeURIComponent(m[1]).split(".");
  return id && safeEq(sig, await hmac("sb-device|" + sessionKey(env), "d" + id)) ? id : null;
}
async function deviceCookie(env, id) { return `sbd=${encodeURIComponent(id + "." + await hmac("sb-device|" + sessionKey(env), "d" + id))}; Path=/; Max-Age=31536000; HttpOnly; Secure; SameSite=Lax`; }
const accLeft = a => a && a.status === "approved" ? Math.max(0, (a.quota || 0) - (a.used || 0)) : 0;
async function accessMe(req, env) {
  let id = await deviceOf(req, env), set = null;
  if (!id) { id = "dv_" + rid(14); set = await deviceCookie(env, id); }
  const a = await env.DB.prepare("SELECT name, status, quota, used, requested_at, claude_ids FROM access WHERE id=?").bind(id).first();
  const body = { ok: true, status: a ? a.status : "none", name: a?.name || null, quota: a?.quota || 0, used: a?.used || 0, left: accLeft(a), requested_at: a?.requested_at || null,
    claude_ids: a && a.claude_ids ? JSON.parse(a.claude_ids) : null }; // null = every Claude
  return new Response(JSON.stringify(body), { headers: set ? { ...JSON_H, "set-cookie": set } : JSON_H });
}
async function accessRequest(req, env) {
  const id = await deviceOf(req, env);
  if (!id) return bad("Reload the page and try again");
  const b = await req.json().catch(() => ({}));
  const name = String(b.name || "").trim().slice(0, 40);
  if (name.length < 2) return bad("Write your name so the admin knows who's asking");
  const pend = await env.DB.prepare("SELECT COUNT(*) n FROM access WHERE status='pending'").first();
  const cur = await env.DB.prepare("SELECT status FROM access WHERE id=?").bind(id).first();
  if (!cur || cur.status !== "pending") if (pend.n >= 25) return bad("Too many open requests. Ask the admin directly.", 429);
  if (cur && cur.status === "approved" && b.force !== true) return json({ ok: true, status: "approved" });
  const t = now();
  await env.DB.prepare(`INSERT INTO access (id,name,note,status,quota,used,ua,ip,requested_at,updated_at) VALUES (?,?,?,'pending',0,0,?,?,?,?)
      ON CONFLICT(id) DO UPDATE SET name=excluded.name, note=excluded.note, status='pending', quota=0, used=0, ua=excluded.ua, ip=excluded.ip, requested_at=excluded.requested_at, updated_at=excluded.updated_at`)
    .bind(id, name, String(b.note || "").slice(0, 200), String(req.headers.get("user-agent") || "").slice(0, 300),
      req.headers.get("cf-connecting-ip") || "", t, t).run();
  return json({ ok: true, status: "pending" });
}
async function accessAdmin(req, env, path, method) {
  if (!(await isAdmin(req, env))) return json({ ok: false, code: "admin", error: "Admin access needed" }, 403);
  if (path === "/api/access" && method === "GET") {
    const { results } = await env.DB.prepare(`SELECT a.id, a.name, a.note, a.status, a.quota, a.used, a.ua, a.ip, a.requested_at, a.decided_at, a.claude_ids,
        (SELECT COUNT(*) FROM jobs j WHERE j.device_id=a.id AND j.status IN ('queued','running','cancelling')) AS running
      FROM access a WHERE a.status IN ('pending','approved') OR a.updated_at >= ? ORDER BY CASE a.status WHEN 'pending' THEN 0 WHEN 'approved' THEN 1 ELSE 2 END, a.updated_at DESC LIMIT 40`)
      .bind(new Date(Date.now() - 7 * 864e5).toISOString()).all();
    return json({ ok: true, access: results.map(r => ({ ...r, claude_ids: r.claude_ids ? JSON.parse(r.claude_ids) : null })) });
  }
  const mm = path.match(/^\/api\/access\/(dv_\w+)$/);
  if (mm && method === "POST") {
    const b = await req.json().catch(() => ({})), t = now();
    if (b.action === "approve") {
      const q = Math.max(1, Math.min(50, Math.floor(+b.quota || 0)));
      if (!q) return bad("How many builds?");
      // which Claudes this device may use (null/empty list from "all" = every Claude)
      let ids = null;
      if (Array.isArray(b.claude_ids)) {
        const { results: cl } = await env.DB.prepare("SELECT id FROM claudes").all();
        const valid = new Set(cl.map(c => c.id));
        ids = [...new Set(b.claude_ids.map(String))].filter(x => valid.has(x));
        if (!ids.length) return bad("Pick at least one Claude they can use");
        if (ids.length === valid.size) ids = null;
      }
      await env.DB.prepare("UPDATE access SET status='approved', quota=?, used=0, claude_ids=?, decided_at=?, updated_at=? WHERE id=?").bind(q, ids ? JSON.stringify(ids) : null, t, t, mm[1]).run();
    } else if (b.action === "deny") await env.DB.prepare("UPDATE access SET status='denied', decided_at=?, updated_at=? WHERE id=?").bind(t, t, mm[1]).run();
    else if (b.action === "revoke") await env.DB.prepare("UPDATE access SET status='revoked', decided_at=?, updated_at=? WHERE id=?").bind(t, t, mm[1]).run();
    else return bad("Unknown action");
    return json({ ok: true });
  }
  return bad("not found", 404);
}

// ---------- daily limits (the day runs midnight to midnight India time) ----------
const tzMs = env => (env.TZ_OFFSET_MIN != null ? +env.TZ_OFFSET_MIN : 330) * 6e4;
function dayStart(env) { const d = new Date(Date.now() + tzMs(env)); d.setUTCHours(0, 0, 0, 0); return new Date(d.getTime() - tzMs(env)).toISOString(); }
const nextReset = env => new Date(Date.parse(dayStart(env)) + 864e5).toISOString();
const TOK = "in_tok+out_tok+cache_w+cache_r";
async function todayUse(env) {
  const r = await env.DB.prepare(`SELECT COUNT(*) AS builds, COALESCE(SUM(${TOK}),0) AS tokens FROM jobs WHERE created_at >= ? AND NOT (status='failed' AND stage='Could not start')`).bind(dayStart(env)).first();
  return { builds: +r.builds || 0, tokens: +r.tokens || 0 };
}
async function getLimits(env) { const s = (await getRaw(env, "settings")) || {}; return { builds_day: s.builds_day ?? null, tokens_day: s.tokens_day ?? null }; }
// How many more tokens this job may use today before it has to stop (null = no limit)
async function allowFor(env, j) {
  const L = await getLimits(env);
  if (!L.tokens_day) return null;
  const t = await todayUse(env), mine = Date.parse(j.created_at) >= Date.parse(dayStart(env)) ? (+j.in_tok + +j.out_tok + +j.cache_w + +j.cache_r) || 0 : 0;
  return Math.max(0, L.tokens_day - (t.tokens - mine));
}
async function stopForLimit(env, id) {
  const j = await env.DB.prepare("SELECT * FROM jobs WHERE id=?").bind(id).first();
  if (!j || !isActive(j.status)) return;
  const t = now(), msg = "Stopped: the daily token limit was reached. It resets at midnight, or the admin can raise it.";
  await env.DB.prepare("UPDATE jobs SET status='cancelled', stage='Stopped at daily token limit', error=?, cancel_req=1, finished_at=?, updated_at=? WHERE id=?").bind(msg, t, t, id).run();
  await cancelRun(env, j).catch(() => false);
  await setLeadAfter(env, j.lead_id);
}

// ---------- Claude accounts (tokens encrypted with AES-GCM; the key comes from a Worker secret) ----------
async function tokKey(env) {
  const raw = await crypto.subtle.digest("SHA-256", enc.encode("sb-claude-tokens|" + (env.TOKEN_KEY || env.BUILD_KEY || "")));
  return crypto.subtle.importKey("raw", raw, "AES-GCM", false, ["encrypt", "decrypt"]);
}
async function sealTok(env, t) {
  const iv = crypto.getRandomValues(new Uint8Array(12));
  return b64u(iv) + "." + b64u(await crypto.subtle.encrypt({ name: "AES-GCM", iv }, await tokKey(env), enc.encode(t)));
}
async function openTok(env, s) {
  try { const [iv, ct] = String(s).split("."); return new TextDecoder().decode(await crypto.subtle.decrypt({ name: "AES-GCM", iv: unb64u(iv) }, await tokKey(env), unb64u(ct))); }
  catch { return null; }
}
function tokKind(t) {
  t = String(t || "").trim();
  if (/^sk-ant-oat\d*-[\w-]{20,400}$/.test(t)) return "oauth";
  if (/^sk-ant-api\d*-[\w-]{20,400}$/.test(t)) return "api";
  return null;
}
const hintOf = t => "…" + String(t).trim().slice(-4);
async function nextName(env) {
  const { results } = await env.DB.prepare("SELECT name FROM claudes").all();
  const used = new Set(results.map(r => r.name.toLowerCase()));
  for (let i = 1; ; i++) if (!used.has("claude " + i)) return "Claude " + i;
}
async function saveClaude(env, { id, name, token }) {
  const t = now(), kind = tokKind(token);
  if (!kind) throw new Error("That doesn't look like a Claude token. It starts with sk-ant-oat (from claude setup-token) or sk-ant-api (an API key).");
  const sealed = await sealTok(env, token.trim());
  if (id && await env.DB.prepare("SELECT 1 FROM claudes WHERE id=?").bind(id).first()) {
    await env.DB.prepare("UPDATE claudes SET kind=?, token_enc=?, hint=?, name=COALESCE(?,name), updated_at=? WHERE id=?").bind(kind, sealed, hintOf(token), name || null, t, id).run();
    return id;
  }
  id = "cl_" + rid(8);
  const max = await env.DB.prepare("SELECT COALESCE(MAX(sort),0) m FROM claudes").first();
  await env.DB.prepare("INSERT INTO claudes (id,name,kind,token_enc,hint,sort,created_at,updated_at) VALUES (?,?,?,?,?,?,?,?)")
    .bind(id, String(name || await nextName(env)).slice(0, 40), kind, sealed, hintOf(token), (max.m || 0) + 1, t, t).run();
  return id;
}
async function listClaudes(env) {
  const start = dayStart(env), month = new Date(Date.now() + tzMs(env)).toISOString().slice(0, 7) + "-01";
  const { results } = await env.DB.prepare(`SELECT c.id, c.name, c.kind, c.hint, c.sort, c.plan, c.plan_at, c.last_used, c.created_at, c.model, c.effort, c.models, c.models_at,
      (SELECT COALESCE(SUM(${TOK}),0) FROM jobs j WHERE j.claude_id=c.id AND j.created_at>=?) AS tok_today,
      (SELECT COUNT(*) FROM jobs j WHERE j.claude_id=c.id AND j.created_at>=?) AS builds_today,
      (SELECT COALESCE(SUM(${TOK}),0) FROM jobs j WHERE j.claude_id=c.id AND j.created_at>=?) AS tok_month,
      (SELECT COUNT(*) FROM jobs j WHERE j.claude_id=c.id AND j.status IN ('queued','running','cancelling')) AS busy
    FROM claudes c ORDER BY c.sort, c.created_at`).bind(start, start, month).all();
  return results.map(r => ({ ...r, plan: r.plan ? JSON.parse(r.plan) : null, models: r.models ? JSON.parse(r.models) : null }));
}
async function claudesApi(req, env, url, path, method) {
  if (path === "/api/claudes" && method === "GET") {
    if (url.searchParams.get("fresh")) await freshenClaudes(env, +url.searchParams.get("fresh") > 1 ? 0 : 120e3).catch(() => {});
    return json({ ok: true, claudes: await listClaudes(env), models: MODELS, efforts: EFFORTS });
  }
  let pm;
  if ((pm = path.match(/^\/api\/claudes\/(cl_\w+)\/(prefs|check)$/)) && method === "POST") { // any logged-in user: pick model/effort, re-check
    const c = await env.DB.prepare("SELECT * FROM claudes WHERE id=?").bind(pm[1]).first();
    if (!c) return bad("That Claude was removed", 404);
    if (pm[2] === "check") { const m = await probeModels(env, c); await refreshPlan(env, c); return json({ ok: true, models: m }); }
    const b = await req.json().catch(() => ({}));
    const model = b.model ? String(b.model) : null, effort = b.effort ? String(b.effort) : null;
    if (model && !MODELS.some(m => m.id === model)) return bad("Unknown model");
    if (effort && !EFFORTS.includes(effort)) return bad("Unknown effort level");
    const av = c.models ? JSON.parse(c.models) : {};
    if (model && av[model]?.s === "no") return json({ ok: false, code: "model", error: `${MODELS.find(m => m.id === model).name} is not available on ${c.name}'s plan` }, 400);
    await env.DB.prepare("UPDATE claudes SET model=?, effort=?, updated_at=? WHERE id=?").bind(model, effort, now(), c.id).run();
    return json({ ok: true });
  }
  if (!(await isAdmin(req, env))) return json({ ok: false, code: "admin", error: "Admin access needed" }, 403);
  const b = method === "GET" || method === "DELETE" ? {} : await req.json().catch(() => ({}));
  let mm;
  if (path === "/api/claudes" && method === "POST") {
    try {
      const id = await saveClaude(env, { name: b.name ? String(b.name).trim() : null, token: String(b.token || "") });
      const c = await env.DB.prepare("SELECT * FROM claudes WHERE id=?").bind(id).first();
      await Promise.all([probeModels(env, c), refreshPlan(env, c)]).catch(() => {});
      return json({ ok: true, id });
    }
    catch (e) { return bad(e.message); }
  }
  if (path === "/api/claudes/code" && method === "POST") { // one-time code for connecting from a terminal
    const code = rid(4) + "-" + rid(4), name = b.name ? String(b.name).trim().slice(0, 40) : await nextName(env);
    await setRaw(env, "connect:" + code, { name, id: b.id || null, exp: Date.now() + 15 * 60e3 });
    return json({ ok: true, code, name, expires_in: 900 });
  }
  if ((mm = path.match(/^\/api\/claudes\/code\/([\w-]+)$/)) && method === "GET") {
    const r = await getRaw(env, "connect:" + mm[1]);
    return json({ ok: true, used: !r || !!r.used, id: r?.done_id || null, expired: !!r && !r.used && r.exp < Date.now() });
  }
  if ((mm = path.match(/^\/api\/claudes\/(cl_\w+)$/))) {
    const id = mm[1];
    if (method === "DELETE") {
      const busy = await env.DB.prepare("SELECT 1 FROM jobs WHERE claude_id=? AND status IN ('queued','running','cancelling') LIMIT 1").bind(id).first();
      if (busy) return bad("This Claude is building right now. Cancel that build first.", 409);
      await env.DB.prepare("DELETE FROM claudes WHERE id=?").bind(id).run();
      return json({ ok: true });
    }
    if (method === "POST") {
      if (b.token) {
        try { await saveClaude(env, { id, name: b.name ? String(b.name).trim().slice(0, 40) : null, token: String(b.token) }); } catch (e) { return bad(e.message); }
        await env.DB.prepare("UPDATE claudes SET models=NULL, models_at=NULL WHERE id=?").bind(id).run();
        const c = await env.DB.prepare("SELECT * FROM claudes WHERE id=?").bind(id).first();
        await Promise.all([probeModels(env, c), refreshPlan(env, c)]).catch(() => {});
      }
      else if (b.name) await env.DB.prepare("UPDATE claudes SET name=?, updated_at=? WHERE id=?").bind(String(b.name).trim().slice(0, 40), now(), id).run();
      if (b.move) { // reorder: move up/down
        const list = (await listClaudes(env)).map(c => c.id), i = list.indexOf(id), k = i + (b.move < 0 ? -1 : 1);
        if (i >= 0 && k >= 0 && k < list.length) { [list[i], list[k]] = [list[k], list[i]]; await env.DB.batch(list.map((x, n) => env.DB.prepare("UPDATE claudes SET sort=? WHERE id=?").bind(n + 1, x))); }
      }
      return json({ ok: true });
    }
  }
  return bad("not found", 404);
}
// ---------- models, effort and live plan limits per Claude ----------
const MODELS = [
  { id: "claude-fable-5-2", name: "Fable 5.2", note: "Mythos tier" },
  { id: "claude-opus-5-5", name: "Opus 5.5", note: "best for full sites" },
  { id: "claude-sonnet-5-5", name: "Sonnet 5.5", note: "fast, solid" },
  { id: "claude-haiku-5-5", name: "Haiku 5.5", note: "quickest, lightest" },
];
const EFFORTS = ["low", "medium", "high", "xhigh", "max"];
const AH = (c, token) => c.kind === "api"
  ? { "x-api-key": token, "anthropic-version": "2023-06-01", "content-type": "application/json" }
  : { authorization: "Bearer " + token, "anthropic-version": "2023-06-01", "anthropic-beta": "oauth-2025-04-20", "content-type": "application/json", "user-agent": "claude-cli/2 (external, cli)" };
// Ask Anthropic for a 1-token reply from each model with this Claude's token: tells us which models its plan includes.
async function probeModels(env, c) {
  const token = await openTok(env, c.token_enc); if (!token) return null;
  const out = {};
  await Promise.all(MODELS.map(async m => {
    try {
      const r = await fetch("https://api.anthropic.com/v1/messages", { method: "POST", headers: AH(c, token), signal: AbortSignal.timeout(20000),
        body: JSON.stringify({ model: m.id, max_tokens: 1, system: "You are Claude Code, Anthropic's official CLI for Claude.", messages: [{ role: "user", content: "hi" }] }) });
      const t = await r.text(); let e = ""; try { const j = JSON.parse(t); e = (j.error && (j.error.message || j.error.type)) || ""; } catch {}
      if (r.ok) out[m.id] = { s: "ok" };
      else if (r.status === 404 || (r.status === 403 && /model|plan|access|permission/i.test(e)) || (r.status === 400 && /model/i.test(e) && !/claude code/i.test(e)))
        out[m.id] = { s: "no", msg: "Not available on this plan" };
      else if (r.status === 401) out[m.id] = { s: "unknown", msg: "Token rejected: reconnect this Claude" };
      else if (r.status === 429 || r.status === 529) out[m.id] = { s: "ok", msg: "Available (busy right now)" };
      else out[m.id] = { s: "unknown", msg: "Couldn't check (" + r.status + ")" };
    } catch { out[m.id] = { s: "unknown", msg: "Couldn't check" }; }
  }));
  // keep what real builds already learned ("no" from a failed build wins over a probe we couldn't complete)
  const prev = c.models ? JSON.parse(c.models) : {};
  for (const k in prev) if (prev[k].s === "no" && out[k]?.s === "unknown") out[k] = prev[k];
  await env.DB.prepare("UPDATE claudes SET models=?, models_at=? WHERE id=?").bind(JSON.stringify(out), now(), c.id).run();
  return out;
}
// Subscription limits (5-hour / weekly) right now. Best effort: not a documented API.
async function refreshPlan(env, c) {
  if (c.kind === "api") return null;
  const token = await openTok(env, c.token_enc); if (!token) return null;
  try {
    const r = await fetch("https://api.anthropic.com/api/oauth/usage", { headers: { authorization: "Bearer " + token, "anthropic-beta": "oauth-2025-04-20", "user-agent": "samplebuild" }, signal: AbortSignal.timeout(8000) });
    if (!r.ok) return null;
    const d = await r.json(), pick = x => x && typeof x === "object" ? { utilization: x.utilization ?? null, resets_at: x.resets_at ?? null } : null;
    const plan = { five_hour: pick(d.five_hour), seven_day: pick(d.seven_day), seven_day_opus: pick(d.seven_day_opus) };
    await env.DB.prepare("UPDATE claudes SET plan=?, plan_at=? WHERE id=?").bind(JSON.stringify(plan), now(), c.id).run();
    return plan;
  } catch { return null; }
}
async function freshenClaudes(env, maxAgeMs = 120e3) {
  const { results } = await env.DB.prepare("SELECT id, kind, token_enc, plan_at, models, models_at FROM claudes").all();
  await Promise.all(results.map(async c => {
    if (c.kind !== "api" && (!c.plan_at || Date.now() - Date.parse(c.plan_at) > maxAgeMs)) await refreshPlan(env, c);
    if (!c.models_at) await probeModels(env, c);
  }));
}

// Called from a terminal with the one-time code (no dashboard login): stores the token for the named Claude
async function connectClaude(req, env) {
  const lock = await lockedMins(env, req, "connect");
  if (lock) return bad(`Too many tries. Wait ${lock} min.`, 429);
  const b = await req.json().catch(() => ({}));
  const code = String(b.code || "").trim(), r = code && await getRaw(env, "connect:" + code);
  if (!r || r.used || r.exp < Date.now()) { await noteFail(env, req, "connect"); return bad("This connect code is wrong or expired. Make a new one in the Admin panel.", 401); }
  try {
    const id = await saveClaude(env, { id: r.id, name: r.id ? null : r.name, token: String(b.token || "") });
    await setRaw(env, "connect:" + code, { ...r, used: true, done_id: id });
    if (r.id) await env.DB.prepare("UPDATE claudes SET models=NULL, models_at=NULL WHERE id=?").bind(id).run();
    const full = await env.DB.prepare("SELECT * FROM claudes WHERE id=?").bind(id).first();
    await Promise.all([probeModels(env, full), refreshPlan(env, full)]).catch(() => {});
    const c = await env.DB.prepare("SELECT name FROM claudes WHERE id=?").bind(id).first();
    return json({ ok: true, connected: c.name, message: `${c.name} is connected to samplebuild.make4yu.com. You can close this terminal.` });
  } catch (e) { return bad(e.message); }
}
// The skill every build uses lives in the repo (samplebuild/skill), so a new Claude needs nothing installed
async function skillInfo(env) {
  const base = `${env.GITHUB_API || "https://api.github.com"}/repos/${env.GITHUB_REPO}`;
  const h = { accept: "application/vnd.github+json", "user-agent": "samplebuild", ...(env.GITHUB_TOKEN ? { authorization: "Bearer " + env.GITHUB_TOKEN } : {}) };
  const out = { ok: true, name: "stunning-site-builder", path: "samplebuild/skill/stunning-site-builder", url: `https://github.com/${env.GITHUB_REPO}/tree/${env.GITHUB_REF || "main"}/samplebuild/skill/stunning-site-builder` };
  try {
    const [c, t] = await Promise.all([
      fetch(`${base}/commits?path=samplebuild/skill&per_page=1&sha=${env.GITHUB_REF || "main"}`, { headers: h }).then(r => r.ok ? r.json() : []),
      fetch(`${base}/git/trees/${env.GITHUB_REF || "main"}?recursive=1`, { headers: h }).then(r => r.ok ? r.json() : {}),
    ]);
    if (c[0]) Object.assign(out, { updated_at: c[0].commit?.committer?.date, message: (c[0].commit?.message || "").split("\n")[0], sha: c[0].sha?.slice(0, 7) });
    const files = (t.tree || []).filter(x => x.type === "blob" && x.path.startsWith(out.path + "/"));
    out.files = files.length; out.parts = [...new Set(files.map(x => x.path.slice(out.path.length + 1).split("/")[0]))];
  } catch (e) { out.error = "Could not reach GitHub"; }
  return json(out);
}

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
  const sql = `SELECT l.*, j.status AS job_status FROM leads l LEFT JOIN jobs j ON j.id = l.last_job
    ${where.length ? "WHERE " + where.join(" AND ") : ""} ORDER BY ${order} LIMIT ${limit}`;
  const { results } = await env.DB.prepare(sql).bind(...args).all();
  const stats = await env.DB.prepare(`SELECT COUNT(*) total, SUM(score_label='HOT') hot, SUM(website_status IN ('NO_WEBSITE','SOCIAL_ONLY')) noweb,
    (SELECT COUNT(DISTINCT lead_id) FROM jobs WHERE status='done' AND deleted=0 AND lead_id IS NOT NULL) sampled, MAX(updated_at) last FROM leads`).first();
  return json({ ok: true, leads: results.map(parseLead), stats });
}

// ---------- files given to a build (photos, logos, PDFs, documents, audio, video…) ----------
const MAX_UPLOAD = 25 * 1024 * 1024; // KV value limit
async function uploadFile(req, env) {
  const name = decodeURIComponent(req.headers.get("x-file-name") || "file").replace(/[\\/\0]/g, "_").slice(0, 120) || "file";
  const type = (req.headers.get("content-type") || "application/octet-stream").slice(0, 100);
  const len = +req.headers.get("content-length") || 0;
  if (len > MAX_UPLOAD) return bad(`${name} is over 25 MB. Make it smaller (or split it) and try again.`, 413);
  const buf = await req.arrayBuffer();
  if (!buf.byteLength) return bad("That file is empty");
  if (buf.byteLength > MAX_UPLOAD) return bad(`${name} is over 25 MB. Make it smaller (or split it) and try again.`, 413);
  const id = "up_" + rid(12);
  await env.SAMPLES.put("up:" + id, buf, { expirationTtl: 60 * 60 * 24 * 30, metadata: { name, type } });
  await env.DB.prepare("INSERT INTO uploads (id,name,type,size,created_at) VALUES (?,?,?,?,?)").bind(id, name, type, buf.byteLength, now()).run();
  return json({ ok: true, id, name, type, size: buf.byteLength });
}
async function runnerUpload(req, env, jobId, upId) {
  if (!keyOk(req, env.BUILD_KEY)) return bad("unauthorized", 401);
  const j = await env.DB.prepare("SELECT attachments FROM jobs WHERE id=?").bind(jobId).first();
  const list = j && j.attachments ? JSON.parse(j.attachments) : [];
  if (!list.some(a => a.id === upId)) return bad("not found", 404);
  const v = await env.SAMPLES.getWithMetadata("up:" + upId, "arrayBuffer");
  if (!v || !v.value) return bad("That file has expired", 410);
  return new Response(v.value, { headers: { "content-type": (v.metadata && v.metadata.type) || "application/octet-stream" } });
}

// ---------- what the dashboard shows while a build runs (details stay in the admin panel) ----------
function phaseOf(j) {
  const st = String(j.stage || "");
  if (j.status === "queued") return "Waiting for GitHub";
  if (j.status === "cancelling") return "Stopping the build";
  if (!isActive(j.status)) return st;
  if (/your files|your links|reading files|opening links|transcrib/i.test(st)) return "Reading what you gave";
  if (/upload/i.test(st)) return "Saving the sample";
  if (/claude finished/i.test(st)) return "Finishing up";
  if (/test|screen size|playwright|qa/i.test(st)) return "Testing on every screen";
  if (/photo|unsplash|crop|compress|image|searching|opening/i.test(st)) return "Picking photos";
  if (/planning/i.test(st)) return "Planning the website";
  if (/writing|editing|building the page/i.test(st)) return "Building the website";
  if (/starting|skill|reading/i.test(st)) return "Getting ready";
  return "Building on GitHub";
}

// ---------- skills: the built-in one lives in the repo; imported ones are stored here and sent to the runner ----------
const BUILTIN_SKILL = { id: "builtin", name: "stunning-site-builder", description: "make4yu's website skill (from the repo)", builtin: true };
async function defaultSkillId(env) { return ((await getRaw(env, "settings")) || {}).default_skill || "builtin"; }
async function listSkills(env) {
  const { results } = await env.DB.prepare("SELECT id, name, description, files, size, created_at, updated_at FROM skills ORDER BY created_at DESC").all();
  return [BUILTIN_SKILL, ...results];
}
async function getSkill(env, id) {
  if (!id || id === "builtin") return BUILTIN_SKILL;
  return env.DB.prepare("SELECT id, name, description FROM skills WHERE id=?").bind(id).first();
}
function frontmatter(md) {
  const m = String(md).match(/^---\s*\n([\s\S]*?)\n---/); const out = {};
  if (m) for (const line of m[1].split("\n")) { const k = line.match(/^(\w[\w-]*):\s*(.*)$/); if (k) out[k[1]] = k[2].replace(/^["']|["']$/g, "").trim(); }
  return out;
}
async function skillsApi(req, env, path, method) {
  if (!(await isAdmin(req, env))) return json({ ok: false, code: "admin", error: "Admin access needed" }, 403);
  let mm;
  if (path === "/api/skills" && method === "GET") return json({ ok: true, skills: await listSkills(env), default: await defaultSkillId(env) });
  if (path === "/api/skills/default" && method === "POST") {
    const b = await req.json().catch(() => ({}));
    if (!(await getSkill(env, b.id))) return bad("Unknown skill");
    const cur = (await getRaw(env, "settings")) || {}; cur.default_skill = b.id === "builtin" ? null : b.id;
    await setRaw(env, "settings", cur); return json({ ok: true });
  }
  if (path === "/api/skills" && method === "POST") {
    const b = await req.json().catch(() => ({}));
    const files = b.files && typeof b.files === "object" ? b.files : null;
    if (!files) return bad("Send the skill files");
    const clean = {}; let size = 0;
    for (const [k, v] of Object.entries(files)) {
      const pth = String(k).replace(/\\/g, "/").split("/").filter(x => x && x !== "." && x !== "..").join("/");
      if (!pth || /(^|\/)(__MACOSX|\.DS_Store)/.test(pth)) continue;
      clean[pth] = String(v); size += String(v).length * 0.75;
    }
    if (!clean["SKILL.md"]) return bad("A skill needs a SKILL.md at its top level");
    if (size > 20e6) return bad("That skill is too big (over 20 MB)");
    let md = ""; try { md = new TextDecoder().decode(unb64u(clean["SKILL.md"].replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, ""))); } catch { return bad("Couldn't read SKILL.md"); }
    const fm = frontmatter(md), name = slugify(b.name || fm.name || "skill") || "skill";
    const id = "sk_" + rid(8), t = now();
    await env.SAMPLES.put("skill:" + id, JSON.stringify(clean));
    await env.DB.prepare("INSERT INTO skills (id,name,description,files,size,created_at,updated_at) VALUES (?,?,?,?,?,?,?)")
      .bind(id, name, String(fm.description || "").slice(0, 300), Object.keys(clean).length, Math.round(size), t, t).run();
    return json({ ok: true, id, name });
  }
  if ((mm = path.match(/^\/api\/skills\/(sk_\w+)$/)) && method === "DELETE") {
    if ((await defaultSkillId(env)) === mm[1]) return bad("This is the default skill. Make another one the default first.", 409);
    await env.SAMPLES.delete("skill:" + mm[1]);
    await env.DB.prepare("DELETE FROM skills WHERE id=?").bind(mm[1]).run();
    return json({ ok: true });
  }
  if ((mm = path.match(/^\/api\/skills\/(sk_\w+|builtin)\/md$/)) && method === "GET") {
    if (mm[1] === "builtin") return json({ ok: true, md: null });
    const f = JSON.parse((await env.SAMPLES.get("skill:" + mm[1])) || "{}");
    const md = f["SKILL.md"] ? new TextDecoder().decode(unb64u(f["SKILL.md"].replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, ""))) : "";
    return json({ ok: true, md: md.slice(0, 20000), files: Object.keys(f) });
  }
  return bad("not found", 404);
}
async function adminRuns(env) {
  const { results } = await env.DB.prepare("SELECT id,title,status,stage,log,claude_name,req_model,req_effort,skill_name,run_url,started_at,created_at FROM jobs WHERE deleted=0 AND (status IN ('queued','running','cancelling') OR finished_at >= ?) ORDER BY created_at DESC LIMIT 8")
    .bind(new Date(Date.now() - 30 * 60e3).toISOString()).all();
  return json({ ok: true, runs: results.map(r => ({ ...r, log: String(r.log || "").split("\n").slice(-40).join("\n") })) });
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
  const ok = await env.DB.prepare("SELECT 1 FROM jobs WHERE lead_id=? AND status='done' AND deleted=0 LIMIT 1").bind(leadId).first();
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
    if (j.cancel_req && !j.cancel_sent && (run.status !== "in_progress" || !j.cancel_at || Date.now() - j.cancel_at > 45e3)) await cancelRun(env, j);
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
  if (j.cancel_req) { st = "cancelled"; stage = "Cancelled"; }
  else if (run.conclusion === "cancelled") { st = "cancelled"; stage = "Cancelled on GitHub"; }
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
  // 1. build passcode (the admin passcode works too)
  const lock = await lockedMins(env, req, "build");
  if (lock) return json({ ok: false, code: "locked", error: `Too many wrong passcodes. Try again in ${lock} min.` }, 429);
  const pc = String(body.passcode || "");
  const bp = (await getRaw(env, "build_pass"))?.hash;
  const deviceId = await deviceOf(req, env);
  let viaDevice = null;
  if (!pc && deviceId) { // no passcode: an admin-approved device with builds left can start one
    const a = await env.DB.prepare("SELECT name, status, quota, used, claude_ids FROM access WHERE id=?").bind(deviceId).first();
    if (accLeft(a) > 0) viaDevice = { ...a, claude_ids: a.claude_ids ? JSON.parse(a.claude_ids) : null };
    else if (a && a.status === "pending") return json({ ok: false, code: "pending", error: "Your request is waiting for the admin. Or enter the build passcode." }, 403);
    else if (a && (a.status === "used" || (a.status === "approved" && !accLeft(a)))) return json({ ok: false, code: "used", error: "This device used all the builds it was allowed. Request access again." }, 403);
  }
  if (!viaDevice && !((bp && await verifyPass(pc, bp)) || await adminPassOk(env, pc))) {
    if (!pc) return json({ ok: false, code: "passcode", error: "Enter the build passcode, or request access" }, 403);
    const left = await noteFail(env, req, "build");
    return json({ ok: false, code: "passcode", error: left > 0 ? `Wrong passcode. ${left} tr${left === 1 ? "y" : "ies"} left.` : "Wrong passcode. Locked for 15 minutes." }, 403);
  }
  if (!viaDevice) await clearFail(env, req, "build");
  // 2. daily limits set by the admin
  const L = await getLimits(env), T = await todayUse(env);
  if (L.builds_day != null && T.builds >= L.builds_day)
    return json({ ok: false, code: "limit", error: `Daily limit reached: ${T.builds} of ${L.builds_day} builds used today. It resets at midnight.` }, 429);
  if (L.tokens_day && T.tokens >= L.tokens_day)
    return json({ ok: false, code: "limit", error: `Daily token limit reached (${Math.round(T.tokens / 1e3)}K of ${Math.round(L.tokens_day / 1e3)}K). It resets at midnight.` }, 429);
  // 3. which Claude builds it (none connected = the repo's CLAUDE_CODE_OAUTH_TOKEN secret)
  let claude = null;
  const hasClaudes = await env.DB.prepare("SELECT COUNT(*) n FROM claudes").first();
  if (hasClaudes.n) {
    claude = body.claude_id ? await env.DB.prepare("SELECT id, name, model, effort, models FROM claudes WHERE id=?").bind(body.claude_id).first()
      : await env.DB.prepare("SELECT id, name, model, effort, models FROM claudes ORDER BY sort, created_at LIMIT 1").first();
    if (!claude) return json({ ok: false, code: "claude", error: "That Claude was removed. Pick another one." }, 400);
  }
  if (viaDevice && viaDevice.claude_ids) {
    if (!claude || !viaDevice.claude_ids.includes(claude.id)) {
      const { results: names } = await env.DB.prepare(`SELECT name FROM claudes WHERE id IN (${viaDevice.claude_ids.map(() => "?").join(",")})`).bind(...viaDevice.claude_ids).all();
      return json({ ok: false, code: "claude_locked", error: `Your access is for ${names.map(n => n.name).join(" or ") || "another Claude"} only. Pick that one.` }, 403);
    }
  }
  const reqModel = (body.model !== undefined ? body.model : claude?.model) || null, reqEffort = (body.effort !== undefined ? body.effort : claude?.effort) || null;
  if (reqModel && !MODELS.some(m => m.id === reqModel)) return bad("Unknown model");
  if (reqEffort && !EFFORTS.includes(reqEffort)) return bad("Unknown effort level");
  if (reqModel && claude) {
    const av = claude.models ? JSON.parse(claude.models) : {};
    if (av[reqModel]?.s === "no") return json({ ok: false, code: "model", error: `${MODELS.find(m => m.id === reqModel).name} is not available on ${claude.name}'s plan. Pick another model.` }, 400);
  }
  const skillId = (body.skill_id && await isAdmin(req, env)) ? String(body.skill_id) : await defaultSkillId(env);
  const skill = await getSkill(env, skillId);
  if (!skill) return json({ ok: false, code: "skill", error: "That skill was removed. Pick another one in the Admin panel." }, 400);
  let attachments = [];
  if (Array.isArray(body.attachments) && body.attachments.length) {
    const ids = [...new Set(body.attachments.map(String))].slice(0, 20);
    const { results } = await env.DB.prepare(`SELECT id, name, type, size FROM uploads WHERE id IN (${ids.map(() => "?").join(",")})`).bind(...ids).all();
    if (results.length !== ids.length) return bad("Some files didn't finish uploading. Remove them and add them again.");
    attachments = results;
  }
  const prompt = String(body.prompt || "").trim().slice(0, 4000);
  let lead = null;
  if (body.lead_id) {
    lead = parseLead(await env.DB.prepare("SELECT * FROM leads WHERE id = ?").bind(body.lead_id).first());
    if (!lead) return bad("lead not found", 404);
    const busy = await env.DB.prepare("SELECT id FROM jobs WHERE lead_id=? AND status IN ('queued','running','cancelling') LIMIT 1").bind(lead.id).first();
    if (busy) return json({ ok: false, error: `A sample for ${lead.name} is already being built. Cancel it first or wait for it to finish.`, id: busy.id }, 409);
  } else if (!prompt) return bad("write a prompt or pick a lead");
  if (viaDevice) { // take one of this device's approved builds (atomic, so it can't go over)
    const r = await env.DB.prepare("UPDATE access SET used=used+1, status=CASE WHEN used+1>=quota THEN 'used' ELSE status END, updated_at=? WHERE id=? AND status='approved' AND used<quota").bind(now(), deviceId).run();
    if (!r.meta || !r.meta.changes) return json({ ok: false, code: "used", error: "This device used all the builds it was allowed. Request access again." }, 403);
  }
  const title = lead ? lead.name : (body.title || prompt.split(/[.\n]/)[0]).slice(0, 80);
  const id = (slugify(title) || "sample") + "-" + rid(6);
  const t = now();
  await env.DB.prepare(`INSERT INTO jobs (id,lead_id,title,prompt,status,stage,created_at,updated_at,claude_id,claude_name,req_model,req_effort,skill_id,skill_name,device_id,by_name,attachments) VALUES (?,?,?,?,'queued','Waiting for a GitHub runner',?,?,?,?,?,?,?,?,?,?,?)`)
    .bind(id, lead ? lead.id : null, title, prompt, t, t, claude ? claude.id : null, claude ? claude.name : null, reqModel, reqEffort, skill.id, skill.name, viaDevice ? deviceId : null, viaDevice ? viaDevice.name : null, attachments.length ? JSON.stringify(attachments) : null).run();
  if (attachments.length) await env.DB.prepare(`UPDATE uploads SET job_id=? WHERE id IN (${attachments.map(() => "?").join(",")})`).bind(id, ...attachments.map(a => a.id)).run();
  if (lead) await env.DB.prepare("UPDATE leads SET last_job = ?, status = CASE WHEN status='NEW' THEN 'SAMPLING' ELSE status END WHERE id = ?").bind(id, lead.id).run();
  try {
    const runId = await dispatch(env, id);
    if (runId) await env.DB.prepare("UPDATE jobs SET run_id=?, run_url=? WHERE id=?").bind(runId, `https://github.com/${env.GITHUB_REPO}/actions/runs/${runId}`, id).run();
  }
  catch (e) {
    await env.DB.prepare("UPDATE jobs SET status='failed', error=?, stage='Could not start', updated_at=? WHERE id=?").bind(String(e.message || e), now(), id).run();
    if (lead) await setLeadAfter(env, lead.id);
    if (viaDevice) await env.DB.prepare("UPDATE access SET used=MAX(0,used-1), status=CASE WHEN status='used' THEN 'approved' ELSE status END WHERE id=?").bind(deviceId).run(); // didn't start: give it back
    return json({ ok: false, error: String(e.message || e), id }, 502);
  }
  return json({ ok: true, id, via: viaDevice ? "device" : "passcode", left: viaDevice ? Math.max(0, viaDevice.quota - viaDevice.used - 1) : undefined });
}
const JOB_COLS = "id,lead_id,title,prompt,status,stage,run_url,run_id,size,error,created_at,updated_at,started_at,finished_at,cancel_req,cancel_sent,gh_at,gh_state,in_tok,out_tok,cache_w,cache_r,cost_usd,turns,model,claude_id,claude_name,req_model,req_effort,skill_name,by_name,attachments";
async function listJobs(url, env, admin = false) {
  const lead = url.searchParams.get("lead");
  const { results } = await (lead
    ? env.DB.prepare(`SELECT ${JOB_COLS} FROM jobs WHERE lead_id=? AND deleted=0 ORDER BY created_at DESC LIMIT 50`).bind(lead)
    : env.DB.prepare(`SELECT ${JOB_COLS} FROM jobs WHERE deleted=0 ORDER BY created_at DESC LIMIT 100`)).all();
  await Promise.all(results.filter(j => isActive(j.status)).map(j => syncJob(env, j).catch(() => j)));
  // without a GitHub token: a run that stopped reporting for 25 minutes is treated as failed
  if (!env.GITHUB_TOKEN) for (const j of results) if (isActive(j.status) && Date.parse(j.updated_at) < Date.now() - 25 * 60e3) {
    j.status = "failed"; j.error = j.error || "The build stopped reporting. Open the GitHub run to see why.";
    await env.DB.prepare("UPDATE jobs SET status='failed', error=? WHERE id=?").bind(j.error, j.id).run();
  }
  return json({ ok: true, admin, jobs: results.map(({ gh_at, cancel_sent, ...j }) => {
    const phase = phaseOf(j);
    if (typeof j.attachments === "string") try { j.attachments = JSON.parse(j.attachments); } catch { j.attachments = null; }
    if (!admin) { j.stage = isActive(j.status) ? phase : j.stage; j.skill_name = undefined; }
    return { ...j, phase };
  }) });
}
async function cancelJob(id, env) {
  const j = await env.DB.prepare("SELECT * FROM jobs WHERE id=?").bind(id).first();
  if (!j) return bad("not found", 404);
  if (!isActive(j.status)) return json({ ok: true, status: j.status });
  const t = now();
  await env.DB.prepare("UPDATE jobs SET status='cancelling', stage='Stopping Claude', cancel_req=1, cancel_at=?, updated_at=? WHERE id=?").bind(Date.now(), t, id).run();
  Object.assign(j, { status: "cancelling", cancel_req: 1, cancel_at: Date.now() });
  if (env.DRY_RUN === "1" && !env.GITHUB_TOKEN) { // local testing without GitHub
    await env.DB.prepare("UPDATE jobs SET status='cancelled', stage='Cancelled', finished_at=? WHERE id=?").bind(t, id).run();
    await setLeadAfter(env, j.lead_id); return json({ ok: true, status: "cancelled" });
  }
  if (!j.run_id) { const run = await findRun(env, j).catch(() => null); if (run) { j.run_id = String(run.id); await env.DB.prepare("UPDATE jobs SET run_id=?, run_url=? WHERE id=?").bind(j.run_id, run.html_url, id).run(); } }
  // A build that hasn't started on GitHub is cancelled there right away. A running one is told to stop on its next
  // check-in (every few seconds) so it reports its final token count first; GitHub cancel is the fallback after 45 s.
  if (!j.started_at || j.status === "queued") await cancelRun(env, j).catch(() => false);
  const after = await syncJob(env, { ...j, gh_at: 0 }, true).catch(() => j);
  return json({ ok: true, status: after.status });
}
async function jobDetail(id, env, admin) {
  const j = await env.DB.prepare("SELECT * FROM jobs WHERE id=?").bind(id).first();
  if (j && !admin) { j.log = undefined; j.stage = phaseOf(j); }
  return j ? json({ ok: true, job: j }) : bad("not found", 404);
}
// called by the GitHub runner
async function jobSpec(id, req, env) {
  if (!keyOk(req, env.BUILD_KEY)) return bad("bad build key", 401);
  const j = await env.DB.prepare("SELECT * FROM jobs WHERE id=?").bind(id).first();
  if (!j) return bad("not found", 404);
  const lead = j.lead_id ? parseLead(await env.DB.prepare("SELECT * FROM leads WHERE id=?").bind(j.lead_id).first()) : null;
  let claude = null;
  if (j.claude_id) {
    const c = await env.DB.prepare("SELECT id, name, kind, token_enc FROM claudes WHERE id=?").bind(j.claude_id).first();
    if (!c) return json({ ok: false, error: `${j.claude_name || "The chosen Claude"} was removed from the dashboard before this build started.` }, 410);
    const token = await openTok(env, c.token_enc);
    if (!token) return json({ ok: false, error: `Could not unlock ${c.name}'s token (did BUILD_KEY or TOKEN_KEY change?). Reconnect it in the Admin panel.` }, 500);
    claude = { id: c.id, name: c.name, kind: c.kind, token };
    await env.DB.prepare("UPDATE claudes SET last_used=? WHERE id=?").bind(now(), c.id).run();
  }
  let skill = { id: "builtin", name: BUILTIN_SKILL.name, builtin: true };
  if (j.skill_id && j.skill_id !== "builtin") {
    const sk = await env.DB.prepare("SELECT id, name FROM skills WHERE id=?").bind(j.skill_id).first();
    const files = sk && await env.SAMPLES.get("skill:" + sk.id);
    if (!sk || !files) return json({ ok: false, error: `The skill "${j.skill_name || j.skill_id}" was removed before this build started.` }, 410);
    skill = { id: sk.id, name: sk.name, files: JSON.parse(files) };
  }
  const { token_enc, ...jobOut } = j;
  return json({ ok: true, job: jobOut, lead, brief: briefFor(lead), allow_tokens: await allowFor(env, j), claude, skill, attachments: j.attachments ? JSON.parse(j.attachments) : [] });
}
async function jobStatus(id, req, env) {
  if (!keyOk(req, env.BUILD_KEY)) return bad("bad build key", 401);
  const b = await req.json().catch(() => ({}));
  const cur = await env.DB.prepare("SELECT status, cancel_req FROM jobs WHERE id=?").bind(id).first();
  if (!cur) return bad("not found", 404);
  await saveUsage(env, id, b);
  if (b.model_unavailable) { // a real build found the model isn't on this Claude's plan
    const jm = await env.DB.prepare("SELECT claude_id, req_model FROM jobs WHERE id=?").bind(id).first();
    if (jm && jm.claude_id && jm.req_model) {
      const c = await env.DB.prepare("SELECT models FROM claudes WHERE id=?").bind(jm.claude_id).first();
      const av = c && c.models ? JSON.parse(c.models) : {};
      av[jm.req_model] = { s: "no", msg: "Not available on this plan", at: now() };
      await env.DB.prepare("UPDATE claudes SET models=?, models_at=COALESCE(models_at,?), model=CASE WHEN model=? THEN NULL ELSE model END WHERE id=?").bind(JSON.stringify(av), now(), jm.req_model, jm.claude_id).run();
    }
  }
  // daily token limit: stop the build the moment today's total reaches it
  if (!cur.cancel_req && !["cancelled", "cancelling", "done", "failed"].includes(cur.status)) {
    const jj = await env.DB.prepare("SELECT * FROM jobs WHERE id=?").bind(id).first();
    const allow = await allowFor(env, jj);
    const mine = (+jj.in_tok + +jj.out_tok + +jj.cache_w + +jj.cache_r) || 0;
    if (allow != null && mine >= allow && b.status !== "done") {
      if (b.log) await env.DB.prepare("UPDATE jobs SET log=? WHERE id=?").bind(String(b.log).slice(-6000), id).run();
      await stopForLimit(env, id);
      return json({ ok: true, cancel: true, limit: true, allow_tokens: 0 });
    }
    cur.allow = allow == null ? null : allow;
  }
  if (cur.cancel_req || cur.status === "cancelled" || cur.status === "cancelling") {
    if (b.log) await env.DB.prepare("UPDATE jobs SET log=? WHERE id=?").bind(String(b.log).slice(-6000), id).run();
    if (b.stage === "Stopped" && cur.status === "cancelling") { // the runner stopped Claude and sent its final token count
      const t = now(), jj = await env.DB.prepare("SELECT lead_id FROM jobs WHERE id=?").bind(id).first();
      await env.DB.prepare("UPDATE jobs SET status='cancelled', stage='Cancelled', finished_at=?, updated_at=? WHERE id=?").bind(t, t, id).run();
      await setLeadAfter(env, jj && jj.lead_id);
    }
    return json({ ok: true, cancel: true });
  }
  const st = ["queued", "running", "done", "failed"].includes(b.status) ? b.status : "running";
  const t = now();
  await env.DB.prepare(`UPDATE jobs SET status=?, stage=COALESCE(?,stage), log=COALESCE(?,log), run_url=COALESCE(?,run_url), error=COALESCE(error,?),
      updated_at=?, started_at=COALESCE(started_at, CASE WHEN ?='running' THEN ? END), finished_at=CASE WHEN ? IN ('done','failed') THEN ? ELSE finished_at END WHERE id=?`)
    .bind(st, b.stage ? String(b.stage).slice(0, 300) : null, b.log ? String(b.log).slice(-6000) : null, b.run_url || null, b.error ? String(b.error).slice(0, 1000) : null,
      t, st, t, st, t, id).run();
  return json({ ok: true, allow_tokens: cur.allow ?? null });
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
    const cj = await env.DB.prepare("SELECT claude_id FROM jobs WHERE id=?").bind(id).first();
    if (cj && cj.claude_id) await env.DB.prepare("UPDATE claudes SET plan=?, plan_at=? WHERE id=?").bind(JSON.stringify(b.plan).slice(0, 4000), now(), cj.claude_id).run();
    else await env.DB.prepare("INSERT INTO kv (k,v,at) VALUES ('plan',?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v, at=excluded.at").bind(JSON.stringify(b.plan).slice(0, 4000), now()).run();
  }
}
async function getKV(env, k) { const r = await env.DB.prepare("SELECT v, at FROM kv WHERE k=?").bind(k).first(); return r ? { ...JSON.parse(r.v), _at: r.at } : null; }
async function usage(env) {
  const tot = "COALESCE(SUM(in_tok+out_tok+cache_w+cache_r),0) AS tokens, COALESCE(SUM(in_tok),0) AS input, COALESCE(SUM(out_tok),0) AS output, COALESCE(SUM(cache_w),0) AS cache_write, COALESCE(SUM(cache_r),0) AS cache_read, COALESCE(SUM(cost_usd),0) AS cost, COUNT(*) AS builds, COALESCE(SUM(status='done'),0) AS samples";
  const today = dayStart(env), month = new Date(Date.now() + tzMs(env)).toISOString().slice(0, 7) + "-01";
  const week = new Date(Date.now() - 6 * 864e5).toISOString().slice(0, 10);
  const q = (where, ...a) => env.DB.prepare(`SELECT ${tot} FROM jobs WHERE ${where}`).bind(...a).first();
  const [t, w, m, all] = await Promise.all([q("created_at >= ?", today), q("created_at >= ?", week), q("created_at >= ?", month), q("1=1")]);
  const since = new Date(Date.now() - 13 * 864e5).toISOString().slice(0, 10);
  const shift = `${Math.round(tzMs(env) / 6e4)} minutes`;
  const { results: days } = await env.DB.prepare(`SELECT substr(datetime(created_at, ?),1,10) AS day, ${tot} FROM jobs WHERE created_at >= ? GROUP BY day ORDER BY day`).bind(shift, since).all();
  const { results: live } = await env.DB.prepare("SELECT id,title,status,in_tok,out_tok,cache_w,cache_r,cost_usd,turns,model,started_at,claude_name,req_model,req_effort FROM jobs WHERE status IN ('queued','running','cancelling') ORDER BY created_at DESC").all();
  const { results: models } = await env.DB.prepare(`SELECT COALESCE(model,'unknown') AS model, ${tot} FROM jobs WHERE created_at >= ? GROUP BY model ORDER BY tokens DESC`).bind(month).all();
  const settings = (await getKV(env, "settings")) || {};
  const plan = await getKV(env, "plan");
  const limits = { ...(await getLimits(env)), used: await todayUse(env), resets_at: nextReset(env), tz_min: Math.round(tzMs(env) / 6e4) };
  const pub = { budget_usd: settings.budget_usd ?? null, budget_tokens: settings.budget_tokens ?? null, plan_name: settings.plan_name ?? null };
  const claudes = (await listClaudes(env)).map(({ hint, ...c }) => c);
  return json({ ok: true, today: t, week: w, month: m, all, days, live, models, settings: pub, limits, plan, claudes, month_start: month });
}
async function saveSettings(req, env) {
  const b = await req.json().catch(() => ({}));
  const num = x => (x === "" || x == null || isNaN(+x) || +x < 0) ? null : Math.floor(+x * 100) / 100;
  const cur = (await getRaw(env, "settings")) || {};
  const v = { ...cur };
  for (const k of ["budget_usd", "budget_tokens", "builds_day", "tokens_day"]) if (k in b) v[k] = num(b[k]);
  if (v.builds_day != null) v.builds_day = Math.floor(v.builds_day);
  if (v.tokens_day != null) v.tokens_day = Math.floor(v.tokens_day);
  if ("plan_name" in b) v.plan_name = b.plan_name ? String(b.plan_name).slice(0, 40) : null;
  await setRaw(env, "settings", v);
  const out = { ok: true, settings: v, changed: [] };
  if (b.build_passcode) {
    const p = String(b.build_passcode);
    if (p.length < 4) return bad("The build passcode needs at least 4 characters");
    await setRaw(env, "build_pass", { hash: await hashPass(p), at: now() }); out.changed.push("build passcode");
  }
  if (b.admin_passcode) {
    if (env.ADMIN_PASSCODE) return bad("The admin passcode is set as a Cloudflare secret (ADMIN_PASSCODE); change it there");
    const p = String(b.admin_passcode);
    if (p.length < 8) return bad("The admin passcode needs at least 8 characters");
    await setRaw(env, "admin_pass", { hash: await hashPass(p), at: now() }); out.changed.push("admin passcode");
  }
  return json(out);
}
async function adminInfo(req, env) {
  const admin = await isAdmin(req, env), s = (await getRaw(env, "settings")) || {};
  const pending = admin ? (await env.DB.prepare("SELECT id, name, requested_at FROM access WHERE status='pending' ORDER BY requested_at DESC LIMIT 20").all()).results : undefined;
  return json({ ok: true, admin, pending, has_build_passcode: !!(await getRaw(env, "build_pass")), admin_via_secret: !!env.ADMIN_PASSCODE,
    limits: { builds_day: s.builds_day ?? null, tokens_day: s.tokens_day ?? null }, used: await todayUse(env), resets_at: nextReset(env),
    settings: admin ? { budget_usd: s.budget_usd ?? null, budget_tokens: s.budget_tokens ?? null, plan_name: s.plan_name ?? null } : undefined });
}
async function adminLogin(req, env) {
  const lock = await lockedMins(env, req, "admin");
  if (lock) return bad(`Too many wrong passcodes. Try again in ${lock} min.`, 429);
  const b = await req.json().catch(() => ({}));
  if (!(await adminRef(env))) return bad("No admin passcode is configured", 500);
  if (!(await adminPassOk(env, String(b.passcode || "")))) {
    const left = await noteFail(env, req, "admin");
    return bad(left > 0 ? `Wrong admin passcode. ${left} tr${left === 1 ? "y" : "ies"} left.` : "Wrong admin passcode. Locked for 15 minutes.", 401);
  }
  await clearFail(env, req, "admin");
  const ttl = b.remember ? 30 * 864e5 : 12 * 3600e3;
  const exp = Date.now() + ttl, tok = exp + "." + await hmac(await adminSessKey(env), "a" + exp);
  return new Response(JSON.stringify({ ok: true }), { headers: { ...JSON_H, "set-cookie": `sba=${encodeURIComponent(tok)}; Path=/api/; Max-Age=${Math.round(ttl / 1e3)}; HttpOnly; Secure; SameSite=Strict` } });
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
  const j = await env.DB.prepare("SELECT status, lead_id FROM jobs WHERE id=?").bind(id).first();
  if (!j) return json({ ok: true });
  if (isActive(j.status)) return bad("Cancel the build before deleting it", 409);
  await env.SAMPLES.delete("s:" + id);
  // keep the row (hidden) so the tokens it used still count in Claude usage and the daily limits
  await env.DB.prepare("UPDATE jobs SET deleted=1, log=NULL, prompt=NULL WHERE id=?").bind(id).run();
  if (j.lead_id) {
    const last = await env.DB.prepare("SELECT id FROM jobs WHERE lead_id=? AND deleted=0 ORDER BY created_at DESC LIMIT 1").bind(j.lead_id).first();
    await env.DB.prepare("UPDATE leads SET last_job=? WHERE id=? AND last_job=?").bind(last ? last.id : null, j.lead_id, id).run();
    const done = await env.DB.prepare("SELECT 1 FROM jobs WHERE lead_id=? AND status='done' AND deleted=0 LIMIT 1").bind(j.lead_id).first();
    if (!done) await env.DB.prepare("UPDATE leads SET status='NEW' WHERE id=? AND status IN ('SAMPLE_READY','SAMPLING')").bind(j.lead_id).run();
  }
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
      if ((mm = p.match(/^\/api\/runner\/([\w-]+)\/upload\/(up_\w+)$/)) && m === "GET") return runnerUpload(req, env, mm[1], mm[2]);
      if ((mm = p.match(/^\/api\/runner\/([\w-]+)\/(spec|status|result)$/))) {
        if (mm[2] === "spec" && m === "GET") return jobSpec(mm[1], req, env);
        if (mm[2] === "status" && m === "POST") return jobStatus(mm[1], req, env);
        if (mm[2] === "result" && m === "PUT") return jobResult(mm[1], req, env);
      }
      if (p === "/api/claudes/connect" && m === "POST") return connectClaude(req, env);
      if (p === "/api/login" && m === "POST") {
        const b = await req.json().catch(() => ({}));
        if (!env.DASH_PASSWORD) return bad("Set the DASH_PASSWORD secret on the Worker first", 500);
        if (!safeEq(b.password, env.DASH_PASSWORD)) return bad("Wrong password", 401);
        return new Response(JSON.stringify({ ok: true }), { headers: { ...JSON_H, "set-cookie": `sb=${encodeURIComponent(await makeSession(env))}; Path=/; Max-Age=2592000; HttpOnly; Secure; SameSite=Lax` } });
      }
      if (p === "/api/logout") {
        const h = new Headers(JSON_H);
        h.append("set-cookie", "sb=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax");
        h.append("set-cookie", "sba=; Path=/api/; Max-Age=0; HttpOnly; Secure; SameSite=Strict");
        return new Response(JSON.stringify({ ok: true }), { headers: h });
      }

      // everything below needs the dashboard login (or the ingest key, for scripts)
      if (!(await isAuthed(req, env)) && !keyOk(req, env.INGEST_KEY)) return bad("login", 401);
      if (p === "/api/import" && m === "POST") return ingest(req, env, true);
      if (p === "/api/usage" && m === "GET") return usage(env);
      if (p === "/api/admin" && m === "GET") return adminInfo(req, env);
      if (p.startsWith("/api/claudes")) return claudesApi(req, env, url, p, m);
      if (p === "/api/skill" && m === "GET") return skillInfo(env);
      if (p === "/api/admin/login" && m === "POST") return adminLogin(req, env);
      if (p === "/api/admin/logout") return new Response(JSON.stringify({ ok: true }), { headers: { ...JSON_H, "set-cookie": "sba=; Path=/api/; Max-Age=0; HttpOnly; Secure; SameSite=Strict" } });
      if ((p === "/api/admin/settings" || p === "/api/usage/settings") && m === "POST") {
        if (!(await isAdmin(req, env))) return json({ ok: false, code: "admin", error: "Admin access needed" }, 403);
        return saveSettings(req, env);
      }
      if (p === "/api/me") return json({ ok: true, repo: env.GITHUB_REPO, ready: { github: !!env.GITHUB_TOKEN, build: !!env.BUILD_KEY, ingest: !!env.INGEST_KEY } });
      if (p === "/api/leads" && m === "GET") return listLeads(url, env);
      if ((mm = p.match(/^\/api\/leads\/(.+)$/)) && m === "POST") return setLead(decodeURIComponent(mm[1]), req, env);
      if (p === "/api/jobs" && m === "GET") return listJobs(url, env, await isAdmin(req, env));
      if (p.startsWith("/api/skills")) return skillsApi(req, env, p, m);
      if (p === "/api/uploads" && m === "POST") return uploadFile(req, env);
      if (p === "/api/access/me" && m === "GET") return accessMe(req, env);
      if (p === "/api/access/request" && m === "POST") return accessRequest(req, env);
      if (p.startsWith("/api/access")) return accessAdmin(req, env, p, m);
      if (p === "/api/admin/runs" && m === "GET") { if (!(await isAdmin(req, env))) return json({ ok: false, code: "admin", error: "Admin access needed" }, 403); return adminRuns(env); }
      if (p === "/api/jobs" && m === "POST") return createJob(req, env);
      if ((mm = p.match(/^\/api\/jobs\/([\w-]+)\/cancel$/)) && m === "POST") return cancelJob(mm[1], env);
      if ((mm = p.match(/^\/api\/jobs\/([\w-]+)\/html$/)) && m === "GET") {
        if (!(await isAuthed(req, env))) return bad("login", 401);
        return sampleHtml(mm[1], url, env);
      }
      if ((mm = p.match(/^\/api\/jobs\/([\w-]+)$/))) {
        if (m === "GET") return jobDetail(mm[1], env, await isAdmin(req, env));
        if (m === "DELETE") return delJob(mm[1], env);
      }
      return bad("not found", 404);
    } catch (e) {
      return bad(String(e && e.message || e), 500);
    }
  },
};
