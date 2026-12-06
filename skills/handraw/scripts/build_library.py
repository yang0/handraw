#!/usr/bin/env python3
"""Build the adaptive waterfall style gallery from styles.json."""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

from brand_assets import BRAND_HEAD_TAGS
from gallery_common import IMAGE_FALLBACK_SCRIPT, SHARED_NAV_CSS, build_site_nav, img_dim_attrs
from gallery_thumbnails import write_thumbnail_fallback

ROOT = Path(__file__).resolve().parents[3]
SKILL = Path(__file__).resolve().parents[1]
STYLE_JSON = SKILL / "references" / "styles.json"
GALLERY = SKILL / "gallery" / "index.html"
VERSION_FILE = SKILL / "references" / "version.json"
REMOTE_VERSION_URL = "https://raw.githubusercontent.com/yang0/handraw/main/skills/handraw/references/version.json"
UPDATE_COMMAND = "Please update the Handraw skill from https://github.com/yang0/handraw"

GROUPS = (
    ("all", "All"),
    ("FA", "Editorial Humor"),
    ("FB", "Picture Books"),
    ("FC", "Modern Graphic"),
    ("FD", "Japanese Contemporary"),
    ("FE", "Heritage Print"),
    ("FF", "3D Clay & Paper"),
    ("FG", "Anime & Cel"),
    ("FH", "Mixed Media"),
    ("FI", "Realistic Photography"),
)

GROUP_LABELS = {
    "FA": "Editorial & Humor Doodle",
    "FB": "Picture Book & Watercolor",
    "FC": "Modern Graphic & Pop",
    "FD": "Japanese Contemporary & Manga",
    "FE": "Heritage Print & Folklore",
    "FF": "3D Clay, Felt & Papercraft",
    "FG": "Anime, Cel Animation & Retro Game",
    "FH": "Mixed Media & Impasto Arts",
    "FI": "Realistic, Photography & Cinematic",
}


def load_version() -> str:
    if VERSION_FILE.exists():
        try:
            data = json.loads(VERSION_FILE.read_text(encoding="utf-8"))
            return str(data.get("version", "1.0.0"))
        except Exception:
            pass
    return "1.0.0"


def individual_image_path(number: str) -> str:
    cat = number.split("-")[0]
    return f"../../../images/individual/{cat}/{number}.webp"


def gallery_html(styles: list[dict[str, str]]) -> str:
    total_count = len(styles)
    version = load_version()

    counts = {"all": total_count}
    for g, _ in GROUPS[1:]:
        counts[g] = sum(str(s["number"]).startswith(f"{g}-") for s in styles)

    controls = "".join(
        f'<button class="filter{" is-active" if group == "all" else ""}" type="button" data-group="{group}">'
        f'{label} <span>{counts[group]}</span></button>'
        for group, label in GROUPS
    )

    group_sections = []
    for idx, (g, _) in enumerate(GROUPS[1:]):
        g_styles = [s for s in styles if str(s["number"]).startswith(f"{g}-")]
        if not g_styles:
            continue
        g_cards = []
        for s in g_styles:
            num = s["number"]
            gen_name = s["generation_name"]
            ref = s["reference"]
            traits = s["traits"]
            img_src = individual_image_path(num)
            ref_html = (
                f'<span class="style-ref">{html.escape(ref)}</span>'
                if ref and ref.strip().lower() != gen_name.strip().lower()
                else ""
            )
            title_suffix = f" ({html.escape(ref, quote=True)})" if ref and ref.strip().lower() != gen_name.strip().lower() else ""
            g_cards.append(
                f'<button class="style-card" type="button" data-number="{num}" data-group="{g}" '
                f'data-image="{img_src}" data-name="{html.escape(gen_name, quote=True)}" '
                f'data-reference="{html.escape(ref, quote=True)}" data-traits="{html.escape(traits, quote=True)}" '
                f'title="#{num} · {html.escape(gen_name, quote=True)}{title_suffix}" '
                f'aria-label="View #{num} {html.escape(gen_name, quote=True)}">'
                f'<img src="{img_src}"{img_dim_attrs(img_src)} alt="#{num} {html.escape(gen_name, quote=True)}" loading="lazy">'
                f'<span class="style-info"><span class="style-header"><span class="style-num">#{num}</span>'
                f'<span class="style-group-pill">{g}</span></span>'
                f'<span class="style-name">{html.escape(gen_name)}</span>'
                f'{ref_html}</span></button>'
            )
        title = GROUP_LABELS.get(g, g)
        first_cls = " is-first" if idx == 0 else ""
        group_sections.append(
            f'<section class="style-group{first_cls}" data-group="{g}">'
            f'<div class="group-header"><span class="group-badge">{g}</span>'
            f'<h2 class="group-title">{g} · {html.escape(title)} <span class="group-count">({len(g_styles)})</span></h2></div>'
            f'<div class="gallery group-gallery">{"".join(g_cards)}</div></section>'
        )
    gallery_groups = "\n".join(group_sections)

    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Handraw Style Gallery</title>
{BRAND_HEAD_TAGS}
<script src="index-thumbnails.js"></script>{IMAGE_FALLBACK_SCRIPT}
<style>
:root{{color:#24211e;background:#f7f5f0;font:16px/1.5 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}} body{{margin:0}} main{{max-width:1440px;margin:auto;padding:18px 30px 30px}}
{SHARED_NAV_CSS}
.filter{{display:inline-flex;align-items:center;gap:6px;border:1px solid #c9c1b6;border-radius:6px;background:#fff;color:#514a43;padding:6px 14px;font:inherit;font-size:14px;font-weight:600;line-height:1.4;cursor:pointer;transition:background .15s,color .15s,border-color .15s}} .filter:hover{{border-color:#b74227;color:#b74227;background:#fff8f5}} .filter span{{display:inline-block;padding:1px 6px;border-radius:999px;background:#eee8df;color:#6b6257;font-size:12px;font-weight:700;font-variant-numeric:tabular-nums;line-height:1.2}} .filter.is-active{{border-color:#b74227;background:#b74227;color:#fff;box-shadow:0 1px 3px rgba(183,66,39,0.3)}} .filter.is-active span{{background:rgba(255,255,255,0.25);color:#fff}}
.gallery-title-bar{{display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap;margin:0 0 2px}} .gallery-title-bar h1{{margin:0;font-size:26px;font-weight:800;color:#24211e;line-height:1.2}}
.size-switcher{{display:inline-flex;align-items:center;gap:6px;background:#eee8df;padding:3px 6px;border-radius:8px;border:1px solid #dcd5ca;margin-left:auto}} .size-label{{font-size:12px;color:#786f65;font-weight:700;line-height:1;margin-left:2px}} .size-btn-group{{display:inline-flex;align-items:center;gap:3px}} .size-btn{{border:1px solid transparent;background:transparent;color:#514a43;font:inherit;font-size:12px;font-weight:750;padding:2px 8px;border-radius:5px;cursor:pointer}} .size-btn:hover{{color:#b74227;background:#ffffffa0}} .size-btn.is-active{{background:#b74227;color:#fff;border-color:#b74227}}
.lead{{margin:8px 0 16px;color:#665f57}}
.prompt-examples{{display:flex;align-items:center;flex-wrap:wrap;gap:10px 18px;margin:12px 0 20px}} .prompt-examples h2{{margin:0;color:#665f57;font-size:14px;font-weight:600}} .prompt-example{{display:flex;align-items:center;gap:8px;min-width:0}} .prompt-label{{color:#71685e;font-size:13px;white-space:nowrap}} .prompt-value{{padding:5px 8px;border:1px solid #d9d2c8;border-radius:6px;background:#fffdf9;color:#24211e;font:13px/1.4 ui-monospace,SFMono-Regular,Consolas,monospace;white-space:nowrap}}
.prompt-notice{{width:100%;box-sizing:border-box;margin:2px 0 0;padding:9px 13px;border:1px solid #ded8cf;border-left:4px solid #d67d4d;border-radius:8px;background:#fff;color:#514a43;font-size:13.5px;line-height:1.6}} .prompt-notice a{{color:#b74227;font-weight:700;text-decoration:underline;text-underline-offset:2px}}
.update-status{{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:14px 0 18px;padding:9px 12px;border-left:3px solid #b74227;background:#fff0eb;color:#7f3022;font-size:14px}} .update-status button{{border:1px solid currentColor;border-radius:6px;background:transparent;color:inherit;padding:4px 8px;font:inherit;cursor:pointer}}
.gallery-root{{display:block}} .style-group{{margin-top:32px}} .style-group.is-first,.is-filtered .style-group{{margin-top:10px}} .group-header{{display:flex;align-items:center;gap:8px;padding-top:18px;border-top:1px dashed #dcd5ca;margin-bottom:12px}} .style-group.is-first .group-header,.is-filtered .group-header{{border-top:none;padding-top:0}} .group-badge{{display:inline-flex;align-items:center;justify-content:center;width:22px;height:22px;background:#b74227;color:#fff;font-size:12px;font-weight:800;border-radius:5px;line-height:1;flex-shrink:0}} .group-title{{margin:0;font-size:14px;font-weight:700;color:#3b352f;display:flex;align-items:baseline;gap:6px}} .group-count{{font-size:12px;color:#8c8276;font-weight:600}}
.gallery{{--columns:14;--gap:8px;display:grid;grid-template-columns:repeat(var(--columns),minmax(0,1fr));gap:var(--gap);align-items:start}} .masonry-column{{display:flex;flex-direction:column;gap:var(--gap);min-width:0}}
.style-card{{appearance:none;-webkit-appearance:none;display:block;box-sizing:border-box;position:relative;width:100%;height:auto;margin:0;padding:0;border:0;border-radius:6px;background:#fff;box-shadow:0 1px 3px #0000001f;overflow:hidden;cursor:zoom-in;text-align:left;transition:transform .15s ease,box-shadow .15s ease}} .style-card:hover{{transform:scale(1.04);z-index:5;box-shadow:0 4px 12px rgba(0,0,0,0.18)}}
.style-card img{{display:block;width:100%;height:auto;background:#ede8e1}} .style-info{{display:block;padding:4px 5px;background:#fffdf9}} .style-header{{display:flex;align-items:center;justify-content:space-between;margin-bottom:1px}} .style-num{{color:#b74227;font-weight:850;font-size:11px;font-variant-numeric:tabular-nums;line-height:1.2}} .style-group-pill{{font-size:9px;font-weight:700;color:#857b70;background:#eee9e0;padding:0 3px;border-radius:2px;line-height:1.2}} .style-name{{display:block;font-weight:700;font-size:10.5px;color:#24211e;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;line-height:1.25}} .style-ref{{display:block;font-size:9.5px;color:#786f65;margin-top:1px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;line-height:1.2}}
[data-size="2x"] .gallery{{--columns:7;--gap:10px}} [data-size="2x"] .style-info{{padding:6px 7px}} [data-size="2x"] .style-num{{font-size:12px}} [data-size="2x"] .style-name{{font-size:12px}} [data-size="2x"] .style-ref{{font-size:11px}}
[data-size="3x"] .gallery{{--columns:5;--gap:12px}} [data-size="3x"] .style-info{{padding:8px 9px}} [data-size="3x"] .style-num{{font-size:13px}} [data-size="3x"] .style-name{{font-size:13px}} [data-size="3x"] .style-ref{{font-size:12px}}
[data-size="4x"] .gallery{{--columns:3;--gap:14px}} [data-size="4x"] .style-info{{padding:9px 11px}} [data-size="4x"] .style-num{{font-size:14px}} [data-size="4x"] .style-name{{font-size:14px}} [data-size="4x"] .style-ref{{font-size:12.5px}}
@media(max-width:1200px){{.gallery{{--columns:11}} [data-size="2x"] .gallery{{--columns:6}} [data-size="3x"] .gallery{{--columns:4}}}}
@media(max-width:760px){{main{{padding:14px 16px}} .site-nav{{padding:10px 16px;flex-wrap:wrap;gap:8px}} .nav-right{{width:100%;margin-left:0}} .sub-nav{{padding:8px 16px;overflow-x:auto}} .prompt-examples{{flex-direction:column;align-items:flex-start}} .prompt-value{{white-space:normal}} .gallery{{--columns:7}} [data-size="2x"] .gallery{{--columns:4}} [data-size="3x"] .gallery{{--columns:3}} [data-size="4x"] .gallery{{--columns:2}}}}
dialog#preview{{width:min(94vw,960px);max-height:92vh;overflow-y:auto;padding:18px;border:0;border-radius:14px;background:#171513;color:#fff;box-shadow:0 20px 70px #0008;box-sizing:border-box}} dialog::backdrop{{background:#000b}} .dialog-content{{display:flex;flex-direction:column}} .dialog-image-box{{display:flex;align-items:center;justify-content:center;overflow:visible}} dialog img{{display:block;width:auto;height:auto;max-width:100%;max-height:58vh;margin:auto;object-fit:contain;border-radius:8px}} .dialog-body{{margin-top:12px;display:flex;flex-direction:column;gap:8px;flex-shrink:0}} .dialog-title-row{{display:flex;align-items:baseline;justify-content:space-between;gap:12px;flex-wrap:wrap}} .dialog-title{{margin:0;font-size:17px;font-weight:700;color:#fff}} .dialog-ref{{font-size:13.5px;color:#c4bbb0}} .dialog-traits{{background:#23201d;border:1px solid #3d3731;border-radius:8px;padding:9px 12px;font-size:13px;line-height:1.5;color:#ded8cf;max-height:14vh;overflow-y:auto}} .dialog-actions{{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-top:4px}} .copy,.close{{border:0;border-radius:7px;padding:7px 12px;font:inherit;font-size:13.5px;font-weight:600;cursor:pointer}} .copy{{background:#b74227;color:#fff}} .copy:hover{{background:#cf4f33}} .copy-secondary{{background:#38332c;color:#ded8cf;border:1px solid #544d44}} .close{{background:#332f2b;color:#ded8cf;margin-left:auto}} .dialog-tip{{margin:6px 0 0;font-size:12px;color:#8e877e;text-align:center}} .visually-hidden{{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}} [hidden]{{display:none!important}}
</style></head>
<body>
<header class="sticky-header">
{build_site_nav("index.html")}
<nav class="sub-nav filters" aria-label="Style Categories">{controls}</nav>
</header>
<main data-local-version="{version}" data-remote-version-url="{REMOTE_VERSION_URL}">
<div class="gallery-title-bar">
<h1>Handraw Style Gallery</h1>
<div class="size-switcher" role="group" aria-label="Thumbnail Size">
<span class="size-label">Size</span>
<div class="size-btn-group">
<button type="button" class="size-btn is-active" data-size="1x">1x</button>
<button type="button" class="size-btn" data-size="2x">2x</button>
<button type="button" class="size-btn" data-size="3x">3x</button>
<button type="button" class="size-btn" data-size="4x">4x</button>
</div></div></div>
<p class="lead">Browse {total_count} copyright-safe artistic styles. Click any card to inspect full traits and copy generation commands.</p>
<section class="prompt-examples" aria-labelledby="prompt-examples-title">
<h2 id="prompt-examples-title">Prompt Examples</h2>
<div class="prompt-example"><span class="prompt-label">1 · Style Prompt</span><code class="prompt-value">Style: FA-001, Theme: A young girl eating ice cream</code></div>
<div class="prompt-example"><span class="prompt-label">2 · Text + Image Mode</span><code class="prompt-value">Switch to text + image mode</code></div>
<div class="prompt-example"><span class="prompt-label">3 · Editorial Poster</span><code class="prompt-value">Generate a poster prompt for theme: Autumn Jazz Night</code></div>
<div class="prompt-notice">Follow <a href="https://x.com/yang02010" target="_blank" rel="noopener noreferrer">@yang02010 on X</a> or star <a href="https://github.com/yang0/handraw" target="_blank" rel="noopener noreferrer">yang0/handraw on GitHub</a> for new style drops and updates.</div>
</section>
<section id="update-status" class="update-status" role="status" aria-live="polite" hidden></section>
<h2 class="visually-hidden">Style Index ({total_count})</h2>
<section id="gallery" class="gallery-root">{gallery_groups}</section>
</main>
<dialog id="preview" aria-labelledby="dialog-title">
<div class="dialog-content">
<div class="dialog-image-box"><img id="preview-image" alt=""></div>
<div class="dialog-body">
<div class="dialog-title-row"><h3 class="dialog-title" id="dialog-title"></h3><span class="dialog-ref" id="dialog-ref"></span></div>
<div class="dialog-traits" id="dialog-traits"></div>
<div class="dialog-actions">
<button class="copy" id="copy-cmd" type="button">Copy Style Command</button>
<button class="copy copy-secondary" id="copy-traits" type="button">Copy Visual Traits</button>
<button class="close" type="button">Close ×</button>
</div></div>
<p class="dialog-tip">Preview thumbnails are web-optimized; generated outputs render full crisp detail.</p>
</div></dialog>
<script>
const cards=[...document.querySelectorAll('.style-card')],filters=[...document.querySelectorAll('.filter')],sizeBtns=[...document.querySelectorAll('.size-btn')],dialog=document.querySelector('#preview'),preview=document.querySelector('#preview-image'),dialogTitle=document.querySelector('#dialog-title'),dialogRef=document.querySelector('#dialog-ref'),dialogTraits=document.querySelector('#dialog-traits'),copyCmdBtn=document.querySelector('#copy-cmd'),copyTraitsBtn=document.querySelector('#copy-traits'),gallery=document.querySelector('#gallery'),groupGalleries=[...document.querySelectorAll('.group-gallery')],styleGroups=[...document.querySelectorAll('.style-group')],mainElem=document.querySelector('main'),updateStatus=document.querySelector('#update-status'),localVersion=mainElem.dataset.localVersion||'1.0.0',remoteVersionUrl=mainElem.dataset.remoteVersionUrl,updateCommand='{UPDATE_COMMAND}';
let activeCard=null,layoutFrame=0;
function scheduleLayout(){{if(!layoutFrame)layoutFrame=requestAnimationFrame(arrangeCards);}}
function arrangeCards(){{
  layoutFrame=0;
  const prevY=window.scrollY;
  const prevH=gallery.offsetHeight;
  if(prevH>0)gallery.style.minHeight=prevH+'px';
  groupGalleries.forEach(grid=>{{
    if(grid.closest('.style-group').hidden)return;
    const count=Number(getComputedStyle(grid).getPropertyValue('--columns'))||1;
    const gap=parseFloat(getComputedStyle(grid).getPropertyValue('--gap'))||0;
    const colW=Math.max(80,((grid.clientWidth||1200)-gap*(count-1))/count);
    const all=[...(grid.dataset.arranged?grid._cards:grid.querySelectorAll('.style-card'))];
    if(!grid._cards){{grid._cards=all;grid.dataset.arranged='1';}}
    const columns=Array.from({{length:count}},()=>{{const c=document.createElement('div');c.className='masonry-column';return c;}});
    const heights=Array(count).fill(0);
    all.forEach(card=>{{
      const i=heights.indexOf(Math.min(...heights));
      columns[i].append(card);
      const img=card.querySelector('img');
      const nw=Number(img&&img.getAttribute('width'))||(img&&img.naturalWidth)||1;
      const nh=Number(img&&img.getAttribute('height'))||(img&&img.naturalHeight)||1;
      heights[i]+=(colW*(nh/nw))+64+gap;
    }});
    grid.replaceChildren(...columns);
  }});
  gallery.style.minHeight='';
  if(Math.abs(window.scrollY-prevY)>2)window.scrollTo(0,prevY);
}}
function setCategory(group){{
  filters.forEach(b=>b.classList.toggle('is-active',b.dataset.group===group));
  gallery.classList.toggle('is-filtered',group!=='all');
  styleGroups.forEach(s=>{{s.hidden=group!=='all'&&s.dataset.group!==group;}});
  arrangeCards();
}}
let lastWidth=-1;
new ResizeObserver(entries=>{{const w=Math.round(entries[0].contentRect.width);if(w>0&&w!==lastWidth){{lastWidth=w;scheduleLayout();}}}}).observe(gallery);
window.addEventListener('resize',scheduleLayout);
function openPreview(card){{
  activeCard=card;
  const img=card.querySelector('img');
  preview.src=(img&&img.src)?img.src:card.dataset.image;
  dialogTitle.textContent=`#${{card.dataset.number}} · ${{card.dataset.name}}`;
  const refVal=(card.dataset.reference||'').trim();
  const nameVal=(card.dataset.name||'').trim();
  dialogRef.textContent=(refVal&&refVal.toLowerCase()!==nameVal.toLowerCase())?`Aesthetic: ${{refVal}}`:'';
  dialogTraits.textContent=card.dataset.traits||'';
  preview.alt=`#${{card.dataset.number}} ${{card.dataset.name}}`;
  copyCmdBtn.textContent='Copy Style Command';
  copyTraitsBtn.textContent='Copy Visual Traits';
  dialog.showModal();
}}
async function copyText(text,btn){{
  try{{await navigator.clipboard.writeText(text);btn.textContent='Copied! ✓';}}catch{{const a=document.createElement('textarea');a.value=text;a.style.position='fixed';a.style.opacity='0';document.body.append(a);a.select();document.execCommand('copy');a.remove();btn.textContent='Copied! ✓';}}
  setTimeout(()=>{{copyCmdBtn.textContent='Copy Style Command';copyTraitsBtn.textContent='Copy Visual Traits';}},1500);
}}
copyCmdBtn.addEventListener('click',()=>{{if(activeCard)copyText(`Style: ${{activeCard.dataset.number}}, Theme: `,copyCmdBtn);}});
copyTraitsBtn.addEventListener('click',()=>{{if(activeCard)copyText(activeCard.dataset.traits||'',copyTraitsBtn);}});
filters.forEach(b=>b.addEventListener('click',()=>setCategory(b.dataset.group)));
cards.forEach(c=>c.addEventListener('click',()=>openPreview(c)));
dialog.querySelector('.close').addEventListener('click',()=>dialog.close());
dialog.addEventListener('click',e=>{{if(e.target===dialog)dialog.close();}});
function setSize(size){{const s=['1x','2x','3x','4x'].includes(size)?size:'1x';document.body.dataset.size=s;localStorage.setItem('handraw_gallery_size',s);sizeBtns.forEach(b=>b.classList.toggle('is-active',b.dataset.size===s));scheduleLayout();}}
sizeBtns.forEach(b=>b.addEventListener('click',()=>setSize(b.dataset.size)));
setSize(new URLSearchParams(window.location.search).get('size')||localStorage.getItem('handraw_gallery_size')||'1x');
const urlCat=new URLSearchParams(window.location.search).get('cat')||(window.location.hash?window.location.hash.replace(/^#/,''):'');
if(urlCat&&filters.some(b=>b.dataset.group===urlCat))setCategory(urlCat);else setCategory('all');
function isNewerVersion(remote,local){{const c=s=>String(s).replace(/^v/i,''),r=c(remote).split('.').map(n=>parseInt(n,10)||0),l=c(local).split('.').map(n=>parseInt(n,10)||0);for(let i=0;i<Math.max(r.length,l.length);i++){{if((r[i]||0)>(l[i]||0))return true;if((r[i]||0)<(l[i]||0))return false;}}return false;}}
async function checkRepositoryUpdate(){{
  try{{
    const res=await fetch(remoteVersionUrl);if(!res.ok)return;
    const d=await res.json();const rv=typeof d==='object'&&d!==null?(d.version||''):String(d);
    if(rv&&isNewerVersion(rv,localVersion)){{
      updateStatus.hidden=false;
      const h=document.createElement('strong'),m=document.createElement('span'),b=document.createElement('button');
      h.textContent=`Style library update available (v${{rv}})`;
      m.textContent=' Pull the latest release from GitHub.';
      b.type='button';b.textContent='Copy Update Command';
      b.addEventListener('click',async()=>{{await navigator.clipboard.writeText(updateCommand);b.textContent='Copied!';}});
      updateStatus.replaceChildren(h,m,b);
    }}
  }}catch{{}}
}}
checkRepositoryUpdate();
</script><script src="local-navigation.js" defer></script></body></html>'''


def main() -> None:
    if not STYLE_JSON.exists():
        raise SystemExit(f"Missing {STYLE_JSON}")
    styles = json.loads(STYLE_JSON.read_text(encoding="utf-8"))
    if len(styles) < 329:
        raise SystemExit(f"Expected at least 329 styles, got {len(styles)}")
    cat_counts: dict[str, int] = {}
    for item in styles:
        m = re.match(r"^([A-Za-z]{2})-(\d{3})$", item["number"])
        if not m:
            raise SystemExit(f"Invalid style number format: {item['number']}")
        cat, idx = m.group(1), int(m.group(2))
        expected_idx = cat_counts.get(cat, 0) + 1
        if idx != expected_idx:
            raise SystemExit(f"Non-continuous style number in category {cat}: expected {cat}-{expected_idx:03}, got {item['number']}")
        cat_counts[cat] = idx

    GALLERY.parent.mkdir(parents=True, exist_ok=True)
    GALLERY.write_text(gallery_html(styles), encoding="utf-8")
    write_thumbnail_fallback(GALLERY)
    print(f"Built {len(styles)} styles into adaptive waterfall gallery.")
    try:
        sys.path.insert(0, str(ROOT / "scripts"))
        from build_markdown_galleries import build_styles_md
        build_styles_md()
    except Exception as exc:
        print(f"Notice: build_styles_md skipped: {exc}")


if __name__ == "__main__":
    main()
