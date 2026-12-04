---
name: handraw
description: Curated visual prompt orchestrator providing 329 copyright-safe hand-drawn & photographic styles (FA–FI), 187 structural layouts, 36 monochrome palettes, 16 mood tones, model-aware reference resolution, and offline interactive browser galleries.
---

# Handraw

See the complete primary skill documentation at [`skills/handraw/SKILL.md`](skills/handraw/SKILL.md).

## Session Initialization

When running the user's very first request in a session:
1. Launch or link the offline gallery cleanly by dynamically resolving [`skills/handraw/gallery/index.html`](skills/handraw/gallery/index.html) on disk (`file:///...` URI when needed in local tools, or open via host browser preview when available; never pass `target.type="file"` for HTML UI pages). Do not repeat the browser call or first-session notice on subsequent turns in the same conversation.
2. State the active rendering mode clearly once on pure-image responses:
   `Current mode: Pure Image. Reply "Switch to graphic-text mode" anytime to toggle.`

## Quick CLI Commands

```bash
python skills/handraw/scripts/prompt_style.py --style FA-001 --color C-01 --theme "A cat running a neighborhood bookshop"
python skills/handraw/scripts/prompt_style.py --layout IG-003 --theme "How Diffusion Models Work"
python skills/handraw/scripts/prompt_style.py --theme "Rainy Parisian bakery at dawn" --auto
```

## Included Companion Skills

- [`skills/handraw/SKILL.md`](skills/handraw/SKILL.md) — Core 329 styles, 187 layouts, 36 colors & model-aware reference resolution
- [`skills/article-cover-designer/SKILL.md`](skills/article-cover-designer/SKILL.md) — Editorial 2.35:1 article covers & 16:9 / 9:16 video thumbnails
- [`skills/article-illustration-planner/SKILL.md`](skills/article-illustration-planner/SKILL.md) — Cognitive-load-reducing article diagram planning & Markdown insertion
- [`skills/poster-prompt-generator/SKILL.md`](skills/poster-prompt-generator/SKILL.md) — 8-field editorial poster architecture with live style/palette pairing
- [`skills/style-fusion-prompter/SKILL.md`](skills/style-fusion-prompter/SKILL.md) — Dual-style cross-medium character vs. environment fusion prompts
- [`skills/ip-designer/SKILL.md`](skills/ip-designer/SKILL.md) — 5-tier, 18-card Character Bible manual
- [`skills/custom-asset-manager/SKILL.md`](skills/custom-asset-manager/SKILL.md) — Local persistent library manager for custom `CH-*`, `PR-*`, and `SCN-*` assets
