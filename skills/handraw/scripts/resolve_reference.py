#!/usr/bin/env python3
"""Resolve prompt activation strategy and optional image-reference fallback."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from style_asset_paths import pick_reference_path

SKILL = Path(__file__).resolve().parents[1]
STYLES = SKILL / "references" / "styles.json"
CAPABILITIES = SKILL / "references" / "model_capabilities.json"

CAPABILITY_FIELDS = ("name_activation", "traits_activation", "use_reference_image")
STRONG_ACTIVATION = {"strong"}
USABLE_TRAITS_ACTIVATION = {"strong", "weak"}


def normalize_style_id(style_id: str) -> str:
    text = str(style_id).strip().upper()
    if "-" in text:
        parts = text.split("-", 1)
        if len(parts) == 2 and parts[1].isdigit():
            return f"{parts[0]}-{int(parts[1]):03}"
    return text


def load_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def find_style(number: str, styles: list[dict[str, object]] | None = None) -> dict[str, object]:
    catalog = styles if styles is not None else load_json(STYLES)
    target = normalize_style_id(number)
    for item in catalog:
        if str(item["number"]).upper() == target:
            return item
    raise SystemExit(f"Style ID {number} not found.")


def capability_for(model: str, number: str, capabilities: dict[str, object]) -> dict[str, object]:
    default_profile = dict(capabilities.get("default", {"name_activation": "unknown", "traits_activation": "unknown", "use_reference_image": True}))
    models = capabilities.get("models", {})
    if not isinstance(models, dict) or model not in models:
        return default_profile
    profile = dict(models[model])
    merged = {key: profile.get(key, default_profile.get(key)) for key in CAPABILITY_FIELDS}
    style_overrides = profile.get("styles", {})
    if isinstance(style_overrides, dict):
        norm = normalize_style_id(number)
        override = style_overrides.get(norm)
        if isinstance(override, dict):
            for key in CAPABILITY_FIELDS:
                if key in override:
                    merged[key] = override[key]
    return merged


def resolve(model: str, number: str, capabilities: dict[str, object] | None = None, styles: list[dict[str, object]] | None = None) -> dict[str, object]:
    style = find_style(number, styles)
    canonical_id = str(style["number"])
    cap_data = capabilities if capabilities is not None else load_json(CAPABILITIES)
    cap = capability_for(model, canonical_id, cap_data)

    name_act = str(cap.get("name_activation", "unknown"))
    traits_act = str(cap.get("traits_activation", "unknown"))
    traits_text = str(style.get("traits", "")).strip()

    use_name = name_act in STRONG_ACTIVATION
    use_traits = bool(traits_text) and traits_act in USABLE_TRAITS_ACTIVATION
    explicit_ref = bool(cap.get("use_reference_image", False))

    if use_name and not explicit_ref:
        source = "name+style+traits" if use_traits else "name+style"
        use_ref = False
    elif use_traits and not explicit_ref:
        source = "name+style+traits"
        use_ref = False
    else:
        source = "name+style+traits+reference-image" if traits_text else "name+style+reference-image"
        use_ref = True

    ref_path = str(pick_reference_path(canonical_id)) if use_ref else None
    return {
        "number": canonical_id,
        "model": model,
        "reference": style.get("reference", ""),
        "generation_name": style.get("generation_name", ""),
        "name_activation": name_act,
        "traits_activation": traits_act,
        "activation_source": source,
        "use_reference_image": use_ref,
        "reference_path": ref_path,
        "prompt_traits": traits_text if (use_traits or use_ref) else "",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Resolve model-aware style activation strategy.")
    parser.add_argument("--model", default="gpt-image-2.6", help="Target image generation model.")
    parser.add_argument("--style", required=True, help="Canonical style ID (e.g. FA-001).")
    args = parser.parse_args()
    print(json.dumps(resolve(args.model, args.style), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
