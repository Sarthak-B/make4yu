# Section library

Copy-ready patterns distilled from the reference builds (Ambara, AAVYA, AURIX, Glasshouse, Aldermoor, Suvarna, Northlight, The Ikigai Path). Each pattern uses the starter kit's tokens and motion hooks, so it inherits the brand automatically. Adapt freely: change proportions, swap image shapes, reorder. The goal is that **no two consecutive sections share a layout**.

Contents
1. Heroes (4 archetypes) · 2. Ribbon · 3. Story split · 4. Signature cards + detail dialog · 5. Collection with filters · 6. Dark experience band · 7. Stats strip · 8. Process steps · 9. Gallery mosaic · 10. Testimonials · 11. Offer / pricing · 12. FAQ · 13. Contact → WhatsApp form · 14. Final CTA

---

## 1. Heroes — pick ONE archetype (see design-dna.md for which suits which niche)

### 1A. Full-bleed cinematic photo (restaurants, hotels, real estate, travel)
```html
<section class="hero hero-a" id="home">
  <div class="hero-bg zoom-slow"><img src="images/hero.jpg" alt="[[what the photo shows]]"></div>
  <div class="hero-shade"></div>
  <div class="wrap hero-a-inner">
    <div class="hero-meta"><span>[[THE INDIAN TABLE, REIMAGINED]]</span><span>[[EST. 2024 · BENGALURU]]</span></div>
    <span class="eyebrow">[[A modern love letter to …]]</span>
    <h1 data-split>[[Not just food.]] <em>[[A whole feeling.]]</em></h1>
    <p class="lead" data-reveal>[[Two sentences: what it is + the feeling.]]</p>
    <div class="hero-actions" data-reveal><a class="btn" href="#contact">[[Reserve a table]] <span class="arr">→</span></a><a class="link" href="#menu">[[Explore the flavours]]</a></div>
  </div>
  <div class="seal hero-seal" aria-hidden="true">[[SEAL — see 1B]]</div>
  <div class="wrap hero-foot"><span>[[CRAFTED WITH FIRE · SERVED WITH SOUL]]</span><span>Scroll to discover ↓</span></div>
</section>
```
```css
.hero-a{min-height:100svh;padding:0;display:flex;flex-direction:column;justify-content:flex-end;color:var(--on-dark);overflow:hidden;isolation:isolate}
.hero-bg{position:absolute;inset:0;z-index:-2}.hero-bg img{width:100%;height:100%;object-fit:cover}
.hero-shade{position:absolute;inset:0;z-index:-1;background:linear-gradient(90deg,rgba(17,14,10,.92) 0%,rgba(17,14,10,.55) 45%,rgba(17,14,10,.1) 85%),linear-gradient(0deg,rgba(17,14,10,.7),transparent 45%)}
.hero-a-inner{padding-block:140px 40px}
.hero-a h1{max-width:11ch;margin:22px 0 26px;color:var(--on-dark)}
.hero-a h1 em{color:var(--accent-2)}
.hero-a .lead{color:color-mix(in srgb,var(--on-dark) 78%,transparent)}
.hero-meta{display:flex;justify-content:space-between;font-size:11px;letter-spacing:.22em;opacity:.75;margin-bottom:12vh}
.hero-actions{display:flex;gap:28px;align-items:center;margin-top:34px;flex-wrap:wrap}
.hero-foot{display:flex;justify-content:space-between;font-size:11px;letter-spacing:.2em;opacity:.7;padding-bottom:28px;text-transform:uppercase}
.hero-seal{position:absolute;right:7%;bottom:18%;color:var(--on-dark)}
```

### 1B. Split: copy + arch image + floating polaroid + rotating seal (wellness, beauty, finance, books, coaching, clinics)
```html
<section class="hero hero-b" id="home">
  <div class="wrap hero-b-grid">
    <div>
      <span class="eyebrow" data-reveal>[[Beauty, with a little breathing room.]]</span>
      <h1 data-split>[[Look good.]] [[Feel like]] <em>[[yourself.]]</em></h1>
      <p class="lead" data-reveal>[[…]]</p>
      <div class="hero-actions" data-reveal><a class="btn" href="#contact">[[Find your ritual]]</a><a class="link" href="#space">[[Meet your space]] ↗</a></div>
      <div class="trust" data-reveal><span class="stars">★★★★★</span> <b>4.9</b> on Google · 200+ reviews</div>
    </div>
    <div class="hero-b-art">
      <div class="media arch" data-reveal="clip"><img src="images/hero.jpg" alt="[[…]]"></div>
      <div class="media polaroid float" data-reveal="scale"><img src="images/detail.jpg" alt="[[…]]"><span>[[less rush, more ritual.]]</span></div>
      <div class="seal">
        <svg viewBox="0 0 132 132"><defs><path id="c" d="M66,66 m-52,0 a52,52 0 1,1 104,0 a52,52 0 1,1 -104,0"/></defs><text><textPath href="#c" textLength="326" lengthAdjust="spacing">[[YOUR TIME TO FEEL GOOD · YOUR TIME TO FEEL GOOD · ]]</textPath></text></svg>
        <span class="mark">✳</span>
      </div>
    </div>
  </div>
</section>
```
Seal text: `textLength="326"` stretches or squeezes the phrase to exactly one lap of the circle, so any wording fits. Keep it 24–44 characters (repeat a short phrase twice).
```css
.hero-b{padding-top:150px}
.hero-b-grid{display:grid;grid-template-columns:1.05fr .95fr;gap:clamp(32px,6vw,90px);align-items:center}
.hero-b h1{margin:22px 0 26px}
.hero-b-art{position:relative;min-height:620px}
.hero-b-art .arch{position:absolute;right:0;top:0;width:78%;height:100%}
.polaroid{position:absolute;left:0;bottom:8%;width:42%;aspect-ratio:4/5;padding:10px 10px 38px;background:#fff;border-radius:6px;box-shadow:0 30px 60px -28px rgba(0,0,0,.5);transform:rotate(-6deg)}
.polaroid img{height:100%;border-radius:3px}
.polaroid span{position:absolute;left:12px;bottom:10px;font-family:var(--italic);font-style:italic;font-size:16px;color:var(--ink-2)}
.hero-b-art .seal{position:absolute;right:-18px;top:8%;background:var(--accent-2);border-radius:50%}
.trust{margin-top:26px;font-size:14px;color:var(--ink-2)}.stars{color:var(--accent-2);letter-spacing:2px}
@media (max-width:900px){.hero-b-grid{grid-template-columns:1fr}.hero-b-art{min-height:480px}}
/* phones: show the picture on the first screen, headline right under it */
@media (max-width:640px){.hero-b{padding-top:84px}.hero-b-art{order:-1;min-height:330px}.hero-b-art .arch{width:84%}.polaroid{width:44%}}
```

### 1C. Cinematic dark product stage (tech, gadgets, audio, watches, cars, skincare launches)
```html
<section class="hero hero-c dark" id="home">
  <div class="aurora" aria-hidden="true"></div>
  <div class="wrap hero-c-grid">
    <div>
      <span class="eyebrow no-line">[[Nocturne / MMXXVI]]</span>
      <h1 data-split>[[AURIX]] <em>[[Nocturne]]</em></h1>
      <p class="lead" data-reveal>[[Flagship wireless headphones. Engineered to remove the world.]]</p>
      <div class="hero-actions" data-reveal><a class="btn btn-light" href="#buy">[[Explore collection]] ↗</a><a class="link" href="#tech">[[View engineering]] ↓</a></div>
      <dl class="specs" data-reveal><div><dt>Battery</dt><dd><span data-count="42">0</span> hours</dd></div><div><dt>ANC</dt><dd>Adaptive</dd></div><div><dt>Driver</dt><dd>40 mm</dd></div></dl>
    </div>
    <div class="product" data-tilt><div class="halo"></div><img class="float" src="images/product.png" alt="[[…]]"></div>
  </div>
</section>
```
```css
.hero-c{min-height:100svh;display:grid;align-items:center;overflow:hidden;padding-top:120px}
.aurora{position:absolute;inset:-20%;background:radial-gradient(40% 35% at 70% 40%,color-mix(in srgb,var(--accent) 45%,transparent),transparent 70%),radial-gradient(30% 30% at 30% 70%,color-mix(in srgb,var(--accent-2) 30%,transparent),transparent 70%);filter:blur(40px);animation:aurora 14s ease-in-out infinite alternate}
@keyframes aurora{to{transform:translate3d(-4%,3%,0) scale(1.15)}}
.hero-c-grid{position:relative;display:grid;grid-template-columns:1fr 1.1fr;gap:40px;align-items:center}
.product{position:relative;aspect-ratio:1;display:grid;place-items:center}
.halo{position:absolute;inset:8%;border-radius:50%;background:radial-gradient(circle,rgba(255,255,255,.12),transparent 65%);box-shadow:inset 0 0 0 1px rgba(255,255,255,.06)}
.product img{width:78%;filter:drop-shadow(0 40px 60px rgba(0,0,0,.6))}
.specs{display:flex;gap:36px;margin-top:40px}.specs dt{font-size:11px;letter-spacing:.2em;text-transform:uppercase;opacity:.6}.specs dd{font-size:15px;margin-top:4px}
@media (max-width:900px){.hero-c-grid{grid-template-columns:1fr}}
```

### 1D. Editorial fashion / lookbook (clothing, jewellery, weddings, photographers, interiors)
```html
<section class="hero hero-d" id="home">
  <div class="hero-d-img media" data-reveal="clip"><img src="images/hero.jpg" alt="[[model in … saree …]]"></div>
  <div class="wrap hero-d-copy">
    <span class="eyebrow no-line">[[ROOTED IN INDIA. MADE FOR YOU.]]</span>
    <h1 data-split>[[A story in]] <em>[[every drape.]]</em></h1>
    <p class="lead" data-reveal>[[For the moments that become memories.]]</p>
    <a class="btn" data-reveal href="#collection">[[Explore the collection]] ✳</a>
  </div>
  <div class="wrap hero-d-foot"><span>[[THE FESTIVE EDIT / 2026]]</span><span>[[SCROLL TO UNFOLD]]</span><span class="num">01 — 03</span></div>
  <p class="caption">[[The Gulmohar silk saree]]<br><small>[[A celebration in vermilion]]</small></p>
</section>
```
```css
.hero-d{min-height:100svh;padding:0;display:flex;flex-direction:column;justify-content:center;background:var(--dark);color:var(--on-dark);overflow:hidden}
.hero-d-img{position:absolute;right:0;top:0;bottom:0;width:58%;border-radius:0}
.hero-d-img::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,var(--dark),transparent 40%)}
.hero-d-copy{position:relative;z-index:2}
.hero-d h1{font-weight:400;max-width:8ch;margin:24px 0}
.hero-d-foot{position:absolute;left:0;right:0;bottom:28px;display:flex;justify-content:space-between;font-size:11px;letter-spacing:.2em;opacity:.7}
.caption{position:absolute;right:5%;bottom:90px;text-align:right;font-family:var(--italic);font-size:20px}
@media (max-width:900px){.hero-d-img{width:100%;opacity:.55}}
```

---

## 2. Ribbon (marquee band) — between hero and story
```html
<div class="ribbon tilt" aria-hidden="true"><div class="track">
  <span>[[Always in good taste]]</span><span>[[Fire &amp; flavour]]</span><span>[[Made with soul]]</span><span>[[Always in good taste]]</span><span>[[Fire &amp; flavour]]</span><span>[[Made with soul]]</span>
</div></div>
```
Duplicate the phrases so the loop is seamless (the track scrolls -50%).

## 3. Story split — "Old soul. New energy."
```html
<section id="story"><div class="wrap story">
  <div class="media arch-soft" data-reveal="clip" data-parallax=".06"><img src="images/story.jpg" alt=""></div>
  <div>
    <span class="eyebrow">01 / [[The Ambara way]]</span>
    <h2 data-split>[[Old soul.]] <em>[[New energy.]]</em></h2>
    <p class="lead" data-reveal>[[…]]</p>
    <ul class="points" data-reveal><li><b>[[A curated collection]]</b>[[…]]</li><li><b>[[One partner]]</b>[[…]]</li><li><b>[[Honest particulars]]</b>[[…]]</li></ul>
  </div>
</div></section>
```
```css
.story{display:grid;grid-template-columns:.9fr 1.1fr;gap:clamp(32px,7vw,110px);align-items:center}
.story .media{aspect-ratio:4/5}
.points{list-style:none;display:grid;gap:18px;margin-top:30px}.points li{padding-top:18px;border-top:1px solid var(--line);color:var(--ink-2)}.points b{display:block;font-family:var(--display);font-size:24px;font-weight:500;color:var(--ink)}
@media (max-width:900px){.story{grid-template-columns:1fr}}
```

## 4. Signature cards + detail dialog — "Meet your next favourite."
Cards with tilt + custom cursor label; clicking opens a sheet with details.
```html
<section id="menu" class="alt"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">02 / [[The signatures]]</span><h2 data-split>[[Meet your next]] <em>[[favourite.]]</em></h2></div><p class="lead" data-reveal>[[…]]</p></div>
  <div class="sig-grid">
    <button class="sig card" data-tilt data-cursor="View" data-open="d1" data-reveal>
      <div class="media"><img src="images/item-1.jpg" alt=""></div>
      <div class="sig-meta"><h3>[[Old Delhi Butter Chicken]]</h3><span class="price num">₹[[540]]</span></div>
      <p>[[One line that makes you hungry.]]</p>
    </button>
    <!-- 3 to 6 cards -->
  </div>
</div></section>
<dialog class="sheet" id="d1"><button class="sheet-close" aria-label="Close">×</button>
  <div class="sheet-grid"><div class="media"><img src="images/item-1.jpg" alt=""></div><div class="sheet-body"><span class="eyebrow">[[Signature]]</span><h3>[[…]]</h3><p>[[3–4 sentences of sensory detail.]]</p><p class="muted">[[Contains dairy.]]</p><a class="btn" data-wa="[[Hi BRAND! I'd like to order …]]">[[Order on WhatsApp]]</a></div></div>
</dialog>
```
```css
.alt{background:var(--bg-2)}
.sig-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:22px}
.sig{text-align:left;display:flex;flex-direction:column;padding:12px 12px 22px}
.sig .media{aspect-ratio:4/5;margin-bottom:18px}
.sig-meta{display:flex;justify-content:space-between;align-items:baseline;gap:12px;padding:0 8px}
.sig p{padding:6px 8px 0;color:var(--ink-2);font-size:15px}
.price{font-size:22px;color:var(--accent)}
.sheet-grid{display:grid;grid-template-columns:1fr 1fr}.sheet-grid .media{border-radius:0;min-height:420px}.sheet-body{padding:40px;display:grid;gap:14px;align-content:center}
@media (max-width:900px){.sig-grid{grid-template-columns:1fr 1fr}.sheet-grid{grid-template-columns:1fr}.sheet-grid .media{min-height:240px}}
@media (max-width:600px){.sig-grid{grid-template-columns:1fr}}
```

## 5. Collection with filters — "Find your moment."
```html
<section id="collection"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">[[The wardrobe]]</span><h2 data-split>[[Find your]] <em>[[moment.]]</em></h2></div>
    <div class="tabs" data-tabs><button data-tab="all">All</button><button data-tab="festive">[[Festive]]</button><button data-tab="wedding">[[Wedding]]</button><button data-tab="everyday">[[Everyday]]</button></div></div>
  <div class="coll-grid" data-panels><!-- data-panels: swipe left/right here to change the filter on touch -->
    <article class="coll card" data-panel="festive" data-reveal data-cursor="View"><div class="media"><img src="images/c1.jpg" alt=""></div><div class="coll-meta"><h3>[[Gulmohar]]</h3><span>[[Banarasi silk · ₹18,400]]</span></div></article>
    <!-- 4–8 items, each with data-panel matching a tab -->
  </div>
</div></section>
```
```css
.coll-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:18px}
.coll .media{aspect-ratio:3/4;border-radius:0}.coll-meta{padding:16px}.coll-meta span{font-size:14px;color:var(--muted)}
@media (max-width:1000px){.coll-grid{grid-template-columns:repeat(2,1fr)}}
```
Note: with `data-tab="all"` every panel shows.

## 6. Dark experience band — "A little theatre. Every evening."
Big image with parallax, copy in a floating panel, numbered features.
```html
<section class="dark exp"><div class="wrap exp-grid">
  <div class="media exp-img" data-reveal="clip"><img data-parallax=".08" src="images/experience.jpg" alt=""></div>
  <div class="exp-copy"><span class="eyebrow">03 / [[The art of the everyday]]</span><h2 data-split>[[A little theatre.]] <em>[[Every evening.]]</em></h2><p class="lead" data-reveal>[[…]]</p>
    <ol class="exp-list"><li data-reveal><span class="num">01</span>[[Live tandoor counter]]</li><li data-reveal><span class="num">02</span>[[Chef's table on Fridays]]</li><li data-reveal><span class="num">03</span>[[Private dining for 12]]</li></ol></div>
</div></section>
```
```css
.exp-grid{display:grid;grid-template-columns:1.2fr .8fr;gap:clamp(32px,6vw,90px);align-items:center}
.exp-img{aspect-ratio:5/4}.exp-img img{height:120%}
.exp-list{list-style:none;margin-top:30px}.exp-list li{display:flex;gap:18px;align-items:baseline;padding:16px 0;border-top:1px solid rgba(255,255,255,.14);font-size:18px}.exp-list .num{color:var(--accent-2);font-size:22px}
@media (max-width:900px){.exp-grid{grid-template-columns:1fr}}
```

## 7. Stats strip (counters)
```html
<div class="stats"><div class="wrap stats-row">
  <div data-reveal><b class="num" data-count="18" data-suffix=" yrs">0</b><span>[[of quiet, patient work]]</span></div>
  <div data-reveal><b class="num" data-count="1200" data-suffix="+">0</b><span>[[families advised]]</span></div>
  <div data-reveal><b class="num" data-count="4.9">0</b><span>[[Google rating]]</span></div>
</div></div>
```
```css
.stats{border-block:1px solid var(--line);padding:48px 0}.stats-row{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;text-align:center}
.stats b{display:block;font-size:clamp(44px,5vw,72px);color:var(--accent);line-height:1}.stats span{color:var(--ink-2);font-size:14px}
@media (max-width:640px){.stats-row{grid-template-columns:1fr}}
```

## 8. Process steps — "Three steps. No sales pitch in any of them."
```html
<section id="process"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">[[How it works]]</span><h2 data-split>[[Three steps.]] <em>[[No pressure.]]</em></h2></div></div>
  <div class="steps"><article class="step" data-reveal><span class="num">01</span><h3>[[Book a free call]]</h3><p>[[…]]</p></article><article class="step" data-reveal><span class="num">02</span><h3>[[…]]</h3><p>[[…]]</p></article><article class="step" data-reveal><span class="num">03</span><h3>[[…]]</h3><p>[[…]]</p></article></div>
</div></section>
```
```css
.steps{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;counter-reset:s}
.step{padding:34px;border-radius:var(--r-lg);background:var(--surface);border:1px solid var(--line);min-height:300px;display:flex;flex-direction:column}
.step .num{font-size:64px;line-height:1;color:var(--accent);opacity:.9}.step h3{margin-top:auto}.step p{color:var(--ink-2);margin-top:10px}
@media (max-width:900px){.steps{grid-template-columns:1fr}}
```

## 9. Gallery mosaic — "Little glimpses."
```html
<section id="gallery"><div class="wrap">
  <h2 class="center" data-split>[[Little glimpses of]] <em>[[Glasshouse.]]</em></h2>
  <div class="mosaic"><figure class="media m1" data-reveal="clip"><img src="images/g1.jpg" alt=""></figure><figure class="media m2" data-reveal="clip"><img src="images/g2.jpg" alt=""></figure><figure class="media m3" data-reveal="clip"><img src="images/g3.jpg" alt=""></figure><figure class="media m4" data-reveal="clip"><img src="images/g4.jpg" alt=""></figure><figure class="media m5" data-reveal="clip"><img src="images/g5.jpg" alt=""></figure></div>
</div></section>
```
```css
.mosaic{display:grid;grid-template-columns:repeat(6,1fr);grid-auto-rows:120px;gap:14px;margin-top:56px}
.m1{grid-column:1/4;grid-row:span 4}.m2{grid-column:4/7;grid-row:span 2}.m3{grid-column:4/6;grid-row:span 2}.m4{grid-column:6/7;grid-row:span 2}.m5{grid-column:1/7;grid-row:span 2}
@media (max-width:700px){.mosaic{grid-template-columns:1fr 1fr;grid-auto-rows:150px}.m1,.m2,.m3,.m4,.m5{grid-column:auto;grid-row:span 1}.m1{grid-column:1/-1;grid-row:span 2}}
```

## 10. Testimonials — "What people say after a week."
```html
<section class="alt" id="reviews"><div class="wrap">
  <span class="eyebrow">[[Around the table]]</span><h2 data-split>[[Good taste.]] <em>[[Great company.]]</em></h2>
  <div class="quotes"><figure class="quote card" data-reveal><blockquote>“[[Specific, sensory, believable quote with a detail.]]”</blockquote><figcaption><b>[[Ananya R.]]</b> · [[Indiranagar]]</figcaption></figure><!-- 3 total --></div>
</div></section>
```
```css
.quotes{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;margin-top:48px}
.quote{padding:32px}.quote blockquote{font-family:var(--display);font-size:24px;line-height:1.3}.quote figcaption{margin-top:20px;font-size:14px;color:var(--muted)}
@media (max-width:900px){.quotes{grid-template-columns:1fr}}
```
Mark sample reviews as illustrative in an HTML comment so the client replaces them with real ones.

## 11. Offer / pricing ticket (single-product funnels, courses, books, events)
```html
<section id="buy" class="alt"><div class="wrap"><div class="ticket" data-reveal="scale">
  <div class="ticket-l media"><img src="images/product.jpg" alt=""></div>
  <div class="ticket-r"><h3>[[The Ikigai Path · Hardcover]]</h3><div class="ticket-price"><b class="num">₹[[99]]</b><span>[[one-time · free delivery]]</span></div>
    <ul><li>[[…]]</li><li>[[…]]</li><li>[[…]]</li></ul><a class="btn" data-wa="[[Hi! I'd like to order …]]">[[Order my copy]] →</a><p class="muted small">[[Secure UPI, cards and netbanking]]</p></div>
</div></div></section>
```
```css
.ticket{max-width:880px;margin:auto;display:grid;grid-template-columns:.85fr 1.15fr;background:var(--surface);border-radius:var(--r-lg);overflow:hidden;box-shadow:0 40px 80px -40px rgba(0,0,0,.45)}
.ticket-l{border-radius:0;min-height:360px}.ticket-r{padding:44px;display:grid;gap:16px}
.ticket-price{display:flex;align-items:baseline;gap:12px}.ticket-price b{font-size:64px;color:var(--accent);line-height:1}
.ticket ul{list-style:none;display:grid;gap:8px}.ticket li::before{content:"✓  ";color:var(--accent)}
@media (max-width:760px){.ticket{grid-template-columns:1fr}}
```

## 12. FAQ — "A few things before you visit."
```html
<section id="faq"><div class="wrap faq-wrap"><h2 data-split>[[Straight]] <em>[[answers.]]</em></h2>
  <div class="faq"><details open><summary>[[Question]]</summary><p>[[Answer]]</p></details><!-- 5–7 --></div></div></section>
```
```css
.faq-wrap{display:grid;grid-template-columns:.8fr 1.2fr;gap:clamp(28px,6vw,90px)}
@media (max-width:900px){.faq-wrap{grid-template-columns:1fr}}
```

## 13. Contact → WhatsApp form — "Put yourself on the list."
Collects details, then opens WhatsApp with a composed message (no backend needed).
```html
<section id="contact" class="dark"><div class="wrap contact">
  <div><span class="eyebrow">[[Private viewings]]</span><h2 data-split>[[See it at the right hour,]] <em>[[with the right person.]]</em></h2><p class="lead" data-reveal>[[…]]</p>
    <ul class="contact-list" data-reveal><li>[[📍 Address]]</li><li>[[🕰 Hours]]</li><li><a data-wa="Hi!">[[WhatsApp +91 …]]</a></li></ul></div>
  <form class="contact-form card" data-wa-form data-reveal>
    <div class="field"><label for="n">Your name</label><input id="n" name="Name" required></div>
    <div class="field"><label for="p">Phone</label><input id="p" name="Phone" inputmode="tel"></div>
    <div class="field"><label for="w">[[What are you looking for?]]</label><select id="w" name="Interest"><option>[[…]]</option></select></div>
    <div class="field"><label for="d">[[Preferred date]]</label><input id="d" name="Date" type="date"></div>
    <button class="btn" type="submit">[[Request a viewing]] →</button>
  </form>
</div></section>
<script>
document.querySelectorAll("[data-wa-form]").forEach(f=>f.addEventListener("submit",e=>{e.preventDefault();
  const lines=[...new FormData(f)].filter(([k,v])=>v).map(([k,v])=>k+": "+v).join("\n");
  const msg="Hi "+SITE.brand+"! "+"[[I'd like to book …]]"+"\n\n"+lines;
  window.open("https://wa.me/"+SITE.whatsapp.replace(/\D/g,"")+"?text="+encodeURIComponent(msg),"_blank","noopener");}));
</script>
```
```css
.contact{display:grid;grid-template-columns:1fr 1fr;gap:clamp(32px,6vw,90px);align-items:start}
.contact-form{padding:34px;display:grid;gap:16px;background:var(--surface);color:var(--ink)}
.contact-list{list-style:none;margin-top:28px;display:grid;gap:10px}
@media (max-width:900px){.contact{grid-template-columns:1fr}}
```

## 14. Final CTA (before footer, or merged into the footer's mega line)
```html
<section class="final center"><div class="wrap">
  <span class="eyebrow">[[一期一会 · One time, one meeting]]</span>
  <h2 data-split>[[Tomorrow's alarm could]] <em>[[feel different.]]</em></h2>
  <p class="lead" style="margin:20px auto 34px" data-reveal>[[…]]</p>
  <a class="btn" href="#contact" data-reveal>[[Yes, send me …]] →</a>
</div></section>
```
