#!/usr/bin/env python3
"""Assemble clean, deterministic English image-generation prompts from style, layout, and color IDs."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from layout_library import get_layout, load_layouts
from resolve_reference import load_json, normalize_style_id, resolve

SKILL = Path(__file__).resolve().parents[1]
STYLES_FILE = SKILL / "references" / "styles.json"
COLORS_FILE = SKILL / "references" / "colors.json"

GRAPHIC_TEXT_SUFFIX = (
    " [Text is required in this image. Keep text integrated into the artwork so typography and "
    "illustration breathe together. If the theme depicts a concrete visual scene, keep any overlaid "
    "copy short, editorial, and evocative rather than literally describing the picture; if the theme "
    "is conceptual, design a clear visual metaphor aligned with concise integrated text.]"
)
LOGO_SUFFIX = " [Premium brand identity logo design, balanced proportions, crisp silhouette, memorable mark.]"
REFERENCE_ISOLATION = (
    "Use the attached reference image strictly as a visual style guide for linework, medium, texture, "
    "color rendering, and shading. Do not copy its subjects, characters, poses, props, or setting; "
    "the user's written theme is the sole source of image content."
)


def load_colors() -> list[dict[str, object]]:
    if not COLORS_FILE.exists():
        return []
    return json.loads(COLORS_FILE.read_text(encoding="utf-8"))


def find_color(color_arg: str, colors: list[dict[str, object]]) -> dict[str, object]:
    raw = color_arg.strip()
    upper = raw.upper()
    if upper.startswith("C-") and upper[2:].isdigit():
        norm = f"C-{int(upper[2:]):02d}"
    else:
        norm = upper
    for c in colors:
        if str(c["id"]).upper() == norm or str(c.get("name", "")).strip().lower() == raw.lower():
            return c
    raise SystemExit(f"Unknown color ID or name: {color_arg}")


def auto_recommend(theme: str, styles: list[dict[str, object]], colors: list[dict[str, object]], layouts: list[dict[str, object]]) -> tuple[dict[str, object], dict[str, object], dict[str, object] | None, str]:
    t = theme.lower()
    if any(k in t for k in ("comic", "story", "strip", "panel", "dialogue", "humor", "funny", "cat", "dog")):
        style_id, color_id, layout_id = "FA-018", "C-29", "SB-001"
        reason = "Playful humorous dialogue pairs cleanly with Minimal Deadpan Cartoon (FA-018), Ochre (C-29), and a classic 4-panel storyboard (SB-001)."
    elif any(k in t for k in ("guide", "roadmap", "steps", "architecture", "workflow", "checklist", "comparison", "infographic", "tips")):
        style_id, color_id, layout_id = "FA-001", "C-10", "IG-003"
        reason = "Structured knowledge or step-by-step explainers shine with Editorial Ink Watercolor (FA-001), Sage Green (C-10), and an Illustrated Explainer Layout (IG-003)."
    elif any(k in t for k in ("logo", "brand", "cafe", "studio", "shop", "bakery", "bookshop", "emblem", "badge")):
        style_id, color_id, layout_id = "FB-003", "C-26", "LG-003"
        reason = "Boutique brand identity matches Classic Storybook Gouache (FB-003), Persimmon Orange (C-26), and Emblem Lockup (LG-003)."
    elif any(k in t for k in ("product", "bottle", "sneaker", "skincare", "packaging", "ecommerce", "bag")):
        style_id, color_id, layout_id = "FI-001", "C-30", "EC-001"
        reason = "Commercial product showcase fits Clean Editorial Studio Photography (FI-001), Ivory (C-30), and Hero Product Card (EC-001)."
    elif any(k in t for k in ("autumn", "coffee", "tea", "rain", "book", "cozy", "kitchen", "bakery")):
        style_id, color_id, layout_id = "FB-001", "C-29", "SC-001"
        reason = "Warm lifestyle storytelling fits Storybook Watercolor & Ink (FB-001), Ochre (C-29), and Airy Social Card (SC-001)."
    elif any(k in t for k in ("neon", "cyber", "synth", "future", "space", "sci-fi", "night", "tokyo", "city")):
        style_id, color_id, layout_id = "FG-004", "C-04", None
        reason = "Nocturnal futuristic energy pairs vividly with Retro VHS City Anime Cel (FG-004) and Cobalt Blue (C-04)."
    else:
        style_id, color_id, layout_id = "FD-001", "C-06", None
        reason = "Balanced contemporary illustration with Clean Airy Line & Soft Wash (FD-001) and Peacock Blue (C-06)."

    chosen_style = next(s for s in styles if s["number"] == style_id)
    chosen_color = next(c for c in colors if c["id"] == color_id) if colors else None
    chosen_layout = next((l for l in layouts if l["id"] == layout_id), None) if layout_id else None
    return chosen_style, chosen_color, chosen_layout, reason


def main() -> None:
    parser = argparse.ArgumentParser(description="Compile deterministic English prompts for Handraw.")
    parser.add_argument("--style", help="Canonical style ID (e.g. FA-001).")
    parser.add_argument("--layout", help="Canonical layout ID (e.g. SC-001, IG-003, SB-001, LG-001).")
    parser.add_argument("--color", help="Color ID or name (e.g. C-01 or 'Klein Blue').")
    parser.add_argument("--theme", required=True, help="Scene theme, topic, or subject description.")
    parser.add_argument("--model", default="gpt-image-2.6", help="Target image model.")
    parser.add_argument("--mode", choices=["pure-image", "graphic-text"], default="pure-image", help="Output text mode.")
    parser.add_argument("--extra", default="", help="Optional extra modifiers.")
    parser.add_argument("--auto", action="store_true", help="Automatically recommend style, color, and layout for the theme.")
    args = parser.parse_args()

    styles = load_json(STYLES_FILE)
    colors = load_colors()
    layouts = load_layouts()

    if args.auto:
        chosen_style, chosen_color, chosen_layout, reason = auto_recommend(args.theme, styles, colors, layouts)
        print(f"Reasoning: {reason}")
        print(f"Selected style: {chosen_style['number']} · {chosen_style['generation_name']}")
        if chosen_color:
            print(f"Selected color: {chosen_color['id']} · {chosen_color['name']}")
        if chosen_layout:
            print(f"Selected layout: {chosen_layout['id']} · {chosen_layout.get('name_en') or chosen_layout['name']}")
        style_arg = str(chosen_style["number"])
        color_info = chosen_color
        layout_info = chosen_layout
    else:
        if not args.style and not args.layout and not args.color:
            raise SystemExit("Error: Provide --style, --layout, --color, or --auto.")
        style_arg = normalize_style_id(args.style) if args.style else None
        color_info = find_color(args.color, colors) if args.color else None
        layout_info = get_layout(args.layout) if args.layout else None

    parts: list[str] = []
    if style_arg:
        res = resolve(args.model, style_arg, styles=styles)
        parts.append(f"Style name: {res['generation_name']}.")
        if res.get("reference"):
            parts.append(f"Reference visual school: {res['reference']}.")
        if res.get("prompt_traits"):
            parts.append(f"Core style traits: {res['prompt_traits']}.")
        if res.get("use_reference_image") and res.get("reference_path"):
            parts.append(f"Reference image path: {res['reference_path']}. {REFERENCE_ISOLATION}")

    if color_info:
        parts.append(str(color_info["prompt"]).strip())

    parts.append(f"Theme: {args.theme.strip()}.")

    is_logo = bool(layout_info and str(layout_info["id"]).startswith("LG-"))
    layout_needs_text = bool(
        layout_info
        and (
            str(layout_info["id"]).startswith(("IG-", "SB-"))
            or (str(layout_info["id"]).startswith("SC-") and str(layout_info["id"]) != "SC-021")
        )
    )

    if layout_info:
        layout_name = layout_info.get("name_en") or layout_info["name"]
        parts.append(f"Layout: {layout_name}.")
        if layout_info.get("prompt"):
            parts.append(str(layout_info["prompt"]).strip())

    if args.extra.strip():
        parts.append(args.extra.strip())

    if is_logo:
        parts.append(LOGO_SUFFIX.strip())
    elif args.mode == "graphic-text" or layout_needs_text:
        if layout_needs_text and args.mode == "pure-image":
            print("Note: Selected layout includes text zones — automatically enabling graphic-text composition.")
        parts.append(GRAPHIC_TEXT_SUFFIX.strip())

    prompt = " ".join(p for p in parts if p)
    print("\nEnglish prompt:")
    print(prompt)
    if args.mode == "pure-image" and not layout_needs_text and not is_logo:
        print('\nCurrent mode: Pure Image. Reply "Switch to graphic-text mode" to integrate native typography.')


if __name__ == "__main__":
    main()
