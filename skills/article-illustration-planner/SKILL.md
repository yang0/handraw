---
name: article-illustration-planner
description: Analyzes long-form article pacing and plans structural illustrations and diagram replacements. For technical, how-to, and educational posts, enforces cognitive-load reduction with zero loss of quantitative formulas or metrics across 187 layouts (IG-* infographics / SC-* social cards), 329 styles, and 36 palettes, paired with deterministic Markdown insertion via insert_illustrations.py.
---

# Article Illustration Planner

Analyze narrative structure, pace visual anchors evenly (`400–1,200` words apart), simplify dense technical mechanisms into crisp diagrams without losing rigor, and write back final illustrated Markdown cleanly.

---

## Genre-Adaptive Modes

### Mode A: Technical, Educational & How-To Articles
**Mission: Cognitive Load Reduction with Zero Knowledge Loss**

Enforce four hard rules whenever illustrating educational content:
1. **No Physical Desk Props or Miniature Diorama Clutter**: Never add wooden desks, coffee mugs, chalkboards, bokeh lighting, or knolling trinkets behind charts. Keep 100% of the canvas focused on crisp geometric information hierarchy on clean paper or solid light backgrounds.
2. **No Decorative Mascots or Clip-Art Characters**: Diagrams communicate through spatial geometry, comparison columns (`IG-004`), step sequences (`IG-008`), funnels (`IG-013`), pyramids (`IG-001`), and annotated callouts (`IG-002`)—not cartoon characters posing beside flipcharts.
3. **Zero Knowledge Loss on Formulas & Metrics**: Never strip mathematical formulas, thresholds, weights, or concrete metrics when pruning prose (`replace_text` / `simplified_prose`). Render exact numbers inside diagram nodes AND preserve key equations/numbers in concise prose summaries.
4. **True Visual Metaphors**: Map hierarchy transitions to ladders/pyramids (`IG-001`, `IG-010`), conversion drops to funnels (`IG-013`), trade-offs to dual columns (`IG-004`), and system architectures to center callouts (`IG-002`).

### Mode B: Essays, Stories & Brand Features
Preserve evocative narrative atmosphere, emotional pacing, and artistic metaphor using `SC-*` social cards, `SB-*` storyboards, or pure-image style plates (`FA`–`FI`).

---

## Deterministic Markdown Insertion (`scripts/insert_illustrations.py`)

Prepare a JSON manifest and run:

```bash
python skills/article-illustration-planner/scripts/insert_illustrations.py \
  --article /path/to/article.md \
  --manifest /path/to/manifest.json \
  --output /path/to/article_illustrated.md
```

Each manifest item accepts `index`, `anchor`, `position` (`before` | `after`), `image_path`, `caption`, and optional `replace_text` + `simplified_prose` (audited automatically so LaTeX math and percentages are never accidentally dropped).
