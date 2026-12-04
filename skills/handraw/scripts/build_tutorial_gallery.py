#!/usr/bin/env python3
"""Build the offline pure-English interactive Prompt Workbench & Tutorials gallery page."""
from __future__ import annotations

import html
import json
import sys
from pathlib import Path

from brand_assets import BRAND_HEAD_TAGS
from gallery_common import IMAGE_FALLBACK_SCRIPT, SHARED_NAV_CSS, build_site_nav

SKILL = Path(__file__).resolve().parents[1]
GALLERY = SKILL / "gallery" / "tutorials.html"
STYLES_JSON = SKILL / "references" / "styles.json"
LAYOUTS_JSON = SKILL / "references" / "layouts.json"
COLORS_JSON = SKILL / "references" / "colors.json"
CHARACTERS_JSON = SKILL / "references" / "characters.json"
PROPS_JSON = SKILL / "references" / "props.json"
SCENES_JSON = SKILL / "references" / "scenes.json"
TONES_JSON = SKILL / "references" / "tones.json"

TUTORIALS = [
    {
        "id": "poster-mindset",
        "title": "Tip 1 · Universal Poster Mindset",
        "summary": "Need a dense editorial graphic beyond standard infographic templates? Treat the image as an illustrated poster: provide your facts and atmosphere, and let the Poster skill orchestrate hierarchy and typography.",
        "prompt": "Design an Ultralight Mountain Camping Packing Guide poster categorizing sleeping, cooking, and lighting gear under 8 kg total weight, in vintage outdoor workwear silkscreen style.",
    },
    {
        "id": "gacha-mode",
        "title": "Tip 2 · Smart Style Gacha",
        "summary": "Unsure which aesthetic fits best? Describe only the mood and theme with --auto (or ask for Smart Match), and Handraw pairs a harmonious style, color palette, and layout.",
        "prompt": "Smart match: Theme: Rainy London Jazz Café at twilight.",
    },
    {
        "id": "precise-assembly",
        "title": "Tip 3 · Precise Modular Assembly",
        "summary": "Combine any Style ID, Layout ID, Color ID, Mood Tone ID, and saved Character/Prop/Scene asset in a single instruction to build brand-consistent series.",
        "prompt": "Style: FD-001, Layout: SC-001, Theme color: C-01 Klein Blue, Tone: T-01, Asset: CH-001, Theme: Morning coffee ritual.",
    },
    {
        "id": "modes-rule",
        "title": "Tip 4 · Switch Pure-Image & Graphic-Text Modes",
        "summary": "Need integrated captions or editorial typography directly inside the artwork? Switch to graphic-text mode so lettering breathes natively with the illustration.",
        "prompt": "Switch to graphic-text mode",
    },
]

COPY_ICON_SVG = (
    '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect>'
    '<path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path>'
    '</svg>'
)


def _load_json(path: Path) -> list[dict[str, object]]:
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def build_html() -> str:
    styles_raw = _load_json(STYLES_JSON)
    layouts_raw = _load_json(LAYOUTS_JSON)
    colors_raw = _load_json(COLORS_JSON)
    characters_raw = _load_json(CHARACTERS_JSON)
    props_raw = _load_json(PROPS_JSON)
    scenes_raw = _load_json(SCENES_JSON)
    tones_raw = _load_json(TONES_JSON)

    styles_js = json.dumps([
        {
            "id": s["number"],
            "cat": s["number"].split("-")[0],
            "name": s["generation_name"],
            "ref": s.get("reference", ""),
            "image": f"../../../images/individual/{s['number'].split('-')[0]}/{s['number']}.webp",
        }
        for s in styles_raw
    ], ensure_ascii=False)

    layouts_js = json.dumps([
        {
            "id": l["id"],
            "cat": l["category"],
            "name": l.get("name_en") or l["name"],
            "image": l["image"],
        }
        for l in layouts_raw
    ], ensure_ascii=False)

    colors_js = json.dumps([
        {
            "id": c["id"],
            "cat": c["category"],
            "name": c["name"],
            "image": c["image"],
        }
        for c in colors_raw
    ], ensure_ascii=False)

    tones_js = json.dumps([
        {
            "id": t["id"],
            "cat": t.get("category_name", "Tone"),
            "name": t["name"],
            "desc": t.get("desc", ""),
            "image": t["image"],
        }
        for t in tones_raw
    ], ensure_ascii=False)

    assets_js = json.dumps(
        [{"id": c["id"], "kind": "character", "name": c.get("name_en") or c["name"], "image": c["image"]} for c in characters_raw]
        + [{"id": p["id"], "kind": "prop", "name": p.get("name_en") or p["name"], "image": p["image"]} for p in props_raw]
        + [{"id": s["id"], "kind": "scene", "name": s.get("name_en") or s["name"], "image": s["image"]} for s in scenes_raw],
        ensure_ascii=False,
    )

    tutorial_cards_html = "".join(
        f'<article class="tutorial-card">'
        f'<h3>{html.escape(t["title"])}</h3>'
        f'<p>{html.escape(t["summary"])}</p>'
        f'<div class="formula-box">'
        f'<code class="formula-label">{html.escape(t["prompt"])}</code>'
        f'<button type="button" class="copy-btn" data-prompt="{html.escape(t["prompt"], quote=True)}" aria-label="Copy prompt">{COPY_ICON_SVG}</button>'
        f'</div></article>'
        for t in TUTORIALS
    )

    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Prompt Workbench &amp; Tutorials - Handraw</title>
{BRAND_HEAD_TAGS}
{IMAGE_FALLBACK_SCRIPT}
<script src="../../../images/custom/custom_assets.js"></script>
<style>
:root{{color:#24211e;background:#f7f5f0;font:16px/1.5 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;--accent:#b74227;--border:#ded8cf}}
body{{margin:0}} main{{max-width:1440px;margin:auto;padding:22px 30px 44px}}
{SHARED_NAV_CSS}
h1{{margin:0 0 6px;font-size:26px;font-weight:850}} .lead{{margin:0 0 22px;color:#665f57}}
.workbench{{background:#fffdf9;border:1px solid var(--border);border-radius:14px;padding:20px;box-shadow:0 2px 10px rgba(0,0,0,0.04);margin-bottom:28px}}
.mode-bar{{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:18px}}
.mode-pill{{border:1px solid #c9c1b6;border-radius:8px;background:#fff;color:#453e37;padding:7px 14px;font:inherit;font-size:13.5px;font-weight:700;cursor:pointer}}
.mode-pill:hover{{border-color:var(--accent);color:var(--accent)}}
.mode-pill.is-active{{background:var(--accent);border-color:var(--accent);color:#fff}}
.controls-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px;margin-bottom:16px}}
.slot-card{{border:1px solid #e3dcd0;border-radius:10px;background:#fff;padding:12px}}
.slot-label{{display:block;font-size:12px;font-weight:800;color:#786f65;text-transform:uppercase;letter-spacing:.04em;margin-bottom:6px}}
.slot-select{{width:100%;padding:7px 9px;border:1px solid #cfc7bc;border-radius:7px;background:#fcfaf7;font:inherit;font-size:13.5px;color:#24211e}}
.theme-row{{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:14px}}
.theme-input{{flex:1 1 340px;padding:10px 12px;border:1px solid #cfc7bc;border-radius:8px;font:inherit;font-size:14.5px;background:#fff}}
.prompt-output-box{{background:#1e1b18;color:#f5f0e8;border-radius:10px;padding:14px 16px;display:flex;align-items:center;gap:12px;justify-content:space-between;flex-wrap:wrap}}
.prompt-output-code{{font:13.5px/1.5 ui-monospace,SFMono-Regular,Consolas,monospace;word-break:break-word;flex:1 1 300px}}
.btn-copy-main{{border:0;border-radius:8px;background:var(--accent);color:#fff;padding:9px 16px;font:inherit;font-size:13.5px;font-weight:750;cursor:pointer}}
.btn-copy-main:hover{{background:#cf4f33}}
.tutorials-list{{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:16px}}
.tutorial-card{{background:#fffdf9;border:1px solid var(--border);border-radius:12px;padding:16px 18px;display:flex;flex-direction:column;gap:10px}}
.tutorial-card h3{{margin:0;font-size:16px;font-weight:800;color:#24211e}}
.tutorial-card p{{margin:0;font-size:13.5px;color:#5c554d;flex-grow:1}}
.formula-box{{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:8px 10px;border:1px solid #dcd5ca;border-radius:8px;background:#f7f5f0}}
.formula-label{{font:12.5px/1.4 ui-monospace,SFMono-Regular,Consolas,monospace;color:#24211e;word-break:break-word}}
.copy-btn{{border:1px solid #cfc7bc;border-radius:6px;background:#fff;color:#403a34;padding:5px 7px;cursor:pointer;display:inline-flex;align-items:center}}
.copy-btn.copied{{background:#2a854a;border-color:#2a854a;color:#fff}}
@media(max-width:760px){{main{{padding:14px 16px}} .site-nav{{padding:10px 16px;flex-wrap:wrap}} .nav-right{{width:100%;margin-left:0}}}}
</style></head><body>
<header class="sticky-header">
{build_site_nav("tutorials.html")}
</header>
<main>
<h1>Interactive Prompt Workbench &amp; Tutorials</h1>
<p class="lead">Assemble modular instructions combining Styles, Layouts, Monochrome Colors, Mood Tones, and Custom Assets.</p>

<section class="workbench" aria-label="Prompt Workbench">
  <div class="mode-bar" role="group" aria-label="Generation Modes">
    <button type="button" class="mode-pill is-active" data-mode="pure">Pure Image</button>
    <button type="button" class="mode-pill" data-mode="graphic-text">Graphic-Text Mode</button>
    <button type="button" class="mode-pill" data-mode="poster">Editorial Poster</button>
    <button type="button" class="mode-pill" data-mode="article-illust">Article Illustration</button>
    <button type="button" class="mode-pill" data-mode="article-cover">Article Cover</button>
    <button type="button" class="mode-pill" data-mode="photo">Portrait &amp; Photography</button>
  </div>

  <div class="controls-grid">
    <div class="slot-card"><label class="slot-label" for="sel-style">Style (329)</label><select id="sel-style" class="slot-select"><option value="">-- Optional --</option></select></div>
    <div class="slot-card"><label class="slot-label" for="sel-layout">Layout (187)</label><select id="sel-layout" class="slot-select"><option value="">-- Optional --</option></select></div>
    <div class="slot-card"><label class="slot-label" for="sel-color">Theme Color (36)</label><select id="sel-color" class="slot-select"><option value="">-- Optional --</option></select></div>
    <div class="slot-card"><label class="slot-label" for="sel-tone">Mood Tone (16)</label><select id="sel-tone" class="slot-select"><option value="">-- Optional --</option></select></div>
    <div class="slot-card"><label class="slot-label" for="sel-asset">Asset Reference</label><select id="sel-asset" class="slot-select"><option value="">-- Optional --</option></select></div>
  </div>

  <div class="theme-row">
    <input id="theme-input" class="theme-input" type="text" value="A cozy rainy-day indie bookshop corner with a sleeping cat" placeholder="Describe your scene theme, article topic, or poster brief...">
  </div>

  <div class="prompt-output-box">
    <code id="assembled-prompt" class="prompt-output-code"></code>
    <button type="button" id="copy-assembled" class="btn-copy-main">Copy Instruction</button>
  </div>
</section>

<section class="tutorials-list" aria-label="Prompt Formulas">
  {tutorial_cards_html}
</section>
</main>
<script>
const STYLES_DATA={styles_js};
const LAYOUTS_DATA={layouts_js};
const COLORS_DATA={colors_js};
const TONES_DATA={tones_js};
let ASSETS_DATA={assets_js};
if(window.CUSTOM_ASSETS_DATA){{
  const pushAll=(arr,kind)=>(arr||[]).forEach(x=>{{if(!ASSETS_DATA.some(a=>a.id===x.id))ASSETS_DATA.push({{id:x.id,kind,name:x.name_en||x.name||x.id,image:x.image||''}});}});
  pushAll(window.CUSTOM_ASSETS_DATA.characters,'character');
  pushAll(window.CUSTOM_ASSETS_DATA.props,'prop');
  pushAll(window.CUSTOM_ASSETS_DATA.scenes,'scene');
}}

const selStyle=document.getElementById('sel-style'),selLayout=document.getElementById('sel-layout'),selColor=document.getElementById('sel-color'),selTone=document.getElementById('sel-tone'),selAsset=document.getElementById('sel-asset'),themeInput=document.getElementById('theme-input'),outputCode=document.getElementById('assembled-prompt'),copyAssembled=document.getElementById('copy-assembled'),modePills=[...document.querySelectorAll('.mode-pill')];
let currentMode='pure';

STYLES_DATA.forEach(s=>selStyle.add(new Option(`${{s.id}} · ${{s.name}}`,s.id)));
LAYOUTS_DATA.forEach(l=>selLayout.add(new Option(`${{l.id}} · ${{l.name}}`,l.id)));
COLORS_DATA.forEach(c=>selColor.add(new Option(`${{c.id}} · ${{c.name}}`,c.id)));
TONES_DATA.forEach(t=>selTone.add(new Option(`${{t.id}} · ${{t.name}}`,t.id)));
ASSETS_DATA.forEach(a=>selAsset.add(new Option(`${{a.id}} · ${{a.name}}`,a.id)));

function buildPrompt(){{
  const parts=[];
  if(currentMode==='graphic-text')parts.push('Mode: graphic-text');
  else if(currentMode==='poster')parts.push('Generate a poster prompt');
  else if(currentMode==='article-illust')parts.push('Plan article illustrations');
  else if(currentMode==='article-cover')parts.push('Design article cover (2.35:1)');
  else if(currentMode==='photo')parts.push('Editorial photography mode');
  if(selStyle.value)parts.push(`Style: ${{selStyle.value}}`);
  if(selLayout.value)parts.push(`Layout: ${{selLayout.value}}`);
  if(selColor.value)parts.push(`Color: ${{selColor.value}}`);
  if(selTone.value)parts.push(`Tone: ${{selTone.value}}`);
  if(selAsset.value)parts.push(`Asset: ${{selAsset.value}}`);
  const th=(themeInput.value||'').trim()||'Your theme here';
  parts.push(`Theme: ${{th}}`);
  outputCode.textContent=parts.join(', ');
}}

modePills.forEach(btn=>btn.addEventListener('click',()=>{{
  currentMode=btn.dataset.mode;
  modePills.forEach(b=>b.classList.toggle('is-active',b===btn));
  buildPrompt();
}}));
[selStyle,selLayout,selColor,selTone,selAsset].forEach(el=>el.addEventListener('change',buildPrompt));
themeInput.addEventListener('input',buildPrompt);

const params=new URLSearchParams(window.location.search);
if(params.get('style'))selStyle.value=params.get('style').toUpperCase();
if(params.get('layout'))selLayout.value=params.get('layout').toUpperCase();
if(params.get('color'))selColor.value=params.get('color').toUpperCase();
if(params.get('tone'))selTone.value=params.get('tone').toUpperCase();
if(params.get('asset'))selAsset.value=params.get('asset').toUpperCase();
if(!selStyle.value&&STYLES_DATA.length)selStyle.value='FD-001';
buildPrompt();

copyAssembled.addEventListener('click',async()=>{{
  await navigator.clipboard.writeText(outputCode.textContent);
  copyAssembled.textContent='Copied! ✓';
  setTimeout(()=>{{copyAssembled.textContent='Copy Instruction';}},1500);
}});

const COPY_ICON='{COPY_ICON_SVG}';
const CHECK_ICON='<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="20 6 9 17 4 12"></polyline></svg>';
document.querySelectorAll('.formula-box').forEach(box=>{{
  const btn=box.querySelector('.copy-btn');
  const label=box.querySelector('.formula-label');
  const doCopy=async()=>{{
    if(!btn||!btn.dataset.prompt)return;
    await navigator.clipboard.writeText(btn.dataset.prompt);
    btn.innerHTML=CHECK_ICON;btn.classList.add('copied');
    setTimeout(()=>{{btn.innerHTML=COPY_ICON;btn.classList.remove('copied');}},1500);
  }};
  if(btn)btn.addEventListener('click',doCopy);
  if(label){{label.style.cursor='pointer';label.addEventListener('click',doCopy);}}
}});
</script><script src="local-navigation.js" defer></script></body></html>'''


def main() -> None:
    GALLERY.parent.mkdir(parents=True, exist_ok=True)
    GALLERY.write_text(build_html(), encoding="utf-8")
    print(f"Built interactive tutorials & prompt workbench: {GALLERY}")


if __name__ == "__main__":
    main()
