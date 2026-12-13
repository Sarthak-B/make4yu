#!/usr/bin/env python3
"""Quality check for a generated site.

Usage:  python scripts/qa.py path/to/index.html [--out screenshots_dir]

What it does (needs Python Playwright + Chromium):
  - Loads the page at desktop (1440x900) and phone (390x844) sizes, waits for the intro,
    scrolls through so every reveal fires, and saves screenshots:
      <out>/desktop-hero.png, desktop-full.png, phone-hero.png, phone-full.png
  - Reports: JS errors, horizontal overflow (and which elements cause it), broken images,
    leftover [[PLACEHOLDERS]] / lorem ipsum, elements that never revealed, images without alt,
    number of h1s, number of CTAs, sections count, and whether reduced-motion still shows content.
  - Navigation: a nav link scrolls to its section and becomes a history entry, Back returns to the
    previous spot, and on the phone Back closes the open menu instead of leaving the page.
Exit code 0 when no blocking issues, 1 otherwise. Read the screenshots afterwards and fix what looks off.
"""
import sys, os, re, json, argparse, pathlib

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    path = pathlib.Path(a.html).resolve()
    out = pathlib.Path(a.out or path.parent / "qa").resolve()
    out.mkdir(parents=True, exist_ok=True)
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("Playwright missing: pip install playwright && python -m playwright install chromium"); sys.exit(2)

    src = path.read_text(encoding="utf-8", errors="ignore")
    static = {
        "placeholders_left": sorted(set(re.findall(r"\[\[[^\]]{1,60}\]\]", src)))[:15],
        "lorem": bool(re.search(r"lorem ipsum", src, re.I)),
        "h1_count": len(re.findall(r"<h1[\s>]", src)),
        "sections": len(re.findall(r"<section[\s>]", src)),
    }
    blocking = []
    if static["placeholders_left"]: blocking.append(f"Unfilled placeholders: {static['placeholders_left']}")
    if static["lorem"]: blocking.append("Lorem ipsum found")
    if static["h1_count"] != 1: blocking.append(f"Expected exactly 1 <h1>, found {static['h1_count']}")

    report = {"file": str(path), "static": static, "views": {}}
    url = path.as_uri()
    with sync_playwright() as p:
        b = p.chromium.launch()
        for name, w, h, mobile in [("desktop", 1440, 900, False), ("phone", 390, 844, True)]:
            ctx = b.new_context(viewport={"width": w, "height": h}, is_mobile=mobile, has_touch=mobile)
            pg = ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
            pg.on("console", lambda m: errs.append("console: " + m.text[:160]) if m.type == "error" and "Failed to load resource" not in m.text else None)
            pg.goto(url, wait_until="load"); pg.wait_for_timeout(2600)
            pg.screenshot(path=str(out / f"{name}-hero.png"))
            H = pg.evaluate("document.documentElement.scrollHeight")
            for y in range(0, H, int(h * .55)):
                pg.evaluate(f"scrollTo(0,{y})"); pg.wait_for_timeout(110)
            pg.wait_for_timeout(1400)
            info = pg.evaluate("""(()=>{
              const W=document.documentElement.clientWidth, bad=[];
              document.querySelectorAll('body *').forEach(el=>{const r=el.getBoundingClientRect(); const cs=getComputedStyle(el);
                if(r.width&&r.right>W+2&&cs.position!=='fixed'&&!el.closest('.track,.ribbon,.marquee,[data-allow-overflow]')) bad.push((el.className&&el.className.toString()||el.tagName).slice(0,40)+' → '+Math.round(r.right)+'px')});
              const imgs=[...document.images];
              return {scrollWidth:document.documentElement.scrollWidth, width:W,
                overflow:bad.slice(0,8),
                brokenImages:imgs.filter(i=>i.complete&&i.naturalWidth===0&&!i.closest('.ph')).map(i=>i.getAttribute('src')?.slice(0,60)),
                missingAlt:imgs.filter(i=>!i.hasAttribute('alt')).length,
                notRevealed:[...document.querySelectorAll('[data-reveal]:not(.in),[data-split]:not(.in)')].length,
                ctas:document.querySelectorAll('.btn,[data-wa]').length,
                placeholders:document.querySelectorAll('.ph').length}
            })()""")
            info["errors"] = errs
            report["views"][name] = info
            pg.evaluate("scrollTo(0,0)"); pg.wait_for_timeout(300)
            pg.screenshot(path=str(out / f"{name}-full.png"), full_page=True)
            if info["errors"]: blocking.append(f"{name}: JS errors {info['errors'][:3]}")
            if info["overflow"]: blocking.append(f"{name}: elements wider than the screen {info['overflow'][:4]}")
            if info["brokenImages"]: blocking.append(f"{name}: broken images {info['brokenImages'][:4]}")
            if info["notRevealed"]: blocking.append(f"{name}: {info['notRevealed']} elements never revealed (check data-reveal/data-split)")
            ctx.close()
        # navigation & back gestures (served over http so history works like the live site)
        import http.server, threading, functools
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(path.parent)))
        srv.RequestHandlerClass.log_message = lambda *x: None
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        nurl = f"http://127.0.0.1:{srv.server_port}/{path.name}"
        navr = {}
        ctx = b.new_context(viewport={"width": 1440, "height": 900}); pg = ctx.new_page()
        pg.goto(nurl, wait_until="load"); pg.wait_for_timeout(2400)
        link = pg.evaluate("""(()=>{const a=[...document.querySelectorAll('.nav-links a[href^="#"]')].find(a=>a.getAttribute('href').length>1&&document.getElementById(a.getAttribute('href').slice(1)));return a?a.getAttribute('href'):null})()""")
        if link:
            pg.evaluate(f"document.querySelector('.nav-links a[href=\"{link}\"]').click()"); pg.wait_for_timeout(1600)
            navr["link_hash"] = pg.evaluate("location.hash"); navr["link_scrolled"] = pg.evaluate("scrollY") > 100
            pg.evaluate("history.back()"); pg.wait_for_timeout(1600)
            navr["back_returned"] = pg.evaluate("scrollY") < 60 and pg.url.startswith(nurl.split('#')[0])
            if navr["link_hash"] != link or not navr["link_scrolled"]: blocking.append(f"nav link {link} did not scroll + add a history entry")
            if not navr["back_returned"]: blocking.append("Back did not return to the previous spot after a nav link")
        ctx.close()
        ctx = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True); pg = ctx.new_page()
        pg.goto(nurl, wait_until="load"); pg.wait_for_timeout(2400)
        if pg.evaluate("!!document.querySelector('.menu-btn')"):
            pg.evaluate("document.querySelector('.menu-btn').click()"); pg.wait_for_timeout(700)
            opened = pg.evaluate("document.body.classList.contains('menu-open')")
            pg.evaluate("history.back()"); pg.wait_for_timeout(900)
            navr["menu_back_closes"] = opened and not pg.evaluate("document.body.classList.contains('menu-open')") and pg.url.startswith(nurl)
            if not navr["menu_back_closes"]: blocking.append("phone: Back did not close the mobile menu (or left the page)")
        ctx.close(); srv.shutdown()
        report["navigation"] = navr
        # reduced motion must still show everything
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce"); pg = ctx.new_page()
        pg.goto(url, wait_until="load"); pg.wait_for_timeout(800)
        hidden = pg.evaluate("[...document.querySelectorAll('[data-reveal]')].filter(e=>getComputedStyle(e).opacity<0.5).length")
        report["reduced_motion_hidden"] = hidden
        if hidden: blocking.append(f"reduced motion: {hidden} elements stay invisible")
        ctx.close(); b.close()

    report["blocking"] = blocking
    print(json.dumps(report, indent=1, ensure_ascii=False))
    print("\nScreenshots:", out)
    print("RESULT:", "PASS" if not blocking else "FIX THESE → " + " | ".join(blocking))
    sys.exit(0 if not blocking else 1)

if __name__ == "__main__":
    main()
