const $ = id => document.getElementById(id), form = $("form");
let items = [];

async function api(path, body) {
  const r = await fetch("/api/" + path, body && { method: "POST", headers: { "X-Keep": "1" }, body: JSON.stringify(body) });
  if (!r.ok) { alert("Could not reach Keep. Is its window still open?"); throw new Error(path); }
  return r.json();
}
function clean(raw) {
  const type = SCHEMA[raw.type] ? raw.type : "link";
  const item = { id: String(raw.id || crypto.randomUUID()), type };
  for (const [key, , input, options] of SCHEMA[type])
    item[key] = input === "checkbox" ? !!raw[key] : String(raw[key] ?? (options ? options[0] : ""));
  item.tags = [...new Set(String(raw.tags ?? "").split(",").map(t => t.trim().toLowerCase()).filter(Boolean))];
  return item;
}
async function reload() { items = (await api("items")).map(clean); render(); }
async function put(list) { await api("put", list.map(clean)); await reload(); }
async function remove(i) { if (confirm(`Delete "${i.title}"?`)) { await api("delete", { id: i.id }); await reload(); } }

// Existing tags as chips: click to add or remove one. Typing narrows the list.
function tagPicker(input) {
  const all = [...new Set(items.flatMap(i => i.tags))].sort();
  const box = el("div", { className: "chips" });
  const draw = () => {
    const parts = input.value.split(",").map(t => t.trim().toLowerCase());
    const last = parts[parts.length - 1];
    const typing = last && !all.includes(last) ? last : "";
    const chosen = parts.filter(t => t && t !== typing);
    box.replaceChildren(...all.filter(t => chosen.includes(t) || t.includes(typing)).map(t => {
      const chip = button("#" + t, () => {
        const next = chosen.includes(t) ? chosen.filter(x => x !== t) : [...chosen, t];
        input.value = next.join(", ") + (next.length ? ", " : "");
        draw();
        input.focus();
      }, "chip");
      chip.setAttribute("aria-pressed", chosen.includes(t));
      return chip;
    }));
  };
  input.autocomplete = "off";
  input.addEventListener("input", draw);
  draw();
  return box;
}

function openForm(raw) {
  const item = clean(raw);
  const fields = SCHEMA[item.type].map(([key, label, type = "text", options]) => {
    const input = type === "textarea" ? el("textarea", { rows: 3 }) : type === "select"
      ? el("select", {}, ...options.map(o => el("option", { textContent: o }))) : el("input", { type });
    input.name = key;
    if (type === "checkbox") { input.checked = item[key]; return el("label", {}, input, " " + label); }
    input.value = key === "tags" ? item.tags.join(", ") : item[key];
    if (key === "title") input.required = true;
    if (key === "university") input.setAttribute("list", "unis");
    if (key === "tags") return el("div", {}, el("label", {}, label, input), tagPicker(input));
    return el("label", {}, label, input);
  });
  form.replaceChildren(...fields, el("button", { className: "red", value: "save", textContent: "Save" }), " ",
    el("button", { value: "cancel", formNoValidate: true, textContent: "Cancel" }));
  form.onsubmit = e => {
    if (e.submitter.value !== "save") return;
    const values = { id: item.id, type: item.type };
    for (const [key, , type] of SCHEMA[item.type]) values[key] = type === "checkbox" ? form.elements[key].checked : form.elements[key].value;
    put([values]);
  };
  $("dialog").showModal();
}

function render() {
  const hash = location.hash.slice(1) || "home";
  document.querySelectorAll("nav a").forEach(a => a.classList.toggle("on", a.hash === "#" + (hash.startsWith("tag-") ? "tags" : hash)));
  const names = [...new Set(items.map(uniOf).filter(Boolean))].sort();
  $("unis").replaceChildren(...names.map(value => el("option", { value })));
  const q = $("search").value.toLowerCase().trim();
  const of = type => items.filter(i => i.type === type);
  const tags = [...new Set(items.flatMap(i => i.tags))].sort();
  const tagged = t => cards(t, items.filter(i => i.tags.includes(t)));
  let parts;
  if (q) parts = [cards("Search results", items.filter(i => Object.values(i).join(" ").toLowerCase().includes(q)))];
  else if (hash === "about") parts = [about()];
  else if (hash === "professors") parts = [table("professor", "Professors", of("professor"))];
  else if (hash === "programs") parts = [table("program", "Programs", of("program"))];
  else if (hash === "universities") parts = [button("Add university", () => openForm({ type: "university" }), "red"),
    paged("Universities", names, part => el("div", {}, ...part.map(n => cards(n, items.filter(i => uniOf(i) === n)))))];
  else if (hash === "tags") parts = [tagIndex(tags, items)];
  else if (hash.startsWith("tag-")) parts = [tagged(decodeURIComponent(hash.slice(4)))];
  else if (hash === "important") parts = [cards("Important", items.filter(i => i.important), true)];
  else parts = [el("div", { className: "split" }, cards("Latest bookmarks", of("link"), true), reminders(items))];
  $("page").replaceChildren(...parts);
}

// The "Save to Keep" button opens this page with #save=[address, title].
function checkClip() {
  if (!location.hash.startsWith("#save=")) return render();
  try {
    const [url, title] = JSON.parse(decodeURIComponent(location.hash.slice(6)));
    history.replaceState(null, "", "#home");
    render();
    openForm(items.find(i => i.url === url) || { url, title });
  } catch { location.hash = "home"; }
}

$("add").onsubmit = async e => {
  e.preventDefault();
  let text = $("link").value.trim();
  if (text.startsWith("www.")) text = "https://" + text;
  const url = isWeb(text) ? text : "";
  $("link").value = "";
  openForm(items.find(i => url && i.url === url) || { url, title: (url && await api("title", { url })) || text });
};
$("export").onclick = () => el("a", { download: "keep-backup.json",
  href: URL.createObjectURL(new Blob([JSON.stringify({ version: 2, items }, null, 2)])) }).click();
$("import").onchange = async e => {
  try {
    const data = JSON.parse(await e.target.files[0].text());
    if (confirm(`Import ${data.items.length} items? Matching items will be replaced.`)) await put(data.items);
  } catch { alert("Could not import that file."); }
  e.target.value = "";
};
$("clip").href = `javascript:void(window.open('${location.origin}/#save='+encodeURIComponent(JSON.stringify([location.href,document.title]))))`;
$("clip").onclick = e => { e.preventDefault(); alert("Drag this button to your bookmarks bar."); };
const firstPage = () => Object.keys(pages).forEach(k => delete pages[k]);
$("search").oninput = () => { firstPage(); render(); };
$("data").onclick = () => $("dataBox").showModal();
addEventListener("hashchange", () => { $("search").value = ""; firstPage(); checkClip(); });
$("date").textContent = new Date().toDateString();
reload().then(checkClip);

function about() {
  const where = el("code", { textContent: "…" });
  api("info").then(info => where.textContent = info.data);
  const steps = (...list) => el("ol", {}, ...list.map(textContent => el("li", { textContent })));
  return el("section", {}, el("img", { src: "/logo.svg", width: 96, height: 96, alt: "The Daily Keep logo" }),
    el("h2", { textContent: "Install" }),
    steps("Install Python 3 from python.org.", "Unzip the app.", "Double-click setup.pyw and follow the setup screens.", "Open The Daily Keep from its icon."),
    el("h2", { textContent: "Your data" }), el("p", {}, "Saved on this computer in: ", where),
    el("p", { textContent: "Backups are in the backups folder beside it. The newest 10 are kept. The file is plain text and is not encrypted." }),
    el("p", { textContent: "Nothing is synced or uploaded. When you add a link, Keep visits that site to read its title." }),
    el("h2", { textContent: "Stop the app" }),
    button("Quit The Daily Keep", async () => { await api("quit", {}); document.body.textContent = "The Daily Keep has stopped. You can close this tab."; }, "red"));
}
