#!/usr/bin/env python3
"""Load canonical layout metadata and per-layout English prompt files."""
from __future__ import annotations

import json
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
REFERENCES = SKILL / "references"
LAYOUTS_INDEX = REFERENCES / "layouts.json"


def _clean_prompt_markdown(raw_text: str) -> str:
    """Extract clean English layout prompt text from markdown or marker-tagged files."""
    if "<!-- en -->" in raw_text:
        return raw_text.split("<!-- en -->", 1)[1].strip()
    return raw_text.strip()


def normalize_layout_id(raw_id: str) -> str:
    text = raw_id.strip().upper()
    if "-" not in text:
        return text
    prefix, suffix = text.split("-", 1)
    if suffix.isdigit():
        return f"{prefix}-{int(suffix):03}"
    return text


def load_layouts() -> list[dict[str, object]]:
    entries = json.loads(LAYOUTS_INDEX.read_text(encoding="utf-8"))
    layouts: list[dict[str, object]] = []
    for entry in entries:
        prompt_path = REFERENCES / str(entry["prompt_file"])
        prompt_text = _clean_prompt_markdown(prompt_path.read_text(encoding="utf-8")) if prompt_path.exists() else ""
        item = dict(entry)
        item["prompt"] = prompt_text
        item["prompts"] = {"en": prompt_text}
        layouts.append(item)
    return layouts


def get_layout(layout_id: str) -> dict[str, object]:
    target = normalize_layout_id(layout_id)
    for layout in load_layouts():
        if str(layout["id"]).upper() == target:
            return layout
    raise SystemExit(f"Unknown layout ID: {layout_id}")
