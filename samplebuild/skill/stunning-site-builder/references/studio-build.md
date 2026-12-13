# Studio build: the Tailwag-level standard

This is how the builds the user rated best were made: Tailwag (vet clinic), Hush (pain-free dental), Dentora (multispeciality dental), Teeth And Smile and Nirvaana Nook (interior design, redesign). Every new site follows this file. `scripts/site_engine.py` is the shared engine, and `examples/` holds two complete generators to copy from.

## 1. Architecture: one Python generator per site, one HTML out

```
site_x.py  ── from site_engine import *
  TOKENS  (light + dark custom properties, fonts)
  CSS     (everything that makes this brand look like itself)
  data    (SERVICES, SHEETS, FAQ, PORT, QUOTES …)
  build() → page(cfg)
embed(build(), "img/") → one self-contained .html (images inlined as base64 WebP)
```

- Never hand-edit the built HTML. Change the generator, rebuild, re-test.
- `embed()` inlines every `img/<name>.webp` occurrence. An image used twice is stored twice, so reuse images sparingly and keep each WebP at quality 60–80.
- Keep the generator around: every later edit (add a doctor, swap a photo, rename) is a few `str.replace` calls with `assert s.count(old)==1`, then rebuild.

### What `page(cfg)` gives you for free
- **Three views** (`home`, `services`, `visit`) with hash routing. Any element `id` inside a view routes to that view (`#work` opens the services view and scrolls to it). Each view has its own `<title>` from `cfg["titles"]`.
- A full-screen **wipe** transition between views (colour from `--wipe`).
- **Intro lifecycle:** `body.pre` → at `intro_ms` the intro gets `.gone` → `body.ready` after `ready_delay` → intro removed after `remove_after`. Style `.intro` and `.intro.gone` however the brand needs (slide up, fade, fly into the logo).
- Motion attributes: `data-split` (word rise; `<em>` and `.hl` stay whole), `data-reveal`, `data-reveal="clip"` (clip-path only on these), `data-count`, `data-tilt`, `data-parallax`.
- Mobile menu and `dialog.sheet` with Back-to-close; `data-sheet="key"` on any button opens a detail sheet from `cfg["sheets"]` (title, text, list, price, CTA, image).
- `.tab` / `.tcard` filtering with swipe and ←/→.
- WhatsApp: every `a[data-wa]` becomes a pre-written WhatsApp link (`data-wa-for="an appointment with Dr. X"` adds context). `book_form()` builds the booking message; any input with `data-extra="Label"` is added to the message.
- Light/dark tokens with a sun/moon switch, saved in `localStorage` under `cfg["key"]`, applied before first paint. `default_theme` picks the opening theme.
- SEO head (title, description, canonical, OG, Twitter, JSON-LD from `cfg["schema"]`), noscript fallback, FAB.
- `window.__extra(o)` hook (`cfg["extra_js"]`) for site-specific JS: slideshows, pinned galleries, cursor, FLIP intros.

## 2. The bar the user approved

### Pages and structure
- **2–3 pages, not one long scroll**: Home (story + signature sections), Services/Work (full catalogue with filter tabs and detail sheets, honest "from ₹" prices), Visit/Contact (booking form, info card, map, FAQ).
- 9–12 rich sections on Home; no two neighbours with the same layout.

### Real photography only
- The user rejects drawn, illustrated or obviously generated visuals ("the images and elements you used are shit"). Use **real photos**: the user's own first, otherwise Unsplash.
- Getting Unsplash photos: `images.unsplash.com/photo-<id>?w=2000&q=80&fm=jpg` downloads with curl. Find IDs with WebSearch (`site:unsplash.com <subject>`) then WebFetch the photo page; the shell can't reach unsplash.com search directly.
- Process with PIL: art-directed crop per slot (hero 16:9 at 1920×1080 for full-bleed, portrait 4:5 or 900×1150 for arches, 700×875 for cards), save WebP. Name files with keywords (`happy-puppy-vet-dehradun.webp`).
- **Open every photo and check it** before shipping: no readable signs, song lyrics, foreign-language text, watermarks, logos, or off-niche details. Swap any that fail (this caught a lyric sign on Teeth And Smile and a Spanish sign on Tailwag).
- People pictured as staff are placeholders unless the client sends photos. When the client sends a person's photo (e.g. a doctor), crop a 240×240 avatar around the face and a portrait for the profile.

### Branded intro: animate the NAME, not a gimmick
- Each brand gets its own **SVG mark** (tooth with a smile-arrow, paw + heart, sleepy tooth, monogram) that draws or pops in, then the **wordmark letters** animate in (rise from masks, jelly bounce, blur-in), then the tagline pill, then optionally a founder credit ("by Dr. Manoj" with a round photo avatar).
- Exit smoothly: a slide-up curtain (with a wave edge), a soft fade, or a FLIP where the big wordmark shrinks and flies exactly into the nav logo (measure the first and last letter spans and the logo `<b>`; the logo needs `align-items:flex-start` so its width is the text width). Hide the nav logo until the flight lands, then swap.
- The user disliked an arch "door opening" mask intro. Don't use door/curtain gimmicks; let the name be the show.
- Total intro ≈ 2.7–4.1 s. Lengthen `intro_ms` when a credit line is added so it can be read.

### Distinct identity per site (no template look)
Each of the approved builds has its own world. Copy the *approach*, never the skin:

| Site | Type pair | Theme opening | Signature look |
|---|---|---|---|
| Tailwag (vet) | Fredoka + Nunito | light, warm cream + marigold, ink-navy | thick 3px ink borders, offset hard shadows, sticker tags, paw-step intro, wave curtain |
| Hush (pain-free dental) | Fraunces (soft, wonky) + Figtree | light, blush + sage | arch-shaped photos, comfort-menu chips, breathing circle, "breathe in… and out" intro |
| Dentora (multispeciality) | Space Grotesk + Plus Jakarta Sans | light, own clinical palette | specialist grid, counters, crisp cards |
| Nirvaana Nook (interiors) | Cormorant Garamond 500 + Jost 300 | **dark** #11100D + champagne #C9A77B | name-flight intro, cinematic Ken Burns hero, scroll-lit statement, image-reveal service rows, pinned horizontal gallery, sticky swapping process image, custom cursor |

Theme: always ship both designed themes with the switch. Open in **dark** for luxury, editorial, tech and nightlife worlds; open in **light** when the world is bright and friendly (pets, kids, calm clinics, bakeries), as Tailwag and Hush do. Set `default_theme` accordingly.

### Interaction and motion vocabulary (pick what fits the world)
- Hero: full-bleed crossfade slideshow with slow zoom + scroll parallax and a slide index bar; or a big photo in a brand shape (arch, blob) beside the headline.
- Statement paragraph whose words light up as you scroll (`.wd.lit`, emphasised words in the accent colour).
- Service rows where hover opens the row's photo from the centre (`clip-path: inset(50% 0 50% 0)` → `inset(0)`), text turns light, arrow rotates; on touch the photo shows as a thumbnail.
- Style/option explorer: underline tabs, photo wipes in sideways, palette swatches rise, overlay card.
- Pinned horizontal gallery (sticky section, height = viewport + track overflow, progress bar); falls back to swipe-scroll with snap ≤ 980px.
- Process steps with a sticky photo that swaps per step (IntersectionObserver with `rootMargin:"-45% 0px -45% 0px"`).
- Rotating single quote with line dots; marquee closer over a photo.
- Custom cursor (dot + ring that grows into a "View"/"Explore" label over `[data-cursor]`), hover-capable devices only.
- Interactive niche moments: comfort menu that adds picks to the booking message, health-plan cards, guided breathing circle, filters with swipe.

### People and credentials
- A founder/doctor gets: name in the hero sub, a "Meet the doctor/designer" profile (photo in the brand's frame, role badge, short first-person or third-person note, "Book with Dr. X" WhatsApp button), a name tag with avatar on the team photo, an FAQ "Who is the … at Brand?", the footer line, and `founder`/`employee` Person in the schema with `jobTitle` and `image`.
- Never invent degrees, years of experience, registration numbers or review counts; use a neutral title ("Lead veterinarian") and flag it.

## 3. Bugs already solved (don't reintroduce)
- Text clipped at the left on reveal: the rounded clip-path must apply only to `[data-reveal="clip"]`, never to every `.in`.
- Class name clash: don't name an inner wrapper `.in` (the reveal class); use `.inner`.
- Counter numbers inheriting tiny label styles: put labels in their own `small`/`.lbl` element.
- Desktop sideways scroll from decorative overflow: `main{overflow-x:clip}`.
- Dark-mode invisible logo parts (paw toes): use accent tokens, not ink, for marks that sit on both themes.
- Pinned section heading hidden under the fixed nav: add top padding equal to nav height.
- Credit pill colours in the intro must use theme tokens (`var(--surface)`, `var(--ink)`), or they vanish in one theme.
- Selectors like `.statement p` also hit the eyebrow `<p>`: give the main paragraph its own class.

## 4. Testing (every build and every edit)
- Playwright at 390, 768, 1024, 1440 and 1920 (plus 360 and 1280 for new builds), both themes (set the theme key in `localStorage` with `add_init_script`), every view (`location.hash`).
- Check `scrollWidth - innerWidth == 0` and no `pageerror` per width and view.
- Capture intro frames at several timestamps (e.g. 600 → 5000 ms) and look at them; capture hover states with `page.mouse.move` and each pinned/sticky section after scrolling.
- Full-page screenshots of a 2 MB page across all widths can take minutes: prefer targeted `scrollIntoView` + viewport screenshots and contact sheets.
- Open the contact sheets and judge them; fix and recapture until right.

## 5. Delivery and deploy
- New build: deliver the single self-contained HTML; don't deploy unless asked.
- When the user says it's live or asks to push: the site lives in a repo `Sarthak-B/<name>` served by **Cloudflare Workers static assets**. The page must be at `public/index.html` with this `wrangler.jsonc` at the repo root, or the domain shows "Hello world":
  ```jsonc
  { "name": "<repo>", "compatibility_date": "2026-12-01",
    "assets": { "directory": "./public", "not_found_handling": "single-page-application" } }
  ```
- Edits to a live site: rebuild, check every viewport, copy to `public/index.html`, commit as `Sarthak-B <Sarthak-B@users.noreply.github.com>`, push to `main` (auto-deploys in ~1–2 min), then `curl` the live URL (add `?v=$RANDOM` to dodge cache) and confirm the change is there before reporting.
