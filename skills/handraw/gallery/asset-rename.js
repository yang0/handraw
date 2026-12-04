"use strict";
// Offline custom-library rename: only user-owned cards are editable.
// The File System Access picker writes the user-selected library.json; no remote upload.
(() => {
  const cards = [...document.querySelectorAll(".char-card")].filter(card => card.querySelector(".custom-badge"));
  if (!cards.length) return;

  const categories = { "panel-characters": "characters", "panel-props": "props", "panel-scenes": "scenes" };
  const storageKey = "handraw-custom-asset-renames-v1";
  const baseNames = new Map();
  function key(category, id) { return category + ":" + id; }
  function readOverrides() {
    try {
      const data = JSON.parse(localStorage.getItem(storageKey) || "{}");
      return data && typeof data === "object" && !Array.isArray(data) ? data : {};
    } catch { return {}; }
  }
  function writeOverrides(data) {
    try { localStorage.setItem(storageKey, JSON.stringify(data)); } catch { /* file: storage may be disabled */ }
  }
  function assetFor(category, id) {
    const items = window.CUSTOM_ASSETS_DATA && window.CUSTOM_ASSETS_DATA[category];
    return Array.isArray(items) ? items.find(item => item && item.id === id) : undefined;
  }
  function displayName(card, name) {
    card.dataset.name = name;
    card.dataset.nameEn = name;
    const title = card.querySelector(".char-name");
    if (title) {
      title.textContent = name;
    }
    const thumb = card.querySelector(".char-thumb-wrap");
    if (thumb) thumb.setAttribute("aria-label", "Preview " + name);
    const img = card.querySelector(".char-thumb-wrap img");
    if (img) img.alt = name;
  }

  const overrides = readOverrides();
  for (const card of cards) {
    const category = categories[card.closest(".tab-panel, .asset-panel")?.id];
    const id = card.dataset.id;
    if (!category || !id) continue;
    const asset = assetFor(category, id);
    if (!asset) continue;
    const assetKey = key(category, id);
    baseNames.set(assetKey, String(asset.name || id));
    const override = overrides[assetKey];
    if (override && asset.name === override.previous && typeof override.name === "string") {
      displayName(card, override.name);
      asset.name = override.name;
    } else if (override) {
      delete overrides[assetKey];
    }
  }
  writeOverrides(overrides);

  const style = document.createElement("style");
  style.textContent = `
    .char-card-actions { flex-wrap: wrap; }
    .char-card-actions .rename-asset-btn { flex: 0 0 auto; }
    #asset-rename-dialog { width: min(92vw, 440px); max-width: 440px; padding: 24px;
      border: 0; border-radius: 14px; background: #fff; color: #24211e;
      box-shadow: 0 22px 75px #0004; }
    #asset-rename-dialog::backdrop { background: #0008; }
    #asset-rename-dialog h2 { font-size: 19px; margin: 0 0 8px; }
    #asset-rename-dialog p { font-size: 13px; color: #665f57; line-height: 1.6; }
    #asset-rename-dialog label { display: block; font-size: 13px; font-weight: 700; margin: 15px 0 5px; }
    #asset-rename-dialog input { box-sizing: border-box; width: 100%; border: 1px solid #c9c1b6;
      border-radius: 8px; padding: 10px; font: inherit; }
    #asset-rename-dialog input:focus { outline: 2px solid #b74227; outline-offset: 2px; }
    #asset-rename-dialog .rename-actions { display: flex; flex-wrap: wrap; gap: 9px; margin-top: 16px; }
    #asset-rename-dialog button { cursor: pointer; border-radius: 7px; padding: 9px 12px;
      border: 1px solid #c9c1b6; background: #fff; color: #403a34; font: 700 13px system-ui; }
    #asset-rename-dialog .rename-save { background: #b74227; border-color: #b74227; color: #fff; }
    #asset-rename-dialog button:disabled { opacity: .5; cursor: wait; }
    #asset-rename-status { min-height: 20px; white-space: pre-wrap; overflow-wrap: anywhere; }
  `;
  document.head.appendChild(style);

  const dialog = document.createElement("dialog");
  dialog.id = "asset-rename-dialog";
  dialog.setAttribute("aria-labelledby", "asset-rename-title");
  dialog.innerHTML = `
    <h2 id="asset-rename-title">Rename Custom Asset</h2>
    <p id="asset-rename-help">Changes the display name only; the asset ID, image file, and references stay unchanged. Select library.json in your library folder to save.</p>
    <label for="asset-rename-input">Display name</label>
    <input id="asset-rename-input" type="text" maxlength="80" autocomplete="off" required>
    <p id="asset-rename-status" role="status" aria-live="polite"></p>
    <div class="rename-actions">
      <button type="button" class="rename-save" id="asset-rename-save">Choose library.json and save</button>
      <button type="button" id="asset-rename-copy">Copy AI command</button>
      <button type="button" id="asset-rename-cancel">Close</button>
    </div>`;
  document.body.appendChild(dialog);
  const input = dialog.querySelector("#asset-rename-input");
  const status = dialog.querySelector("#asset-rename-status");
  const save = dialog.querySelector("#asset-rename-save");
  const copy = dialog.querySelector("#asset-rename-copy");
  const cancel = dialog.querySelector("#asset-rename-cancel");
  let selected = null;

  cards.forEach(card => {
    const category = categories[card.closest(".tab-panel, .asset-panel")?.id];
    const id = card.dataset.id;
    const actions = card.querySelector(".char-card-actions");
    if (!category || !id || !actions || !assetFor(category, id)) return;
    const button = document.createElement("button");
    button.type = "button";
    button.className = "btn-action rename-asset-btn";
    button.textContent = "Rename";
    button.addEventListener("click", () => {
      selected = { card, category, id };
      input.value = card.dataset.name || card.dataset.nameEn || "";
      status.textContent = "";
      dialog.showModal();
      input.focus();
      input.select();
    });
    actions.insertBefore(button, actions.lastElementChild);
  });

  cancel.addEventListener("click", () => dialog.close());
  dialog.addEventListener("click", event => { if (event.target === dialog) dialog.close(); });
  input.addEventListener("keydown", event => {
    if (event.key === "Enter") { event.preventDefault(); save.click(); }
  });

  function validatedName() {
    const name = input.value.trim();
    if (!name || name.length > 80 || /[\x00-\x1f\x7f]/.test(name)) {
      status.textContent = "Enter a valid name (1-80 characters).";
      input.focus();
      return null;
    }
    return name;
  }

  copy.addEventListener("click", async () => {
    const name = validatedName();
    if (!name || !selected) return;
    const command = `Rename custom library asset ${selected.id} to: ${name}`;
    try {
      await navigator.clipboard.writeText(command);
      status.textContent = "Copied. Paste into your AI coding assistant to save and refresh the gallery.";
    } catch {
      status.textContent = command;
    }
  });

  save.addEventListener("click", async () => {
    if (!selected) return;
    const name = validatedName();
    if (!name) return;
    if (typeof window.showOpenFilePicker !== "function") {
      status.textContent = "Direct file editing is unavailable in this browser. Use Copy AI command or run custom_library_manager.py rename.";
      return;
    }
    save.disabled = true;
    try {
      const [handle] = await window.showOpenFilePicker({
        multiple: false,
        types: [{ description: "Handraw library.json", accept: { "application/json": [".json"] } }]
      });
      if (!handle || handle.name !== "library.json") {
        throw new Error("Choose your library's library.json file.");
      }
      const manifest = JSON.parse(await (await handle.getFile()).text());
      const entries = manifest?.[selected.category];
      if (!Array.isArray(entries)) throw new Error("Invalid library manifest.");
      const entry = entries.find(item => item && String(item.id).toUpperCase() === selected.id.toUpperCase());
      if (!entry) throw new Error("Asset not found in the selected library.");
      entry.name = name;
      entry.name_en = name;
      entry.updated_at = new Date().toISOString().slice(0, 10);
      const writer = await handle.createWritable();
      try {
        await writer.write(JSON.stringify(manifest, null, 2) + "\n");
        await writer.close();
      } catch (error) {
        try { await writer.abort(); } catch { /* ignored */ }
        throw error;
      }
      const assetKey = key(selected.category, selected.id);
      const asset = assetFor(selected.category, selected.id);
      if (asset) { asset.name = name; }
      displayName(selected.card, name);
      const cache = readOverrides();
      cache[assetKey] = { previous: baseNames.get(assetKey), name };
      writeOverrides(cache);
      input.value = name;
      status.textContent = "Saved to library.json and updated this card. The next gallery sync will refresh the offline index.";
    } catch (error) {
      if (error?.name !== "AbortError") {
        status.textContent = "Save failed: " + (error?.message || String(error));
      }
    } finally {
      save.disabled = false;
    }
  });
})();
