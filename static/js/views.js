const el = (tag, props = {}, ...kids) => { const n = Object.assign(document.createElement(tag), props); n.append(...kids); return n; };
const uniOf = i => i.type === "university" ? i.title : i.university;
const isWeb = u => /^https?:\/\//i.test(u);
const titleNode = i => isWeb(i.url) ? el("a", { href: i.url, target: "_blank", rel: "noreferrer", textContent: i.title }) : document.createTextNode(i.title);
const button = (textContent, onclick, className = "plain") => el("button", { type: "button", textContent, onclick, className });
const actions = i => [button(i.important ? "★" : "☆", () => put([{ ...i, important: !i.important }])),
  button("Edit", () => openForm(i)), button("Delete", () => remove(i)),
  ...(i.email ? [button("Copy email", () => navigator.clipboard.writeText(i.email))] : [])];

const PER_PAGE = 20;
const pages = {};
// Draws 20 entries at a time, with Previous and Next when there are more.
function paged(key, list, draw) {
  const box = el("div");
  const show = () => {
    const last = Math.max(0, Math.ceil(list.length / PER_PAGE) - 1);
    const n = pages[key] = Math.min(pages[key] || 0, last);
    const go = step => () => { pages[key] = n + step; show(); box.scrollIntoView({ block: "nearest" }); };
    const prev = button("‹ Previous", go(-1), ""), next = button("Next ›", go(1), "");
    prev.disabled = n === 0; next.disabled = n === last;
    box.replaceChildren(draw(list.slice(n * PER_PAGE, (n + 1) * PER_PAGE), n),
      ...(last ? [el("p", {}, prev, ` Page ${n + 1} of ${last + 1} `, next)] : []));
  };
  show();
  return box;
}

function card(i, lead) {
  return el("article", { className: lead ? "lead" : "" },
    el("div", {}, ...i.tags.map(t => el("a", { className: "tag", href: "#tag-" + encodeURIComponent(t), textContent: t.toUpperCase() }))),
    el("h3", {}, titleNode(i)),
    el("p", { textContent: i.note }),
    el("div", { className: "meta", textContent: [i.type !== "link" && i.type, uniOf(i), i.address, i.status].filter(Boolean).join(" · ") }),
    ...actions(i));
}
function cards(name, list, lead) {
  return el("section", {}, el("h2", { textContent: name }), paged(name, list, (part, page) => el("div", { className: "grid" },
    ...(part.length ? part.map((i, n) => card(i, lead && !page && !n)) : [el("p", { textContent: "Nothing here yet." })]))));
}
const COLUMNS = {
  professor: [["title", "Name"], ["university", "University"], ["email", "Email"], ["interests", "Research interests"], ["rating", "Fit"], ["status", "Status"], ["emailed", "Emailed"], ["followup", "Follow up"]],
  program: [["title", "Name"], ["university", "University"], ["degree", "Degree"], ["deadline", "Deadline"], ["feeAmount", "Fee"], ["funding", "Funding"], ["english", "English"], ["status", "Status"], ["checklist", "Checklist"]]
};
const FILTERS = { professor: ["status", "university", "rating"], program: ["status", "university", "degree"] };
const views = {}; // sort and filter choices, kept while the page is open
const done = i => CHECKS.filter(k => i[k]).length;
const valueOf = (i, key) => key === "checklist" ? `${done(i)}/${CHECKS.length}` : i[key];

// Empty values always go last; status follows its workflow order.
function compare(type, key, dir) {
  const options = key === "status" && SCHEMA[type].find(f => f[0] === key)[3];
  return (a, b) => {
    const x = String(valueOf(a, key)), y = String(valueOf(b, key));
    if (!x || !y) return !x - !y;
    return dir * (options ? options.indexOf(x) - options.indexOf(y) : x.localeCompare(y, undefined, { numeric: true }));
  };
}

function downloadCsv(type, list) {
  const fields = SCHEMA[type];
  // The leading apostrophe stops spreadsheets from running a cell as a formula.
  const cell = v => `"${String(v).replace(/^[=+\-@]/, "'$&").replace(/"/g, '""')}"`;
  const rows = [fields.map(f => f[1]), ...list.map(i => fields.map(([key, , input]) =>
    input === "checkbox" ? (i[key] ? "Yes" : "No") : key === "tags" ? i.tags.join(", ") : i[key]))];
  const blob = new Blob(["\ufeff" + rows.map(r => r.map(cell).join(",")).join("\r\n")], { type: "text/csv" });
  el("a", { href: URL.createObjectURL(blob), download: `${type}s.csv` }).click();
}

function table(type, name, list) {
  const view = views[type] ||= { sort: "", dir: 1, filters: {} };
  const redraw = () => { pages[name] = 0; render(); };
  const filters = FILTERS[type].map(key => {
    const [, label] = COLUMNS[type].find(c => c[0] === key);
    const values = [...new Set(list.map(i => i[key]).filter(Boolean))].sort();
    if (!values.includes(view.filters[key])) delete view.filters[key];
    const select = el("select", { onchange: () => { view.filters[key] = select.value; redraw(); } },
      el("option", { value: "", textContent: "All" }), ...values.map(v => el("option", { value: v, textContent: v })));
    select.value = view.filters[key] || "";
    return el("label", {}, label + " ", select);
  });
  let shown = list.filter(i => FILTERS[type].every(k => !view.filters[k] || i[k] === view.filters[k]));
  if (view.sort) shown = [...shown].sort(compare(type, view.sort, view.dir));

  const head = () => el("tr", {}, ...COLUMNS[type].map(([key, label]) => el("th", {},
    button(label + (view.sort === key ? (view.dir > 0 ? " ▲" : " ▼") : ""), () => {
      view.dir = view.sort === key ? -view.dir : 1; view.sort = key; redraw();
    }, "sort"))), el("th"));
  const draw = part => el("div", { className: "scroll" }, el("table", {}, head(), ...part.map(i => el("tr", {},
    ...COLUMNS[type].map(([key]) => el("td", {}, key === "title" ? titleNode(i) : String(valueOf(i, key)))),
    el("td", {}, ...actions(i))))));
  return el("section", {}, el("h2", { textContent: name }),
    el("div", { className: "tools" }, button("Add " + type, () => openForm({ type }), "red"), ...filters,
      button("Export CSV", () => downloadCsv(type, shown), "")),
    paged(name, shown, draw));
}
function reminders(items) {
  const today = Date.parse(new Date().toLocaleDateString("en-CA"));
  const list = items.flatMap(i => {
    if (i.type === "program" && i.deadline && !["Submitted", "Decision"].includes(i.status)) return [[i.deadline, "Deadline", i]];
    if (i.type === "professor" && i.followup && !["Replied", "Closed"].includes(i.status)) return [[i.followup, "Follow up", i]];
    return [];
  }).sort((a, b) => a[0].localeCompare(b[0]));
  return el("aside", {}, el("h2", { textContent: "Coming up" }), list.length ? paged("Coming up", list, part => el("div", {}, ...part.map(([date, kind, i]) => {
    const days = Math.round((Date.parse(date) - today) / 864e5);
    const when = days < 0 ? `${-days} days overdue` : days === 0 ? "Today" : `${days} days left`;
    return el("div", { className: "due" }, el("div", { className: days < 0 ? "late" : "", textContent: when }),
      button(`${kind}: ${i.title}`, () => openForm(i)), el("small", { textContent: [i.university, date].filter(Boolean).join(" · ") }));
  }))) : el("p", { textContent: "No deadlines or follow-ups yet." }));
}
function tagIndex(tags, items) {
  return el("section", {}, el("h2", { textContent: "Tags" }), tags.length ? paged("Tags", tags, part => el("div", { className: "grid" },
    ...part.map(t => el("a", { className: "tile", href: "#tag-" + encodeURIComponent(t) },
      el("b", { textContent: "#" + t }), el("small", { textContent: ` ${items.filter(i => i.tags.includes(t)).length} items` }))))) 
    : el("p", { textContent: "No tags yet." }));
}
