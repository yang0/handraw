---
name: style-fusion-prompter
description: Cross-medium Character Visual Language x Scene Visual Language dual-style prompt synthesizer. Pairs any two Handraw style IDs (FA-001–FI-035) or blends a style ID with photorealism while enforcing distinct material contrast, miniature/scale staging, physical lighting unity, and verbatim positive traits.
---

# Style Fusion Prompter

Craft high-tension cross-medium illustration prompts where a **character aesthetic** and an **environmental aesthetic** retain unmistakable material contrast while sharing one cohesive physical lighting world.

---

## Core Design Principles

1. **Coexisting Contrast (Never muddy averages)**: Render characters strictly with the Character Visual Language (linework, sculpture, felt, cel, ink) and the environment strictly with the Scene Visual Language (architecture, lighting, atmosphere, medium).
2. **Scale Contrast & Miniature Staging**: When contrasting handcrafted mediums (e.g., clay, papercraft, ink doodle) against real-world scale, lead early with clear spatial scale framing (`miniature tabletop scale figure inside full-scale atmospheric environment`).
3. **Unified Physics**: Both mediums must share direction of sunlight/rim light, cast shadows, ambient reflections, humidity, and physical contact gravity so characters truly inhabit the world rather than looking pasted on.
4. **Verbatim Style Integrity**: Resolve every chosen style ID via `skills/handraw/scripts/resolve_reference.py` and copy `traits` from `skills/handraw/references/styles.json` verbatim without compression or added negative clauses.
5. **Standardized Mood Anchors**: Pick 1–2 clear emotional anchors from the 16 curated presets (`Cozy`, `Whimsical`, `Relaxed`, `Humorous`, `Poetic`, `Romantic`, `Vibrant`, `Nostalgic`, `Melancholy`, `Solitary`, `Tense`, `Solemn`, `Absurd`, `Eerie`, `Mysterious`, `Intense`).
