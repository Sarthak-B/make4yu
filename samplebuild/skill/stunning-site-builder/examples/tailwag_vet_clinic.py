import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
from site_engine import *

BRAND = "Tailwag Vet Care & Pet Clinic"
HEART = "M32 55C20 47 14 41 14 34c0-6 5-9.5 9.5-9.5 3.5 0 6.5 2 8.5 5 2-3 5-5 8.5-5 4.5 0 9.5 3.5 9.5 9.5 0 7-6 13-18 21z"
TOES = [(13.5, 22, -20), (24.5, 12.5, -6), (39.5, 12.5, 6), (50.5, 22, 20)]

def mark(cls=""):
    toes = "".join(f'<ellipse class="toe toe{i}" cx="{x}" cy="{y}" rx="5.6" ry="7.2" transform="rotate({r} {x} {y})"/>' for i, (x, y, r) in enumerate(TOES))
    return f'<svg class="pmark {cls}" viewBox="0 0 64 64" aria-hidden="true">{toes}<path class="pad" d="{HEART}"/></svg>'

FAV = ("data:image/svg+xml," + "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='16' fill='#FFB020'/>" + "".join(f"<ellipse cx='{x}' cy='{y}' rx='5.6' ry='7.2' transform='rotate({r} {x} {y})' fill='#1F1A3D'/>" for x, y, r in TOES) + f"<path d='{HEART}' fill='#FF6B4A' stroke='#1F1A3D' stroke-width='3'/></svg>").replace("<", "%3C").replace(">", "%3E").replace("#", "%23")

TOKENS = """
:root,[data-theme="light"]{
 --bg:#FFF7EA;--bg-2:#FFEFD6;--surface:#FFFFFF;--surface-2:#FFFBF4;
 --ink:#1F1A3D;--ink-2:#4D4870;--ink-3:#77729A;--line:rgba(31,26,61,.12);--line-2:rgba(31,26,61,.22);--edge:#1F1A3D;
 --accent:#FFB020;--accent-ink:#1F1A3D;--tomato:#FF6B4A;--mint:#3CCB9F;--sky:#8CCBFF;--lilac:#CDBEFF;--tint:rgba(255,176,32,.2);
 --wipe:#FFB020;--radius:26px;--radius-sm:14px;--hard:4px 4px 0 var(--edge);--shadow:0 26px 50px -30px rgba(31,26,61,.45);
 --font-d:"Fredoka",system-ui,sans-serif;--font-b:"Nunito",system-ui,sans-serif;color-scheme:light}
[data-theme="dark"]{
 --bg:#141128;--bg-2:#1B1736;--surface:#231E46;--surface-2:#29234F;
 --ink:#FFF4E2;--ink-2:#D2CBEC;--ink-3:#A09AC4;--line:rgba(255,244,226,.12);--line-2:rgba(255,244,226,.22);--edge:#0A0818;
 --accent:#FFC048;--accent-ink:#1F1A3D;--tomato:#FF7A5C;--mint:#4FE0B5;--sky:#7FBFF5;--lilac:#A994FF;--tint:rgba(255,192,72,.16);
 --wipe:#FF6B4A;--hard:4px 4px 0 #000;--shadow:0 26px 50px -30px rgba(0,0,0,.8);color-scheme:dark}
"""

CSS = r"""
main{overflow-x:clip}
h1,h2,h3{font-family:var(--font-d);font-weight:600;letter-spacing:-.02em;line-height:1}
.stk{display:inline-block;background:var(--accent);color:var(--accent-ink);padding:0 .18em .04em;border-radius:.22em;border:3px solid var(--edge);box-shadow:var(--hard);transform:rotate(-3deg);transition:transform .5s cubic-bezier(.3,1.8,.5,1)}
.stk.t{background:var(--tomato);color:#fff}.stk.m{background:var(--mint)}.stk.l{background:var(--lilac)}
h1:hover .stk,h2:hover .stk{transform:rotate(2deg) scale(1.04)}
.eyebrow{display:inline-flex;align-items:center;gap:8px;font-weight:800;font-size:.82rem;letter-spacing:.04em;padding:8px 14px;border-radius:999px;background:var(--surface);border:2px solid var(--edge);color:var(--ink)}
.eyebrow::before{content:"";width:10px;height:10px;border-radius:50%;background:var(--tomato)}
.btn{display:inline-flex;align-items:center;gap:12px;height:56px;padding:0 8px 0 24px;border-radius:16px;font-weight:800;font-size:1rem;border:2.5px solid var(--edge);box-shadow:var(--hard);transition:transform .2s,box-shadow .2s}
.btn .arr{width:38px;height:38px;border-radius:11px;display:grid;place-items:center;background:var(--edge);color:#fff}
.btn:hover{transform:translate(-2px,-2px);box-shadow:6px 6px 0 var(--edge)}
.btn:active{transform:translate(3px,3px);box-shadow:1px 1px 0 var(--edge)}
.btn-primary{background:var(--accent);color:var(--accent-ink)}
.btn-soft{background:var(--surface);color:var(--ink);padding:0 24px}
/* intro: paw steps + wavy slide */
.intro{inset:0 0 auto 0;height:calc(100vh + 90px);height:calc(100dvh + 90px);display:block;background:transparent;transition:transform 1.15s cubic-bezier(.7,0,.25,1)}
.intro .bgc{position:absolute;left:0;right:0;top:0;height:calc(100% - 90px);background:#FFB020}
.intro .wave{position:absolute;left:0;bottom:0;width:100%;height:91px;color:#FFB020}
.intro.gone{transform:translateY(-100%)}
.intro .steps{position:absolute;inset:0 0 90px 0;pointer-events:none}
.intro .steps i{position:absolute;width:34px;height:34px;opacity:0;animation:step .5s cubic-bezier(.3,1.6,.5,1) forwards}
.intro .steps i svg{width:100%;height:100%;fill:#1F1A3D;opacity:.18}
@keyframes step{from{opacity:0;transform:scale(.3) rotate(var(--r))}to{opacity:1;transform:scale(1) rotate(var(--r))}}
.intro .mk{position:absolute;left:0;right:0;top:0;height:calc(100% - 90px);display:flex;flex-direction:column;align-items:center;justify-content:center;color:#1F1A3D}
.pmark .toe{fill:var(--edge)}
[data-theme="dark"] .logo .pmark .toe,[data-theme="dark"] .fbig .pmark .toe{fill:var(--accent)}
[data-theme="dark"] .logo .pmark .pad{stroke:var(--accent)}
.pmark .pad{fill:var(--tomato);stroke:var(--edge);stroke-width:3;stroke-linejoin:round}
.intro .pmark{width:140px;height:140px;overflow:visible}
.intro .pmark .toe{fill:#1F1A3D;transform-box:fill-box;transform-origin:center;animation:toe .55s cubic-bezier(.3,1.8,.5,1) both}
.intro .toe0{animation-delay:.9s}.intro .toe1{animation-delay:1s}.intro .toe2{animation-delay:1.1s}.intro .toe3{animation-delay:1.2s}
@keyframes toe{from{transform:scale(0) translateY(10px)}to{transform:none}}
.intro .pmark .pad{fill:#FF6B4A;stroke:#1F1A3D;transform-box:fill-box;transform-origin:center 80%;animation:padDrop .6s cubic-bezier(.3,1.5,.5,1) .55s both,beat .9s ease-in-out 1.45s 2}
@keyframes padDrop{from{transform:translateY(-120px) scale(.6);opacity:0}to{transform:none;opacity:1}}
@keyframes beat{0%,100%{transform:scale(1)}30%{transform:scale(1.14)}60%{transform:scale(.97)}}
.intro .wd{margin-top:12px;text-align:center}
.intro .wd b{display:inline-flex;font-family:var(--font-d);font-weight:700;font-size:clamp(3.2rem,9vw,5.6rem);letter-spacing:-.02em;line-height:1}
.intro .wd b span{display:inline-block;opacity:0;animation:jelly .8s cubic-bezier(.3,1.7,.5,1) forwards;animation-delay:calc(1.3s + var(--i)*.06s)}
@keyframes jelly{0%{opacity:0;transform:translateY(60px) scale(.4,1.4)}60%{opacity:1;transform:translateY(-8px) scale(1.15,.85)}100%{opacity:1;transform:none}}
.intro .wd .by{display:block;margin-top:14px;font-style:normal;font-weight:700;font-size:1.05rem;letter-spacing:.02em;opacity:0;transform:translateY(14px);animation:byin .6s cubic-bezier(.3,1.6,.5,1) 2.3s forwards}
.intro .wd .by span img{width:30px;height:30px;flex:none;border-radius:50%;border:2px solid #1F1A3D;object-fit:cover;margin-left:-4px}
.intro .wd .by span{display:inline-flex!important;align-items:center;gap:8px;white-space:nowrap;vertical-align:middle;padding:4px 12px 4px 6px!important}
.intro .wd .by span{font-family:var(--font-d);font-size:1.35rem;color:#FFF4E2;background:#FF6B4A;border:2px solid #1F1A3D;border-radius:12px;padding:2px 10px;margin-left:4px;box-shadow:3px 3px 0 #1F1A3D;display:inline-block;transform:rotate(2deg)}
@keyframes byin{to{opacity:1;transform:none}}
.intro .wd small{display:inline-block;margin-top:14px;padding:8px 16px;border-radius:999px;background:#1F1A3D;color:#FFF4E2;font-weight:800;font-size:.8rem;letter-spacing:.08em;text-transform:uppercase;opacity:0;transform:rotate(-3deg) scale(.6);animation:tag .6s cubic-bezier(.3,1.8,.5,1) 2s forwards}
@keyframes tag{to{opacity:1;transform:rotate(-3deg)}}
body.pre .view.active .hero .blobimg{transform:scale(.7) rotate(-8deg);opacity:0}
.view.active .hero .blobimg{transition:transform 1.1s cubic-bezier(.3,1.5,.5,1) .3s,opacity .6s ease .3s}
/* nav */
.nav{position:fixed;top:16px;left:50%;transform:translateX(-50%);z-index:200;width:min(1340px,100% - 32px);display:flex;align-items:center;gap:20px;padding:10px 10px 10px 16px;border-radius:22px;background:var(--surface);border:2.5px solid var(--edge);box-shadow:var(--hard);transition:top .3s}
.nav.solid{top:10px}
.logo{display:flex;align-items:center;gap:10px;white-space:nowrap}
.logo .pmark{width:44px;height:44px;overflow:visible}
.logo b{display:block;font-family:var(--font-d);font-weight:700;font-size:1.6rem;line-height:.9;letter-spacing:-.02em}
.logo small{display:block;font-size:.66rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--ink-3);margin-top:3px}
.logo .toe{transform-box:fill-box;transform-origin:center}
body.ready .logo .toe{animation:toe .5s cubic-bezier(.3,1.8,.5,1) both}
body.ready .logo .toe1{animation-delay:.08s}body.ready .logo .toe2{animation-delay:.16s}body.ready .logo .toe3{animation-delay:.24s}
.logo .pad{transform-box:fill-box;transform-origin:center 80%}
.logo:hover .pad{animation:beat .8s ease-in-out 2}
.logo:hover .toe{animation:wiggle .5s ease-in-out}
@keyframes wiggle{50%{transform:rotate(14deg) translateY(-2px)}}
.nav-links{display:flex;gap:4px;margin-left:auto}
.nav-links a{padding:10px 16px;border-radius:12px;font-weight:800;font-size:.95rem;color:var(--ink-2);border:2px solid transparent;transition:background .25s,border-color .25s,color .25s,transform .25s}
.nav-links a:hover{background:var(--tint);color:var(--ink)}
.nav-links a[aria-current="page"]{background:var(--accent);color:var(--accent-ink);border-color:var(--edge);transform:rotate(-2deg)}
.nav-r{display:flex;align-items:center;gap:8px}
.nav .btn{height:48px}
.theme{border:2px solid var(--edge)}
.burger{border:2px solid var(--edge);border-radius:12px}
/* hero */
.hero{position:relative;padding:140px 0 70px;overflow:hidden;isolation:isolate}
.hero::before{content:"";position:absolute;inset:0;z-index:-2;background-image:radial-gradient(var(--line-2) 1.5px,transparent 1.6px);background-size:26px 26px;opacity:.6}
.hero .g{display:grid;grid-template-columns:1.05fr .95fr;gap:clamp(30px,5vw,70px);align-items:center}
.hero h1{font-size:clamp(3.4rem,7.4vw,7rem);margin-top:22px}
.hero .sub{font-size:1.15rem;color:var(--ink-2);max-width:520px;margin-top:24px}
.hero .ctas{display:flex;gap:14px;margin-top:34px;flex-wrap:wrap}
.pets{display:flex;align-items:center;gap:14px;margin-top:36px}
.pets .avs{display:flex}
.pets .avs img{width:48px;height:48px;border-radius:50%;object-fit:cover;border:2.5px solid var(--edge);margin-left:-12px}
.pets .avs img:first-child{margin-left:0}
.pets b{font-family:var(--font-d);font-size:1.5rem;display:block;line-height:1}
.pets small{color:var(--ink-3);font-weight:700}
.vis{position:relative}
.blobimg{position:relative;aspect-ratio:1/1.08;border:3px solid var(--edge);box-shadow:8px 8px 0 var(--edge);overflow:hidden;border-radius:58% 42% 48% 52% / 52% 46% 54% 48%;animation:morph 10s ease-in-out infinite;background:var(--tomato)}
@keyframes morph{50%{border-radius:44% 56% 56% 44% / 46% 58% 42% 54%}}
.blobimg img{width:100%;height:100%;object-fit:cover}
.sticker{position:absolute;display:flex;align-items:center;gap:8px;padding:10px 16px;border-radius:16px;border:2.5px solid var(--edge);box-shadow:var(--hard);font-weight:800;font-size:.95rem;color:#1F1A3D;animation:bob 5s ease-in-out infinite}
.sticker svg{width:20px;height:20px}
.s1{top:6%;left:-6%;background:var(--mint);transform:rotate(-6deg)}
.s2{top:42%;right:-6%;background:var(--lilac);transform:rotate(5deg);animation-delay:-2s}
.s3{bottom:6%;left:4%;background:var(--surface);color:var(--ink);transform:rotate(-3deg);animation-delay:-3.5s}
@keyframes bob{50%{translate:0 -10px}}
.trail{position:absolute;right:-30px;bottom:-40px;width:200px;height:120px;opacity:.5;z-index:-1}
.trail i{position:absolute;width:26px;height:26px}
.trail svg{fill:var(--ink)}
/* band */
.band{background:var(--ink);color:var(--bg);transform:rotate(-1.5deg);margin:20px -20px;padding:20px 0;overflow:hidden;white-space:nowrap;border-block:3px solid var(--edge)}
.band .track{display:inline-flex;animation:marq 26s linear infinite}
.band span{font-family:var(--font-d);font-weight:600;font-size:clamp(1.5rem,2.6vw,2.2rem);padding-right:36px;display:inline-flex;align-items:center;gap:36px}
.band span::after{content:"";width:28px;height:28px;background:var(--accent);-webkit-mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Cellipse cx='13.5' cy='22' rx='5.6' ry='7.2'/%3E%3Cellipse cx='24.5' cy='12.5' rx='5.6' ry='7.2'/%3E%3Cellipse cx='39.5' cy='12.5' rx='5.6' ry='7.2'/%3E%3Cellipse cx='50.5' cy='22' rx='5.6' ry='7.2'/%3E%3Cpath d='M32 55C20 47 14 41 14 34c0-6 5-9.5 9.5-9.5 3.5 0 6.5 2 8.5 5 2-3 5-5 8.5-5 4.5 0 9.5 3.5 9.5 9.5 0 7-6 13-18 21z'/%3E%3C/svg%3E") center/contain no-repeat;mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Cellipse cx='13.5' cy='22' rx='5.6' ry='7.2'/%3E%3Cellipse cx='24.5' cy='12.5' rx='5.6' ry='7.2'/%3E%3Cellipse cx='39.5' cy='12.5' rx='5.6' ry='7.2'/%3E%3Cellipse cx='50.5' cy='22' rx='5.6' ry='7.2'/%3E%3Cpath d='M32 55C20 47 14 41 14 34c0-6 5-9.5 9.5-9.5 3.5 0 6.5 2 8.5 5 2-3 5-5 8.5-5 4.5 0 9.5 3.5 9.5 9.5 0 7-6 13-18 21z'/%3E%3C/svg%3E") center/contain no-repeat}
@keyframes marq{to{transform:translateX(-50%)}}
.sec{padding:clamp(80px,10vw,130px) 0}
.head{display:flex;justify-content:space-between;align-items:end;gap:30px;flex-wrap:wrap;margin-bottom:46px}
.head h2{font-size:clamp(2.6rem,5.4vw,4.8rem);max-width:760px;margin-top:18px}
.head p{max-width:400px;color:var(--ink-2);font-weight:600}
/* service cards */
.svc{display:grid;grid-template-columns:repeat(3,1fr);gap:24px}
.sv{text-align:left;width:100%;background:var(--surface);border:2.5px solid var(--edge);border-radius:var(--radius);box-shadow:var(--hard);overflow:hidden;display:flex;flex-direction:column;transition:transform .3s cubic-bezier(.3,1.6,.5,1),box-shadow .3s}
.sv:hover{transform:translate(-3px,-3px) rotate(-.6deg);box-shadow:8px 8px 0 var(--edge)}
.sv .ph{aspect-ratio:4/3;overflow:hidden;border-bottom:2.5px solid var(--edge);position:relative}
.sv .ph img{width:100%;height:100%;object-fit:cover;transition:transform .9s cubic-bezier(.2,.8,.2,1)}
.sv:hover .ph img{transform:scale(1.07)}
.sv .tag{position:absolute;left:14px;top:14px;padding:6px 12px;border-radius:10px;border:2px solid var(--edge);font-weight:800;font-size:.78rem;color:#1F1A3D}
.sv .body{padding:20px 22px 22px;display:flex;flex-direction:column;gap:8px;flex:1}
.sv h3{font-size:1.5rem}
.sv p{color:var(--ink-2);font-size:.95rem;flex:1}
.sv .row{display:flex;justify-content:space-between;align-items:center;margin-top:8px}
.sv .row b{font-family:var(--font-d);font-size:1.3rem}
.sv .go{width:40px;height:40px;border-radius:12px;background:var(--accent);border:2px solid var(--edge);display:grid;place-items:center;font-weight:800;color:#1F1A3D;transition:transform .3s}
.sv:hover .go{transform:rotate(-45deg)}
/* cats */
.cats{display:grid;grid-template-columns:.95fr 1.05fr;gap:clamp(30px,5vw,80px);align-items:center}
.catph{position:relative;background:var(--lilac);border:3px solid var(--edge);border-radius:48px;padding:20px;box-shadow:8px 8px 0 var(--edge);transform:rotate(-2deg)}
.catph img{border-radius:30px;width:100%;aspect-ratio:1/1.1;object-fit:cover;border:2.5px solid var(--edge)}
.cats h2{font-size:clamp(2.6rem,5vw,4.4rem);margin-top:18px}
.cats p.lead{color:var(--ink-2);margin-top:18px;font-weight:600;font-size:1.06rem}
.feat{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:28px}
.feat div{padding:18px;border-radius:18px;border:2px solid var(--edge);background:var(--surface)}
.feat b{display:block;font-family:var(--font-d);font-size:1.15rem}
.feat span{font-size:.9rem;color:var(--ink-2)}
/* plans */
.plans{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;align-items:stretch}
.plan{background:var(--surface);border:2.5px solid var(--edge);border-radius:var(--radius);box-shadow:var(--hard);overflow:hidden;display:flex;flex-direction:column;position:relative;transition:transform .3s cubic-bezier(.3,1.6,.5,1)}
.plan:hover{transform:translateY(-6px)}
.plan .top{padding:24px 26px;border-bottom:2.5px solid var(--edge);color:#1F1A3D}
.plan:nth-child(1) .top{background:var(--sky)}.plan:nth-child(2) .top{background:var(--accent)}.plan:nth-child(3) .top{background:var(--mint)}
.plan h3{font-size:1.6rem}
.plan .pr{font-family:var(--font-d);font-weight:700;font-size:3rem;line-height:1;margin-top:10px}
.plan .pr small{font-size:1rem;font-weight:600}
.plan ul{list-style:none;padding:22px 26px;display:grid;gap:10px;flex:1}
.plan li{display:flex;gap:10px;font-weight:600;color:var(--ink-2)}
.plan li::before{content:"✓";width:22px;height:22px;flex:none;border-radius:7px;background:var(--tint);color:var(--ink);display:grid;place-items:center;font-size:.8rem;font-weight:900}
.plan .btn{margin:0 26px 26px;justify-content:space-between}
.plan .badge{position:absolute;top:18px;right:-34px;transform:rotate(35deg);background:var(--tomato);color:#fff;font-weight:800;font-size:.75rem;padding:6px 40px;border-block:2px solid var(--edge)}
/* team */
.drp{display:grid;grid-template-columns:.8fr 1.2fr;gap:clamp(24px,4vw,60px);align-items:center;margin-top:clamp(40px,5vw,70px);background:var(--surface);border:3px solid var(--edge);border-radius:36px;padding:clamp(18px,2.4vw,30px);box-shadow:8px 8px 0 var(--edge)}
.drph{border:3px solid var(--edge);border-radius:26px;overflow:hidden;background:#FFB020;transform:rotate(-2deg)}
.drph img{width:100%;aspect-ratio:14/15;object-fit:cover;display:block}
.drtx h3{font-family:var(--font-d);font-size:clamp(2.4rem,4.4vw,3.8rem);line-height:1;margin-top:10px}
.drtx .role{display:inline-block;margin:12px 0 16px;padding:6px 14px;border-radius:999px;background:#FF6B4A;color:#FFF4E2;border:2px solid var(--edge);font-weight:800;font-size:.85rem}
.drtx p{max-width:520px}
.drtx .ctas{margin-top:22px}
@media (max-width:760px){.drp{grid-template-columns:1fr}.drph{transform:none}}
.team{position:relative;border:3px solid var(--edge);border-radius:36px;overflow:hidden;box-shadow:8px 8px 0 var(--edge)}
.team img{width:100%;aspect-ratio:21/9;object-fit:cover;object-position:50% 30%}
.dtag{position:absolute;left:22px;bottom:22px;display:flex;align-items:center;gap:12px;background:var(--surface);color:var(--ink);border:3px solid var(--edge);border-radius:20px;padding:12px 18px;box-shadow:5px 5px 0 var(--edge)}
.dtag img{width:52px!important;height:52px;aspect-ratio:1!important;border-radius:50%;border:2px solid var(--edge);object-fit:cover}
.dtag span{display:flex;flex-direction:column;gap:2px}
.dtag b{font-family:var(--font-d);font-size:1.3rem;line-height:1.1}
.dtag small{font-size:.8rem;color:var(--ink-2)}
@media (max-width:640px){.dtag{left:12px;bottom:12px;padding:8px 12px;border-radius:14px;gap:9px}.dtag img{width:40px!important;height:40px}.dtag b{font-size:1.05rem}}
.tstats{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-top:24px}
.tstats div{padding:22px;border-radius:20px;border:2.5px solid var(--edge);background:var(--surface);box-shadow:var(--hard)}
.tstats div:nth-child(2){background:var(--accent);color:#1F1A3D}.tstats div:nth-child(3){background:var(--mint);color:#1F1A3D}
.tstats b{display:block;font-family:var(--font-d);font-weight:700;font-size:2.6rem;line-height:1}
.tstats small{font-weight:700;font-size:.9rem;opacity:.85}
/* stories */
.quotes{display:grid;grid-template-columns:repeat(3,1fr);gap:24px}
.q{padding:28px;border-radius:var(--radius);border:2.5px solid var(--edge);background:var(--surface);box-shadow:var(--hard);display:flex;flex-direction:column;gap:20px}
.q:nth-child(2){transform:rotate(1.2deg);background:var(--bg-2)}
.q:nth-child(3){transform:rotate(-1deg)}
.q .who{display:flex;align-items:center;gap:12px}
.q .who img{width:58px;height:58px;border-radius:50%;object-fit:cover;border:2.5px solid var(--edge)}
.q .who b{display:block;font-family:var(--font-d);font-size:1.2rem}
.q .who span{font-size:.85rem;color:var(--ink-3);font-weight:700}
.q blockquote{font-size:1.08rem;font-weight:600;line-height:1.5}
.stars{color:var(--accent);letter-spacing:2px;font-size:1.1rem;-webkit-text-stroke:1px var(--edge)}
.faq-g{display:grid;grid-template-columns:.8fr 1.2fr;gap:60px}
.faq-g h2{font-size:clamp(2.6rem,5vw,4.4rem);margin-top:18px}
details{border-bottom:2px solid var(--line-2)}
summary{font-family:var(--font-d);font-weight:600;font-size:1.25rem}
summary .pm{border:2px solid var(--edge)}
/* final */
.final{padding:0 0 clamp(60px,8vw,100px)}
.final .box{position:relative;border:3px solid var(--edge);border-radius:40px;box-shadow:10px 10px 0 var(--edge);overflow:hidden;display:grid;grid-template-columns:1.1fr .9fr;background:var(--accent);color:#1F1A3D}
.final .tx{padding:clamp(40px,6vw,80px)}
.final h2{font-size:clamp(2.8rem,5.6vw,5rem)}
.final p{margin-top:16px;font-weight:700;max-width:460px}
.final .ctas{display:flex;gap:14px;margin-top:30px;flex-wrap:wrap}
.final .btn-primary{background:var(--surface);color:var(--ink)}
.final .ph{border-left:3px solid var(--edge);min-height:380px;position:relative}
.final .ph img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
/* inner heroes */
.phero{padding:140px 0 60px;position:relative;overflow:hidden;isolation:isolate}
.phero::before{content:"";position:absolute;inset:0;z-index:-2;background-image:radial-gradient(var(--line-2) 1.5px,transparent 1.6px);background-size:26px 26px;opacity:.6}
.phero .g{display:grid;grid-template-columns:1.1fr .9fr;gap:50px;align-items:center}
.phero h1{font-size:clamp(3.2rem,7vw,6.4rem);margin-top:18px}
.phero p{color:var(--ink-2);margin-top:20px;max-width:520px;font-size:1.1rem;font-weight:600}
.phero .pic{border:3px solid var(--edge);border-radius:36px;overflow:hidden;box-shadow:8px 8px 0 var(--edge);transform:rotate(2deg)}
.phero .pic img{width:100%;aspect-ratio:16/11;object-fit:cover}
.crumb{font-weight:800;color:var(--ink-3)}.crumb a{color:var(--tomato)}
.tabs .tab{border:2px solid var(--edge);font-weight:800;border-radius:14px}
.tabs .tab[aria-selected="true"]{background:var(--accent);color:var(--accent-ink);box-shadow:var(--hard);transform:translate(-2px,-2px)}
.tlist{display:grid;grid-template-columns:repeat(3,1fr);gap:24px}
.tcard{text-align:left;width:100%;background:var(--surface);border:2.5px solid var(--edge);border-radius:22px;box-shadow:var(--hard);padding:22px;display:flex;flex-direction:column;gap:10px;transition:transform .3s cubic-bezier(.3,1.6,.5,1),box-shadow .3s}
.tcard:hover{transform:translate(-3px,-3px);box-shadow:7px 7px 0 var(--edge)}
.tcard .top{display:flex;justify-content:space-between;align-items:center}
.tcard .ic{width:52px;height:52px;border-radius:16px;border:2px solid var(--edge);display:grid;place-items:center;background:var(--tint)}
.tcard .ic svg{width:28px;height:28px;stroke:var(--ink);fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.tcard .for{font-size:.75rem;font-weight:800;padding:5px 10px;border-radius:8px;border:2px solid var(--edge);color:#1F1A3D}
.tcard h3{font-size:1.4rem;margin-top:6px}
.tcard p{color:var(--ink-2);font-size:.94rem;flex:1}
.tcard .price{display:flex;justify-content:space-between;align-items:center;padding-top:12px;border-top:2px dashed var(--line-2);font-weight:700;color:var(--ink-3)}
.tcard .price b{font-family:var(--font-d);font-size:1.4rem;color:var(--ink)}
.sos{margin-top:30px;background:var(--tomato);color:#fff;border:3px solid var(--edge);box-shadow:8px 8px 0 var(--edge);border-radius:28px;padding:30px clamp(24px,4vw,46px);display:flex;justify-content:space-between;align-items:center;gap:20px;flex-wrap:wrap}
.sos b{font-family:var(--font-d);font-size:clamp(1.8rem,3vw,2.6rem);line-height:1.05}
.sos span{display:block;font-weight:700;opacity:.92;margin-top:6px}
.sos a{display:inline-flex;align-items:center;height:58px;padding:0 26px;border-radius:16px;background:#fff;color:#1F1A3D;font-weight:800;border:2.5px solid var(--edge);box-shadow:var(--hard)}
.visit-g{display:grid;grid-template-columns:1.1fr .9fr;gap:24px}
.vcard{background:var(--surface);border:2.5px solid var(--edge);border-radius:28px;box-shadow:var(--hard);padding:clamp(26px,3.5vw,44px)}
.vcard h2{font-size:clamp(2.2rem,3.6vw,3.2rem)}
.vcard>p{color:var(--ink-2);margin-top:8px;font-weight:600}
form.book input,form.book select,form.book textarea{border:2px solid var(--line-2)}
.map{border:2.5px solid var(--edge);box-shadow:var(--hard)}
.info .row i{border:2px solid var(--edge);color:var(--ink)}
footer{background:var(--ink);color:var(--bg);padding:90px 0 34px;margin-top:40px;position:relative}
footer::before{content:"";position:absolute;left:0;right:0;top:-38px;height:40px;background:var(--ink);-webkit-mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 120 40' preserveAspectRatio='none'%3E%3Cpath d='M0 40V20C20 0 40 0 60 20S100 40 120 20V40Z'/%3E%3C/svg%3E") 0 0/240px 40px repeat-x;mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 120 40' preserveAspectRatio='none'%3E%3Cpath d='M0 40V20C20 0 40 0 60 20S100 40 120 20V40Z'/%3E%3C/svg%3E") 0 0/240px 40px repeat-x}
.fg{display:grid;grid-template-columns:1.4fr 1fr 1fr 1fr;gap:30px}
footer h4{font-family:var(--font-d);font-weight:600;font-size:1.1rem;margin-bottom:12px;color:var(--accent)}
footer a,footer address,footer p{font-style:normal;display:block;opacity:.88;font-size:.95rem;line-height:1.9;font-weight:600}
footer a:hover{opacity:1;color:var(--accent)}
.fbig{font-family:var(--font-d);font-weight:700;font-size:clamp(4.4rem,15vw,14rem);line-height:.85;margin-top:50px;letter-spacing:-.03em;display:flex;align-items:center;gap:.1em}
.fbig svg{width:.8em;height:.8em;flex:none}
.fbig .pmark .toe{fill:var(--accent)}
.fbig .pmark .pad{stroke:var(--accent)}
.fbot{display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap;border-top:2px solid rgba(255,255,255,.15);margin-top:30px;padding-top:22px;font-size:.86rem;opacity:.75;font-weight:600}
@media (max-width:1180px){
 .svc,.tlist,.quotes{grid-template-columns:repeat(2,1fr)}
 .plans{grid-template-columns:repeat(3,1fr);gap:16px}
 .tstats{grid-template-columns:repeat(2,1fr)}
 .s1{left:0}.s2{right:0}
}
@media (max-width:980px){
 .nav-links,.nav .btn.hide-m{display:none}
 .burger{display:grid}.nav-r{margin-left:auto}
 .hero .g,.cats,.phero .g,.visit-g,.faq-g{grid-template-columns:1fr}
 .vis{max-width:520px;margin:0 auto;width:100%}
 .plans{grid-template-columns:1fr;max-width:520px;margin:0 auto}
 .final .box{grid-template-columns:1fr}.final .ph{border-left:0;border-top:3px solid var(--edge);min-height:280px}
 .fg{grid-template-columns:1fr 1fr}
}
@media (max-width:640px){
 .nav{padding:7px 7px 7px 12px;gap:8px;border-radius:18px}
 .logo .pmark{width:36px;height:36px}.logo b{font-size:1.3rem}.logo small{font-size:.52rem;letter-spacing:.04em}
 .theme button,.theme .knob{width:30px;height:30px}[data-theme="dark"] .theme .knob{transform:translateX(30px)}
 .hero{padding:110px 0 50px}
 .hero h1{font-size:clamp(2.9rem,13vw,3.8rem)}
 .hero .g{gap:30px}
 .vis{order:-1;max-width:330px}
 .sticker{font-size:.8rem;padding:7px 12px}
 .svc,.tlist,.quotes,.feat{grid-template-columns:1fr}
 .svc{grid-template-columns:1fr 1fr;gap:14px}.sv .body{padding:14px}.sv h3{font-size:1.15rem}.sv p{display:none}.sv .row b{font-size:1rem}.sv .go{width:32px;height:32px}
 .q:nth-child(n){transform:none}
 .tstats{grid-template-columns:1fr 1fr}.tstats b{font-size:2rem}
 .team img{aspect-ratio:4/3}
 .phero .pic{transform:none}
 .fg{grid-template-columns:1fr}
 .band{margin:10px -20px}
}
"""

PAW = '<svg viewBox="0 0 64 64"><ellipse cx="13.5" cy="22" rx="5.6" ry="7.2"/><ellipse cx="24.5" cy="12.5" rx="5.6" ry="7.2"/><ellipse cx="39.5" cy="12.5" rx="5.6" ry="7.2"/><ellipse cx="50.5" cy="22" rx="5.6" ry="7.2"/><path d="' + HEART + '"/></svg>'

SHEETS = {
 "check": ["Wellness check-ups", "A nose-to-tail exam: weight, heart, eyes, ears, teeth, skin and joints, with a written health card you can keep.", ["Fear-free, treat-filled handling", "Diet and weight advice", "Reminders for the next visit"], "From ₹500"],
 "vacc": ["Vaccinations", "Puppy and kitten courses plus yearly boosters, logged in a digital vaccination card.", ["Rabies, DHPPi, feline core vaccines", "Deworming included on the day", "SMS reminders before due dates"], "From ₹650"],
 "surgery": ["Surgery & wound care", "Spay, neuter and soft-tissue surgery in a dedicated sterile theatre, with monitored anaesthesia and a warm recovery room.", ["Pre-surgery blood work", "Pain relief to take home", "Free stitch-removal check"], "From ₹4,500"],
 "dental": ["Pet dental care", "Scaling and polishing under safe anaesthesia, because bad breath usually means sore gums.", ["Full mouth check", "Ultrasonic scaling and polish", "Home brushing kit"], "From ₹3,000"],
 "skin": ["Skin, coat & allergies", "Itching, hair loss or hot spots, diagnosed with skin scrapings and tests rather than guesswork.", ["Skin cytology", "Allergy diet plans", "Medicated bath guidance"], "From ₹700"],
 "cat": ["Cat-only care", "Separate cat entry, cat-only room and gentle towel handling, so your cat never meets a barking dog.", ["Feline pheromone diffusers", "Low-stress exams", "Cat-friendly carriers advice"], "From ₹500"],
 "emergency": ["24×7 pet emergency", "Poisoning, injuries, breathing trouble or bloat: call ahead and we will be ready at the door.", ["Vet on call round the clock", "Oxygen and IV support", "Critical care monitoring"], "Call now"],
 "xray": ["Digital X-ray & ultrasound", "In-house imaging for fractures, swallowed objects and pregnancy, with results in minutes.", ["Low-stress positioning", "Same-visit results", "Shared reports"], "From ₹1,200"],
 "lab": ["In-house lab tests", "Blood, urine and tick fever tests processed in the clinic, so treatment starts the same day.", ["Results in 30–60 minutes", "Senior pet panels", "Pre-surgery checks"], "From ₹800"],
 "groom": ["Medicated grooming", "Bathing, nail trims and ear cleaning by vet nurses, with medicated shampoos for skin trouble.", ["Gentle handling", "Nail and ear care", "Tick and flea treatment"], "From ₹600"],
}

FAQ = [
 ("Who is the vet at Tailwag?", "Tailwag is led by Dr. Manoj, our lead veterinarian, together with a team of full-time vets. You can ask for an appointment with Dr. Manoj when you book on WhatsApp."),
 ("Is Tailwag open on Sundays?", "Yes. We are open seven days a week, 9 am to 9 pm, and a vet is on call 24×7 for emergencies. Call before you leave home in an emergency so the team can be ready at the door when you arrive."),
 ("How much does a pet vaccination cost in Dehradun?", "Vaccinations start at ₹650 per shot at Tailwag, and deworming on the same day is included. Puppy and kitten courses are cheaper inside a health plan, which also covers check-ups and reminders for the whole year."),
 ("Do you treat cats separately from dogs?", "Yes. Cats have their own entry, their own quiet room and gentle handling, so they never share a waiting area with dogs. Cat-calming pheromone diffusers are used in the cat room."),
 ("Can I get my dog neutered or spayed here?", "Yes. We do spay and neuter surgery in a dedicated sterile theatre, with pre-surgery blood tests, monitored anaesthesia and pain relief to take home. Most pets go home the same evening."),
 ("Do you do home visits?", "We offer home visits within Dehradun for vaccinations, check-ups and senior pets who find travel stressful. Book on WhatsApp at least a day ahead; a travel fee applies by distance."),
 ("What should I bring to the first visit?", "Bring any old vaccination card or medical reports, a leash or a secure carrier, and a favourite treat. If your pet gets nervous, tell us when booking and we will schedule a quieter slot."),
]

ICONS = {
 "steth": '<path d="M8 6v10a8 8 0 0016 0V6"/><path d="M16 24v4a8 8 0 0016 0v-3"/><circle cx="32" cy="21" r="4"/>',
 "syringe": '<path d="M30 6l8 8M34 10L16 28l-4 0 0-4L30 6"/><path d="M14 30l-6 6M20 18l4 4M24 14l4 4"/>',
 "heart": '<path d="M20 34C10 27 6 22 6 16c0-5 4-8 8-8 3 0 5 1.5 6 4 1-2.5 3-4 6-4 4 0 8 3 8 8 0 6-4 11-14 18z"/>',
 "bone": '<path d="M12 28l16-16M10 30a4 4 0 11-2-6 4 4 0 116-2M30 10a4 4 0 112 6 4 4 0 11-6 2"/>',
 "scan": '<rect x="6" y="6" width="28" height="28" rx="4"/><path d="M6 20h28M14 13h12M14 27h12"/>',
 "flask": '<path d="M15 6h10M17 6v10L8 32a3 3 0 003 4h18a3 3 0 003-4l-9-16V6"/><path d="M12 26h16"/>',
 "drop": '<path d="M20 6c6 8 10 13 10 19a10 10 0 01-20 0c0-6 4-11 10-19z"/>',
 "tooth": '<path d="M10 10c0-4 5-5 7-3 2 1 4 1 6 0 2-2 7-1 7 3 0 5-2 7-3 13-1 5-2 10-4 10s-2-5-3-8c-1 3-1 8-3 8s-3-5-4-10c-1-6-3-8-3-13z"/>',
 "siren": '<path d="M10 30v-8a10 10 0 0120 0v8"/><path d="M6 34h28M20 6v4M8 12l3 3M32 12l-3 3"/>',
}

def letters(w):
    return "".join(f'<span style="--i:{i}">{c}</span>' for i, c in enumerate(w))

def sv(key, img, alt, tag, color, title, desc, price, d=0):
    return f'<button type="button" class="sv" data-sheet="{key}" data-reveal style="transition-delay:{d}s"><div class="ph"><img src="img/{img}.webp" width="640" height="480" alt="{alt}" loading="lazy" decoding="async"><span class="tag" style="background:var(--{color})">{tag}</span></div><div class="body"><h3>{title}</h3><p>{desc}</p><div class="row"><b>{price}</b><span class="go" aria-hidden="true">→</span></div></div></button>'

def tcard(cat, key, icon, color, forwho, title, desc, price):
    return f'<button type="button" class="tcard" data-cat="{cat}" data-sheet="{key}" data-reveal><div class="top"><span class="ic"><svg viewBox="0 0 40 40" aria-hidden="true">{ICONS[icon]}</svg></span><span class="for" style="background:var(--{color})">{forwho}</span></div><h3>{title}</h3><p>{desc}</p><div class="price">From <b>{price}</b></div></button>'

def build():
    nav = f'''<nav class="nav" aria-label="Main">
<a href="#home" class="logo" aria-label="Tailwag home">{mark()}<span><b>tailwag</b><small>Vet care &amp; pet clinic</small></span></a>
<div class="nav-links"><a href="#home" data-nav="home">Home</a><a href="#care">Care</a><a href="#plans">Health plans</a><a href="#services" data-nav="services">Services</a><a href="#visit" data-nav="visit">Visit</a></div>
<div class="nav-r">{THEME_SWITCH}<a class="btn btn-primary hide-m" data-wa href="#visit">Book a Vet Visit <span class="arr">→</span></a><button class="burger" type="button" aria-label="Open menu" aria-expanded="false"><span></span></button></div>
</nav>'''
    mmenu = '<a class="ml" href="#home">Home</a><a class="ml" href="#care">Care</a><a class="ml" href="#plans">Health plans</a><a class="ml" href="#services">Services</a><a class="ml" href="#visit">Visit &amp; book</a><a class="btn btn-primary" data-wa href="#visit">Book a Vet Visit <span class="arr">→</span></a>'
    steps = [(14, 80, -30, .05), (24, 70, -20, .2), (34, 62, -25, .35), (62, 30, 20, .5), (72, 22, 28, .62), (82, 14, 22, .74)]
    st = "".join(f'<i style="left:{x}%;top:{y}%;--r:{r}deg;animation-delay:{d}s">{PAW}</i>' for x, y, r, d in steps)
    intro = f'<div class="intro" aria-hidden="true"><span class="bgc"></span><svg class="wave" viewBox="0 0 1440 90" preserveAspectRatio="none"><path d="M0 0H1440V40C1320 90 1200 90 1080 50S840 0 720 40 480 90 360 50 120 0 0 40Z" fill="currentColor"/></svg><div class="steps">{st}</div><div class="mk">{mark()}<div class="wd"><b>{letters("tailwag")}</b><br><small>Vet care &amp; pet clinic</small><em class="by">by <span><img src="img/dr-manoj-avatar.webp" width="240" height="240" alt="">Dr. Manoj</span></em></div></div></div>'
    home = f'''
<section class="hero" id="home" aria-labelledby="h1">
 <div class="wrap g">
  <div>
   <p class="eyebrow" data-reveal>Vet clinic in Raipur Road, Dehradun · open 7 days</p>
   <h1 id="h1" data-split>Happy tails start <span class="stk">here.</span></h1>
   <p class="sub" data-reveal>Tailwag is a friendly vet clinic and pet hospital in Dehradun led by Dr. Manoj, for dogs, cats and the odd rabbit: check-ups, vaccinations, surgery and a vet on call 24×7.</p>
   <div class="ctas" data-reveal><a class="btn btn-primary" data-wa href="#visit">Book a Vet Visit <span class="arr">→</span></a><a class="btn btn-soft" href="#plans">See health plans</a></div>
   <div class="pets" data-reveal><div class="avs"><img src="img/happy-beagle.webp" width="640" height="480" alt=""><img src="img/calm-cat.webp" width="640" height="480" alt=""><img src="img/pet-check-up.webp" width="640" height="480" alt=""></div><div><b><span data-count="6500">0</span>+</b><small>happy pets in Dehradun</small></div></div>
  </div>
  <div class="vis">
   <div class="blobimg"><img src="img/happy-puppy-vet-dehradun.webp" width="1000" height="1200" alt="Happy puppy at Tailwag vet clinic in Dehradun" fetchpriority="high"></div>
   <span class="sticker s1"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4"><circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M5 19l2-2M17 7l2-2"/></svg>Open 7 days</span>
   <span class="sticker s2"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4"><path d="M12 21C7 17 3 14 3 9.5 3 7 5 5 7.5 5c1.8 0 3.3 1 4.5 2.5C13.2 6 14.7 5 16.5 5 19 5 21 7 21 9.5 21 14 17 17 12 21z"/></svg>Fear-free vets</span>
   <span class="sticker s3"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4"><path d="M4 18h16M6 18V9l3 3 3-6 3 6 3-3v9"/></svg>24×7 emergency</span>
  </div>
 </div>
</section>
<div class="band" aria-hidden="true"><div class="track">{"".join(f"<span>{t}</span>" for t in ["Check-ups","Vaccinations","Surgery","Pet dental","Cat care","Grooming","24×7 emergency"]*2)}</div></div>
<section class="sec" id="care" aria-labelledby="cr-h">
 <div class="wrap">
  <div class="head"><div><p class="eyebrow">Our care</p><h2 id="cr-h" data-split>Care for <span class="stk m">every</span> tail.</h2></div><p data-reveal>Tap a card for what's included and what it costs. Prices are honest starting points, confirmed after a quick exam.</p></div>
  <div class="svc">
   {sv("check","pet-check-up","Chihuahua on the exam table for a wellness check-up","Dogs &amp; cats","sky","Wellness check-ups","Nose-to-tail exam with a health card.","₹500")}
   {sv("vacc","pet-vaccination","Vet giving a small dog its vaccination","Puppies &amp; kittens","accent","Vaccinations","Core shots, boosters and reminders.","₹650",.08)}
   {sv("surgery","pet-surgery-care","Vet team bandaging a dog's paw after surgery","Surgery","tomato","Surgery &amp; wound care","Spay, neuter and soft-tissue surgery.","₹4,500",.16)}
   {sv("dental","pet-dental-care","Vet checking a dachshund's teeth","Pet dental","mint","Pet dental care","Scaling and polish under safe anaesthesia.","₹3,000")}
   {sv("skin","skin-and-coat","French bulldog sitting on the vet table","Skin &amp; coat","lilac","Skin &amp; allergies","Itch, hair loss and hot spots, diagnosed.","₹700",.08)}
   {sv("cat","cat-care","White kitten being gently examined by a vet","Cats only","sky","Cat-only care","Separate entry, room and quiet handling.","₹500",.16)}
  </div>
 </div>
</section>
<section class="sec" id="cats" aria-labelledby="ct-h" style="padding-top:0">
 <div class="wrap cats">
  <div class="catph" data-reveal><img src="img/cat-friendly-room.webp" width="1000" height="1100" alt="Calm white cat being examined in Tailwag's cat-only room" loading="lazy" decoding="async"></div>
  <div><p class="eyebrow">Cat-friendly clinic</p><h2 id="ct-h" data-split>Cats get their <span class="stk l">own</span> room.</h2><p class="lead" data-reveal>Cats hate barking dogs and slippery tables. So we gave them a separate door, a quiet room and vets trained in low-stress handling.</p>
   <div class="feat" data-reveal><div><b>Cat-only entry</b><span>No waiting next to dogs</span></div><div><b>Calming diffusers</b><span>Feline pheromones in the room</span></div><div><b>Towel handling</b><span>No scruffing, ever</span></div><div><b>Quiet slots</b><span>Ask for the 10 am cat hour</span></div></div></div>
 </div>
</section>
<section class="sec" id="plans" aria-labelledby="pl-h" style="padding-top:0">
 <div class="wrap">
  <div class="head"><div><p class="eyebrow">Health plans</p><h2 id="pl-h" data-split>One plan, a <span class="stk t">whole</span> year of care.</h2></div><p data-reveal>Vaccines, check-ups and discounts bundled for less than paying visit by visit.</p></div>
  <div class="plans">
   <div class="plan" data-reveal><div class="top"><h3>Puppy &amp; Kitten</h3><p class="pr">₹2,999<small>/year</small></p></div><ul><li>Full vaccination course</li><li>4 check-ups in year one</li><li>Deworming every visit</li><li>Diet &amp; training starter guide</li></ul><a class="btn btn-soft" data-wa data-wa-for="the Puppy &amp; Kitten health plan" href="#visit">Choose plan <span class="arr">→</span></a></div>
   <div class="plan" data-reveal style="transition-delay:.08s"><span class="badge">Most loved</span><div class="top"><h3>Adult</h3><p class="pr">₹3,999<small>/year</small></p></div><ul><li>Yearly boosters</li><li>2 full check-ups + blood test</li><li>10% off surgery &amp; dental</li><li>Free nail trims all year</li></ul><a class="btn btn-primary" data-wa data-wa-for="the Adult health plan" href="#visit">Choose plan <span class="arr">→</span></a></div>
   <div class="plan" data-reveal style="transition-delay:.16s"><div class="top"><h3>Senior</h3><p class="pr">₹4,999<small>/year</small></p></div><ul><li>Senior blood panel twice a year</li><li>Joint &amp; heart screening</li><li>15% off medicines</li><li>One free home visit</li></ul><a class="btn btn-soft" data-wa data-wa-for="the Senior health plan" href="#visit">Choose plan <span class="arr">→</span></a></div>
  </div>
 </div>
</section>
<section class="sec" id="team" aria-labelledby="tm-h" style="padding-top:0">
 <div class="wrap">
  <div class="head"><div><p class="eyebrow">The team</p><h2 id="tm-h" data-split>Vets who <span class="stk">get</span> excited about your pet.</h2></div><p data-reveal>Led by Dr. Manoj, our team treats every pet like family, with gentle handling, clear answers and no rushed visits.</p></div>
  <div class="team" data-reveal="clip"><img src="img/vet-team.webp" width="1200" height="800" alt="Tailwag vets gently examining a happy dog on the clinic table" loading="lazy" decoding="async" data-parallax><a class="dtag" href="#drmanoj"><img src="img/dr-manoj-avatar.webp" width="240" height="240" alt="Dr. Manoj, lead veterinarian at Tailwag" loading="lazy" decoding="async"><span><b>Dr. Manoj</b><small>Lead veterinarian, Tailwag</small></span></a></div>
  <div class="tstats" data-reveal><div><b><span data-count="4">0</span></b><small>full-time vets</small></div><div><b><span data-count="9">0</span> yrs</b><small>caring in Dehradun</small></div><div><b>24×7</b><small>emergency on call</small></div><div><b><span data-count="6500">0</span>+</b><small>pets treated</small></div></div>
  <div class="drp" id="drmanoj" data-reveal><div class="drph"><img src="img/dr-manoj-vet-dehradun.webp" width="700" height="750" alt="Dr. Manoj, lead veterinarian at Tailwag Vet Care, Dehradun" loading="lazy" decoding="async"></div><div class="drtx"><p class="eyebrow">Meet the doctor</p><h3>Dr. Manoj</h3><p class="role">Lead veterinarian &amp; founder, Tailwag</p><p>Dr. Manoj leads every case at Tailwag, from a puppy's first shots to surgery and senior care. He believes a calm pet is a healthy pet, so visits are never rushed and every owner leaves knowing exactly what was done and why.</p><div class="ctas"><a class="btn btn-primary" data-wa data-wa-for="an appointment with Dr. Manoj" href="#visit">Book with Dr. Manoj <span class="arr">→</span></a></div></div></div>
 </div>
</section>
<section class="sec" id="stories" aria-labelledby="sr-h" style="padding-top:0">
 <div class="wrap">
  <div class="head"><div><p class="eyebrow">Pawsome reviews</p><h2 id="sr-h" data-split>The patients <span class="stk m">can't</span> talk, so…</h2></div></div>
  <div class="quotes">
   <figure class="q" data-reveal><div class="who"><img src="img/happy-beagle.webp" width="640" height="480" alt="Bruno the beagle"><div><b>Bruno, 4</b><span>with Aditya, Rajpur</span></div></div><span class="stars" aria-hidden="true">★★★★★</span><blockquote>"Bruno pulls me towards the clinic now. The treats might have something to do with it."</blockquote></figure>
   <figure class="q" data-reveal style="transition-delay:.08s"><div class="who"><img src="img/calm-cat.webp" width="640" height="480" alt="Mishti the cat"><div><b>Mishti, 7</b><span>with Ritika, Dalanwala</span></div></div><span class="stars" aria-hidden="true">★★★★★</span><blockquote>"The cat-only room is a game changer. No hissing, no hiding under the chair."</blockquote></figure>
   <figure class="q" data-reveal style="transition-delay:.16s"><div class="who"><img src="img/dog-and-cat.webp" width="900" height="1100" alt="Coco and Leo"><div><b>Coco &amp; Leo</b><span>with the Negi family</span></div></div><span class="stars" aria-hidden="true">★★★★★</span><blockquote>"Midnight emergency, they were waiting at the door. Leo is fine because of them."</blockquote></figure>
  </div>
 </div>
</section>
<section class="sec" id="faq" aria-labelledby="fq-h" style="padding-top:0">
 <div class="wrap faq-g"><div><p class="eyebrow">FAQ</p><h2 id="fq-h" data-split>Questions from <span class="stk l">pet</span> parents.</h2></div><div data-reveal>{faq_html(FAQ)}</div></div>
</section>'''
    services = f'''
<section class="phero" id="services" aria-labelledby="sv-h">
 <div class="wrap g">
  <div><p class="crumb"><a href="#home">Home</a> / Services</p><h1 id="sv-h" data-split>Everything your pet <span class="stk">needs.</span></h1><p data-reveal>From first puppy shots to senior care, every vet service in one Dehradun clinic, with honest starting prices.</p></div>
  <div class="pic" data-reveal><img src="img/dog-hug.webp" width="1600" height="900" alt="Pet parent hugging his happy dog" loading="lazy" decoding="async"></div>
 </div>
</section>
<section class="sec" id="menu" aria-labelledby="mn-h" style="padding-top:20px">
 <div class="wrap">
  <h2 id="mn-h" class="eyebrow" style="margin-bottom:22px">Filter services</h2>
  <div class="tabs" role="tablist" aria-label="Filter services"><button class="tab" role="tab" aria-selected="true" data-filter="all">All</button><button class="tab" role="tab" aria-selected="false" data-filter="wellness">Wellness</button><button class="tab" role="tab" aria-selected="false" data-filter="medical">Medical</button><button class="tab" role="tab" aria-selected="false" data-filter="surgery">Surgery</button><button class="tab" role="tab" aria-selected="false" data-filter="cats">Cats</button></div>
  <div class="tlist" data-panels>
   {tcard("wellness","check","steth","sky","Dogs &amp; cats","Wellness check-up","Nose-to-tail exam with a health card.","₹500")}
   {tcard("wellness","vacc","syringe","accent","Puppies &amp; kittens","Vaccinations","Core shots, boosters, deworming.","₹650")}
   {tcard("wellness","groom","drop","mint","Dogs &amp; cats","Medicated grooming","Baths, nails and ear care.","₹600")}
   {tcard("medical","lab","flask","lilac","All pets","In-house lab tests","Blood and tick fever results in an hour.","₹800")}
   {tcard("medical","xray","scan","sky","All pets","X-ray &amp; ultrasound","Digital imaging, same-visit results.","₹1,200")}
   {tcard("medical","skin","heart","tomato","Dogs &amp; cats","Skin &amp; allergies","Tests, diet plans and relief.","₹700")}
   {tcard("surgery","surgery","bone","tomato","Surgery","Spay, neuter &amp; surgery","Sterile theatre, monitored anaesthesia.","₹4,500")}
   {tcard("surgery","dental","tooth","mint","Pet dental","Dental scaling","Clean teeth, healthy gums.","₹3,000")}
   {tcard("cats","cat","heart","lilac","Cats only","Cat-only care","Separate entry and quiet room.","₹500")}
  </div>
  <div class="sos" data-reveal><div><b>Pet emergency?</b><span>Vet on call 24×7. Call before you leave so we're ready at the door.</span></div><a href="tel:+916397988191">Call +91 63979 88191</a></div>
 </div>
</section>'''
    visit = f'''
<section class="phero" id="visit" aria-labelledby="vs-h">
 <div class="wrap g">
  <div><p class="crumb"><a href="#home">Home</a> / Visit</p><h1 id="vs-h" data-split>Bring your best <span class="stk m">friend</span> in.</h1><p data-reveal>Send the form and WhatsApp opens with your pet's details filled in. We reply with a slot, usually within an hour.</p></div>
  <div class="pic" data-reveal><img src="img/waiting-corgis.webp" width="1000" height="700" alt="Two happy corgis waiting on a chair" loading="lazy" decoding="async"></div>
 </div>
</section>
<section class="sec" id="book" aria-labelledby="bk-h" style="padding-top:20px">
 <div class="wrap">
  <div class="visit-g">
   <div class="vcard" data-reveal><h2 id="bk-h">Book a vet visit</h2><p>Consultation with Dr. Manoj or our team from ₹500. Free first visit for puppies and kittens under 3 months.</p>
   {book_form({"options":["Check-up","Vaccination","Sick / not eating","Skin or itching","Surgery consult","Pet dental","Grooming","Home visit","Emergency"],"cta":"Book a Vet Visit","opt_label":"Visit for","name_label":"Your name","extra_field":'<label>Pet\'s name &amp; type<input name="pet" placeholder="e.g. Bruno, beagle, 4 yrs"></label>',"note_ph":"e.g. Not eating since yesterday"})}</div>
   {info_card({"name":BRAND,"address":"Shop 8, Raipur Road, near Survey Chowk, Dehradun, Uttarakhand 248001","email":"woof@tailwag.in","hours_rows":"<tr><td>Every day</td><td>9 am – 9 pm</td></tr><tr><td>Cat hour</td><td>10 – 11 am</td></tr><tr><td>Emergencies</td><td>24×7 on call</td></tr>"})}
  </div>
  <div class="map" data-reveal style="margin-top:24px"><iframe title="Map to Tailwag Vet Care, Raipur Road, Dehradun" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://maps.google.com/maps?q=Raipur%20Road%20Dehradun&amp;z=14&amp;output=embed"></iframe></div>
 </div>
</section>'''
    final = '''<section class="final" aria-labelledby="fn-h"><div class="wrap"><div class="box" data-reveal><div class="tx"><h2 id="fn-h" data-split>More wags, fewer worries.</h2><p>Book a check-up today. First visit is free for puppies and kittens under 3 months.</p><div class="ctas"><a class="btn btn-primary" data-wa href="#visit">Book a Vet Visit <span class="arr">→</span></a><a class="btn btn-soft" href="tel:+916397988191">Call +91 63979 88191</a></div></div><div class="ph"><img src="img/pet-love.webp" width="1600" height="900" alt="" loading="lazy" decoding="async"></div></div></div></section>'''
    footer = f'''<footer><div class="wrap"><div class="fg"><div><h4>tailwag</h4><p>Vet care and pet clinic by Dr. Manoj on Raipur Road, Dehradun: check-ups, vaccinations, surgery, dental, cat-only care and 24×7 emergencies.</p></div><div><h4>Explore</h4><a href="#care">Our care</a><a href="#plans">Health plans</a><a href="#services">Services</a><a href="#visit">Visit &amp; book</a></div><div><h4>Visit</h4><address>Shop 8, Raipur Road,<br>near Survey Chowk, Dehradun,<br>Uttarakhand 248001</address></div><div><h4>Contact</h4><a href="tel:+916397988191">+91 63979 88191</a><a href="mailto:woof@tailwag.in">woof@tailwag.in</a><p>Every day 9–9 · 24×7 on call</p></div></div><p class="fbig">{mark()}tailwag</p><div class="fbot"><span>© 2026 {BRAND}, Dehradun</span><span>Website by make4yu</span></div></div></footer>'''
    schema = [{"@context":"https://schema.org","@type":"VeterinaryCare","name":BRAND,"url":"https://YOURDOMAIN/","image":"https://YOURDOMAIN/og.jpg","logo":"https://YOURDOMAIN/og.jpg","description":"Vet clinic and pet hospital in Dehradun: check-ups, vaccinations, surgery, pet dental care, cat-only care and 24x7 pet emergency.","telephone":"+91-63979-88191","email":"woof@tailwag.in","founder":{"@type":"Person","name":"Dr. Manoj","jobTitle":"Lead Veterinarian","image":"https://YOURDOMAIN/dr-manoj.jpg"},"employee":{"@type":"Person","name":"Dr. Manoj","jobTitle":"Lead Veterinarian","image":"https://YOURDOMAIN/dr-manoj.jpg"},"address":{"@type":"PostalAddress","streetAddress":"Shop 8, Raipur Road, near Survey Chowk","addressLocality":"Dehradun","addressRegion":"Uttarakhand","postalCode":"248001","addressCountry":"IN"},"geo":{"@type":"GeoCoordinates","latitude":30.3240,"longitude":78.0590},"hasMap":"https://maps.google.com/?q=Raipur+Road+Dehradun","openingHoursSpecification":[{"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"],"opens":"09:00","closes":"21:00"}],"priceRange":"₹₹","areaServed":["Dehradun","Raipur Road","Dalanwala","Rajpur"],"makesOffer":[{"@type":"Offer","priceCurrency":"INR","price":"650","itemOffered":{"@type":"Service","name":"Pet vaccination"}},{"@type":"Offer","priceCurrency":"INR","price":"2999","itemOffered":{"@type":"Service","name":"Puppy & Kitten health plan"}},{"@type":"Offer","priceCurrency":"INR","price":"4500","itemOffered":{"@type":"Service","name":"Spay and neuter surgery"}}]},
              {"@context":"https://schema.org","@type":"WebSite","name":BRAND,"url":"https://YOURDOMAIN/"}, faq_schema(FAQ)]
    cfg = dict(brand=BRAND, key="tailwag-theme", tc_light="#FFF7EA", tc_dark="#141128", intro_ms=3300, ready_delay=700, remove_after=1400,
               greet="Hi Tailwag! I'd like to book a vet visit", opt_label="Visit for", desc="Tailwag Vet Care & Pet Clinic in Dehradun by Dr. Manoj: check-ups, vaccinations, surgery, pet dental, cat-only care and 24x7 emergency. Book on WhatsApp.",
               titles={"home":"Vet Clinic & Pet Hospital in Dehradun | Tailwag","services":"Vet Services & Prices in Dehradun | Tailwag","visit":"Book a Vet Visit in Dehradun | Tailwag"},
               favicon=FAV, fonts="https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&family=Nunito:wght@400;600;700;800&display=swap",
               schema=schema, tokens=TOKENS, css=CSS, intro=intro, nav=nav, mmenu=mmenu, views={"home":home,"services":services,"visit":visit}, final=final, footer=footer, sheets=SHEETS, cta="Book a Vet Visit")
    return page(cfg)

if __name__ == "__main__":
    # usage: python <this file> <image folder with the .webp files> <output.html>
    imgdir, out = sys.argv[1], sys.argv[2]
    h = embed(build(), imgdir)
    open(out, "w").write(h)
    print(len(h)//1024, "KB ->", out)
