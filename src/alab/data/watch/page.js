"use strict";

const REFRESH_MS = 3000;
const STAGES = {
  planning: "Planning",
  preparing: "Preparing the input",
  waiting: "Waiting in the queue",
  running: "Job running",
  ended: "Job ended, outputs not collected yet",
  analysing: "Reading the results",
  cancelled: "Job cancelled",
  judged: "Verdict given, report not written yet",
  reviewing: "Waiting for the review",
  finished: "Finished",
  dropped: "Dropped",
};
// Who has the task at each stage, when it is not the agent named in its plan.
const HOLDER_OF_STAGE = { waiting: "cluster", running: "cluster", reviewing: "research-agent" };
// Who does each step, by the colour of their part on the website.
const ROLES = { pi: "pi", cluster: "tools", agent: "agent", "research-agent": "agent" };
// The task list in groups, in this order; each stage belongs to one. Closed groups start folded.
const GROUPS = [
  ["Jobs on the cluster", ["waiting", "running", "ended"]],
  ["Reading the results", ["analysing"]],
  ["Report and review", ["judged", "reviewing"]],
  ["Planning and preparing", ["planning", "preparing"]],
  ["Finished", ["finished"], "closed"],
  ["Stopped", ["cancelled", "dropped"], "closed"],
];
// What each recorded action means, in words; an action not named here shows as recorded.
const ACTIONS = {
  task: "Opened the task",
  attempt: "Started the attempt",
  source: "Saved data from a source",
  prepare: "Prepared input from a structure",
  record: "Recorded a file the agent wrote",
  add: "Added a saved file",
  "copy-inputs": "Copied the earlier attempt's input",
  "use-output": "Put a collected output in place",
  "use-remote": "Set an output to copy on the cluster",
  correct: "Corrected the change or its reason",
  estimate: "Saved the estimate",
  preview: "Checked the job before sending",
  submit: "Sent the job",
  "remote-read": "Read a file on the cluster",
  "tool-run": "Ran a helper tool",
  "potcar-info": "Read the POTCAR headers",
  cancel: "Cancelled the job",
  collect: "Collected the outputs",
  usage: "Recorded what the job used",
  result: "Saved the key numbers",
  outcome: "Recorded the verdict",
};
const ACTIONS_SHOWN = 12;
// A long table of key numbers shows this many rows; the rest fold away.
const NUMBERS_SHOWN = 8;
const SOURCES_SHOWN = 3;
const MARKS = { done: "✓", now: "●", failed: "✕", later: "" };
const AGO_UNITS = [["year", 31536000], ["month", 2592000], ["week", 604800], ["day", 86400], ["hour", 3600], ["minute", 60]];

const main = document.getElementById("main");
const connection = document.getElementById("connection");
const opened = new Set();
const fileTexts = new Map();
const relative = new Intl.RelativeTimeFormat([], { numeric: "auto" });
let chosenAttempt = null;
let lastShown = "";

// Everything from a file reaches the page as text, never as HTML.
function el(tag, attributes = {}, ...children) {
  const node = document.createElement(tag);
  for (const [name, value] of Object.entries(attributes)) {
    if (name === "onclick") node.addEventListener("click", value);
    else if (value !== null) node.setAttribute(name, value);
  }
  node.append(...children.flat(Infinity).filter((child) => child !== null && child !== undefined && child !== false && child !== ""));
  return node;
}

// Puts a page in place; like el, it skips what is empty and opens lists.
const show = (...children) => main.replaceChildren(...children.flat(Infinity).filter(Boolean));

const when = (time) => new Date(time).toLocaleString([], { dateStyle: "medium", timeStyle: "short" });

const clock = (time) => new Date(time).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });

function ago(time) {
  const seconds = (new Date(time) - Date.now()) / 1000;
  const [unit, length] = AGO_UNITS.find(([, length]) => Math.abs(seconds) >= length) ?? [];
  return unit ? relative.format(Math.round(seconds / length), unit) : "just now";
}

const agoSpan = (time) => el("span", { title: when(time) }, ago(time));

function duration(seconds) {
  if (seconds < 60) return `${Math.round(seconds)} s`;
  const minutes = Math.round(seconds / 60);
  return minutes < 60 ? `${minutes} min` : `${Math.floor(minutes / 60)} h ${minutes % 60} min`;
}

function size(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  return bytes < 1048576 ? `${Math.round(bytes / 1024)} KB` : `${(bytes / 1048576).toFixed(1)} MB`;
}

const plural = (count, word) => `${count} ${word}${count === 1 ? "" : "s"}`;

// Bold, code and links of a note, in order; links show their text only.
function inline(text) {
  return text.split(/(`[^`]+`|\*\*[^*]+\*\*|\[[^\]]+\]\([^)]+\))/).map((part) => {
    if (/^`.+`$/.test(part)) return el("code", {}, part.slice(1, -1));
    if (/^\*\*.+\*\*$/.test(part)) return el("strong", {}, part.slice(2, -2));
    const link = part.match(/^\[([^\]]+)\]\([^)]+\)$/);
    return link ? link[1] : part;
  });
}

function table(lines) {
  const rows = lines
    .filter((line) => !/^\|[\s:|-]+\|?$/.test(line))
    .map((line) => line.replace(/^\||\|$/g, "").split(/(?<!\\)\|/));
  const cells = (row, tag) => el("tr", {}, row.map((cell) => el(tag, {}, inline(cell.trim()))));
  const body = rows.map((row, index) => cells(row, index ? "td" : "th"));
  return el("div", { class: "table" }, el("table", {}, body));
}

// The small part of Markdown the notes use: headings, lists, tables, code blocks, paragraphs.
function markdown(text) {
  const lines = text.replace(/<!--[\s\S]*?-->/g, "").split("\n");
  const shown = [];
  let index = 0;
  const take = (test) => {
    const start = index;
    while (index < lines.length && test(lines[index])) index += 1;
    return lines.slice(start, index);
  };
  while (index < lines.length) {
    const line = lines[index];
    if (!line.trim()) index += 1;
    else if (line.startsWith("```")) {
      index += 1;
      shown.push(el("pre", {}, take((next) => !next.startsWith("```")).join("\n")));
      index += 1;
    } else if (line.startsWith("|")) shown.push(table(take((next) => next.startsWith("|"))));
    else if (/^#+ /.test(line)) {
      shown.push(el(line.startsWith("### ") ? "h4" : "h3", {}, inline(line.replace(/^#+ /, ""))));
      index += 1;
    } else if (/^\s*([-*]|\d+[.)]) /.test(line)) shown.push(list(take((next) => next.trim() && !/^[#|]/.test(next))));
    else shown.push(el("p", {}, inline(take((next) => next.trim() && !/^([#|]|```|\s*[-*] )/.test(next)).join(" ") || lines[index++])));
  }
  return el("div", { class: "note" }, shown);
}

function list(lines) {
  const items = [];
  for (const line of lines) {
    const item = line.match(/^\s*([-*]|\d+[.)]) (.*)$/);
    if (item) items.push(/\d/.test(item[1]) ? `${item[1]} ${item[2]}` : item[2]);
    else items[items.length - 1] += ` ${line.trim()}`;
  }
  return el("ul", {}, items.map((item) => el("li", {}, inline(item))));
}

// A section that stays open when the page refreshes.
function fold(key, title, content) {
  const node = el("details", {}, el("summary", {}, title));
  const fill = () => node.childElementCount === 1 && node.append(content());
  if (opened.has(key)) {
    node.open = true;
    fill();
  }
  node.addEventListener("toggle", () => {
    if (node.open) opened.add(key);
    else opened.delete(key);
    if (node.open) fill();
  });
  return node;
}

function note(view, name, title) {
  return view.notes[name] ? fold(`${view.task}/${name}`, title, () => markdown(view.notes[name])) : null;
}

function file(view, attempt, kind, entry) {
  const copies = entry.copies > 1 ? `, the same in ${entry.copies} folders` : "";
  const key = `${view.task}/${attempt.number}/${kind}/${entry.path}`;
  const details = entry.bytes === undefined ? "" : ` (${size(entry.bytes)}${copies})`;
  return fold(key, `${entry.path}${details}`, () => {
    const body = el("pre", {}, fileTexts.get(key) ?? "Loading…");
    const query = new URLSearchParams({ attempt: attempt.number, kind, path: entry.path });
    ask(`/api/tasks/${encodeURIComponent(view.task)}/file?${query}`)
      .then((shown) => shown.text + (shown.cut ? `\n… cut: the file has ${size(shown.bytes)}` : ""))
      .catch((error) => error.message)
      .then((text) => {
        fileTexts.set(key, text);
        body.textContent = text;
      });
    return body;
  });
}

// All of an attempt's input or output files under one fold, one file of each name first,
// so a scan of many folders still reads at a glance.
function files(view, attempt, kind, title) {
  const all = attempt[kind];
  if (!all.length) return null;
  const first = all.filter((entry, index) => all.findIndex((one) => one.name === entry.name) === index);
  const rest = all.filter((entry) => !first.includes(entry));
  const show = (entries) => entries.map((entry) => file(view, attempt, kind, entry));
  const key = `${view.task}/${attempt.number}/${kind}`;
  const more = rest.length ? fold(`${key}/more`, `${plural(rest.length, "more file")} with the same names`, () => el("div", {}, show(rest))) : null;
  return fold(key, `${title} (${all.length})`, () => el("div", {}, show(first), more));
}

const line = (...children) => el("p", {}, children);
const soft = (text) => el("p", { class: "muted" }, text);
const grid = (head, rows) => el("div", { class: "table" }, el("table", {},
  el("tr", {}, head.map((name) => el("th", {}, name))), rows));

// An agent's name as people say it: dft-agent is the DFT agent, research-agent the research agent.
function agentName(id) {
  if (id === "cluster") return "Cluster";
  if (id === "pi") return "PI";
  const field = (id ?? "agent").replace(/-agent$/, "");
  return field === "agent" ? "Agent" : field.length <= 3 ? `${field.toUpperCase()} agent`
    : `${field[0].toUpperCase()}${field.slice(1)} agent`;
}

// The same name inside a sentence: "the DFT agent", "the research agent".
function agentInText(id) {
  const name = agentName(id);
  if (name === "PI" || name === "Cluster") return name === "PI" ? "the PI" : "the cluster";
  return `the ${name.replace(/^([A-Z])([a-z])/, (_, first, next) => first.toLowerCase() + next)}`;
}

const capitalised = (text) => `${text[0].toUpperCase()}${text.slice(1)}`;

// Who has the task now: the PI once it is finished, nobody once dropped.
function holder(row) {
  if (row.stage === "finished") return "pi";
  if (row.stage === "dropped") return null;
  return HOLDER_OF_STAGE[row.stage] ?? row.agent ?? "agent";
}

const who = (id, text = agentName(id)) => el("span", { class: `who ${ROLES[id] ?? "agent"}` }, text);

// A task's steps as small dots on a line: done, the one being worked on, and those to come.
function dots(row) {
  const steps = row.timeline;
  const now = steps.find((step) => step.state === "now");
  const several = steps.some((step) => step.attempt > 1);
  const label = now ? `Step ${steps.indexOf(now) + 1} of ${steps.length}: ${stepName(now, several)}`
    : row.stage === "dropped" ? `Stopped after ${plural(steps.length, "step")}` : `All ${steps.length} steps done`;
  return el("ol", { class: "progress mini", role: "img", "aria-label": label, title: label },
    steps.map((step) => el("li", { class: step.state }, el("span", { class: "pip" }))));
}

// A step by name, with its attempt when the task has had several.
const stepName = (step, several) => several && step.attempt ? `${step.name} ${step.attempt}` : step.name;

// The task's steps that one attempt shows: the task's own, and the attempt's.
const stepsOf = (view, attempt) => view.timeline.filter((step) => step.attempt === null || step.attempt === attempt.number);

// Who works on the attempt in turn, each with the steps they take: the agents' workflow.
function workflow(steps) {
  const turns = [];
  for (const step of steps) {
    const last = turns[turns.length - 1];
    if (last && last.actor === step.actor) last.steps.push(step);
    else turns.push({ actor: step.actor, steps: [step] });
  }
  return el("ol", { class: "workflow", "aria-label": "Who works on the task, in turn" }, turns.map(({ actor, steps }) => {
    const state = steps.some((step) => step.state === "now") ? " now" : steps.every((step) => step.state === "later") ? " later" : "";
    return el("li", { class: `turn${state}` }, who(actor),
      el("span", { class: "steps" }, steps.map((step) =>
        el("span", { class: `step ${step.state}` }, step.name, MARKS[step.state] ? ` ${MARKS[step.state]}` : ""))));
  }));
}

function timeLeft(end) {
  const seconds = (new Date(end) - Date.now()) / 1000;
  return seconds > 0 ? `about ${duration(seconds)} left` : `${duration(-seconds)} over the expected end`;
}

// --- The steps of a task ------------------------------------------------------------------

function orderStep(view) {
  return [
    line(`Opened ${when(view.created_at)}, for the goal above.`),
    soft("The PI's compute allowance for this order is quoted in the plan."),
  ];
}

function planStep(view) {
  if (!view.notes["plan.md"]) return null;
  return [
    line(`${capitalised(agentInText(view.agent))} wrote the plan: what counts as done, and the steps to get there.`),
    note(view, "plan.md", "Read the plan"),
  ];
}

// Each saved source once: its name, then what was asked of it (its search terms, else the
// record's name), with how often it was asked.
function sourceLines(view, attempt) {
  const counted = new Map();
  for (const source of attempt.sources) {
    const terms = Object.entries(source.terms ?? {}).map(([key, value]) => `${key} ${value}`).join(", ");
    const earlier = source.attempt === attempt.number ? "" : `saved in attempt ${source.attempt}`;
    const text = `${source.name ?? source.source}\u0000${terms || source.identifier}\u0000${earlier}`;
    counted.set(text, (counted.get(text) ?? 0) + 1);
  }
  const lines = [...counted].map(([text, count]) => {
    const [name, asked, earlier] = text.split("\u0000");
    const notes = [count > 1 ? `${count} times` : "", earlier].filter(Boolean).join(", ");
    return line("Data from ", el("strong", {}, name), `: ${asked}`, notes ? el("span", { class: "muted" }, ` (${notes})`) : null);
  });
  const rest = lines.slice(SOURCES_SHOWN);
  return [...lines.slice(0, SOURCES_SHOWN),
    rest.length ? fold(`${view.task}/${attempt.number}/sources`, plural(rest.length, "more source"), () => el("div", {}, rest)) : null];
}

// The queues the agent could choose from when it last previewed the job, its choice marked.
function queueTable(preview) {
  const head = ["Queue", "Free cores", "Idle nodes", "Waiting jobs", "Longest run"];
  const rows = preview.queues.map((row) => {
    const chosen = row.queue === preview.queue;
    const name = chosen ? el("strong", {}, `${row.queue} (chosen)`) : row.queue;
    const limit = row.run_limit_hours ? `${row.run_limit_hours} h` : "no limit";
    const cells = [name, row.free_cores, `${row.idle_nodes} of ${row.nodes}`, row.pending_jobs, limit];
    return el("tr", {}, cells.map((cell) => el("td", {}, cell)));
  });
  return grid(head, rows);
}

function resources(view, attempt) {
  const { job, preview, estimate } = attempt;
  const chosen = job ?? preview;
  if (!chosen) return [];
  const hours = estimate ? `, ${((chosen.cores * estimate.minutes) / 60).toFixed(2)} core-hours` : "";
  return [
    line(job ? "Asked for " : "Proposes ", el("strong", {}, `${chosen.cores} cores on ${chosen.queue} for at most ${duration(chosen.wall_minutes * 60)}`),
      ` (up to ${chosen.core_hours} core-hours).`),
    estimate ? line("Expected to take ", el("strong", {}, `about ${duration(estimate.minutes * 60)}${hours}`), `. Based on: ${estimate.basis}`) : null,
    ...(preview?.warnings ?? []).filter((warning) => !estimate || !warning.startsWith("no estimate"))
      .map((warning) => line(el("span", { class: "bad" }, "Warning: "), warning)),
  ];
}

function prepareStep(view, attempt) {
  const shown = [
    attempt.change && line(el("strong", {}, `Changed from attempt ${attempt.derived_from}: `), attempt.change),
    attempt.reason && line(el("strong", {}, "Why: "), attempt.reason),
    ...sourceLines(view, attempt),
    ...resources(view, attempt),
  ].filter(Boolean);
  const details = [
    files(view, attempt, "inputs", "Input files"),
    note(view, "decisions.md", "Reason for each setting"),
    attempt.preview && fold(`${view.task}/${attempt.number}/queues`, `Queues to choose from, ${when(attempt.preview.time)}`, () => queueTable(attempt.preview)),
  ].filter(Boolean);
  return shown.length || details.length ? [...shown, ...details] : null;
}

// The page's policy allows no inline styles, so the bar's width is set from here.
function bar(fraction) {
  const filled = el("span");
  filled.style.width = `${Math.min(fraction, 1) * 100}%`;
  return el("div", { class: "bar", role: "img", "aria-label": `${Math.round(fraction * 100)} percent done` }, filled);
}

function runStep(attempt) {
  const { job, usage, estimate, status, stage, expected_end: end } = attempt;
  if (!job) return null;
  const checked = status ? el("span", { class: "muted" }, ` (as of ${clock(status.checked_at)})`) : null;
  const done = status?.done != null && estimate?.steps ? status.done / estimate.steps : null;
  return [
    line(`Sent to the cluster ${when(job.time)}.`, el("span", { class: "muted" }, ` Job ${job.job_id}.`)),
    stage === "waiting" ? line(el("strong", {}, "Waiting in the queue"), checked) : null,
    stage === "running" && done === null ? line(el("strong", {}, "Running"), checked) : null,
    done !== null && !usage ? [
      line(el("strong", {}, `${status.done} of ${estimate.steps} steps done`), checked),
      bar(done),
    ] : null,
    end ? line("Should end about ", el("strong", {}, clock(end)), ", ", el("span", { "data-end": end }, timeLeft(end)), ".") : null,
    stage === "cancelled" ? line(el("strong", { class: "bad" }, "Cancelled.")) : null,
    stage === "ended" ? line("The job has ended; its outputs are not collected yet.") : null,
    usage ? line("Ran ", el("strong", {}, duration(usage.run_seconds)), ` and used ${usage.core_hours_used} core-hours`,
      estimate ? `; the estimate was ${duration(estimate.minutes * 60)}.` : ".") : null,
  ];
}

function keyNumbers(view, attempt, { values }) {
  const compared = values.some((one) => one.reference);
  const row = (one) => {
    const spread = one.uncertainty === undefined ? "" : ` ± ${one.uncertainty}`;
    const reference = one.reference ? `${one.reference.value} ${one.unit} (${one.reference.source})` : "";
    return el("tr", {}, el("td", {}, one.name), el("td", { class: "number" }, el("strong", {}, `${one.value}${spread} ${one.unit}`)),
      compared ? el("td", {}, reference) : null);
  };
  const head = ["Quantity", "Result", ...(compared ? ["Compared with"] : [])];
  const rest = values.slice(NUMBERS_SHOWN);
  return [
    grid(head, values.slice(0, NUMBERS_SHOWN).map(row)),
    rest.length ? fold(`${view.task}/${attempt.number}/numbers`, `${plural(rest.length, "more number")}`, () => grid(head, rest.map(row))) : null,
  ];
}

function checkTable(checks) {
  const verdict = (passed) => passed === null ? el("span", { class: "muted" }, "Pending")
    : el("strong", { class: passed ? "good" : "bad" }, passed ? "✓ Passed" : "✕ Failed");
  const rows = checks.map((one) => el("tr", {},
    el("td", {}, one.name), el("td", { class: "number" }, one.value === null ? "–" : `${one.value} ${one.unit ?? ""}`),
    el("td", {}, `${one.limit} ${one.unit ?? ""}`), el("td", {}, verdict(one.passed))));
  return grid(["Check", "Value", "Limit", ""], rows);
}

// The checks in one sentence, the failed ones listed, all of them a click away.
function checks(view, attempt, all) {
  if (!all.length) return [];
  const failed = all.filter((one) => one.passed === false);
  const pending = all.filter((one) => one.passed === null).length;
  const passed = all.filter((one) => one.passed).length;
  const summary = [`${passed} of ${plural(all.length, "check")} passed`,
    failed.length ? `${failed.length} failed` : "", pending ? `${pending} pending` : ""].filter(Boolean).join(", ");
  return [
    line(el("strong", { class: failed.length ? "bad" : "good" }, `${summary}.`)),
    failed.length ? checkTable(failed) : null,
    fold(`${view.task}/${attempt.number}/checks`, "All checks against the plan's limits", () => checkTable(all)),
  ];
}

function resultStep(view, attempt, latest) {
  const { estimate, result, outcome, outputs } = attempt;
  const key = `${view.task}/${attempt.number}`;
  const passed = outcome?.verdict === "passed";
  const shown = [
    outcome ? line(el("span", { class: `verdict ${passed ? "good" : "bad"}` }, passed ? "Passed" : "Failed"), ...inline(outcome.note)) : null,
    estimate?.expect ? line(el("strong", {}, "Expected: "), estimate.expect) : null,
    ...(result ? keyNumbers(view, attempt, result) : []),
    ...(result?.plots ?? []).map((plot, index) => chart(plot, `${key}/plot-${index}`)),
    ...checks(view, attempt, result?.checks ?? []),
  ].filter(Boolean);
  const details = [
    result && fold(`${key}/method`, "How it was analysed", () => el("div", {}, line(result.method),
      (result.scripts ?? []).map((path) => file(view, attempt, "scripts", { path, copies: 1 })))),
    files(view, attempt, "outputs", "Output files"),
    latest ? note(view, "report.md", "Read the report") : null,
  ].filter(Boolean);
  if (!shown.length && !details.length) return null;
  return [...shown, ...(outcome || !outputs.length ? [] : [soft("Not judged yet.")]), ...details];
}

function reviewStep(view, attempt) {
  if (attempt !== view.attempts[view.attempts.length - 1]) return [soft("The report and the review belong to the latest attempt.")];
  if (!view.notes["review.md"]) return null;
  return [line("The research agent has written its review."), note(view, "review.md", "Read the review")];
}

const STEP_CONTENT = {
  Order: (view) => orderStep(view),
  Plan: (view) => planStep(view),
  Prepare: (view, attempt) => prepareStep(view, attempt),
  Run: (view, attempt) => runStep(attempt),
  Result: (view, attempt) => resultStep(view, attempt, attempt === view.attempts[view.attempts.length - 1]),
  Review: (view, attempt) => reviewStep(view, attempt),
};
const EMPTY = { later: "Not started yet.", now: "In progress.", done: "Nothing on record.", failed: "Nothing on record." };

function timelineRows(view, attempt) {
  return stepsOf(view, attempt).flatMap((step) => {
    const content = (STEP_CONTENT[step.name](view, attempt) ?? []).flat(Infinity).filter(Boolean);
    return [
      el("dt", { class: `${ROLES[step.actor] ?? "agent"}${step.state === "later" ? " later" : ""}` },
        el("span", { class: "label" }, el("span", { class: `mark ${step.state}`, "aria-hidden": "true" }, MARKS[step.state]), step.name),
        el("span", { class: "by" }, step.name === "Order" ? "PI → research agent" : agentName(step.actor))),
      el("dd", {}, content.length ? content : soft(EMPTY[step.state])),
    ];
  });
}

// --- The task page ------------------------------------------------------------------------

// The latest actions, newest first, with a run of the same action told once with its count.
function history(entries) {
  const runs = [];
  for (const entry of entries.slice().reverse()) {
    const last = runs[runs.length - 1];
    if (last && last.action === entry.action) last.count += 1;
    else runs.push({ ...entry, count: 1 });
  }
  return el("ul", { class: "small" }, runs.slice(0, ACTIONS_SHOWN).map((run) => el("li", {},
    el("span", { class: "muted" }, `${when(run.time)} – `), ACTIONS[run.action] ?? run.action,
    run.count > 1 ? ` (${run.count} times)` : "")));
}

function statusBox(view) {
  const end = view.attempts[view.attempts.length - 1].expected_end;
  const now = holder(view);
  const parts = [
    now && !["finished", "dropped"].includes(view.stage) ? (now === "cluster" ? "on the cluster" : `with ${agentInText(now)}`) : null,
    end ? el("span", { "data-end": end }, timeLeft(end)) : null,
    view.attempts.length > 1 ? plural(view.attempts.length, "attempt") : null,
    view.core_hours_used ? `${view.core_hours_used} core-hours used` : null,
    ["last action ", agoSpan(view.updated_at)],
  ].filter(Boolean);
  const joined = parts.flatMap((part, index) => index ? [" · ", part] : [part]);
  return el("div", { class: "status" },
    el("p", {}, el("strong", {}, STAGES[view.stage]), " · ", joined),
    view.dropped ? el("p", {}, el("strong", {}, "Why it was dropped: "), ...inline(view.dropped.reason)) : null);
}

function problems(view) {
  if (!view.problems.length) return null;
  const open = view.problems.filter((problem) => !problem.followed_up).length;
  const summary = `${plural(view.problems.length, "attempt")} failed${open ? `, ${open} with no new attempt yet` : ", each followed by a new one"}.`;
  const shown = view.problems.map((problem) =>
    line(el("strong", {}, `Attempt ${problem.attempt}: `), ...inline(problem.text)));
  return el("div", { class: `callout${open ? " bad" : ""}` }, el("p", {}, el("strong", {}, summary)),
    fold(`${view.task}/problems`, "What went wrong", () => el("div", {}, shown)));
}

function attemptPicker(view, attempt, choose) {
  if (view.attempts.length < 2) return null;
  return el("div", { class: "attempts" }, "Attempt", view.attempts.map((one) =>
    el("button", { "aria-pressed": String(one === attempt), onclick: choose(one.number) },
      `${one.number}${one.outcome?.verdict === "failed" ? " ✕" : ""}`)));
}

function showTask(view) {
  const attempts = view.attempts;
  const attempt = attempts.find((one) => one.number === chosenAttempt) ?? attempts[attempts.length - 1];
  const choose = (number) => () => {
    chosenAttempt = number === attempts[attempts.length - 1].number ? null : number;
    showTask(view);
  };
  document.title = `${view.task} – ÄLab`;
  show(
    el("a", { href: "#", class: "back" }, "← All tasks"),
    el("p", { class: "kicker" }, view.agent ? agentName(view.agent) : "Task"),
    el("h1", {}, view.task),
    el("p", { class: "lede" }, view.goal),
    statusBox(view),
    problems(view),
    attemptPicker(view, attempt, choose),
    workflow(stepsOf(view, attempt)),
    el("dl", { class: "trace" }, timelineRows(view, attempt)),
    fold(`${view.task}/${attempt.number}/history`, "Latest actions on record", () => history(attempt.history)));
}

// --- The task list ------------------------------------------------------------------------

function taskCard(row) {
  const now = holder(row);
  const stage = ["finished", "dropped"].includes(row.stage) || !now
    ? el("span", { class: "muted small" }, STAGES[row.stage])
    : el("span", { class: "small" }, who(now), " ", el("span", { class: "muted" }, STAGES[row.stage]));
  return el("a", { class: "task", href: `#${encodeURIComponent(row.task)}` },
    el("div", { class: "top" }, el("h2", {}, row.task), stage),
    el("p", { class: "goal" }, row.goal),
    el("div", { class: "bottom" }, dots(row), el("span", {}, "Last action ", agoSpan(row.updated_at))));
}

function group({ name, closed, members }) {
  const title = el("p", { class: "kicker" }, `${name} (${members.length})`);
  if (!closed) return el("section", { class: "group" }, title, members.map(taskCard));
  const node = fold(`list/${name}`, title, () => el("div", {}, members.map(taskCard)));
  node.classList.add("group");
  return node;
}

function showList(rows) {
  document.title = "ÄLab";
  const groups = GROUPS.map(([name, stages, closed]) => ({
    name, closed, members: rows.filter((row) => stages.includes(row.stage)),
  })).filter(({ members }) => members.length);
  show(
    el("h1", {}, "Tasks"),
    el("p", { class: "lede" }, rows.length ? "Every task in this lab, as the agents work on it. Open one to follow it step by step."
      : "No tasks yet. Ask the research agent for a calculation, and it appears here."),
    groups.map(group));
}

// --- Keeping the page live ----------------------------------------------------------------

async function ask(path) {
  const response = await fetch(path);
  const answer = await response.json();
  if (!response.ok) throw new Error(answer.error);
  return answer;
}

async function refresh() {
  const task = decodeURIComponent(location.hash.slice(1));
  try {
    const answer = await ask(task ? `/api/tasks/${encodeURIComponent(task)}` : "/api/tasks");
    if (task !== decodeURIComponent(location.hash.slice(1))) return;
    const shown = JSON.stringify(answer);
    if (shown !== lastShown) (task ? showTask : showList)(answer);
    lastShown = shown;
    for (const node of document.querySelectorAll("[data-end]")) node.textContent = timeLeft(node.dataset.end);
    connection.textContent = "Live";
    connection.className = "live";
  } catch (error) {
    connection.textContent = error instanceof TypeError ? "Not connected. Is alab watch running?" : error.message;
    connection.className = "";
  }
}

window.addEventListener("hashchange", () => {
  chosenAttempt = null;
  lastShown = "";
  main.replaceChildren();
  window.scrollTo(0, 0);
  refresh();
});
refresh();
setInterval(refresh, REFRESH_MS);
