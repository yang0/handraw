#!/usr/bin/env python3
"""Canonical asset paths for categorized single style cards and multi-panel grids."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
INDIVIDUAL_DIR = ROOT / "images" / "individual"

CANONICAL_ID_RE = re.compile(r"^([A-Za-z]{2})-(\d{3})$")


def normalize_id(identifier: str) -> str:
    """Normalize a canonical style ID (e.g., FA-001 -> FA-001, fa-1 -> FA-001)."""
    text = str(identifier).strip().upper()
    m = CANONICAL_ID_RE.match(text)
    if m:
        return f"{m.group(1)}-{int(m.group(2)):03}"
    return text


def bucket_name(style_id: str) -> str:
    """Return the category folder name (FA..FI) for a style ID."""
    norm = normalize_id(style_id)
    if "-" in norm:
        return norm.split("-")[0]
    return "MISC"


def single_path(style_id: str) -> Path:
    norm = normalize_id(style_id)
    return INDIVIDUAL_DIR / bucket_name(norm) / f"{norm}.webp"


def grid_path(style_id: str) -> Path:
    norm = normalize_id(style_id)
    return INDIVIDUAL_DIR / bucket_name(norm) / f"{norm}_grid.webp"


def pick_reference_path(style_id: str) -> Path:
    """Prefer multi-panel grids only where retained, falling back to single image."""
    grid = grid_path(style_id)
    return grid if grid.exists() else single_path(style_id)
