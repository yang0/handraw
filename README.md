<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/brand/brand-lockup-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/brand/brand-lockup-light.svg">
    <img src="assets/brand/brand-lockup-light.svg" width="320" alt="Handraw Logo">
  </picture>
</p>

<p align="center">
  <strong>Visual Style, Layout &amp; Palette Engine for AI Image Generation Skills</strong>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-B74227.svg" alt="MIT License"></a>
  <a href="STYLES.md"><img src="https://img.shields.io/badge/Styles-329%20Curated-2F5D50.svg" alt="329 Styles"></a>
  <a href="LAYOUTS.md"><img src="https://img.shields.io/badge/Layouts-187%20Compositions-403A34.svg" alt="187 Layouts"></a>
  <a href="COLORS.md"><img src="https://img.shields.io/badge/Palettes-36%20Monochrome-002FA7.svg" alt="36 Colors"></a>
  <a href="https://x.com/yang02010"><img src="https://img.shields.io/badge/X-@yang02010-1DA1F2.svg" alt="X @yang02010"></a>
</p>

---

**Handraw** (`yang0/handraw`) is a standalone, open-source Skill suite built for modern AI coding and creative assistants (**Claude Code**, **OpenAI Codex**, **Cursor**, **Windsurf**, and **Antigravity**). It replaces generic one-liner prompts with **329 copyright-safe artistic styles**, **187 structural layout blueprints**, **36 curated monochrome palettes**, **16 cinematic mood tones**, and **7 specialized Skills**.

Handraw returns a copyable English prompt by default, including when you paste a style command from the gallery. Ask explicitly for a finished image to generate one in a client that supports image generation.

## What Is Inside

| Module | Count / Scope | Visual Catalog |
| :--- | :--- | :--- |
| **Artistic & Photographic Styles** (`FA`–`FI`) | **329** copyright-safe curated visual languages | [STYLES.md](STYLES.md) · [STYLES_CATALOG.md](STYLES_CATALOG.md) |
| **Structural Layout Blueprints** (`SC`, `IG`, `SB`, `IP`, `EC`, `LG`) | **187** deterministic & adaptive compositions | [LAYOUTS.md](LAYOUTS.md) |
| **Classic Monochrome Color Palettes** (`C-01`–`C-36`) | **36** atmospheric theme colors across 6 sheets | [COLORS.md](COLORS.md) |
| **Interactive Offline Browser Galleries** | Styles, Layouts, Colors, Custom Assets & Prompt Builder | `skills/handraw/gallery/index.html` |
| **Playbooks & Prompt Engineering Recipes** | Poster mindset, smart style matching & modular assembly | [TUTORIALS.md](TUTORIALS.md) |

---

## Visual Showcases

### Featured Styles (`FA`–`FI`)

Every style avoids trademarked franchises and living-artist imitation triggers, relying instead on well-defined artistic movements, tactile mediums, brushwork, lighting geometry, and optional local style reference sheets.

<p align="center">
  <img src="images/featured-styles-preview.webp" width="760" alt="Featured Handraw Styles Showcase Grid">
</p>

### Prompt Composition Modes

Switch effortlessly between clean, wordless illustrations (`Image-Only` default) and integrated editorial typography (`Text + Image Mode` or `Poster Mode`).

<table>
  <tr>
    <td align="center" width="50%">
      <strong>Text + Image Mode Demo</strong><br><br>
      <img src="images/graphic-text-mode-demo.webp" width="360" alt="Text + Image Mode Editorial Demo">
    </td>
    <td align="center" width="50%">
      <strong>Editorial Poster Demo</strong><br><br>
      <img src="images/poster-demo-autumn-jazz.webp" width="360" alt="Autumn Jazz Editorial Poster Demo">
    </td>
  </tr>
</table>

---

## Layout System (`187` Compositions)

| Category | Series Prefix | Count | Highlights |
| :--- | :--- | :---: | :--- |
| **Social Cards** | `SC-001`–`SC-024` | 23 | Split cards, pull quotes, carousels & adaptive photo-to-art framing |
| **Infographics** | `IG-001`–`IG-038` | 38 | Pyramids, timelines, matrices, funnels & architecture diagrams |
| **Comic Storyboards** | `SB-001`–`SB-071` | 71 | Classic 4-panel grids, L-cuts, widescreen cinema pans & webtoons |
| **Characters & Mascots** | `IP-001`–`IP-013` | 13 | 3-view turnarounds, expression packs, wardrobe studies & merch mockups |
| **E-commerce Visuals** | `EC-001`–`EC-024` | 24 | DTC product heroes, spec callouts, exploded views & bundle sets |
| **Logo Marks** | `LG-001`–`LG-018` | 18 | Wordmarks, crests, negative space, monoline & indie Zine seals |

<p align="center">
  <img src="images/layouts/preview-social-cards.webp" width="760" alt="Social Cards Preview"><br><br>
  <img src="images/layouts/preview-infographics.webp" width="760" alt="Infographics Preview"><br><br>
  <img src="images/layouts/preview-comic-storyboards.webp" width="760" alt="Comic Storyboards Preview">
</p>

Explore every card and copy its prompt blueprint in [LAYOUTS.md](LAYOUTS.md).

---

## Classic Monochrome Palettes (`36` Colors)

<p align="center">
  <img src="images/colors/sheet_01.webp" width="760" alt="Classic Monochrome Colors Sheet 01">
</p>

Browse all 6 sheets (`C-01` Klein Blue through `C-36` Taupe) in [COLORS.md](COLORS.md).

---

## Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/yang0/handraw.git
cd handraw
pip install -r requirements.txt
```

### 2. Install into Your AI Assistant

Point your agent's skill directory at the `skills/` folder inside `handraw` (or copy the individual skill folders you need):

- **Claude Code / Cursor / Windsurf / Antigravity**: symlink or copy `skills/*` into `~/.claude/skills/` or `~/.agents/skills/` (workspace or global).
- **OpenAI Codex**: add this repository as a local skill directory or reference the root `SKILL.md`.

### 3. Open the Offline Interactive Galleries

Open `skills/handraw/gallery/index.html` in any browser to browse all 329 styles, 187 layouts, 36 colors, your local custom asset library, and the interactive Prompt Builder completely offline.

To run the deterministic CLI compiler directly:

```bash
python skills/handraw/scripts/prompt_style.py --style FA-001 --color C-01 --theme "A golden retriever running an espresso stand"
python skills/handraw/scripts/prompt_style.py --layout IG-003 --theme "How Attention Mechanisms Work"
python skills/handraw/scripts/prompt_style.py --theme "Rainy jazz bookshop at twilight" --auto
```

---

## Included Skills (`7` Core Modules)

1. **`handraw`** (`skills/handraw`): Main orchestrator for 329 styles, 187 layouts, 36 colors, 16 mood tones, model-aware reference resolution, and offline HTML gallery generation.
2. **`article-cover-designer`** (`skills/article-cover-designer`): Converts essays, newsletters, or video transcripts into `16:9` / `1.91:1` / `5:2` editorial article covers (plus optional `2.35:1` ultra-wide) or `16:9` / `9:16` video thumbnails with safe-zone framing.
3. **`article-illustration-planner`** (`skills/article-illustration-planner`): Audits long-form articles, reduces cognitive load with visual diagrams, enforces quantitative formula fidelity, and deterministically inserts illustrations via `insert_illustrations.py`.
4. **`poster-prompt-generator`** (`skills/poster-prompt-generator`): Structured editorial poster architect combining typography hierarchy with dynamic full-library style/palette pairing.
5. **`style-fusion-prompter`** (`skills/style-fusion-prompter`): Cross-medium co-existence engine contrasting independent character art direction with an independent environmental medium under shared physical lighting.
6. **`ip-designer`** (`skills/ip-designer`): 5-tier, 18-card Character Bible production manual for cohesive original brand mascots.
7. **`custom-asset-manager`** (`skills/custom-asset-manager`): Manages user-owned persistent character (`CH-*`), prop (`PR-*`), and scene (`SCN-*`) sheets stored outside Git tracking.

---

## Repository Hygiene & Validation

Rebuild all HTML galleries, Markdown visual catalogs, and run CLI + leak guards anytime:

```bash
python skills/handraw/scripts/validate_library.py
```

---

## Community & License

- GitHub: [https://github.com/yang0/handraw](https://github.com/yang0/handraw)
- Updates & Releases on X: [@yang02010](https://x.com/yang02010)
- Released under the [MIT License](LICENSE).
