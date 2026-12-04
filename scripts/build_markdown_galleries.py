#!/usr/bin/env python3
"""Generate STYLES.md, STYLES_CATALOG.md, LAYOUTS.md, and COLORS.md for GitHub browsing."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "handraw"
STYLES_JSON = SKILL / "references" / "styles.json"
LAYOUTS_JSON = SKILL / "references" / "layouts.json"
COLORS_JSON = SKILL / "references" / "colors.json"

STYLE_CATEGORIES = [
    ("FA", "Editorial & Humor Doodle",
     "Ideal for everyday humor, editorial satire, urban commentary, and deadpan comics. Features loose lines, witty observation, and distinctive character silhouettes."),
    ("FB", "Picture Book & Watercolor",
     "Ideal for heartwarming narratives, children's picture books, cozy watercolors, and illustrated journals. Features rich hand-drawn textures and storytelling warmth."),
    ("FC", "Modern Graphic & Pop",
     "Ideal for modern graphic design, pop art, editorial fashion, and bold posters. Features clean vectors, crisp shapes, and dynamic color blocking."),
    ("FD", "Japanese Contemporary & Manga",
     "Ideal for contemporary manga aesthetics, light novel scenes, city strolls, and atmospheric light. Features clean line art, airy perspective, and expressive characters."),
    ("FE", "Heritage Print & Folklore",
     "Ideal for woodblock prints, Ukiyo-e impressions, vintage folklore illustration, tapestry, illumination, and archival craft aesthetics."),
    ("FF", "3D Clay, Felt & Papercraft",
     "Ideal for handcrafted craft visuals, stop-motion textures, tactile clay models, felt plushies, and layered papercraft dioramas."),
    ("FG", "Anime, Cel Animation & Retro Game",
     "Ideal for kinetic action anime, vintage 80s-90s cel animation, retro pixel art, and golden-age arcade energy."),
    ("FH", "Mixed Media & Impasto Arts",
     "Ideal for experimental art, tactile mixed-media collage, oil impasto, bold palette knife brushwork, and expressive texture."),
    ("FI", "Realistic, Photography & Cinematic",
     "Ideal for editorial portraits, film-grade street photography, analog grain, dramatic studio lighting, and documentary realism."),
]


def build_styles_md() -> None:
    styles = json.loads(STYLES_JSON.read_text(encoding="utf-8"))
    cols = 3
    first_style = styles[0]["number"]
    last_style = styles[-1]["number"]
    total_styles = len(styles)

    lines = [
        f"# Handraw Style Visual Catalog ({first_style}–{last_style} · {total_styles} Styles)",
        "",
        f"> Complete visual catalog and prompt traits for all **{total_styles} copyright-safe hand-drawn and visual styles** (`{first_style}`–`{last_style}`). For quick tabular lookup, see [STYLES_CATALOG.md](STYLES_CATALOG.md).",
        "",
        "## Table of Contents",
        "",
    ]
    for cat_id, title, _ in STYLE_CATEGORIES:
        cat_styles = [s for s in styles if s["number"].startswith(f"{cat_id}-")]
        if cat_styles:
            lines.append(
                f"- [{cat_id} · {title} ({cat_styles[0]['number']}–{cat_styles[-1]['number']} · {len(cat_styles)} Styles)](#group-{cat_id.lower()})"
            )
    lines.extend(["", "---", ""])

    for cat_id, title, desc in STYLE_CATEGORIES:
        cat_styles = [s for s in styles if s["number"].startswith(f"{cat_id}-")]
        if not cat_styles:
            continue
        r_start = cat_styles[0]["number"]
        r_end = cat_styles[-1]["number"]
        lines.append(f'<a id="group-{cat_id.lower()}"></a>')
        lines.append(f"## {cat_id} · {title} ({r_start}–{r_end} · {len(cat_styles)} Styles)")
        lines.append("")
        lines.append(desc)
        lines.append("")
        lines.append("| Visual Preview | Visual Preview | Visual Preview |")
        lines.append("| :---: | :---: | :---: |")

        for i in range(0, len(cat_styles), cols):
            chunk = cat_styles[i:i + cols]
            row_cells = []
            for s in chunk:
                num = s["number"]
                cat = num.split("-")[0]
                gen_name = s.get("generation_name", "")
                ref = s.get("reference", "")
                traits = s.get("traits", "").replace("|", "&#124;").replace("\n", "<br>")
                cell = f"<img src='images/individual/{cat}/{num}.webp' width='220' alt='{num} {gen_name}'><br>**{num}** · {gen_name}"
                if ref and ref.strip().lower() != gen_name.strip().lower():
                    cell += f"<br><sub>Aesthetic: {ref}</sub>"
                if traits:
                    cell += f"<br><details><summary>View Traits</summary><br>{traits}</details>"
                row_cells.append(cell)
            while len(row_cells) < cols:
                row_cells.append("")
            lines.append(f"| {' | '.join(row_cells)} |")

        lines.extend(["", "---", ""])

    (ROOT / "STYLES.md").write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
    print(f"Built STYLES.md ({total_styles} styles)")


def build_styles_catalog_md() -> None:
    styles = json.loads(STYLES_JSON.read_text(encoding="utf-8"))
    total_styles = len(styles)
    lines = [
        f"# Handraw Visual Style Catalog ({total_styles} Curated Styles)",
        "",
        "> Organized into 9 independent categories (`FA`–`FI`). Every entry uses copyright-safe visual descriptors and English art-direction traits.",
        "",
    ]
    for cat_id, title, _ in STYLE_CATEGORIES:
        cat_styles = [s for s in styles if s["number"].startswith(f"{cat_id}-")]
        if not cat_styles:
            continue
        lines.append(f"## {cat_id} · {title}")
        lines.append("")
        lines.append("| ID · Aesthetic | Style Name | Core Visual Traits |")
        lines.append("|---|---|---|")
        for s in cat_styles:
            num = s["number"]
            ref = s.get("reference", "").replace("|", "&#124;")
            gen_name = s.get("generation_name", "").replace("|", "&#124;")
            traits = s.get("traits", "").replace("|", "&#124;").replace("\n", " ")
            lines.append(f"| `{num}` · {ref} | {gen_name} | {traits} |")
        lines.append("")

    (ROOT / "STYLES_CATALOG.md").write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
    print(f"Built STYLES_CATALOG.md ({total_styles} styles)")


def build_layouts_md() -> None:
    layouts = json.loads(LAYOUTS_JSON.read_text(encoding="utf-8"))
    anchor_map = {
        "social-card": "social-cards",
        "infographic": "infographics",
        "comic-storyboard": "comic-storyboards",
        "ip-character": "ip-characters",
        "ecommerce": "ecommerce",
        "logo": "logo",
    }
    cols = 3
    counts = {cat: sum(l["category"] == cat for l in layouts) for cat in anchor_map}
    categories = [
        ("social-card", f"1. Social Cards ({counts['social-card']} Layouts)",
         "Airy visual breathing room with low cognitive load, ideal for Instagram carousels, newsletter graphics, and quote cards."),
        ("infographic", f"2. Infographics ({counts['infographic']} Layouts)",
         "Clear hierarchical logic and visual data structures for explainers, comparison matrices, timelines, and step-by-step guides."),
        ("comic-storyboard", f"3. Comic Storyboards ({counts['comic-storyboard']} Layouts)",
         "Multi-panel sequential storytelling with clear camera pacing for comic strips, webtoons, and visual essays."),
        ("ip-character", f"4. Characters & Mascots ({counts['ip-character']} Layouts)",
         "Character turnaround sheets, expression packs, wardrobe studies, and brand mascot specifications."),
        ("ecommerce", f"5. E-commerce ({counts['ecommerce']} Layouts)",
         "Product hero frames, exploded hardware callouts, lifestyle scenes, and comparison graphics."),
        ("logo", f"6. Logo Design ({counts['logo']} Layouts)",
         "18 distinctive brand identity marks covering symbol icons, wordmarks, emblems, negative space, monoline marks, and app icons."),
    ]

    lines = [
        f"# Handraw Layout Gallery ({len(layouts)} Layouts)",
        "",
        f"> Visual previews and deterministic prompts for all **{len(layouts)} layout compositions** across Social Cards, Infographics, Comic Storyboards, Characters & Mascots, E-commerce, and Logo Design. Reference any layout ID (e.g., `SC-001`, `IG-003`, `SB-001`, `IP-001`, `EC-001`, `LG-001`) to control framing and visual hierarchy.",
        "",
        "## Table of Contents",
        "",
    ]
    for cat_id, title, _ in categories:
        lines.append(f"- [{title}](#{anchor_map[cat_id]})")
    lines.extend(["", "---", ""])

    for cat_id, title, desc in categories:
        cat_layouts = [l for l in layouts if l["category"] == cat_id]
        lines.append(f'<a id="{anchor_map[cat_id]}"></a>')
        lines.append(f"## {title}")
        lines.append("")
        lines.append(desc)
        lines.append("")
        lines.append("| Preview | Preview | Preview |")
        lines.append("| :---: | :---: | :---: |")
        for i in range(0, len(cat_layouts), cols):
            chunk = cat_layouts[i:i + cols]
            row_cells = []
            for l in chunk:
                rel_img = str(l["image"]).replace("../../../", "")
                prompt_file = SKILL / "references" / l["prompt_file"]
                prompt_en = prompt_file.read_text(encoding="utf-8").strip().replace("|", "&#124;").replace("\n", "<br>") if prompt_file.exists() else ""
                name_en = l.get("name_en") or l.get("name", "")
                cell = f"<img src='{rel_img}' width='260' alt='{l['id']} {name_en}'><br>**{l['id']}** · {name_en}"
                if prompt_en:
                    cell += f"<br><details><summary>View Layout Prompt</summary><br>{prompt_en}</details>"
                row_cells.append(cell)
            while len(row_cells) < cols:
                row_cells.append("")
            lines.append(f"| {' | '.join(row_cells)} |")
        lines.extend(["", "---", ""])

    (ROOT / "LAYOUTS.md").write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
    print(f"Built LAYOUTS.md ({len(layouts)} layouts)")


def build_colors_md() -> None:
    if not COLORS_JSON.exists():
        return
    colors = json.loads(COLORS_JSON.read_text(encoding="utf-8"))
    sheets = [
        (1, "Classic Blue (6 Colors)", "Calm, rational, and timeless blue tones for editorial, tech, nocturnal, and ocean scenes."),
        (2, "Aqua & Fresh Green (6 Colors)", "Natural, restorative aqua and green tones for wellness, botanical, food, and outdoor themes."),
        (3, "Deep Green & Heritage Red (6 Colors)", "Deep woodland greens paired with classical vermilion, crimson, and heritage reds for dramatic accents and vintage posters."),
        (4, "Romantic Pink & Purple (6 Colors)", "Expressive blush, violet, and dusk gradients for lifestyle, poetry, and dreamlike artwork."),
        (5, "Warm Sun & Earth (6 Colors)", "Sunlit ochre, terracotta, and cozy coffee neutrals for warm daily life and autumn scenes."),
        (6, "Classic Neutral Tones (6 Colors)", "Restrained charcoal, ivory, taupe, and slate neutrals for architectural clarity and minimalism."),
    ]
    cols = 3
    lines = [
        f"# Handraw Classic Monochrome Color Palettes ({len(colors)} Colors)",
        "",
        f"> Visual previews and ready-to-use color prompt modifiers for all **{len(colors)} curated theme colors** (`C-01`–`C-36`).",
        "",
        "## Table of Contents",
        "",
    ]
    for s_num, title, _ in sheets:
        lines.append(f"- [{s_num}. {title}](#sheet-{s_num:02d})")
    lines.extend(["", "---", ""])

    for s_num, title, desc in sheets:
        s_colors = [c for c in colors if c["sheet"] == s_num]
        lines.append(f'<a id="sheet-{s_num:02d}"></a>')
        lines.append(f"## {s_num}. {title}")
        lines.append("")
        lines.append(desc)
        lines.append("")
        lines.append(f"![Classic Monochrome Palette {s_num:02d}](images/colors/sheet_{s_num:02d}.webp)")
        lines.append("")
        lines.append("| Visual Preview | Visual Preview | Visual Preview |")
        lines.append("| :---: | :---: | :---: |")
        for i in range(0, len(s_colors), cols):
            chunk = s_colors[i:i + cols]
            row_cells = []
            for c in chunk:
                rel_img = str(c["image"]).replace("../../../", "")
                cell = (
                    f"<img src='{rel_img}' width='220' alt='{c['id']} {c['name']}'><br>"
                    f"**{c['id']}** · {c['name']}<br><small>{c['quote']}</small><br>"
                    f"<details><summary>View Color Prompt</summary><br>`{c['prompt']}`</details>"
                )
                row_cells.append(cell)
            while len(row_cells) < cols:
                row_cells.append("")
            lines.append(f"| {' | '.join(row_cells)} |")
        lines.extend(["", "---", ""])

    (ROOT / "COLORS.md").write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
    print(f"Built COLORS.md ({len(colors)} colors)")


def main() -> None:
    build_styles_md()
    build_styles_catalog_md()
    build_layouts_md()
    build_colors_md()


if __name__ == "__main__":
    main()
