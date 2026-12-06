#!/usr/bin/env python3
"""Build the offline layout gallery from canonical layout index."""
from __future__ import annotations

import html
import sys
from pathlib import Path

from brand_assets import BRAND_HEAD_TAGS
from gallery_common import IMAGE_FALLBACK_SCRIPT, SHARED_NAV_CSS, build_site_nav, img_dim_attrs
from gallery_thumbnails import write_thumbnail_fallback
from layout_library import load_layouts

SKILL = Path(__file__).resolve().parents[1]
GALLERY = SKILL / "gallery" / "layouts.html"
CATEGORIES = (
    ("social-card", "Social Cards", "Airy visual breathing room with low cognitive load, ideal for Instagram carousels, newsletters, and quote cards."),
    ("infographic", "Infographics", "Clear hierarchical logic and visual data structures, ideal for knowledge explainers, checklists, and guides."),
    ("comic-storyboard", "Comic Storyboards", "Multi-panel continuous sequential narrative with crisp camera pacing for strips and webtoons."),
    ("ip-character", "Characters & Mascots", "Character Workflow: Start with IP-002 (3-view turnaround), save it to your Custom Library, then reuse it across scenes."),
    ("ecommerce", "E-commerce", "Product hero compositions, spec sheets, lifestyle frames, and feature callout layouts."),
    ("logo", "Logo Design", "18 brand mark archetypes across symbol marks, wordmarks, emblems, monoline icons, negative space, and badges."),
)


def gallery_html(layouts: list[dict[str, object]]) -> str:
    counts = {cat: sum(l["category"] == cat for l in layouts) for cat, _, _ in CATEGORIES}
    visible = [(cat, label, desc) for cat, label, desc in CATEGORIES if counts[cat]]
    controls = "".join(
        f'<button class="filter" type="button" data-category="{cat}">{label} <span>{counts[cat]}</span></button>'
        for cat, label, _ in visible
    )
    leads_json = {cat: desc for cat, _, desc in visible}
    cards = "\n".join(
        f'<button class="layout-card" type="button" data-id="{l["id"]}" data-category="{l["category"]}" '
        f'data-image="{html.escape(str(l["image"]), quote=True)}" '
        f'data-prompt="{html.escape(str(l["prompt"]), quote=True)}" '
        f'data-name="{html.escape(str(l.get("name_en") or l["name"]), quote=True)}" '
        f'aria-label="View {l["id"]} {html.escape(str(l.get("name_en") or l["name"]), quote=True)}">'
        f'<img src="{html.escape(str(l["image"]), quote=True)}"{img_dim_attrs(str(l["image"]))} alt="{l["id"]} {html.escape(str(l.get("name_en") or l["name"]), quote=True)}" loading="lazy">'
        f'<span class="layout-info"><span class="layout-id">{l["id"]}</span>'
        f'<span class="layout-name">{html.escape(str(l.get("name_en") or l["name"]))}</span></span></button>'
        for l in layouts
    )
    import json
    leads_js = json.dumps(leads_json, ensure_ascii=False)

    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Handraw Layout Gallery</title>
{BRAND_HEAD_TAGS}
<script src="layouts-thumbnails.js"></script>{IMAGE_FALLBACK_SCRIPT}
<style>
:root{{color:#24211e;background:#f7f5f0;font:16px/1.5 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}} body{{margin:0}} main{{max-width:1440px;margin:auto;padding:18px 30px 30px}}
{SHARED_NAV_CSS}
.filter{{display:inline-flex;align-items:center;gap:6px;border:1px solid #c9c1b6;border-radius:6px;background:#fff;color:#514a43;padding:6px 14px;font:inherit;font-size:14px;font-weight:600;line-height:1.4;cursor:pointer;transition:background .15s,color .15s,border-color .15s}} .filter:hover{{border-color:#b74227;color:#b74227;background:#fff8f5}} .filter span{{display:inline-block;padding:1px 6px;border-radius:999px;background:#eee8df;color:#6b6257;font-size:12px;font-weight:700;font-variant-numeric:tabular-nums;line-height:1.2}} .filter.is-active{{border-color:#b74227;background:#b74227;color:#fff;box-shadow:0 1px 3px rgba(183,66,39,0.3)}} .filter.is-active span{{background:rgba(255,255,255,0.25);color:#fff}}
.gallery-title-bar{{display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap;margin:0 0 2px}} .gallery-title-bar h1{{margin:0;font-size:26px;font-weight:800;color:#24211e;line-height:1.2}}
.size-switcher{{display:inline-flex;align-items:center;gap:6px;background:#eee8df;padding:3px 6px;border-radius:8px;border:1px solid #dcd5ca;margin-left:auto}} .size-label{{font-size:12px;color:#786f65;font-weight:700;line-height:1;margin-left:2px}} .size-btn-group{{display:inline-flex;align-items:center;gap:3px}} .size-btn{{border:1px solid transparent;background:transparent;color:#514a43;font:inherit;font-size:12px;font-weight:750;padding:2px 8px;border-radius:5px;cursor:pointer}} .size-btn:hover{{color:#b74227;background:#ffffffa0}} .size-btn.is-active{{background:#b74227;color:#fff;border-color:#b74227}}
.lead{{margin:8px 0 20px;color:#665f57}}
.gallery{{--columns:4;--gap:18px;display:grid;grid-template-columns:repeat(var(--columns),minmax(0,1fr));gap:var(--gap);align-items:start;overflow-anchor:none}} .masonry-column{{display:flex;flex-direction:column;gap:var(--gap);min-width:0}}
.layout-card{{appearance:none;-webkit-appearance:none;display:block;box-sizing:border-box;position:relative;width:100%;height:auto;margin:0;padding:0;border:0;border-radius:12px;background:#fff;box-shadow:0 1px 5px #0002;overflow:hidden;cursor:zoom-in;text-align:left}} .layout-card:focus-visible,.filter:focus-visible,.copy:focus-visible,.close:focus-visible{{outline:3px solid #d67d4d;outline-offset:3px}}
.layout-card img{{display:block;width:100%;height:auto;background:#ede8e1}} .layout-info{{display:flex;align-items:baseline;justify-content:space-between;gap:10px;padding:10px 12px;background:#fffdf9}} .layout-id{{color:#b74227;font-weight:850;font-variant-numeric:tabular-nums;white-space:nowrap}} .layout-name{{overflow:hidden;color:#514a43;font-size:13px;text-overflow:ellipsis;white-space:nowrap}}
@media(max-width:1100px){{.gallery{{--columns:3}}}} @media(max-width:720px){{main{{padding:16px 20px 20px}} .site-nav{{padding:10px 20px;flex-wrap:wrap;gap:8px}} .nav-right{{width:100%;margin-left:0}} .sub-nav{{padding:8px 20px;overflow-x:auto}} .gallery{{--columns:2;--gap:12px}}}} @media(max-width:420px){{.gallery{{--columns:1}}}}
[data-size="1x"] .gallery{{--columns:8;--gap:10px}} [data-size="1x"] .layout-card{{border-radius:8px}} [data-size="1x"] .layout-info{{padding:6px 8px}} [data-size="1x"] .layout-id,[data-size="1x"] .layout-name{{font-size:11.5px}}
@media(max-width:1200px){{[data-size="1x"] .gallery{{--columns:6;--gap:9px}}}} @media(max-width:960px){{[data-size="1x"] .gallery{{--columns:5;--gap:8px}}}} @media(max-width:720px){{[data-size="1x"] .gallery{{--columns:4;--gap:8px}}}} @media(max-width:480px){{[data-size="1x"] .gallery{{--columns:2;--gap:6px}}}}
dialog{{width:min(94vw,1100px);max-height:92vh;overflow-y:auto;box-sizing:border-box;padding:14px;border:0;border-radius:14px;background:#171513;color:#fff;box-shadow:0 20px 70px #0008}} dialog::backdrop{{background:#000b}} dialog img{{display:block;width:auto;height:auto;max-width:100%;max-height:76vh;margin:auto;object-fit:contain;border-radius:8px}} .dialog-actions{{display:flex;align-items:center;gap:8px;flex-wrap:wrap;justify-content:flex-start;margin-top:10px}} .dialog-label{{margin:0;font-weight:700;margin-right:auto}} .copy,.close{{border:0;border-radius:7px;padding:7px 12px;font:inherit;font-size:13.5px;font-weight:600;cursor:pointer}} .copy{{background:#b74227;color:#fff}} .copy:hover{{background:#cf4f33}} .close{{background:#332f2b;color:#ded8cf}} .close:hover{{background:#47423d;color:#fff}} .dialog-tip{{margin:8px 0 0;font-size:12px;color:#a8a199;text-align:center}} [hidden]{{display:none!important}}
</style></head><body>
<header class="sticky-header">
{build_site_nav("layouts.html")}
<nav class="sub-nav filters" aria-label="Layout Categories">{controls}</nav>
</header>
<main>
<div class="gallery-title-bar">
<h1>Handraw Layout Gallery</h1>
<div class="size-switcher" role="group" aria-label="Thumbnail Size">
<span class="size-label">Size</span>
<div class="size-btn-group">
<button type="button" class="size-btn" data-size="1x">1x</button>
<button type="button" class="size-btn is-active" data-size="2x">2x</button>
</div></div></div>
<p class="lead" id="gallery-lead"></p>
<section id="gallery" class="gallery">{cards}</section>
</main>
<dialog id="preview" aria-labelledby="dialog-label"><img id="preview-image" alt=""><div class="dialog-actions"><p class="dialog-label" id="dialog-label"></p><button class="copy" id="copy" type="button">Copy Layout Prompt</button><button class="close" type="button">Close ×</button></div><p class="dialog-tip">Preview images are web-optimized; generated outputs render crisp native typography.</p></dialog>
<script>
const cards=[...document.querySelectorAll('.layout-card')],filters=[...document.querySelectorAll('.filter')],sizeBtns=[...document.querySelectorAll('.size-btn')],dialog=document.querySelector('#preview'),preview=document.querySelector('#preview-image'),label=document.querySelector('#dialog-label'),copyButton=document.querySelector('#copy'),gallery=document.querySelector('#gallery'),leadEl=document.querySelector('#gallery-lead');
const LEADS={leads_js};
let activePrompt='',activeCard=null,activeCategory='social-card',layoutFrame=0;
function scheduleLayout(){{if(!layoutFrame)layoutFrame=requestAnimationFrame(arrangeCards);}}
function arrangeCards(){{
  layoutFrame=0;
  const focused=document.activeElement;
  const prevY=window.scrollY;
  const prevH=gallery.offsetHeight;
  if(prevH>0)gallery.style.minHeight=prevH+'px';
  const count=Number(getComputedStyle(gallery).getPropertyValue('--columns'))||1;
  const gap=parseFloat(getComputedStyle(gallery).getPropertyValue('--gap'))||0;
  const colW=Math.max(120,((gallery.clientWidth||1200)-gap*(count-1))/count);
  const infoH=document.body.dataset.size==='1x'?28:40;
  const columns=Array.from({{length:count}},()=>{{const c=document.createElement('div');c.className='masonry-column';return c;}});
  const heights=Array(count).fill(0);
  cards.filter(card=>!card.hidden).forEach(card=>{{
    const index=heights.indexOf(Math.min(...heights));
    columns[index].append(card);
    const img=card.querySelector('img');
    const nw=Number(img&&img.getAttribute('width'))||(img&&img.naturalWidth)||2;
    const nh=Number(img&&img.getAttribute('height'))||(img&&img.naturalHeight)||3;
    heights[index]+=(colW*(nh/nw))+infoH+gap;
  }});
  gallery.replaceChildren(...columns);
  gallery.style.minHeight='';
  if(Math.abs(window.scrollY-prevY)>2)window.scrollTo(0,prevY);
  if(cards.includes(focused)&&!focused.hidden)focused.focus({{preventScroll:true}});
}}
function setCategory(cat){{
  activeCategory=cat;
  filters.forEach(b=>b.classList.toggle('is-active',b.dataset.category===cat));
  cards.forEach(c=>{{c.hidden=c.dataset.category!==cat;}});
  if(leadEl)leadEl.textContent=LEADS[cat]||'';
  arrangeCards();
}}
let lastWidth=-1;
new ResizeObserver(entries=>{{const w=Math.round(entries[0].contentRect.width);if(w>0&&w!==lastWidth){{lastWidth=w;scheduleLayout();}}}}).observe(gallery);
window.addEventListener('resize',scheduleLayout);
function setSize(size){{const s=['1x','2x'].includes(size)?size:'2x';document.body.dataset.size=s;localStorage.setItem('handraw_layout_size',s);sizeBtns.forEach(b=>b.classList.toggle('is-active',b.dataset.size===s));scheduleLayout();}}
sizeBtns.forEach(b=>b.addEventListener('click',()=>setSize(b.dataset.size)));
setSize(localStorage.getItem('handraw_layout_size')||'2x');
function openPreview(card){{
  activeCard=card;
  const img=card.querySelector('img');
  preview.src=(img&&img.src)?img.src:card.dataset.image;
  activePrompt=card.dataset.prompt||'';
  label.textContent=`${{card.dataset.id}} · ${{card.dataset.name}}`;
  preview.alt=`${{card.dataset.id}} ${{card.dataset.name}}`;
  copyButton.textContent='Copy Layout Prompt';
  dialog.showModal();
}}
async function copyPrompt(){{
  if(!activeCard)return;
  try{{await navigator.clipboard.writeText(activePrompt);copyButton.textContent='Copied! ✓';}}catch{{const a=document.createElement('textarea');a.value=activePrompt;a.style.position='fixed';a.style.opacity='0';document.body.append(a);a.select();document.execCommand('copy');a.remove();copyButton.textContent='Copied! ✓';}}
  setTimeout(()=>{{copyButton.textContent='Copy Layout Prompt';}},1500);
}}
filters.forEach(b=>b.addEventListener('click',()=>setCategory(b.dataset.category)));
cards.forEach(c=>c.addEventListener('click',()=>openPreview(c)));
copyButton.addEventListener('click',copyPrompt);
dialog.querySelector('.close').addEventListener('click',()=>dialog.close());
dialog.addEventListener('click',e=>{{if(e.target===dialog)dialog.close();}});
const urlCat=new URLSearchParams(window.location.search).get('cat')||(window.location.hash?window.location.hash.replace(/^#/,''):'');
if(urlCat&&filters.some(b=>b.dataset.category===urlCat))setCategory(urlCat);else setCategory('social-card');
</script><script src="local-navigation.js" defer></script></body></html>'''


def main() -> None:
    layouts = load_layouts()
    GALLERY.parent.mkdir(parents=True, exist_ok=True)
    GALLERY.write_text(gallery_html(layouts), encoding="utf-8")
    write_thumbnail_fallback(GALLERY)
    print(f"Built {len(layouts)} layouts into {GALLERY}")
    try:
        root = Path(__file__).resolve().parents[3]
        sys.path.insert(0, str(root / "scripts"))
        from build_markdown_galleries import build_layouts_md
        build_layouts_md()
    except Exception as exc:
        print(f"Notice: build_layouts_md skipped: {exc}")


if __name__ == "__main__":
    main()
