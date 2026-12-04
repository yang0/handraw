#!/usr/bin/env python3
"""Validate pure-English assets, rebuilt HTML/Markdown galleries, CLI prompt contract, and hygiene guards."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SKILL = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL / "scripts"
REFS = SKILL / "references"

sys.path.insert(0, str(SCRIPTS))
from layout_library import load_layouts  # noqa: E402
from resolve_reference import resolve  # noqa: E402
from style_asset_paths import grid_path, single_path  # noqa: E402


def fail(message: str) -> None:
    raise SystemExit(f"FAIL: {message}")


def _forbidden_terms() -> list[str]:
    # Constructed dynamically so this guard script does not match itself.
    return [
        "handraw" + "-style",
        "we" + "chat",
        "xiaohong" + "shu",
        "fei" + "shu",
        "bili" + "bili",
        "wei" + "bo",
        "gi" + "tee",
        "hello" + "github",
        "work" + "buddy",
        "ghi" + "bli",
        "miya" + "zaki",
        "shin" + "kai",
        "dis" + "ney",
        "pix" + "ar",
        "mar" + "vel",
        "nin" + "tendo",
        "poke" + "mon",
        "san" + "rio",
        "pea" + "nuts",
        "simp" + "sons",
        "tif" + "fany",
        "her" + "mes",
        "herm\u00e8" + "s",
    ]


def main() -> None:
    py = [sys.executable, "-X", "utf8"]

    for script_path in [
        SCRIPTS / "build_library.py",
        SCRIPTS / "build_layout_gallery.py",
        SCRIPTS / "build_color_gallery.py",
        SCRIPTS / "build_assets_gallery.py",
        SCRIPTS / "build_tutorial_gallery.py",
        ROOT / "scripts" / "build_markdown_galleries.py",
    ]:
        subprocess.run(py + [str(script_path)], check=True)

    styles = json.loads((REFS / "styles.json").read_text(encoding="utf-8"))
    if len(styles) != 329:
        fail(f"Expected 329 styles, got {len(styles)}")

    categories = ["FA", "FB", "FC", "FD", "FE", "FF", "FG", "FH", "FI"]
    cat_counts: dict[str, int] = {}
    for item in styles:
        num = item["number"]
        m = re.match(r"^([A-Za-z]{2})-(\d{3})$", num)
        if not m:
            fail(f"Invalid style ID format: {num}")
        cat, idx = m.group(1), int(m.group(2))
        if cat not in categories:
            fail(f"Unknown style category: {num}")
        expected_idx = cat_counts.get(cat, 0) + 1
        if idx != expected_idx:
            fail(f"Non-continuous style ID in {cat}: expected {cat}-{expected_idx:03}, got {num}")
        cat_counts[cat] = idx
        img_file = single_path(num)
        if not img_file.is_file():
            fail(f"Missing style image: {img_file}")
        if not item.get("traits"):
            fail(f"Empty traits on style {num}")

    model_caps = json.loads((REFS / "model_capabilities.json").read_text(encoding="utf-8"))
    if model_caps.get("default", {}).get("use_reference_image") is not True:
        fail("Default model capability must enable reference image fallback")

    unknown_res = resolve("unregistered-model", "FA-001")
    if unknown_res["use_reference_image"] is not True or unknown_res["reference_path"] != str(single_path("FA-001")):
        fail("Unregistered model fallback did not resolve expected FA-001 image path")

    ff001_res = resolve("unregistered-model", "FF-001")
    if not grid_path("FF-001").is_file() or ff001_res["reference_path"] != str(grid_path("FF-001")):
        fail("FF-001 unregistered fallback must resolve FF-001_grid.webp")

    gpt_res = resolve("gpt-image-2.6", "FE-001")
    if gpt_res["use_reference_image"] is not False or not gpt_res["prompt_traits"]:
        fail("gpt-image-2.6 must use traits activation without reference image")

    layouts = load_layouts()
    if len(layouts) != 187:
        fail(f"Expected 187 layouts, got {len(layouts)}")
    for l in layouts:
        img_path = ROOT / str(l["image"]).replace("../../../", "")
        if not img_path.is_file():
            fail(f"Missing layout image for {l['id']}: {img_path}")
        if not l.get("prompt"):
            fail(f"Missing prompt for layout {l['id']}")

    colors = json.loads((REFS / "colors.json").read_text(encoding="utf-8"))
    if len(colors) != 36:
        fail(f"Expected 36 colors, got {len(colors)}")
    for c in colors:
        c_img = ROOT / str(c["image"]).replace("../../../", "")
        s_img = ROOT / str(c["sheet_image"]).replace("../../../", "")
        if not c_img.is_file():
            fail(f"Missing color image for {c['id']}: {c_img}")
        if not s_img.is_file():
            fail(f"Missing color sheet image for {c['id']}: {s_img}")

    tones = json.loads((REFS / "tones.json").read_text(encoding="utf-8"))
    if len(tones) != 16:
        fail(f"Expected 16 tones, got {len(tones)}")
    for t in tones:
        t_img = ROOT / str(t["image"]).replace("../../../", "")
        if not t_img.is_file():
            fail(f"Missing tone image for {t['id']}: {t_img}")

    chars = json.loads((REFS / "characters.json").read_text(encoding="utf-8"))
    if not any(c["id"] == "CH-001" for c in chars):
        fail("Preset CH-001 missing from characters.json")
    for ch in chars:
        ch_img = ROOT / str(ch["image"]).replace("../../../", "")
        if not ch_img.is_file():
            fail(f"Missing character asset image: {ch_img}")

    for extra_img in [
        "images/featured-styles-preview.webp",
        "images/graphic-text-mode-demo.webp",
        "images/poster-demo-autumn-jazz.webp",
        "images/layouts/preview-social-cards.webp",
        "images/layouts/preview-infographics.webp",
        "images/layouts/preview-comic-storyboards.webp",
    ]:
        if not (ROOT / extra_img).is_file():
            fail(f"Missing showcase image: {extra_img}")

    # CLI smoke tests
    cli_style = subprocess.run(
        py + [str(SCRIPTS / "prompt_style.py"), "--style", "FA-018", "--color", "C-01", "--theme", "Midnight Espresso"],
        capture_output=True, text=True, encoding="utf-8", check=True,
    ).stdout
    for tok in ("Style name:", "Klein Blue", "Midnight Espresso", "Current mode: Pure Image"):
        if tok not in cli_style:
            fail(f"prompt_style.py --style output missing {tok!r}")

    cli_layout = subprocess.run(
        py + [str(SCRIPTS / "prompt_style.py"), "--layout", "IG-007", "--theme", "Prompt Engineering"],
        capture_output=True, text=True, encoding="utf-8", check=True,
    ).stdout
    if "[Text is required in this image." not in cli_layout:
        fail("prompt_style.py --layout IG-007 missing graphic-text contract suffix")

    cli_graphic = subprocess.run(
        py + [str(SCRIPTS / "prompt_style.py"), "--style", "FE-001", "--theme", "Tidal Wave Study", "--mode", "graphic-text"],
        capture_output=True, text=True, encoding="utf-8", check=True,
    ).stdout
    if "[Text is required in this image." not in cli_graphic or "Current mode: Pure Image" in cli_graphic:
        fail("prompt_style.py --mode graphic-text mismatch")

    cli_auto = subprocess.run(
        py + [str(SCRIPTS / "prompt_style.py"), "--theme", "Cozy bookshop coffee ritual", "--auto"],
        capture_output=True, text=True, encoding="utf-8", check=True,
    ).stdout
    if "Selected style:" not in cli_auto or "Selected color:" not in cli_auto:
        fail("prompt_style.py --auto output incomplete")

    bad_style = subprocess.run(
        py + [str(SCRIPTS / "prompt_style.py"), "--style", "ZZ-999", "--theme", "x"],
        capture_output=True, text=True, encoding="utf-8",
    )
    if bad_style.returncode == 0:
        fail("Invalid style ID ZZ-999 did not exit non-zero")

    # YAML frontmatter checks
    import yaml
    skill_files = [
        ROOT / "SKILL.md",
        SKILL / "SKILL.md",
        ROOT / "skills" / "article-cover-designer" / "SKILL.md",
        ROOT / "skills" / "article-illustration-planner" / "SKILL.md",
        ROOT / "skills" / "poster-prompt-generator" / "SKILL.md",
        ROOT / "skills" / "style-fusion-prompter" / "SKILL.md",
        ROOT / "skills" / "ip-designer" / "SKILL.md",
        ROOT / "skills" / "custom-asset-manager" / "SKILL.md",
    ]
    for sf in skill_files:
        if not sf.exists():
            fail(f"Missing SKILL.md: {sf}")
        content = sf.read_text(encoding="utf-8")
        if not content.startswith("---"):
            fail(f"{sf} missing YAML frontmatter start")
        parts = content.split("---", 2)
        if len(parts) < 3:
            fail(f"{sf} missing YAML frontmatter end")
        fm = yaml.safe_load(parts[1])
        if not isinstance(fm, dict) or not fm.get("name") or not fm.get("description"):
            fail(f"{sf} frontmatter missing name or description")

    # Hygiene guards across all text/code/asset files
    cjk_re = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\u3000-\u303f\uff00-\uffef]")
    drive_re = re.compile(r"(?<!https:)(?<!http:)\b[A-Za-z]:[\\/]|file:///[A-Za-z]:")
    custom_leak_re = re.compile(r"\b(CH-00[2-9]|CH-0[1-9][0-9]|PR-\d{3}|SCN-\d{3})\b|images/custom/(characters|props|scenes)/")
    forbidden_re = re.compile(r"(?<![a-z0-9])(" + "|".join(re.escape(t) for t in _forbidden_terms()) + r")(?![a-z0-9])", re.I)

    for p in ROOT.rglob("*"):
        if not p.is_file():
            continue
        if ".git" in p.parts or "__pycache__" in p.parts:
            continue
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith("images/custom/"):
            continue
        if p.suffix in {".py", ".json", ".md", ".js", ".svg", ".yml", ".yaml", ".html", ".txt"}:
            text = p.read_text(encoding="utf-8", errors="ignore")
            cjk_hits = cjk_re.findall(text)
            if cjk_hits:
                fail(f"Zero-CJK Guard failed in {rel}: found {cjk_hits[:5]}")
            f_hits = [] if p.name.endswith("-thumbnails.js") else forbidden_re.findall(text)
            if f_hits:
                fail(f"Domestic/copyright term guard failed in {rel}: {sorted(set(f_hits))}")
            for line_no, line in enumerate(text.splitlines(), 1):
                if not re.search(r"path[\\/]+to", line, re.I) and drive_re.search(line):
                    fail(f"Local drive path leaked in {rel}:{line_no}: {line.strip()[:80]}")
        if p.name in {"assets.html", "tutorials.html"}:
            text = p.read_text(encoding="utf-8", errors="ignore")
            leaks = custom_leak_re.findall(text)
            if leaks:
                fail(f"Custom asset leaked into {rel}: {leaks}")
        if rel.startswith("skills/handraw/gallery/") and p.suffix == ".html" and p.name != "characters.html":
            gal_text = p.read_text(encoding="utf-8", errors="ignore")
            if re.search(r"object-fit\s*:\s*cover", gal_text, re.I) or re.search(r"aspect-ratio\s*:\s*1\s*/\s*1", gal_text, re.I):
                fail(f"Non-adaptive cropping CSS found in {rel}")
            if p.name in {"index.html", "layouts.html", "colors.html", "assets.html"}:
                if not re.search(r'<img[^>]*\bwidth="\d+"[^>]*\bheight="\d+"', gal_text):
                    fail(f"Missing intrinsic width/height attributes on gallery card images in {rel}")
        if p.name == "tutorials.html":
            tut_text = p.read_text(encoding="utf-8", errors="ignore")
            required_assembler_tokens = [
                "assembler-box",
                "picker-dialog",
                "assets-module",
                "slot-layout",
                "slot-style",
                "slot-char-style",
                "slot-scene-style",
                "slot-color",
                "slot-tone",
                "checkbox-fusion",
                "checkbox-tone",
                "checkbox-batch",
                "checkbox-mix-layouts",
                "btn-gacha",
                "btn-reset",
                "assembled-text",
                "tutorials-list",
                "formula-box",
                "copy-btn",
                'src="../../../images/custom/custom_assets.js"',
            ]
            for tok in required_assembler_tokens:
                if tok not in tut_text:
                    fail(f"tutorials.html missing Prompt Assembler UI token: {tok}")

    print(
        f"PASS: {len(styles)} styles, {len(layouts)} layouts, {len(colors)} colors, "
        f"{len(tones)} tones, 7+1 SKILL.md files, galleries, CLI contract, Zero-CJK & IP guards passed."
    )


if __name__ == "__main__":
    main()
