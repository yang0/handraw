---
name: article-cover-designer
description: Minimal, high-converting cover prompt designer for long-form articles, newsletters, and videos. Distills any draft or subtitle file into a 200-word core thesis, identifies the target audience, enforces 2.35:1 ultra-wide (or 5:2 social article / 16:9 & 9:16 video) safe-zone framing, and pairs any of the 329 Handraw visual styles and 36 monochrome palettes into a clean cover prompt.
---

# Article Cover Designer

Turn long-form essays, technical blog posts, newsletters, or video transcripts (`.srt`, `.vtt`, `.txt`) into high-craft editorial covers and high-CTR thumbnails.

---

## Core Design Principles

Avoid bloated camera jargon—supply image models (`GPT Image 2.6`, `GPT Image 2`, `Midjourney`, etc.) with crisp editorial direction:

1. **Core Thesis (`~200 words`)**: Distill the central argument, tension, or takeaway from the text or transcript.
2. **Target Reader**: State who immediately benefits from clicking and reading/watching.
3. **Aspect Ratio & Safe-Zone Framing**:
   - **Article Cover (Default)**: Lock to **`2.35:1` ultra-wide** (compatible with Substack/Ghost editorial headers and `5:2` X Articles banners).
     - Keep key visual metaphors and display headlines inside the horizontal safe zone, leaving **at least 12% clean breathing room top and bottom** so social feeds never clip typography.
   - **Portrait Social Carousel Cover**: Switch to **`3:4`** only when requested for mobile swipe feeds.
   - **Video Thumbnail Mode**: Automatically triggered when the user requests a video thumbnail or passes `.srt` / `.vtt` transcript files -> defaults to **`16:9` horizontal** (YouTube/vimeo) or **`9:16` vertical** (Shorts/Reels).
4. **Style & Palette Injection**: Dynamically select from **329 copyright-safe styles** (`FA-001`–`FI-035`) and **36 monochrome palettes** (`C-01`–`C-36`) matching the subject's mood.
5. **Anchor Directives**:
   - **Article Cover**: `"Design the visual metaphor first before rendering; make the main headline bold and unmistakable with minimal or zero secondary body text."`
   - **Video Thumbnail**: `"High-contrast clickable video thumbnail design; design the visual metaphor first before rendering; bold unmistakable headline, zero cluttered small text."`

---

## Execution Workflow

1. Detect input type:
   - Article prose, Markdown text, or file path (`/path/to/article.md`) -> **Article Cover Mode (`2.35:1`)**
   - Subtitle/transcript file (`/path/to/subtitles.srt`) or explicit video request -> **Video Thumbnail Mode (`16:9` or `9:16`)**
2. Extract the 200-word core summary and 1-sentence target audience profile.
3. Choose an intentional Style ID + Color ID pairing (never use static lookup tables) and resolve positive traits via `skills/handraw/scripts/resolve_reference.py`.
4. Output:
   - Recommended pairing & rationale (Aspect Ratio, Style, Color)
   - Ready-to-run copyable English cover prompt with safe-zone and metaphor instructions intact.
