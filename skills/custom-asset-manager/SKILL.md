---
name: custom-asset-manager
description: Lifecycle manager for user-owned custom character (CH-*), prop (PR-*), and scene (SCN-*) reference libraries stored outside Git tracking. Supports initializing/attaching library folders, archiving generated WebPs, replacing benchmark sheets, renaming metadata, deleting assets, and rebuilding browser galleries.
---

# Custom Asset Manager

Manage your personal persistent visual assets (**Characters `CH-*`**, **Props `PR-*`**, **Scenes `SCN-*`**) cleanly separated from the core Git repository so pulling upstream Handraw updates never overwrites your private work.

---

## Core Engine

All operations invoke [`skills/handraw/scripts/custom_library_manager.py`](../handraw/scripts/custom_library_manager.py).

1. **Initialize or Attach Library (`init_or_attach_library`)**:
   - Creates `characters/`, `props/`, `scenes/`, and `library.json` inside `/path/to/my_handraw_assets`.
   - Saves active library location in `~/.handraw/config.json` and local fallback config.
   - Mirrors images cleanly into gitignored `images/custom/` and refreshes `assets.html` + `tutorials.html`.
2. **Archive New Asset (`save_asset`)**:
   - Assigns next sequential ID (`CH-002`, `PR-001`, `SCN-001`), converts to `.webp` via Pillow, updates `library.json`, and refreshes galleries.
3. **Replace Benchmark Sheet (`replace_asset_image`)**:
   - Swaps the image file while preserving ID and metadata.
4. **Update Metadata (`update_asset_metadata` / CLI `rename`)**:
   - Run directly:
     ```bash
     python skills/handraw/scripts/custom_library_manager.py rename CH-002 "Pip the Pocket Fox"
     ```
5. **Delete Asset (`delete_asset`)**:
   - Safely removes user custom assets (official preset `CH-001` is read-only) and rebuilds galleries.
