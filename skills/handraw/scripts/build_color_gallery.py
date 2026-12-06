#!/usr/bin/env python3
"""Build the offline theme colors gallery from canonical colors index."""
from __future__ import annotations

import html
import json
from pathlib import Path

from brand_assets import BRAND_HEAD_TAGS
from gallery_common import IMAGE_FALLBACK_SCRIPT, SHARED_NAV_CSS, build_site_nav, img_dim_attrs
from gallery_thumbnails import write_thumbnail_fallback

SKILL = Path(__file__).resolve().parents[1]
COLORS_JSON = SKILL / "references" / "colors.json"
GALLERY = SKILL / "gallery" / "colors.html"

CATEGORIES = (
    ("all", "All"),
    ("blue", "Classic Blue"),
    ("green", "Fresh Green"),
    ("red", "Classic Red & Vintage"),
    ("purple", "Romantic Pink & Purple"),
    ("warm", "Warm Sun & Earth"),
    ("neutral", "Classic Neutral Tones"),
)


def gallery_html(colors: list[dict[str, object]]) -> str:
    counts = {"all": len(colors)}
    for cat_id, _ in CATEGORIES[1:]:
        counts[cat_id] = sum(c["category"] == cat_id for c in colors)

    controls = "".join(
        f'<button class="filter{" is-active" if cat_id == "all" else ""}" type="button" data-category="{cat_id}">'
        f'{label} <span>{counts[cat_id]}</span></button>'
        for cat_id, label in CATEGORIES
    )

    cards = []
    for c in colors:
        name = html.escape(str(c["name"]))
        quote = html.escape(str(c["quote"]))
        prompt = html.escape(str(c["prompt"]))
        img = html.escape(str(c["image"]))
        hex_code = html.escape(str(c.get("hex", "")))
        cards.append(
            f'<article class="color-card" data-id="{c["id"]}" data-category="{c["category"]}" '
            f'data-name="{name}" data-quote="{quote}" data-prompt="{prompt}" data-image="{img}">'
            f'<button class="card-thumb-btn" type="button" aria-label="Zoom {c["id"]} {name}">'
            f'<img src="{img}"{img_dim_attrs(str(c["image"]))} alt="{c["id"]} {name}" loading="lazy">'
            f'</button>'
            f'<div class="color-swatch-bar" style="background:{hex_code}" title="{hex_code}"></div>'
            f'<div class="color-info">'
            f'<div class="color-header"><span class="color-id">{c["id"]}</span><h3 class="color-name">{name}</h3><span class="color-hex">{hex_code}</span></div>'
            f'<p class="color-quote">{quote}</p>'
            f'<button class="copy-btn" type="button">Copy Prompt</button>'
            f'</div></article>'
        )
    cards_str = "\n".join(cards)

    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Handraw Color Palettes</title>
{BRAND_HEAD_TAGS}
<script src="colors-thumbnails.js"></script>{IMAGE_FALLBACK_SCRIPT}
<style>
:root{{color:#24211e;background:#f7f5f0;font:16px/1.5 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}} body{{margin:0}} main{{max-width:1440px;margin:auto;padding:18px 30px 30px}}
{SHARED_NAV_CSS}
.filter{{display:inline-flex;align-items:center;gap:6px;border:1px solid #c9c1b6;border-radius:6px;background:#fff;color:#514a43;padding:6px 14px;font:inherit;font-size:14px;font-weight:600;line-height:1.4;cursor:pointer;transition:background .15s,color .15s,border-color .15s}} .filter:hover{{border-color:#b74227;color:#b74227;background:#fff8f5}} .filter span{{display:inline-block;padding:1px 6px;border-radius:999px;background:#eee8df;color:#6b6257;font-size:12px;font-weight:700;font-variant-numeric:tabular-nums;line-height:1.2}} .filter.is-active{{border-color:#b74227;background:#b74227;color:#fff;box-shadow:0 1px 3px rgba(183,66,39,0.3)}} .filter.is-active span{{background:rgba(255,255,255,0.25);color:#fff}}
.gallery-title-bar{{display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap;margin:0 0 2px}} .gallery-title-bar h1{{margin:0;font-size:26px;font-weight:800;color:#24211e;line-height:1.2}}
.size-switcher{{display:inline-flex;align-items:center;gap:6px;background:#eee8df;padding:3px 6px;border-radius:8px;border:1px solid #dcd5ca;margin-left:auto}} .size-label{{font-size:12px;color:#786f65;font-weight:700;line-height:1;margin-left:2px}} .size-btn-group{{display:inline-flex;align-items:center;gap:3px}} .size-btn{{border:1px solid transparent;background:transparent;color:#514a43;font:inherit;font-size:12px;font-weight:750;padding:2px 8px;border-radius:5px;cursor:pointer}} .size-btn:hover{{color:#b74227;background:#ffffffa0}} .size-btn.is-active{{background:#b74227;color:#fff;border-color:#b74227}}
.lead{{margin:8px 0 16px;color:#665f57}}
.prompt-examples{{display:flex;align-items:center;flex-wrap:wrap;gap:10px 18px;margin:0 0 22px;padding:12px 16px;border:1px solid #ded8cf;border-radius:10px;background:#fffdf9}} .prompt-examples h2{{margin:0;color:#665f57;font-size:14px;font-weight:600}} .prompt-example{{display:flex;align-items:center;gap:8px;min-width:0}} .prompt-label{{color:#71685e;font-size:13px;white-space:nowrap}} .prompt-value{{padding:4px 8px;border:1px solid #d9d2c8;border-radius:6px;background:#f7f5f0;color:#24211e;font:13px/1.4 ui-monospace,SFMono-Regular,Consolas,monospace;white-space:nowrap}}
.gallery{{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:20px;align-items:start}}
.color-card{{display:flex;flex-direction:column;box-sizing:border-box;border-radius:12px;background:#fff;box-shadow:0 2px 8px rgba(0,0,0,0.06);overflow:hidden;transition:transform .15s,box-shadow .15s}} .color-card:hover{{transform:translateY(-2px);box-shadow:0 6px 16px rgba(0,0,0,0.1)}}
.card-thumb-btn{{appearance:none;-webkit-appearance:none;display:block;width:100%;height:auto;flex-shrink:0;margin:0;padding:0;border:0;background:#ede8e1;cursor:zoom-in;overflow:hidden}} .card-thumb-btn img{{display:block;width:100%;height:auto;transition:transform .2s}} .card-thumb-btn:hover img{{transform:scale(1.02)}}
.color-swatch-bar{{height:7px;width:100%;flex-shrink:0;box-shadow:inset 0 -1px 0 rgba(0,0,0,0.06)}}
.color-info{{display:flex;flex-direction:column;flex-grow:1;padding:12px 14px;background:#fffdf9}} .color-header{{display:flex;align-items:baseline;gap:8px;margin-bottom:4px}} .color-id{{color:#b74227;font-weight:850;font-size:14px;font-variant-numeric:tabular-nums}} .color-name{{margin:0;font-size:15px;font-weight:750;color:#24211e}} .color-hex{{margin-left:auto;font:11.5px/1 ui-monospace,SFMono-Regular,Consolas,monospace;color:#8a8177}} .color-quote{{margin:0 0 12px;font-size:12.5px;color:#7a7268;line-height:1.4;flex-grow:1}}
.copy-btn{{width:100%;padding:7px 0;border:1px solid #d0c8be;border-radius:7px;background:#fcfaf7;color:#453e37;font:inherit;font-size:13px;font-weight:650;cursor:pointer;transition:all .15s;text-align:center}} .copy-btn:hover{{border-color:#b74227;background:#b74227;color:#fff}} .copy-btn.copied{{border-color:#2a854a;background:#2a854a;color:#fff}}
[data-size="1x"] .gallery{{grid-template-columns:repeat(auto-fill,minmax(110px,1fr));gap:10px}} [data-size="1x"] .color-card{{border-radius:8px}} [data-size="1x"] .color-info{{padding:6px 8px}} [data-size="1x"] .color-id{{font-size:11px}} [data-size="1x"] .color-name{{font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}} [data-size="1x"] .color-quote{{margin:0 0 6px;font-size:11px;line-height:1.3;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}} [data-size="1x"] .copy-btn{{padding:4px 0;border-radius:5px;font-size:11px}}
dialog{{width:min(94vw,900px);max-height:92vh;overflow-y:auto;box-sizing:border-box;padding:16px;border:0;border-radius:14px;background:#171513;color:#fff;box-shadow:0 20px 70px #0008}} dialog::backdrop{{background:#000b}} dialog img{{display:block;width:auto;height:auto;max-width:100%;max-height:75vh;margin:0 auto 12px;object-fit:contain;border-radius:8px}} .dialog-actions{{display:flex;align-items:center;gap:8px;flex-wrap:wrap}} .dialog-title{{margin:0;font-size:17px;font-weight:700}} .dialog-quote{{margin:4px 0 0;font-size:13px;color:#bbb}} .dialog-copy{{border:0;border-radius:7px;padding:8px 14px;background:#b74227;color:#fff;font:inherit;font-size:13.5px;font-weight:700;cursor:pointer;margin-left:auto}} .dialog-copy:hover{{background:#d64a27}} .dialog-close{{border:0;border-radius:7px;padding:8px 12px;background:#444;color:#fff;font:inherit;cursor:pointer}} [hidden]{{display:none!important}}
@media(max-width:760px){{main{{padding:14px 16px}} .site-nav{{padding:10px 16px;flex-wrap:wrap;gap:8px}} .nav-right{{width:100%;margin-left:0}} .sub-nav{{padding:8px 16px;overflow-x:auto}} .prompt-examples{{flex-direction:column;align-items:flex-start}} .prompt-value{{white-space:normal}} .gallery{{grid-template-columns:repeat(2,1fr);gap:12px}}}}
</style></head><body>
<header class="sticky-header">
{build_site_nav("colors.html")}
<nav class="sub-nav filters" aria-label="Color Categories">{controls}</nav>
</header>
<main>
<div class="gallery-title-bar">
<h1>Handraw Color Palettes</h1>
<div class="size-switcher" role="group" aria-label="Thumbnail Size">
<span class="size-label">Size</span>
<div class="size-btn-group">
<button type="button" class="size-btn" data-size="1x">1x</button>
<button type="button" class="size-btn is-active" data-size="2x">2x</button>
</div></div></div>
<p class="lead">36 curated monochrome theme colors. Click any swatch to enlarge or copy the prompt modifier directly.</p>
<section class="prompt-examples" aria-labelledby="prompt-examples-title">
<h2 id="prompt-examples-title">Prompt Examples</h2>
<div class="prompt-example"><span class="prompt-label">1 · Full Mix</span><code class="prompt-value">Style: FD-001, Layout: SC-001, Theme color: C-01 Klein Blue, Accent: C-30 Ivory, Theme: Seaside stroll.</code></div>
<div class="prompt-example"><span class="prompt-label">2 · Color Only</span><code class="prompt-value">Theme color: C-10 Sage Green, Theme: Indoor potted plants on an oak desk.</code></div>
</section>
<section id="gallery" class="gallery">{cards_str}</section>
</main>
<dialog id="preview" aria-labelledby="dialog-title">
<img id="preview-image" alt="">
<div class="dialog-actions">
<div><h3 class="dialog-title" id="dialog-title"></h3><p class="dialog-quote" id="dialog-quote"></p></div>
<button class="dialog-copy" id="dialog-copy-btn" type="button">Copy Prompt</button>
<button class="dialog-close" type="button">Close ×</button>
</div></dialog>
<script>
const cards=[...document.querySelectorAll('.color-card')],filters=[...document.querySelectorAll('.filter')],sizeBtns=[...document.querySelectorAll('.size-btn')],dialog=document.querySelector('#preview'),preview=document.querySelector('#preview-image'),dialogTitle=document.querySelector('#dialog-title'),dialogQuote=document.querySelector('#dialog-quote'),dialogCopyBtn=document.querySelector('#dialog-copy-btn'),dialogCloseBtn=dialog.querySelector('.dialog-close');
let activeCard=null;
function setCategory(cat){{filters.forEach(b=>b.classList.toggle('is-active',b.dataset.category===cat));cards.forEach(c=>{{c.hidden=cat!=='all'&&c.dataset.category!==cat;}});}}
filters.forEach(b=>b.addEventListener('click',()=>setCategory(b.dataset.category)));
function copyText(text,btn){{navigator.clipboard.writeText(text).then(()=>{{const o=btn.textContent;btn.textContent='Copied! ✓';btn.classList.add('copied');setTimeout(()=>{{btn.textContent=o;btn.classList.remove('copied');}},1500);}}).catch(()=>prompt('Copy prompt:',text));}}
cards.forEach(card=>{{
  card.querySelector('.card-thumb-btn').addEventListener('click',()=>{{
    activeCard=card;
    const img=card.querySelector('img');
    preview.src=(img&&img.src)?img.src:card.dataset.image;
    dialogTitle.textContent=`${{card.dataset.id}} · ${{card.dataset.name}}`;
    dialogQuote.textContent=card.dataset.quote;
    dialog.showModal();
  }});
  const btn=card.querySelector('.copy-btn');
  btn.addEventListener('click',e=>{{e.stopPropagation();copyText(card.dataset.prompt,btn);}});
}});
dialogCopyBtn.addEventListener('click',()=>{{if(activeCard)copyText(activeCard.dataset.prompt,dialogCopyBtn);}});
dialogCloseBtn.addEventListener('click',()=>dialog.close());
dialog.addEventListener('click',e=>{{if(e.target===dialog)dialog.close();}});
function setSize(size){{const s=['1x','2x'].includes(size)?size:'2x';document.body.dataset.size=s;localStorage.setItem('handraw_color_size',s);sizeBtns.forEach(b=>b.classList.toggle('is-active',b.dataset.size===s));}}
sizeBtns.forEach(b=>b.addEventListener('click',()=>setSize(b.dataset.size)));
setSize(localStorage.getItem('handraw_color_size')||'2x');
</script><script src="local-navigation.js" defer></script></body></html>'''


def main() -> None:
    if not COLORS_JSON.exists():
        raise SystemExit(f"Missing {COLORS_JSON}")
    colors = json.loads(COLORS_JSON.read_text(encoding="utf-8"))
    GALLERY.parent.mkdir(parents=True, exist_ok=True)
    GALLERY.write_text(gallery_html(colors), encoding="utf-8")
    write_thumbnail_fallback(GALLERY)
    print(f"Built {len(colors)} colors into {GALLERY.relative_to(SKILL.parent.parent)}")


if __name__ == "__main__":
    main()
