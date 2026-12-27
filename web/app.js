"use strict";
const $ = (id) => document.getElementById(id);
let doc = null,
  tab = "ask",
  busy = false,
  models = {},
  rows = [];
function node(tag, text, cls) {
  const el = document.createElement(tag);
  if (text !== null) el.textContent = text;
  if (cls) el.className = cls;
  return el;
}
function button(text, fn, cls = "link") {
  const b = node("button", text, cls);
  b.type = "button";
  b.onclick = fn;
  return b;
}
function notice(message = "", pending = false) {
  $("notice").hidden = !message;
  $("notice").className = pending ? "busy" : "";
  $("notice").textContent = message;
}
function lock(value) {
  busy = value;
  document.querySelectorAll("button,select,textarea,input").forEach((el) => {
    if (!el.closest("dialog")) el.disabled = value;
  });
  $("run").disabled = value || !doc;
  $("course").disabled = value || !doc?.courses.length;
  $("view").hidden = !doc;
  $("ai").disabled = value || !models.chat;
  $("method").options[0].disabled = !models.embed;
}
async function api(url, data) {
  const options =
    data === undefined
      ? {}
      : {
          method: "POST",
          headers: {
            "X-ExamGuard": "local",
            "Content-Type":
              data instanceof File ? "application/pdf" : "application/json",
          },
          body: data instanceof File ? data : JSON.stringify(data),
        };
  const response = await fetch(url, options);
  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw Error(
      typeof error.detail === "string"
        ? error.detail
        : "Request failed. Check your input and the local app.",
    );
  }
  return response.json();
}
function updateModels(m) {
  models = m;
  $("ai").checked = m.chat;
  $("method").value = m.embed ? "hybrid" : "bm25";
  $("health").classList.toggle("off", !m.chat || !m.embed);
  $("health").lastElementChild.textContent = m.chat
    ? m.embed
      ? "Models ready"
      : "Qwen ready"
    : "Search only";
  $("modelnote").textContent =
    m.chat && m.embed
      ? ""
      : "Start Ollama and install the missing models, then click the status above to recheck.";
}
function setDoc(d) {
  doc = d;
  $("name").textContent = d?.name || "Choose a document";
  $("meta").textContent = d
    ? (d.demo ? "R2012 archive · " : "") +
      d.pages +
      " pages · " +
      d.chunks +
      " passages"
    : "Text PDF · up to 20 MB";
  $("reset").hidden = !!d?.demo;
  $("course").replaceChildren(
    new Option(d?.courses.length ? "All courses" : "Whole document", ""),
  );
  for (const c of d?.courses || []) $("course").add(new Option(c, c));
  switchTab(tab);
  if (d?.empty.length)
    notice(
      d.empty.length +
        " page(s) had little or no readable text. Scanned pages need OCR.",
    );
  if (!d)
    notice(
      "Open a text PDF or run python setup_demo.py to install the sample.",
    );
}
async function change(fn, message) {
  if (busy) return;
  lock(true);
  notice(message, true);
  try {
    await fn();
  } catch (e) {
    notice(e.message);
  } finally {
    lock(false);
  }
}
$("health").onclick = () =>
  change(async () => {
    const state = await api("/state");
    updateModels(state.models);
    if (!doc || state.document?.id !== doc.id) setDoc(state.document);
    else {
      clearResults();
      notice();
    }
  }, "Checking local models…");
$("open").onclick = () => $("file").click();
$("file").onchange = () => {
  const file = $("file").files[0];
  if (!file) return;
  $("file").value = "";
  change(
    async () =>
      setDoc(await api("/upload?name=" + encodeURIComponent(file.name), file)),
    "Reading pages on this device…",
  );
};
$("reset").onclick = () =>
  change(async () => setDoc(await api("/demo", {})), "Opening the sample…");
function view(n) {
  n = Math.max(1, Math.min(doc.pages, Math.trunc(n) || 1));
  $("num").value = n;
  $("num").max = doc.pages;
  $("total").textContent = "of " + doc.pages;
  $("prev").disabled = n === 1;
  $("next").disabled = n === doc.pages;
  $("paper").src = "/page/" + doc.id + "/" + n;
  if (!$("reader").open) $("reader").showModal();
  $("reader").scrollTop = 0;
}
$("view").onclick = () => view(1);
$("num").onchange = () => view(+$("num").value);
$("prev").onclick = () => view(+$("num").value - 1);
$("next").onclick = () => view(+$("num").value + 1);
$("close").onclick = () => $("reader").close();
function clearResults() {
  rows = [];
  $("out").replaceChildren();
  $("starter").hidden = false;
  notice();
}
function switchTab(t) {
  tab = t;
  clearResults();
  const ask = t === "ask";
  $("ask").classList.toggle("active", ask);
  $("audit").classList.toggle("active", !ask);
  $("kicker").textContent = ask ? "SYLLABUS ASSISTANT" : "FACULTY REVIEW";
  $("title").textContent = ask ? "Ask your syllabus" : "Audit an exam paper";
  $("subtitle").textContent = ask
    ? "Check a topic, course requirement or assessment rule against the source."
    : "Paste one question per line. Review topic matches and draft replacements for flagged questions.";
  $("editor").classList.toggle("tall", !ask);
  $("input").value = "";
  $("input").maxLength = ask ? 900 : 27000;
  $("input").placeholder = ask
    ? doc?.demo
      ? "Which module covers ACID properties in DBMS?"
      : "Ask a question about the PDF…"
    : "One exam question per line…";
  $("input").setAttribute("aria-label", ask ? "Question" : "Exam questions");
  $("run").replaceChildren(
    document.createTextNode(ask ? "Ask question " : "Audit paper "),
    node("span", ask ? "↑" : "→"),
  );
  $("hint").textContent = ask ? "Ctrl + Enter to ask" : "Up to 30 questions";
  $("startTitle").textContent = ask
    ? "Try a question"
    : "How to read the results";
  $("example").hidden = ask || !doc?.demo;
  const items = $("suggestions");
  items.replaceChildren();
  if (ask) {
    const questions = doc?.demo
      ? [
          "Which module covers ACID properties in DBMS?",
          "Which graph traversals are named in Data Structures?",
          "Which MongoDB sharding keys are required?",
        ]
      : [
          "What course objectives are listed?",
          "How many credits are required?",
          "What are the assessment rules?",
        ];
    for (const q of questions) {
      const b = button(
        q,
        () => {
          $("input").value = q;
          $("input").focus();
        },
        "suggestion",
      );
      b.append(node("span", "↗︎"));
      items.append(b);
    }
    if (doc?.demo && $("course").value)
      items.replaceChildren(
        node(
          "p",
          "Search is limited to the selected course. Choose All courses to explore other subjects.",
        ),
      );
  } else {
    items.append(
      node(
        "p",
        "A topic match means the wording is supported. Review the cited passage before approving the question. Unverified means the search found insufficient evidence.",
      ),
    );
    items.append(
      node(
        "small",
        "Matching uses retrieval. Qwen is used for replacement drafts when enabled.",
      ),
    );
  }
}
$("ask").onclick = () => {
  if (tab !== "ask") switchTab("ask");
};
$("audit").onclick = () => {
  if (tab !== "audit") switchTab("audit");
};
$("example").onclick = () => {
  $("course").value = doc.courses.find((c) => c.startsWith("CEC404"));
  $("input").value = [
    "Explain ACID properties.",
    "Explain the Rabin Karp algorithm.",
    "Explain normalization and blockchain.",
    "Explain MongoDB sharding.",
  ].join("\n");
  $("input").focus();
};
for (const id of ["method", "ai", "course"])
  $(id).onchange = () => {
    const text = $("input").value;
    switchTab(tab);
    $("input").value = text;
  };
function evidence(h) {
  const el = node("section", null, "sourceCard"),
    r = node("div", null, "row");
  r.append(
    node("small", h.course),
    button("Page " + h.page + " ↗︎", () => view(h.page)),
  );
  el.append(r, node("p", h.text));
  return el;
}
function request(action, question, focus = "") {
  return api("/run/" + action, {
    question,
    focus,
    course: $("course").value,
    method: $("method").value,
    ai: $("ai").checked,
    id: doc.id,
  });
}
function renderAnswer(result) {
  const out = $("out"),
    box = node("section", null, "answer"),
    r = node("div", null, "row");
  r.append(
    node(
      "h2",
      {
        answered: "Answer",
        unverified: "Unverified",
        search: "Passage search",
      }[result.status],
    ),
    node("small", result.model + " · " + result.seconds + " s"),
  );
  box.append(r, node("p", result.answer));
  out.append(box);
  if (result.sources.length) {
    out.append(node("h2", "Source passages"), ...result.sources.map(evidence));
  } else if (result.candidates[0]?.coverage > 0) {
    out.append(
      node("h2", "Closest passage · insufficient evidence"),
      evidence(result.candidates[0]),
    );
  }
}
function download() {
  const clean = (value) => {
    let s = String(value ?? "");
    if (/^\s*[=+@-]/.test(s)) s = "'" + s;
    return '"' + s.replaceAll('"', '""') + '"';
  };
  const all = [
    [
      "Source",
      "Course filter",
      "Question",
      "Status",
      "Matching course",
      "Page",
      "Evidence",
      "Replacement draft",
      "Draft page",
      "Draft evidence",
    ],
  ];
  for (const r of rows)
    all.push([
      doc.name,
      $("course").value,
      r.question,
      r.status,
      r.source?.course,
      r.source?.page,
      r.source?.text,
      r.draft?.question,
      r.draft?.source.page,
      r.draft?.quote,
    ]);
  const blob = new Blob(
    ["\uFEFF" + all.map((r) => r.map(clean).join(",")).join("\r\n")],
    { type: "text/csv;charset=utf-8" },
  );
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = "ExamGuard-review.csv";
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 2000);
}
function showAudit() {
  const out = $("out"),
    head = node("div", null, "row");
  const count = rows.filter((r) => r.status === "Topic match").length;
  head.append(
    node("h2", count + " of " + rows.length + " topic matches"),
    button("Export CSV ↓", download),
  );
  out.append(head);
  rows.forEach((r, i) => {
    const c = node("section", null, "card"),
      line = node("div", null, "row"),
      ok = r.status === "Topic match";
    line.append(
      node("small", "Question " + (i + 1)),
      node("span", r.status, ok ? "tag" : "tag flag"),
    );
    c.append(line, node("p", r.question));
    if (r.source) c.append(evidence(r.source));
    else
      c.append(
        node("small", "No supporting passage identified. Check manually."),
      );
    if (!ok && $("ai").checked) {
      const section = node("div", null, "correct"),
        row = node("div", null, "row"),
        focus = node("input", null),
        draft = node("div", null);
      focus.placeholder = "Choose a listed topic";
      focus.maxLength = 120;
      focus.id = "focus" + i;
      const label = node("label", "Replacement topic");
      label.htmlFor = focus.id;
      const make = button(
        "Draft question",
        async () => {
          if (busy) return;
          if (!focus.value.trim()) {
            focus.focus();
            return;
          }
          lock(true);
          draft.replaceChildren(
            node("p", "Checking topic and drafting locally…"),
          );
          delete r.draft;
          try {
            r.draft = await request("correct", r.question, focus.value);
            const d = r.draft;
            draft.replaceChildren(
              node("p", d.question),
              node("small", "Draft for faculty review · included in CSV"),
              evidence({ ...d.source, text: d.quote }),
            );
          } catch (e) {
            draft.replaceChildren(node("p", e.message));
          } finally {
            lock(false);
          }
        },
        "primary",
      );
      focus.oninput = () => {
        delete r.draft;
        draft.replaceChildren();
      };
      row.append(focus, make);
      section.append(label, row, draft);
      c.append(section);
    }
    out.append(c);
  });
}
$("input").onkeydown = (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key === "Enter")
    $("editor").requestSubmit();
};
$("input").oninput = clearResults;
$("editor").onsubmit = (e) => {
  e.preventDefault();
  if (busy || !doc) return;
  const q = $("input").value.trim();
  clearResults();
  if (!q) return;
  const lines = q
    .split(/\r?\n/)
    .map((x) => x.trim())
    .filter(Boolean);
  if (
    tab === "audit" &&
    (lines.length > 30 || lines.some((x) => x.length > 900))
  )
    return notice(
      "Limit the paper to 30 questions of up to 900 characters each.",
    );
  $("starter").hidden = true;
  change(async () => {
    if (tab === "ask") renderAnswer(await request("ask", q));
    else {
      for (const line of lines) {
        notice(
          "Checking question " +
            (rows.length + 1) +
            " of " +
            lines.length +
            "…",
          true,
        );
        rows.push(await request("audit", line));
      }
      showAudit();
    }
    notice();
  }, "Searching this PDF locally… The first run builds the index.");
};
$("health").click();
