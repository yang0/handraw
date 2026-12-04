#!/usr/bin/env python3
"""Build the offline 5-step visual Prompt Builder & Playbook gallery."""
from __future__ import annotations

import html
import json
import sys
from pathlib import Path

from brand_assets import BRAND_HEAD_TAGS
from gallery_common import IMAGE_FALLBACK_SCRIPT, SHARED_NAV_CSS, build_site_nav, get_image_dims

SKILL = Path(__file__).resolve().parents[1]
GALLERY = SKILL / "gallery" / "tutorials.html"
STYLES_JSON = SKILL / "references" / "styles.json"
LAYOUTS_JSON = SKILL / "references" / "layouts.json"
COLORS_JSON = SKILL / "references" / "colors.json"
CHARACTERS_JSON = SKILL / "references" / "characters.json"
PROPS_JSON = SKILL / "references" / "props.json"
SCENES_JSON = SKILL / "references" / "scenes.json"
TONES_JSON = SKILL / "references" / "tones.json"

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
from build_color_gallery import CATEGORIES as COLOR_CATEGORIES  # noqa: E402

TUTORIALS = [
    {
        "id": "poster-mindset",
        "summary": "What if preset infographic templates aren't enough? Treat infographics as posters — just provide the information you want to present and your distribution context, and let the Poster skill orchestrate hierarchy and visual metaphor.",
        "prompt": "Design an Ultralight Mountain Camping Gear Checklist poster categorizing sleep system (tent, quilt), cookware (stove, titanium mug), and lighting (lantern) under 15 lb (7 kg) total weight, vintage outdoor silkscreen style.",
    },
    {
        "id": "auto-match-mode",
        "summary": "Not sure which aesthetic fits your concept? Let Handraw auto-match a harmonious Style + Color + Layout pairing using --auto or Smart Match.",
        "prompt": "Style: FE-001, Color: C-01, Theme: Coastal harbor storm at dawn, auto-select remaining options.",
    },
    {
        "id": "precise-assembly",
        "summary": "Combine specific Layout, Style, Color, Visual Tone, and Character/Prop/Scene reference IDs cleanly in Step 4 above for cohesive multi-image editorial or character series.",
        "prompt": "Layout: SC-001, Style: FD-001, Theme color: C-10, Character: CH-001, Aspect ratio: 3:4, Mood: Cozy, Relaxed, Theme: A slow morning pour-over coffee ritual by a sunlit window.",
    },
    {
        "id": "modes-rule",
        "summary": "Want integrated editorial typography inside your illustration? Switch to Text + Image mode so lettering breathes naturally alongside the brushwork.",
        "prompt": "Switch to text + image mode",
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


def individual_image_path(number: str) -> str:
    cat = number.split("-")[0]
    return f"../../../images/individual/{cat}/{number}.webp"


def build_html() -> str:
    styles_raw = _load_json(STYLES_JSON)
    layouts_raw = _load_json(LAYOUTS_JSON)
    colors_raw = _load_json(COLORS_JSON)
    characters_raw = _load_json(CHARACTERS_JSON)
    props_raw = _load_json(PROPS_JSON)
    scenes_raw = _load_json(SCENES_JSON)
    tones_raw = _load_json(TONES_JSON)

    try:
        import custom_library_manager
        custom_library_manager.export_custom_assets_js()
    except Exception:
        pass

    def with_dims(entry: dict[str, object], img_src: str) -> dict[str, object]:
        dims = get_image_dims(img_src)
        if dims:
            entry["w"], entry["h"] = dims
        return entry

    def to_preset_asset(p: dict[str, object], category: str) -> dict[str, object]:
        img_src = str(p.get("image", ""))
        return with_dims({
            "id": str(p.get("id", "")),
            "name": str(p.get("name_en") or p.get("name", "")),
            "cat": category,
            "img": img_src,
            "tags": p.get("tags", []),
            "is_custom": False,
        }, img_src)

    # Static HTML strictly contains official presets only (never bake local custom assets into Git)
    assets_data = (
        [to_preset_asset(x, "characters") for x in characters_raw]
        + [to_preset_asset(x, "props") for x in props_raw]
        + [to_preset_asset(x, "scenes") for x in scenes_raw]
    )

    styles_data = [
        with_dims({
            "id": str(s["number"]),
            "name": str(s["generation_name"]),
            "ref": str(s.get("reference", "")),
            "group": str(s["number"]).split("-")[0],
            "group_name": str(s.get("group", "")),
            "img": individual_image_path(str(s["number"])),
        }, individual_image_path(str(s["number"])))
        for s in styles_raw
    ]

    layouts_data = [
        with_dims({
            "id": str(l["id"]),
            "name": str(l.get("name_en") or l.get("name", "")),
            "cat": str(l.get("category", "social-card")),
            "img": str(l["image"]),
        }, str(l["image"]))
        for l in layouts_raw
    ]

    colors_data = [
        with_dims({
            "id": str(c["id"]),
            "name": str(c["name"]),
            "cat": str(c.get("category", "all")),
            "cat_name": str(c.get("category_name", "")),
            "img": str(c["image"]),
        }, str(c["image"]))
        for c in colors_raw
    ]

    tones_data = [
        with_dims({
            "id": str(t["id"]),
            "name": str(t["name"]),
            "cat": str(t.get("category", "atmosphere")),
            "cat_name": str(t.get("category_name", "")),
            "desc": str(t.get("desc", "")),
            "img": str(t["image"]),
        }, str(t["image"]))
        for t in tones_raw
    ]

    assets_json_str = json.dumps(assets_data, ensure_ascii=False, separators=(",", ":"))
    styles_json_str = json.dumps(styles_data, ensure_ascii=False, separators=(",", ":"))
    layouts_json_str = json.dumps(layouts_data, ensure_ascii=False, separators=(",", ":"))
    colors_json_str = json.dumps(colors_data, ensure_ascii=False, separators=(",", ":"))
    tones_json_str = json.dumps(tones_data, ensure_ascii=False, separators=(",", ":"))

    assets_count = len(assets_data)
    styles_count = len(styles_data)
    layouts_count = len(layouts_data)
    colors_count = len(colors_data)
    tones_count = len(tones_data)

    color_categories_data = [{"id": cid, "label": label} for cid, label in COLOR_CATEGORIES]
    color_categories_json_str = json.dumps(color_categories_data, ensure_ascii=False, separators=(",", ":"))

    cards = []
    for item in TUTORIALS:
        prompt_escaped = html.escape(item["prompt"], quote=True)
        cards.append(
            f'<article class="tutorial-card">'
            f'<p class="card-summary">{html.escape(item["summary"])}</p>'
            f'<div class="formula-box">'
            f'<button class="copy-btn" type="button" title="Copy prompt" aria-label="Copy prompt" data-prompt="{prompt_escaped}">{COPY_ICON_SVG}</button>'
            f'<span class="formula-label">Example Prompt:</span>'
            f'<code class="formula-text">{html.escape(item["prompt"])}</code>'
            f'</div>'
            f'</article>'
        )
    cards_str = "\n".join(cards)

    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Prompt Builder · Handraw</title>{BRAND_HEAD_TAGS}<style>
:root{{color:#24211e;background:#f7f5f0;font:16px/1.5 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}}
body{{margin:0}}
img{{max-width:100%;box-sizing:border-box}}
main{{max-width:1240px;margin:auto;padding:24px 30px 50px}}
{SHARED_NAV_CSS}

/* Assembler Studio */
.assembler-section{{margin-bottom:36px}}
.assembler-box{{background:#fff;border:1px solid #dcd5ca;border-radius:16px;padding:24px 26px;box-shadow:0 3px 12px rgba(0,0,0,0.04)}}
.assembler-header{{display:flex;align-items:baseline;justify-content:space-between;flex-wrap:wrap;gap:12px;margin-bottom:18px;border-bottom:1px solid #eee8df;padding-bottom:14px}}
.assembler-title-wrap{{display:flex;align-items:center;gap:10px}}
.assembler-title{{margin:0;font-size:22px;font-weight:800;color:#24211e}}
.assembler-sub{{margin:0;font-size:13.5px;color:#786f65}}

/* Steps & Sections Layout */
.assembler-steps{{display:flex;flex-direction:column;gap:16px}}
.step-card{{background:#faf8f5;border:1px solid #e5ded4;border-radius:14px;padding:16px 20px;transition:border-color .15s,box-shadow .15s}}
.step-card:hover{{border-color:#d5cbbe}}
.step-card.step-output-card{{background:#fffdfa;border:1px solid #dcd3c5;border-left:4px solid #b74227}}
.step-header{{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px 16px;margin-bottom:14px;border-bottom:1px solid #efe9df;padding-bottom:10px}}
.step-title-wrap{{display:flex;align-items:center;gap:10px;flex-wrap:wrap}}
.step-badge{{display:inline-flex;align-items:center;justify-content:center;width:24px;height:24px;border-radius:50%;background:#b74227;color:#fff;font-size:13px;font-weight:800;line-height:1;flex-shrink:0;box-shadow:0 1px 3px rgba(183,66,39,0.25)}}
.step-title{{margin:0;font-size:15px;font-weight:800;color:#24211e;display:inline-flex;align-items:center;gap:6px}}
.step-title.output-title{{color:#b74227}}
.step-toolbar{{display:flex;align-items:center;gap:8px;margin-left:auto}}
.step-body{{display:flex;flex-direction:column;gap:12px}}

/* Mode & Density Controls */
.mode-row{{display:flex;align-items:center;gap:16px 28px;flex-wrap:wrap}}
.mode-item{{display:inline-flex;align-items:center;gap:8px;flex-wrap:wrap}}
.mode-label{{font-size:14px;font-weight:750;color:#3b352f}}
.mode-group,.density-group{{display:inline-flex;align-items:center;gap:4px;background:#eee8df;padding:3px;border-radius:8px;border:1px solid #dcd5ca;flex-wrap:wrap}}
.mode-btn,.density-btn{{border:1px solid transparent;background:transparent;color:#514a43;font:inherit;font-size:13px;font-weight:750;padding:5px 14px;border-radius:6px;cursor:pointer;line-height:1.3;transition:all .15s}}
.mode-btn:hover,.density-btn:hover{{color:#b74227;background:#ffffffa0}}
.mode-btn.is-active,.density-btn.is-active{{background:#b74227;color:#fff;border-color:#b74227;box-shadow:0 1px 3px rgba(183,66,39,0.3)}}

/* Form Fields */
.form-group{{display:flex;flex-direction:column;gap:5px}}
.form-label{{font-size:13.5px;font-weight:700;color:#3b352f;display:flex;align-items:center;gap:4px}}
.text-input{{width:100%;box-sizing:border-box;border:1px solid #c9c1b6;border-radius:8px;padding:9px 12px;font:inherit;font-size:14px;background:#fffdfa;color:#24211e;transition:border-color .15s,box-shadow .15s}}
.text-input:focus{{outline:none;border-color:#b74227;box-shadow:0 0 0 3px rgba(183,66,39,0.15)}}
.text-area{{min-height:58px;line-height:1.5;resize:vertical;font-family:inherit;overflow-y:auto}}
.extra-fields-grid{{display:grid;grid-template-columns:1fr 1fr;gap:14px}}
.extra-fields-grid.single-col{{grid-template-columns:1fr}}
.extra-fields-grid[hidden]{{display:none!important}}

/* Aspect Ratio Selector */
.ratio-form-group{{display:flex;flex-direction:column;gap:8px}}
.selector-options-row{{display:grid;grid-template-columns:max-content minmax(0,1fr);gap:12px;align-items:start}}
.selector-options-row>.form-label{{padding-top:5px;white-space:nowrap}}
.ratio-presets-row{{display:flex;flex-wrap:wrap;gap:8px;align-items:center}}
.ratio-preset-btn{{border:1px solid #dcd5ca;background:#faf8f5;color:#4a423a;padding:5px 12px;border-radius:18px;font:inherit;font-size:12.5px;font-weight:700;cursor:pointer;line-height:1.3;transition:all .15s}}
.ratio-preset-btn:hover{{border-color:#b74227;color:#b74227;background:#fff8f5}}
.ratio-preset-btn.is-active{{background:#b74227;color:#fff;border-color:#b74227;box-shadow:0 1px 3px rgba(183,66,39,0.25)}}
.ratio-input-wrap{{position:relative;display:inline-flex;align-items:center;max-width:380px;width:100%}}
.ratio-input{{padding-right:32px;font-size:13.5px}}
.ratio-clear-btn{{position:absolute;right:8px;top:50%;transform:translateY(-50%);border:0;background:transparent;color:#8c8276;font-size:18px;line-height:1;cursor:pointer;padding:2px 6px;border-radius:4px;transition:all .15s}}
.ratio-clear-btn:hover{{color:#b74227;background:#fff0eb}}

/* Mood & Shoot Type Selectors */
.mood-form-group{{display:flex;flex-direction:column;gap:8px}}
.mood-presets-row{{display:flex;flex-wrap:wrap;gap:7px;align-items:center}}
.mood-preset-btn,.shoot-type-preset-btn{{border:1px solid #dcd5ca;background:#faf8f5;color:#4a423a;padding:4px 11px;border-radius:16px;font:inherit;font-size:12.5px;font-weight:700;cursor:pointer;line-height:1.3;transition:all .15s}}
.mood-preset-btn:hover,.shoot-type-preset-btn:hover{{border-color:#b74227;color:#b74227;background:#fff8f5}}
.mood-preset-btn.is-active,.shoot-type-preset-btn.is-active{{background:#b74227;color:#fff;border-color:#b74227;box-shadow:0 1px 3px rgba(183,66,39,0.25)}}

/* Toggles & Assets Tray */
.fusion-checkbox-wrap{{display:inline-flex;align-items:center;gap:6px;margin-left:8px;padding:3px 10px;border-radius:16px;background:#eee8df;border:1px solid #dcd5ca;cursor:pointer;font-size:12.5px;font-weight:750;color:#514a43;user-select:none;transition:all .15s}}
.fusion-checkbox-wrap:hover{{background:#ede6dc;border-color:#b74227;color:#b74227}}
.fusion-checkbox-wrap.is-active{{background:#b74227;color:#fff;border-color:#b74227;box-shadow:0 1px 4px rgba(183,66,39,0.25)}}
.fusion-checkbox{{accent-color:#b74227;cursor:pointer;margin:0}}

.assets-module{{margin-bottom:20px;padding-bottom:18px;border-bottom:1px dashed #ded8cf}}
.assets-module-header{{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px;margin-bottom:12px}}
.assets-header-left{{display:flex;align-items:baseline;flex-wrap:wrap;gap:8px}}
.assets-module-title{{font-size:14.5px;font-weight:800;color:#24211e}}
.assets-module-desc{{font-size:12px;color:#8a8075}}
.assets-header-actions{{display:flex;align-items:center;gap:8px}}
.btn-clear-assets{{border:1px solid #ded8cf;background:#fff;color:#786f65;font:inherit;font-size:12px;font-weight:700;padding:4px 10px;border-radius:6px;cursor:pointer;transition:all .15s}}
.btn-clear-assets:hover{{border-color:#b74227;color:#b74227;background:#fff8f5}}
.btn-add-assets{{border:1px solid #b74227;background:#b74227;color:#fff;font:inherit;font-size:12.5px;font-weight:750;padding:5px 12px;border-radius:6px;cursor:pointer;display:inline-flex;align-items:center;gap:5px;transition:all .15s}}
.btn-add-assets:hover{{background:#cf4f33;border-color:#cf4f33}}
.assets-empty-trigger{{width:100%;min-height:76px;border:2px dashed #dcd5ca;border-radius:10px;background:#fffdfa;display:flex;align-items:center;justify-content:center;gap:10px;cursor:pointer;color:#786f65;font:inherit;font-size:13.5px;font-weight:700;padding:16px 20px;transition:all .15s}}
.assets-empty-trigger:hover{{border-color:#b74227;color:#b74227;background:#fff8f5}}
.assets-tray-cards{{display:flex;flex-wrap:wrap;gap:12px;align-items:center}}
.asset-tray-card{{display:flex;align-items:center;gap:10px;background:#fff;border:1px solid #ded8cf;border-radius:10px;padding:8px 10px;box-shadow:0 1px 4px rgba(0,0,0,0.03);position:relative;transition:all .15s;max-width:280px;min-width:0;overflow:hidden;flex:0 0 auto}}
.asset-tray-card:hover{{border-color:#b74227;box-shadow:0 2px 8px rgba(183,66,39,0.08)}}
.asset-tray-thumb-wrap{{width:68px;height:auto;border-radius:6px;overflow:hidden;background:#f2ede5;border:1px solid #ded8cf;flex-shrink:0}}
.asset-tray-img{{width:100%;height:auto;display:block}}
.asset-tray-info{{display:flex;flex-direction:column;gap:3px;min-width:0;flex:1;overflow:hidden}}
.asset-badge{{font-size:11px;font-weight:800;padding:1px 5px;border-radius:4px;letter-spacing:0.3px;white-space:nowrap;width:fit-content}}
.asset-badge.is-char{{background:#fff0eb;color:#b74227;border:1px solid #fedcd3}}
.asset-badge.is-prop{{background:#fef6e9;color:#b36b00;border:1px solid #fde7c2}}
.asset-badge.is-scene{{background:#eef7ee;color:#2b772b;border:1px solid #d2ecd2}}
.asset-tray-name{{font-size:13px;font-weight:750;color:#24211e;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}
.asset-remove-btn{{width:22px;height:22px;display:inline-flex;align-items:center;justify-content:center;border:1px solid transparent;border-radius:4px;background:transparent;color:#a0968a;cursor:pointer;font-size:16px;line-height:1;padding:0;transition:all .15s;flex-shrink:0}}
.asset-remove-btn:hover{{background:#fee;color:#d32f2f;border-color:#fcc}}
.asset-tray-more{{display:flex;align-items:center;justify-content:center;gap:6px;border:2px dashed #ded8cf;border-radius:10px;background:#faf8f5;color:#786f65;font:inherit;font-size:12.5px;font-weight:750;padding:0 16px;min-height:66px;cursor:pointer;transition:all .15s;white-space:nowrap}}
.asset-tray-more:hover{{border-color:#b74227;color:#b74227;background:#fff8f5}}

/* Slots Grid */
.slots-grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-bottom:0;align-items:start}}
.slots-grid.is-fusion{{grid-template-columns:repeat(4,1fr)}}
.slots-grid.is-tone{{grid-template-columns:repeat(4,1fr)}}
.slots-grid.is-fusion.is-tone{{grid-template-columns:repeat(5,1fr)}}
@media(max-width:1200px){{.slots-grid.is-fusion.is-tone{{grid-template-columns:repeat(3,1fr)}}}}
@media(max-width:1100px){{.slots-grid.is-tone,.slots-grid.is-fusion{{grid-template-columns:repeat(2,1fr)}}}}
@media(max-width:860px){{.slots-grid,.slots-grid.is-fusion,.slots-grid.is-tone,.slots-grid.is-fusion.is-tone{{grid-template-columns:1fr}}}}
.slot-card[hidden]{{display:none!important}}
.slot-card{{border:1px solid #ded8cf;border-radius:12px;background:#fff;padding:12px 14px;display:flex;flex-direction:column;gap:8px;transition:border-color .15s,box-shadow .15s,opacity .15s}}
.slot-card.has-value{{background:#fff;border-color:#b74227;box-shadow:0 2px 8px rgba(183,66,39,0.08)}}
.slot-card.is-disabled{{opacity:0.48;background:#f3efe8;border-color:#ded8cf;cursor:not-allowed}}
.slot-card.is-disabled *{{pointer-events:none}}
.slot-card.is-disabled .slot-trigger{{background:#ece7df;border-color:#d5cec4;color:#a0968a;cursor:not-allowed}}
.slot-card.is-disabled .slot-optional{{background:#e2ddd4;color:#8a8075}}
.slot-header{{display:flex;align-items:center;justify-content:space-between;font-size:13px;font-weight:750;color:#514a43}}
.slot-title{{display:flex;align-items:center;gap:5px}}
.slot-optional{{font-size:11px;font-weight:600;color:#8c8276;background:#eee8df;padding:1px 5px;border-radius:3px}}
.slot-trigger{{width:100%;min-height:92px;border:2px dashed #c9c1b6;border-radius:8px;background:#fffdfa;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;cursor:pointer;color:#786f65;font:inherit;font-size:13px;font-weight:650;transition:all .15s}}
.slot-trigger:hover{{border-color:#b74227;color:#b74227;background:#fff8f5}}
.slot-filled{{display:flex;align-items:center;gap:10px;min-height:92px;height:auto;padding:4px 0;box-sizing:border-box;background:#fff;border-radius:8px}}
.slot-img-wrap{{position:relative;width:76px;height:auto;border-radius:6px;overflow:hidden;flex-shrink:0;background:#f2ede5;border:1px solid #dcd5ca}}
.slot-img-wrap img{{width:100%;height:auto;display:block}}
.slot-count-badge{{position:absolute;top:4px;right:4px;background:#b74227;color:#fff;font-size:10px;font-weight:800;padding:1px 5px;border-radius:10px;line-height:1.2;box-shadow:0 1px 3px rgba(0,0,0,0.3);z-index:2}}
.slot-meta{{display:flex;flex-direction:column;gap:3px;flex:1;min-width:0}}
.slot-code{{font-size:12px;font-weight:800;color:#b74227}}
.slot-name{{font-size:13px;font-weight:700;color:#24211e;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}
.slot-name:empty{{display:none}}
.slot-actions{{display:flex;flex-direction:column;gap:5px;flex-shrink:0;align-items:flex-end}}
.btn-change{{border:1px solid #c9c1b6;background:#fff;color:#514a43;border-radius:5px;padding:3px 7px;font:inherit;font-size:11.5px;font-weight:700;cursor:pointer;line-height:1.2;transition:all .15s}}
.btn-change:hover{{border-color:#b74227;color:#b74227;background:#fff8f5}}
.btn-clear{{border:0;background:transparent;color:#8c8276;font-size:16px;line-height:1;cursor:pointer;padding:2px 4px;border-radius:4px;transition:all .15s}}
.btn-clear:hover{{color:#b74227;background:#fff0eb}}

/* Toolbar & Output */
.btn-tool{{border:1px solid #c9c1b6;border-radius:7px;background:#fff;color:#403a34;padding:5px 11px;font:inherit;font-size:12.5px;font-weight:700;cursor:pointer;display:inline-flex;align-items:center;gap:5px;transition:all .15s}}
.btn-tool:hover{{border-color:#b74227;color:#b74227;background:#fff8f5}}
.btn-tool:focus-visible{{outline:2px solid #d67d4d;outline-offset:1px}}
.output-actions{{display:flex;align-items:center;margin-left:auto}}
.copy-main-btn{{border:0;border-radius:6px;background:#b74227;color:#fff;padding:6px 14px;font:inherit;font-size:13px;font-weight:750;cursor:pointer;display:inline-flex;align-items:center;gap:6px;transition:background .15s,box-shadow .15s}}
.copy-main-btn:hover{{background:#cf4f33}}
.copy-main-btn.copied{{background:#2a854a}}
.assembled-text{{margin:0;font:14px/1.6 ui-monospace,SFMono-Regular,Consolas,"Liberation Mono",monospace;color:#24211e;white-space:pre-wrap;word-break:break-word;background:#fff;border:1px solid #e5dfd5;border-radius:6px;padding:12px 14px}}

/* Modal Picker */
dialog.picker-modal{{width:min(94vw,860px);max-height:86vh;padding:20px;border:0;border-radius:14px;background:#fff;color:#24211e;box-shadow:0 20px 60px rgba(0,0,0,0.2);box-sizing:border-box}}
dialog::backdrop{{background:#000a}}
.modal-header{{display:flex;align-items:center;justify-content:space-between;margin-bottom:12px}}
.modal-title{{margin:0;font-size:17px;font-weight:800;color:#24211e}}
.modal-close-btn{{border:0;border-radius:6px;background:#ece7df;color:#514a43;padding:5px 9px;font:inherit;font-size:13px;font-weight:700;cursor:pointer;transition:all .15s}}
.modal-close-btn:hover{{background:#b74227;color:#fff}}
.modal-nav{{display:flex;gap:6px;align-items:center;overflow-x:auto;-webkit-overflow-scrolling:touch;padding-bottom:8px;margin-bottom:10px}}
.modal-filter-btn{{border:1px solid #c9c1b6;background:#fff;color:#514a43;border-radius:6px;padding:4px 10px;font:inherit;font-size:12.5px;font-weight:700;white-space:nowrap;cursor:pointer;transition:all .15s}}
.modal-filter-btn:hover{{border-color:#b74227;color:#b74227;background:#fff8f5}}
.modal-filter-btn.is-active{{background:#b74227;color:#fff;border-color:#b74227}}
.modal-search-wrap{{margin-bottom:14px}}
.modal-search{{width:100%;box-sizing:border-box;border:1px solid #c9c1b6;border-radius:7px;padding:8px 12px;font:inherit;font-size:13.5px}}
.modal-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(130px,1fr));gap:10px;align-items:start;grid-auto-rows:max-content;max-height:58vh;overflow-y:auto;padding-right:4px}}
.picker-card{{appearance:none;-webkit-appearance:none;display:flex;flex-direction:column;height:auto;flex-shrink:0;box-sizing:border-box;padding:0;border:1px solid #ded8cf;border-radius:8px;background:#fff;cursor:pointer;overflow:hidden;text-align:left;position:relative;transition:transform .15s,box-shadow .15s,border-color .15s}}
.picker-card:hover{{transform:translateY(-2px);border-color:#b74227;box-shadow:0 4px 12px rgba(0,0,0,0.1)}}
.picker-card.is-selected{{border-color:#b74227;box-shadow:0 0 0 2px #b74227}}
.picker-card.is-selected .picker-card-check{{display:flex}}
.picker-card-check{{display:none;position:absolute;top:6px;right:6px;width:20px;height:20px;border-radius:50%;background:#2a854a;color:#fff;align-items:center;justify-content:center;font-size:11px;font-weight:900;box-shadow:0 1px 4px rgba(0,0,0,0.25);z-index:2}}
.picker-card-img{{width:100%;height:auto;flex-shrink:0;display:block;background:#f2ede5}}
.picker-card-info{{padding:5px 6px;background:#fffdfa;display:flex;flex-direction:column;gap:1px}}
.picker-card-id{{font-size:10.5px;font-weight:800;color:#b74227}}
.picker-card-name{{font-size:11px;font-weight:700;color:#24211e;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;line-height:1.2}}

.modal-footer{{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-top:14px;padding-top:12px;border-top:1px solid #eee8df}}
.modal-footer-info{{font-size:13px;font-weight:750;color:#514a43}}
.modal-footer-actions{{display:flex;align-items:center;gap:8px}}
.btn-modal-action{{border-radius:6px;padding:6px 14px;font:inherit;font-size:12.5px;font-weight:750;cursor:pointer;transition:all .15s}}
.btn-modal-clear{{border:1px solid #dcd5ca;background:#fff;color:#786f65}}
.btn-modal-clear:hover{{border-color:#b74227;color:#b74227;background:#fff8f5}}
.btn-modal-confirm{{border:1px solid #b74227;background:#b74227;color:#fff}}
.btn-modal-confirm:hover{{background:#cf4f33;border-color:#cf4f33}}

/* Retained Guides */
.guides-section{{margin-top:20px}}
.guides-title{{font-size:18px;font-weight:800;color:#24211e;margin:0 0 14px;display:flex;align-items:center;gap:6px}}
.tutorials-list{{display:flex;flex-direction:column;gap:16px}}
.tutorial-card{{border:1px solid #ded8cf;border-radius:14px;background:#fff;padding:18px 22px;box-shadow:0 2px 8px rgba(0,0,0,0.04);transition:transform .15s,box-shadow .15s}}
.tutorial-card:hover{{box-shadow:0 5px 16px rgba(0,0,0,0.07)}}
.card-summary{{margin:0 0 10px;font-size:14.5px;color:#2e2a25;line-height:1.6;font-weight:500}}
.formula-box{{display:flex;align-items:baseline;flex-wrap:wrap;gap:6px 8px;padding:10px 14px;background:#f8f6f0;border-left:4px solid #b74227;border-radius:0 8px 8px 0;margin:0}}
.formula-label{{font-size:13px;font-weight:750;color:#b74227;white-space:nowrap;user-select:none}}
.formula-text{{font-size:13.5px;font-weight:600;color:#332e29;word-break:break-word;flex:1 1 auto}}
.copy-btn{{display:inline-flex;align-items:center;justify-content:center;width:24px;height:24px;padding:0;border:1px solid #c9c1b6;border-radius:5px;background:#fff;color:#b74227;cursor:pointer;transition:all .15s;flex-shrink:0;align-self:center}}
.copy-btn:hover{{border-color:#b74227;background:#fff0eb;color:#9f351f}}
.copy-btn.copied{{border-color:#2a854a;background:#2a854a;color:#fff}}
[hidden]{{display:none!important}}

@media(max-width:860px){{
  .extra-fields-grid{{grid-template-columns:1fr}}
  .selector-options-row{{grid-template-columns:1fr;gap:6px}}
}}
@media(max-width:760px){{
  main{{padding:16px 18px 40px}}
  .site-nav{{padding:10px 16px;flex-wrap:wrap;gap:8px}}
  .nav-right{{width:100%;justify-content:flex-start;gap:6px;margin-left:0}}
  .site-nav a{{padding:6px 10px;font-size:13px}}
  .assembler-box{{padding:16px 18px}}
  .step-card{{padding:14px 16px}}
  .step-header{{flex-direction:column;align-items:flex-start;gap:10px}}
  .step-toolbar{{margin-left:0;width:100%;justify-content:flex-start}}
  .output-actions{{margin-left:0;width:100%}}
  .copy-main-btn{{width:100%;justify-content:center}}
  .modal-grid{{grid-template-columns:repeat(auto-fill,minmax(105px,1fr))}}
}}
</style>
{IMAGE_FALLBACK_SCRIPT}
</head><body>
<header class="sticky-header">
{build_site_nav("tutorials.html")}
</header>
<main>
<!-- Prompt Builder -->
<section class="assembler-section">
  <div class="assembler-box">
    <div class="assembler-header">
      <div class="assembler-title-wrap">
        <h1 class="assembler-title">🛠️ Prompt Builder</h1>
      </div>
      <p class="assembler-sub">Visually combine layouts, artistic styles, color palettes, tones, and custom references into ready-to-paste prompts in real time.</p>
    </div>

    <div class="assembler-steps">
      <!-- Step 1: Mode & Negative Space -->
      <section class="step-card">
        <div class="step-header">
          <div class="step-title-wrap">
            <span class="step-badge">1</span>
            <h2 class="step-title">Mode &amp; Negative Space</h2>
          </div>
        </div>
        <div class="step-body">
          <div class="mode-row">
            <div class="mode-item">
              <span class="mode-label">Mode:</span>
              <div class="mode-group" role="radiogroup" aria-label="Generation Mode">
                <button type="button" class="mode-btn is-active" data-mode="pure">Image Only</button>
                <button type="button" class="mode-btn" data-mode="graphic-text">Text + Image</button>
                <button type="button" class="mode-btn" data-mode="poster">Poster</button>
                <button type="button" class="mode-btn" data-mode="article-illust">Article Illustration</button>
                <button type="button" class="mode-btn" data-mode="article-cover">Article Cover</button>
                <button type="button" class="mode-btn" data-mode="photo">Photography</button>
              </div>
            </div>
            <div class="mode-item">
              <span class="mode-label">Negative Space:</span>
              <div class="density-group" role="radiogroup" aria-label="Negative Space">
                <button type="button" class="density-btn is-active" data-whitespace="normal">Balanced</button>
                <button type="button" class="density-btn" data-whitespace="moderate" title="[Airy composition with generous negative space]">Airy</button>
                <button type="button" class="density-btn" data-whitespace="high" title="[Abundant negative space, minimalist cropped focus on key details]">Minimal</button>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- Step 2: Theme & Content -->
      <section class="step-card">
        <div class="step-header">
          <div class="step-title-wrap">
            <span class="step-badge">2</span>
            <h2 class="step-title">Theme &amp; Content</h2>
          </div>
        </div>
        <div class="step-body">
          <div class="form-group">
            <label for="input-theme" class="form-label" id="theme-label-text">Theme:</label>
            <textarea id="input-theme" class="text-input text-area" rows="2" placeholder="Enter your theme, or pass a file/folder path (e.g. A cozy rainy-day indie bookshop / Sleeping tabby cat by the window, or /path/to/article.md)..." aria-label="Theme, File, or Folder Path"></textarea>
          </div>

          <!-- Extra fields for poster mode only -->
          <div class="extra-fields-grid" id="poster-extra-fields" hidden>
            <div class="form-group">
              <label for="input-audience" class="form-label">Audience:</label>
              <input type="text" id="input-audience" class="text-input" placeholder="e.g. Indie creators / Outdoor campers / Families...">
            </div>
            <div class="form-group">
              <label for="input-channel" class="form-label">Distribution Channel:</label>
              <input type="text" id="input-channel" class="text-input" placeholder="e.g. Instagram / Print poster / Roll-up banner / Newsletter...">
            </div>
          </div>

          <!-- Extra fields for photo mode only -->
          <div class="extra-fields-grid single-col" id="photo-extra-fields" hidden>
            <div class="form-group mood-form-group">
              <div class="selector-options-row">
                <label for="input-shoot-type" class="form-label">Photography Style:</label>
                <div class="mood-presets-row" role="group" aria-label="Photography Style Presets">
                  <button type="button" class="shoot-type-preset-btn" data-type="Couple">Couple</button>
                  <button type="button" class="shoot-type-preset-btn" data-type="Wedding">Wedding</button>
                  <button type="button" class="shoot-type-preset-btn" data-type="Solo Portrait">Solo Portrait</button>
                  <button type="button" class="shoot-type-preset-btn" data-type="Family">Family</button>
                  <button type="button" class="shoot-type-preset-btn" data-type="Editorial Fashion">Editorial Fashion</button>
                  <button type="button" class="shoot-type-preset-btn" data-type="Street Documentary">Street Documentary</button>
                  <button type="button" class="shoot-type-preset-btn" data-type="Analog Film">Analog Film</button>
                  <button type="button" class="shoot-type-preset-btn" data-type="Cosplay">Cosplay</button>
                  <button type="button" class="shoot-type-preset-btn" data-type="Candid Travel">Candid Travel</button>
                  <button type="button" class="shoot-type-preset-btn" data-type="Headshot">Headshot</button>
                </div>
              </div>
              <div class="ratio-input-wrap" style="max-width:100%">
                <input type="text" id="input-shoot-type" class="text-input ratio-input" placeholder="Click tags above, or type a custom photography style...">
                <button type="button" id="btn-clear-shoot-type" class="ratio-clear-btn" title="Clear photography style" aria-label="Clear photography style" hidden>×</button>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- Step 3: Aspect Ratio & Mood -->
      <section class="step-card">
        <div class="step-header">
          <div class="step-title-wrap">
            <span class="step-badge">3</span>
            <h2 class="step-title">Aspect Ratio &amp; Mood</h2>
          </div>
        </div>
        <div class="step-body">
          <!-- Ratio Selector Form Group -->
          <div class="form-group ratio-form-group">
            <div class="selector-options-row">
              <label for="input-ratio" class="form-label">Aspect Ratio:</label>
              <div class="ratio-presets-row" role="group" aria-label="Aspect Ratio Presets">
                <button type="button" class="ratio-preset-btn is-active" data-ratio="3:4">Social Portrait (3:4)</button>
                <button type="button" class="ratio-preset-btn" data-ratio="16:9">Widescreen / Blog / YouTube (16:9)</button>
                <button type="button" class="ratio-preset-btn" data-ratio="1.91:1">Open Graph / Social Link (1.91:1)</button>
                <button type="button" class="ratio-preset-btn" data-ratio="5:2">X Article Cover (5:2)</button>
                <button type="button" class="ratio-preset-btn" data-ratio="4:3">Article Illustration (4:3)</button>
                <button type="button" class="ratio-preset-btn" data-ratio="1:1">Square (1:1)</button>
                <button type="button" class="ratio-preset-btn" data-ratio="9:16">Vertical Story / Reels (9:16)</button>
                <button type="button" class="ratio-preset-btn" data-ratio="2.35:1">Cinemascope / Ultra-Wide (2.35:1)</button>
              </div>
            </div>
            <div class="ratio-input-wrap">
              <input type="text" id="input-ratio" class="text-input ratio-input" value="3:4" placeholder="Enter or click a preset, e.g. 3:4, 16:9, 5:2 (customizable)">
              <button type="button" id="btn-clear-ratio" class="ratio-clear-btn" title="Clear ratio" aria-label="Clear ratio">×</button>
            </div>
          </div>

          <!-- Mood Selector Form Group -->
          <div class="form-group mood-form-group">
            <div class="selector-options-row">
              <label for="input-mood" class="form-label">Mood:</label>
              <div class="mood-presets-row" role="group" aria-label="Mood Presets">
                <button type="button" class="mood-preset-btn" data-mood="Cozy">Cozy</button>
                <button type="button" class="mood-preset-btn" data-mood="Whimsical">Whimsical</button>
                <button type="button" class="mood-preset-btn" data-mood="Relaxed">Relaxed</button>
                <button type="button" class="mood-preset-btn" data-mood="Humorous">Humorous</button>
                <button type="button" class="mood-preset-btn" data-mood="Poetic">Poetic</button>
                <button type="button" class="mood-preset-btn" data-mood="Romantic">Romantic</button>
                <button type="button" class="mood-preset-btn" data-mood="Vibrant">Vibrant</button>
                <button type="button" class="mood-preset-btn" data-mood="Nostalgic">Nostalgic</button>
                <button type="button" class="mood-preset-btn" data-mood="Melancholy">Melancholy</button>
                <button type="button" class="mood-preset-btn" data-mood="Solitary">Solitary</button>
                <button type="button" class="mood-preset-btn" data-mood="Tense">Tense</button>
                <button type="button" class="mood-preset-btn" data-mood="Solemn">Solemn</button>
                <button type="button" class="mood-preset-btn" data-mood="Absurd">Absurd</button>
                <button type="button" class="mood-preset-btn" data-mood="Eerie">Eerie</button>
                <button type="button" class="mood-preset-btn" data-mood="Mysterious">Mysterious</button>
                <button type="button" class="mood-preset-btn" data-mood="Intense">Intense</button>
              </div>
            </div>
            <div class="ratio-input-wrap">
              <input type="text" id="input-mood" class="text-input ratio-input" placeholder="Type or pick moods above (multi-select, e.g. Cozy, Relaxed)">
              <button type="button" id="btn-clear-mood" class="ratio-clear-btn" title="Clear mood" aria-label="Clear mood" hidden>×</button>
            </div>
          </div>
        </div>
      </section>

      <!-- Step 4: Visual Assets & Style Composition -->
      <section class="step-card">
        <div class="step-header">
          <div class="step-title-wrap">
            <span class="step-badge">4</span>
            <h2 class="step-title">Reference Assets &amp; Style Composition</h2>
            <label class="fusion-checkbox-wrap" id="fusion-checkbox-wrap">
              <input type="checkbox" id="checkbox-fusion" class="fusion-checkbox">
              <span class="fusion-checkbox-text">Style Fusion</span>
            </label>
            <label class="fusion-checkbox-wrap" id="tone-checkbox-wrap">
              <input type="checkbox" id="checkbox-tone" class="fusion-checkbox">
              <span class="fusion-checkbox-text">Tone</span>
            </label>
          </div>
          <div class="step-toolbar">
            <button type="button" id="btn-gacha" class="btn-tool" title="Randomly pick layout, style, and color">
              <span>🎲</span>
              <span>Surprise Me</span>
            </button>
            <button type="button" id="btn-reset" class="btn-tool" title="Clear all selections">
              <span>🧹</span>
              <span>Reset All</span>
            </button>
          </div>
        </div>
        <div class="step-body">
          <!-- Reference Assets Module (Multi-Asset Tray) -->
          <div class="assets-module" id="assets-module">
            <div class="assets-module-header">
              <div class="assets-header-left">
                <span class="assets-module-title">👤 <span>Custom Library</span></span>
                <span class="assets-module-desc">Optional · Multi-select reference sheets to maintain consistent character, prop, and scene identity</span>
              </div>
              <div class="assets-header-actions">
                <button type="button" id="btn-clear-assets" class="btn-clear-assets" hidden>Clear Assets</button>
                <button type="button" class="btn-add-assets" data-picker="asset">
                  <span>+</span>
                  <span>Add Assets</span>
                </button>
              </div>
            </div>

            <!-- Empty state: large dashed trigger -->
            <button type="button" id="assets-empty-trigger" class="assets-empty-trigger" data-picker="asset">
              <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/><line x1="19" y1="8" x2="19" y2="14"/><line x1="16" y1="11" x2="22" y2="11"/></svg>
              <span>Click to pick reference assets (multi-select characters CH, props PR, scenes SCN)</span>
            </button>

            <!-- Filled tray: cards flow -->
            <div id="assets-tray-cards" class="assets-tray-cards" hidden></div>
          </div>

          <div class="slots-grid" id="slots-grid">
            <!-- Layout Slot -->
            <div class="slot-card" id="slot-layout">
              <div class="slot-header">
                <span class="slot-title">📐 <span>Layout</span></span>
                <span class="slot-optional" id="slot-layout-optional">Optional ({layouts_count})</span>
              </div>
              <button type="button" class="slot-trigger" data-picker="layout">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="3" width="18" height="18" rx="2"/><line x1="3" y1="9" x2="21" y2="9"/><line x1="9" y1="21" x2="9" y2="9"/></svg>
                <span>Pick Layout ({layouts_count})</span>
              </button>
              <div class="slot-filled" hidden>
                <div class="slot-img-wrap"><img src="" alt=""></div>
                <div class="slot-meta">
                  <span class="slot-code"></span>
                  <span class="slot-name"></span>
                </div>
                <div class="slot-actions">
                  <button type="button" class="btn-change" data-picker="layout">Change</button>
                  <button type="button" class="btn-clear" data-clear="layout" title="Clear selection" aria-label="Clear selection">×</button>
                </div>
              </div>
            </div>

            <!-- Single Style Slot (Default) -->
            <div class="slot-card" id="slot-style">
              <div class="slot-header">
                <span class="slot-title">🎨 <span>Style</span></span>
                <span class="slot-optional">Optional ({styles_count})</span>
              </div>
              <button type="button" class="slot-trigger" data-picker="style">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="10"/><path d="M12 2a4.5 4.5 0 0 0 0 9 4.5 4.5 0 0 1 0 9 10 10 0 0 1 0-18z"/></svg>
                <span>Pick Style ({styles_count})</span>
              </button>
              <div class="slot-filled" hidden>
                <div class="slot-img-wrap"><img src="" alt=""></div>
                <div class="slot-meta">
                  <span class="slot-code"></span>
                  <span class="slot-name"></span>
                </div>
                <div class="slot-actions">
                  <button type="button" class="btn-change" data-picker="style">Change</button>
                  <button type="button" class="btn-clear" data-clear="style" title="Clear selection" aria-label="Clear selection">×</button>
                </div>
              </div>
            </div>

            <!-- Fusion Character Style Slot (Hidden when not fusion) -->
            <div class="slot-card" id="slot-char-style" hidden>
              <div class="slot-header">
                <span class="slot-title">🎭 <span>Character Style</span></span>
                <span class="slot-optional">Optional ({styles_count})</span>
              </div>
              <button type="button" class="slot-trigger" data-picker="char-style">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="10"/><path d="M12 2a4.5 4.5 0 0 0 0 9 4.5 4.5 0 0 1 0 9 10 10 0 0 1 0-18z"/></svg>
                <span>Pick Character Style</span>
              </button>
              <div class="slot-filled" hidden>
                <div class="slot-img-wrap"><img src="" alt=""></div>
                <div class="slot-meta">
                  <span class="slot-code"></span>
                  <span class="slot-name"></span>
                </div>
                <div class="slot-actions">
                  <button type="button" class="btn-change" data-picker="char-style">Change</button>
                  <button type="button" class="btn-clear" data-clear="char-style" title="Clear selection" aria-label="Clear selection">×</button>
                </div>
              </div>
            </div>

            <!-- Fusion Scene Style Slot (Hidden when not fusion) -->
            <div class="slot-card" id="slot-scene-style" hidden>
              <div class="slot-header">
                <span class="slot-title">🌄 <span>Scene Style</span></span>
                <span class="slot-optional">Optional ({styles_count})</span>
              </div>
              <button type="button" class="slot-trigger" data-picker="scene-style">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><polyline points="21 15 16 10 5 21"/></svg>
                <span>Pick Scene Style</span>
              </button>
              <div class="slot-filled" hidden>
                <div class="slot-img-wrap"><img src="" alt=""></div>
                <div class="slot-meta">
                  <span class="slot-code"></span>
                  <span class="slot-name"></span>
                </div>
                <div class="slot-actions">
                  <button type="button" class="btn-change" data-picker="scene-style">Change</button>
                  <button type="button" class="btn-clear" data-clear="scene-style" title="Clear selection" aria-label="Clear selection">×</button>
                </div>
              </div>
            </div>

            <!-- Theme Color Slot -->
            <div class="slot-card" id="slot-color">
              <div class="slot-header">
                <span class="slot-title">🌈 <span>Theme Color</span></span>
                <span class="slot-optional">Optional ({colors_count})</span>
              </div>
              <button type="button" class="slot-trigger" data-picker="color">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 15h18"/></svg>
                <span>Pick Theme Color ({colors_count})</span>
              </button>
              <div class="slot-filled" hidden>
                <div class="slot-img-wrap"><img src="" alt=""></div>
                <div class="slot-meta">
                  <span class="slot-code"></span>
                  <span class="slot-name"></span>
                </div>
                <div class="slot-actions">
                  <button type="button" class="btn-change" data-picker="color">Change</button>
                  <button type="button" class="btn-clear" data-clear="color" title="Clear selection" aria-label="Clear selection">×</button>
                </div>
              </div>
            </div>

            <!-- Tone Slot (Hidden when not enabled) -->
            <div class="slot-card" id="slot-tone" hidden>
              <div class="slot-header">
                <span class="slot-title">💡 <span>Tone</span></span>
                <span class="slot-optional" id="slot-tone-optional">Optional ({tones_count}) · Multi</span>
              </div>
              <button type="button" class="slot-trigger" data-picker="tone">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/></svg>
                <span>Pick Visual Tone ({tones_count})</span>
              </button>
              <div class="slot-filled" hidden>
                <div class="slot-img-wrap">
                  <img src="" alt="">
                  <span class="slot-count-badge" id="slot-tone-badge" hidden>+1</span>
                </div>
                <div class="slot-meta">
                  <span class="slot-code"></span>
                  <span class="slot-name"></span>
                </div>
                <div class="slot-actions">
                  <button type="button" class="btn-change" data-picker="tone">Change</button>
                  <button type="button" class="btn-clear" data-clear="tone" title="Clear selection" aria-label="Clear selection">×</button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- Step 5: Assembled Generation Command -->
      <section class="step-card step-output-card">
        <div class="step-header">
          <div class="step-title-wrap">
            <span class="step-badge">5</span>
            <h2 class="step-title output-title">Generated Prompt Command</h2>
            <label class="fusion-checkbox-wrap" id="batch-checkbox-wrap">
              <input type="checkbox" id="checkbox-batch" class="fusion-checkbox">
              <span class="fusion-checkbox-text">Batch Generation</span>
            </label>
            <label class="fusion-checkbox-wrap" id="mix-layouts-checkbox-wrap" hidden>
              <input type="checkbox" id="checkbox-mix-layouts" class="fusion-checkbox">
              <span class="fusion-checkbox-text">Mix Multiple Layouts</span>
            </label>
          </div>
          <div class="output-actions">
            <button type="button" id="btn-copy-assembled" class="copy-main-btn">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path></svg>
              <span id="copy-btn-text">Copy Command</span>
            </button>
          </div>
        </div>
        <div class="step-body">
          <pre class="assembled-text" id="assembled-text"></pre>
        </div>
      </section>
    </div>
  </div>
</section>

<!-- Playbook & Recipes -->
<section class="guides-section">
  <h2 class="guides-title">📖 Prompting Playbook &amp; Recipes</h2>
  <div class="tutorials-list" id="tutorials-list">{cards_str}</div>
</section>
</main>

<!-- Reusable Visual Picker Dialog -->
<dialog id="picker-dialog" class="picker-modal" aria-labelledby="picker-title">
  <div class="modal-header">
    <h3 id="picker-title" class="modal-title">Select</h3>
    <button type="button" class="modal-close-btn close" aria-label="Close">Close ×</button>
  </div>
  <div class="modal-nav" id="picker-filters"></div>
  <div class="modal-search-wrap">
    <input type="search" id="picker-search" class="modal-search" placeholder="Search ID or name...">
  </div>
  <div class="modal-grid" id="picker-grid"></div>
  <div class="modal-footer" id="modal-asset-footer" hidden>
    <div class="modal-footer-info" id="modal-asset-summary">Selected 0 assets</div>
    <div class="modal-footer-actions">
      <button type="button" id="btn-modal-clear-assets" class="btn-modal-action btn-modal-clear">Clear All</button>
      <button type="button" id="btn-modal-confirm-assets" class="btn-modal-action btn-modal-confirm">Done</button>
    </div>
  </div>
</dialog>

<script src="../../../images/custom/custom_assets.js" onerror="window.CUSTOM_ASSETS_DATA=null;"></script>
<script>
const OFFICIAL_ASSETS_DATA = {assets_json_str};
let ASSETS_DATA = [...OFFICIAL_ASSETS_DATA];
if (window.CUSTOM_ASSETS_DATA && typeof window.CUSTOM_ASSETS_DATA === 'object') {{
  ['characters', 'props', 'scenes'].forEach(cat => {{
    const list = window.CUSTOM_ASSETS_DATA[cat] || [];
    if (Array.isArray(list)) {{
      list.forEach(item => {{
        if (item && item.id && !ASSETS_DATA.some(x => x.id === item.id)) {{
          ASSETS_DATA.push({{
            id: item.id,
            name: item.name || item.id,
            cat: cat,
            img: item.image || '',
            tags: item.tags || ["Custom Asset"],
            is_custom: true
          }});
        }}
      }});
    }}
  }});
}}
const STYLES_DATA = {styles_json_str};
const LAYOUTS_DATA = {layouts_json_str};
const COLORS_DATA = {colors_json_str};
const COLOR_CATEGORIES = {color_categories_json_str};
const TONES_DATA = {tones_json_str};

const inputTheme=document.querySelector('#input-theme'),themeLabelText=document.querySelector('#theme-label-text'),inputAudience=document.querySelector('#input-audience'),inputChannel=document.querySelector('#input-channel'),posterExtraFields=document.querySelector('#poster-extra-fields');
const inputShootType=document.querySelector('#input-shoot-type'),photoExtraFields=document.querySelector('#photo-extra-fields'),btnClearShootType=document.querySelector('#btn-clear-shoot-type');
const inputRatio=document.querySelector('#input-ratio'),btnClearRatio=document.querySelector('#btn-clear-ratio');
const inputMood=document.querySelector('#input-mood'),btnClearMood=document.querySelector('#btn-clear-mood');
const assembledText=document.querySelector('#assembled-text'),btnCopyAssembled=document.querySelector('#btn-copy-assembled'),copyBtnText=document.querySelector('#copy-btn-text');
const pickerDialog=document.querySelector('#picker-dialog'),pickerTitle=document.querySelector('#picker-title'),pickerFilters=document.querySelector('#picker-filters'),pickerSearch=document.querySelector('#picker-search'),pickerGrid=document.querySelector('#picker-grid');
const checkboxFusion=document.querySelector('#checkbox-fusion'),fusionWrap=document.querySelector('#fusion-checkbox-wrap');
const checkboxTone=document.querySelector('#checkbox-tone'),toneWrap=document.querySelector('#tone-checkbox-wrap'),slotTone=document.querySelector('#slot-tone');
const checkboxBatch=document.querySelector('#checkbox-batch'),batchWrap=document.querySelector('#batch-checkbox-wrap');
const checkboxMixLayouts=document.querySelector('#checkbox-mix-layouts'),mixLayoutsWrap=document.querySelector('#mix-layouts-checkbox-wrap');
const slotsGrid=document.querySelector('#slots-grid'),slotStyle=document.querySelector('#slot-style'),slotCharStyle=document.querySelector('#slot-char-style'),slotSceneStyle=document.querySelector('#slot-scene-style');
const modalAssetFooter=document.querySelector('#modal-asset-footer'),modalAssetSummary=document.querySelector('#modal-asset-summary');
const btnModalClearAssets=document.querySelector('#btn-modal-clear-assets'),btnModalConfirmAssets=document.querySelector('#btn-modal-confirm-assets');
const assetsTrayCards=document.querySelector('#assets-tray-cards'),assetsEmptyTrigger=document.querySelector('#assets-empty-trigger'),btnClearAssets=document.querySelector('#btn-clear-assets');

let currentMode = 'pure';
let currentWhitespace = 'normal';
let selectedAssets = [];
let selectedLayout = null;
let selectedStyle = null;
let selectedCharStyle = null;
let selectedSceneStyle = null;
let selectedColor = null;
let selectedTones = [];
let currentPickerType = null;
let currentPickerFilter = 'all';
let isFusionActive = false;
let isToneActive = false;
let isBatchActive = false;
let isMixLayoutsActive = false;

const PLACEHOLDERS = {{
  theme: "Enter your theme, or pass a file/folder path (e.g. Autumn spiced latte / Sleeping cat by the window, or /path/to/folder)...",
  themePhoto: "Optional: Enter a theme or setting, or local file/folder path (e.g. Sunset coastline / Vintage film street), or leave blank for AI recommendations...",
  articlePath: "Enter absolute local file or folder path (supports single post or batch folders, e.g. /path/to/article.md)...",
  articleCoverPath: "Enter absolute local file or folder path (e.g. /path/to/article.md), or paste your article text..."
}};

function updateModalAssetCount() {{
  if (!modalAssetSummary) return;
  const count = selectedAssets.length;
  modalAssetSummary.textContent = `Selected ${{count}} asset${{count === 1 ? '' : 's'}}`;
}}

function renderAssetsTray() {{
  if (!assetsTrayCards || !assetsEmptyTrigger) return;
  if (selectedAssets.length === 0) {{
    assetsEmptyTrigger.hidden = false;
    assetsTrayCards.hidden = true;
    if (btnClearAssets) btnClearAssets.hidden = true;
    assetsTrayCards.innerHTML = '';
    return;
  }}

  assetsEmptyTrigger.hidden = true;
  assetsTrayCards.hidden = false;
  if (btnClearAssets) {{
    btnClearAssets.hidden = false;
    btnClearAssets.textContent = `Clear Assets (${{selectedAssets.length}})`;
  }}

  const cardsHtml = selectedAssets.map(item => {{
    let badgeCls = 'is-char';
    let badgeLabel = `${{item.id}} Character`;
    if (item.id.startsWith('PR-') || item.cat === 'props') {{
      badgeCls = 'is-prop';
      badgeLabel = `${{item.id}} Prop`;
    }} else if (item.id.startsWith('SCN-') || item.cat === 'scenes') {{
      badgeCls = 'is-scene';
      badgeLabel = `${{item.id}} Scene`;
    }}
    const displayName = item.name;
    return `
      <div class="asset-tray-card" data-asset-id="${{item.id}}">
        <div class="asset-tray-thumb-wrap">
          <img class="asset-tray-img" src="${{item.img}}" alt="${{displayName}}">
        </div>
        <div class="asset-tray-info">
          <span class="asset-badge ${{badgeCls}}">${{badgeLabel}}</span>
          <span class="asset-tray-name" title="${{displayName}}">${{displayName}}</span>
        </div>
        <button type="button" class="asset-remove-btn" data-remove-asset="${{item.id}}" title="Remove" aria-label="Remove">×</button>
      </div>
    `;
  }}).join('');

  const moreBtnHtml = `
    <button type="button" class="asset-tray-more" data-picker="asset">
      <span>+</span>
      <span>Add More</span>
    </button>
  `;

  assetsTrayCards.innerHTML = cardsHtml + moreBtnHtml;
}}

function updatePrompt() {{
  const parts = [];

  if (isFusionActive) {{
    parts.push('[Style Fusion Design]');
    if (currentMode === 'poster') parts.push('Poster mode');
    else if (currentMode === 'graphic-text') parts.push('Text + Image mode');
    else if (currentMode === 'article-illust') parts.push('Article illustration mode');
    else if (currentMode === 'article-cover') parts.push('Article cover mode');
    else if (currentMode === 'photo') parts.push('Photography mode — propose 3 creative concepts first for me to choose from');
  }} else {{
    if (currentMode === 'poster') parts.push('Please generate a poster prompt for me');
    else if (currentMode === 'graphic-text') parts.push('Text + Image mode');
    else if (currentMode === 'article-illust') parts.push('Article illustration mode');
    else if (currentMode === 'article-cover') parts.push('Please design an article cover');
    else if (currentMode === 'photo') parts.push('Photography mode — propose 3 creative concepts first for me to choose from');
  }}

  if (selectedAssets && selectedAssets.length > 0) {{
    const charIds = [];
    const propIds = [];
    const sceneIds = [];
    selectedAssets.forEach(a => {{
      if (a.id.startsWith('PR-') || a.cat === 'props') propIds.push(a.id);
      else if (a.id.startsWith('SCN-') || a.cat === 'scenes') sceneIds.push(a.id);
      else charIds.push(a.id);
    }});
    if (charIds.length > 0) parts.push(`Character: ${{charIds.join(', ')}}`);
    if (propIds.length > 0) parts.push(`Prop: ${{propIds.join(', ')}}`);
    if (sceneIds.length > 0) parts.push(`Scene: ${{sceneIds.join(', ')}}`);
  }}

  if (selectedLayout && currentMode !== 'article-illust' && currentMode !== 'article-cover') {{
    parts.push(`Layout: ${{selectedLayout.id}}`);
  }}

  if (isFusionActive) {{
    if (selectedCharStyle) parts.push(`Character style: ${{selectedCharStyle.id}}`);
    if (selectedSceneStyle) parts.push(`Scene style: ${{selectedSceneStyle.id}}`);
  }} else {{
    if (selectedStyle) parts.push(`Style: ${{selectedStyle.id}}`);
  }}

  if (selectedColor) {{
    parts.push(`Theme color: ${{selectedColor.id}}`);
  }}

  if (isToneActive && selectedTones && selectedTones.length > 0) {{
    const toneParts = selectedTones.map(t => `${{t.name}} (${{t.id}})`);
    parts.push(`Tone: ${{toneParts.join(', ')}}`);
  }}

  const ratioVal = inputRatio ? inputRatio.value.trim() : '';
  if (ratioVal) {{
    parts.push(`Aspect ratio: ${{ratioVal}}`);
  }}

  const moodVal = inputMood ? inputMood.value.trim() : '';
  if (moodVal) {{
    parts.push(`Mood: ${{moodVal}}`);
  }}

  if (currentWhitespace === 'moderate') {{
    parts.push('[Airy composition with generous negative space]');
  }} else if (currentWhitespace === 'high') {{
    parts.push('[Abundant negative space, minimalist cropped focus on key details]');
  }}

  const missingStyleOrColor = isFusionActive
    ? (!selectedCharStyle || !selectedSceneStyle || !selectedColor)
    : (!selectedStyle || !selectedColor);
  if (missingStyleOrColor) {{
    parts.push('auto-select remaining options');
  }}

  const themeVal = inputTheme.value.trim();
  if (currentMode === 'article-illust') {{
    parts.push(`File or article path: ${{themeVal || '[Enter File or Folder Path]'}}`);
  }} else if (currentMode === 'article-cover') {{
    parts.push(`Article: ${{themeVal || '[Enter file/folder path or article text]'}}`);
    let scenario = 'Editorial Article Cover';
    if (ratioVal === '5:2') scenario = 'X Article Cover';
    else if (ratioVal === '1.91:1') scenario = 'Open Graph / Social Link Cover';
    else if (ratioVal === '16:9') scenario = 'Blog / Substack / Video Cover';
    else if (ratioVal === '2.35:1') scenario = 'Ultra-Wide Cinemascope Cover';
    else if (ratioVal === '3:4') scenario = 'Social Portrait Cover';
    else if (ratioVal === '9:16') scenario = 'Vertical Short Cover';
    parts.push(`Scenario: ${{scenario}}`);
  }} else if (currentMode === 'photo') {{
    const shootTypeVal = inputShootType ? inputShootType.value.trim() : '';
    if (shootTypeVal) parts.push(`Photography style: ${{shootTypeVal}}`);
    if (themeVal) parts.push(`Theme: ${{themeVal}}`);
  }} else {{
    parts.push(`Theme: ${{themeVal || '[Enter Theme]'}}`);
  }}

  if (currentMode === 'poster') {{
    const audienceVal = inputAudience.value.trim();
    parts.push(`Audience: ${{audienceVal || '[Enter Audience]'}}`);
    const channelVal = inputChannel.value.trim();
    parts.push(`Channel: ${{channelVal || '[Enter Channel]'}}`);
  }}

  let promptText = parts.join(', ');
  if (isBatchActive) {{
    promptText += ' | Batch Generation';
    if (isMixLayoutsActive) {{
      promptText += ' | Mix Multiple Layouts';
    }}
  }}
  assembledText.textContent = promptText;
}}

function updateSlotUI(type) {{
  if (type === 'asset') return;
  const slotEl = document.querySelector(`#slot-${{type}}`);
  if (!slotEl) return;
  const trigger = slotEl.querySelector('.slot-trigger');
  const filled = slotEl.querySelector('.slot-filled');
  const img = filled.querySelector('img');
  const code = filled.querySelector('.slot-code');
  const name = filled.querySelector('.slot-name');

  if (type === 'tone') {{
    const badge = slotEl.querySelector('#slot-tone-badge');
    if (selectedTones && selectedTones.length > 0) {{
      slotEl.classList.add('has-value');
      trigger.hidden = true;
      filled.hidden = false;
      const first = selectedTones[0];
      img.src = first.img;
      img.alt = first.name;
      if (selectedTones.length > 1) {{
        if (badge) {{
          badge.textContent = `+${{selectedTones.length - 1}}`;
          badge.hidden = false;
        }}
        code.textContent = selectedTones.map(t => t.id).join(', ');
        name.textContent = selectedTones.map(t => t.name).join(', ');
      }} else {{
        if (badge) badge.hidden = true;
        code.textContent = first.id;
        name.textContent = first.name;
      }}
    }} else {{
      slotEl.classList.remove('has-value');
      trigger.hidden = false;
      filled.hidden = true;
      img.src = '';
      if (badge) badge.hidden = true;
      code.textContent = '';
      name.textContent = '';
    }}
    return;
  }}

  let item = null;
  if (type === 'layout') item = selectedLayout;
  if (type === 'style') item = selectedStyle;
  if (type === 'char-style') item = selectedCharStyle;
  if (type === 'scene-style') item = selectedSceneStyle;
  if (type === 'color') item = selectedColor;

  if (item) {{
    slotEl.classList.add('has-value');
    trigger.hidden = true;
    filled.hidden = false;
    img.src = item.img;
    img.alt = item.name;
    code.textContent = item.id ? ((type === 'style' || type === 'char-style' || type === 'scene-style') ? `#${{item.id}}` : item.id) : '';
    name.textContent = item.name || '';
  }} else {{
    slotEl.classList.remove('has-value');
    trigger.hidden = false;
    filled.hidden = true;
    img.src = '';
    code.textContent = '';
    name.textContent = '';
  }}
}}

function setMode(mode) {{
  currentMode = mode;
  document.querySelectorAll('.mode-btn').forEach(btn => {{
    btn.classList.toggle('is-active', btn.dataset.mode === mode);
  }});
  posterExtraFields.hidden = (mode !== 'poster');
  if (photoExtraFields) photoExtraFields.hidden = (mode !== 'photo');

  const slotLayout = document.querySelector('#slot-layout');
  const optTag = document.querySelector('#slot-layout-optional');
  const isIllust = mode === 'article-illust';
  const isCover = mode === 'article-cover';
  const isArticleTask = isIllust || isCover;
  if (slotLayout) {{
    slotLayout.classList.toggle('is-disabled', isArticleTask);
    const triggerBtn = slotLayout.querySelector('.slot-trigger');
    if (triggerBtn) triggerBtn.disabled = isArticleTask;
    const changeBtn = slotLayout.querySelector('.btn-change');
    if (changeBtn) changeBtn.disabled = isArticleTask;
    const clearBtn = slotLayout.querySelector('.btn-clear');
    if (clearBtn) clearBtn.disabled = isArticleTask;
  }}
  if (optTag) {{
    optTag.textContent = isArticleTask ? 'N/A' : `Optional ({layouts_count})`;
  }}
  if (isArticleTask && selectedLayout) {{
    selectedLayout = null;
    updateSlotUI('layout');
  }}

  const defaultRatios = {{
    'pure': '3:4',
    'graphic-text': '3:4',
    'poster': '9:16',
    'article-illust': '4:3',
    'article-cover': '16:9',
    'photo': '3:4'
  }};
  const targetRatio = defaultRatios[mode];
  if (targetRatio && inputRatio) {{
    inputRatio.value = targetRatio;
    if (btnClearRatio) btnClearRatio.hidden = false;
    document.querySelectorAll('.ratio-preset-btn').forEach(b => {{
      b.classList.toggle('is-active', b.dataset.ratio === targetRatio);
    }});
  }}

  if (mode === 'article-illust') {{
    if (themeLabelText) themeLabelText.textContent = 'File or Folder Path:';
    if (inputTheme) inputTheme.placeholder = PLACEHOLDERS.articlePath;
  }} else if (mode === 'article-cover') {{
    if (themeLabelText) themeLabelText.textContent = 'File / Folder Path or Text:';
    if (inputTheme) inputTheme.placeholder = PLACEHOLDERS.articleCoverPath;
  }} else if (mode === 'photo') {{
    if (themeLabelText) themeLabelText.textContent = 'Theme:';
    if (inputTheme) inputTheme.placeholder = PLACEHOLDERS.themePhoto;
  }} else {{
    if (themeLabelText) themeLabelText.textContent = 'Theme:';
    if (inputTheme) inputTheme.placeholder = PLACEHOLDERS.theme;
  }}
  autoResizeTheme();
  updatePrompt();
}}

function setWhitespace(val) {{
  currentWhitespace = val;
  document.querySelectorAll('.density-btn').forEach(btn => {{
    btn.classList.toggle('is-active', btn.dataset.whitespace === val);
  }});
  updatePrompt();
}}

// Visual Picker Logic
function openPicker(type) {{
  if (type === 'layout' && (currentMode === 'article-illust' || currentMode === 'article-cover')) return;
  currentPickerType = type;
  currentPickerFilter = 'all';
  pickerSearch.value = '';
  pickerSearch.placeholder = 'Search ID or name...';

  if (modalAssetFooter) {{
    modalAssetFooter.hidden = !['asset', 'tone'].includes(type);
  }}

  if (type === 'asset') {{
    pickerTitle.textContent = 'Select Visual Asset (Character / Prop / Scene)';
    renderAssetFilters();
    updateModalAssetCount();
  }} else if (type === 'tone') {{
    pickerTitle.textContent = 'Select Tone ({tones_count} · Multi-select)';
    renderToneFilters();
    updateModalToneCount();
  }} else if (type === 'layout') {{
    pickerTitle.textContent = 'Select Layout ({layouts_count})';
    renderLayoutFilters();
  }} else if (type === 'style' || type === 'char-style' || type === 'scene-style') {{
    pickerTitle.textContent = type === 'char-style'
      ? 'Select Character Style ({styles_count})'
      : (type === 'scene-style' ? 'Select Scene Style ({styles_count})' : 'Select Visual Style ({styles_count})');
    renderStyleFilters();
  }} else if (type === 'color') {{
    pickerTitle.textContent = 'Select Theme Color ({colors_count})';
    renderColorFilters();
  }}
  renderPickerItems();
  pickerDialog.showModal();
}}

function renderToneFilters() {{
  const groups = [
    {{ id: 'all', label: 'All' }},
    {{ id: 'key', label: 'Key & Exposure' }},
    {{ id: 'contrast', label: 'Contrast & Transition' }},
    {{ id: 'atmosphere', label: 'Atmosphere & Style' }}
  ];
  pickerFilters.innerHTML = groups.map(g => {{
    const count = g.id === 'all' ? TONES_DATA.length : TONES_DATA.filter(x => x.cat === g.id).length;
    const isActive = currentPickerFilter === g.id ? ' is-active' : '';
    return `<button type="button" class="modal-filter-btn${{isActive}}" data-filter="${{g.id}}">${{g.label}} (${{count}})</button>`;
  }}).join('');
  attachFilterEvents();
}}

function updateModalToneCount() {{
  if (!modalAssetSummary) return;
  const count = selectedTones.length;
  modalAssetSummary.textContent = `${{count}} Tone${{count === 1 ? '' : 's'}} Selected`;
}}

function renderAssetFilters() {{
  const charCount = ASSETS_DATA.filter(x => x.cat === 'characters').length;
  const propCount = ASSETS_DATA.filter(x => x.cat === 'props').length;
  const sceneCount = ASSETS_DATA.filter(x => x.cat === 'scenes').length;
  pickerFilters.innerHTML = `
    <button type="button" class="modal-filter-btn is-active" data-filter="all">All (${{ASSETS_DATA.length}})</button>
    <button type="button" class="modal-filter-btn" data-filter="characters">Characters (${{charCount}})</button>
    <button type="button" class="modal-filter-btn" data-filter="props">Props (${{propCount}})</button>
    <button type="button" class="modal-filter-btn" data-filter="scenes">Scenes (${{sceneCount}})</button>
  `;
  attachFilterEvents();
}}

function renderLayoutFilters() {{
  const scCount = LAYOUTS_DATA.filter(x => x.cat === 'social-card').length;
  const igCount = LAYOUTS_DATA.filter(x => x.cat === 'infographic').length;
  const sbCount = LAYOUTS_DATA.filter(x => x.cat === 'comic-storyboard').length;
  const ipCount = LAYOUTS_DATA.filter(x => x.cat === 'ip-character').length;
  const ecCount = LAYOUTS_DATA.filter(x => x.cat === 'ecommerce').length;
  const logoCount = LAYOUTS_DATA.filter(x => x.cat === 'logo').length;
  pickerFilters.innerHTML = `
    <button type="button" class="modal-filter-btn is-active" data-filter="all">All (${{LAYOUTS_DATA.length}})</button>
    <button type="button" class="modal-filter-btn" data-filter="social-card">Social Cards (SC) (${{scCount}})</button>
    <button type="button" class="modal-filter-btn" data-filter="infographic">Infographics (IG) (${{igCount}})</button>
    <button type="button" class="modal-filter-btn" data-filter="comic-storyboard">Comic Storyboards (SB) (${{sbCount}})</button>
    <button type="button" class="modal-filter-btn" data-filter="ip-character">Characters &amp; Mascots (IP) (${{ipCount}})</button>
    <button type="button" class="modal-filter-btn" data-filter="ecommerce">E-commerce (EC) (${{ecCount}})</button>
    <button type="button" class="modal-filter-btn" data-filter="logo">Logo Design (LG) (${{logoCount}})</button>
  `;
  attachFilterEvents();
}}

function renderStyleFilters() {{
  const groups = [
    {{ id: 'all', label: 'All' }},
    {{ id: 'FA', label: 'FA Editorial' }},
    {{ id: 'FB', label: 'FB Picture Books' }},
    {{ id: 'FC', label: 'FC Modern Graphic' }},
    {{ id: 'FD', label: 'FD Japanese' }},
    {{ id: 'FE', label: 'FE Heritage Print' }},
    {{ id: 'FF', label: 'FF 3D & Paper' }},
    {{ id: 'FG', label: 'FG Anime & Cel' }},
    {{ id: 'FH', label: 'FH Mixed Media' }},
    {{ id: 'FI', label: 'FI Photography' }}
  ];
  pickerFilters.innerHTML = groups.map(g => {{
    const count = g.id === 'all' ? STYLES_DATA.length : STYLES_DATA.filter(x => x.group === g.id).length;
    const isActive = currentPickerFilter === g.id ? ' is-active' : '';
    return `<button type="button" class="modal-filter-btn${{isActive}}" data-filter="${{g.id}}">${{g.label}} (${{count}})</button>`;
  }}).join('');
  attachFilterEvents();
}}

function renderColorFilters() {{
  pickerFilters.innerHTML = COLOR_CATEGORIES.map(cat => {{
    const count = cat.id === 'all' ? COLORS_DATA.length : COLORS_DATA.filter(x => x.cat === cat.id).length;
    const isActive = currentPickerFilter === cat.id ? ' is-active' : '';
    return `<button type="button" class="modal-filter-btn${{isActive}}" data-filter="${{cat.id}}">${{cat.label}} (${{count}})</button>`;
  }}).join('');
  attachFilterEvents();
}}

function attachFilterEvents() {{
  pickerFilters.querySelectorAll('.modal-filter-btn').forEach(btn => {{
    btn.addEventListener('click', () => {{
      pickerFilters.querySelectorAll('.modal-filter-btn').forEach(b => b.classList.remove('is-active'));
      btn.classList.add('is-active');
      currentPickerFilter = btn.dataset.filter;
      renderPickerItems();
    }});
  }});
}}

function renderPickerItems() {{
  const query = pickerSearch.value.trim().toLowerCase();
  let list = [];
  let selectedId = null;

  if (currentPickerType === 'asset') {{
    list = ASSETS_DATA;
  }} else if (currentPickerType === 'tone') {{
    list = TONES_DATA;
  }} else if (currentPickerType === 'layout') {{
    list = LAYOUTS_DATA;
    selectedId = selectedLayout ? selectedLayout.id : null;
  }} else if (currentPickerType === 'style' || currentPickerType === 'char-style' || currentPickerType === 'scene-style') {{
    list = STYLES_DATA;
    if (currentPickerType === 'style') selectedId = selectedStyle ? selectedStyle.id : null;
    else if (currentPickerType === 'char-style') selectedId = selectedCharStyle ? selectedCharStyle.id : null;
    else if (currentPickerType === 'scene-style') selectedId = selectedSceneStyle ? selectedSceneStyle.id : null;
  }} else if (currentPickerType === 'color') {{
    list = COLORS_DATA;
    selectedId = selectedColor ? selectedColor.id : null;
  }}

  const filtered = list.filter(item => {{
    if (currentPickerType === 'asset' || currentPickerType === 'tone' || currentPickerType === 'layout' || currentPickerType === 'color') {{
      if (currentPickerFilter !== 'all' && item.cat !== currentPickerFilter) return false;
    }} else if (currentPickerType === 'style' || currentPickerType === 'char-style' || currentPickerType === 'scene-style') {{
      if (currentPickerFilter !== 'all' && item.group !== currentPickerFilter) return false;
    }}
    if (query) {{
      const q = query;
      const idMatch = item.id && item.id.toLowerCase().includes(q);
      const nameMatch = item.name && item.name.toLowerCase().includes(q);
      const refMatch = item.ref && item.ref.toLowerCase().includes(q);
      const tagsMatch = item.tags && item.tags.some(t => String(t).toLowerCase().includes(q));
      const descMatch = item.desc && item.desc.toLowerCase().includes(q);
      const groupMatch = (item.group && item.group.toLowerCase().includes(q)) || (item.group_name && item.group_name.toLowerCase().includes(q));
      const fiMatch = item.group === 'FI' && ('photo'.includes(q) || 'realistic'.includes(q) || 'photography'.includes(q));
      return idMatch || nameMatch || refMatch || tagsMatch || descMatch || groupMatch || fiMatch;
    }}
    return true;
  }});

  pickerGrid.innerHTML = filtered.map(item => {{
    const displayName = item.name;
    const dimAttrs = (item.w && item.h) ? ` width="${{item.w}}" height="${{item.h}}"` : '';
    if (currentPickerType === 'asset') {{
      const isSel = selectedAssets.some(x => x.id === item.id);
      return `
        <button type="button" class="picker-card${{isSel ? ' is-selected' : ''}}" data-id="${{item.id}}">
          <img class="picker-card-img" src="${{item.img}}"${{dimAttrs}} alt="${{displayName}}" loading="lazy">
          <span class="picker-card-check">✓</span>
          <div class="picker-card-info">
            <span class="picker-card-id">${{item.id}}</span>
            <span class="picker-card-name" title="${{displayName}}">${{displayName}}</span>
          </div>
        </button>
      `;
    }}

    if (currentPickerType === 'tone') {{
      const isSel = selectedTones.some(x => x.id === item.id);
      return `
        <button type="button" class="picker-card${{isSel ? ' is-selected' : ''}}" data-id="${{item.id}}" title="${{item.desc || displayName}}">
          <img class="picker-card-img" src="${{item.img}}"${{dimAttrs}} alt="${{displayName}}" loading="lazy">
          <span class="picker-card-check">✓</span>
          <div class="picker-card-info">
            <span class="picker-card-id">${{item.id}}</span>
            <span class="picker-card-name" title="${{displayName}}">${{displayName}}</span>
          </div>
        </button>
      `;
    }}

    const isSel = selectedId === item.id;
    const badge = (currentPickerType === 'style' || currentPickerType === 'char-style' || currentPickerType === 'scene-style') ? `#${{item.id}}` : item.id;
    const badgeHtml = badge ? `<span class="picker-card-id">${{badge}}</span>` : '';
    return `
      <button type="button" class="picker-card${{isSel ? ' is-selected' : ''}}" data-id="${{item.id}}">
        <img class="picker-card-img" src="${{item.img}}"${{dimAttrs}} alt="${{displayName}}" loading="lazy">
        <div class="picker-card-info">
          ${{badgeHtml}}
          <span class="picker-card-name" title="${{displayName}}">${{displayName}}</span>
        </div>
      </button>
    `;
  }}).join('');

  pickerGrid.querySelectorAll('.picker-card').forEach(card => {{
    card.addEventListener('click', () => {{
      const id = card.dataset.id;
      const found = list.find(x => x.id === id);
      if (!found) return;

      if (currentPickerType === 'asset') {{
        const existIdx = selectedAssets.findIndex(x => x.id === found.id);
        if (existIdx >= 0) {{
          selectedAssets.splice(existIdx, 1);
          card.classList.remove('is-selected');
        }} else {{
          selectedAssets.push(found);
          card.classList.add('is-selected');
        }}
        updateModalAssetCount();
        renderAssetsTray();
        updatePrompt();
        return;
      }}

      if (currentPickerType === 'tone') {{
        const existIdx = selectedTones.findIndex(x => x.id === found.id);
        if (existIdx >= 0) {{
          selectedTones.splice(existIdx, 1);
          card.classList.remove('is-selected');
        }} else {{
          selectedTones.push(found);
          card.classList.add('is-selected');
        }}
        updateModalToneCount();
        updateSlotUI('tone');
        updatePrompt();
        return;
      }}

      if (currentPickerType === 'layout') selectedLayout = found;
      if (currentPickerType === 'color') selectedColor = found;
      if (currentPickerType === 'style') selectedStyle = found;
      if (currentPickerType === 'char-style') {{
        if (selectedSceneStyle && selectedSceneStyle.id === found.id) {{
          alert('Character style and scene style must be different!');
          return;
        }}
        selectedCharStyle = found;
      }}
      if (currentPickerType === 'scene-style') {{
        if (selectedCharStyle && selectedCharStyle.id === found.id) {{
          alert('Character style and scene style must be different!');
          return;
        }}
        selectedSceneStyle = found;
      }}
      updateSlotUI(currentPickerType);
      updatePrompt();
      pickerDialog.close();
    }});
  }});
}}

pickerSearch.addEventListener('input', renderPickerItems);
pickerDialog.querySelector('.close').addEventListener('click', () => pickerDialog.close());
pickerDialog.addEventListener('click', e => {{ if (e.target === pickerDialog) pickerDialog.close(); }});

if (btnModalClearAssets) {{
  btnModalClearAssets.addEventListener('click', () => {{
    if (currentPickerType === 'asset') {{
      selectedAssets = [];
      updateModalAssetCount();
      renderPickerItems();
      renderAssetsTray();
      updatePrompt();
    }} else if (currentPickerType === 'tone') {{
      selectedTones = [];
      updateModalToneCount();
      renderPickerItems();
      updateSlotUI('tone');
      updatePrompt();
    }}
  }});
}}

if (btnModalConfirmAssets) {{
  btnModalConfirmAssets.addEventListener('click', () => {{
    if (currentPickerType === 'tone') {{
      updateSlotUI('tone');
      updatePrompt();
    }}
    pickerDialog.close();
  }});
}}

document.addEventListener('click', e => {{
  const removeAssetBtn = e.target.closest('[data-remove-asset]');
  if (removeAssetBtn) {{
    const id = removeAssetBtn.dataset.removeAsset;
    selectedAssets = selectedAssets.filter(x => x.id !== id);
    renderAssetsTray();
    updatePrompt();
    if (pickerDialog.open && currentPickerType === 'asset') {{
      updateModalAssetCount();
      renderPickerItems();
    }}
    return;
  }}

  const clearAssetsBtn = e.target.closest('#btn-clear-assets');
  if (clearAssetsBtn) {{
    selectedAssets = [];
    renderAssetsTray();
    updatePrompt();
    if (pickerDialog.open && currentPickerType === 'asset') {{
      updateModalAssetCount();
      renderPickerItems();
    }}
    return;
  }}

  const trigger = e.target.closest('[data-picker]');
  if (trigger) {{
    if (trigger.dataset.picker === 'layout' && (currentMode === 'article-illust' || currentMode === 'article-cover')) return;
    openPicker(trigger.dataset.picker);
    return;
  }}
  const clearBtn = e.target.closest('[data-clear]');
  if (clearBtn) {{
    const type = clearBtn.dataset.clear;
    if (type === 'layout' && (currentMode === 'article-illust' || currentMode === 'article-cover')) return;
    if (type === 'layout') selectedLayout = null;
    if (type === 'style') selectedStyle = null;
    if (type === 'char-style') selectedCharStyle = null;
    if (type === 'scene-style') selectedSceneStyle = null;
    if (type === 'color') selectedColor = null;
    if (type === 'tone') selectedTones = [];
    updateSlotUI(type);
    updatePrompt();
  }}
}});

document.querySelectorAll('.mode-btn').forEach(btn => {{
  btn.addEventListener('click', () => setMode(btn.dataset.mode));
}});

document.querySelectorAll('.density-btn').forEach(btn => {{
  btn.addEventListener('click', () => setWhitespace(btn.dataset.whitespace));
}});

function autoResizeTheme() {{
  if (!inputTheme) return;
  inputTheme.style.height = 'auto';
  inputTheme.style.height = Math.max(inputTheme.scrollHeight, 58) + 'px';
}}

[inputAudience, inputChannel].forEach(el => {{
  if (el) el.addEventListener('input', updatePrompt);
}});
if (inputTheme) {{
  inputTheme.addEventListener('input', () => {{
    autoResizeTheme();
    updatePrompt();
  }});
}}

document.querySelectorAll('.ratio-preset-btn').forEach(btn => {{
  btn.addEventListener('click', () => {{
    const ratio = btn.dataset.ratio;
    if (btn.classList.contains('is-active')) {{
      btn.classList.remove('is-active');
      if (inputRatio) inputRatio.value = '';
      if (btnClearRatio) btnClearRatio.hidden = true;
    }} else {{
      document.querySelectorAll('.ratio-preset-btn').forEach(b => b.classList.remove('is-active'));
      btn.classList.add('is-active');
      if (inputRatio) inputRatio.value = ratio;
      if (btnClearRatio) btnClearRatio.hidden = false;
    }}
    updatePrompt();
  }});
}});

if (inputRatio) {{
  inputRatio.addEventListener('input', () => {{
    const val = inputRatio.value.trim();
    if (btnClearRatio) btnClearRatio.hidden = !val;
    document.querySelectorAll('.ratio-preset-btn').forEach(b => {{
      b.classList.toggle('is-active', b.dataset.ratio === val);
    }});
    updatePrompt();
  }});
}}

if (btnClearRatio) {{
  btnClearRatio.addEventListener('click', () => {{
    if (inputRatio) {{
      inputRatio.value = '';
      inputRatio.focus();
    }}
    btnClearRatio.hidden = true;
    document.querySelectorAll('.ratio-preset-btn').forEach(b => b.classList.remove('is-active'));
    updatePrompt();
  }});
}}

document.querySelectorAll('.mood-preset-btn').forEach(btn => {{
  btn.addEventListener('click', () => {{
    const tag = btn.dataset.mood;
    const rawVal = inputMood ? inputMood.value.trim() : '';
    let currentTags = rawVal ? rawVal.split(/[,\\/]+|\\s+/).map(s => s.trim()).filter(Boolean) : [];
    const idx = currentTags.findIndex(t => t.toLowerCase() === tag.toLowerCase());
    if (idx >= 0) {{
      currentTags.splice(idx, 1);
      btn.classList.remove('is-active');
    }} else {{
      currentTags.push(tag);
      btn.classList.add('is-active');
    }}
    if (inputMood) {{
      inputMood.value = currentTags.join(', ');
      if (btnClearMood) btnClearMood.hidden = currentTags.length === 0;
    }}
    updatePrompt();
  }});
}});

if (inputMood) {{
  inputMood.addEventListener('input', () => {{
    const rawVal = inputMood.value.trim();
    if (btnClearMood) btnClearMood.hidden = !rawVal;
    const tokens = rawVal ? rawVal.split(/[,\\/]+|\\s+/).map(s => s.trim().toLowerCase()).filter(Boolean) : [];
    const tokenSet = new Set(tokens);
    document.querySelectorAll('.mood-preset-btn').forEach(b => {{
      b.classList.toggle('is-active', tokenSet.has(b.dataset.mood.toLowerCase()));
    }});
    updatePrompt();
  }});
}}

if (btnClearMood) {{
  btnClearMood.addEventListener('click', () => {{
    if (inputMood) {{
      inputMood.value = '';
      inputMood.focus();
    }}
    btnClearMood.hidden = true;
    document.querySelectorAll('.mood-preset-btn').forEach(b => b.classList.remove('is-active'));
    updatePrompt();
  }});
}}

document.querySelectorAll('.shoot-type-preset-btn').forEach(btn => {{
  btn.addEventListener('click', () => {{
    const tag = btn.dataset.type;
    const rawVal = inputShootType ? inputShootType.value.trim() : '';
    let currentTags = rawVal ? rawVal.split(/[,\\/]+/).map(s => s.trim()).filter(Boolean) : [];
    const idx = currentTags.findIndex(t => t.toLowerCase() === tag.toLowerCase());
    if (idx >= 0) {{
      currentTags.splice(idx, 1);
      btn.classList.remove('is-active');
    }} else {{
      currentTags.push(tag);
      btn.classList.add('is-active');
    }}
    if (inputShootType) {{
      inputShootType.value = currentTags.join(', ');
      if (btnClearShootType) btnClearShootType.hidden = currentTags.length === 0;
    }}
    updatePrompt();
  }});
}});

if (inputShootType) {{
  inputShootType.addEventListener('input', () => {{
    const rawVal = inputShootType.value.trim();
    if (btnClearShootType) btnClearShootType.hidden = !rawVal;
    const tokens = rawVal ? rawVal.split(/[,\\/]+/).map(s => s.trim().toLowerCase()).filter(Boolean) : [];
    const tokenSet = new Set(tokens);
    document.querySelectorAll('.shoot-type-preset-btn').forEach(b => {{
      b.classList.toggle('is-active', tokenSet.has(b.dataset.type.toLowerCase()));
    }});
    updatePrompt();
  }});
}}

if (btnClearShootType) {{
  btnClearShootType.addEventListener('click', () => {{
    if (inputShootType) {{
      inputShootType.value = '';
      inputShootType.focus();
    }}
    btnClearShootType.hidden = true;
    document.querySelectorAll('.shoot-type-preset-btn').forEach(b => b.classList.remove('is-active'));
    updatePrompt();
  }});
}}

if (checkboxFusion) {{
  checkboxFusion.addEventListener('change', () => {{
    isFusionActive = checkboxFusion.checked;
    if (fusionWrap) fusionWrap.classList.toggle('is-active', isFusionActive);
    if (slotsGrid) slotsGrid.classList.toggle('is-fusion', isFusionActive);
    if (slotStyle) slotStyle.hidden = isFusionActive;
    if (slotCharStyle) slotCharStyle.hidden = !isFusionActive;
    if (slotSceneStyle) slotSceneStyle.hidden = !isFusionActive;
    if (isFusionActive && selectedStyle && !selectedCharStyle) {{
      selectedCharStyle = selectedStyle;
      updateSlotUI('char-style');
    }}
    updatePrompt();
  }});
}}

if (checkboxTone) {{
  checkboxTone.addEventListener('change', () => {{
    isToneActive = checkboxTone.checked;
    if (toneWrap) toneWrap.classList.toggle('is-active', isToneActive);
    if (slotsGrid) slotsGrid.classList.toggle('is-tone', isToneActive);
    if (slotTone) slotTone.hidden = !isToneActive;
    updateSlotUI('tone');
    updatePrompt();
  }});
}}

if (checkboxBatch) {{
  checkboxBatch.addEventListener('change', () => {{
    isBatchActive = checkboxBatch.checked;
    if (batchWrap) batchWrap.classList.toggle('is-active', isBatchActive);
    if (!isBatchActive) {{
      isMixLayoutsActive = false;
      if (checkboxMixLayouts) checkboxMixLayouts.checked = false;
      if (mixLayoutsWrap) {{
        mixLayoutsWrap.classList.remove('is-active');
        mixLayoutsWrap.hidden = true;
      }}
    }} else {{
      if (mixLayoutsWrap) mixLayoutsWrap.hidden = false;
    }}
    updatePrompt();
  }});
}}

if (checkboxMixLayouts) {{
  checkboxMixLayouts.addEventListener('change', () => {{
    isMixLayoutsActive = checkboxMixLayouts.checked;
    if (mixLayoutsWrap) mixLayoutsWrap.classList.toggle('is-active', isMixLayoutsActive);
    updatePrompt();
  }});
}}

document.querySelector('#btn-gacha').addEventListener('click', () => {{
  if (currentMode !== 'article-illust' && currentMode !== 'article-cover') {{
    selectedLayout = LAYOUTS_DATA[Math.floor(Math.random() * LAYOUTS_DATA.length)];
  }} else {{
    selectedLayout = null;
  }}
  selectedColor = COLORS_DATA[Math.floor(Math.random() * COLORS_DATA.length)];
  if (isToneActive && TONES_DATA.length > 0) {{
    selectedTones = [TONES_DATA[Math.floor(Math.random() * TONES_DATA.length)]];
  }}
  if (isFusionActive) {{
    selectedCharStyle = STYLES_DATA[Math.floor(Math.random() * STYLES_DATA.length)];
    const remain = STYLES_DATA.filter(x => x.id !== selectedCharStyle.id);
    selectedSceneStyle = remain[Math.floor(Math.random() * remain.length)];
    updateSlotUI('layout');
    updateSlotUI('char-style');
    updateSlotUI('scene-style');
    updateSlotUI('color');
    if (isToneActive) updateSlotUI('tone');
    updatePrompt();
    return;
  }}
  selectedStyle = STYLES_DATA[Math.floor(Math.random() * STYLES_DATA.length)];
  updateSlotUI('layout');
  updateSlotUI('style');
  updateSlotUI('color');
  if (isToneActive) updateSlotUI('tone');
  updatePrompt();
}});

document.querySelector('#btn-reset').addEventListener('click', () => {{
  selectedAssets = [];
  selectedLayout = null;
  selectedStyle = null;
  selectedCharStyle = null;
  selectedSceneStyle = null;
  selectedColor = null;
  selectedTones = [];
  inputTheme.value = '';
  inputTheme.style.height = '';
  inputAudience.value = '';
  inputChannel.value = '';
  if (inputShootType) inputShootType.value = '';
  if (btnClearShootType) btnClearShootType.hidden = true;
  document.querySelectorAll('.shoot-type-preset-btn').forEach(b => b.classList.remove('is-active'));
  if (inputRatio) {{
    inputRatio.value = '';
    if (btnClearRatio) btnClearRatio.hidden = true;
    document.querySelectorAll('.ratio-preset-btn').forEach(b => b.classList.remove('is-active'));
  }}
  if (inputMood) {{
    inputMood.value = '';
    if (btnClearMood) btnClearMood.hidden = true;
    document.querySelectorAll('.mood-preset-btn').forEach(b => b.classList.remove('is-active'));
  }}
  isBatchActive = false;
  isMixLayoutsActive = false;
  if (checkboxBatch) checkboxBatch.checked = false;
  if (batchWrap) batchWrap.classList.remove('is-active');
  if (checkboxMixLayouts) checkboxMixLayouts.checked = false;
  if (mixLayoutsWrap) {{
    mixLayoutsWrap.classList.remove('is-active');
    mixLayoutsWrap.hidden = true;
  }}
  renderAssetsTray();
  updateSlotUI('layout');
  updateSlotUI('style');
  updateSlotUI('char-style');
  updateSlotUI('scene-style');
  updateSlotUI('color');
  updateSlotUI('tone');
  setWhitespace('normal');
  setMode('pure');
  try {{
    if (window.history && window.history.replaceState && window.location.search) {{
      window.history.replaceState({{}}, document.title, window.location.pathname);
    }}
  }} catch (e) {{}}
}});

btnCopyAssembled.addEventListener('click', async () => {{
  const text = assembledText.textContent;
  if (!text) return;
  try {{
    await navigator.clipboard.writeText(text);
  }} catch (e) {{
    const area = document.createElement('textarea');
    area.value = text;
    document.body.append(area);
    area.select();
    document.execCommand('copy');
    area.remove();
  }}
  copyBtnText.textContent = 'Copied!';
  btnCopyAssembled.classList.add('copied');
  setTimeout(() => {{
    copyBtnText.textContent = 'Copy Command';
    btnCopyAssembled.classList.remove('copied');
  }}, 1500);
}});

setMode(currentMode);

const urlParams = new URLSearchParams(window.location.search);
const modeParam = urlParams.get('mode');
const assetParam = urlParams.get('asset');
const styleParam = urlParams.get('style');
const layoutParam = urlParams.get('layout');
const colorParam = urlParams.get('color');
const toneParam = urlParams.get('tone');

if (modeParam && ['pure', 'graphic-text', 'poster', 'article-illust', 'article-cover', 'photo'].includes(modeParam)) {{
  setMode(modeParam);
}}

if (assetParam) {{
  assetParam.split(/[,\\s]+/).map(s => s.trim().toUpperCase()).filter(Boolean).forEach(tok => {{
    const found = ASSETS_DATA.find(x => x.id.toUpperCase() === tok);
    if (found && !selectedAssets.some(x => x.id === found.id)) selectedAssets.push(found);
  }});
  renderAssetsTray();
}}
if (styleParam) {{
  const clean = styleParam.trim().replace(/^#/, '').toUpperCase();
  const found = STYLES_DATA.find(x => x.id.toUpperCase() === clean);
  if (found) selectedStyle = found;
}}
if (layoutParam) {{
  const norm = layoutParam.trim().toUpperCase();
  const found = LAYOUTS_DATA.find(x => x.id.toUpperCase() === norm);
  if (found) selectedLayout = found;
}}
if (colorParam) {{
  const norm = colorParam.trim().toUpperCase();
  const found = COLORS_DATA.find(x => x.id.toUpperCase() === norm);
  if (found) selectedColor = found;
}}
if (toneParam) {{
  toneParam.split(/[,\\s]+/).map(s => s.trim().toUpperCase()).filter(Boolean).forEach(tok => {{
    const found = TONES_DATA.find(x => x.id.toUpperCase() === tok);
    if (found && !selectedTones.some(x => x.id === found.id)) selectedTones.push(found);
  }});
  if (selectedTones.length > 0) {{
    isToneActive = true;
    if (checkboxTone) checkboxTone.checked = true;
    if (toneWrap) toneWrap.classList.add('is-active');
    if (slotsGrid) slotsGrid.classList.add('is-tone');
    if (slotTone) slotTone.hidden = false;
  }}
}}

const batchParam = urlParams.get('batch');
if (batchParam === '1' || batchParam === 'true') {{
  isBatchActive = true;
  if (checkboxBatch) checkboxBatch.checked = true;
  if (batchWrap) batchWrap.classList.add('is-active');
  if (mixLayoutsWrap) mixLayoutsWrap.hidden = false;
  const mixParam = urlParams.get('mix') || urlParams.get('mix_layouts');
  if (mixParam === '1' || mixParam === 'true') {{
    isMixLayoutsActive = true;
    if (checkboxMixLayouts) checkboxMixLayouts.checked = true;
    if (mixLayoutsWrap) mixLayoutsWrap.classList.add('is-active');
  }}
}}

if (assetParam || styleParam || layoutParam || colorParam || toneParam || modeParam || batchParam) {{
  renderAssetsTray();
  updateSlotUI('layout');
  updateSlotUI('style');
  updateSlotUI('char-style');
  updateSlotUI('scene-style');
  updateSlotUI('color');
  updateSlotUI('tone');
  updatePrompt();
  try {{
    if (window.history && window.history.replaceState && window.location.search) {{
      window.history.replaceState({{}}, document.title, window.location.pathname);
    }}
  }} catch (e) {{}}
}}

const COPY_ICON = '{COPY_ICON_SVG}';
const CHECK_ICON = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="20 6 9 17 4 12"></polyline></svg>';

document.querySelectorAll('.formula-box').forEach(box => {{
  const btn = box.querySelector('.copy-btn');
  const label = box.querySelector('.formula-label');
  const doCopy = async () => {{
    if (!btn) return;
    const prompt = btn.dataset.prompt;
    if (!prompt) return;
    try {{
      await navigator.clipboard.writeText(prompt);
    }} catch (e) {{}}
    btn.innerHTML = CHECK_ICON;
    btn.classList.add('copied');
    setTimeout(() => {{
      btn.innerHTML = COPY_ICON;
      btn.classList.remove('copied');
    }}, 1500);
  }};
  if (btn) btn.addEventListener('click', doCopy);
  if (label) {{
    label.style.cursor = 'pointer';
    label.addEventListener('click', doCopy);
  }}
}});
</script><script src="local-navigation.js" defer></script></body></html>'''


def main() -> None:
    GALLERY.parent.mkdir(parents=True, exist_ok=True)
    GALLERY.write_text(build_html(), encoding="utf-8")
    print(f"Built interactive tutorials & visual Prompt Assembler Studio: {GALLERY}")


if __name__ == "__main__":
    main()
