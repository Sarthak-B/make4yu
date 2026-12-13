---
name: "stunning-site-builder"
description: "Build a complete, premium, animated, fully SEO-optimised multi-page (Home, Services, Visit) website from a one- or two-word brief like \"bakery\", \"saree brand\", \"headphones\", \"dental clinic\" or \"gym website\" — editorial typography, art-directed imagery, cinematic hero, scroll reveals, tilt cards, marquee ribbons, intro curtain, WhatsApp-first conversion, local SEO, schema markup and Core Web Vitals tuning, fully responsive, delivered as a ready HTML file. Use this skill whenever the user asks to make, build, design or generate a website, landing page, sales page, sample site, concept site, demo site or portfolio for any business or niche, even if they give only the niche name, say \"like the samples\", \"stunning\", \"premium\", \"for a client\", or ask for a NOWORA sample. Also use it to redesign or upgrade an existing plain site into this quality bar."
---

# Stunning Site Builder

Turn a tiny brief ("clothing", "headphones", "dental clinic") into a website that looks like it came from a top studio.

**The quality bar is the user's approved builds: Tailwag (vet clinic), Hush (pain-free dental), Dentora (multispeciality dental), Teeth And Smile and Nirvaana Nook (interior design).** Every new site is built the way they were: a Python generator on `scripts/site_engine.py`, 2–3 pages, real photography, an animated brand-name intro, and a world of its own. Read `references/studio-build.md` before anything else, and copy structure from `examples/`. The older eight reference builds (Ambara, AAVYA, AURIX, Glasshouse, Aldermoor, Suvarna, Northlight, Ikigai) still inform design DNA, but the studio build is the standard.

The user wants to type one or two words and get something stunning. So don't interview them. Make confident creative decisions, state them in one short line, and build. Ask only if the brief is genuinely unbuildable (e.g. no niche at all).

## What's in this skill
- `references/studio-build.md`: **the standard.** Architecture, the approved bar (pages, real photos, name intro, per-site identity, motion vocabulary, people/profiles), solved bugs, testing, delivery and Cloudflare deploy. **Read first.**
- `scripts/site_engine.py`: the engine behind the approved builds. `page(cfg)` renders three hash-routed views with wipe transitions, intro lifecycle, motion attributes, detail sheets, filter tabs, WhatsApp booking form, light/dark switch, SEO head and schema; `embed()` makes one self-contained file. Each site is a generator that imports it.
- `examples/tailwag_vet_clinic.py` (playful, light-first, thick borders, logo intro with wave curtain) and `examples/nirvaana_nook_interiors.py` (editorial, dark-first, name-flight intro, pinned gallery, image-reveal rows, custom cursor). Run as `python <example> <img dir> <out.html>`. Copy their structure; never their skin.
- `assets/starter.html`: the older single-page base, only for when the user explicitly asks for a one-page site. Brand tokens, base CSS, nav, intro curtain, grain, progress bar, mobile menu, footer, floating WhatsApp button, a declarative **motion engine** (reveals, split headlines, parallax, tilt, custom cursor, counters, tabs, dialogs, WhatsApp links) and a **navigation engine** (section links as history entries, Back/Forward and swipe gestures, active-link tracking, deep links, Back closes the menu and dialogs). You set tokens and write sections; don't rewrite the engines.
- `references/design-dna.md`: why the references look expensive; hero archetypes; ten art-direction recipes (palette + type pairs).
- `references/niche-playbooks.md`: niche → world, hero archetype, recipe, section order, signature moment, CTA, image list. **Read the matching entry.**
- `references/sections.md`: copy-ready HTML/CSS for every section type (4 heroes, ribbon, story, signature cards + dialog, filterable collection, dark band, stats, process, gallery, testimonials, offer ticket, FAQ, WhatsApp form, final CTA).
- `references/copy.md`: headline formulas and voice. Read before writing any text.
- `references/imagery.md`: how to get images (user's, generated, or art-directed placeholders), prompt formula, budgets, file handling.
- `scripts/qa.py`: screenshots + automated checks (overflow, JS errors, broken images, unrevealed elements, placeholders, reduced motion, navigation and Back behaviour).
- `scripts/embed_images.py`: inline images into one self-contained HTML file.

## Workflow

### 1. Decide the direction (2 minutes, no questions)
Read `references/design-dna.md` and the closest entry in `references/niche-playbooks.md`. Then write the short plan from the playbook template: brand name, world, hero archetype, recipe, signature moment, sections, CTA, image list.

Defaults when the brief is silent:
- **Brand**: invent a short ownable name that fits the world. Never use a real business's name.
- **Market**: India: ₹ prices, Indian cities and neighbourhoods, WhatsApp as the contact channel. Follow the user if they say otherwise.
- **WhatsApp number**: use the number the user gives. If none is given and this is a sample or concept (e.g. a NOWORA showcase), wire it to NOWORA's WhatsApp `916397988191` with a pre-written message naming the sample, e.g. "Hi NOWORA! I saw the Rhea's Bakes sample website and I'd like something like it." Otherwise leave the `SITE.whatsapp` placeholder and flag it in the handoff.
- **Scope**: 2–3 pages built on the engine (Home with 9–12 rich sections, Services/Work with filters and detail sheets, Visit/Contact with booking form, map and FAQ), optimised for **every viewport**: phones, tablets, laptops and large desktops. This is a standing rule with no desktop-only exception, and it applies equally to dashboards, tools, internal apps and embeds built with this skill. See *3c. Every viewport*.
- **Theme: both themes designed, with a dark/light switch on every build.** Open in dark for luxury, editorial, tech and nightlife worlds (like Nirvaana Nook); open in light for bright, friendly worlds such as pets, kids, calm clinics and food (like Tailwag and Hush), via `default_theme`. See *3d*. Build single-theme only if the user explicitly asks.

#### Typography: on-brand first, never the same pair twice
Fonts are the biggest tell that every site came from one template, so choose them deliberately on every build.

1. **Match the brand if it already exists.** If the business (or the user's company) has a website, open it and read the real computed styles: `getComputedStyle` on h1, h2, body text and the main button. Use the same display and body fonts, ink and background colours, accent colour or gradient, button radius and badge style.
   - **FlexiFunnels and anything built for it** (internal dashboards, HR and sales tools, campaign pages):
     - Fonts: **Bricolage Grotesque 800** for headlines (tracking about -0.035em) + **Hanken Grotesk** 400–700 for body.
     - Accent: the green gradient `linear-gradient(105deg,#2ACD4F,#1A9E38)` for accent words and primary buttons.
     - Dark theme (default): near-black green background `#07110B`, surfaces `#0E1A13` and `#12211A`, ink `#EAF4EE`, badge tint `rgba(42,205,79,.10)` with `#5BE57B` text.
     - Light theme: white and mint surfaces, ink `#0B1A12`, mint pill badges (`#F2FBF4` background, `#DBEFE1` border, `#0E7A25` text).
     - Components: pill badges with a green dot, buttons with 12–14px radius, soft shadows.
     - No serif italics.
2. **Otherwise pick from this library by personality.** Use one display face plus one body face, all from Google Fonts, with at most 4 weights in total:

| Personality | Display | Body |
|---|---|---|
| Luxury, heritage, bridal | Cormorant Garamond, Bodoni Moda, Playfair Display | Jost, Manrope, Karla |
| Warm food, café, bakery | Fraunces, Young Serif, Gloock | Figtree, Outfit, Work Sans |
| Tech, SaaS, agency | Space Grotesk, Sora, Syne, Unbounded | Inter Tight, Geist, Plus Jakarta Sans |
| Bold fitness, streetwear, sport | Anton, Archivo Black, Big Shoulders Display, Oswald | Archivo, Barlow, Rubik |
| Calm clinic, wellness, finance | Newsreader, Lora, DM Serif Display | Nunito Sans, Mulish, Albert Sans |
| Playful kids, sweets, pets | Fredoka, Baloo 2, Shrikhand (accents only) | Nunito, Quicksand |
| Indian heritage, festive | Rozha One, Marcellus, Yeseva One | Mukta, Hind, Karla |
| Architecture, real estate, interiors | Italiana, Tenor Sans, Marcellus | Manrope, Instrument Sans |
| Data, labels, numbers (accent) | JetBrains Mono, IBM Plex Mono | — |

3. **Never repeat the previous build's pair.** Don't fall back on Bricolage Grotesque + DM Sans + Instrument Serif italic, or Inter for everything, unless the brand itself uses them.
4. **Vary the accent technique too, not just the font.** Options: italic serif word, gradient text, highlighter underline, outlined or stroked type, a colour block behind a word, small caps, or a mono label. The italic-serif accent word is just one option.

#### Uniqueness: every site must look like its own studio project
Before building, list what the last builds used (this conversation, the user's repos and recent samples) across these six things:
1. Fonts
2. Palette: the dark theme's tint (green-black, ink-blue, warm charcoal, aubergine, deep teal…) plus the accent colour
3. Hero archetype
4. Navigation pattern: top bar, split nav, side rail, floating pill, or bottom dock on mobile
5. Card shape: soft 24px, sharp 0px, arch, ticket, polaroid, or bento grid
6. Motion signature: which animated brand-name intro (letters rise, jelly bounce, blur-in, name flies into the nav logo) and which exit (wave slide-up, fade, FLIP). Always animate the brand name and its own SVG mark; never a door/arch gimmick

**Change at least four of the six.** Never reuse the same background tint and accent twice in a row, in either theme. Use the design-dna recipes as starting points, never as fixed templates, and don't keep the starter's default font tokens.

Tell the user the plan in one or two lines ("Building *Rhea's Bakes*: a warm, playful home-bakery site in cream and tomato red, Gloock + Plus Jakarta Sans, cake cards that open into flavour sheets.") and continue straight away.

### 2. Get the images: real photography
Use the user's own photos first. Otherwise use **real photos from Unsplash** (download via `images.unsplash.com`; find IDs with WebSearch + WebFetch, as `references/studio-build.md` explains). Don't use drawn illustrations, icons-as-heroes or obviously AI-generated scenes: the user rejected those. Aim for 15–35 photos so every card, service and portfolio item has its own real image. Crop each to its slot with PIL, save as WebP, and **look at every photo** to reject signs, lyrics, foreign text, watermarks or off-niche details. `references/imagery.md` covers file handling and budgets.

### 3. Build
Build with the engine as described in `references/studio-build.md`: write `site_<brand>.py` that imports `scripts/site_engine.py`, defines tokens, CSS, intro, nav, the three views, sheets, FAQ and schema, then `embed()`s the images into one HTML. Use the examples as structural templates. The numbered steps below still apply (tokens, fonts, sections, copy, navigation), with views in place of a single page. Only for an explicitly requested one-pager:
1. Copy `assets/starter.html` to the output folder as `index.html` (images in `images/`).
2. Set the theme tokens (a dark set and a light set, see 3d) and the Google Fonts link from the typography and uniqueness decisions in step 1 (brand fonts when they exist; never the starter's default pair). Set favicon letter and colour, `SITE` config, intro curtain text, nav links, footer closer. Title, meta tags and structured data come from the SEO pass (step 3b) — do it on every build, samples included.
3. Write each section from `references/sections.md`, adapting the layout to the niche. Rules that keep it premium:
   - One h1. Most h2s use the two-beat formula with the emotional word in `<em>`.
   - Add `data-split` to h1/h2, `data-reveal` to blocks (use `"clip"` on images), `data-tilt` + `data-cursor` on signature cards, `data-count` on stats, `data-parallax` on one or two large images.
   - No two adjacent sections with the same layout. Include at least one dark section, one ribbon, one interactive element (tabs or dialog), and one numbers moment.
   - The primary CTA appears in nav, hero, mid-page and end, with identical wording.
   - Navigation works like any modern site (see *Navigation & gestures* below): every nav item and in-page CTA is a real `<a href="#section-id">` pointing at a `<section id>`, never a JS-only scroll; tab groups put `data-panels` on the panel wrapper; overlays are the starter's mobile menu and `dialog.sheet`, so they inherit Back-to-close.
   - Write real copy from `references/copy.md`: specific, sensory, priced, local. No lorem, no filler adjectives.
4. Keep page-specific CSS in the marked area of the `<style>` block. Reuse tokens; don't hard-code colours that exist as tokens.

### 3a. Navigation & gestures (built into the starter — keep it working)
People expect a site to answer the same gestures as every other site they use. The starter's navigation engine does this with no extra code, as long as the markup follows the rules above:
- **Sections are history entries.** Clicking a nav link or an in-page CTA smooth-scrolls to the section (offset under the fixed nav) and adds a history entry with `#section-id`. Back/Forward — browser buttons, mouse side buttons, trackpad two-finger swipes, the Android back gesture and the iOS edge swipe — return the reader to exactly where they were.
- **The URL follows the reader.** As they scroll, the nav link for the section in view lights up (`aria-current`) and the address bar updates to `#section-id` without adding history entries; it clears back to the bare URL at the top. Shared `#section` links open at that section after the intro.
- **Back closes overlays first.** Opening the mobile menu or a `dialog.sheet` adds an entry, so Back (or Esc, the X, a backdrop tap) closes it and leaves the reader where they were instead of leaving the site. Tapping a link inside the mobile menu closes it and goes to the section in one step.
- **Touch gestures.** Swipe down on a dialog to close it; swipe left/right on a `[data-panels]` area to change tab or filter; ←/→ keys move between tabs. Swipes starting at the screen edges are left to the browser's own back gesture.
- **Multi-view pages** (dashboards, tools, one-page apps that swap views instead of scrolling): give each view a `#slug`, push a history entry when switching views, handle `popstate` to switch back, add swipe left/right between views on touch with a drag preview, ←/→ keys on desktop, and slide the new view in from the direction of travel. If the page may run inside an `about:srcdoc` iframe, fall back to `history.pushState(state, "")` without a URL when the URL can't change.
- Never name a variable `history`, `location` or `navigation` in page scripts — it hides the browser's own object and silently breaks Back.

### 3c. Every viewport (non-negotiable, every build)
Every site, dashboard or app built with this skill must look designed, not just squeezed, at **360, 390, 768, 1024, 1280, 1440 and 1920 px**. Never ship desktop-only, even for samples, showcases, internal tools or embeds.
- **Phones (≤600px):**
  - Single column, with the headline still large but clamped.
  - Hero visual and headline on the first screen.
  - Tap targets ≥ 44px; inputs 16px+ so iOS doesn't zoom.
  - Compact sticky top bar; multi-view apps get a fixed bottom tab bar (use `env(safe-area-inset-bottom)`).
  - Tables become stacked cards, and dialogs become full-screen sheets.
- **Tablets (601–1024px):** two columns where it helps. Sidebars collapse into a top bar or icon rail below about 900px. Never leave a desktop grid squeezed to half size.
- **Laptops (1025–1440px):** the reference layout.
- **Large desktops (1441px+):** cap content width at about 1400–1480px and centre it. No text lines stretching across a 1900px screen.
- **Everywhere:**
  - No sideways scroll (`scrollWidth === clientWidth`).
  - Hover-only effects off on `(hover:none)`; custom cursor off on touch.
  - Use `100dvh` for full-height mobile panels.
  - Scale fixed-pixel widgets (pickers, charts, canvases) per breakpoint, then re-check the pointer and drag maths.

### 3d. Dark signature + theme switch (every build)
The user's signature is dark websites, so every build is designed dark-first and also ships a polished light theme behind a switch.
- **Tokens.** Put every colour in CSS custom properties, with one full set per theme (`:root,[data-theme="<default>"]` and the other under its own selector):
  - Surfaces: bg, bg-2, surface, surface-2
  - Text: ink, ink-2, ink-3
  - Lines: line, line-2
  - Accent tint, line and text
  - Status colours: ok, bad, warn, pending
  - Shadows, top-bar glass, backdrop, toast
  - `color-scheme`, so native inputs match each theme
  No component may hard-code a colour that differs between themes.
- **Dark is designed, not inverted.** Use a tinted near-black (never pure #000), raised surfaces a step lighter, hairline borders at about 8–15% ink, ink about 92% for body text, an accent glow used sparingly, and status colours brightened for dark backgrounds. Check every contrast at ≥ 4.5:1 in both themes.
- **Switch.** A two-state sun/moon pill with `role="group"`, `aria-pressed` buttons and a sliding accent knob. Put it in the top bar (visible on every screen size; on phones next to the logo) and in the mobile menu.
- **Behaviour.**
  - The default theme follows the world (see Defaults). The choice is saved in `localStorage` and applied by a tiny inline script in `<head>` *before* first paint, so there's no flash.
  - Update `<meta name="theme-color">` when the theme changes.
  - Animate the change with a short colour transition (about 0.45s) using a temporary class on `<html>`.
- **Assets.** Logos and wordmarks need a light-ink and a dark-ink version that swap with the theme. Don't put text-coloured pixels inside images that only work on one background.

### 3b. SEO pass (every site)
Goal: the site is technically perfect for Google and ready to rank for "<what they sell> in <city>". Do all of it; it costs no extra credits because it lives in the same file.

**1. Keyword plan (decide before writing copy)**
- Primary keyword: `<service/product> in <city/area>` (e.g. "cake shop in Roorkee", "dental clinic in Dehradun"). Secondary: 3–5 close variants people actually search ("best bakery near Civil Lines", "custom birthday cakes Roorkee", "<niche> price").
- Put the primary keyword in: the `<title>`, the h1 (naturally, with the city), the first 100 words, at least two h2s, one image alt, the meta description and the FAQ. Never stuff — it must still read like the copy in `references/copy.md`.

**2. `<head>` — all of these, every time**
- `<html lang="en-IN">` (or the right language/region).
- `<title>`: ≤ 60 characters, `Primary keyword | Brand` (e.g. "Custom Cakes in Roorkee | Rhea's Bakes").
- `<meta name="description">`: 140–160 characters, keyword + benefit + call to action.
- `<link rel="canonical" href="https://<live-domain>/">` (use the live URL when known; otherwise leave a clear `https://YOURDOMAIN/` placeholder and flag it).
- `<meta name="robots" content="index,follow,max-image-preview:large">`, viewport, `theme-color` (brand colour).
- Open Graph: `og:type` website, `og:site_name`, `og:title`, `og:description`, `og:url`, `og:image` (1200×630, absolute URL when live), `og:locale` en_IN. Twitter: `twitter:card` summary_large_image + title/description/image.
- Favicon (SVG letter mark) + `apple-touch-icon`.
- Performance hints: `preconnect` to fonts.googleapis.com and fonts.gstatic.com (crossorigin); Google Fonts URL with `&display=swap` and only the weights actually used (max ~4); `<link rel="preload" as="image" fetchpriority="high">` for the hero image.

**3. Structured data (JSON-LD in one `<script type="application/ld+json">` array)**
- The most specific LocalBusiness subtype for the niche: Bakery, Restaurant, CafeOrCoffeeShop, Dentist, MedicalClinic, HairSalon, BeautySalon, DaySpa, ClothingStore, JewelryStore, Store, RealEstateAgent, HomeAndConstructionBusiness, ExerciseGym, ProfessionalService, FinancialService, etc. Include `name`, `url`, `logo`, `image`, `description`, `telephone`, `email`, `address` (PostalAddress with streetAddress, addressLocality, addressRegion, postalCode, addressCountry IN), `geo`, `hasMap`, `openingHoursSpecification`, `priceRange`, `areaServed`, `sameAs` (Instagram/Facebook/Google Maps URLs).
- `WebSite` (name, url) and `Organization`/brand with logo.
- `FAQPage` whose questions and answers match the visible FAQ word for word.
- `Product` / `Offer` (or `Menu` / `Service` + `Offer`) for the signature items that show a ₹ price, with `priceCurrency` INR.
- `AggregateRating` / `Review` ONLY when the client gave real reviews and ratings. Never invent them — fake review markup gets sites penalised. Samples: leave ratings out of the schema.
- Real client data only (address, phone, hours). For samples/concepts, use the invented brand's details and flag them as placeholders.

**4. On-page content and HTML**
- Semantic structure: `<header>`, `<nav>`, `<main>`, one `<section>` per section with an `id` and an h2, `<footer>` with `<address>`. Exactly one h1; h2 → h3 order never skips.
- At least ~700 words of real, visible, crawlable text across the page (story, items, process, FAQ). All text lives in the HTML, not injected by JS, and stays in the DOM when animated (`data-split` must keep the original words readable to crawlers; never put key text only in images or canvas).
- FAQ: 5–8 questions people really type into Google for this niche and city (price, timings, delivery area, booking, "is X good for …"). Answers 40–60 words, keyword-natural.
- NAP (name, address, phone) written identically in the footer, contact section and schema.
- Descriptive anchor text for in-page links ("See our cake menu", not "Click here"); external links (Maps, Instagram) with `rel="noopener"`.
- Embed a Google Map of the real location when an address is known.

**5. Images**
- Descriptive, keyword-aware filenames (`custom-birthday-cake-roorkee.webp`, not `img1.png`) and alt text that describes the image naturally (keyword in 1–3 alts, not all).
- WebP (or AVIF), each ≤ ~150 KB, hero ≤ ~250 KB; `width` and `height` set on every `<img>` to stop layout shift.
- Hero image: `fetchpriority="high"`, no lazy-loading. Everything below the fold: `loading="lazy" decoding="async"`. Use `<img>` (not CSS backgrounds) for content images so Google indexes them.
- When images are embedded into one file, compress them first so the HTML stays light.

**6. Core Web Vitals (LCP < 2.5 s, CLS < 0.1, INP < 200 ms)**
- The brand intro runs about 2.7–4 s (the user wants the name animation seen) but the hero headline and image are in the initial HTML underneath it, and the noscript fallback hides the intro.
- Content is visible without JavaScript: add a `<noscript><style>[data-reveal],[data-split]{opacity:1!important;transform:none!important}</style></noscript>`.
- Scripts `defer`; no render-blocking third-party scripts; reserve space for the map/iframes (`loading="lazy"` on iframes).
- Respect `prefers-reduced-motion` (already in the engine).

**7. Crawl files (when the site is deployed or goes to a repo)**
- `robots.txt`: `User-agent: *`, `Allow: /`, `Sitemap: https://<domain>/sitemap.xml`.
- `sitemap.xml` listing the page URL with `<lastmod>`.
- Served over HTTPS; one canonical version (www or non-www).

**8. Accessibility (Google rewards it too)**
- Colour contrast ≥ 4.5:1 for body text, visible focus states, `aria-label` on icon-only buttons (WhatsApp, menu), form inputs with `<label>`s, tap targets ≥ 44 px.

### 4. QA, then look at it
Run `python scripts/qa.py <output>/index.html`. Fix every blocking item it reports. Then screenshot the page with Playwright at **360, 390, 768, 1024, 1280, 1440 and 1920 px** (phones with `is_mobile` and `has_touch`), in **both dark and light themes**, and confirm the theme choice survives a reload. Cover every view or state that matters: each tab, open dialogs and menus. At each width, check that `document.documentElement.scrollWidth` equals the viewport width and that the console has no errors. **Open the screenshots** and critique them like the reference designers would:
- Does the hero alone feel like a premium brand? Is the headline huge, the image strong, the CTA obvious?
- Is there visual rhythm (light/dark, wide/split/grid), or does it feel like stacked cards?
- Is any text hard to read on an image? Is anything cramped on the phone, awkward on the tablet, or stretched thin on the 1920px screen?
- Does the dark theme feel premium and intentional, and does the light theme look just as designed (no invisible logos, washed-out badges or unreadable status colours)?
- Do the fonts match the brand (or fit the personality), and would someone who saw the last build recognise this as a different studio's work? If not, change fonts, dark tint, nav, card shape or hero until they wouldn't.
- Does every interactive control (menu, tabs, dialogs, pickers, forms, theme switch) work with touch at the phone sizes?
Fix what's weak and re-run until it passes and looks right. If Playwright isn't available, install it (`pip install playwright && python -m playwright install chromium`). If it can't be installed, review the code against the checklist below instead.

SEO check: confirm in the file that there is exactly one h1, a title ≤ 60 chars, a meta description of 140–160 chars, canonical, OG + Twitter tags, valid JSON-LD (parse it with `python -c "import json,re,sys;[json.loads(m) for m in re.findall(r'<script type=\"application/ld\+json\">(.*?)</script>', open(sys.argv[1]).read(), re.S)];print('schema ok')" <file>`), alt + width/height on every `<img>`, lazy-loading on below-the-fold images, and the noscript fallback. If Lighthouse is available (`npx lighthouse <url> --only-categories=seo,performance,accessibility`), aim for SEO 100, Accessibility ≥ 95, Performance ≥ 90 on desktop.

### 5. Client sites: register them with NOWORA
Do this when the site is for a real client of the user (they say it's for a client, name the client, or ask for it to show up in NOWORA). Skip it for samples, concepts and NOWORA showcase builds unless asked.
1. Pick a link name (`slug`): the brand in lowercase with dashes, e.g. `52-alive`, `riyas-bakes`.
2. Add the NOWORA visitor-stats snippet just before `</body>`, using that slug:
   `<script src="https://nowora.vercel.app/t.js" data-site="SLUG" defer></script>`
   It has no cookies and counts visits, WhatsApp/call taps and form enquiries for the client's dashboard.
3. Put a `nowora.json` file at the root of the project folder (the repo root when it goes to GitHub):
   ```json
   {
     "name": "52 Alive",
     "niche": "Streetwear brand",
     "description": "One sentence for the showcase card: what the site is and its signature feature.",
     "tag": "Shops & brands",
     "slug": "52-alive",
     "trackId": "52-alive",
     "status": "live",
     "url": "",
     "client": { "name": "", "phone": "", "email": "", "package": "", "price": "" }
   }
   ```
   `tag` is one of: Local business, Shops & brands, Sales funnels, Services. Fill `url` if the live address is known; otherwise leave it empty and NOWORA finds it (`<repo>.pages.dev`, `.vercel.app` or GitHub Pages). Fill `client` only with details the user gave; never invent a phone number. `trackId` must equal the snippet's `data-site`.
4. In the handoff, tell the user that once the repo is pushed to their GitHub, NOWORA adds it to the showcase and creates the client dashboard within about 10 minutes, and emails them the dashboard link and PIN.

### 6. Deliver
- Send the **single self-contained HTML file** (images embedded by `embed()`). For a client site, include `nowora.json` too. Keep the generator so later edits are quick.
- Don't deploy or publish the site anywhere unless the user explicitly asks. When the site is live or the user says push it: follow *Delivery and deploy* in `references/studio-build.md` (`public/index.html` + `wrangler.jsonc` for Cloudflare Workers, otherwise the domain shows "Hello world"), push, then confirm the live URL shows the change.
- Handoff in a few lines: what was built (brand, world, signature moment), what's placeholder (images with their prompts, reviews, ratings, registration numbers, WhatsApp number, canonical domain), and one suggested next step.
- For a real client site, add a short "to rank on Google" list, because on-page SEO alone can't guarantee the top spot — Google also weighs things off the website: (1) create/verify the Google Business Profile with the same name, address and phone and link it to the site; (2) submit the sitemap in Google Search Console (and Bing Webmaster Tools); (3) list the business with identical details on Justdial, Sulekha, IndiaMART and relevant niche directories; (4) ask happy customers for Google reviews every week; (5) post on the Business Profile and Instagram regularly, linking to the site. Never promise a guaranteed #1 ranking.

## Quality checklist (what "stunning" means here)
- [ ] Looks like it belongs next to Tailwag, Hush and Nirvaana Nook: built on `site_engine.py`, 2–3 pages with wipe transitions, real photos everywhere, its own SVG mark and animated brand-name intro, its own world
- [ ] Every photo was opened and checked (no signs, lyrics, foreign text, watermarks)
- [ ] People: a named founder/doctor has a profile with photo, a name tag, "Book with" CTA, FAQ entry and Person schema; no invented credentials
- [ ] Hero fills the first screen, with a huge display headline and one accent word (the accent technique varies per build), a strong image or product, and one clear CTA
- [ ] Branded intro that animates the mark and the name (no door/arch gimmick) with a smooth exit, and headline words rising after it
- [ ] Type pair matches the brand's own site, or comes from the font library for its personality, and differs from the previous build; tight, large headlines
- [ ] Uniqueness: at least 4 of 6 (fonts, dark tint and accent, hero, nav pattern, card shape, motion signature) differ from the last builds
- [ ] Both themes fully designed (dark: tinted near-black, one luminous accent); opening theme fits the world. Sun/moon switch visible on every screen size; choice remembered and applied before first paint; every colour comes from per-theme tokens; logos swap per theme
- [ ] 9–12 sections with varied layouts, at least one dark band, a ribbon, an interactive element, a numbers moment
- [ ] Images clip-reveal; cards tilt with a cursor label; at least one parallax image; a counter; hover states on every clickable element
- [ ] Specific, warm, local copy; prices in ₹; the same CTA wording everywhere; WhatsApp messages pre-written
- [ ] Optimised for every viewport: checked at 360, 390, 768, 1024, 1280, 1440 and 1920px in both themes, with no sideways scroll; designed (not squeezed) phone and tablet layouts; content width capped on large screens; tap targets ≥ 44px; mobile menu or bottom nav works; dialogs are full-screen sheets on phones
- [ ] On a phone, the first screen shows the hero visual (or product) and the headline, not just text
- [ ] `prefers-reduced-motion` shows all content with no animation
- [ ] Navigation: nav links and CTAs are `<a href="#id">` history entries; Back/Forward and swipe gestures return to the previous spot; the active nav link follows the scroll; `#section` deep links open in place; Back closes the mobile menu and dialogs; swipe down closes a dialog; tabs change by swipe and ←/→
- [ ] qa.py passes and the screenshots look like they belong next to the references
- [ ] SEO: keyword + city in title (≤ 60), h1, first 100 words, h2s and meta description (140–160); canonical, robots, OG and Twitter tags; lang set
- [ ] SEO: valid JSON-LD — specific LocalBusiness type with full NAP, hours, geo and sameAs, plus WebSite, FAQPage matching the visible FAQ, Offers for priced items; no invented ratings
- [ ] SEO: ~700+ words of real crawlable text, semantic landmarks, one h1, real-question FAQ, identical NAP everywhere
- [ ] SEO: descriptive image filenames and alts, WebP, width/height on every img, hero preloaded with fetchpriority high, the rest lazy
- [ ] SEO: curtain ≤ 1 s, content visible without JS (noscript), fonts preconnected with display=swap; robots.txt + sitemap.xml when deployed
- [ ] Client sites only: the NOWORA snippet is before `</body>` and `nowora.json` is at the project root