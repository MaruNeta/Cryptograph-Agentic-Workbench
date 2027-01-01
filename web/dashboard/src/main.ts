export interface TaskResult {
  id: string;
  family: string;
  tier: number;
  policy: string;
  correct: boolean;
  verified: boolean;
  latency_ms: number;
  claims?: Record<string, unknown>;
  verification_failures?: string[];
}

export interface BenchmarkResult {
  suite: string;
  bundled_suite?: string;
  total: number;
  correct: number;
  score: number;
  duration_seconds: number;
  tier_scores?: Record<string, { total: number; correct: number; score: number }>;
  baseline?: { total: number; correct: number; score: number };
  tasks: TaskResult[];
}

export function renderDashboard(data: BenchmarkResult): void {
  const summary = document.querySelector("#summary");
  const table = document.querySelector("#tasks");
  if (!summary || !table) return;

  summary.replaceChildren();
  const items: Array<[string, string | number]> = [
    ["Suite", data.suite],
    ["Bundled suite", data.bundled_suite ?? data.suite],
    ["Score", `${data.correct}/${data.total} (${data.score.toFixed(2)}%)`],
    ["Duration", `${data.duration_seconds.toFixed(3)} s`],
    ["Baseline score", data.baseline ? `${data.baseline.score.toFixed(2)}%` : "n/a"],
  ];
  for (const [label, value] of items) {
    const card = document.createElement("div");
    card.className = "card";
    const strong = document.createElement("strong");
    strong.textContent = label;
    const span = document.createElement("span");
    span.textContent = String(value);
    card.append(strong, span);
    summary.append(card);
  }

  table.replaceChildren();
  const headers = ["Task", "Family", "Tier", "Policy", "Correct", "Verified", "Latency (ms)"];
  const headRow = document.createElement("tr");
  for (const header of headers) {
    const th = document.createElement("th");
    th.textContent = header;
    headRow.append(th);
  }
  table.append(headRow);

  for (const task of data.tasks) {
    const row = document.createElement("tr");
    const values = [
      task.id,
      task.family,
      String(task.tier),
      task.policy,
      task.correct ? "yes" : "no",
      task.policy === "baseline" ? "n/a" : task.verified ? "yes" : "no",
      task.latency_ms.toFixed(1),
    ];
    for (const value of values) {
      const cell = document.createElement("td");
      cell.textContent = value;
      if (task.policy === "deterministic" && value === "no") {
        cell.className = "fail";
      }
      row.append(cell);
    }
    table.append(row);
  }
}

declare function showFileError(message: string): void;

function parseAndRender(text: string): void {
  try {
    const data = JSON.parse(text) as BenchmarkResult;
    if (!Array.isArray(data.tasks)) {
      throw new Error("JSON does not contain a tasks array");
    }
    renderDashboard(data);
  } catch (error) {
    const message = error instanceof Error ? error.message : String(error);
    const summary = document.querySelector("#summary");
    if (summary) {
      summary.replaceChildren();
      const card = document.createElement("div");
      card.className = "card error";
      card.textContent = `Invalid benchmark JSON: ${message}`;
      summary.append(card);
    }
  }
}

window.addEventListener("DOMContentLoaded", () => {
  const input = document.querySelector<HTMLInputElement>("#file");
  input?.addEventListener("change", async () => {
    const file = input?.files?.[0];
    if (!file) return;
    parseAndRender(await file.text());
  });
  const sample = document.querySelector<HTMLButtonElement>("#sample");
  sample?.addEventListener("click", async () => {
    try {
      const response = await fetch("../benchmarks/results/latest.json");
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      parseAndRender(await response.json());
    } catch {
      const summary = document.querySelector("#summary");
      if (summary) {
        summary.replaceChildren();
        const card = document.createElement("div");
        card.className = "card error";
        card.textContent = "No latest.json found. Choose a benchmark result JSON or run the benchmark first.";
        summary.append(card);
      }
    }
  });
});