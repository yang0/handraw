# Handraw Usage Playbook & Prompt Tutorials

A practical guide to getting publication-grade artwork, posters, editorial covers, illustrated essays, and cohesive IP characters out of Handraw's **329 styles**, **187 layouts**, **36 colors**, and **16 mood tones**.

---

## Tip 1: The Universal Poster Mindset

When preset infographic templates feel too rigid for dense storytelling or event announcements, treat any rich visual layout as a **poster**. You do not need to micromanage pixel coordinates—describe your **subject, audience, atmospheric tone, and key copy**, and let the `poster-prompt-generator` skill orchestrate composition and negative space.

**Example Prompt:**
> `Generate a poster prompt for an Ultralight Mountain Camping Gear Checklist organizing sleep system, cookware, and lighting under 8 kg total weight, using a vintage outdoor silkscreen illustration aesthetic.`

---

## Tip 2: Smart Style Gacha (`--auto`)

Not sure which of the 329 styles matches your topic? Let Handraw recommend a cohesive **Style + Color + Layout** triad tailored to your theme and explain the artistic rationale.

**CLI Usage:**
```bash
python skills/handraw/scripts/prompt_style.py --theme "A rainy late-night vinyl record shop in London" --auto
```

**Conversational Prompt:**
> `Recommend a fitting style and color palette for a slow-living weekend bakery newsletter, then compile the final image prompt.`

---

## Tip 3: The Precise Assembly Method

Combine modular building blocks deterministically when building consistent series or brand campaigns:

- **Style ID** (`FA-001`–`FI-035`) — controls medium, brushwork, line weight, and rendering grammar
- **Layout ID** (`SC-*`, `IG-*`, `SB-*`, `IP-*`, `EC-*`, `LG-*`) — locks spatial hierarchy and panel structure
- **Theme Color** (`C-01`–`C-36`) — establishes dominant color temperature and mood
- **Mood Tone** (`T-01`–`T-16`) — dials key exposure, contrast, and saturation
- **Custom Asset** (`CH-001`, `PR-*`, `SCN-*`) — pins an exact character, prop, or environment across scenes

**CLI Usage:**
```bash
python skills/handraw/scripts/prompt_style.py \
  --style FD-001 \
  --layout SC-001 \
  --color C-01 \
  --theme "Morning pour-over coffee on a sunlit cedar balcony"
```

Or assemble visually inside `skills/handraw/gallery/tutorials.html` using the **Prompt Workbench**.

---

## Tip 4: Graphic-Text Mode vs. Pure-Image Mode

By default, standalone style prompts run in **Pure-Image Mode** so artwork stays clean and caption-free.

- Reply **`Switch to graphic-text mode`** (or pass `--mode graphic-text`) whenever you want hand-lettered headlines or editorial typography integrated natively into the scene.
- Selecting `SC-*` (except `SC-021`), `IG-*`, or `SB-*` layouts automatically enables graphic-text typography rules.
- Selecting `LG-*` automatically applies emblem/brand-mark craftsmanship constraints instead of body copy rules.

---

## Tip 5: Building Consistent Characters & IP Series

1. Generate a 3-view turnaround sheet using layout `IP-001` or `IP-002`.
2. Archive the generated sheet to your local library (`custom-asset-manager`): say `Save this image to my character library`.
3. Reuse the assigned ID (`CH-002`, etc.) across comic storyboards, social cards, and editorial illustrations while keeping your private custom files outside Git history.

---

## Tip 6: Planning Long-Form Article Illustrations

Feed a full Markdown essay into **`article-illustration-planner`** to balance spacing (`400–1,200` words per visual anchor), match abstract explanations to clear `IG-*` diagram metaphors without losing formulas or numbers, and automatically embed figures with `skills/article-illustration-planner/scripts/insert_illustrations.py`.
