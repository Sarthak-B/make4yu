"""Multi-view studio site engine (the engine behind Tailwag, Hush, Dentora and Nirvaana Nook).
import it from a site generator: from site_engine import *  (see SKILL.md 'Studio build' and examples/).
"""
import json, re, base64, os

WA = "916397988191"

ENGINE_CSS = r"""
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}
html.theming *{transition:background-color .45s,color .45s,border-color .45s,fill .45s!important}
body{font-family:var(--font-b);background:var(--bg);color:var(--ink);font-size:17px;line-height:1.6;overflow-x:hidden}
img{display:block;max-width:100%;height:auto}
a{color:inherit;text-decoration:none}
button{font:inherit;color:inherit;background:none;border:0;cursor:pointer}
:focus-visible{outline:2px solid var(--accent);outline-offset:3px;border-radius:6px}
.skip{position:absolute;left:-999px;top:8px;background:#fff;color:#000;padding:10px 16px;border-radius:10px;z-index:500}.skip:focus{left:12px}
.wrap{width:min(1340px,100% - 64px);margin-inline:auto}
section{scroll-margin-top:100px}
.view{display:none}
.view.active{display:block;animation:viewin .8s cubic-bezier(.2,.8,.2,1)}
.view.active.from-left{animation-name:viewinL}
@keyframes viewin{from{opacity:0;transform:translateX(36px)}to{opacity:1;transform:none}}
@keyframes viewinL{from{opacity:0;transform:translateX(-36px)}to{opacity:1;transform:none}}
.wipe{position:fixed;inset:0;z-index:250;pointer-events:none;background:var(--wipe);clip-path:inset(100% 0 0 0)}
.wipe.run{animation:wipe .9s cubic-bezier(.77,0,.18,1)}
@keyframes wipe{0%{clip-path:inset(100% 0 0 0)}45%,55%{clip-path:inset(0)}100%{clip-path:inset(0 0 100% 0)}}
.intro{position:fixed;inset:0;z-index:400;display:grid;place-items:center;overflow:hidden}
/* theme switch */
.theme{display:flex;align-items:center;position:relative;border:1px solid var(--line-2);border-radius:999px;padding:3px;flex:none}
.theme button{width:34px;height:34px;border-radius:50%;display:grid;place-items:center;position:relative;z-index:1}
.theme button svg{width:16px;height:16px}
.theme .knob{position:absolute;top:3px;left:3px;width:34px;height:34px;border-radius:50%;background:var(--tint);transition:transform .35s cubic-bezier(.2,.8,.2,1)}
[data-theme="dark"] .theme .knob{transform:translateX(34px)}
.burger{display:none;width:46px;height:46px;border-radius:50%;border:1px solid var(--line-2);place-items:center;flex:none}
.burger span{display:block;width:16px;height:1.5px;background:currentColor;box-shadow:0 5px 0 currentColor,0 -5px 0 currentColor}
.mmenu{position:fixed;inset:0;z-index:300;background:var(--bg);color:var(--ink);padding:100px 28px 40px;display:flex;flex-direction:column;gap:4px;transform:translateY(-100%);transition:transform .55s cubic-bezier(.77,0,.18,1);visibility:hidden}
.mmenu.open{transform:none;visibility:visible}
.mmenu a.ml{font-family:var(--font-d);font-size:2.3rem;padding:8px 0;border-bottom:1px solid var(--line)}
.mmenu .x{position:absolute;top:22px;right:22px;width:48px;height:48px;border-radius:50%;border:1px solid var(--line-2);font-size:1.4rem}
.mmenu .btn{margin-top:24px;align-self:flex-start}
/* reveal + split */
[data-reveal]{opacity:0;transform:translateY(34px);transition:opacity 1s cubic-bezier(.2,.8,.2,1),transform 1s cubic-bezier(.2,.8,.2,1)}
[data-reveal="clip"]{transform:none;clip-path:inset(10% 6% 10% 6%);transition:opacity .8s,clip-path 1.3s cubic-bezier(.2,.8,.2,1)}
[data-reveal="clip"] img{transform:scale(1.15);transition:transform 1.6s cubic-bezier(.2,.8,.2,1)}
[data-reveal].in{opacity:1;transform:none}
[data-reveal="clip"].in{clip-path:inset(0)}
[data-reveal="clip"].in img{transform:none}
[data-split] .w{display:inline-block;overflow:hidden;vertical-align:bottom;padding-bottom:.12em;margin-bottom:-.12em}
[data-split] .w>span{display:inline-block;transform:translateY(112%);transition:transform 1.1s cubic-bezier(.2,.8,.2,1)}
[data-split].in .w>span{transform:none}
/* faq */
details{border-bottom:1px solid var(--line-2)}
summary{list-style:none;cursor:pointer;display:flex;justify-content:space-between;align-items:center;gap:20px;padding:22px 0;font-weight:600;font-size:1.08rem}
summary::-webkit-details-marker{display:none}
summary .pm{width:36px;height:36px;border-radius:50%;border:1px solid var(--line-2);display:grid;place-items:center;flex:none;transition:transform .35s,background .3s}
details[open] summary .pm{transform:rotate(45deg);background:var(--accent);color:var(--accent-ink);border-color:transparent}
details p{color:var(--ink-2);padding:0 50px 24px 0;max-width:680px}
/* tabs */
.tabs{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:30px}
.tab{min-height:46px;padding:0 22px;border-radius:999px;border:1px solid var(--line-2);font-weight:600;font-size:.94rem;transition:background .3s,color .3s,transform .3s}
.tab[aria-selected="true"]{background:var(--ink);color:var(--bg);border-color:transparent}
.tcard.hide{display:none}
/* sheet */
dialog.sheet{margin:auto;border:0;padding:0;width:min(620px,94vw);max-height:90vh;background:var(--surface);color:var(--ink);border-radius:var(--radius);box-shadow:0 40px 80px -30px rgba(0,0,0,.6)}
dialog.sheet::backdrop{background:rgba(5,8,20,.6);backdrop-filter:blur(6px)}
dialog.sheet[open]{animation:sheetin .5s cubic-bezier(.2,.8,.2,1)}
@keyframes sheetin{from{opacity:0;transform:translateY(30px) scale(.97)}to{opacity:1;transform:none}}
.sheet .sh-ph{height:250px;overflow:hidden}
.sheet .sh-ph img{width:100%;height:100%;object-fit:cover}
.sheet .sh-body{padding:28px 30px 32px}
.sheet h3{font-family:var(--font-d);font-size:2rem;line-height:1.1}
.sheet p{color:var(--ink-2);margin-top:10px}
.sheet ul{margin:16px 0 0 18px;color:var(--ink-2)}
.sheet .row{display:flex;justify-content:space-between;align-items:center;gap:16px;margin-top:24px;flex-wrap:wrap}
.sheet .row b{font-family:var(--font-d);font-size:1.6rem}
.sheet .close{position:absolute;top:14px;right:14px;width:46px;height:46px;border-radius:50%;background:rgba(255,255,255,.92);color:#111;font-size:1.4rem;z-index:2}
/* form */
form.book{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:24px}
form.book label{display:flex;flex-direction:column;gap:6px;font-size:.86rem;font-weight:600;color:var(--ink-2)}
form.book label.full{grid-column:1/-1}
form.book input,form.book select,form.book textarea{font:inherit;font-size:16px;color:var(--ink);background:var(--bg);border:1px solid var(--line-2);border-radius:var(--radius-sm);padding:13px 14px;min-height:50px;transition:border-color .3s,box-shadow .3s}
form.book textarea{min-height:100px;resize:vertical}
form.book input:focus,form.book select:focus,form.book textarea:focus{outline:none;border-color:var(--accent);box-shadow:0 0 0 4px var(--tint)}
form.book .btn{grid-column:1/-1;justify-self:start;margin-top:6px}
.info .row{display:flex;gap:16px;align-items:flex-start;padding:18px 0;border-top:1px solid var(--line)}
.info .row:first-child{border-top:0;padding-top:0}
.info .row i{width:46px;height:46px;border-radius:var(--radius-sm);background:var(--tint);color:var(--accent);display:grid;place-items:center;flex:none}
.info .row i svg{width:20px;height:20px}
.info .row b{display:block;font-weight:700}
.info .row span,.info address{font-style:normal;color:var(--ink-2);font-size:.95rem}
.hours{width:100%;border-collapse:collapse;font-size:.95rem;margin-top:6px}
.hours td{padding:5px 0;color:var(--ink-2)}.hours td:last-child{text-align:right;color:var(--ink);font-weight:600}
.map{border-radius:var(--radius);overflow:hidden;border:1px solid var(--line);aspect-ratio:21/8;background:var(--bg-2)}
.map iframe{width:100%;height:100%;border:0}
[data-theme="dark"] .map iframe{filter:invert(.9) hue-rotate(180deg) saturate(.6)}
.fab{position:fixed;right:20px;bottom:calc(20px + env(safe-area-inset-bottom));z-index:150;width:58px;height:58px;border-radius:50%;background:#25D366;display:grid;place-items:center;box-shadow:0 14px 30px -10px rgba(37,211,102,.7);transition:transform .3s}
.fab:hover{transform:scale(1.08)}
@media (max-width:640px){
  body{font-size:16px}
  .wrap{width:calc(100% - 40px)}
  form.book{grid-template-columns:1fr}
  .map{aspect-ratio:4/3}
  dialog.sheet{width:100vw;max-width:100vw;max-height:100dvh;height:100dvh;border-radius:0}
  details p{padding-right:0}
}
@media (prefers-reduced-motion:reduce){
  *,*::before,*::after{animation:none!important;transition:none!important}
  [data-reveal],[data-split] .w>span,[data-reveal="clip"] img{opacity:1!important;transform:none!important;clip-path:none!important}
  .intro{display:none!important}
}
"""

NOSCRIPT = '<noscript><style>[data-reveal],[data-split] .w>span,[data-reveal="clip"] img{opacity:1!important;transform:none!important;clip-path:none!important}.intro{display:none!important}.view{display:block}body.pre *{transform:none}</style></noscript>'

THEME_SWITCH = '''<div class="theme" role="group" aria-label="Colour theme"><span class="knob" aria-hidden="true"></span><button type="button" data-set-theme="light" aria-label="Light theme"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></button><button type="button" data-set-theme="dark" aria-label="Dark theme"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12.8A9 9 0 1111.2 3a7 7 0 009.8 9.8z"/></svg></button></div>'''

FAB = '<a class="fab" data-wa href="#visit" aria-label="Book on WhatsApp"><svg width="28" height="28" viewBox="0 0 24 24" fill="#fff" aria-hidden="true"><path d="M12 2a10 10 0 00-8.6 15.1L2 22l5-1.3A10 10 0 1012 2zm0 18.2c-1.5 0-3-.4-4.3-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1112 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 01-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 00-.7.3 3 3 0 00-.9 2.2 5.2 5.2 0 001.1 2.7 11.8 11.8 0 004.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 001.8-1.2 2.2 2.2 0 00.1-1.2c0-.1-.2-.2-.4-.3z"/></svg></a>'

ICON = {
 "pin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M12 21s-7-6.2-7-11a7 7 0 0114 0c0 4.8-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/></svg>',
 "phone": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 005 5L15 13l5 2v4a2 2 0 01-2 2A16 16 0 013 6a2 2 0 012-2z"/></svg>',
 "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/></svg>',
 "clock": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
}

def info_card(c):
    return f'''<div class="vcard info" data-reveal style="transition-delay:.1s">
<div class="row"><i aria-hidden="true">{ICON["pin"]}</i><div><b>{c["name"]}</b><address>{c["address"]}</address></div></div>
<div class="row"><i aria-hidden="true">{ICON["phone"]}</i><div><b>Call or WhatsApp</b><span><a href="tel:+{c.get("tel","916397988191")}">{c.get("phone","+91 63979 88191")}</a></span></div></div>
<div class="row"><i aria-hidden="true">{ICON["mail"]}</i><div><b>Email</b><span><a href="mailto:{c["email"]}">{c["email"]}</a></span></div></div>
<div class="row"><i aria-hidden="true">{ICON["clock"]}</i><div style="flex:1"><b>Timings</b><table class="hours">{c["hours_rows"]}</table></div></div>
</div>'''

def book_form(c):
    opts = "".join(f"<option>{o}</option>" for o in c["options"])
    return f'''<form class="book" id="bookform" novalidate>
<label>{c.get("name_label","Your name")}<input name="name" autocomplete="name" required placeholder="{c.get("name_ph","e.g. Neha Rawat")}"></label>
<label>Phone<input name="phone" type="tel" autocomplete="tel" inputmode="tel" required placeholder="10-digit mobile"></label>
{c.get("extra_field","")}
<label>{c.get("opt_label","Treatment")}<select name="treatment">{opts}</select></label>
<label>Preferred time<select name="day"><option>As soon as possible</option><option>Weekday morning</option><option>Weekday evening</option><option>Saturday</option><option>Sunday morning</option></select></label>
<label class="full">Anything we should know? (optional)<textarea name="note" placeholder="{c.get("note_ph","")}"></textarea></label>
<button class="btn btn-primary" type="submit">{c["cta"]} <span class="arr">→</span></button>
</form>'''

def faq_html(items):
    return "".join(f'<details><summary>{q}<span class="pm">+</span></summary><p>{a}</p></details>' for q, a in items)

def faq_schema(items):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": re.sub("<.*?>", "", q), "acceptedAnswer": {"@type": "Answer", "text": re.sub("<.*?>", "", a)}} for q, a in items]}

ENGINE_JS = r"""
(function(){
"use strict";
var C=window.__CFG,root=document.documentElement,reduce=matchMedia("(prefers-reduced-motion: reduce)").matches;
function waMsg(x){return "https://wa.me/"+C.wa+"?text="+encodeURIComponent(C.greet+(x?" for "+x:"")+".");}
document.querySelectorAll("a[data-wa]").forEach(function(a){a.href=waMsg(a.getAttribute("data-wa-for")||"");a.target="_blank";a.rel="noopener";});
function setTheme(t,anim){if(anim){root.classList.add("theming");setTimeout(function(){root.classList.remove("theming")},500);}root.setAttribute("data-theme",t);try{localStorage.setItem(C.key,t)}catch(e){}document.querySelector('meta[name="theme-color"]').content=t==="dark"?C.tcDark:C.tcLight;document.querySelectorAll("[data-set-theme]").forEach(function(b){b.setAttribute("aria-pressed",String(b.dataset.setTheme===t))});}
setTheme(root.getAttribute("data-theme")||"light",false);
document.querySelectorAll("[data-set-theme]").forEach(function(b){b.addEventListener("click",function(){setTheme(b.dataset.setTheme,true)})});
document.querySelectorAll("[data-split]").forEach(function(el){
  (function walk(node){Array.prototype.slice.call(node.childNodes).forEach(function(n){
    if(n.nodeType===3){var f=document.createDocumentFragment();n.textContent.split(/(\s+)/).forEach(function(p){if(!p)return;if(/^\s+$/.test(p)){f.appendChild(document.createTextNode(p));return;}var w=document.createElement("span");w.className="w";var i=document.createElement("span");i.textContent=p;w.appendChild(i);f.appendChild(w);});n.replaceWith(f);}
    else if(n.nodeType===1&&(n.tagName==="EM"||n.classList.contains("hl"))){var w=document.createElement("span");w.className="w";var i=document.createElement("span");n.replaceWith(w);i.appendChild(n);w.appendChild(i);}
    else if(n.nodeType===1&&n.tagName!=="BR")walk(n);
  });})(el);
  el.querySelectorAll(".w>span").forEach(function(s,k){s.style.transitionDelay=(k*.07)+"s"});
});
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add("in");io.unobserve(e.target);}})},{threshold:.12,rootMargin:"0px 0px -6% 0px"});
function countUp(el){var to=+el.dataset.count;if(reduce){el.textContent=to.toLocaleString("en-IN");return;}var t0=null;function f(t){if(!t0)t0=t;var p=Math.min(1,(t-t0)/1600);el.textContent=Math.round(to*(1-Math.pow(1-p,3))).toLocaleString("en-IN");if(p<1)requestAnimationFrame(f);}requestAnimationFrame(f);}
var cio=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){countUp(e.target);cio.unobserve(e.target);}})},{threshold:.5});
function arm(s){if(!s)return;s.querySelectorAll("[data-reveal]:not(.in),[data-split]:not(.in)").forEach(function(el){io.observe(el)});s.querySelectorAll("[data-count]").forEach(function(el){if(!el.dataset.armed){el.dataset.armed=1;cio.observe(el);}});}
if(matchMedia("(hover:hover)").matches&&!reduce){document.querySelectorAll("[data-tilt]").forEach(function(c){c.addEventListener("mousemove",function(e){var r=c.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;c.style.transform="perspective(900px) rotateY("+(x*7)+"deg) rotateX("+(-y*7)+"deg) translateY(-4px)";});c.addEventListener("mouseleave",function(){c.style.transform=""});});}
var px=[].slice.call(document.querySelectorAll("[data-parallax]"));
function para(){if(reduce)return;px.forEach(function(im){var r=im.parentElement.getBoundingClientRect();if(r.bottom<0||r.top>innerHeight)return;var p=(r.top+r.height/2-innerHeight/2)/innerHeight;im.style.transform="scale(1.12) translateY("+(p*-40)+"px)";});}
var order={home:0,services:1,visit:2},current=null,nav=document.querySelector(".nav"),wipe=document.querySelector(".wipe");
function viewOf(id){var el=id&&document.getElementById(id);if(!el)return"home";var v=el.closest(".view");return v?v.dataset.view:(current||"home");}
function show(v,target,instant){
  var prev=current,changed=v!==prev;
  function swap(){
    document.querySelectorAll(".view").forEach(function(el){var on=el.dataset.view===v;el.classList.toggle("active",on);el.classList.toggle("from-left",on&&!!prev&&order[v]<order[prev]);});
    current=v;var vEl=document.getElementById("view-"+v);document.title=vEl.dataset.title;
    document.querySelectorAll(".nav-links a").forEach(function(a){a.removeAttribute("aria-current");var h=a.getAttribute("href").slice(1);if((target&&h===target)||(!target&&h===v)||(a.dataset.nav===v&&(!target||target===v)))a.setAttribute("aria-current","page");});
    arm(vEl);arm(document.querySelector(".final"));
    var t=target&&target!==v&&document.getElementById(target);
    if(t)setTimeout(function(){scrollTo({top:t.getBoundingClientRect().top+scrollY-90,behavior:changed?"auto":"smooth"})},changed?30:0);
    else scrollTo({top:0,behavior:changed?"auto":"smooth"});
    onScroll();
  }
  if(changed&&prev&&!instant&&!reduce){wipe.classList.remove("run");void wipe.offsetWidth;wipe.classList.add("run");setTimeout(swap,420);}else swap();
}
function route(instant){var id=decodeURIComponent(location.hash.slice(1));show(viewOf(id),id||null,instant);}
addEventListener("hashchange",function(){if(mm.classList.contains("open"))closeMenu(true);route(false);});
function onScroll(){if(nav)nav.classList.toggle("solid",scrollY>60);para();}
addEventListener("scroll",onScroll,{passive:true});
var mm=document.getElementById("mmenu"),burger=document.querySelector(".burger");
function openMenu(){mm.classList.add("open");mm.setAttribute("aria-hidden","false");burger.setAttribute("aria-expanded","true");history.pushState({menu:1},"");}
function closeMenu(fromPop){mm.classList.remove("open");mm.setAttribute("aria-hidden","true");burger.setAttribute("aria-expanded","false");if(!fromPop&&history.state&&history.state.menu)history.back();}
burger.addEventListener("click",openMenu);
mm.querySelector(".x").addEventListener("click",function(){closeMenu(false)});
mm.querySelectorAll("a.ml").forEach(function(a){a.addEventListener("click",function(e){e.preventDefault();closeMenu(true);history.replaceState(null,"",a.getAttribute("href"));route(false);});});
var dlg=document.getElementById("sheet");
function openSheet(k,btn){var s=C.sheets[k];if(!s)return;dlg.querySelector("#sh-t").textContent=s[0];dlg.querySelector("#sh-p").textContent=s[1];dlg.querySelector("#sh-l").innerHTML=s[2].map(function(x){return"<li>"+x+"</li>"}).join("");dlg.querySelector("#sh-price").textContent=s[3];var bi=btn&&btn.querySelector("img");var si=dlg.querySelector("#sh-img");if(bi){si.src=bi.currentSrc||bi.src;si.parentNode.style.display="";}else{si.parentNode.style.display="none";}dlg.querySelector("#sh-cta").href=waMsg(s[0]);dlg.showModal();history.pushState({sheet:1},"");}
function closeSheet(fromPop){if(!dlg.open)return;dlg.close();if(!fromPop&&history.state&&history.state.sheet)history.back();}
document.querySelectorAll("[data-sheet]").forEach(function(b){b.addEventListener("click",function(){openSheet(b.dataset.sheet,b)})});
dlg.querySelector(".close").addEventListener("click",function(){closeSheet(false)});
dlg.addEventListener("click",function(e){if(e.target===dlg)closeSheet(false)});
dlg.addEventListener("cancel",function(e){e.preventDefault();closeSheet(false)});
(function(){var y0=null;dlg.addEventListener("touchstart",function(e){y0=e.touches[0].clientY},{passive:true});dlg.addEventListener("touchend",function(e){if(y0!==null&&e.changedTouches[0].clientY-y0>110&&dlg.scrollTop<=0)closeSheet(false);y0=null},{passive:true});})();
addEventListener("popstate",function(){if(dlg.open)closeSheet(true);if(mm.classList.contains("open"))closeMenu(true);});
var tabs=[].slice.call(document.querySelectorAll(".tab"));
function pick(i){tabs.forEach(function(t,k){t.setAttribute("aria-selected",String(k===i))});var f=tabs[i].dataset.filter;document.querySelectorAll(".tcard").forEach(function(c){var on=f==="all"||c.dataset.cat===f;c.classList.toggle("hide",!on);if(on)c.classList.add("in");});}
tabs.forEach(function(t,i){t.addEventListener("click",function(){pick(i)});t.addEventListener("keydown",function(e){if(e.key==="ArrowRight"||e.key==="ArrowLeft"){var n=(i+(e.key==="ArrowRight"?1:-1)+tabs.length)%tabs.length;pick(n);tabs[n].focus();}})});
(function(){var p=document.querySelector("[data-panels]"),x0=null;if(!p)return;p.addEventListener("touchstart",function(e){var x=e.touches[0].clientX;x0=(x<24||x>innerWidth-24)?null:x},{passive:true});p.addEventListener("touchend",function(e){if(x0===null)return;var dx=e.changedTouches[0].clientX-x0;if(Math.abs(dx)>70){var i=tabs.findIndex(function(t){return t.getAttribute("aria-selected")==="true"});pick((i+(dx<0?1:-1)+tabs.length)%tabs.length);}x0=null},{passive:true});})();
document.getElementById("bookform").addEventListener("submit",function(e){e.preventDefault();var f=e.target,n=f.name.value.trim(),p=f.phone.value.trim();if(!n){f.name.focus();return;}if(!/^\+?\d[\d\s-]{8,}$/.test(p)){f.phone.focus();return;}var ex="";f.querySelectorAll("[data-extra]").forEach(function(el){if(el.value.trim())ex+="\n"+el.dataset.extra+": "+el.value.trim();});var m=C.greet+".\nName: "+n+(f.pet?"\nPet: "+f.pet.value.trim():"")+"\nPhone: "+p+ex+"\n"+C.optLabel+": "+f.treatment.value+"\nPreferred: "+f.day.value+(f.note.value.trim()?"\nNote: "+f.note.value.trim():"");window.open("https://wa.me/"+C.wa+"?text="+encodeURIComponent(m),"_blank","noopener");});
if(window.__extra)window.__extra({reduce:reduce});
route(true);
var intro=document.querySelector(".intro");
function done(){document.body.classList.add("ready");}
if(reduce||!intro){if(intro)intro.remove();document.body.classList.remove("pre");done();}
else{setTimeout(function(){intro.classList.add("gone");document.body.classList.remove("pre");setTimeout(done,C.readyDelay||450);setTimeout(function(){intro.remove()},C.removeAfter||1500);},C.introMs);}
})();
"""

def page(cfg):
    sheets_json = json.dumps(cfg["sheets"], ensure_ascii=False)
    jcfg = json.dumps({"wa": cfg.get("wa", WA), "greet": cfg["greet"], "key": cfg["key"], "tcLight": cfg["tc_light"], "tcDark": cfg["tc_dark"],
                       "introMs": cfg["intro_ms"], "readyDelay": cfg.get("ready_delay", 450), "removeAfter": cfg.get("remove_after", 1500),
                       "optLabel": cfg.get("opt_label", "Treatment"), "sheets": cfg["sheets"]}, ensure_ascii=False)
    schema = json.dumps(cfg["schema"], ensure_ascii=False)
    views = ""
    for v in ("home", "services", "visit"):
        views += f'<div class="view" data-view="{v}" id="view-{v}" data-title="{cfg["titles"][v]}">{cfg["views"][v]}</div>\n'
    html = f'''<!DOCTYPE html>
<html lang="en-IN" data-theme="{cfg.get("default_theme","light")}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{cfg["titles"]["home"]}</title>
<meta name="description" content="{cfg["desc"]}">
<link rel="canonical" href="https://YOURDOMAIN/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="{cfg["tc_light"]}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{cfg["brand"]}">
<meta property="og:title" content="{cfg["titles"]["home"]}">
<meta property="og:description" content="{cfg["desc"]}">
<meta property="og:url" content="https://YOURDOMAIN/">
<meta property="og:image" content="https://YOURDOMAIN/og.jpg">
<meta property="og:locale" content="en_IN">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{cfg["titles"]["home"]}">
<meta name="twitter:description" content="{cfg["desc"]}">
<meta name="twitter:image" content="https://YOURDOMAIN/og.jpg">
<link rel="icon" href="{cfg["favicon"]}">
<link rel="apple-touch-icon" href="{cfg["favicon"]}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="{cfg["fonts"]}" rel="stylesheet">
<script>(function(){{try{{var t=localStorage.getItem('{cfg["key"]}');if(t==='dark'||t==='light')document.documentElement.setAttribute('data-theme',t);}}catch(e){{}}}})();</script>
<script type="application/ld+json">{schema}</script>
<style>
{cfg["tokens"]}
{ENGINE_CSS}
{cfg["css"]}
</style>
{NOSCRIPT}
</head>
<body class="pre">
<a class="skip" href="#main">Skip to content</a>
{cfg["intro"]}
<div class="wipe" aria-hidden="true"></div>
<header>{cfg["nav"]}</header>
<div class="mmenu" id="mmenu" aria-hidden="true"><button class="x" type="button" aria-label="Close menu">×</button>{cfg["mmenu"]}</div>
<main id="main">
{views}
{cfg["final"]}
</main>
{cfg["footer"]}
{FAB}
<dialog class="sheet" id="sheet" aria-labelledby="sh-t"><button class="close" type="button" aria-label="Close">×</button><div class="sh-ph"><img id="sh-img" width="640" height="420" alt=""></div><div class="sh-body"><h3 id="sh-t"></h3><p id="sh-p"></p><ul id="sh-l"></ul><div class="row"><b id="sh-price"></b><a class="btn btn-primary" id="sh-cta" data-wa href="#visit">{cfg["cta"]} <span class="arr">→</span></a></div></div></dialog>
<script>window.__CFG={jcfg};</script>
<script>{cfg.get("extra_js","")}</script>
<script>{ENGINE_JS}</script>
</body>
</html>'''
    return html

def embed(html, imgdir):
    def rep(m):
        return 'data:image/webp;base64,' + base64.b64encode(open(os.path.join(imgdir, m.group(1)), 'rb').read()).decode()
    return re.sub(r'img/([\w-]+\.webp)', rep, html)
