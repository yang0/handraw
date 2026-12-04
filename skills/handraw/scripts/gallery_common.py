#!/usr/bin/env python3
"""Shared pure-English UI chrome, navigation, and image fallback helpers for Handraw galleries."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from PIL import Image

from brand_assets import BRAND_NAV_CSS, BRAND_NAV_HTML

ROOT = Path(__file__).resolve().parents[3]


@lru_cache(maxsize=1024)
def get_image_dims(rel_src: str) -> tuple[int, int] | None:
    """Resolve natural (width, height) pixels for a gallery-relative image path."""
    if not rel_src:
        return None
    normalized = rel_src.replace("\\", "/")
    if "images/" in normalized:
        sub = "images/" + normalized.split("images/", 1)[1]
    else:
        sub = normalized.lstrip("./")
        while sub.startswith("../"):
            sub = sub[3:]
    path = ROOT / sub
    if not path.is_file():
        return None
    try:
        with Image.open(path) as img:
            return img.size
    except Exception:
        return None


def img_dim_attrs(rel_src: str) -> str:
    """Return HTML width/height attributes for intrinsic aspect-ratio reservation."""
    dims = get_image_dims(rel_src)
    if not dims:
        return ""
    w, h = dims
    return f' width="{w}" height="{h}"'

GITHUB_SVG = (
    '<svg width="14" height="14" viewBox="0 0 16 16" fill="currentColor" '
    'style="vertical-align:-2px;margin-right:4px" aria-hidden="true">'
    '<path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 '
    '0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13'
    '-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07'
    '-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08'
    '-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 '
    '2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 '
    '2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 '
    '2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>'
)

X_SVG = (
    '<svg width="13" height="13" viewBox="0 0 24 24" fill="currentColor" '
    'style="vertical-align:-2px;margin-right:4px" aria-hidden="true">'
    '<path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 '
    '21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 '
    '4.126H5.117z"/></svg>'
)

NAV_ITEMS = (
    ("index.html", "Styles"),
    ("layouts.html", "Layouts"),
    ("colors.html", "Colors"),
    ("assets.html", "Custom Library"),
    ("tutorials.html", "Prompts"),
)

SHARED_NAV_CSS = (
    f"{BRAND_NAV_CSS} "
    ".sticky-header{position:sticky;top:0;z-index:100} "
    ".site-nav{display:flex;align-items:center;gap:10px;margin:0;padding:12px 30px;border-bottom:1px solid #ded8cf;background:#fffdf9} "
    ".site-nav a{border:1px solid #9e9185;border-radius:8px;background:#fff;color:#403a34;padding:7px 13px;text-decoration:none;font-weight:800;line-height:1.2;transition:background .15s,color .15s,border-color .15s} "
    ".site-nav a:hover{border-color:#b74227;background:#fff0eb;color:#9f351f} "
    '.site-nav a[aria-current="page"]{border-color:#b74227;background:#b74227;color:#fff;box-shadow:0 1px 3px #b7422744} '
    ".nav-right{margin-left:auto;display:flex;align-items:center;gap:8px} "
    ".nav-ext{display:inline-flex;align-items:center;font-weight:700} "
    ".site-nav a:focus-visible{outline:3px solid #d67d4d;outline-offset:3px} "
    ".sub-nav{display:flex;gap:10px;align-items:center;padding:9px 30px;background:#faf7f2;border-bottom:1px solid #ded8cf;box-shadow:0 2px 6px rgba(0,0,0,0.03)}"
)

IMAGE_FALLBACK_SCRIPT = """<script>
(function() {
  function fixImg(img) {
    if (!img || img.__fixed) return;
    var src = img.getAttribute('src') || '';
    var idx = src.indexOf('images/');
    if (idx === -1) return;
    if (location.protocol === 'file:') {
      var key = src.substring(idx + 'images/'.length);
      var thumbnail = window.handrawThumbnails && window.handrawThumbnails[key];
      if (thumbnail) {
        img.src = thumbnail;
        return;
      }
    }
    var sub = src.substring(idx);
    var step = parseInt(img.dataset.retry || '0', 10);
    var candidates = [
      '../../../../' + sub,
      '../../../' + sub,
      '../../' + sub,
      '../' + sub,
      './' + sub,
      '/' + sub,
      'https://raw.githubusercontent.com/yang0/handraw/main/' + sub
    ];
    while (step < candidates.length) {
      var nextSrc = candidates[step];
      step++;
      if (nextSrc !== src) {
        img.dataset.retry = step.toString();
        img.src = nextSrc;
        return;
      }
    }
    img.__fixed = true;
  }
  window.addEventListener('error', function(e) {
    if (e.target && e.target.tagName === 'IMG') {
      fixImg(e.target);
    }
  }, true);
  window.addEventListener('load', function(e) {
    if (e.target && e.target.tagName === 'IMG') {
      var card = e.target.closest('.style-card, .layout-card, .color-card, .asset-card, .picker-card');
      if (card && e.target.src) {
        card.dataset.image = e.target.src;
      }
    }
  }, true);
})();
</script>"""


def build_site_nav(active_href: str) -> str:
    links = []
    for href, label in NAV_ITEMS:
        current = ' aria-current="page"' if href == active_href else ""
        links.append(f'<a href="{href}"{current}>{label}</a>')
    ext_links = (
        f'<div class="nav-right">'
        f'<a class="nav-ext" href="https://github.com/yang0/handraw" target="_blank" rel="noopener noreferrer" title="GitHub Repository">{GITHUB_SVG}GitHub</a>'
        f'<a class="nav-ext" href="https://x.com/yang02010" target="_blank" rel="noopener noreferrer" title="X (Twitter) @yang02010">{X_SVG}X</a>'
        f'</div>'
    )
    return f'<nav class="site-nav" aria-label="Gallery Navigation">{BRAND_NAV_HTML}{"".join(links)}{ext_links}</nav>'
