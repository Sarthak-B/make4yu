#!/usr/bin/env python3
"""Turn everything given to a sample build into material Claude Code can read.

    python prepare_inputs.py <inputs_dir>

<inputs_dir>/files/   files uploaded in the dashboard (photos, logos, PDFs, docs, audio, video, zips…)
<inputs_dir>/links.json   links found in the prompt / lead (Instagram, website, Google Maps…)

Writes next to them:
  files/<name>.txt            text from PDFs, Word, PowerPoint, Excel, RTF, HTML
  files/<name>_media/         pictures embedded in Word / PowerPoint files
  files/<name>.transcript.txt speech in audio and video
  files/<name>_frames/        stills from videos
  links/<n>/desktop_*.jpg, mobile_*.jpg, page.txt, info.json, images/   one real Chrome visit per link
  INDEX.md                    what is where (Claude reads this first)
Never fails the build: anything that can't be read is noted in INDEX.md.
"""
import json, os, re, shutil, subprocess, sys, zipfile, time
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
FILES, LINKS = ROOT / "files", ROOT / "links"
FILES.mkdir(parents=True, exist_ok=True)
NOTES = []          # (section, markdown line)
T0 = time.time()

IMG = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".tif", ".tiff", ".avif", ".heic", ".heif", ".svg"}
AUD = {".mp3", ".m4a", ".wav", ".ogg", ".oga", ".opus", ".aac", ".flac", ".amr", ".wma"}
VID = {".mp4", ".mov", ".m4v", ".webm", ".mkv", ".avi", ".3gp"}
TXT = {".txt", ".md", ".csv", ".tsv", ".json", ".xml", ".yaml", ".yml", ".html", ".htm", ".rtf", ".ics", ".vcf", ".srt", ".vtt"}


def log(*a):
    print("[inputs]", *a, flush=True)


def pip(*pkgs):
    subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "--disable-pip-version-check", *pkgs], check=False,
                   env={**os.environ, "PIP_ROOT_USER_ACTION": "ignore"})


def apt(*pkgs):
    subprocess.run(["sudo", "apt-get", "install", "-y", "-qq", *pkgs], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def rel(p):
    return str(Path(p).resolve())  # absolute, so Claude can open it from anywhere


def note(section, line):
    NOTES.append((section, line))


def write_txt(src, text):
    text = (text or "").strip()
    if not text:
        return None
    out = src.with_name(src.name + ".txt")
    out.write_text(text[:400_000], encoding="utf-8")
    return out


# ---------- documents ----------
def pdf_text(p):
    if not shutil.which("pdftotext"):
        apt("poppler-utils")
    try:
        r = subprocess.run(["pdftotext", "-layout", str(p), "-"], capture_output=True, text=True, timeout=120)
        return r.stdout
    except Exception as e:
        return ""


def pdf_pages_as_images(p, out_dir, max_pages=12):
    if not shutil.which("pdftoppm"):
        apt("poppler-utils")
    out_dir.mkdir(exist_ok=True)
    subprocess.run(["pdftoppm", "-jpeg", "-r", "80", "-l", str(max_pages), str(p), str(out_dir / "page")], timeout=180, check=False)
    return sorted(out_dir.glob("page*.jpg"))


def office_media(p, out_dir):
    """Pictures embedded in docx/pptx/xlsx (they are zip files)."""
    n = 0
    try:
        with zipfile.ZipFile(p) as z:
            for m in z.namelist():
                if re.search(r"(word|ppt|xl)/media/.+\.(png|jpe?g|gif|webp|bmp|tiff?|emf|wmf)$", m, re.I):
                    out_dir.mkdir(exist_ok=True)
                    (out_dir / Path(m).name).write_bytes(z.read(m))
                    n += 1
    except Exception:
        pass
    return n


def docx_text(p):
    pip("python-docx")
    import docx  # type: ignore
    d = docx.Document(str(p))
    parts = [para.text for para in d.paragraphs]
    for t in d.tables:
        for row in t.rows:
            parts.append(" | ".join(c.text.strip() for c in row.cells))
    return "\n".join(parts)


def pptx_text(p):
    pip("python-pptx")
    from pptx import Presentation  # type: ignore
    out = []
    for i, slide in enumerate(Presentation(str(p)).slides, 1):
        out.append(f"--- Slide {i} ---")
        for sh in slide.shapes:
            if getattr(sh, "has_text_frame", False) and sh.has_text_frame:
                out.append(sh.text_frame.text)
            if getattr(sh, "has_table", False) and sh.has_table:
                for row in sh.table.rows:
                    out.append(" | ".join(c.text for c in row.cells))
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
            out.append("Notes: " + slide.notes_slide.notes_text_frame.text)
    return "\n".join(out)


def xlsx_text(p):
    pip("openpyxl")
    import openpyxl  # type: ignore
    wb = openpyxl.load_workbook(str(p), data_only=True, read_only=True)
    out = []
    for ws in wb.worksheets:
        out.append(f"--- Sheet: {ws.title} ---")
        for i, row in enumerate(ws.iter_rows(values_only=True)):
            if i > 2000:
                out.append("…(more rows)")
                break
            if any(v is not None for v in row):
                out.append(" | ".join("" if v is None else str(v) for v in row))
    return "\n".join(out)


def via_libreoffice(p):
    """Old .doc/.ppt/.xls/.odt/.rtf/.pages → text."""
    if not shutil.which("soffice"):
        apt("libreoffice-core", "libreoffice-writer", "libreoffice-calc", "libreoffice-impress")
    if not shutil.which("soffice"):
        return ""
    tmp = p.parent / ".lo"
    tmp.mkdir(exist_ok=True)
    subprocess.run(["soffice", "--headless", "--convert-to", "txt:Text", "--outdir", str(tmp), str(p)], timeout=180, capture_output=True)
    outs = list(tmp.glob("*.txt"))
    text = outs[0].read_text(errors="ignore") if outs else ""
    shutil.rmtree(tmp, ignore_errors=True)
    return text


def html_text(p):
    raw = p.read_text(errors="ignore")
    raw = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
    return re.sub(r"[ \t]+", " ", re.sub(r"<[^>]+>", " ", raw))


# ---------- audio / video ----------
_whisper = None


def transcribe(p):
    global _whisper
    if time.time() - T0 > 15 * 60:
        return None, "skipped (time budget used up)"
    if _whisper is None:
        pip("faster-whisper")
        from faster_whisper import WhisperModel  # type: ignore
        _whisper = WhisperModel("small", device="cpu", compute_type="int8")
    # decode with ffmpeg ourselves (16 kHz mono) so odd formats and library version clashes don't matter
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(p), "-t", "1800", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True, timeout=600).stdout
    if not raw:
        return None, "no audio track"
    audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
    segs, info = _whisper.transcribe(audio, vad_filter=True, beam_size=1)
    lines = [f"[{int(s.start // 60):02d}:{int(s.start % 60):02d}] {s.text.strip()}" for s in segs]
    return "\n".join(lines), f"language {info.language}, {info.duration:.0f}s"


def duration(p):
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True, timeout=60)
        return float(r.stdout.strip() or 0)
    except Exception:
        return 0


def video_frames(p, out_dir, n=12):
    out_dir.mkdir(exist_ok=True)
    d = duration(p) or 60
    step = max(d / n, 1)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(p), "-vf", f"fps=1/{step:.2f},scale='min(1280,iw)':-2", "-frames:v", str(n), str(out_dir / "frame_%02d.jpg")], timeout=300, check=False)
    return sorted(out_dir.glob("frame_*.jpg"))


# ---------- images ----------
def normalise_image(p):
    """HEIC/AVIF/TIFF/BMP → JPG copy Claude (and browsers) can open."""
    ext = p.suffix.lower()
    if ext not in {".heic", ".heif", ".avif", ".tif", ".tiff", ".bmp"}:
        return None
    try:
        if ext in {".heic", ".heif", ".avif"}:
            pip("pillow-heif")
            import pillow_heif  # type: ignore
            pillow_heif.register_heif_opener()
            try:
                pillow_heif.register_avif_opener()
            except Exception:
                pass
        from PIL import Image
        im = Image.open(p)
        im = im.convert("RGB")
        out = p.with_suffix(".jpg")
        im.save(out, quality=90)
        return out
    except Exception as e:
        return None


def image_size(p):
    try:
        from PIL import Image
        with Image.open(p) as im:
            return f"{im.width}×{im.height}"
    except Exception:
        return ""


def handle_file(p, depth=0):
    ext = p.suffix.lower()
    name = rel(p)
    try:
        if ext in IMG:
            conv = normalise_image(p)
            shown = conv or p
            note("Images", f"- `{rel(shown)}` ({image_size(shown)}){' converted from ' + p.suffix if conv else ''}")
        elif ext == ".pdf":
            t = write_txt(p, pdf_text(p))
            pages = pdf_pages_as_images(p, p.with_name(p.stem + "_pages"))
            note("Documents", f"- `{name}` (PDF: open it with Read)" + (f" · text: `{rel(t)}`" if t else " · no text layer, it's scanned: look at the page images") + (f" · page images: `{rel(pages[0].parent)}/`" if pages else ""))
        elif ext in {".docx", ".pptx", ".xlsx", ".xlsm"}:
            fn = {".docx": docx_text, ".pptx": pptx_text}.get(ext, xlsx_text)
            t = write_txt(p, fn(p))
            n = office_media(p, p.with_name(p.stem + "_media"))
            note("Documents", f"- `{name}` · text: `{rel(t)}`" if t else f"- `{name}` (no text found)")
            if n:
                note("Images", f"- {n} pictures from inside `{name}` in `{rel(p.with_name(p.stem + '_media'))}/`")
        elif ext in {".doc", ".ppt", ".xls", ".odt", ".ods", ".odp", ".pages", ".key", ".numbers"} or (ext == ".rtf"):
            t = write_txt(p, via_libreoffice(p))
            note("Documents", f"- `{name}` · text: `{rel(t)}`" if t else f"- `{name}`: couldn't convert this format")
        elif ext in {".html", ".htm"}:
            t = write_txt(p, html_text(p))
            note("Documents", f"- `{name}` · text: `{rel(t)}`")
        elif ext in TXT:
            note("Documents", f"- `{name}` (plain text, read it directly)")
        elif ext in AUD or ext in VID:
            frames = video_frames(p, p.with_name(p.stem + "_frames")) if ext in VID else []
            try:
                text, info = transcribe(p)
            except Exception as e:
                text, info = None, f"failed ({type(e).__name__})"
            t = write_txt(p.with_name(p.stem + ".transcript"), text) if text else None
            if t:
                t = t.rename(p.with_name(p.name + ".transcript.txt"))
            line = f"- `{name}` · {'transcript: `' + rel(t) + '` (' + info + ')' if t else 'no speech found' if info and 'skipped' not in info else 'transcript ' + (info or 'failed')}"
            if ext in VID:
                if frames:
                    line += f" · {len(frames)} stills: `{rel(frames[0].parent)}/` (look at them)"
            note("Audio and video", line)
        elif ext in {".zip"} and depth == 0:
            dest = p.with_name(p.stem + "_unzipped")
            with zipfile.ZipFile(p) as z:
                for m in z.infolist():
                    if m.is_dir() or "__MACOSX" in m.filename or m.filename.endswith(".DS_Store") or ".." in m.filename:
                        continue
                    out = dest / m.filename
                    out.parent.mkdir(parents=True, exist_ok=True)
                    out.write_bytes(z.read(m))
            note("Documents", f"- `{name}` unzipped into `{rel(dest)}/`")
            for q in sorted(dest.rglob("*")):
                if q.is_file():
                    handle_file(q, depth + 1)
        else:
            note("Other files", f"- `{name}` ({ext or 'no extension'}): open it if it helps")
        log("ok", name)
    except Exception as e:
        note("Could not read", f"- `{name}`: {type(e).__name__}: {str(e)[:160]}")
        log("failed", name, e)


# ---------- links: one real Chrome visit each ----------
SNAP_JS = """() => {
  const meta = n => (document.querySelector(`meta[property="${n}"],meta[name="${n}"]`)||{}).content || "";
  const imgs = new Set();
  const add = u => { if (u && /^https?:/.test(u)) imgs.add(u.split(' ')[0]); };
  add(meta('og:image')); add(meta('twitter:image'));
  document.querySelectorAll('img').forEach(i => { if ((i.naturalWidth||0) >= 240 && (i.naturalHeight||0) >= 160) add(i.currentSrc || i.src); });
  document.querySelectorAll('[style*="background-image"]').forEach(e => { const m = e.style.backgroundImage.match(/url\\(["']?(.*?)["']?\\)/); if (m) add(m[1]); });
  return { title: document.title, description: meta('og:description') || meta('description'), ogTitle: meta('og:title'),
           text: (document.body ? document.body.innerText : '').slice(0, 60000), images: [...imgs].slice(0, 40) };
}"""
KILL_OVERLAYS = """() => {
  for (const sel of ['[role="dialog"]', '[aria-modal="true"]', '.cookie', '#cookie', '[id*="consent"]', '[class*="consent"]']) document.querySelectorAll(sel).forEach(e => e.remove());
  document.querySelectorAll('body *').forEach(e => { const s = getComputedStyle(e); if (s.position === 'fixed' && +s.zIndex > 10 && e.offsetHeight > innerHeight * .5) e.remove(); });
  document.documentElement.style.overflow = 'auto'; document.body.style.overflow = 'auto';
}"""
UA_DESKTOP = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
UA_MOBILE = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1"


def snapshot_links(urls):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=["--disable-blink-features=AutomationControlled"])
        for n, url in enumerate(urls, 1):
            d = LINKS / str(n)
            (d / "images").mkdir(parents=True, exist_ok=True)
            info = {"url": url}
            try:
                for kind, ua, vp, mob in (("desktop", UA_DESKTOP, {"width": 1366, "height": 900}, False), ("mobile", UA_MOBILE, {"width": 390, "height": 844}, True)):
                    ctx = br.new_context(user_agent=ua, viewport=vp, is_mobile=mob, has_touch=mob, locale="en-IN")
                    pg = ctx.new_page()
                    pg.goto(url, wait_until="domcontentloaded", timeout=45000)
                    pg.wait_for_timeout(4000)
                    for label in ("Not now", "Not Now", "Accept all", "Accept", "Allow all cookies", "Decline optional cookies", "Close"):
                        try:
                            pg.get_by_role("button", name=label).first.click(timeout=800)
                        except Exception:
                            pass
                    pg.evaluate(KILL_OVERLAYS)
                    for _ in range(4):  # load lazy images
                        pg.mouse.wheel(0, 1600)
                        pg.wait_for_timeout(700)
                    pg.evaluate("window.scrollTo(0,0)")
                    pg.wait_for_timeout(600)
                    # screen-by-screen shots (tall full-page images get shrunk too much to read)
                    h = pg.evaluate("document.documentElement.scrollHeight") or vp["height"]
                    for k in range(min(6, max(1, -(-h // vp["height"])))):
                        pg.evaluate(f"window.scrollTo(0,{k * (vp['height'] - 80)})")
                        pg.wait_for_timeout(500)
                        pg.screenshot(path=str(d / f"{kind}_{k + 1}.jpg"), type="jpeg", quality=82)
                    if kind == "desktop":
                        data = pg.evaluate(SNAP_JS)
                        info.update(title=data["title"], og_title=data["ogTitle"], description=data["description"], final_url=pg.url)
                        (d / "page.txt").write_text(data["text"], encoding="utf-8")
                        got = 0
                        for i, src in enumerate(data["images"], 1):
                            try:
                                r = ctx.request.get(src, timeout=20000)
                                body = r.body()
                                if not r.ok or len(body) < 12000:
                                    continue
                                ct = r.headers.get("content-type", "")
                                ext = ".png" if "png" in ct else ".webp" if "webp" in ct else ".gif" if "gif" in ct else ".jpg"
                                (d / "images" / f"img_{i:02d}{ext}").write_bytes(body)
                                got += 1
                            except Exception:
                                pass
                        info["images_saved"] = got
                        txt = data["text"].lower()
                        info["login_wall"] = bool(re.search(r"log ?in|sign ?up|create an account", txt[:3000])) and len(txt) < 4000
                    ctx.close()
            except Exception as e:
                info["error"] = f"{type(e).__name__}: {str(e)[:200]}"
            (d / "info.json").write_text(json.dumps(info, indent=2, ensure_ascii=False))
            shots = " ".join(f"`{rel(f)}`" for f in sorted(d.glob("desktop_*.jpg")) + sorted(d.glob("mobile_*.jpg")))
            line = f"- **{url}**" + (f" · title: {info.get('og_title') or info.get('title')}" if info.get("title") or info.get("og_title") else "") + \
                   (f"\n  - description: {info['description'][:400]}" if info.get("description") else "") + \
                   (f"\n  - screenshots: {shots} (look at them)" if shots else "") + \
                   (f"\n  - page text: `{rel(d / 'page.txt')}`" if (d / "page.txt").exists() else "") + \
                   (f"\n  - {info.get('images_saved', 0)} images from the page in `{rel(d / 'images')}/` (their own photos: look at each)" if info.get("images_saved") else "") + \
                   ("\n  - the site showed a login wall, so only part of it was visible: rely on the screenshots, description and the other material" if info.get("login_wall") else "") + \
                   (f"\n  - couldn't open it: {info['error']}" if info.get("error") else "")
            note("Links", line)
            log("link", url, "->", "error" if info.get("error") else f"{info.get('images_saved', 0)} images")
        br.close()


def main():
    files = sorted(p for p in FILES.iterdir() if p.is_file())
    for p in files:
        handle_file(p)
    lf = ROOT / "links.json"
    urls = json.loads(lf.read_text()) if lf.exists() else []
    if urls:
        try:
            snapshot_links(urls)
        except Exception as e:
            note("Could not read", f"- links: {type(e).__name__}: {str(e)[:200]}")
    order = ["Links", "Images", "Documents", "Audio and video", "Other files", "Could not read"]
    md = ["# Material for this build", "",
          "Everything below was given for this website. Go through ALL of it before you design anything.", ""]
    for sec in order:
        lines = [l for s, l in NOTES if s == sec]
        if lines:
            md += [f"## {sec}", *lines, ""]
    (ROOT / "INDEX.md").write_text("\n".join(md), encoding="utf-8")
    log(f"done in {time.time() - T0:.0f}s:", ", ".join(f"{sum(1 for s, _ in NOTES if s == sec)} {sec.lower()}" for sec in order if any(s == sec for s, _ in NOTES)))


if __name__ == "__main__":
    main()
