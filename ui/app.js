/* Script Transcriber – user interface. Calls Python through pywebview (desktop) or /api/* (devserver). */
"use strict";

const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const DEV = new URLSearchParams(location.search).has("dev");

function api(name, ...args) {
  if (!DEV && window.pywebview && window.pywebview.api) return window.pywebview.api[name](...args);
  return fetch("/api/" + name, { method: "POST", body: JSON.stringify(args) }).then(r => r.json());
}

const state = {
  desktop: false,
  files: { video: null, subs: null, template: null },
  out: "", outAuto: true,
  presets: [], preset: null, stamp: 0, dirty: false, conflict: false,
  names: [], history: [],
  keys: { claude: "", gemini: "" }, envKeys: { claude: false, gemini: false },
  models: { claude: [], gemini: [] },
  cur: { currency: "USD", rate: 1.08 },
  lang: "en", langs: ["en"],
};
const PROVIDER = {
  claude: { name: "Claude", env: "ANTHROPIC_API_KEY" },
  gemini: { name: "Gemini", env: "GOOGLE_API_KEY" },
};
const P = () => state.preset; // the open preset

/* ---------- translations ---------- */
const LOCALES = { en: "en-US", de: "de-DE", sk: "sk-SK", cs: "cs-CZ", hu: "hu-HU", it: "it-IT" };
const locale = () => LOCALES[state.lang] || "en-US";
function t(key, vars = {}) {
  let s = (I18N[state.lang] || I18N.en)[key];
  if (s === undefined) s = I18N.en[key];
  if (s === undefined) return key;
  if (typeof s === "object") {
    const n = vars.n ?? 0;
    const form = new Intl.PluralRules(locale()).select(n);
    s = s[form] ?? s.other;
  }
  return s.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? vars[k] : m));
}
function plural(key, n) {
  const s = (I18N[state.lang] || I18N.en)[key] || I18N.en[key];
  const form = new Intl.PluralRules(locale()).select(n);
  return ((s && (s[form] ?? s.other)) || key).replace("{n}", fmtInt(n));
}
function applyI18n() {
  document.documentElement.lang = state.lang;
  $$("[data-i18n]").forEach(el => (el.innerHTML = t(el.dataset.i18n)));
  $$("[data-i18n-ph]").forEach(el => (el.placeholder = t(el.dataset.i18nPh)));
  $$("[data-i18n-title]").forEach(el => (el.title = t(el.dataset.i18nTitle)));
  $$("[data-empty-key]").forEach(el => (el.dataset.empty = t(el.dataset.emptyKey)));
  $("#general-text").textContent = t("general_text");
  ["#ui-lang", "#ui-lang-2"].forEach(sel => {
    const s = $(sel);
    if (!s.options.length) state.langs.forEach(l => s.append(new Option(LANG_NAMES[l] || l, l)));
    s.value = state.lang;
  });
  $$("[data-toggle]").forEach(b => (b.textContent = t($("#" + b.dataset.toggle).type === "password" ? "show" : "hide")));
}

/* ---------- languages of the preset ---------- */
function langName(code, capital = true) {
  let n = code;
  try { n = new Intl.DisplayNames([locale()], { type: "language" }).of(code) || code; } catch (e) { /* old browser */ }
  return capital ? n.charAt(0).toLocaleUpperCase(locale()) + n.slice(1) : n;
}
function fillLangs(sel, codes, value) {
  const el = $(sel);
  el.innerHTML = "";
  codes.map(c => [c, langName(c)]).sort((a, b) => a[1].localeCompare(b[1], locale()))
    .forEach(([c, n]) => el.append(new Option(n, c)));
  el.value = value;
}
function renderLangSelects() {
  const p = P();
  fillLangs("#source_lang", state.sourceLangs, p ? p.source_lang : "en");
  fillLangs("#target_lang", state.langs, p ? p.target_lang : state.lang);
  renderMode();
}
function renderMode() {
  const src = $("#source_lang").value, dst = $("#target_lang").value, same = src === dst;
  const el = $("#mode-note");
  el.textContent = t(same ? "mode_same" : "mode_translate", { src: langName(src, false), dst: langName(dst, false) });
  el.classList.toggle("translate", !same);
}
async function changeTarget() {
  const p = P(), old = p.target_lang, now = $("#target_lang").value;
  p.target_lang = now;
  // a series prompt that is still the sample of the old language follows the new language
  const oldDefault = await api("default_series_prompt", old);
  if ($("#series_prompt").value.trim() === oldDefault.trim()) $("#series_prompt").value = await api("default_series_prompt", now);
  renderMode(); markDirty(); updateReady();
}

/* ---------- money and numbers ---------- */
const toCur = usd => (state.cur.currency === "EUR" ? usd / state.cur.rate : usd);
function num(x, digits) {
  return new Intl.NumberFormat(locale(), { minimumFractionDigits: digits, maximumFractionDigits: digits, useGrouping: false }).format(Number(x || 0));
}
const fmtInt = n => new Intl.NumberFormat(locale()).format(n);
const money = (x, cur = state.cur.currency) =>
  `${new Intl.NumberFormat(locale(), { minimumFractionDigits: 2, maximumFractionDigits: 2 }).format(Number(x || 0))} ${cur}`;
const fmtDate = iso => { const d = new Date(iso); return isNaN(d) ? iso : d.toLocaleDateString(locale()); };
const short = x => (x < 1 ? num(x, 1) : num(x, 0));
function range(loUsd, hiUsd) {
  const lo = short(toCur(loUsd)), hi = short(toCur(hiUsd)), c = state.cur.currency;
  return lo === hi ? `≈ ${lo} ${c}` : `${lo}–${hi} ${c}`;
}

/* ---------- helpers ---------- */
function toast(msg) {
  const t = $("#toast");
  t.textContent = msg; t.hidden = false;
  clearTimeout(toast._t); toast._t = setTimeout(() => (t.hidden = true), 2800);
}
const fmtSize = b => b > 1e9 ? num(b / 1e9, 1) + " GB" : b > 1e6 ? num(b / 1e6, 0) + " MB" : Math.max(1, Math.round(b / 1e3)) + " kB";
const fmtTime = s => { s = Math.floor(s); const m = Math.floor(s / 60); return `${m}:${String(s % 60).padStart(2, "0")}`; };
const sep = p => (p.includes("\\") ? "\\" : "/");
function dirOf(p) { const i = Math.max(p.lastIndexOf("/"), p.lastIndexOf("\\")); return i >= 0 ? p.slice(0, i) : ""; }
const safe = s => (s || "").trim().replace(/[\\/:*?"<>|]+/g, "").replace(/\s+/g, "_");
const modelLabel = (prov, id) => ((state.models[prov] || []).find(m => m.id === id) || {}).label || id;

/* ---------- in-window dialogs (the same on Windows and Mac) ---------- */
function ask({ title, text = "", value = null, ok = t("ok"), danger = false, check = null, langs = null }) {
  return new Promise(resolve => {
    $("#ask-title").textContent = title;
    $("#ask-text").textContent = text; $("#ask-text").hidden = !text;
    const inp = $("#ask-input");
    inp.hidden = value === null; inp.value = value || "";
    $("#ask-check-wrap").hidden = !check;
    $("#ask-langs").hidden = !langs;
    if (langs) { fillLangs("#ask-src", state.sourceLangs, langs.source); fillLangs("#ask-dst", state.langs, langs.target); }
    if (check) { $("#ask-check-label").textContent = check.label; $("#ask-check").checked = !!check.value; }
    $("#ask-ok").textContent = ok;
    $("#ask-ok").classList.toggle("danger", danger);
    $("#ask").hidden = false;
    setTimeout(() => (value === null ? $("#ask-ok") : inp).focus(), 30);
    const done = res => { $("#ask").hidden = true; $("#ask-form").onsubmit = null; $("#ask-cancel").onclick = null; resolve(res); };
    $("#ask-form").onsubmit = e => {
      e.preventDefault();
      if (value !== null && !inp.value.trim()) return inp.focus();
      if (langs) return done({ value: inp.value.trim(), source: $("#ask-src").value, target: $("#ask-dst").value });
      done(value === null ? (check ? { ok: true, check: $("#ask-check").checked } : true)
        : (check ? { value: inp.value.trim(), check: $("#ask-check").checked } : inp.value.trim()));
    };
    $("#ask-cancel").onclick = () => done(null);
  });
}
const askPath = title => ask({ title, text: t("browser_path"), value: "", ok: t("continue") });

/* ---------- files ---------- */
function fileDetail(kind, f) {
  if (kind === "video") return f.duration ? fmtTime(f.duration) : "";
  if (kind === "subs") return f.cues ? plural("cues", f.cues) : plural("untimed", f.lines || 0);
  return "";
}
const fileError = e => (e === "missing" ? t("file_missing") : e);
function renderFile(kind) {
  const row = $(`.file-row[data-kind="${kind}"]`);
  const f = state.files[kind];
  const nameEl = $(".file-name", row);
  row.classList.toggle("ok", !!f && !f.error);
  row.classList.toggle("err", !!f && !!f.error);
  if (!f) { nameEl.textContent = nameEl.dataset.empty; nameEl.title = ""; }
  else {
    nameEl.textContent = kind === "template" ? `${t("custom_template")}${f.orig ? " (" + f.orig + ")" : ""}` : f.name;
    nameEl.title = f.path;
    if (f.error) nameEl.textContent += " – " + fileError(f.error);
    else if (kind !== "template") {
      const d = document.createElement("span");
      d.className = "detail";
      d.textContent = [f.size ? fmtSize(f.size) : "", fileDetail(kind, f)].filter(Boolean).join(" · ");
      nameEl.append(d);
    }
  }
  if (kind === "template") $("#tpl-reset").hidden = !f;
  updateOut(); updateReady();
}

async function pick(kind) {
  let info;
  if (state.desktop) info = await api("pick_file", kind);
  else {
    const p = await askPath(t("pick_title"));
    if (!p) return;
    info = await api("file_info", p, kind);
  }
  if (!info) return;
  if (info.error) return toast(fileError(info.error));
  if (kind === "names") {
    const known = new Set(state.names.map(r => (r.orig || "").trim().toLowerCase()));
    let added = 0;
    (info.rows || []).forEach(r => { if (!known.has(r.orig.toLowerCase())) { state.names.push(r); added++; } });
    renderNames(); toast(plural("names_added", added)); markDirty();
    return;
  }
  if (kind === "template") {
    const r = await api("set_template", P().id, info.path);
    state.stamp = r.stamp;
    state.files.template = r.info ? { ...r.info, orig: info.name } : null;
    renderFile("template");
    toast(t("template_saved"));
    return;
  }
  state.files[kind] = info;
  renderFile(kind);
}

function suggestedName() {
  const series = safe($("#series").value) || "script";
  const s = $("#season").value.trim(), e = $("#episode").value.trim();
  return `${series}${s ? "_S" + s.padStart(2, "0") : ""}${e ? "E" + e.padStart(2, "0") : ""}.docx`;
}
function updateOut() {
  const v = state.files.video;
  if (state.outAuto && v && !v.error) {
    const d = dirOf(v.path);
    state.out = d ? d + sep(v.path) + suggestedName() : suggestedName();
  }
  const el = $("#out-name");
  el.textContent = state.out || el.dataset.empty;
  el.title = state.out;
}
async function pickOut() {
  let p;
  if (state.desktop) p = await api("pick_save", suggestedName());
  else p = await ask({ title: t("save_as"), text: t("docx_path"), value: state.out, ok: t("save") });
  if (!p) return;
  if (!/\.docx$/i.test(p)) p += ".docx";
  state.out = p; state.outAuto = false; updateOut(); updateReady();
}

/* ---------- names ---------- */
function renderNames() {
  const list = $("#names-list");
  list.innerHTML = "";
  state.names.forEach((r, i) => {
    const row = document.createElement("div");
    row.className = "name-row";
    row.innerHTML = `<input data-f="orig"><span class="arrow">→</span>
      <input data-f="new"><input data-f="note"><button class="del">×</button>`;
    $("[data-f=orig]", row).placeholder = t("placeholder_orig");
    $("[data-f=new]", row).placeholder = t("placeholder_new");
    $("[data-f=note]", row).placeholder = t("placeholder_note");
    $(".del", row).title = t("remove");
    $$("input", row).forEach(inp => {
      inp.value = r[inp.dataset.f] || "";
      inp.addEventListener("input", () => { r[inp.dataset.f] = inp.value; countNames(); markDirty(); });
    });
    $(".del", row).onclick = () => { state.names.splice(i, 1); renderNames(); markDirty(); };
    list.append(row);
  });
  countNames();
}
function countNames() {
  $("#names-count").textContent = state.names.filter(r => (r.orig || "").trim() && (r.new || "").trim()).length;
}

/* ---------- history ---------- */
function renderHistory() {
  const h = state.history || [];
  $("#history-count").textContent = h.length;
  const tb = $("#history-table tbody");
  tb.innerHTML = "";
  let total = 0;
  [...h].reverse().forEach(e => {
    const amount = e.currency === state.cur.currency ? e.amount : toCur(e.usd || 0);
    total += amount;
    const tr = document.createElement("tr");
    const d = new Date(e.date);
    const ep = [e.season ? "S" + e.season : "", e.episode ? "E" + e.episode : ""].join("");
    const st = e.status === "done" ? "" : e.status === "cancelled" ? t("h_cancelled") : t("h_error");
    tr.innerHTML = "<td></td><td></td><td></td><td class=num></td><td class=num></td>";
    const c = tr.children;
    c[0].textContent = isNaN(d) ? e.date : d.toLocaleDateString(locale()) + " " + d.toLocaleTimeString(locale(), { hour: "2-digit", minute: "2-digit" });
    c[1].textContent = [ep, e.title].filter(Boolean).join(" · ") + st;
    c[1].title = e.file || "";
    c[2].textContent = modelLabel(e.provider, e.model);
    c[3].textContent = e.minutes ? fmtTime(e.minutes * 60) : "";
    c[4].textContent = money(amount);
    c[4].title = e.currency === "EUR" ? t("cost_usd", { usd: num(e.usd, 3), rate: num(e.rate, 4) }) : `${num(e.usd, 3)} USD`;
    if (e.status !== "done") tr.className = "muted";
    tb.append(tr);
  });
  $("#history-total").textContent = money(total);
  $("#history-table").hidden = !h.length;
  $("#history-empty").hidden = !!h.length;
}

/* ---------- preset: loading, saving, sync ---------- */
async function applyPreset(p) {
  state.preset = p;
  state.stamp = p.stamp;
  state.dirty = false;
  clearTimeout(saveTimer);
  setConflict(false);
  $("#series").value = p.series || ""; $("#season").value = p.season || ""; $("#version").value = p.version || "";
  $("#series_prompt").value = p.series_prompt || "";
  $("#context").value = p.context || "";
  state.names = p.names || [];
  state.history = p.history || [];
  $("#frame_every").value = p.frame_every; renderFrameLabel();
  renderLangSelects();
  state.files.template = p.template ? await api("file_info", p.template, "template") : null;
  if (state.files.template && state.files.template.error) state.files.template = null;
  renderPresetSelect();
  renderNames(); renderHistory(); renderFile("template");
  renderProvider();
  setSaveState("saved");
}

function renderPresetSelect() {
  const sel = $("#preset-select");
  sel.innerHTML = "";
  state.presets.forEach(p => {
    const o = document.createElement("option");
    o.value = p.id; o.textContent = p.name;
    sel.append(o);
  });
  if (P()) sel.value = P().id;
  $("#settings-preset-name").textContent = P() ? P().name : "";
}

function collectPreset() {
  const p = P();
  return {
    id: p.id, name: p.name,
    series: $("#series").value, season: $("#season").value, version: $("#version").value,
    provider: p.provider, model_claude: p.model_claude, model_gemini: p.model_gemini,
    effort: p.effort, frame_every: Number($("#frame_every").value),
    source_lang: $("#source_lang").value, target_lang: $("#target_lang").value,
    series_prompt: $("#series_prompt").value, names: state.names, context: $("#context").value,
    template: state.files.template ? state.files.template.path : "",
  };
}

function setSaveState(s) {
  const el = $("#save-state");
  el.className = "save-state " + s;
  el.dataset.s = s;
  el.textContent = ["saved", "saving", "dirty", "conflict"].includes(s) ? t(s) : "";
}

let saveTimer;
function markDirty() {
  if (!P()) return;
  state.dirty = true;
  setSaveState(state.conflict ? "conflict" : "dirty");
  clearTimeout(saveTimer);
  if (!state.conflict) saveTimer = setTimeout(saveNow, 700);
}
async function saveNow(force = false) {
  clearTimeout(saveTimer);
  if (!P() || (!state.dirty && !force)) return true;
  if (state.conflict && !force) return false;
  setSaveState("saving");
  const r = await api("save_preset", collectPreset(), state.stamp, force);
  if (r.conflict) { setConflict(true); return false; }
  if (!r.ok) { toast(r.error || t("save_failed")); setSaveState("dirty"); return false; }
  state.stamp = r.stamp;
  state.dirty = false;
  setSaveState("saved");
  return true;
}
function setConflict(on) {
  state.conflict = on;
  $("#conflict-banner").hidden = !on;
  if (on) setSaveState("conflict");
}

/* When the window regains focus, check whether another computer changed the preset. */
let checking = false;
async function checkExternal() {
  if (!P() || checking || !$("#run").hidden) return;
  checking = true;
  try {
    const r = await api("check_preset", P().id, state.stamp);
    if (JSON.stringify(r.presets) !== JSON.stringify(state.presets)) { state.presets = r.presets; renderPresetSelect(); }
    if (r.missing) {
      toast(t("preset_gone"));
      const st = await api("get_state");
      state.presets = st.presets; await applyPreset(st.preset);
    } else if (r.changed) {
      if (state.dirty) setConflict(true);
      else { await applyPreset(await api("load_preset", P().id)); toast(t("preset_updated")); }
    }
  } finally { checking = false; }
}

async function switchPreset(id) {
  if (!(await saveNow())) { $("#preset-select").value = P().id; return toast(t("resolve_first")); }
  await applyPreset(await api("select_preset", id));
  toast(t("opened", { name: P().name }));
}

async function presetAction(act) {
  $("#preset-menu").hidden = true;
  const p = P();
  if (act === "new" || act === "dup") {
    const res = await ask({ title: t(act === "new" ? "new_title" : "dup_title"),
      text: act === "new" ? t("new_text") : t("dup_text", { name: p.name }),
      value: act === "dup" ? p.name + t("copy_suffix") : "", ok: t("create"),
      langs: act === "new" ? { source: p.source_lang || "en", target: state.lang } : null });
    if (!res) return;
    const name = typeof res === "string" ? res : res.value;
    if (!(await saveNow())) return toast(t("resolve_first"));
    const r = await api("new_preset", name, act === "dup" ? p.id : "", res.source || "", res.target || "");
    if (!r.ok) return toast(r.error);
    state.presets = r.presets; await applyPreset(r.preset); toast(t("created", { name }));
  } else if (act === "rename") {
    const name = await ask({ title: t("rename_title"), value: p.name, ok: t("rename_btn") });
    if (!name) return;
    const r = await api("rename_preset", p.id, name);
    if (!r.ok) return toast(r.error);
    p.name = name; state.presets = r.presets; state.stamp = r.stamp; renderPresetSelect();
  } else if (act === "delete") {
    const ok = await ask({ title: t("delete_title"), text: t("delete_text", { name: p.name }), ok: t("delete_btn"), danger: true });
    if (!ok) return;
    const r = await api("delete_preset", p.id);
    state.presets = r.presets; await applyPreset(r.preset); toast(t("deleted"));
  } else if (act === "export") {
    await saveNow();
    let target = "";
    if (!state.desktop) { target = await askPath(t("export_title")); if (!target) return; }
    const r = await api("export_preset", p.id, target);
    if (r.ok) toast(t("exported", { path: r.path }));
  } else if (act === "import") {
    let src = "";
    if (!state.desktop) { src = await askPath(t("import_title")); if (!src) return; }
    if (!(await saveNow())) return toast(t("resolve_first"));
    const r = await api("import_preset", src);
    if (r.error) return toast(r.error);
    if (r.ok) { state.presets = r.presets; await applyPreset(r.preset); toast(t("imported", { name: P().name })); }
  }
}

/* ---------- settings ---------- */
function renderFrameLabel() { $("#frame-label").innerHTML = t("frame_label", { n: num($("#frame_every").value, 1).replace(/[.,]0$/, "") }); }
function setEffort(v) {
  P().effort = v;
  $$("#effort button").forEach(b => b.classList.toggle("on", b.dataset.v === v));
}
function updateKeyBanner() {
  const prov = P().provider, key = state.keys[prov].trim(), env = state.envKeys[prov];
  $("#key-banner").hidden = !!(key || env);
  $("#banner-text").textContent = t("missing_key", { ai: PROVIDER[prov].name });
  ["claude", "gemini"].forEach(pv => {
    const k = state.keys[pv].trim();
    $("#hint_" + pv).textContent = state.envKeys[pv] && !k ? t("key_env", { env: PROVIDER[pv].env })
      : t("key_hint_" + pv) + " " + t("key_local");
  });
}

function renderProvider() {
  const p = P(), prov = p.provider === "gemini" ? "gemini" : "claude";
  p.provider = prov;
  $$("#provider button").forEach(b => b.classList.toggle("on", b.dataset.v === prov));
  $("#frame-field").hidden = prov !== "claude";
  setEffort(["medium", "high", "xhigh"].includes(p.effort) ? p.effort : "high");
  const list = $("#model-list");
  list.innerHTML = "";
  const models = state.models[prov] || [];
  const key = "model_" + prov;
  if (!models.some(m => m.id === p[key])) p[key] = models[0] ? models[0].id : "";
  let later = "";
  models.forEach(m => {
    const e = m.estimate45 || {};
    const row = document.createElement("label");
    row.className = "model-opt" + (m.id === p[key] ? " on" : "");
    row.innerHTML = `<input type="radio" name="model"><span><b></b> <span class="note"></span></span><span class="price"></span>`;
    $("input", row).checked = m.id === p[key];
    $("b", row).textContent = m.label;
    $(".note", row).textContent = "– " + t("note_" + m.id.replace(/[.-]/g, "_"));
    $(".price", row).textContent = e.low != null ? range(e.low, e.high) : "";
    if (e.later_low != null) {
      const sm = document.createElement("small");
      sm.textContent = `${t("later_from", { date: fmtDate(e.later_from) })}: ${range(e.later_low, e.later_high)}`;
      $(".price", row).append(sm);
      later = " " + t("price_later", { model: m.label, date: fmtDate(e.later_from) });
    }
    row.onclick = () => { p[key] = m.id; renderProvider(); updateReady(); markDirty(); };
    list.append(row);
  });
  $("#price-note").textContent = t(prov === "claude" ? "price_claude" : "price_gemini") + later;
  $("#settings-label").textContent = modelLabel(prov, p[key]) || t("settings");
  updateKeyBanner();
}

function renderCurrency() {
  const c = state.cur;
  $$("#currency button").forEach(b => b.classList.toggle("on", b.dataset.v === c.currency));
  $("#rate_mode").value = c.rate_mode;
  $("#rate-box").hidden = c.currency !== "EUR";
  $("#rate-manual-wrap").hidden = c.rate_mode !== "manual";
  if (document.activeElement !== $("#rate_manual")) $("#rate_manual").value = num(c.rate_manual, 4);
  const source = c.rate_source === "ECB" ? t("src_ecb", { date: c.rate_date ? fmtDate(c.rate_date) : "?" })
    : c.rate_source === "manual" ? t("src_manual") : t("src_fallback");
  $("#rate-note").textContent = c.currency === "USD" ? t("rate_usd_note")
    : t("rate_eur_note", { rate: num(c.rate, 4), source });
}
function rerenderMoney() { renderCurrency(); renderProvider(); renderHistory(); updateReady(); }
async function setCurrency(changes) {
  state.cur = await api("save_local", changes);
  rerenderMoney();
  if (changes.rate_mode === "auto") setTimeout(async () => { state.cur = await api("currency"); rerenderMoney(); }, 2500);
}

function renderPresetsDir(dir, isDefault) {
  state.dir = { dir, isDefault };
  $("#presets-dir").textContent = dir + (isDefault ? "  " + t("dir_local") : "");
  $("#presets-dir").title = dir;
  $("#default-presets-dir").hidden = isDefault;
}
async function changePresetsDir(path) {
  if (path === null || path === undefined) return;
  const ok = await ask({ title: t("dir_title"),
    text: path ? t("dir_new", { path }) : t("dir_to_local"),
    ok: t("change"), check: { label: t("dir_copy"), value: true } });
  if (!ok) return;
  if (!(await saveNow())) return toast(t("resolve_first"));
  const st = await api("set_presets_dir", path, ok.check);
  if (!st.ok) return toast(st.error);
  state.presets = st.presets; state.general = st.general_prompt;
  renderPresetsDir(st.presets_dir, st.presets_dir_default);
  await applyPreset(st.preset);
  toast(st.copied ? plural("copied", st.copied) : t("dir_changed"));
}

/* ---------- estimate + readiness ---------- */
function updateReady() {
  const v = state.files.video, s = state.files.subs;
  const ok = v && !v.error && s && !s.error && state.out;
  $("#start").disabled = !ok;
  const est = $("#estimate");
  if (!v || v.error || !P()) { est.textContent = t("choose_files"); return; }
  const dur = v.duration || 0;
  const every = Number($("#frame_every").value) || 2;
  const frames = Math.round(dur / every);
  const prov = P().provider, model = P()["model_" + prov], chunk = prov === "gemini" ? 300 : 150;
  const what = prov === "claude" ? plural("frames", frames) : t("whole_video");
  const myTick = (updateReady.n = (updateReady.n || 0) + 1);
  api("estimate", prov, model, dur / 60, every).then(e => {
    if (myTick !== updateReady.n) return;
    const mode = t($("#source_lang").value === $("#target_lang").value ? "est_same" : "est_translate");
    est.innerHTML = t("estimate", { dur: fmtTime(dur), what: what + " · " + mode, chunks: plural("chunks", Math.ceil(dur / chunk)),
      model: modelLabel(prov, model), price: e ? range(e.low, e.high) : "?" })
      + (s && !s.error ? "" : t("subs_missing"));
  });
}

/* ---------- transcription ---------- */
let poll, logCount = 0;
async function start() {
  if (!(await saveNow())) return toast(t("resolve_first"));
  const p = collectPreset();
  Object.assign(p, {
    video: state.files.video.path, subs: state.files.subs.path, out: state.out,
    episode: $("#episode").value, title: $("#title").value, title_local: $("#title_local").value,
  });
  const r = await api("start", p);
  if (!r.ok) return toast(r.error);
  logCount = 0;
  $("#run-log").textContent = "";
  $("#run-title").textContent = t("run_title");
  $("#run-stage").textContent = t("preparing");
  $("#run-stage").className = "muted";
  $("#run-result").hidden = true; $("#run-cost").hidden = true;
  $("#run-warnings").innerHTML = "";
  ["#run-open", "#run-reveal", "#run-close"].forEach(s => ($(s).hidden = true));
  $("#run-cancel").hidden = false; $("#run-cancel").disabled = false;
  $("#run-bar").style.width = "0%";
  $("#run").hidden = false;
  poll = setInterval(tick, 700);
}

function showCost(c, done) {
  if (!c || !c.requests) return;
  $("#run-cost").hidden = false;
  $("#cost-label").textContent = t(done ? "cost_done" : "cost_partial");
  $("#cost-amount").textContent = money(c.amount, c.currency);
  const parts = [];
  if (c.currency !== "USD") parts.push(t("cost_usd", { usd: num(c.usd, 2), rate: num(c.rate, 4) }));
  if (c.estimate && done) parts.push(t("cost_est", { lo: short(c.estimate.low), hi: short(c.estimate.high), cur: c.currency }));
  const tin = c.input + c.cache_read + c.cache_write, tout = c.output + c.thinking;
  parts.push(plural("requests", c.requests));
  parts.push(t("tokens", { inp: num(tin / 1e6, 2), out: fmtInt(Math.round(tout / 1e3)) }));
  if (c.unknown_models && c.unknown_models.length) parts.push(t("unknown_price", { list: c.unknown_models.join(", ") }));
  $("#cost-detail").textContent = parts.join(" · ");
}

async function tick() {
  const j = await api("status", logCount);
  logCount = j.log_total;
  if (j.log.length) {
    const pre = $("#run-log");
    pre.textContent += j.log.join("\n") + "\n";
    pre.scrollTop = pre.scrollHeight;
  }
  $("#run-time").textContent = fmtTime(j.elapsed);
  $("#run-bar").style.width = Math.max(2, j.progress * 100) + "%";
  if (j.running) { $("#run-stage").textContent = j.stage; return; }
  clearInterval(poll);
  $("#run-cancel").hidden = true;
  $("#run-close").hidden = false;
  showCost(j.cost, j.done);
  if (j.done) {
    $("#run-title").innerHTML = '<span class="done-mark">✓</span> ';
    $("#run-title").append(t("done_title"));
    $("#run-stage").textContent = t("done_stage");
    $("#run-open").hidden = false; $("#run-reveal").hidden = false;
    $("#run-open").dataset.path = j.output;
    $("#run-result").hidden = !j.warnings.length;
    $("#run-warnings").innerHTML = "";
    j.warnings.forEach(w => { const d = document.createElement("div"); d.textContent = w; $("#run-warnings").append(d); });
  } else {
    const cancelled = j.state === "cancelled";
    $("#run-title").textContent = t(cancelled ? "cancelled_title" : "failed_title");
    $("#run-stage").textContent = j.error;
    $("#run-stage").className = cancelled ? "muted" : "error-text";
    $("#run-log-wrap").open = !cancelled;
  }
  state.history = await api("history", P().id);
  renderHistory();
}

/* ---------- language ---------- */
function renderAll() {
  applyI18n();
  setSaveState($("#save-state").dataset.s || "saved");
  ["video", "subs", "template"].forEach(renderFile);
  renderNames(); renderHistory(); renderProvider(); renderCurrency(); renderFrameLabel();
  if (P()) renderLangSelects();
  if (state.dir) renderPresetsDir(state.dir.dir, state.dir.isDefault);
  updateReady();
}
async function setLang(lang) {
  if (!LOCALES[lang]) lang = "en";
  if (!(await saveNow())) return toast(t("resolve_first"));
  const r = await api("set_ui_lang", lang);
  state.lang = r.ui_lang; state.general = r.general_prompt;
  state.presets = r.presets;
  if (r.preset && P() && r.preset.id === P().id && r.preset.stamp !== state.stamp) await applyPreset(r.preset);
  renderPresetSelect();
  renderAll();
}
function systemLang() {
  for (const l of navigator.languages || [navigator.language || ""]) {
    const code = (l || "").slice(0, 2).toLowerCase();
    if (state.langs.includes(code)) return code;
  }
  return "en";
}

/* ---------- start-up ---------- */
function showSettingsTab(tab) {
  $$("#settings-tabs button").forEach(b => b.classList.toggle("on", b.dataset.v === tab));
  $$(".settings-panel").forEach(p => (p.hidden = p.dataset.spanel !== tab));
}

async function init() {
  const s = await api("get_state");
  state.desktop = !!s.desktop;
  state.models = s.models; state.envKeys = s.env_keys; state.keys = s.keys;
  state.cur = s.currency; state.presets = s.presets; state.general = s.general_prompt;
  state.langs = s.langs || ["en"];
  state.sourceLangs = s.source_langs || state.langs;
  state.lang = s.ui_lang || systemLang();
  applyI18n();
  if (!s.ui_lang) {
    const r = await api("set_ui_lang", state.lang);
    Object.assign(s, { general_prompt: r.general_prompt, presets: r.presets, preset: r.preset });
    state.general = r.general_prompt; state.presets = r.presets;
  }
  $("#app-version").textContent = "v" + s.version;
  $("#key_claude").value = s.keys.claude; $("#key_gemini").value = s.keys.gemini;
  renderPresetsDir(s.presets_dir, s.presets_dir_default);
  renderCurrency();
  await applyPreset(s.preset);
  ["video", "subs"].forEach(renderFile);

  $$("[data-pick]").forEach(b => (b.onclick = () => pick(b.dataset.pick)));
  $("#tpl-reset").onclick = async () => {
    const r = await api("set_template", P().id, "");
    state.stamp = r.stamp; state.files.template = null; renderFile("template");
  };
  $("#pick-out").onclick = pickOut;
  $("#add-name").onclick = () => { state.names.push({ orig: "", new: "", note: "" }); renderNames(); $$("#names-list .name-row input[data-f=orig]").pop().focus(); };
  $("#import-names").onclick = () => pick("names");
  $$(".tab").forEach(t => (t.onclick = () => {
    $$(".tab").forEach(x => x.classList.toggle("active", x === t));
    $$(".tab-panel").forEach(p => (p.hidden = p.dataset.panel !== t.dataset.tab));
  }));
  ["series", "season", "version", "series_prompt", "context"].forEach(id =>
    $("#" + id).addEventListener("input", () => { markDirty(); updateOut(); updateReady(); }));
  $("#episode").addEventListener("input", () => { updateOut(); updateReady(); });
  $("#source_lang").onchange = () => { P().source_lang = $("#source_lang").value; renderMode(); markDirty(); updateReady(); };
  $("#target_lang").onchange = changeTarget;
  $("#reset-series").onclick = async () => {
    if ($("#series_prompt").value.trim() && !(await ask({ title: t("series_reset_title"), text: t("series_reset_text"), ok: t("replace") }))) return;
    $("#series_prompt").value = await api("default_series_prompt", $("#target_lang").value); markDirty();
  };

  // language
  ["#ui-lang", "#ui-lang-2"].forEach(sel => ($(sel).onchange = e => setLang(e.target.value)));

  // presets
  $("#preset-select").onchange = e => switchPreset(e.target.value);
  $("#preset-menu-btn").onclick = e => { e.stopPropagation(); $("#preset-menu").hidden = !$("#preset-menu").hidden; };
  document.addEventListener("click", e => { if (!e.target.closest("#preset-menu")) $("#preset-menu").hidden = true; });
  $$("#preset-menu button").forEach(b => (b.onclick = () => presetAction(b.dataset.act)));
  $("#conflict-load").onclick = async () => { await applyPreset(await api("load_preset", P().id)); toast(t("preset_updated")); };
  $("#conflict-keep").onclick = async () => { setConflict(false); state.dirty = true; if (await saveNow(true)) toast(t("saved")); };
  window.addEventListener("focus", checkExternal);
  document.addEventListener("visibilitychange", () => { if (!document.hidden) checkExternal(); });
  setInterval(checkExternal, 30000);

  // settings
  const openSettings = (tab = "preset") => { showSettingsTab(tab); $("#settings").hidden = false; };
  $("#btn-settings").onclick = () => openSettings("preset");
  $$("[data-open-settings]").forEach(b => (b.onclick = () => openSettings("shared")));
  $$("#settings-tabs button").forEach(b => (b.onclick = () => showSettingsTab(b.dataset.v)));
  $("#settings-close").onclick = () => { $("#settings").hidden = true; saveNow(); };
  $$("#provider button").forEach(b => (b.onclick = () => { P().provider = b.dataset.v; renderProvider(); updateReady(); markDirty(); }));
  $("#frame_every").addEventListener("input", () => { renderFrameLabel(); updateReady(); markDirty(); });
  $$("#effort button").forEach(b => (b.onclick = () => { setEffort(b.dataset.v); markDirty(); }));
  let keyTimer;
  $$(".api-key").forEach(inp => inp.addEventListener("input", () => {
    state.keys[inp.dataset.prov] = inp.value.trim(); updateKeyBanner();
    clearTimeout(keyTimer);
    keyTimer = setTimeout(() => api("save_local", { anthropic_key: state.keys.claude, google_key: state.keys.gemini }), 500);
  }));
  $$("[data-toggle]").forEach(b => (b.onclick = e => {
    e.preventDefault();
    const k = $("#" + b.dataset.toggle); k.type = k.type === "password" ? "text" : "password";
    b.textContent = t(k.type === "password" ? "show" : "hide");
  }));
  $$("#currency button").forEach(b => (b.onclick = () => setCurrency({ currency: b.dataset.v })));
  $("#rate_mode").onchange = e => setCurrency({ rate_mode: e.target.value });
  $("#rate_manual").addEventListener("change", e => setCurrency({ rate_manual: e.target.value }));
  $("#pick-presets-dir").onclick = async () => changePresetsDir(state.desktop ? await api("pick_presets_dir") : await askPath(t("dir_pick_title")));
  $("#default-presets-dir").onclick = () => changePresetsDir("");

  // general instructions
  const loadGeneral = async lang => {
    state.generalLang = lang;
    $("#general_prompt").value = state.generalLoaded = await api("general_prompt", lang);
  };
  const openGeneral = async () => {
    const lang = P() ? P().target_lang : state.lang;
    fillLangs("#general-lang", state.langs, lang);
    await loadGeneral(lang);
    $("#general").hidden = false;
  };
  $("#general-lang").onchange = async e => {
    if ($("#general_prompt").value !== state.generalLoaded && !(await ask({ title: t("unsaved_general"), ok: t("ok") }))) {
      e.target.value = state.generalLang; return;
    }
    await loadGeneral(e.target.value);
  };
  $("#edit-general").onclick = openGeneral;
  $("#open-general").onclick = openGeneral;
  $("#general-cancel").onclick = () => ($("#general").hidden = true);
  $("#general-reset").onclick = async () => {
    if (await ask({ title: t("general_reset_title"), text: t("general_reset_text"), ok: t("restore") }))
      $("#general_prompt").value = await api("default_general_prompt", state.generalLang);
  };
  $("#general-save").onclick = async () => {
    await api("save_general_prompt", $("#general_prompt").value, state.generalLang);
    if (state.generalLang === state.lang) state.general = $("#general_prompt").value;
    $("#general").hidden = true; toast(t("general_saved"));
  };

  // transcription
  $("#start").onclick = start;
  $("#run-cancel").onclick = async () => { $("#run-cancel").disabled = true; $("#run-stage").textContent = t("cancelling"); await api("cancel"); };
  $("#run-close").onclick = () => ($("#run").hidden = true);
  $("#run-open").onclick = () => api("open_path", $("#run-open").dataset.path, false);
  $("#run-reveal").onclick = () => api("open_path", $("#run-open").dataset.path, true);
  window.addEventListener("beforeunload", () => { if (state.dirty) saveNow(); });

  // the ECB rate downloads in the background – refresh the prices after a while
  if (state.cur.currency === "EUR" && state.cur.rate_mode === "auto") setTimeout(async () => {
    const c = await api("currency");
    if (c.rate !== state.cur.rate || c.rate_date !== state.cur.rate_date) { state.cur = c; rerenderMoney(); }
  }, 4000);
}

if (DEV || (window.pywebview && window.pywebview.api)) init();
else window.addEventListener("pywebviewready", init);
