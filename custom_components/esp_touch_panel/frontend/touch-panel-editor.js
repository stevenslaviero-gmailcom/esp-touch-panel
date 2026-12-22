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
  name_required: () => "Give the Dashboard a name.",
  unknown_layout: () => "That Layout does not exist.",
  unknown_room: () => "That Room does not exist.",
  too_many_dashboards: (c) => `There can be at most ${c.max_dashboards} Dashboards.`,
  home_cannot_be_removed: () => "Home cannot be removed.",
  home_stays_first: () => "Home stays first and nothing goes before it.",
  already_last: () => "It is already last.",
  wrong_domain: () => "That is not the right kind of entity for this setting.",
  alias_taken: (c, entity) => `${entity} already has the name "list" and the integration did not add it. Remove that name from it first.`,
  other_panel: (c, entity) => `Another Panel already uses ${entity} as its Voice list. There is one Voice list per home: clear it there first.`,
};

// The settings for the whole home: option key, label, help.
const SETTINGS = [
  ["weather", "Weather entity", "Shown in the Status bar."],
  ["room_entity", "Room source", "The sensor that says which Room the Panel is in (the Area sensor Bermuda makes for the Panel's Bluetooth beacon). When the Room changes, the Panel shows the Dashboard linked to it after 5 seconds without touch. Leave empty to turn Room switching off."],
  ["voice_list", "Voice list", "The to-do list that \"put milk on the list\" adds to. Home Assistant gives it the Assist name \"list\" and exposes it to Assist, keeping any names and settings it already has. Leave empty for none."],
];

const STYLE = `
  :host { display: block; background: var(--primary-background-color); color: var(--primary-text-color);
          min-height: 100vh; font-family: var(--paper-font-body1_-_font-family, Roboto, sans-serif); }
  header { display: flex; align-items: center; gap: 12px; padding: 12px 16px; background: var(--app-header-background-color, var(--primary-color));
           color: var(--app-header-text-color, #fff); position: sticky; top: 0; z-index: 2; }
  header h1 { font-size: 20px; font-weight: 400; margin: 0; flex: 1; }
  header button.menu { background: none; border: 0; color: inherit; font-size: 24px; cursor: pointer; }
  header button.gear { display: inline-flex; align-items: center; gap: 6px; padding: 6px 14px; border-radius: 999px; cursor: pointer;
                       background: var(--primary-color); border: 0; color: var(--text-primary-color, #fff); font: inherit; font-size: 14px; }
  header button.gear:hover { filter: brightness(1.1); }
  header button.gear:focus-visible { outline: 2px solid var(--primary-text-color, currentColor); outline-offset: 2px; }
  header button.gear[aria-pressed="true"] { box-shadow: 0 0 0 2px var(--card-background-color, #fff), 0 0 0 4px var(--primary-color); }
  .layout-button { display: inline-flex; align-items: center; gap: 6px; padding: 6px 10px; border-radius: 6px; cursor: pointer;
                   border: 1px solid var(--divider-color); background: var(--card-background-color); color: var(--primary-text-color); }
  .layout-button:focus-visible, .cell.layout:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
  .grid.layout-grid { right: auto; left: 0; }
  .grid.layout-grid .cells { grid-template-columns: repeat(4, 52px); }
  .cell.layout { width: 52px; height: 40px; display: inline-flex; align-items: center; justify-content: center;
                 background: transparent; color: var(--primary-text-color); }
  .hint { font-size: 12px; color: var(--secondary-text-color); }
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
  @media (min-width: 700px) { .row { grid-template-columns: 2fr 3fr; } }
  .nick { display: flex; align-items: center; gap: 8px; }
  .nick input { flex: 1; min-width: 0; }
  .swatch { width: 28px; height: 28px; border-radius: 6px; border: 2px solid var(--divider-color); cursor: pointer; padding: 0;
            flex: none; background: transparent; }
  .swatch.none { background: repeating-linear-gradient(45deg, var(--card-background-color) 0 4px, var(--divider-color) 4px 6px); }
  .swatch:focus-visible, .cell:focus-visible, button.clear:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
  .picker { position: relative; }
  .grid { position: absolute; right: 0; top: 4px; z-index: 3; padding: 10px; border-radius: 10px;
          background: var(--card-background-color); box-shadow: 0 4px 16px rgba(0,0,0,.35); border: 1px solid var(--divider-color); }
  .grid .cells { display: grid; grid-template-columns: repeat(4, 36px); gap: 8px; }
  .cell { width: 36px; height: 36px; border-radius: 8px; border: 2px solid transparent; cursor: pointer; padding: 0; }
  .cell[aria-checked="true"] { border-color: var(--primary-text-color); box-shadow: 0 0 0 2px var(--card-background-color) inset; }
  .grid.icon-grid .cells { grid-template-columns: repeat(6, 36px); }
  .swatch.icon, .cell.icon { display: inline-flex; align-items: center; justify-content: center; color: var(--primary-text-color); }
  .cell.icon { background: transparent; --mdc-icon-size: 22px; }
  button.clear { margin-top: 8px; width: 100%; padding: 6px; border-radius: 6px; border: 1px solid var(--divider-color);
                 background: transparent; color: inherit; font: inherit; font-size: 13px; cursor: pointer; }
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
  .tabs button.add { border-style: dashed; }
  .details { display: grid; grid-template-columns: 1fr; gap: 12px; }
  @media (min-width: 700px) { .details { grid-template-columns: 1fr 1fr 1fr; } }
  .actions { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin-top: 12px; }
  .actions button, button.plain { padding: 6px 12px; border-radius: 6px; border: 1px solid var(--divider-color); background: transparent;
                                  color: inherit; font: inherit; font-size: 13px; cursor: pointer; }
  .actions button[disabled] { opacity: .4; cursor: default; }
  button.danger { border-color: var(--error-color, #db4437); color: var(--error-color, #db4437); }
  button.danger.confirm { background: var(--error-color, #db4437); color: #fff; }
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
    this._details = []; // per Dashboard: {name, layout, room} as being edited
    this._detailErrors = {}; // per Dashboard index: {field: code}
    this._confirmRemove = null; // index of the Dashboard whose removal is waiting for a confirm
    this._adding = null; // {name, layout, room, errors} while the add form is open
    this._view = "dashboards"; // or "settings"
    this._settings = {}; // the settings being edited
    this._savedSettings = {}; // as last loaded or saved
    this._settingsErrors = {}; // {key: code}, with `_settingsEntity` naming the entity in the way
    this._settingsEntity = "";
    this._settingsNotice = "";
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
    this._details = this._data.dashboards.map((d) => this._detailsOf(d));
    this._settings = { ...this._data.settings };
    this._savedSettings = { ...this._data.settings };
    this._errors = {};
    this._notice = {};
    this._detailErrors = {};
    this._confirmRemove = null;
    this._selected = Math.min(this._selected, this._drafts.length - 1);
    this._loading = false;
    this._render();
  }

  _detailsOf(d) { return { name: d.name, layout: d.layout, room: d.room || "" }; }

  // Take the Dashboards as the integration now stores them after an add, move, remove or change of details.
  // `from(j)` says which old Dashboard the new one at j is (so its unsaved Tile edits are kept), or null for none.
  async _refresh(from, selected) {
    const data = await this._hass.callWS({ type: "esp_touch_panel/editor/get", entry_id: this._data.entry_id });
    const old = { drafts: this._drafts, saved: this._saved, errors: this._errors, notice: this._notice };
    this._data = data;
    this._drafts = []; this._saved = []; this._errors = {}; this._notice = {}; this._detailErrors = {};
    data.dashboards.forEach((d, j) => {
      const k = from(j);
      if (k != null && old.drafts[k]) {
        this._drafts[j] = old.drafts[k]; this._saved[j] = old.saved[k];
        this._errors[j] = old.errors[k]; this._notice[j] = old.notice[k];
      } else {
        this._drafts[j] = { tiles: d.tiles.map((t) => ({ ...t })), timer_tile: d.timer_tile };
        this._saved[j] = this._snapshot(this._drafts[j]);
      }
    });
    this._details = data.dashboards.map((d) => this._detailsOf(d));
    this._confirmRemove = null;
    this._selected = Math.max(0, Math.min(selected, data.dashboards.length - 1));
  }

  // One Dashboard command; on success reload, on a refusal show its errors against the field.
  // Commands go by Dashboard index, so only one runs at a time: a double click must not act on a shifted index.
  async _manage(command, fields, { errorsFor, from, selected, done }) {
    if (this._managing) return;
    this._managing = true;
    try {
      let result;
      try {
        result = await this._hass.callWS({ type: `esp_touch_panel/editor/${command}`, entry_id: this._data.entry_id, ...fields });
      } catch (e) {
        errorsFor({ base: e.message || String(e) });
        this._render();
        return;
      }
      if (!result.saved) {
        errorsFor(result.errors);
        this._render();
        return;
      }
      try { await this._refresh(from(result), selected(result)); } catch (e) { this._loadError = e.message || String(e); }
      if (done) done(result);
      this._render();
    } finally {
      this._managing = false;
    }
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
      this._el("h1", { textContent: "Touch Panel Editor" }),
      this._el("button", { class: "gear", title: "Settings", "aria-pressed": String(this._view === "settings"),
        onclick: () => { this._view = this._view === "settings" ? "dashboards" : "settings"; this._render(); } },
        this._el("span", { "aria-hidden": "true", textContent: "⚙" }), "Settings"));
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
    if (this._view === "settings") { main.append(this._settingsView()); return; }
    main.append(this._tabs());
    if (this._adding) main.append(this._addCard());
    main.append(this._detailsCard(this._selected), this._dashboard(this._selected));
  }

  _tabs() {
    return this._el("div", { class: "tabs", role: "tablist" },
      this._data.dashboards.map((d, i) =>
        this._el("button", {
          role: "tab", "aria-selected": String(i === this._selected),
          onclick: () => { this._selected = i; this._render(); },
        }, d.name, this._dirty(i) ? this._el("span", { class: "dot", title: "Unsaved changes", textContent: " ●" }) : null))
      .concat(this._data.dashboards.length < this._data.choices.max_dashboards
        ? [this._el("button", { class: "add", title: "Add a Dashboard", textContent: "+ Add",
            onclick: () => { this._adding = this._adding ? null : { name: `Dashboard ${this._data.dashboards.length + 1}`, layout: "four", room: "", errors: {} }; this._render(); } })]
        : []));
  }

  _settingsDirty() { return SETTINGS.some(([key]) => (this._settings[key] || null) !== (this._savedSettings[key] || null)); }

  // Weather, Room source and Voice list: one Save for the three, errors shown against the field.
  _settingsView() {
    const domains = this._data.choices.settings_domains;
    const dirty = this._settingsDirty();
    const refresh = () => {
      const save = this.shadowRoot.querySelector("button.save-settings");
      if (save) save.disabled = !this._settingsDirty();
      const cue = this.shadowRoot.querySelector(".settings-cue");
      if (cue) cue.textContent = this._settingsDirty() ? "Unsaved changes" : "";
      this._settingsNotice = "";
      const saved = this.shadowRoot.querySelector(".bar .saved");
      if (saved) saved.remove(); // "Saved." goes as soon as there is a new change
    };
    const cards = SETTINGS.map(([key, label, help]) => {
      const code = this._settingsErrors[key];
      const live = this; // the picker compares against the current value, so a change back to the original is an edit
      const picker = this._entityControl({ get entity() { return live._settings[key]; } }, { tile_domains: [domains[key]] },
        (value) => { this._settings[key] = value || null; delete this._settingsErrors[key]; refresh(); });
      return this._el("div", { class: "card" }, this._el("h2", { textContent: label }),
        this._el("label", { class: code ? "invalid" : "" }, picker,
          code ? this._el("span", { class: "error", textContent: MESSAGES[code] ? MESSAGES[code](this._data.choices, this._settingsEntity) : code }) : null),
        this._el("p", { class: "hint", textContent: help }));
    });
    return this._el("div", {}, this._el("h2", { textContent: "Settings for the whole home" }), cards,
      this._el("div", { class: "bar" },
        this._el("button", { class: "save save-settings", textContent: "Save settings", disabled: !dirty, onclick: () => this._saveSettings() }),
        this._el("span", { class: "cue settings-cue", textContent: dirty ? "Unsaved changes" : "" }),
        !dirty && this._settingsNotice ? this._el("span", { class: "saved", textContent: this._settingsNotice }) : null,
        this._settingsErrors.base ? this._el("span", { class: "error", textContent: this._settingsErrors.base }) : null,
        this._el("button", { class: "plain", textContent: "Back to Dashboards",
          onclick: () => { this._view = "dashboards"; this._render(); } })));
  }

  async _saveSettings() {
    let result;
    try {
      result = await this._hass.callWS({ type: "esp_touch_panel/editor/save_settings", entry_id: this._data.entry_id,
        ...Object.fromEntries(SETTINGS.map(([key]) => [key, this._settings[key] || null])) });
    } catch (e) {
      this._settingsErrors = { base: e.message || String(e) };
      this._render();
      return;
    }
    if (result.saved) {
      this._settingsErrors = {};
      this._savedSettings = { ...this._settings };
      this._settingsNotice = "Saved.";
    } else {
      this._settingsErrors = result.errors;
      this._settingsEntity = (result.details || {}).entity || "";
      this._settingsNotice = "";
    }
    this._render();
  }

  _select(options, value, onchange) {
    const select = this._el("select", { onchange: (e) => onchange(e.target.value) }, options.map(([v, label]) => this._el("option", { value: v, textContent: label })));
    select.value = value;
    return select;
  }

  // The Layout as a drop down like the colour and icon ones: a button showing the chosen Layout drawn as small boxes (how the
  // Tiles fill the screen) opens a grid of all of them. Shapes and names come from the integration.
  _layoutPicker(value, onchange) {
    const { layout_shapes: shapes, layout_labels: labels } = this._data.choices;
    const NS = "http://www.w3.org/2000/svg";
    const draw = (name) => {
      const svg = document.createElementNS(NS, "svg");
      svg.setAttribute("viewBox", "0 0 44 32"); svg.setAttribute("width", "44"); svg.setAttribute("height", "32");
      for (const [col, row, cols, rows] of shapes[name]) {
        const rect = document.createElementNS(NS, "rect");
        rect.setAttribute("x", String(2 + col * 20)); rect.setAttribute("y", String(2 + row * 14));
        rect.setAttribute("width", String(cols * 20 - 2)); rect.setAttribute("height", String(rows * 14 - 2));
        rect.setAttribute("rx", "2"); rect.setAttribute("fill", "currentColor");
        svg.append(rect);
      }
      return svg;
    };
    const names = Object.keys(shapes);
    const label = (name) => labels[name] || name;
    const button = this._el("button", { type: "button", class: "layout-button", title: `Layout: ${label(value)}`,
      "aria-label": `Layout: ${label(value)}. Choose a Layout`, "aria-haspopup": "dialog", "aria-expanded": "false" }, draw(value), this._el("span", { class: "caret", textContent: "▾" }));
    const box = this._el("span", { class: "picker" });
    let grid = null;
    const close = (focus = true) => {
      if (!grid) return;
      grid.remove(); grid = null; button.setAttribute("aria-expanded", "false");
      document.removeEventListener("pointerdown", outside, true);
      if (focus) button.focus();
    };
    const outside = (e) => { if (!box.isConnected || !e.composedPath().includes(box)) close(false); };
    const open = () => {
      if (grid) { close(); return; }
      const cells = names.map((name) => this._el("button", { type: "button", class: "cell layout", role: "radio", title: label(name),
        "aria-label": label(name), "aria-checked": String(name === value), tabIndex: name === value ? 0 : -1,
        onclick: () => { close(false); onchange(name); } }, draw(name)));
      if (!cells.some((c) => c.tabIndex === 0)) cells[0].tabIndex = 0;
      grid = this._el("div", { class: "grid layout-grid", role: "dialog", "aria-label": "Layout" },
        this._el("div", { class: "cells", role: "radiogroup", "aria-label": "Layout" }, cells));
      grid.addEventListener("keydown", (e) => {
        const at = cells.indexOf(this.shadowRoot.activeElement);
        if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); close(); return; }
        const step = { ArrowRight: 1, ArrowLeft: -1, ArrowDown: 4, ArrowUp: -4 }[e.key];
        if (!step || at < 0) return;
        e.preventDefault();
        const to = Math.min(cells.length - 1, Math.max(0, at + step));
        cells.forEach((c) => { c.tabIndex = -1; }); cells[to].tabIndex = 0; cells[to].focus();
      });
      grid.addEventListener("focusout", (e) => { if (grid && e.relatedTarget && !grid.contains(e.relatedTarget)) close(false); });
      box.append(grid);
      button.setAttribute("aria-expanded", "true");
      document.addEventListener("pointerdown", outside, true);
      cells.find((c) => c.tabIndex === 0).focus();
    };
    button.addEventListener("click", open);
    box.append(button);
    return box;
  }

  _roomOptions() { return [["", "No auto-Room switching (Std Dashboard)"], ...this._data.choices.rooms.map((r) => [r.id, r.name])]; }

  _addCard() {
    const form = this._adding;
    const field = (name, label, control) => this._el("label", { class: form.errors[name] ? "invalid" : "" }, label, control,
      form.errors[name] ? this._el("span", { class: "error", textContent: this._message(form.errors[name]) }) : null);
    const name = this._el("input", { type: "text", value: form.name, maxLength: 255, oninput: (e) => { form.name = e.target.value; } });
    return this._el("div", { class: "card" }, this._el("h2", { textContent: "Add a Dashboard" }),
      this._el("div", { class: "details" },
        field("name", "Name", name),
        field("layout", "Layout", this._layoutPicker(form.layout, (v) => { form.layout = v; this._render(); })),
        field("room", "Room (HA Area)", this._select(this._roomOptions(), form.room, (v) => { form.room = v; }))),
      this._el("div", { class: "actions" },
        this._el("button", { class: "save", textContent: "Add", onclick: () => this._manage("add_dashboard",
          { name: form.name, layout: form.layout, room: form.room || null }, {
            errorsFor: (errors) => { form.errors = errors; },
            from: (r) => (j) => (j < this._data.dashboards.length ? j : null),
            selected: (r) => r.index,
            done: () => { this._adding = null; },
          }) }),
        this._el("button", { class: "plain", textContent: "Cancel", onclick: () => { this._adding = null; this._render(); } }),
        form.errors.base ? this._el("span", { class: "error", textContent: this._message(form.errors.base) }) : null));
  }

  // Name, Layout and Room of a Dashboard, its place in the order and its removal. These apply at once (their own Save);
  // the Tiles below have theirs.
  _detailsCard(i) {
    const info = this._data.dashboards[i];
    const form = this._details[i];
    const errors = this._detailErrors[i] || {};
    const home = i === 0;
    const last = i === this._data.dashboards.length - 1;
    const changed = form.name.trim() !== info.name || form.layout !== info.layout || (!home && form.room !== (info.room || ""));
    const field = (name, label, control) => this._el("label", { class: errors[name] ? "invalid" : "" }, label, control,
      errors[name] ? this._el("span", { class: "error", textContent: this._message(errors[name]) }) : null);
    const name = this._el("input", { type: "text", value: form.name, maxLength: 255,
      oninput: (e) => { form.name = e.target.value; this._detailsChanged(i, false); } });
    const apply = () => {
      const fields = { index: i };
      if (form.name.trim() !== info.name) fields.name = form.name;
      const layoutChanged = form.layout !== info.layout;
      if (layoutChanged) fields.layout = form.layout;
      if (!home && form.room !== (info.room || "")) fields.room = form.room || null;
      if (layoutChanged && this._dirty(i) && !window.confirm("This Dashboard has unsaved Tile changes. Changing its Layout discards them. Continue?")) return;
      this._manage("update_dashboard", fields, {
        errorsFor: (e) => { this._detailErrors[i] = e; },
        from: () => (j) => (j === i && layoutChanged ? null : j),
        selected: () => i,
        done: () => { this._notice[i] = "Saved. The Panel now shows it."; },
      });
    };
    const move = (direction) => () => this._manage("move_dashboard", { index: i, direction }, {
      errorsFor: (e) => { this._detailErrors[i] = e; },
      from: () => { const to = direction === "up" ? i - 1 : i + 1; return (j) => (j === i ? to : j === to ? i : j); },
      selected: () => (direction === "up" ? i - 1 : i + 1),
    });
    const remove = () => this._manage("remove_dashboard", { index: i }, {
      errorsFor: (e) => { this._detailErrors[i] = e; },
      from: () => (j) => (j < i ? j : j + 1),
      selected: () => i - 1,
    });
    const confirming = this._confirmRemove === i;
    const room = home
      ? this._el("span", { class: "muted", textContent: "Home has no Room: the Panel shows it when no Room is detected." })
      : this._select(this._roomOptions(), form.room, (v) => { form.room = v; this._detailsChanged(i); });
    const buttons = [
      this._el("button", { class: "save", textContent: "Save details", disabled: !changed, onclick: apply }),
      this._el("button", { type: "button", textContent: "Move up", disabled: i <= 1, onclick: move("up") }),
      this._el("button", { type: "button", textContent: "Move down", disabled: home || last, onclick: move("down") }),
    ];
    if (!home && !confirming) buttons.push(this._el("button", { type: "button", class: "danger", textContent: "Remove…",
      onclick: () => { this._confirmRemove = i; this._render(); } }));
    if (confirming) buttons.push(
      this._el("span", { textContent: `Remove ${info.name} and its Tiles?` }),
      this._el("button", { type: "button", class: "danger confirm", textContent: "Remove", onclick: remove }),
      this._el("button", { type: "button", textContent: "Cancel", onclick: () => { this._confirmRemove = null; this._render(); } }));
    return this._el("div", { class: "card" }, this._el("h2", { textContent: "Dashboard" }),
      this._el("div", { class: "details" }, field("name", "Name", name),
        field("layout", "Layout", this._layoutPicker(form.layout, (v) => { form.layout = v; this._detailsChanged(i); })),
        field("room", "Room (HA Area)", room)),
      this._el("div", { class: "actions" }, buttons, errors.base ? this._el("span", { class: "error", textContent: this._message(errors.base) }) : null));
  }

  // A details field changed: a select redraws (Save details follows what differs); typing a name only refreshes the button,
  // as a redraw would drop the focus.
  _detailsChanged(i, redraw = true) {
    if (redraw) { this._render(); return; }
    const info = this._data.dashboards[i];
    const button = this.shadowRoot.querySelector(".actions button.save");
    if (button) button.disabled = this._details[i].name.trim() === info.name
      && this._details[i].layout === info.layout && (i === 0 || this._details[i].room === (info.room || ""));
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
    const nickLine = this._el("span", { class: "nick" }, nickname, this._colourPicker(i, tile, choices), this._iconPicker(i, tile, choices));
    return this._el("div", { class: "card" },
      this._el("h2", { textContent: `Tile ${position + 1}${draft.timer_tile === position + 1 ? " (Timer tile)" : ""}` }),
      this._el("div", { class: "row" },
        field("entity", "Entity", entity), field("nickname", "Nickname", nickLine)),
      errors[`${key}.colour`] ? this._el("span", { class: "error", textContent: this._message(errors[`${key}.colour`]) }) : null,
      errors[`${key}.icon`] ? this._el("span", { class: "error", textContent: this._message(errors[`${key}.icon`]) }) : null);
  }

  // The colour swatch at the end of the Nickname line: opens a 4x4 grid of the colours the integration sent. Its name is the
  // swatch's hover text and accessible label (not written out beside it).
  _colourPicker(i, tile, choices) {
    const current = choices.colours.find((c) => c.name === tile.colour);
    const swatch = this._el("button", {
      type: "button", class: current ? "swatch" : "swatch none", title: `Colour: ${current ? current.name : "default"}`,
      "aria-label": `Colour: ${current ? current.name : "default"}. Choose a colour`, "aria-haspopup": "dialog", "aria-expanded": "false",
    });
    if (current) swatch.style.background = current.fill;
    const box = this._el("span", { class: "picker" });
    let grid = null;
    const close = (focus = true) => {
      if (!grid) return;
      grid.remove(); grid = null; swatch.setAttribute("aria-expanded", "false");
      document.removeEventListener("pointerdown", outside, true);
      if (focus) swatch.focus();
    };
    const outside = (e) => {
      if (!box.isConnected || !e.composedPath().includes(box)) close(false); // a redraw dropped the grid: let go of the listener
    };
    const choose = (value) => {
      tile.colour = value;
      close(false);
      const position = this._drafts[i].tiles.indexOf(tile);
      this._changed(i); // redraws, so the swatch and name show the choice
      const again = this.shadowRoot.querySelectorAll(".swatch:not(.icon)")[position];
      if (again) again.focus(); // keep the keyboard where it was
    };
    const open = () => {
      if (grid) { close(); return; }
      const cells = choices.colours.map((c) => this._el("button", {
        type: "button", class: "cell", role: "radio", title: c.name, "aria-label": c.name,
        "aria-checked": String(c.name === tile.colour), tabIndex: c.name === tile.colour ? 0 : -1,
        onclick: () => choose(c.name),
      }));
      cells.forEach((cell, n) => { cell.style.background = choices.colours[n].fill; });
      if (!cells.some((c) => c.tabIndex === 0)) cells[0].tabIndex = 0;
      const clear = this._el("button", { type: "button", class: "clear", textContent: "Clear", title: "Back to the default colour",
        onclick: () => choose(null) });
      grid = this._el("div", { class: "grid", role: "dialog", "aria-label": "Tile colour" },
        this._el("div", { class: "cells", role: "radiogroup", "aria-label": "Tile colour" }, cells), clear);
      grid.addEventListener("keydown", (e) => {
        const focused = this.shadowRoot.activeElement;
        const at = cells.indexOf(focused);
        const step = { ArrowRight: 1, ArrowLeft: -1, ArrowDown: 4, ArrowUp: -4 }[e.key];
        const land = (target) => { // the arrow keys reach Clear too, so it can be chosen without the mouse
          e.preventDefault();
          if (target !== clear) { cells.forEach((c) => { c.tabIndex = -1; }); target.tabIndex = 0; }
          target.focus();
        };
        if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); close(); }
        else if (step && at >= 0) {
          if (at + step >= cells.length && step > 0) land(clear);
          else land(cells[Math.max(0, at + step)]);
        } else if (step && focused === clear) {
          if (step < 0) land(cells.find((c) => c.getAttribute("aria-checked") === "true") || cells[cells.length - 1]);
          else e.preventDefault();
        }
      });
      grid.addEventListener("focusout", (e) => { if (grid && e.relatedTarget && !grid.contains(e.relatedTarget)) close(false); });
      box.append(grid);
      swatch.setAttribute("aria-expanded", "true");
      document.addEventListener("pointerdown", outside, true);
      (cells.find((c) => c.tabIndex === 0)).focus();
    };
    swatch.addEventListener("click", open);
    box.append(swatch);
    return box;
  }

  // The icon swatch beside the colour swatch: opens a grid of the icons the integration sent, drawn with ha-icon.
  _iconPicker(i, tile, choices) {
    const current = choices.icons.find((c) => c.name === tile.icon);
    const label = current ? current.name : "default";
    const draw = (c) => { const el = document.createElement("ha-icon"); el.setAttribute("icon", c.icon); return el; };
    const swatch = this._el("button", {
      type: "button", class: current ? "swatch icon" : "swatch icon none", title: `Icon: ${label}`,
      "aria-label": `Icon: ${label}. Choose an icon`, "aria-haspopup": "dialog", "aria-expanded": "false",
    });
    if (current) swatch.append(draw(current));
    const box = this._el("span", { class: "picker" });
    let grid = null;
    const close = (focus = true) => {
      if (!grid) return;
      grid.remove(); grid = null; swatch.setAttribute("aria-expanded", "false");
      document.removeEventListener("pointerdown", outside, true);
      if (focus) swatch.focus();
    };
    const outside = (e) => {
      if (!box.isConnected || !e.composedPath().includes(box)) close(false);
    };
    const choose = (value) => {
      tile.icon = value;
      close(false);
      const position = this._drafts[i].tiles.indexOf(tile);
      this._changed(i);
      const again = this.shadowRoot.querySelectorAll(".swatch.icon")[position];
      if (again) again.focus();
    };
    const open = () => {
      if (grid) { close(); return; }
      const cells = choices.icons.map((c) => this._el("button", {
        type: "button", class: "cell icon", role: "radio", title: c.name, "aria-label": c.name,
        "aria-checked": String(c.name === tile.icon), tabIndex: c.name === tile.icon ? 0 : -1,
        onclick: () => choose(c.name),
      }, draw(c)));
      if (!cells.some((c) => c.tabIndex === 0)) cells[0].tabIndex = 0;
      const clear = this._el("button", { type: "button", class: "clear", textContent: "Clear", title: "Back to the default icon",
        onclick: () => choose(null) });
      grid = this._el("div", { class: "grid icon-grid", role: "dialog", "aria-label": "Tile icon" },
        this._el("div", { class: "cells", role: "radiogroup", "aria-label": "Tile icon" }, cells), clear);
      grid.addEventListener("keydown", (e) => {
        const focused = this.shadowRoot.activeElement;
        const at = cells.indexOf(focused);
        const step = { ArrowRight: 1, ArrowLeft: -1, ArrowDown: 6, ArrowUp: -6 }[e.key];
        const land = (target) => { // the arrow keys reach Clear too, so it can be chosen without the mouse
          e.preventDefault();
          if (target !== clear) { cells.forEach((c) => { c.tabIndex = -1; }); target.tabIndex = 0; }
          target.focus();
        };
        if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); close(); }
        else if (step && at >= 0) {
          if (at + step >= cells.length && step > 0) land(clear);
          else land(cells[Math.max(0, at + step)]);
        } else if (step && focused === clear) {
          if (step < 0) land(cells.find((c) => c.getAttribute("aria-checked") === "true") || cells[cells.length - 1]);
          else e.preventDefault();
        }
      });
      grid.addEventListener("focusout", (e) => { if (grid && e.relatedTarget && !grid.contains(e.relatedTarget)) close(false); });
      box.append(grid);
      swatch.setAttribute("aria-expanded", "true");
      document.addEventListener("pointerdown", outside, true);
      (cells.find((c) => c.tabIndex === 0)).focus();
    };
    swatch.addEventListener("click", open);
    box.append(swatch);
    return box; // the name is the swatch's hover text and label, as for the colour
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
