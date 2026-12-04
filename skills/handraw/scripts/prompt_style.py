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


def auto_recommend(theme: str, styles: list[dict[str, object]], colors: list[dict[str, object]], layouts: list[dict[str, object]]) -> tuple[dict[str, object], dict[str, object] | None, dict[str, object] | None, str]:
    t = theme.lower()
    if any(k in t for k in ("comic", "story", "strip", "panel", "dialogue", "humor", "funny", "cat", "dog")):
        style_id, color_id, layout_id = "FA-018", "C-29", "SB-001"
        lead = "Playful humorous dialogue pairs cleanly with"
    elif any(k in t for k in ("guide", "roadmap", "steps", "architecture", "workflow", "checklist", "comparison", "infographic", "tips")):
        style_id, color_id, layout_id = "FA-001", "C-10", "IG-003"
        lead = "Structured knowledge or step-by-step explainers shine with"
    elif any(k in t for k in ("logo", "brand", "cafe", "studio", "shop", "bakery", "bookshop", "emblem", "badge")):
        style_id, color_id, layout_id = "FB-003", "C-26", "LG-003"
        lead = "Boutique brand identity matches"
    elif any(k in t for k in ("product", "bottle", "sneaker", "skincare", "packaging", "ecommerce", "bag")):
        style_id, color_id, layout_id = "FI-001", "C-30", "EC-001"
        lead = "Commercial product showcase fits"
    elif any(k in t for k in ("autumn", "coffee", "tea", "rain", "book", "cozy", "kitchen", "bakery")):
        style_id, color_id, layout_id = "FB-001", "C-29", "SC-001"
        lead = "Warm lifestyle storytelling fits"
    elif any(k in t for k in ("neon", "cyber", "synth", "future", "space", "sci-fi", "night", "tokyo", "city")):
        style_id, color_id, layout_id = "FG-004", "C-04", None
        lead = "Nocturnal cinematic energy pairs vividly with"
    else:
        style_id, color_id, layout_id = "FD-001", "C-06", None
        lead = "Balanced contemporary illustration fits"

    chosen_style = next(s for s in styles if s["number"] == style_id)
    chosen_color = next(c for c in colors if c["id"] == color_id) if colors else None
    chosen_layout = next((l for l in layouts if l["id"] == layout_id), None) if layout_id else None

    picked = [f"{chosen_style['generation_name']} ({chosen_style['number']})"]
    if chosen_color:
        picked.append(f"{chosen_color['name']} ({chosen_color['id']})")
    if chosen_layout:
        layout_label = chosen_layout.get("name_en") or chosen_layout["name"]
        picked.append(f"{layout_label} ({chosen_layout['id']})")
    if len(picked) > 2:
        summary = ", ".join(picked[:-1]) + f", and {picked[-1]}"
    elif len(picked) == 2:
        summary = f"{picked[0]} and {picked[1]}"
    else:
        summary = picked[0]
    reason = f"{lead} {summary}."
    return chosen_style, chosen_color, chosen_layout, reason


def main() -> None:
    parser = argparse.ArgumentParser(description="Compile deterministic English prompts for Handraw.")
    parser.add_argument("--style", help="Canonical style ID (e.g. FA-001).")
    parser.add_argument("--layout", help="Canonical layout ID (e.g. SC-001, IG-003, SB-001, LG-001).")
    parser.add_argument("--color", help="Color ID or name (e.g. C-01 or 'Klein Blue').")
    parser.add_argument("--theme", required=True, help="Scene theme, topic, or subject description.")
    parser.add_argument("--model", default="gpt-image-2.6", help="Target image model.")
    parser.add_argument("--mode", choices=["pure-image", "image-only", "graphic-text", "text-image"], default="pure-image", help="Output text mode.")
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
        if res.get("reference") and str(res["reference"]).strip().lower() != str(res["generation_name"]).strip().lower():
            parts.append(f"Reference aesthetic: {res['reference']}.")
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

    is_text_mode = args.mode in {"graphic-text", "text-image"}
    if is_logo:
        parts.append(LOGO_SUFFIX.strip())
    elif is_text_mode or layout_needs_text:
        if layout_needs_text and not is_text_mode:
            print("Note: Selected layout includes text zones — automatically enabling Text + Image composition.")
        parts.append(GRAPHIC_TEXT_SUFFIX.strip())

    prompt = " ".join(p for p in parts if p)
    print("\nEnglish prompt:")
    print(prompt)
    if not is_text_mode and not layout_needs_text and not is_logo:
        print('\nCurrent mode: Pure Image. Reply "Switch to text + image mode" to integrate native typography.')


if __name__ == "__main__":
    main()
