---
name: poster-prompt-generator
description: Structured 8-field AI poster architect deep-linked with all 329 Handraw visual styles and 36 classic monochrome palettes. Performs live aesthetic matching between theme metaphor, typography density, editorial style, and medium traits to output clean, native-layout poster prompts.
---

# Poster Prompt Generator

Craft editorial poster prompts tailored for modern multimodal image generators (`GPT Image 2.6`, `GPT Image 2`, etc.) without verbose camera clutter.

---

## Core Design Philosophy

- **Dynamic Aesthetic Pairing (Never Static Lookup)**: Evaluate each poster's topic, emotional subtext, and visual metaphor fresh against the full **329 styles (`FA-001`–`FI-035`)** and **36 monochrome palettes (`C-01`–`C-36`)**. Explain specifically why the selected brushwork/medium and hue elevate that subject.
- **8 Structured Design Fields**:
  1. **Theme**: Core headline / poster concept
  2. **Use Case**: Venue, campaign channel, or print context
  3. **Target Audience**: Intended viewer persona
  4. **Content Density**: `Minimal` / `Low` / `Medium` / `High`
  5. **Emotional Tone**: Primary atmospheric keywords
  6. **Theme Color(s)**: Single, duotone, or triadic selections from `C-01`–`C-36`
  7. **Editorial Direction**: Layout and typographic discipline (e.g., `Swiss Modernist Bold Typography Poster`)
  8. **Artistic Style**: Resolved via `skills/handraw/scripts/resolve_reference.py` (`Style name`, `Reference aesthetic`, positive `Core style traits`, plus reference path if required by model)
- **Native Typography Mandate**: Because posters depend on interplay between illustration and headline hierarchy, always enable integrated typography (`--mode text-image` or `--mode graphic-text`).

---

## Quick CLI Invocation

```bash
python skills/handraw/scripts/prompt_style.py \
  --style FE-005 \
  --color C-26 \
  --mode text-image \
  --theme "Autumn Botanical Harvest Market · Oct 18 · Covent Garden"
```
