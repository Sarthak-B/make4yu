# Imagery

The reference sites are stunning mostly because of their photography: art-directed, consistent light, the site's own palette. Pick the best route available, in this order.

## Route 1: the user's own images
If the user attached photos (products, space, team), use them. Crop to the shapes in sections.md, and keep the grade consistent (a light CSS treatment like `filter:saturate(.92) contrast(1.04)` helps unify mixed sources).

## Route 2: generate with an image tool (when one is connected)
If an image-generation tool is available (for example Higgsfield's `generate_image`, or any other connected generator), generate a **lean set**. Image credits cost the user money, so default to the minimum that makes the page sing:

| Priority | Image | Aspect |
|---|---|---|
| 1 | Hero (the most important image on the page) | 16:9 for 1A/1D, 4:5 for 1B, square product cutout for 1C |
| 2 | Signature items ×3 (dishes, products, rooms, treatments) | 4:5 |
| 3 | Experience / story image | 4:3 or 5:4 |
| 4 | Gallery ×2–3 (optional) | mixed |

Default budget: **5–6 images**. Say how many you plan to generate before starting. If the user mentioned saving credits, generate the hero + 3 signature images and use art-directed placeholders for the rest. Batch the generations when the tool supports it.

### Prompt formula
`[subject + action], [setting with a specific Indian/local detail], [light], [lens/framing], [palette words matching the site tokens], editorial [niche] photography, high detail, no text, no logos, no watermark`

Examples:
- Restaurant hero: "Overhead spread of butter chicken, dal makhani, saffron rice and mint chutney in brass bowls on dark stone, warm low tungsten light, shallow depth of field, rust and saffron tones, editorial food photography, no text"
- Saree hero: "Indian woman in a vermilion Banarasi silk saree with gold zari, standing in a carved sandstone haveli corridor, late golden-hour light, 50mm portrait, deep wine and gold palette, editorial fashion photography, no text"
- Headphones: "Matte silver over-ear wireless headphones floating at a slight angle, black seamless background, soft lilac rim light, product photography, centred, no text, no logo"
- Clinic: "Bright minimal dental clinic room with a single treatment chair, soft daylight through sheer curtains, pale teal and white, architectural interior photography, no people, no text"
Keep one shared "style tail" for every prompt on a site (light + palette + photography type) so the set looks like one shoot.

Product cutouts for hero 1C: if a background-removal tool exists, use it on the product shot and save as PNG.

## Route 3: art-directed placeholders (no image tool, or saving credits)
Never ship grey boxes or random stock links. Use the starter kit's `.ph` block. It renders a gradient made from the brand's own accents with a small label, so the page still looks intentional:
```html
<div class="media ph arch" data-label="Hero — butter chicken spread" data-prompt="[[full generation prompt]]"></div>
```
In the handoff, list every placeholder with its filename and full prompt, so the user can generate or shoot it later and drop it in (`images/hero.jpg` etc.).

Do not hotlink random internet images or invent Unsplash URLs. They break, and they may not be licensed for the use.

## Files and delivery
- Save images next to the HTML: `site-name/index.html` + `site-name/images/*.jpg`. Size: hero ≤ 2000px wide, others ≤ 1400px, JPEG/WebP quality ~80, each under ~400 KB.
- If the user wants **one single file**, run `scripts/embed_images.py site-name/index.html` to inline the images as base64 (it compresses them first).
- Every `<img>` gets real alt text describing what's shown. Decorative images get `alt=""`.
- Hero image: `loading="eager"` + `fetchpriority="high"`; everything else `loading="lazy"`.
