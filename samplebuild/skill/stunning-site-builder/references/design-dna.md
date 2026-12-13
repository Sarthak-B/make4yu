# Design DNA — why the reference builds look expensive

Eight reference sites define the bar: **Ambara** (restaurant), **AAVYA** (saree label), **AURIX Nocturne** (headphones), **Glasshouse** (beauty studio), **Aldermoor Estates** (real estate), **Suvarna Wealth** (financial planner), **Northlight** (marketing agency), **The Ikigai Path** (book funnel). They look nothing alike, yet they share a system. Learn the system, not the surfaces.

## 1. One idea per brand, carried everywhere
Every site has a single "world" and every choice serves it:
- Ambara → *fire and generosity*: rust + saffron on warm paper, food close-ups, "Not just food. A whole feeling."
- AAVYA → *heirloom drama*: wine + gold, Cormorant italics, a model in vermilion silk against carved stone.
- AURIX → *silence*: near-black, a lilac halo, a floating product, "Make the world disappear."
- Glasshouse → *breathing room*: deep green + soft lime, arch photos, rotating "your time to feel good" seal.
- Ikigai → *Japanese stillness*: washi paper, vermilion hanko stamps, ensō brush circle, falling petals.

Before writing code, name the world in a phrase. If a section doesn't belong to that world, change it.

## 2. Typography is the brand
- **Display**: an editorial serif with a great italic: Cormorant Garamond, Instrument Serif, Fraunces, Italiana, Playfair Display, DM Serif Display, Shippori Mincho (Japanese mood), Gloock. Or a characterful grotesk for modern/tech brands: Bricolage Grotesque, Space Grotesk, Syne, Unbounded. Avoid Inter/Roboto/Poppins as display.
- **Body**: a calm sans: Manrope, DM Sans, Inter, Instrument Sans, Plus Jakarta Sans, Zen Kaku Gothic New.
- Headlines are **huge and tight**: `clamp(54px, 8.6vw, 138px)`, line-height .88–.95, tracking -0.02 to -0.04em.
- **Mixed roman + italic** in the same headline, with the italic word in the accent colour: "Look good. Feel like *yourself.*" This is the most recognisable move across all eight sites. Use it in most h1/h2, but put the italic on the *emotional* word, not a random one.
- Small labels: uppercase, tracked .2em+, 11–12px, often numbered: "01 / THE AMBARA WAY", "THE FESTIVE EDIT / 2026", "Nocturne / MMXXVI".

## 3. Colour: paper, ink, one rich accent
- Light worlds: warm paper background (#F4EDDC, #F6F0E4, #F7F3EC, #F5F0E6), never pure white; ink near-black with warmth (#231A15, #1E1B18, #17191A); **one** saturated accent (rust #A43F27, wine #531A29, vermilion #C8412B, peacock #0F5E55, brass #B8894A) plus a softer second accent (saffron, gold, lime, lilac) used sparingly.
- Dark worlds: #050506–#171410 backgrounds, off-white text (#F4F3F1), a luminous accent (lilac #D7D8FF, acid #D6F23C, amber #EFB67B) used as glow and small highlights.
- Alternate section backgrounds (paper → paper-2 → dark band → paper) create rhythm. Every site has at least one **dark section** for contrast and drama.

## 4. Imagery does the heavy lifting
- Photographic, art-directed, consistent: same light (golden hour, soft window light, or studio darkness), same grade, same palette as the site.
- Shapes vary: full-bleed hero, **arch-top** frames (`border-radius:999px 999px r r`), polaroids rotated -6°, tall 4:5 portraits, wide 16:9 bands.
- Images enter with **clip-path wipes** and settle from scale 1.15 → 1. Hero images slowly zoom forever (16–18s alternate).
- Layer details over images: a rotating circular-text seal, a caption ("The Gulmohar silk saree / A celebration in vermilion"), a small floating card ("Featured residence · The Ridge House").

## 5. Motion has a hierarchy
1. **Arrival** (once): a branded intro curtain (brand name on the dark colour, lifts after ~0.9s), then the hero headline rises word by word, then supporting copy fades up, then the image unveils.
2. **Scroll** (every section): headings rise line by line; cards fade-up with blur and a 90ms stagger; images clip-wipe; a few elements drift with parallax; numbers count up; a progress line tracks reading.
3. **Response** (on interaction): cards tilt toward the pointer; a custom cursor grows into a "View" bubble over clickable media; buttons shine and nudge their arrow; tabs swap panels with a soft rise; dialogs slide up.
4. **Ambient** (sparingly): marquee ribbons, rotating seals, a floating product, slow hero zoom, film grain. One or two per page. Ambient motion everywhere feels cheap.
Easing is always soft-out (`cubic-bezier(.2,.7,.2,1)` or `(.22,1,.36,1)`), durations 0.8–1.4s for reveals, 0.3–0.5s for hovers. Always honour `prefers-reduced-motion`.

## 6. Layout: editorial, not template
- Asymmetric splits (1.05fr/.95fr, .9fr/1.1fr), generous whitespace (sections 84–150px tall padding), overlapping elements (polaroid over arch, seal over image edge, caption over photo).
- Section heads as two columns: big headline left, short lead right.
- No two adjacent sections share a layout. Typical rhythm: hero (immersive) → ribbon (motion) → story (split) → offering (grid/cards) → experience (dark, image-led) → details/process (numbered) → proof (quotes/stats) → FAQ → final CTA → mega-type footer.
- The footer ends with the brand's closing line in giant type ("Make it unforgettable.", "Make the world disappear.").

## 7. Copy is specific, warm and confident
See copy.md. Two-beat headlines, sensory specifics, real-feeling prices and places, and one clear action repeated consistently ("Reserve a table", "Book a private viewing", "Order my copy").

## 8. Conversion is built in, not bolted on
Every site has one primary action, visible in the nav, the hero, mid-page and the end. Contact goes through WhatsApp with a pre-written message, or a short form that composes a WhatsApp message. Trust signals sit near CTAs (Google rating, registrations, "free delivery", "no sales pitch").

## Hero archetypes — choosing
| Archetype | Use when | Reference |
|---|---|---|
| **1A Full-bleed cinematic** | The place/experience *is* the product: restaurants, cafés, hotels, homestays, real estate, travel, events, gyms | Ambara, Aldermoor |
| **1B Split + arch + seal** | Personal services where trust and calm matter: salons, spas, clinics, dentists, coaches, finance, tutors, authors, wellness, yoga | Glasshouse, Suvarna, Ikigai |
| **1C Cinematic dark product** | A single hero object: gadgets, audio, watches, perfume, skincare launches, cars, apps | AURIX |
| **1D Editorial lookbook** | Style and identity: clothing, sarees, jewellery, bridal, photographers, interior design, florists | AAVYA |
| Bold modern (grotesk display, dark + acid accent) | Agencies, startups, SaaS, tech services, fitness brands | Northlight |

## Art-direction recipes (starting points; tune per brief)
| Recipe | Palette (bg / ink / accent / accent-2 / dark) | Type pair |
|---|---|---|
| Warm Editorial | #F4EDDC / #231A15 / #A43F27 / #F2A24A / #171410 | Italiana or Cormorant Garamond + DM Sans |
| Heirloom Luxury | #F5F0E6 / #361E22 / #531A29 / #D9B888 / #25141B | Cormorant Garamond + Manrope |
| Quiet Wellness | #F1EFE7 / #1F2A22 / #2F4A3A / #D9E86B / #18241D | Fraunces + DM Sans |
| Trust & Calm | #F7F4EE / #1B2A4A / #0F5E55 / #B8894A / #152139 | Cormorant Garamond + Inter |
| Architectural | #F7F3EC / #17191A / #8F6630 / #C9A063 / #161C19 | Instrument Serif + Manrope |
| Midnight Product | #050506 / #F4F3F1 / #D7D8FF / #AEB2FF / #09090B | Inter Tight 600 + Georgia/Instrument Serif italic |
| Bold Studio | #0C0E13 / #F4F0E8 / #D6F23C / #B8A6F6 / #0C0E13 | Bricolage Grotesque + DM Sans (+ Instrument Serif italic) |
| Zen Paper | #F6F0E4 / #1E1B18 / #C8412B / #6B7F4E / #1B1916 | Shippori Mincho + Zen Kaku Gothic New |
| Fresh Playful | #FFF6EC / #2A1A12 / #E2553A / #FFC94D / #2A1A12 | Gloock or DM Serif Display + Plus Jakarta Sans |
| Clinical Clean | #F3F7F8 / #10262E / #1F6F8B / #9CD3E8 / #0F2A33 | Fraunces + Instrument Sans |
