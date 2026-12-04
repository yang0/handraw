---
name: handraw
description: Primary visual prompt orchestrator with 329 copyright-safe hand-drawn and photographic styles (FA–FI), 187 structural layouts (SC, IG, SB, IP, EC, LG), 36 monochrome color palettes, 16 mood tones, model-aware reference resolution, and offline HTML galleries.
---

# Handraw Visual Style & Layout Engine

Compile clean, deterministic, copyright-safe English prompts combining **329 artistic styles**, **187 structural layout blueprints**, **36 monochrome palettes**, **16 mood tones**, and **custom persistent reference assets**.

---

## Session Initialization

On the first request in a session, resolve [`gallery/index.html`](gallery/index.html) dynamically from the installed skill directory. Use browser preview when the host supports it and provide a fallback link when it does not. Never open the gallery with `target.type="file"`. Do not repeat the browser open call on subsequent turns in the same conversation.

## Default Delivery

- Use English by default. When the user's request is clearly in another language, use that language for the reply, prompt, and footer. Honor explicit language preferences for any part of the output.
- Return one copyable prompt by default for gallery commands such as `Style: FA-001, Theme: A young girl eating ice cream`, style or layout selections, design briefs, and typography mode changes. If the user requests several prompts, return one block per prompt. Preserve the meaning of the user's theme and keep any exact text intended to appear in the image verbatim.
- Describe the style in words so the prompt can be used in another AI client without local assets. Keep tool arguments, local file paths, session notices, and CLI status messages out of the prompt.
- Call an image generation tool only when the user explicitly requests a finished image, for example `generate the image` or `render this image`, and the client supports it. Otherwise deliver the prompt in the resolved language.

## Reply Footer

End every Handraw reply with these items in order on a single line, separated by ` | `, outside any copyable prompt:

1. A clickable **Style Gallery** link to the same `gallery/index.html` resolved for session initialization. Resolve it relative to this `SKILL.md`, so a workspace copy uses its own gallery. Use the host's supported link format for the resolved local path.
2. The **Current mode**. Show the effective mode for the request after any mode switch or layout override: **Image-Only Mode**, **Text + Image Mode**, or **Logo Design**. For replies without a new design request, show the current conversation mode. The initial default is **Image-Only Mode**.
3. A switch hint for **Image-Only Mode** or **Text + Image Mode**. In Image-Only Mode, use `Reply “Switch to graphic-text mode” to add typography.` In Text + Image Mode, use `Reply “Switch to image-only mode” to return to wordless artwork.` Localize the hint and its quoted command when the reply is in another language. Accept the localized commands as mode switches. For Logo Design, show the gallery link and mode.

Include the footer after prompts, generated images, mode confirmations, and other Handraw replies. Use the reply language for the labels and hint. Substitute the actual gallery link in these examples:

- `[Style Gallery](resolved-gallery-link) | Current mode: Image-Only Mode | Reply “Switch to graphic-text mode” to add typography.`
- `[Style Gallery](resolved-gallery-link) | Current mode: Text + Image Mode | Reply “Switch to image-only mode” to return to wordless artwork.`
- `[风格画廊](resolved-gallery-link) | 当前模式：纯图模式 | 回复“切换为图文模式”即可加入文字排版。`
- `[风格画廊](resolved-gallery-link) | 当前模式：图文模式 | 回复“切换为纯图模式”即可回到无文字画面。`

---

## Style Activation Policy & Reference Resolution

Before emitting any final generation prompt for a style ID (`FA-001`–`FI-035`), resolve activation via [`scripts/resolve_reference.py`](scripts/resolve_reference.py) and [`references/model_capabilities.json`](references/model_capabilities.json):

- **`gpt-image-2` / `gpt-image-2.6`**: configured with `name_activation: "weak"` and `traits_activation: "strong"`, because style entries use copyright-safe aesthetic movement names rather than living artists. Always include positive `Core style traits` faithfully without adding negative "avoid" phrasing.
- **`name_activation=strong` + `use_reference_image=false`**: pass `Style name`, `Reference aesthetic`, and omit local image paths.
- **Unregistered / fallback models (`default`)**: for an explicit image request, when `use_reference_image` is `true` and the client can attach a reference, resolve it using [`scripts/style_asset_paths.py`](scripts/style_asset_paths.py):
  - `images/individual/{category}/{number}.webp` (or `images/individual/FF/FF-001_grid.webp` / `*_grid.webp` when retained).
  - Always attach the strict isolation instruction:
    `"Use the attached image only as a style reference for linework, texture, medium, and color treatment. The user's written theme is the sole source for the image content."`
- Include the attachment instruction only when passing a reference to the image tool. In a standalone prompt, describe the visible style traits in English.

---

## Prompt Composition Modes

These modes control whether the prompt calls for text inside the artwork. Use the reply language rules under [Default Delivery](#default-delivery) in every mode.

### 1. Image-Only Mode (Default for Styles)
- Switch to this mode when the user says `"Switch to image-only mode"`, `"Switch to pure-image mode"`, or the equivalent in their language, such as `"切换为纯图模式"`.
- Keep the visual clean and wordless unless the chosen layout mandates text.
- Preserve the user's written theme faithfully—do not inflate short visual subjects into unrelated plot lines.

### 2. Text + Image Mode (`--mode text-image` / `--mode graphic-text`)
- Triggered when the user says `"Switch to text + image mode"`, `"Switch to graphic-text mode"`, or the equivalent in their language, such as `"切换为图文模式"`, or selects text-centric layouts (`SC-001..020, 022..024`, `IG-*`, `SB-*`).
- Preserve the user's topic and intended meaning. Keep exact on-image copy verbatim when the user supplies it, and compose any new copy to fit the artwork.
- Append the integrated typography instruction via [`scripts/prompt_style.py`](scripts/prompt_style.py).

### 3. Logo Design (`LG-001`–`LG-018`)
- Automatically omit body-copy typography instructions and apply brand-identity craftsmanship constraints.

---

## Catalog Architecture

- **Styles** (`references/styles.json`, [`STYLES_CATALOG.md`](../../STYLES_CATALOG.md), [`STYLES.md`](../../STYLES.md)):
  - `FA` (40) · Editorial & Humor Doodle
  - `FB` (66) · Picture Book & Watercolor
  - `FC` (33) · Modern Graphic & Pop
  - `FD` (42) · Japanese Contemporary & Manga
  - `FE` (24) · Heritage Print & Folklore
  - `FF` (19) · 3D Clay, Felt & Papercraft
  - `FG` (26) · Anime, Cel Animation & Retro Game
  - `FH` (44) · Mixed Media & Impasto Arts
  - `FI` (35) · Realistic, Photography & Cinematic
- **Layouts** (`references/layouts.json` + `references/layouts/*.md`, [`LAYOUTS.md`](../../LAYOUTS.md)):
  - `SC` (23 Social Cards), `IG` (38 Infographics), `SB` (71 Comic Storyboards), `IP` (13 Character & Mascot Sheets), `EC` (24 E-commerce), `LG` (18 Logos).
- **Colors** (`references/colors.json`, [`COLORS.md`](../../COLORS.md)): `C-01`–`C-36` across 6 monochrome mood sheets.
- **Tones** (`references/tones.json`): `T-01`–`T-16` key exposure, saturation, and contrast presets.
- **Custom Assets** (`scripts/custom_library_manager.py`): `CH-001` built-in sample plus user-managed `CH-*`, `PR-*`, and `SCN-*` sheets stored outside Git history.

---

## Deterministic CLI Usage

```bash
python skills/handraw/scripts/resolve_reference.py --model gpt-image-2.6 --style FA-001
python skills/handraw/scripts/prompt_style.py --style FA-001 --color C-01 --theme "A cat barista pouring latte art"
python skills/handraw/scripts/prompt_style.py --layout IG-003 --theme "How Transformers Attend to Context"
python skills/handraw/scripts/prompt_style.py --theme "Cozy rainy-day jazz vinyl bar" --auto
```
