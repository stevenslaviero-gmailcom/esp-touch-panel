/* Touch Panel Editor (ADR 0008): one plain JavaScript file, no build step.
 *
 * It draws what the integration sends (`esp_touch_panel/editor/get`) and saves one Dashboard at a time
 * (`esp_touch_panel/editor/save_dashboard`). All rules live in Python: this file holds no list of colours, icons or
 * limits, and shows the errors the integration returns against the field they name.
 */
const MESSAGES = {
  nickname_too_long: (c) => `A Nickname can have at most ${c.nickname_max} characters.`,
  unknown_colour: () => "That colour is not one of the Tile colours.",
  unknown_icon: () => "That icon is not one the Panel can draw.",
  unsupported_entity: () => "A Tile cannot show this kind of entity.",
  no_tiles: () => "Set at least one Tile (or make one the Timer tile).",
  wrong_tile_count: () => "The number of Tiles does not match the Layout.",
  unknown_dashboard: () => "This Dashboard no longer exists. Reload the page.",
};

const STYLE = `
  :host { display: block; background: var(--primary-background-color); color: var(--primary-text-color);
          min-height: 100vh; font-family: var(--paper-font-body1_-_font-family, Roboto, sans-serif); }
  header { display: flex; align-items: center; gap: 12px; padding: 12px 16px; background: var(--app-header-background-color, var(--primary-color));
           color: var(--app-header-text-color, #fff); position: sticky; top: 0; z-index: 2; }
  header h1 { font-size: 20px; font-weight: 400; margin: 0; flex: 1; }
  header button.menu { background: none; border: 0; color: inherit; font-size: 24px; cursor: pointer; }
  main { max-width: 900px; margin: 0 auto; padding: 16px; }
  .tabs { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 16px; }
  .tabs button { padding: 8px 14px; border-radius: 16px; border: 1px solid var(--divider-color); cursor: pointer;
                 background: var(--card-background-color); color: inherit; font: inherit; }
  .tabs button[aria-selected="true"] { background: var(--primary-color); color: var(--text-primary-color, #fff); border-color: transparent; }
  .tabs .dot { color: var(--warning-color, #ff9800); }
  .card { background: var(--card-background-color); border-radius: 12px; padding: 16px; margin-bottom: 12px;
          box-shadow: var(--ha-card-box-shadow, 0 1px 3px rgba(0,0,0,.2)); }
  .card h2 { margin: 0 0 12px; font-size: 16px; font-weight: 500; }
  .row { display: grid; grid-template-columns: 1fr; gap: 12px; }
  @media (min-width: 700px) { .row { grid-template-columns: 2fr 1.5fr 1fr 1fr; } }
  label { display: flex; flex-direction: column; gap: 4px; font-size: 12px; color: var(--secondary-text-color); }
  input, select { font: inherit; font-size: 14px; padding: 8px; border-radius: 6px; border: 1px solid var(--divider-color);
                  background: var(--card-background-color); color: var(--primary-text-color); min-height: 20px; }
  .invalid input, .invalid select, input.invalid, select.invalid { border-color: var(--error-color, #db4437); }
  .error { color: var(--error-color, #db4437); font-size: 12px; }
  .bar { display: flex; align-items: center; gap: 12px; margin-top: 8px; }
  .bar .cue { color: var(--warning-color, #ff9800); font-size: 13px; }
  .bar .saved { color: var(--success-color, #4caf50); font-size: 13px; }
  button.save { padding: 10px 20px; border-radius: 6px; border: 0; cursor: pointer; font: inherit; font-weight: 500;
                background: var(--primary-color); color: var(--text-primary-color, #fff); }
  button.save[disabled] { opacity: .5; cursor: default; }
  .muted { color: var(--secondary-text-color); }
`;

class EspTouchPanelEditor extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._data = null; // what the integration sent
    this._drafts = []; // per Dashboard: {tiles, timer_tile}
    this._saved = []; // per Dashboard: JSON of the last saved/loaded draft
    this._errors = {}; // per Dashboard index: {field: code}
    this._notice = {}; // per Dashboard index: "Saved" cue
    this._selected = 0;
    this._loading = false;
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    if (first) this._start();
    // Not pushed on to the entity pickers again: Home Assistant sets `hass` on every state change, and a picker
    // that is touched while the owner is not editing must not look like an edit.
  }

  set narrow(value) { this._narrow = value; this._renderMenuButton(); }
  set panel(value) { this._panel = value; }

  async _start() {
    await this._loadPickers();
    await this._load();
  }

  async _loadPickers() {
    // ha-entity-picker is lazy loaded by Home Assistant; asking for a card that uses it makes it available.
    try {
      if (!customElements.get("ha-entity-picker") && window.loadCardHelpers) {
        const helpers = await window.loadCardHelpers();
        helpers.createCardElement({ type: "entities", entities: [] });
        await Promise.race([customElements.whenDefined("ha-entity-picker"), new Promise((r) => setTimeout(r, 3000))]);
      }
    } catch (e) { /* the entity box falls back to a plain text field */ }
  }

  async _load() {
    this._loading = true;
    this._render();
    try {
      this._data = await this._hass.callWS({ type: "esp_touch_panel/editor/get" });
    } catch (e) {
      this._loadError = e.message || String(e);
      this._loading = false;
      this._render();
      return;
    }
    this._loadError = null;
    this._drafts = this._data.dashboards.map((d) => ({
      tiles: d.tiles.map((t) => ({ ...t })),
      timer_tile: d.timer_tile,
    }));
    this._saved = this._drafts.map((d) => this._snapshot(d));
    this._errors = {};
    this._notice = {};
    this._selected = Math.min(this._selected, this._drafts.length - 1);
    this._loading = false;
    this._render();
  }

  _snapshot(draft) {
    const text = (v) => (v == null || v === "" ? null : v);
    return JSON.stringify({
      timer_tile: draft.timer_tile || 0,
      tiles: draft.tiles.map((t) => [text(t.entity), text(t.nickname), text(t.colour), text(t.icon)]),
    });
  }

  _dirty(i) { return this._snapshot(this._drafts[i]) !== this._saved[i]; }

  _renderMenuButton() {
    const button = this.shadowRoot.querySelector("button.menu");
    if (button) button.style.display = this._narrow ? "" : "none";
  }

  _el(tag, props = {}, ...children) {
    const el = document.createElement(tag);
    for (const [key, value] of Object.entries(props)) {
      if (key === "class") el.className = value;
      else if (key.startsWith("on")) el.addEventListener(key.slice(2), value);
      else if (key in el && key !== "list") el[key] = value;
      else el.setAttribute(key, value);
    }
    for (const child of children.flat()) if (child != null) el.append(child);
    return el;
  }

  _message(code) {
    const make = MESSAGES[code];
    return make ? make(this._data.choices) : code;
  }

  _render() {
    const root = this.shadowRoot;
    root.replaceChildren(this._el("style", { textContent: STYLE }));
    const header = this._el("header", {},
      this._el("button", { class: "menu", title: "Menu", textContent: "☰",
        onclick: () => this.dispatchEvent(new Event("hass-toggle-menu", { bubbles: true, composed: true })) }),
      this._el("h1", { textContent: "Touch Panel Editor" }));
    root.append(header);
    this._renderMenuButton();
    const main = this._el("main");
    root.append(main);
    if (this._loadError) {
      main.append(this._el("p", { class: "error", textContent: `Could not load the Panel's Dashboards: ${this._loadError}` }));
      return;
    }
    if (this._loading || !this._data) {
      main.append(this._el("p", { class: "muted", textContent: "Loading…" }));
      return;
    }
    this._pickers = [];
    main.append(this._tabs(), this._dashboard(this._selected));
  }

  _tabs() {
    return this._el("div", { class: "tabs", role: "tablist" },
      this._data.dashboards.map((d, i) =>
        this._el("button", {
          role: "tab", "aria-selected": String(i === this._selected),
          onclick: () => { this._selected = i; this._render(); },
        }, d.name, this._dirty(i) ? this._el("span", { class: "dot", title: "Unsaved changes", textContent: " ●" }) : null)));
  }

  _dashboard(i) {
    const info = this._data.dashboards[i];
    const draft = this._drafts[i];
    const errors = this._errors[i] || {};
    const wrap = this._el("div");
    info.tiles.forEach((_, position) => wrap.append(this._tileCard(i, position)));

    const timer = this._el("select", {
      onchange: (e) => { draft.timer_tile = Number(e.target.value); this._changed(i); },
    }, this._el("option", { value: "0", textContent: "None" }),
      draft.tiles.map((_, p) => this._el("option", { value: String(p + 1), textContent: `Tile ${p + 1}` })));
    timer.value = String(draft.timer_tile);
    wrap.append(this._el("div", { class: "card" },
      this._el("label", {}, "Timer tile (shows the running timers; replaces that Tile's entity)", timer)));

    const dirty = this._dirty(i);
    const save = this._el("button", { class: "save", textContent: "Save", disabled: !dirty, onclick: () => this._save(i) });
    wrap.append(this._el("div", { class: "bar" }, save,
      dirty ? this._el("span", { class: "cue", textContent: "Unsaved changes" }) : null,
      !dirty && this._notice[i] ? this._el("span", { class: "saved", textContent: this._notice[i] }) : null,
      errors.base ? this._el("span", { class: "error", textContent: this._message(errors.base) }) : null));
    return wrap;
  }

  _tileCard(i, position) {
    const draft = this._drafts[i];
    const tile = draft.tiles[position];
    const errors = this._errors[i] || {};
    const choices = this._data.choices;
    const key = `tiles.${position}`;
    const field = (name, label, control) => {
      const code = errors[`${key}.${name}`];
      return this._el("label", { class: code ? "invalid" : "" }, label, control,
        code ? this._el("span", { class: "error", textContent: this._message(code) }) : null);
    };
    const update = (name) => (e) => { tile[name] = e.target.value || null; this._changed(i, false); };

    const entity = this._entityControl(tile, choices, (value) => { tile.entity = value || null; this._changed(i, false); });
    const nickname = this._el("input", { type: "text", value: tile.nickname || "", maxLength: 255,
      placeholder: `Up to ${choices.nickname_max} characters`, oninput: update("nickname") });
    const colour = this._select(choices.colours.map((c) => c.name), tile.colour, "Default", update("colour"));
    const icon = this._select(choices.icons, tile.icon, "Default", update("icon"));
    return this._el("div", { class: "card" },
      this._el("h2", { textContent: `Tile ${position + 1}${draft.timer_tile === position + 1 ? " (Timer tile)" : ""}` }),
      this._el("div", { class: "row" },
        field("entity", "Entity", entity), field("nickname", "Nickname", nickname),
        field("colour", "Colour", colour), field("icon", "Icon", icon)));
  }

  _entityControl(tile, choices, onchange) {
    if (customElements.get("ha-entity-picker")) {
      const picker = document.createElement("ha-entity-picker");
      picker.hass = this._hass;
      picker.includeDomains = choices.tile_domains;
      picker.value = tile.entity || "";
      picker.allowCustomEntity = false;
      picker.addEventListener("value-changed", (e) => {
        const value = e.detail && e.detail.value ? e.detail.value : null;
        if (value !== (tile.entity || null)) onchange(value); // only a real change by the owner is an edit
      });
      this._pickers.push(picker);
      return picker;
    }
    const list = this._el("datalist", { id: `entities-${Math.random().toString(36).slice(2)}` },
      Object.keys(this._hass.states)
        .filter((id) => choices.tile_domains.includes(id.split(".")[0]))
        .sort().map((id) => this._el("option", { value: id })));
    const input = this._el("input", { type: "text", value: tile.entity || "", placeholder: "light.example",
      onchange: (e) => onchange(e.target.value.trim()) });
    input.setAttribute("list", list.id);
    return this._el("span", {}, input, list);
  }

  _select(names, current, emptyLabel, onchange) {
    const select = this._el("select", { onchange },
      this._el("option", { value: "", textContent: emptyLabel }),
      names.map((n) => this._el("option", { value: n, textContent: n })));
    select.value = current || "";
    return select;
  }

  // A field changed: refresh the cue and Save button without redrawing (which would drop the focus).
  _changed(i, redraw = true) {
    this._notice[i] = "";
    if (redraw) { this._render(); return; }
    const dirty = this._dirty(i);
    const bar = this.shadowRoot.querySelector(".bar");
    if (bar) {
      bar.querySelector("button.save").disabled = !dirty;
      let cue = bar.querySelector(".cue");
      if (dirty && !cue) bar.querySelector("button.save").after(this._el("span", { class: "cue", textContent: "Unsaved changes" }));
      if (!dirty && cue) cue.remove();
      const saved = bar.querySelector(".saved");
      if (saved) saved.remove();
    }
    const tabs = this.shadowRoot.querySelectorAll(".tabs button");
    if (tabs[i]) {
      const dot = tabs[i].querySelector(".dot");
      if (dirty && !dot) tabs[i].append(this._el("span", { class: "dot", title: "Unsaved changes", textContent: " ●" }));
      if (!dirty && dot) dot.remove();
    }
  }

  // After a save, take that Dashboard as the integration now stores it, so what is shown is what is saved.
  // Other Dashboards keep their unsaved edits.
  async _resync(i) {
    try {
      const data = await this._hass.callWS({ type: "esp_touch_panel/editor/get", entry_id: this._data.entry_id });
      const d = data.dashboards[i];
      if (!d) return;
      this._data.dashboards[i] = d;
      this._drafts[i] = { tiles: d.tiles.map((t) => ({ ...t })), timer_tile: d.timer_tile };
      this._saved[i] = this._snapshot(this._drafts[i]);
    } catch (e) { /* keep what was saved */ }
  }

  async _save(i) {
    const draft = this._drafts[i];
    let result;
    try {
      result = await this._hass.callWS({
        type: "esp_touch_panel/editor/save_dashboard",
        entry_id: this._data.entry_id,
        index: i,
        tiles: draft.tiles,
        timer_tile: draft.timer_tile,
      });
    } catch (e) {
      this._errors[i] = { base: e.message || String(e) };
      this._render();
      return;
    }
    if (result.saved) {
      this._errors[i] = {};
      this._saved[i] = this._snapshot(draft);
      this._notice[i] = "Saved. The Panel now shows it.";
      await this._resync(i);
    } else {
      this._errors[i] = result.errors;
      this._notice[i] = "";
    }
    this._render();
  }
}

customElements.define("esp-touch-panel-editor", EspTouchPanelEditor);
