import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
from site_engine import *
BRAND = 'Nirvaana Nook by Kanika Gulati'
MAPQ = 'https://www.google.com/maps/search/?api=1&query=Nirvaana+Nook+by+Kanika+Gulati+Noida'
SERVICES = [('colour', 'Colour Consultation', 'Palettes that set the mood of every room, from walls to upholstery.', 'colour-consultation'),
 ('bespoke', 'Bespoke Design', 'Furniture and joinery drawn and made for your space alone.', 'bespoke-furniture'),
 ('decor', 'Décor Curation', 'Handpicked art, lighting, textiles and objects that finish a room.', 'decor-curation'),
 ('space', 'Space Planning', 'Layouts that make every square foot of the home work harder.', 'space-planning'),
 ('reno', 'Renovation & Remodeling', 'Kitchens, bathrooms and full homes, reimagined from the shell.', 'renovation-remodeling'),
 ('pm', 'Project Management', 'One point of contact from first drawing to final cushion.', 'project-management')]
STYLES = [('boho',
  'Earthy <em>Boho</em>',
  'Terracotta, cane and layered textiles for a home that feels collected over years, not bought in a weekend.',
  ['#B5643A', '#D9B98C', '#6E7A55', '#F1E6D6'],
  ['Cane and rattan', 'Handwoven rugs', 'Terracotta and clay', 'Trailing greens'],
  'style-earthy-boho'),
 ('minimal',
  'Warm <em>Minimal</em>',
  "Soft plaster tones, rounded edges and nothing that doesn't earn its place. Calm, but never cold.",
  ['#E8D6C6', '#C9A994', '#F5EFE7', '#8C7B6B'],
  ['Lime-wash walls', 'Oak and ash', 'Bouclé fabrics', 'Hidden storage'],
  'style-warm-minimal'),
 ('luxe',
  'Modern <em>Luxe</em>',
  'Dark stone, brass and statement lighting for evenings that feel like a hotel lounge.',
  ['#2B2622', '#A9844C', '#6B6158', '#D9D2C7'],
  ['Veined marble', 'Brushed brass', 'Velvet upholstery', 'Layered lighting'],
  'style-modern-luxe'),
 ('japandi',
  'Japandi <em>Calm</em>',
  'Japanese restraint meets Scandinavian warmth: low furniture, natural grain, quiet greys.',
  ['#A49C92', '#5E5A55', '#D7D0C5', '#3F3B36'],
  ['Low profiles', 'Washi-style lighting', 'Natural stone', 'Wabi-sabi ceramics'],
  'style-japandi'),
 ('classic',
  'Classic <em>Comfort</em>',
  'Tufted headboards, soft florals and chandeliers, for homes that love a little romance.',
  ['#C9B8A8', '#8A7F73', '#EFE8E0', '#6F6A7A'],
  ['Tufted upholstery', 'Crystal lighting', 'Floral linens', 'Moulded panels'],
  'style-classic-comfort')]
PORT = [('living', 'nook-01', 'The Sunlit Lounge', 'Living room', 'wide'),
 ('bedroom', 'nook-02', 'Sage &amp; Rattan Bedroom', 'Bedroom', ''),
 ('living', 'nook-03', 'Gallery-Wall Living', 'Living room', ''),
 ('dining', 'nook-04', 'Long-Table Dining', 'Dining', ''),
 ('bedroom', 'nook-05', 'Leather &amp; Linen Suite', 'Bedroom', ''),
 ('detail', 'nook-06', 'The Mustard Reading Corner', 'Detail', ''),
 ('living', 'nook-07', 'Gallery Grey Lounge', 'Living room', 'wide'),
 ('bedroom', 'nook-08', 'Round-Mirror Bedroom', 'Bedroom', ''),
 ('dining', 'nook-09', 'Open Kitchen &amp; Dining', 'Kitchen', ''),
 ('detail', 'nook-10', 'Garden-View Armchairs', 'Detail', ''),
 ('living', 'nook-11', 'Mid-Century Calm', 'Living room', ''),
 ('detail', 'nook-12', 'Oak Chair Vignette', 'Detail', '')]
SHEETS = {'bespoke': ['Bespoke Design',
             'Sofas, wardrobes, consoles and storage designed for your exact walls and habits, then crafted by trusted makers.',
             ['Measured drawings and 3D views', 'Material and finish selection', 'Made-to-measure furniture'],
             'Book a consultation'],
 'colour': ['Colour Consultation',
            'We study your light, furniture and the way you live, then build a palette for walls, fabrics and finishes that ties every room together.',
            ['On-site light study', 'Paint, fabric and finish palette', 'Sample boards to keep'],
            'Book a consultation'],
 'decor': ['Décor Curation',
           'The finishing layer: art, lamps, rugs, cushions and objects chosen so the room feels personal, not staged.',
           ['Shopping lists or full sourcing', 'Art and lighting plans', 'Styling on the day'],
           'Book a consultation'],
 'nook-01': ['The Sunlit Lounge',
             'A living room nook from our showcase. Ask us for the full story, the palette and the materials behind it.',
             ['Space planning and layout', 'Colour and material palette', 'Furniture and décor curation'],
             'Ask about this look'],
 'nook-02': ['Sage & Rattan Bedroom',
             'A bedroom nook from our showcase. Ask us for the full story, the palette and the materials behind it.',
             ['Space planning and layout', 'Colour and material palette', 'Furniture and décor curation'],
             'Ask about this look'],
 'nook-03': ['Gallery-Wall Living',
             'A living room nook from our showcase. Ask us for the full story, the palette and the materials behind it.',
             ['Space planning and layout', 'Colour and material palette', 'Furniture and décor curation'],
             'Ask about this look'],
 'nook-04': ['Long-Table Dining',
             'A dining nook from our showcase. Ask us for the full story, the palette and the materials behind it.',
             ['Space planning and layout', 'Colour and material palette', 'Furniture and décor curation'],
             'Ask about this look'],
 'nook-05': ['Leather & Linen Suite',
             'A bedroom nook from our showcase. Ask us for the full story, the palette and the materials behind it.',
             ['Space planning and layout', 'Colour and material palette', 'Furniture and décor curation'],
             'Ask about this look'],
 'nook-06': ['The Mustard Reading Corner',
             'A detail nook from our showcase. Ask us for the full story, the palette and the materials behind it.',
             ['Space planning and layout', 'Colour and material palette', 'Furniture and décor curation'],
             'Ask about this look'],
 'nook-07': ['Gallery Grey Lounge',
             'A living room nook from our showcase. Ask us for the full story, the palette and the materials behind it.',
             ['Space planning and layout', 'Colour and material palette', 'Furniture and décor curation'],
             'Ask about this look'],
 'nook-08': ['Round-Mirror Bedroom',
             'A bedroom nook from our showcase. Ask us for the full story, the palette and the materials behind it.',
             ['Space planning and layout', 'Colour and material palette', 'Furniture and décor curation'],
             'Ask about this look'],
 'nook-09': ['Open Kitchen & Dining',
             'A kitchen nook from our showcase. Ask us for the full story, the palette and the materials behind it.',
             ['Space planning and layout', 'Colour and material palette', 'Furniture and décor curation'],
             'Ask about this look'],
 'nook-10': ['Garden-View Armchairs',
             'A detail nook from our showcase. Ask us for the full story, the palette and the materials behind it.',
             ['Space planning and layout', 'Colour and material palette', 'Furniture and décor curation'],
             'Ask about this look'],
 'nook-11': ['Mid-Century Calm',
             'A living room nook from our showcase. Ask us for the full story, the palette and the materials behind it.',
             ['Space planning and layout', 'Colour and material palette', 'Furniture and décor curation'],
             'Ask about this look'],
 'nook-12': ['Oak Chair Vignette',
             'A detail nook from our showcase. Ask us for the full story, the palette and the materials behind it.',
             ['Space planning and layout', 'Colour and material palette', 'Furniture and décor curation'],
             'Ask about this look'],
 'pm': ['Project Management',
        'One point of contact for timelines, budgets, vendors and quality checks, from first drawing to final cushion.',
        ['Weekly site updates', 'Budget tracking', 'Snag list and handover'],
        'Book a consultation'],
 'reno': ['Renovation & Remodeling',
          'From a tired kitchen to a full apartment, we redesign the shell, coordinate the trades and keep the site on track.',
          ['Civil, electrical and plumbing plans', 'Vendor and contractor coordination', 'Site supervision'],
          'Book a consultation'],
 'space': ['Space Planning',
           'Furniture layouts, circulation and storage worked out on plan before a single piece is bought.',
           ['Measured floor plans', 'Two or three layout options', 'Storage and lighting points'],
           'Book a consultation']}
FAQ = [('How much does interior design cost in Noida?',
  'It depends on the size of the home, the rooms you want designed and whether you want design only or full execution. After a site visit we share a clear, '
  'itemised estimate, and we can work room by room so you can start with the space that matters most.'),
 ('Do you design single rooms or only full homes?',
  'Both. Many clients start with one nook, such as a living room, a bedroom or a reading corner, and come back for the rest of the home. Every project gets '
  'the same attention to detail, whatever its size.'),
 ('Can you make custom furniture?',
  'Yes. Bespoke design is one of our core services: sofas, wardrobes, consoles, beds and storage drawn for your exact space and made by trusted craftspeople, '
  'with materials and finishes you approve first.'),
 ('Do you handle renovation and site work?',
  'Yes. We offer renovation and remodeling along with project management, so we coordinate contractors, vendors and timelines and keep you updated until '
  'handover.'),
 ('How do I start a project with Nirvaana Nook?',
  'Book a consultation on WhatsApp. Tell us about your space, share a few photos and your favourite styles, and we will set up a meeting to talk through '
  'ideas, scope and next steps.'),
 ('Which areas do you work in?',
  'We are based in Noida and work on homes across Noida and nearby NCR. For projects further away, message us and we will let you know what is possible.')]

FAV = ("data:image/svg+xml," + "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' fill='#11100D'/><text x='32' y='45' text-anchor='middle' font-family='Georgia,serif' font-size='40' fill='#C9A77B'>N</text></svg>").replace("<", "%3C").replace(">", "%3E").replace("#", "%23")

TOKENS = """
:root,[data-theme="dark"]{
 --bg:#11100D;--bg-2:#171511;--surface:#1C1A16;--surface-2:#24211C;
 --ink:#EEE7DB;--ink-2:#B9AF9F;--ink-3:#877E71;--line:rgba(238,231,219,.11);--line-2:rgba(238,231,219,.2);
 --accent:#C9A77B;--accent-ink:#11100D;--clay:#C2714A;--tint:rgba(201,167,123,.12);
 --wipe:#C9A77B;--radius:0px;--radius-sm:0px;--shadow:0 40px 80px -40px rgba(0,0,0,.9);
 --font-d:"Cormorant Garamond",Garamond,Georgia,serif;--font-b:"Jost",system-ui,sans-serif;color-scheme:dark}
[data-theme="light"]{
 --bg:#F3EEE6;--bg-2:#EAE3D8;--surface:#FBF8F3;--surface-2:#F6F1E9;
 --ink:#1A1713;--ink-2:#544B41;--ink-3:#877C6F;--line:rgba(26,23,19,.11);--line-2:rgba(26,23,19,.22);
 --accent:#8C6A3E;--accent-ink:#FBF8F3;--clay:#A3532F;--tint:rgba(140,106,62,.1);
 --wipe:#1A1713;--shadow:0 40px 80px -40px rgba(60,45,30,.45);color-scheme:light}
"""

CSS = r"""
main{overflow-x:clip}
body{font-weight:300;letter-spacing:.01em}
h1,h2,h3{font-family:var(--font-d);font-weight:500;letter-spacing:-.015em;line-height:.98}
h1 em,h2 em,h3 em{font-style:italic;font-weight:500;color:var(--accent)}
b,strong{font-weight:500}
.label{display:inline-flex;align-items:center;gap:14px;font-size:.7rem;font-weight:400;letter-spacing:.38em;text-transform:uppercase;color:var(--ink-3)}
.label i{width:6px;height:6px;border-radius:50%;background:var(--accent)}
.btn{position:relative;display:inline-flex;align-items:center;gap:14px;height:58px;padding:0 30px;font-size:.74rem;font-weight:500;letter-spacing:.28em;text-transform:uppercase;overflow:hidden;isolation:isolate;transition:color .5s cubic-bezier(.7,0,.2,1)}
.btn-primary{background:var(--accent);color:var(--accent-ink)}
.btn-primary::before{content:"";position:absolute;inset:0;background:var(--ink);transform:scaleY(0);transform-origin:bottom;transition:transform .55s cubic-bezier(.7,0,.2,1);z-index:-1}
.btn-primary:hover{color:var(--bg)}
.btn-primary:hover::before{transform:none}
.btn-ghost{border:1px solid currentColor}
.btn-ghost::before{content:"";position:absolute;inset:0;background:currentColor;transform:scaleY(0);transform-origin:bottom;transition:transform .55s cubic-bezier(.7,0,.2,1);z-index:-1}
.btn-ghost:hover{color:var(--bg)}
.btn-ghost:hover::before{transform:none}
.btn .arr{transition:transform .5s cubic-bezier(.7,0,.2,1)}
.btn:hover .arr{transform:translateX(5px)}
.tl{display:inline-flex;align-items:center;gap:12px;font-size:.72rem;font-weight:400;letter-spacing:.3em;text-transform:uppercase}
.tl span{position:relative;padding-bottom:5px}
.tl span::after{content:"";position:absolute;left:0;right:0;bottom:0;height:1px;background:currentColor;transform-origin:right;transition:transform .6s cubic-bezier(.7,0,.2,1)}
.tl:hover span::after{transform:scaleX(0)}
/* ---------- intro: the name ---------- */
.intro{background:#0E0D0A;color:#EEE7DB;transition:background-color 1s ease .25s}
.intro.gone{background-color:transparent;pointer-events:none}
.intro .iw{position:relative;display:flex;flex-direction:column;align-items:center;transform-origin:0 0;will-change:transform;transition:transform 1.2s cubic-bezier(.76,0,.2,1)}
.intro .nm{font-family:var(--font-d);font-weight:500;font-size:clamp(3.6rem,11vw,10rem);line-height:.9;letter-spacing:-.02em;white-space:nowrap;display:flex;gap:.22em}
.intro .w{display:inline-flex;overflow:hidden;padding:.06em 0 .12em}
.intro .w span{display:inline-block;transform:translateY(105%);animation:rise 1.1s cubic-bezier(.2,.9,.1,1) forwards;animation-delay:calc(.25s + var(--i)*.055s)}
.intro .w2 span{font-style:italic;color:#C9A77B;transform:translateY(105%) rotate(8deg);animation-name:rise2;animation-delay:calc(.75s + var(--i)*.07s)}
@keyframes rise{to{transform:none}}
@keyframes rise2{to{transform:none}}
.intro .ln{display:block;height:1px;width:0;background:#C9A77B;margin-top:22px;animation:ln 1.2s cubic-bezier(.7,0,.2,1) 1.35s forwards}
@keyframes ln{to{width:min(420px,60vw)}}
.intro .by{margin-top:18px;font-size:.78rem;font-weight:400;letter-spacing:1.2em;text-transform:uppercase;color:#B9AF9F;opacity:0;animation:by 1.4s cubic-bezier(.2,.8,.2,1) 1.6s forwards}
@keyframes by{to{opacity:1;letter-spacing:.5em}}
.intro .ct{position:absolute;right:clamp(20px,4vw,48px);bottom:clamp(20px,4vw,40px);font-family:var(--font-d);font-style:italic;font-size:1.4rem;color:#877E71}
.intro .tagx{position:absolute;left:clamp(20px,4vw,48px);bottom:clamp(20px,4vw,40px);font-size:.66rem;letter-spacing:.4em;text-transform:uppercase;color:#877E71}
.intro.gone .ln,.intro.gone .by,.intro.gone .ct,.intro.gone .tagx{opacity:0!important;transition:opacity .4s}
.intro.gone .iw{transition:transform 1.2s cubic-bezier(.76,0,.2,1)}
.intro.gone .w2 span{color:inherit;transition:color 1s}
.nav .logo{opacity:0;transition:opacity .35s}
body.logo-in .nav .logo{opacity:1}
.intro.flown .iw{opacity:0;transition:opacity .35s}
@media (prefers-reduced-motion:reduce){.nav .logo{opacity:1}}
body.pre .view.active .hero .hbg{transform:scale(1.25)}
.hero .hbg{transition:transform 2.6s cubic-bezier(.2,.8,.2,1)}
body.pre .view.active .hero .hin{opacity:0;transform:translateY(40px)}
.hero .hin{transition:opacity 1.2s ease .6s,transform 1.4s cubic-bezier(.2,.8,.2,1) .6s}
/* ---------- custom cursor ---------- */
.cur{position:fixed;left:0;top:0;z-index:500;pointer-events:none;mix-blend-mode:normal}
.cur .dot{position:absolute;width:6px;height:6px;margin:-3px 0 0 -3px;border-radius:50%;background:var(--accent)}
.cur .ring{position:absolute;width:38px;height:38px;margin:-19px 0 0 -19px;border-radius:50%;border:1px solid var(--line-2);display:grid;place-items:center;transition:width .45s cubic-bezier(.2,.8,.2,1),height .45s cubic-bezier(.2,.8,.2,1),margin .45s cubic-bezier(.2,.8,.2,1),background .45s,border-color .45s}
.cur .ring b{font-size:.62rem;font-weight:500;letter-spacing:.22em;text-transform:uppercase;color:var(--accent-ink);opacity:0;transition:opacity .3s}
.cur.big .ring{width:96px;height:96px;margin:-48px 0 0 -48px;background:var(--accent);border-color:var(--accent)}
.cur.big .ring b{opacity:1}
.cur.big .dot{opacity:0}
@media (hover:none){.cur{display:none}}
/* ---------- nav ---------- */
.nav{position:fixed;inset:0 0 auto 0;z-index:200;height:92px;display:grid;grid-template-columns:1fr auto 1fr;align-items:center;padding:0 max(32px,calc((100% - 1440px)/2));color:#EEE7DB;transition:height .5s,background .5s,color .5s,border-color .5s;border-bottom:1px solid transparent}
.nav.solid{height:74px;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px);border-color:var(--line);color:var(--ink)}
.logo{display:flex;flex-direction:column;align-items:flex-start;line-height:1;white-space:nowrap;transition:opacity .2s}
.logo b{font-family:var(--font-d);font-weight:500;font-size:1.75rem;letter-spacing:-.01em}
.logo b em{font-style:italic;color:var(--accent)}
.logo small{font-size:.56rem;letter-spacing:.42em;text-transform:uppercase;opacity:.65;margin-top:5px}
.nav-links{display:flex;gap:36px;justify-content:center}
.nav-links a{position:relative;font-size:.7rem;font-weight:400;letter-spacing:.3em;text-transform:uppercase;opacity:.75;padding:8px 0;transition:opacity .3s}
.nav-links a::after{content:"";position:absolute;left:50%;bottom:0;width:4px;height:4px;margin-left:-2px;border-radius:50%;background:var(--accent);transform:scale(0);transition:transform .4s cubic-bezier(.3,1.6,.5,1)}
.nav-links a:hover,.nav-links a[aria-current="page"]{opacity:1}
.nav-links a:hover::after,.nav-links a[aria-current="page"]::after{transform:none}
.nav-r{display:flex;align-items:center;gap:18px;justify-content:flex-end}
.nav .theme{border-color:currentColor;opacity:.85}
.nav .theme .knob{background:rgba(201,167,123,.35)}
.nav .btn{height:46px;padding:0 22px}
.nav .burger{border-color:currentColor}
/* ---------- hero ---------- */
.hero{position:relative;height:100vh;height:100dvh;min-height:640px;overflow:hidden;color:#EEE7DB;background:#0E0D0A;isolation:isolate}
.hbg{position:absolute;inset:-6% 0 0 0;z-index:-2}
.hbg img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transform:scale(1.12);transition:opacity 1.6s ease,transform 7s linear}
.hbg img.on{opacity:1;transform:scale(1.02)}
.hero::after{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(180deg,rgba(14,13,10,.55) 0%,rgba(14,13,10,.1) 35%,rgba(14,13,10,.25) 55%,rgba(14,13,10,.88) 100%)}
.hin{position:absolute;left:0;right:0;bottom:0;padding:0 max(32px,calc((100% - 1440px)/2)) clamp(40px,6vh,72px)}
.hero .label{color:rgba(238,231,219,.75)}
.hero h1{font-size:clamp(3.6rem,9.2vw,9.6rem);margin-top:22px;max-width:1300px}
.hrow{display:flex;justify-content:space-between;align-items:end;gap:40px;margin-top:34px;flex-wrap:wrap}
.hrow p{max-width:440px;color:rgba(238,231,219,.82);font-size:1.05rem}
.hctas{display:flex;align-items:center;gap:28px;flex-wrap:wrap}
.hmeta{position:absolute;right:max(32px,calc((100% - 1440px)/2));top:50%;transform:translateY(-50%);display:flex;flex-direction:column;align-items:flex-end;gap:16px;font-size:.66rem;letter-spacing:.35em;text-transform:uppercase;color:rgba(238,231,219,.7)}
.hmeta .idx{font-family:var(--font-d);font-style:italic;font-size:1.3rem;letter-spacing:0;text-transform:none;color:#EEE7DB}
.hmeta .vbar{width:1px;height:120px;background:rgba(238,231,219,.25);position:relative;overflow:hidden}
.hmeta .vbar i{position:absolute;left:0;top:0;width:1px;height:100%;background:#C9A77B;transform:scaleY(0);transform-origin:top}
.hmeta .vbar i.run{animation:vb 6s linear forwards}
@keyframes vb{to{transform:none}}
.rating{display:flex;align-items:center;gap:14px;font-size:.78rem;letter-spacing:.08em;color:rgba(238,231,219,.8)}
.rating b{font-family:var(--font-d);font-size:2rem;font-weight:500;color:#EEE7DB}
.rating .st{color:#C9A77B;letter-spacing:3px}
/* ---------- statement (scroll-lit words) ---------- */
.statement{padding:clamp(110px,14vw,200px) 0}
.statement .stx{font-family:var(--font-d);font-weight:500;font-size:clamp(2rem,4.4vw,4.4rem);line-height:1.12;max-width:1200px}
.statement .stx .wd{color:var(--line-2);transition:color .5s}
.statement .stx .wd.lit{color:var(--ink)}
.statement .stx .wd.em{font-style:italic}
.statement .stx .wd.em.lit{color:var(--accent)}
.statement .who{display:flex;align-items:center;gap:18px;margin-top:50px}
.statement .who b{font-family:var(--font-d);font-style:italic;font-size:1.6rem}
.statement .who small{display:block;font-size:.66rem;letter-spacing:.36em;text-transform:uppercase;color:var(--ink-3);margin-top:4px}
/* ---------- section heads ---------- */
.sec{padding:clamp(90px,11vw,160px) 0}
.wrap{width:min(1440px,100% - 64px)}
.head{display:flex;justify-content:space-between;align-items:end;gap:40px;flex-wrap:wrap;margin-bottom:64px}
.head h2{font-size:clamp(3rem,6.2vw,6rem);max-width:900px;margin-top:22px}
.head p{max-width:380px;color:var(--ink-2)}
/* ---------- services: image-reveal rows ---------- */
.svlist{border-top:1px solid var(--line-2)}
.srow{position:relative;display:grid;grid-template-columns:80px 1.2fr 1fr 64px;align-items:center;gap:24px;width:100%;text-align:left;padding:38px 24px;border-bottom:1px solid var(--line-2);overflow:hidden;isolation:isolate;transition:color .6s,padding .6s cubic-bezier(.2,.8,.2,1)}
.srow .bgi{position:absolute;inset:0;z-index:-1;clip-path:inset(50% 0 50% 0);transition:clip-path .8s cubic-bezier(.7,0,.2,1)}
.srow .bgi img{width:100%;height:100%;object-fit:cover;transform:scale(1.15);transition:transform 1.4s cubic-bezier(.2,.8,.2,1)}
.srow .bgi::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(14,13,10,.85),rgba(14,13,10,.45))}
.srow .n{font-family:var(--font-d);font-style:italic;font-size:1.2rem;color:var(--ink-3);transition:color .6s}
.srow h3{font-size:clamp(2rem,3.6vw,3.4rem);transition:transform .8s cubic-bezier(.2,.8,.2,1)}
.srow p{color:var(--ink-2);font-size:.98rem;max-width:360px;transition:color .6s}
.srow .go{width:56px;height:56px;border-radius:50%;border:1px solid var(--line-2);display:grid;place-items:center;transition:transform .6s cubic-bezier(.2,.8,.2,1),background .5s,border-color .5s,color .5s}
.srow .thumb{display:none}
@media (hover:hover){
 .srow:hover{color:#EEE7DB;padding-top:56px;padding-bottom:56px}
 .srow:hover .bgi{clip-path:inset(0)}
 .srow:hover .bgi img{transform:none}
 .srow:hover h3{transform:translateX(14px)}
 .srow:hover p,.srow:hover .n{color:rgba(238,231,219,.85)}
 .srow:hover .go{background:var(--accent);border-color:var(--accent);color:var(--accent-ink);transform:rotate(-45deg)}
}
/* ---------- style explorer ---------- */
.explorer{background:var(--bg-2)}
.stabs{display:flex;gap:34px;flex-wrap:wrap;margin-bottom:40px;border-bottom:1px solid var(--line-2)}
.stab{position:relative;padding:0 0 18px;font-family:var(--font-d);font-size:1.6rem;font-weight:500;color:var(--ink-3);transition:color .4s}
.stab::after{content:"";position:absolute;left:0;right:0;bottom:-1px;height:1px;background:var(--accent);transform:scaleX(0);transform-origin:left;transition:transform .6s cubic-bezier(.7,0,.2,1)}
.stab[aria-selected="true"]{color:var(--ink)}
.stab[aria-selected="true"]::after{transform:none}
.panes{position:relative;display:grid}
.pane{grid-area:1/1;position:relative;display:grid;grid-template-columns:1.35fr .65fr;gap:0;align-items:stretch;visibility:hidden}
.pane.on{visibility:visible}
.pane .ph{position:relative;overflow:hidden;aspect-ratio:11/7.4;clip-path:inset(0 0 0 100%);transition:clip-path 1.2s cubic-bezier(.76,0,.2,1)}
.pane.on .ph{clip-path:inset(0)}
.pane .ph img{width:100%;height:100%;object-fit:cover;transform:scale(1.18);transition:transform 2.2s cubic-bezier(.2,.8,.2,1)}
.pane.on .ph img{transform:none}
.pane .card{background:var(--surface);padding:clamp(30px,3.6vw,54px);display:flex;flex-direction:column;justify-content:center;opacity:0;transform:translateY(30px);transition:opacity .8s ease .3s,transform 1s cubic-bezier(.2,.8,.2,1) .3s}
.pane.on .card{opacity:1;transform:none}
.pane h3{font-size:clamp(2.4rem,3.6vw,3.6rem)}
.pane p{color:var(--ink-2);margin-top:16px}
.pal{display:flex;gap:0;margin-top:26px}
.pal i{flex:1;height:64px;transform:scaleY(0);transform-origin:bottom;transition:transform .7s cubic-bezier(.2,.8,.2,1)}
.pane.on .pal i{transform:none}
.pane.on .pal i:nth-child(2){transition-delay:.08s}.pane.on .pal i:nth-child(3){transition-delay:.16s}.pane.on .pal i:nth-child(4){transition-delay:.24s}
.mats{list-style:none;margin-top:22px;display:grid;grid-template-columns:1fr 1fr;gap:8px 16px;font-size:.88rem;color:var(--ink-2)}
.mats li::before{content:"";display:inline-block;width:14px;height:1px;background:var(--accent);vertical-align:middle;margin-right:10px}
.pane .btn{margin-top:30px;align-self:flex-start}
/* ---------- pinned horizontal gallery ---------- */
.hs{position:relative}
.hs .sticky{position:sticky;top:0;height:100vh;height:100dvh;overflow:hidden;display:flex;flex-direction:column;justify-content:center;padding-top:70px}
.hs .top{display:flex;justify-content:space-between;align-items:end;gap:30px;margin-bottom:34px}
.hs h2{font-size:clamp(2.8rem,5.2vw,5rem);margin-top:16px}
.hprog{width:200px;height:1px;background:var(--line-2);position:relative}
.hprog i{position:absolute;left:0;top:0;height:1px;width:100%;background:var(--accent);transform:scaleX(0);transform-origin:left}
.track2{display:flex;gap:32px;padding-left:max(32px,calc((100% - 1440px)/2));will-change:transform;align-items:flex-start}
.gcard{flex:none;width:min(420px,70vw,44vh);text-align:left}
.gcard:nth-child(3n+2){width:min(560px,80vw,58vh)}
.gcard .ph{position:relative;aspect-ratio:4/5;overflow:hidden}
.gcard:nth-child(3n+2) .ph{aspect-ratio:4/3.4}
.gcard .ph img{width:100%;height:100%;object-fit:cover;transform:scale(1.04);transition:transform 1.4s cubic-bezier(.2,.8,.2,1),filter 1s}
.gcard:hover .ph img{transform:scale(1.12)}
.gcard .meta{display:flex;justify-content:space-between;align-items:baseline;margin-top:18px;gap:12px}
.gcard b{font-family:var(--font-d);font-weight:500;font-size:1.65rem}
.gcard span{font-size:.64rem;letter-spacing:.32em;text-transform:uppercase;color:var(--ink-3)}
.gend{flex:none;width:360px;padding-right:80px;align-self:center}
.gend p{font-family:var(--font-d);font-size:2.4rem;line-height:1.05;margin-bottom:26px}
/* ---------- process with swapping sticky image ---------- */
.proc .g{display:grid;grid-template-columns:1fr 1fr;gap:clamp(40px,6vw,110px)}
.proc .stick{position:sticky;top:100px;height:calc(100vh - 140px);max-height:760px}
.proc .stack{position:relative;height:100%;overflow:hidden}
.proc .stack img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;clip-path:inset(100% 0 0 0);transform:scale(1.15);transition:clip-path 1.1s cubic-bezier(.76,0,.2,1),transform 1.6s cubic-bezier(.2,.8,.2,1)}
.proc .stack img.on{clip-path:inset(0);transform:none}
.proc .stack img.past{clip-path:inset(0)}
.proc .cap{position:absolute;left:24px;bottom:22px;font-family:var(--font-d);font-style:italic;font-size:1.3rem;color:#EEE7DB;z-index:2;text-shadow:0 2px 20px rgba(0,0,0,.6)}
.proc h2{font-size:clamp(3rem,5.6vw,5.4rem);margin:22px 0 40px}
.steps{list-style:none}
.steps li{padding:46px 0;border-top:1px solid var(--line-2);opacity:.35;transition:opacity .6s}
.steps li.act{opacity:1}
.steps .k{font-family:var(--font-d);font-style:italic;font-size:1.2rem;color:var(--accent)}
.steps h3{font-size:clamp(2.2rem,3.4vw,3.2rem);margin-top:8px}
.steps p{color:var(--ink-2);margin-top:12px;max-width:460px}
/* ---------- quote slider ---------- */
.qs{text-align:center;max-width:1100px;margin:0 auto;position:relative}
.qs .qwrap{display:grid}
.qs figure{grid-area:1/1;opacity:0;transform:translateY(24px);transition:opacity .9s ease,transform 1.1s cubic-bezier(.2,.8,.2,1);visibility:hidden}
.qs figure.on{opacity:1;transform:none;visibility:visible}
.qs blockquote{font-family:var(--font-d);font-weight:500;font-size:clamp(2rem,3.8vw,3.6rem);line-height:1.15}
.qs blockquote::before{content:"“";display:block;font-size:2.4em;line-height:.5;color:var(--accent);margin-bottom:20px}
.qs cite{display:block;margin-top:30px;font-style:normal;font-size:.68rem;letter-spacing:.36em;text-transform:uppercase;color:var(--ink-3)}
.qdots{display:flex;justify-content:center;gap:12px;margin-top:40px}
.qdots button{width:44px;height:44px;display:grid;place-items:center}
.qdots button i{width:28px;height:1px;background:var(--line-2);transition:background .4s,width .4s}
.qdots button[aria-current="true"] i{background:var(--accent);width:44px}
.qs .tl{margin-top:30px}
.faq-g{display:grid;grid-template-columns:.8fr 1.2fr;gap:80px}
.faq-g h2{font-size:clamp(3rem,5.4vw,5rem);margin-top:22px}
summary{font-family:var(--font-d);font-weight:500;font-size:1.5rem}
details p{font-size:.98rem}
/* ---------- final ---------- */
.final{position:relative;height:100vh;min-height:620px;overflow:hidden;color:#EEE7DB;display:flex;flex-direction:column;justify-content:center;isolation:isolate;background:#0E0D0A}
.final .bg{position:absolute;inset:-10% 0;z-index:-2}
.final .bg img{width:100%;height:100%;object-fit:cover}
.final::after{content:"";position:absolute;inset:0;z-index:-1;background:rgba(14,13,10,.62)}
.final .big{white-space:nowrap;overflow:hidden}
.final .big div{display:inline-flex;animation:marq 34s linear infinite}
.final .big span{font-family:var(--font-d);font-weight:500;font-size:clamp(5rem,14vw,14rem);line-height:1;padding-right:.4em}
.final .big span em{font-style:italic;color:#C9A77B}
@keyframes marq{to{transform:translateX(-50%)}}
.final .row{display:flex;justify-content:space-between;align-items:center;gap:30px;flex-wrap:wrap;margin-top:40px}
.final .row p{max-width:460px;color:rgba(238,231,219,.82)}
/* ---------- inner pages ---------- */
.phero{padding:190px 0 70px}
.phero h1{font-size:clamp(4rem,11vw,11rem);margin-top:24px}
.phero .g{display:grid;grid-template-columns:1.3fr .7fr;gap:50px;align-items:end}
.phero p{color:var(--ink-2);font-size:1.05rem}
.crumb{font-size:.68rem;letter-spacing:.36em;text-transform:uppercase;color:var(--ink-3)}
.crumb a{color:var(--accent)}
.tabs{gap:30px;border-bottom:1px solid var(--line-2);margin-bottom:46px}
.tabs .tab{border:0;border-radius:0;padding:0 0 16px;min-height:0;font-family:var(--font-d);font-weight:500;font-size:1.4rem;letter-spacing:0;color:var(--ink-3);position:relative;background:none}
.tabs .tab::after{content:"";position:absolute;left:0;right:0;bottom:-1px;height:1px;background:var(--accent);transform:scaleX(0);transform-origin:left;transition:transform .6s cubic-bezier(.7,0,.2,1)}
.tabs .tab[aria-selected="true"]{background:none;color:var(--ink)}
.tabs .tab[aria-selected="true"]::after{transform:none}
.pgrid{display:grid;grid-template-columns:repeat(12,1fr);gap:clamp(18px,2.4vw,36px);row-gap:clamp(40px,5vw,80px)}
.tcard.pf{grid-column:span 4;text-align:left;display:block;width:100%}
.pf:nth-child(6n+1){grid-column:span 7}.pf:nth-child(6n+2){grid-column:span 5;margin-top:120px}
.pf:nth-child(6n+3),.pf:nth-child(6n+4),.pf:nth-child(6n+5){grid-column:span 4}
.pf:nth-child(6n+6){grid-column:3/span 8}
.pf .ph{position:relative;overflow:hidden;aspect-ratio:4/5}
.pf:nth-child(6n+1) .ph,.pf:nth-child(6n+6) .ph{aspect-ratio:16/10}
.pf .ph img{width:100%;height:100%;object-fit:cover;transform:scale(1.04);transition:transform 1.4s cubic-bezier(.2,.8,.2,1)}
.pf:hover .ph img{transform:scale(1.12)}
.pf .meta{display:flex;justify-content:space-between;align-items:baseline;margin-top:18px}
.pf b{font-family:var(--font-d);font-weight:500;font-size:1.7rem}
.pf span{font-size:.64rem;letter-spacing:.3em;text-transform:uppercase;color:var(--ink-3)}
.cg{display:grid;grid-template-columns:1.1fr .9fr;gap:clamp(30px,5vw,80px)}
.vcard h2{font-size:clamp(2.6rem,4.4vw,4rem)}
.vcard>p{color:var(--ink-2);margin-top:12px}
form.book{gap:26px 30px}
form.book label{font-size:.66rem;font-weight:400;letter-spacing:.3em;text-transform:uppercase;color:var(--ink-3)}
form.book input,form.book select,form.book textarea{font-family:var(--font-b);font-weight:300;letter-spacing:.01em;border:0;border-bottom:1px solid var(--line-2);background:transparent;padding:12px 0;font-size:16px}
form.book select{background:var(--bg)}
form.book input:focus,form.book select:focus,form.book textarea:focus{box-shadow:none;border-color:var(--accent)}
form.book .btn{margin-top:10px}
.info{border-left:1px solid var(--line-2);padding-left:clamp(24px,4vw,60px)}
.info .row i{border-radius:50%;background:none;border:1px solid var(--line-2)}
.info .row b{font-family:var(--font-d);font-size:1.3rem}
.cpic{margin-top:34px;overflow:hidden;aspect-ratio:16/10}
.cpic img{width:100%;height:100%;object-fit:cover;transition:transform 1.4s cubic-bezier(.2,.8,.2,1)}
.cpic:hover img{transform:scale(1.06)}
.map{border:0;margin-top:clamp(50px,6vw,90px)}
/* footer */
footer{padding:110px 0 36px;border-top:1px solid var(--line)}
.fg{display:grid;grid-template-columns:1.4fr 1fr 1fr 1fr;gap:30px}
footer h4{font-size:.64rem;font-weight:400;letter-spacing:.38em;text-transform:uppercase;color:var(--ink-3);margin-bottom:16px}
footer a,footer p,footer address{display:block;font-style:normal;color:var(--ink-2);font-size:.95rem;line-height:1.95}
footer a:hover{color:var(--accent)}
.fbig{font-family:var(--font-d);font-weight:500;font-size:clamp(4rem,13.5vw,15rem);line-height:.85;margin-top:80px;letter-spacing:-.02em;white-space:nowrap}
.fbig em{font-style:italic;color:var(--accent)}
.fbot{display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap;border-top:1px solid var(--line);margin-top:34px;padding-top:22px;font-size:.78rem;color:var(--ink-3)}
/* reveal tuning */
[data-reveal="clip"]{clip-path:inset(100% 0 0 0)}
[data-reveal="clip"] img{transform:scale(1.25)}
[data-reveal="clip"].in{clip-path:inset(0)}
@media (max-width:1180px){
 .nav-links{gap:22px}
 .srow{grid-template-columns:60px 1fr 1fr 56px}
}
@media (max-width:980px){
 .nav{grid-template-columns:1fr auto;}
 .nav-links,.nav .btn.hide-m{display:none}
 .burger{display:grid}
 .hmeta{display:none}
 .srow{grid-template-columns:44px 1fr 48px;padding:28px 0}
 .srow p{display:none}
 .srow .bgi{position:relative;grid-column:1/-1;grid-row:1;inset:auto;z-index:0;clip-path:none;aspect-ratio:16/9;overflow:hidden}
 .srow .bgi::after{display:none}
 .srow .bgi img{transform:none}
 .pane{grid-template-columns:1fr}
 .stabs{gap:20px;overflow-x:auto;flex-wrap:nowrap}.stab{flex:none;font-size:1.3rem}
 .hs{height:auto!important}.hs .sticky{position:relative;height:auto;padding:100px 0}
 .track2{overflow-x:auto;scroll-snap-type:x mandatory;transform:none!important;padding-right:24px;padding-bottom:8px}
 .gcard,.gcard:nth-child(3n+2){width:76vw;scroll-snap-align:start}
 .gcard:nth-child(3n+2) .ph{aspect-ratio:4/5}
 .gend{width:70vw}
 .hprog{display:none}
 .proc .g{grid-template-columns:1fr}
 .proc .stick{position:relative;top:0;height:60vh}
 .steps li{opacity:1}
 .faq-g,.cg,.phero .g{grid-template-columns:1fr;gap:30px}
 .info{border-left:0;padding-left:0}
 .pgrid{grid-template-columns:repeat(2,1fr)}
 .tcard.pf,.pf:nth-child(n){grid-column:span 1;margin-top:0}
 .pf:nth-child(3n+1){grid-column:span 2}
 .fg{grid-template-columns:1fr 1fr}
}
@media (max-width:640px){
 .wrap{width:calc(100% - 40px)}
 .nav{height:72px;padding:0 20px}.nav.solid{height:64px}
 .logo b{font-size:1.4rem}.logo small{font-size:.5rem;letter-spacing:.32em}
 .nav-r{gap:10px}
 .theme button,.theme .knob{width:30px;height:30px}[data-theme="dark"] .theme .knob{transform:translateX(30px)}
 .hero h1{font-size:clamp(3rem,14vw,4.2rem)}
 .hrow{margin-top:22px;gap:24px}
 .hin{padding:0 20px 36px}
 .statement .stx{font-size:clamp(1.8rem,8vw,2.4rem)}
 .head h2{font-size:clamp(2.6rem,12vw,3.4rem)}
 .pgrid{grid-template-columns:1fr}.pf:nth-child(n){grid-column:span 1}
 .final .big span{font-size:clamp(4rem,22vw,6rem)}
 .fg{grid-template-columns:1fr}
 .fbig{font-size:clamp(3.2rem,17vw,5rem);white-space:normal}
 .mats{grid-template-columns:1fr}
}
"""


def letters(w, cls):
    return "".join(f'<span style="--i:{i}">{c}</span>' for i, c in enumerate(w))

GALLERY = [("nook-01", "The Sunlit Lounge", "Living"), ("nook-02", "Sage &amp; Rattan", "Bedroom"), ("nook-03", "Gallery Wall", "Living"), ("nook-04", "Long-Table Dining", "Dining"), ("nook-05", "Leather &amp; Linen", "Bedroom"), ("nook-06", "The Mustard Corner", "Detail")]

STATEMENT = "We believe every corner of a home can become a *captivating* retreat. From a cosy reading nook to a grand living room, we design interiors with charisma, *bespoke* furniture and handpicked décor, so your home looks like you and lives like you."

STEPS = [("Listen", "A conversation about how you live, what you love and what isn't working, followed by a site visit.", "boho-living-nook"),
         ("Plan", "Space planning and layouts first, so every room works before we decide how it looks.", "bespoke-cabinet-detail"),
         ("Design", "Colours, materials, bespoke furniture and lighting brought together in boards you can touch.", "arched-bedroom-nook"),
         ("Build", "Renovation and execution with trusted craftspeople, managed by us with regular updates.", "curved-wood-arch"),
         ("Style", "Décor curation and styling on the final day, so you walk into a finished home.", "earthy-living-room-noida")]

QUOTES = [("She understood our taste better than we did. The living room finally feels like us.", "Homeowner · Noida"),
          ("The custom wardrobe and bed fit the room perfectly. Every single detail was thought through.", "Bedroom makeover · Noida"),
          ("Calm, organised and full of ideas. The site was handled without us chasing anyone.", "Full home · NCR")]

EXTRA = r"""
window.__extra=function(o){
 var R=o.reduce,hover=matchMedia("(hover:hover)").matches;
 /* intro: fly the name into the nav logo */
 var intro=document.querySelector(".intro"),iw=intro&&intro.querySelector(".iw"),nm=intro&&intro.querySelector(".nm"),ct=intro&&intro.querySelector(".ct");
 if(ct&&!R){var t0=performance.now();(function c(t){var p=Math.min(1,(t-t0)/2500);ct.textContent=Math.round(p*100)+"%";if(p<1)requestAnimationFrame(c)})(t0);}
 function logoIn(){document.body.classList.add("logo-in");}
 if(!intro||R)logoIn();
 if(intro&&!R){setTimeout(function(){var lb=document.querySelector(".nav .logo b");if(!lb||!nm){logoIn();return;}
  var sp=nm.querySelectorAll("span span"),f=sp[0].getBoundingClientRect(),l=sp[sp.length-1].getBoundingClientRect(),b=lb.getBoundingClientRect(),w=iw.getBoundingClientRect();
  var s=b.width/(l.right-f.left),cy=(f.top+f.bottom)/2;
  var dx=b.left-(w.left+(f.left-w.left)*s),dy=(b.top+b.height/2)-(w.top+(cy-w.top)*s);
  iw.style.transform="translate("+dx+"px,"+dy+"px) scale("+s+")";
  setTimeout(function(){logoIn();intro.classList.add("flown");},1250);},window.__CFG.introMs-20);
  setTimeout(logoIn,window.__CFG.introMs+3000);}
 /* hero slideshow */
 var sl=[].slice.call(document.querySelectorAll(".hbg img")),ix=document.querySelector(".hmeta .idx"),vb=document.querySelector(".hmeta .vbar i"),k=0;
 function go(n){sl.forEach(function(s,i){s.classList.toggle("on",i===n)});k=n;if(ix)ix.textContent="0"+(n+1)+" — 0"+sl.length;if(vb&&!R){vb.classList.remove("run");void vb.offsetWidth;vb.classList.add("run");}}
 if(sl.length){go(0);if(!R)setInterval(function(){go((k+1)%sl.length)},6000);}
 var hb=document.querySelector(".hbg"),fb=document.querySelector(".final .bg");
 function par(){if(R)return;if(hb&&document.body.classList.contains("ready")){var y=scrollY;if(y<innerHeight*1.2)hb.style.transform="translateY("+(y*.32)+"px)";}if(fb){var r=fb.parentElement.getBoundingClientRect();if(r.bottom>0&&r.top<innerHeight)fb.style.transform="translateY("+((r.top+r.height/2-innerHeight/2)*-.15)+"px)";}}
 addEventListener("scroll",par,{passive:true});
 /* statement words light up with scroll */
 var sp=document.querySelector(".statement .stx");
 if(sp){var html="";sp.textContent.trim().split(/\s+/).forEach(function(w){var em=/^\*.*\*[.,]?$/.test(w);var clean=w.replace(/\*/g,"");html+='<span class="wd'+(em?" em":"")+'">'+clean+'</span> ';});sp.innerHTML=html;var ws=[].slice.call(sp.querySelectorAll(".wd"));
  function lit(){var r=sp.getBoundingClientRect();var p=Math.min(1,Math.max(0,(innerHeight*.85-r.top)/(r.height+innerHeight*.35)));var n=R?ws.length:Math.round(p*ws.length*1.1);ws.forEach(function(w,i){w.classList.toggle("lit",i<n)});}
  addEventListener("scroll",lit,{passive:true});lit();}
 /* custom cursor */
 if(hover&&!R){var cur=document.createElement("div");cur.className="cur";cur.innerHTML='<span class="ring"><b></b></span><span class="dot"></span>';document.body.appendChild(cur);var ring=cur.querySelector(".ring"),dot=cur.querySelector(".dot"),lab=cur.querySelector("b"),mx=-100,my=-100,rx=-100,ry=-100;
  addEventListener("mousemove",function(e){mx=e.clientX;my=e.clientY;dot.style.transform="translate("+mx+"px,"+my+"px)";});
  (function loop(){rx+=(mx-rx)*.16;ry+=(my-ry)*.16;ring.style.transform="translate("+rx+"px,"+ry+"px)";requestAnimationFrame(loop)})();
  document.addEventListener("mouseover",function(e){var t=e.target.closest("[data-cursor]");if(t){lab.textContent=t.dataset.cursor;cur.classList.add("big");}else cur.classList.remove("big");});}
 /* style explorer */
 var st=[].slice.call(document.querySelectorAll(".stab")),panes=[].slice.call(document.querySelectorAll(".pane"));
 function pickS(i){st.forEach(function(t,j){t.setAttribute("aria-selected",String(j===i))});panes.forEach(function(p,j){p.classList.toggle("on",j===i)});}
 st.forEach(function(t,i){t.addEventListener("click",function(){pickS(i)});t.addEventListener("keydown",function(e){if(e.key==="ArrowRight"||e.key==="ArrowLeft"){var n=(i+(e.key==="ArrowRight"?1:-1)+st.length)%st.length;pickS(n);st[n].focus();}})});
 var pw=document.querySelector(".panes"),sx=null;if(pw){pw.addEventListener("touchstart",function(e){var X=e.touches[0].clientX;sx=(X<24||X>innerWidth-24)?null:X},{passive:true});pw.addEventListener("touchend",function(e){if(sx===null)return;var d=e.changedTouches[0].clientX-sx;if(Math.abs(d)>60){var i=st.findIndex(function(t){return t.getAttribute("aria-selected")==="true"});pickS((i+(d<0?1:-1)+st.length)%st.length);}sx=null},{passive:true});}
 /* pinned horizontal gallery */
 var hs=document.querySelector(".hs"),tr=hs&&hs.querySelector(".track2"),hp=document.querySelector(".hprog i");
 function size(){if(!hs)return;if(innerWidth<=980||R){hs.style.height="";tr.style.transform="";return;}hs.style.height=(innerHeight+tr.scrollWidth-innerWidth)+"px";}
 function move(){if(!hs||innerWidth<=980||R)return;var r=hs.getBoundingClientRect(),d=tr.scrollWidth-innerWidth,p=Math.min(1,Math.max(0,-r.top/(hs.offsetHeight-innerHeight)));tr.style.transform="translate3d("+(-d*p)+"px,0,0)";if(hp)hp.style.transform="scaleX("+p+")";}
 addEventListener("resize",function(){size();move()});addEventListener("scroll",move,{passive:true});addEventListener("hashchange",function(){setTimeout(function(){size();move()},500)});setTimeout(function(){size();move()},100);addEventListener("load",function(){size();move()});
 /* process: swap sticky image per step */
 var steps=[].slice.call(document.querySelectorAll(".steps li")),imgs=[].slice.call(document.querySelectorAll(".proc .stack img")),cap=document.querySelector(".proc .cap");
 function act(i){steps.forEach(function(s,j){s.classList.toggle("act",j===i)});imgs.forEach(function(m,j){m.classList.toggle("on",j===i);m.classList.toggle("past",j<i)});if(cap)cap.textContent="0"+(i+1)+" · "+steps[i].querySelector("h3").textContent;}
 if(steps.length){act(0);var sio=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting)act(steps.indexOf(e.target))})},{rootMargin:"-45% 0px -45% 0px"});steps.forEach(function(s){sio.observe(s)});}
 /* quotes */
 var qf=[].slice.call(document.querySelectorAll(".qs figure")),qd=[].slice.call(document.querySelectorAll(".qdots button")),qk=0,qt;
 function q(n){qf.forEach(function(f,i){f.classList.toggle("on",i===n)});qd.forEach(function(d,i){d.setAttribute("aria-current",String(i===n))});qk=n;}
 function qauto(){clearInterval(qt);if(!R)qt=setInterval(function(){q((qk+1)%qf.length)},6500);}
 qd.forEach(function(d,i){d.addEventListener("click",function(){q(i);qauto()})});if(qf.length){q(0);qauto();}
};
"""

def build():
    nav = f'''<nav class="nav" aria-label="Main">
<a href="#home" class="logo" aria-label="Nirvaana Nook home"><b>Nirvaana <em>Nook</em></b><small>by Kanika Gulati</small></a>
<div class="nav-links"><a href="#home" data-nav="home">Home</a><a href="#services-list">Services</a><a href="#work" data-nav="services">Work</a><a href="#contact" data-nav="visit">Contact</a></div>
<div class="nav-r">{THEME_SWITCH}<a class="btn btn-primary hide-m" data-wa href="#contact">Enquire <span class="arr">→</span></a><button class="burger" type="button" aria-label="Open menu" aria-expanded="false"><span></span></button></div>
</nav>'''
    mmenu = '<a class="ml" href="#home">Home</a><a class="ml" href="#services-list">Services</a><a class="ml" href="#styles">Find your style</a><a class="ml" href="#work">Work</a><a class="ml" href="#contact">Contact</a><a class="btn btn-primary" data-wa href="#contact">Book a Consultation <span class="arr">→</span></a>'
    intro = f'<div class="intro" aria-hidden="true"><div class="iw"><div class="nm"><span class="w w1">{letters("Nirvaana","")}</span><span class="w w2">{letters("Nook","")}</span></div><i class="ln"></i><div class="by">by Kanika Gulati</div></div><span class="tagx">Interior design studio · Noida</span><span class="ct">0%</span></div>'
    srows = "".join(f'<button type="button" class="srow" data-sheet="{k}" data-reveal><span class="bgi"><img src="img/{img}.webp" width="640" height="480" alt="{t} by Nirvaana Nook, Noida" loading="lazy" decoding="async"></span><span class="n">0{i+1}</span><h3>{t}</h3><p>{d}</p><span class="go" aria-hidden="true">→</span></button>' for i, (k, t, d, img) in enumerate(SERVICES))
    stabs = "".join(f'<button type="button" class="stab" role="tab" aria-selected="{"true" if i==0 else "false"}">{t.replace("<em>","").replace("</em>","")}</button>' for i, (k, t, d, pal, mats, img) in enumerate(STYLES))
    panes = ""
    for i, (k, t, d, pal, mats, img) in enumerate(STYLES):
        plain = t.replace("<em>", "").replace("</em>", "")
        sw = "".join(f'<i style="background:{c}"></i>' for c in pal)
        ml = "".join(f"<li>{m}</li>" for m in mats)
        panes += f'<div class="pane{" on" if i==0 else ""}" role="tabpanel"><div class="ph" data-cursor="Explore"><img src="img/{img}.webp" width="1100" height="800" alt="{plain} interior style by Nirvaana Nook" loading="lazy" decoding="async"></div><div class="card"><h3>{t}</h3><p>{d}</p><div class="pal">{sw}</div><ul class="mats">{ml}</ul><a class="btn btn-ghost" data-wa data-wa-for="a {plain} home" href="#contact">I love this style <span class="arr">→</span></a></div></div>'
    gal = "".join(f'<button type="button" class="gcard" data-sheet="{img}" data-cursor="View"><div class="ph"><img src="img/{img}.webp" width="700" height="875" alt="{t} interior by Nirvaana Nook" loading="lazy" decoding="async"></div><div class="meta"><b>{t}</b><span>{r}</span></div></button>' for img, t, r in GALLERY)
    stack = "".join(f'<img src="img/{img}.webp" width="800" height="1000" alt="{t} stage of an interior project" loading="lazy" decoding="async">' for t, d, img in STEPS)
    steps = "".join(f'<li><span class="k">Step 0{i+1}</span><h3>{t}</h3><p>{d}</p></li>' for i, (t, d, img) in enumerate(STEPS))
    quotes = "".join(f'<figure><blockquote>{q}</blockquote><cite>{c}</cite></figure>' for q, c in QUOTES)
    dots = "".join(f'<button type="button" aria-label="Show quote {i+1}"><i></i></button>' for i in range(len(QUOTES)))
    home = f'''
<section class="hero" id="home" aria-labelledby="h1">
 <div class="hbg"><img class="on" src="img/hero-earthy-living-noida.webp" width="1920" height="1080" alt="Earthy living room designed by Nirvaana Nook, Noida" fetchpriority="high"><img src="img/hero-arched-bedroom.webp" width="1920" height="1080" alt="Warm arched bedroom nook" loading="lazy"><img src="img/hero-boho-living.webp" width="1920" height="1080" alt="Boho living room with rattan pendants" loading="lazy"></div>
 <div class="hmeta" aria-hidden="true"><span class="idx">01 — 03</span><span class="vbar"><i></i></span><span>Scroll</span></div>
 <div class="hin">
  <p class="label"><i></i>Interior design studio · Noida</p>
  <h1 id="h1" data-split>Where every nook speaks <em>bold.</em></h1>
  <div class="hrow">
   <p>Nirvaana Nook is an interior design studio in Noida by Kanika Gulati: elegant interiors, bespoke furniture and handpicked décor for homes with personality.</p>
   <div class="hctas"><a class="btn btn-primary" data-wa href="#contact">Book a Consultation <span class="arr">→</span></a><a class="rating" href="{MAPQ}" target="_blank" rel="noopener"><b>5.0</b><span><span class="st">★★★★★</span><br>28 Google reviews</span></a></div>
  </div>
 </div>
</section>
<section class="statement" id="about" aria-label="About Nirvaana Nook">
 <div class="wrap"><p class="label" style="margin-bottom:40px"><i></i>The studio</p><p class="stx">{STATEMENT}</p>
 <div class="who"><div><b>Kanika Gulati</b><small>Founder &amp; principal designer</small></div></div></div>
</section>
<section class="sec" id="services-list" aria-labelledby="sv-h" style="padding-top:0">
 <div class="wrap">
  <div class="head"><div><p class="label"><i></i>Services</p><h2 id="sv-h" data-split>Crafting nooks of <em>perfection.</em></h2></div><p data-reveal>Six ways we help, from a single colour decision to a complete home. Hover to preview, tap for what's included.</p></div>
  <div class="svlist">{srows}</div>
 </div>
</section>
<section class="sec explorer" id="styles" aria-labelledby="ex-h">
 <div class="wrap">
  <div class="head"><div><p class="label"><i></i>Find your style</p><h2 id="ex-h" data-split>Which nook sounds like <em>you?</em></h2></div><p data-reveal>Five looks we love. Choose one and we'll start your consultation from there.</p></div>
  <div class="stabs" role="tablist" aria-label="Interior styles">{stabs}</div>
  <div class="panes">{panes}</div>
 </div>
</section>
<section class="hs" id="nooks" aria-labelledby="hs-h">
 <div class="sticky">
  <div class="wrap top"><div><p class="label"><i></i>Selected nooks</p><h2 id="hs-h" data-split>Rooms that feel <em>lived in.</em></h2></div><span class="hprog" aria-hidden="true"><i></i></span></div>
  <div class="track2">{gal}<div class="gend"><p>Many more nooks in the portfolio.</p><a class="btn btn-ghost" href="#work">See all work <span class="arr">→</span></a></div></div>
 </div>
</section>
<section class="sec proc" id="process" aria-labelledby="pr-h">
 <div class="wrap g">
  <div class="stick"><div class="stack">{stack}<span class="cap"></span></div></div>
  <div><p class="label"><i></i>How we work</p><h2 id="pr-h" data-split>From first chai to final <em>cushion.</em></h2><ol class="steps">{steps}</ol></div>
 </div>
</section>
<section class="sec" id="words" aria-label="Client words" style="padding-top:0">
 <div class="wrap"><div class="qs"><p class="label" style="justify-content:center;margin-bottom:40px"><i></i>Kind words</p><div class="qwrap">{quotes}</div><div class="qdots">{dots}</div><a class="tl" href="{MAPQ}" target="_blank" rel="noopener"><span>Read all 28 reviews on Google</span> →</a></div></div>
</section>
<section class="sec" id="faq" aria-labelledby="fq-h" style="padding-top:0">
 <div class="wrap faq-g"><div><p class="label"><i></i>Questions</p><h2 id="fq-h" data-split>Before we <em>begin.</em></h2></div><div data-reveal>{faq_html(FAQ)}</div></div>
</section>'''
    pcards = "".join(f'<button type="button" class="tcard pf" data-cat="{c}" data-sheet="{img}" data-cursor="View" data-reveal><div class="ph"><img src="img/{img}.webp" width="700" height="875" alt="{t} by Nirvaana Nook interior design, Noida" loading="lazy" decoding="async"></div><div class="meta"><b>{t}</b><span>{r}</span></div></button>' for c, img, t, r, w in PORT)
    work = f'''
<section class="phero" id="work" aria-labelledby="wk-h">
 <div class="wrap g"><div><p class="crumb"><a href="#home">Home</a> — Work</p><h1 id="wk-h" data-split>Our <em>nooks.</em></h1></div><p data-reveal>Living rooms, bedrooms, dining spaces and the small corners in between. Open any room for the palette and the story behind it.</p></div>
</section>
<section class="sec" id="gallery" aria-labelledby="gl-h" style="padding-top:10px">
 <div class="wrap">
  <h2 id="gl-h" class="label" style="margin-bottom:28px"><i></i>Filter by room</h2>
  <div class="tabs" role="tablist" aria-label="Filter rooms"><button class="tab" role="tab" aria-selected="true" data-filter="all">All</button><button class="tab" role="tab" aria-selected="false" data-filter="living">Living</button><button class="tab" role="tab" aria-selected="false" data-filter="bedroom">Bedroom</button><button class="tab" role="tab" aria-selected="false" data-filter="dining">Dining</button><button class="tab" role="tab" aria-selected="false" data-filter="detail">Details</button></div>
  <div class="pgrid" data-panels>{pcards}</div>
 </div>
</section>'''
    contact = f'''
<section class="phero" id="contact" aria-labelledby="ct-h">
 <div class="wrap g"><div><p class="crumb"><a href="#home">Home</a> — Contact</p><h1 id="ct-h" data-split>Let's talk <em>nooks.</em></h1></div><p data-reveal>Tell us about your space. The form opens WhatsApp with your details ready, and we'll reply to set up a consultation.</p></div>
</section>
<section class="sec" id="book" aria-labelledby="bk-h" style="padding-top:10px">
 <div class="wrap">
  <div class="cg">
   <div class="vcard" data-reveal><h2 id="bk-h">Book a <em>consultation</em></h2><p>Share a little about your home and we'll come prepared.</p>
   {book_form({"options":["Full home interior","Living room","Bedroom","Kitchen / dining","Colour consultation","Bespoke furniture","Décor curation","Renovation","Office / commercial"],"cta":"Send enquiry","opt_label":"Looking for","name_label":"Your name","extra_field":'<label>Property &amp; size<input name="prop" data-extra="Property" placeholder="e.g. 3BHK, Sector 150"></label>',"note_ph":"e.g. We love warm, earthy tones and need more storage"})}</div>
   <div class="info" data-reveal style="transition-delay:.1s">
    <div class="row"><i aria-hidden="true">{ICON["pin"]}</i><div><b>Studio</b><address>Noida, Uttar Pradesh</address><span><a href="{MAPQ}" target="_blank" rel="noopener">Open in Google Maps</a></span></div></div>
    <div class="row"><i aria-hidden="true">{ICON["phone"]}</i><div><b>Call or WhatsApp</b><span><a href="tel:+916397988191">+91 63979 88191</a></span></div></div>
    <div class="row"><i aria-hidden="true">{ICON["clock"]}</i><div style="flex:1"><b>Hours</b><table class="hours"><tr><td>Monday – Saturday</td><td>10 am – 7 pm</td></tr><tr><td>Site visits</td><td>By appointment</td></tr></table></div></div>
    <div class="cpic" data-cursor="Hello"><img src="img/design-consultation-swatches.webp" width="1600" height="900" alt="Interior designer choosing material samples" loading="lazy" decoding="async"></div>
   </div>
  </div>
  <div class="map" data-reveal><iframe title="Map to Nirvaana Nook by Kanika Gulati, Noida" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://maps.google.com/maps?q=Nirvaana%20Nook%20by%20Kanika%20Gulati%20Noida&amp;z=13&amp;output=embed"></iframe></div>
 </div>
</section>'''
    final = '''<section class="final" aria-labelledby="fn-h"><div class="bg"><img src="img/arched-window-living.webp" width="1600" height="900" alt="" loading="lazy" decoding="async"></div><h2 id="fn-h" class="big"><div><span>Let's design your <em>nook</em> —</span><span>Let's design your <em>nook</em> —</span></div></h2><div class="wrap row"><p>One conversation is all it takes to begin. Tell us about your space and we'll take it from there.</p><a class="btn btn-primary" data-wa href="#contact">Book a Consultation <span class="arr">→</span></a></div></section>'''
    footer = f'''<footer><div class="wrap"><div class="fg"><div><h4>Nirvaana Nook</h4><p>Interior design studio in Noida by Kanika Gulati: colour consultation, bespoke design, décor curation, space planning, renovation and project management.</p></div><div><h4>Explore</h4><a href="#services-list">Services</a><a href="#styles">Find your style</a><a href="#work">Work</a><a href="#contact">Contact</a></div><div><h4>Studio</h4><address>Noida, Uttar Pradesh</address><a href="{MAPQ}" target="_blank" rel="noopener">Google Maps &amp; reviews</a></div><div><h4>Contact</h4><a href="tel:+916397988191">+91 63979 88191</a><p>Mon–Sat 10–7</p></div></div><p class="fbig">Nirvaana <em>Nook</em></p><div class="fbot"><span>© 2026 {BRAND}, Noida</span><span>Website by make4yu</span></div></div></footer>'''
    schema = [{"@context":"https://schema.org","@type":"ProfessionalService","name":BRAND,"alternateName":"Nirvaana Nook","url":"https://YOURDOMAIN/","image":"https://YOURDOMAIN/og.jpg","logo":"https://YOURDOMAIN/og.jpg","description":"Interior design studio in Noida founded by Kanika Gulati: colour consultation, bespoke design, décor curation, space planning, renovation and project management.","telephone":"+91-63979-88191","founder":{"@type":"Person","name":"Kanika Gulati"},"address":{"@type":"PostalAddress","addressLocality":"Noida","addressRegion":"Uttar Pradesh","addressCountry":"IN"},"hasMap":MAPQ,"areaServed":["Noida","Greater Noida","Delhi NCR"],"hasOfferCatalog":{"@type":"OfferCatalog","name":"Interior design services","itemListElement":[{"@type":"Offer","itemOffered":{"@type":"Service","name":s[1]}} for s in SERVICES]}},
              {"@context":"https://schema.org","@type":"WebSite","name":"Nirvaana Nook","url":"https://YOURDOMAIN/"}, faq_schema(FAQ)]
    cfg = dict(brand=BRAND, key="nnook2-theme", default_theme="dark", tc_light="#F3EEE6", tc_dark="#11100D", intro_ms=2900, ready_delay=1100, remove_after=1800,
               greet="Hi Nirvaana Nook! I'd like to book a design consultation", opt_label="Looking for",
               desc="Nirvaana Nook by Kanika Gulati is an interior design studio in Noida for bespoke furniture, décor, colour and space planning. Book a consultation.",
               titles={"home":"Interior Designer in Noida | Nirvaana Nook by Kanika Gulati","services":"Interior Design Portfolio, Noida | Nirvaana Nook","visit":"Book an Interior Design Consultation | Nirvaana Nook"},
               favicon=FAV, fonts="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&family=Jost:wght@300;400;500&display=swap",
               schema=schema, tokens=TOKENS, css=CSS, intro=intro, nav=nav, mmenu=mmenu, views={"home":home,"services":work,"visit":contact}, final=final, footer=footer, sheets=SHEETS, cta="Book a Consultation", extra_js=EXTRA)
    return page(cfg)

if __name__ == "__main__":
    # usage: python <this file> <image folder with the .webp files> <output.html>
    imgdir, out = sys.argv[1], sys.argv[2]
    h = embed(build(), imgdir)
    open(out, "w").write(h)
    print(len(h)//1024, "KB ->", out)
