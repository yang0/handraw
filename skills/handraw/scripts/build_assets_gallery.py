#!/usr/bin/env python3
"""Build the offline pure-English custom assets library gallery (characters, props, scenes)."""
from __future__ import annotations

import html
import json
import sys
from pathlib import Path

from brand_assets import BRAND_HEAD_TAGS
from gallery_common import IMAGE_FALLBACK_SCRIPT, SHARED_NAV_CSS, build_site_nav, img_dim_attrs
from gallery_thumbnails import write_thumbnail_fallback

SKILL = Path(__file__).resolve().parents[1]
CHARACTERS_JSON = SKILL / "references" / "characters.json"
PROPS_JSON = SKILL / "references" / "props.json"
SCENES_JSON = SKILL / "references" / "scenes.json"
OUTPUT_HTML = SKILL / "gallery" / "assets.html"
REDIRECT_HTML = SKILL / "gallery" / "characters.html"


def load_json_list(path: Path) -> list[dict[str, object]]:
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def render_cards(items: list[dict[str, object]], category_label: str) -> str:
    if not items:
        return ""
    cards = []
    for item in items:
        item_id = html.escape(str(item.get("id", "")))
        name_en = html.escape(str(item.get("name_en") or item.get("name", "")))
        img_src = html.escape(str(item.get("image", "")))
        tags = item.get("tags", [])
        tags_html = "".join(f'<span class="char-tag">{html.escape(str(t))}</span>' for t in tags)
        is_custom = bool(item.get("is_custom"))
        badge_cls = "custom-badge" if is_custom else "preset-badge"
        badge_text = "Custom Asset" if is_custom else "Official Preset"

        cards.append(f'''<article class="char-card" data-id="{item_id}" data-name="{name_en}" data-image="{img_src}">
  <div class="char-thumb-wrap" tabindex="0" role="button" aria-label="View {name_en} reference sheet">
    <img src="{img_src}"{img_dim_attrs(str(item.get("image", "")))} alt="{name_en}" loading="lazy">
    <span class="view-badge">{category_label}</span>
  </div>
  <div class="char-card-body">
    <div class="char-card-header">
      <span class="char-id">{item_id}</span>
      <span class="char-status-badge {badge_cls}">{badge_text}</span>
    </div>
    <h3 class="char-name">{name_en}</h3>
    <div class="char-tags">{tags_html}</div>
    <div class="char-card-actions">
      <button type="button" class="btn-action preview-btn">Enlarge</button>
      <a class="btn-action use-char-btn" href="tutorials.html?asset={item_id}">Use in Prompt</a>
    </div>
  </div>
</article>''')
    return "\n".join(cards)


def build_assets_gallery() -> None:
    characters = load_json_list(CHARACTERS_JSON)
    props = load_json_list(PROPS_JSON)
    scenes = load_json_list(SCENES_JSON)

    try:
        scripts_dir = str(Path(__file__).resolve().parent)
        if scripts_dir not in sys.path:
            sys.path.insert(0, scripts_dir)
        import custom_library_manager
        custom_library_manager.export_custom_assets_js()
    except Exception:
        pass

    char_cards_str = render_cards(characters, "Character Sheet")
    prop_cards_str = render_cards(props, "Prop Sheet")
    scene_cards_str = render_cards(scenes, "Scene Sheet")

    page_html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Custom Asset Library - Handraw</title>
{BRAND_HEAD_TAGS}
<script src="assets-thumbnails.js"></script>{IMAGE_FALLBACK_SCRIPT}
<script src="../../../images/custom/custom_assets.js"></script>
<style>
:root {{
  color: #24211e; background: #f7f5f0;
  font: 16px/1.5 system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  --accent: #b74227; --accent-hover: #cf4f33; --accent-light: #fff0eb; --border: #ded8cf;
}}
body {{ margin: 0; }} main {{ max-width: 1440px; margin: auto; padding: 20px 30px 40px; }}
{SHARED_NAV_CSS}
.sub-library-nav {{ display: flex; align-items: center; gap: 10px; padding: 10px 30px; background: #faf7f2; border-bottom: 1px solid var(--border); }}
.tab-btn {{ display: inline-flex; align-items: center; gap: 7px; border: 1px solid #c9c1b6; border-radius: 7px; background: #fff; color: #514a43; padding: 6px 15px; font: inherit; font-size: 14px; font-weight: 700; cursor: pointer; transition: all .15s; }}
.tab-btn:hover {{ border-color: var(--accent); color: var(--accent); background: #fff8f5; }}
.tab-btn.is-active {{ border-color: var(--accent); background: var(--accent); color: #fff; box-shadow: 0 1px 3px rgba(183,66,39,0.28); }}
.tab-count {{ display: inline-block; padding: 1px 7px; border-radius: 999px; background: #eee8df; color: #6b6257; font-size: 12px; font-weight: 800; }}
.tab-btn.is-active .tab-count {{ background: rgba(255,255,255,0.25); color: #fff; }}
.page-header {{ display: flex; align-items: center; justify-content: space-between; gap: 16px; flex-wrap: wrap; margin-bottom: 16px; }}
.page-header h1 {{ margin: 0; font-size: 26px; font-weight: 850; color: #24211e; }}
.page-lead {{ margin: 4px 0 0; color: #665f57; font-size: 15px; }}
.btn-help {{ border: 1px solid #c9c1b6; border-radius: 8px; background: #fff; color: #403a34; padding: 7px 14px; font: inherit; font-size: 13.5px; font-weight: 700; cursor: pointer; }}
.btn-help:hover {{ border-color: var(--accent); color: var(--accent); background: var(--accent-light); }}
.guide-card {{ background: #fffdf9; border: 1px solid #e5ddd3; border-left: 4px solid var(--accent); border-radius: 12px; padding: 16px 20px; margin-bottom: 22px; }}
.guide-card.is-hidden {{ display: none; }}
.guide-top {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; }}
.guide-top h2 {{ margin: 0; font-size: 16px; font-weight: 800; color: #24211e; }}
.init-notice-banner {{ margin: 0 0 12px; padding: 10px 14px; border-radius: 8px; background: #fff4ef; color: #6e2d1d; font-size: 13.5px; }}
.guide-steps-list {{ margin: 0; padding-left: 20px; color: #514a43; font-size: 14px; line-height: 1.65; }}
.char-grid-title {{ font-size: 16px; font-weight: 800; color: #3b352f; margin: 14px 0 12px; display: flex; align-items: center; gap: 8px; }}
.char-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 18px; align-items: start; }}
.char-card {{ background: #fff; border: 1px solid #e3dcd0; border-radius: 12px; overflow: hidden; display: flex; flex-direction: column; box-shadow: 0 2px 8px rgba(0,0,0,0.04); transition: transform .15s, box-shadow .15s; }}
.char-card:hover {{ transform: translateY(-2px); box-shadow: 0 6px 18px rgba(0,0,0,0.09); }}
.char-thumb-wrap {{ position: relative; width: 100%; height: auto; flex-shrink: 0; background: #f2ede5; cursor: zoom-in; overflow: hidden; }}
.char-thumb-wrap img {{ width: 100%; height: auto; display: block; }}
.view-badge {{ position: absolute; bottom: 8px; left: 8px; padding: 2px 8px; border-radius: 6px; background: rgba(23,21,19,0.75); color: #fff; font-size: 11px; font-weight: 700; }}
.char-card-body {{ padding: 12px 14px; display: flex; flex-direction: column; gap: 8px; flex: 1; }}
.char-card-header {{ display: flex; align-items: center; justify-content: space-between; gap: 6px; }}
.char-id {{ color: var(--accent); font-weight: 850; font-size: 13px; }}
.char-status-badge {{ font-size: 11px; font-weight: 750; padding: 2px 8px; border-radius: 999px; }}
.preset-badge {{ background: #f0ebe3; color: #514a43; }}
.custom-badge {{ background: #e8f5ee; color: #1f6b43; }}
.char-name {{ margin: 0; font-size: 15px; font-weight: 750; color: #24211e; }}
.char-tags {{ display: flex; flex-wrap: wrap; gap: 5px; }}
.char-tag {{ font-size: 11.5px; padding: 2px 7px; border-radius: 5px; background: #f7f4ee; color: #665f57; border: 1px solid #e7e0d6; }}
.char-card-actions {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-top: auto; padding-top: 4px; }}
.btn-action {{ display: inline-flex; align-items: center; justify-content: center; border: 1px solid #d0c8be; border-radius: 7px; background: #fcfaf7; color: #403a34; padding: 6px 8px; font: inherit; font-size: 12.5px; font-weight: 700; text-decoration: none; cursor: pointer; }}
.btn-action:hover {{ border-color: var(--accent); color: var(--accent); background: #fff0eb; }}
.use-char-btn {{ background: var(--accent); border-color: var(--accent); color: #fff; }}
.use-char-btn:hover {{ background: var(--accent-hover); color: #fff; }}
.empty-state-card {{ background: #fffdf9; border: 1px dashed #d3cabe; border-radius: 12px; padding: 28px; text-align: center; color: #665f57; }}
.tab-panel {{ display: none; }} .tab-panel.is-active {{ display: block; }}
dialog#preview-dialog {{ width: min(94vw, 900px); max-height: 92vh; overflow-y: auto; box-sizing: border-box; padding: 16px; border: 0; border-radius: 14px; background: #171513; color: #fff; box-shadow: 0 20px 70px #0008; }}
dialog::backdrop {{ background: #000b; }}
dialog img {{ display: block; width: auto; height: auto; max-width: 100%; max-height: 75vh; margin: 0 auto 12px; object-fit: contain; border-radius: 8px; }}
.dialog-actions {{ display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }}
.dialog-close {{ margin-left: auto; border: 0; border-radius: 7px; padding: 7px 14px; background: #332f2b; color: #ded8cf; cursor: pointer; font: inherit; font-weight: 600; }}
@media(max-width:760px){{main{{padding:14px 16px}} .site-nav{{padding:10px 16px;flex-wrap:wrap}} .nav-right{{width:100%;margin-left:0}} .sub-library-nav{{padding:8px 16px;overflow-x:auto}}}}
</style>
</head>
<body>
<header class="sticky-header">
{build_site_nav("assets.html")}
<div class="sub-library-nav" role="tablist" aria-label="Asset Categories">
  <button type="button" class="tab-btn is-active" data-tab="characters" role="tab" aria-selected="true">Characters <span class="tab-count">{len(characters)}</span></button>
  <button type="button" class="tab-btn" data-tab="props" role="tab" aria-selected="false">Props <span class="tab-count">{len(props)}</span></button>
  <button type="button" class="tab-btn" data-tab="scenes" role="tab" aria-selected="false">Scenes <span class="tab-count">{len(scenes)}</span></button>
</div>
</header>
<main>
<div class="page-header">
  <div>
    <h1>Custom Asset Library</h1>
    <p class="page-lead">Archive your own IP characters, signature props, and recurring scenes for consistent multi-scene illustration.</p>
  </div>
  <button type="button" class="btn-help" id="char-help-btn">How to Add Assets</button>
</div>

<section class="guide-card" id="char-guide-box">
  <div class="guide-top">
    <h2>Quick Workflow: Persistent Character, Prop & Scene Consistency</h2>
    <button type="button" class="btn-action" id="close-char-guide-btn">Hide Guide</button>
  </div>
  <div class="init-notice-banner">
    <strong>Local Storage Privacy:</strong> Custom assets live in your local library folder outside Git tracking so personal IPs and client assets never leak when syncing updates.
  </div>
  <ol class="guide-steps-list">
    <li>Design a multi-view character sheet via Layout <code>IP-001</code> or <code>IP-002</code> (classic turnaround + expressions).</li>
    <li>Tell your AI assistant: <code>"Add image to character library"</code> (or prop/scene library).</li>
    <li>Reference any saved ID (such as <code>CH-001</code>) in future prompts or launch directly from the Prompts Workbench.</li>
  </ol>
</section>

<section class="tab-panel is-active" id="panel-characters" role="tabpanel">
  <h2 class="char-grid-title"><span>Character Reference Sheets</span> ({len(characters)})</h2>
  <div class="char-grid">{char_cards_str}</div>
</section>

<section class="tab-panel" id="panel-props" role="tabpanel">
  <h2 class="char-grid-title"><span>Prop Reference Sheets</span> ({len(props)})</h2>
  {"<div class='char-grid'>" + prop_cards_str + "</div>" if prop_cards_str else "<div class='empty-state-card'><p>No custom props saved yet. Say <code>\"Add image to prop library\"</code> after generating a prop sheet.</p></div>"}
</section>

<section class="tab-panel" id="panel-scenes" role="tabpanel">
  <h2 class="char-grid-title"><span>Scene Reference Sheets</span> ({len(scenes)})</h2>
  {"<div class='char-grid'>" + scene_cards_str + "</div>" if scene_cards_str else "<div class='empty-state-card'><p>No custom scenes saved yet. Say <code>\"Add image to scene library\"</code> after generating an architectural or environment sheet.</p></div>"}
</section>
</main>

<dialog id="preview-dialog" aria-labelledby="dialog-title">
  <img id="dialog-img" alt="">
  <div class="dialog-actions">
    <strong id="dialog-title"></strong>
    <a class="btn-action use-char-btn" id="dialog-use-link" href="tutorials.html">Use in Prompt</a>
    <button type="button" class="dialog-close" id="dialog-close-btn">Close ×</button>
  </div>
</dialog>

<script>
const tabBtns = document.querySelectorAll('.tab-btn');
const tabPanels = document.querySelectorAll('.tab-panel');
function setActiveTab(tab) {{
  tabBtns.forEach(b => {{
    const active = b.dataset.tab === tab;
    b.classList.toggle('is-active', active);
    b.setAttribute('aria-selected', String(active));
  }});
  tabPanels.forEach(p => p.classList.toggle('is-active', p.id === `panel-${{tab}}`));
}}
tabBtns.forEach(b => b.addEventListener('click', () => setActiveTab(b.dataset.tab)));

const dialog = document.getElementById('preview-dialog');
const dialogImg = document.getElementById('dialog-img');
const dialogTitle = document.getElementById('dialog-title');
const dialogUseLink = document.getElementById('dialog-use-link');
const closeBtn = document.getElementById('dialog-close-btn');

function openPreview(card) {{
  const id = card.dataset.id || '';
  const name = card.dataset.name || id;
  const img = card.querySelector('img');
  dialogImg.src = (img && img.src) ? img.src : card.dataset.image;
  dialogImg.alt = `${{id}} ${{name}}`;
  dialogTitle.textContent = `${{id}} · ${{name}}`;
  dialogUseLink.href = `tutorials.html?asset=${{encodeURIComponent(id)}}`;
  dialog.showModal();
}}

document.querySelectorAll('.char-card').forEach(card => {{
  const wrap = card.querySelector('.char-thumb-wrap');
  const btn = card.querySelector('.preview-btn');
  if (wrap) wrap.addEventListener('click', () => openPreview(card));
  if (btn) btn.addEventListener('click', () => openPreview(card));
}});
closeBtn.addEventListener('click', () => dialog.close());
dialog.addEventListener('click', e => {{ if (e.target === dialog) dialog.close(); }});

const guideBox = document.getElementById('char-guide-box');
const closeGuideBtn = document.getElementById('close-char-guide-btn');
const helpBtn = document.getElementById('char-help-btn');
if (localStorage.getItem('handraw_char_guide_hidden') === 'true' && guideBox) guideBox.classList.add('is-hidden');
if (closeGuideBtn && guideBox) closeGuideBtn.addEventListener('click', () => {{ guideBox.classList.add('is-hidden'); localStorage.setItem('handraw_char_guide_hidden', 'true'); }});
if (helpBtn && guideBox) helpBtn.addEventListener('click', () => {{ guideBox.classList.remove('is-hidden'); localStorage.removeItem('handraw_char_guide_hidden'); }});

function escapeHtml(str) {{
  return String(str || '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}}
function hydrateCustomAssets() {{
  if (!window.CUSTOM_ASSETS_DATA) return;
  const cats = [
    {{ key: 'characters', panelId: 'panel-characters', label: 'Character Sheet' }},
    {{ key: 'props', panelId: 'panel-props', label: 'Prop Sheet' }},
    {{ key: 'scenes', panelId: 'panel-scenes', label: 'Scene Sheet' }}
  ];
  cats.forEach(cat => {{
    const items = window.CUSTOM_ASSETS_DATA[cat.key];
    if (!Array.isArray(items) || !items.length) return;
    const panel = document.getElementById(cat.panelId);
    if (!panel) return;
    let grid = panel.querySelector('.char-grid');
    const empty = panel.querySelector('.empty-state-card');
    if (empty) empty.style.display = 'none';
    if (!grid) {{
      grid = document.createElement('div');
      grid.className = 'char-grid';
      panel.appendChild(grid);
    }}
    items.forEach(item => {{
      const itemId = item.id || '';
      if (!itemId || panel.querySelector(`.char-card[data-id="${{itemId}}"]`)) return;
      const nameEn = item.name_en || item.name || itemId;
      const tagsHtml = (Array.isArray(item.tags) ? item.tags : ['Custom Asset']).map(t => `<span class="char-tag">${{escapeHtml(t)}}</span>`).join('');
      const card = document.createElement('article');
      card.className = 'char-card';
      card.dataset.id = itemId;
      card.dataset.name = nameEn;
      card.dataset.image = item.image || '';
      card.innerHTML = `<div class="char-thumb-wrap" tabindex="0" role="button"><img src="${{escapeHtml(item.image||'')}}" alt="${{escapeHtml(nameEn)}}" loading="lazy"><span class="view-badge">${{cat.label}}</span></div><div class="char-card-body"><div class="char-card-header"><span class="char-id">${{escapeHtml(itemId)}}</span><span class="char-status-badge custom-badge">Custom Asset</span></div><h3 class="char-name">${{escapeHtml(nameEn)}}</h3><div class="char-tags">${{tagsHtml}}</div><div class="char-card-actions"><button type="button" class="btn-action preview-btn">Enlarge</button><a class="btn-action use-char-btn" href="tutorials.html?asset=${{encodeURIComponent(itemId)}}">Use in Prompt</a></div></div>`;
      grid.appendChild(card);
      card.querySelector('.char-thumb-wrap').addEventListener('click', () => openPreview(card));
      card.querySelector('.preview-btn').addEventListener('click', () => openPreview(card));
    }});
    const total = panel.querySelectorAll('.char-card').length;
    const tabCount = document.querySelector(`.tab-btn[data-tab="${{cat.key}}"] .tab-count`);
    if (tabCount) tabCount.textContent = total;
  }});
}}
hydrateCustomAssets();
</script>
<script src="asset-rename.js" defer></script>
<script src="local-navigation.js" defer></script>
</body>
</html>
"""

    OUTPUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_HTML.write_text(page_html, encoding="utf-8")
    write_thumbnail_fallback(OUTPUT_HTML)
    print(f"Built custom assets gallery: {OUTPUT_HTML}")

    redirect_html_content = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta http-equiv="refresh" content="0; url=assets.html">
<title>Redirecting to Custom Asset Library...</title>
<script>window.location.replace("assets.html");</script>
</head>
<body>
<p>Redirecting to <a href="assets.html">Custom Asset Library</a>...</p>
</body>
</html>
'''
    REDIRECT_HTML.write_text(redirect_html_content, encoding="utf-8")
    print(f"Built redirect: {REDIRECT_HTML} -> assets.html")


if __name__ == "__main__":
    build_assets_gallery()
