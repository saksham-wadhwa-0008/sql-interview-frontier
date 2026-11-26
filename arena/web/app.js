// SQL Interview Frontier Client Application

let allProblems = [];
let currentProblem = null;
let currentHintIndex = 0;
let schemaData = {};
let isPlaygroundMode = false;

// DOM Elements
const problemListEl = document.getElementById("problem-list");
const schemaListEl = document.getElementById("schema-list");
const trackSelectEl = document.getElementById("track-select");
const searchInputEl = document.getElementById("search-input");
const editorEl = document.getElementById("sql-editor");
const probIdEl = document.getElementById("prob-id");
const probTitleEl = document.getElementById("prob-title");
const probDiffEl = document.getElementById("prob-diff");
const probCatEl = document.getElementById("prob-cat");
const probDescEl = document.getElementById("prob-desc");
const probTablesEl = document.getElementById("prob-tables");
const hintBoxEl = document.getElementById("hint-box");
const hintCounterEl = document.getElementById("hint-counter");
const solutionDrawerEl = document.getElementById("solution-drawer");
const solutionContentEl = document.getElementById("solution-content");
const metricsBarEl = document.getElementById("metrics-bar");
const statusBannerEl = document.getElementById("status-banner");
const outputTableContainerEl = document.getElementById("output-table-container");
const expectedTableContainerEl = document.getElementById("expected-table-container");
const diffContainerEl = document.getElementById("diff-container");
const schemaInspectorEl = document.getElementById("schema-inspector-content");

// Initialize
document.addEventListener("DOMContentLoaded", async () => {
  setupEventListeners();
  await loadProblems();
  await loadSchemas();
  if (allProblems.length > 0) {
    selectProblem(allProblems[0].id);
  }
});

function setupEventListeners() {
  document.getElementById("btn-grade").addEventListener("click", submitGrade);
  document.getElementById("btn-run-raw").addEventListener("click", runRaw);
  document.getElementById("btn-hint").addEventListener("click", showNextHint);
  document.getElementById("btn-starter").addEventListener("click", resetStarterCode);
  document.getElementById("btn-solution").addEventListener("click", toggleSolutionDrawer);
  document.getElementById("btn-close-solution").addEventListener("click", () => solutionDrawerEl.classList.add("hidden"));

  // Keyboard shortcut: Cmd+Enter or Ctrl+Enter to test
  document.addEventListener("keydown", (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key === "Enter") {
      e.preventDefault();
      submitGrade();
    }
  });

  trackSelectEl.addEventListener("change", renderProblemList);
  searchInputEl.addEventListener("input", renderProblemList);

  // Tab switching in results
  document.querySelectorAll(".res-tab").forEach(tab => {
    tab.addEventListener("click", () => {
      document.querySelectorAll(".res-tab").forEach(t => t.classList.remove("active"));
      document.querySelectorAll(".tab-pane").forEach(p => p.classList.remove("active"));
      tab.classList.add("active");
      const targetId = tab.getAttribute("data-tab");
      document.getElementById(targetId).classList.add("active");
    });
  });

  // Mode Switch
  document.getElementById("btn-mode-problems").addEventListener("click", () => {
    isPlaygroundMode = false;
    document.getElementById("btn-mode-problems").classList.add("active");
    document.getElementById("btn-mode-playground").classList.remove("active");
    document.getElementById("problem-card").classList.remove("hidden");
    if (currentProblem) selectProblem(currentProblem.id);
  });

  document.getElementById("btn-mode-playground").addEventListener("click", () => {
    isPlaygroundMode = true;
    document.getElementById("btn-mode-playground").classList.add("active");
    document.getElementById("btn-mode-problems").classList.remove("active");
    document.getElementById("problem-card").classList.add("hidden");
    editorEl.value = "-- Ad-Hoc SQL Playground (Query all 20 tables freely)\nSELECT * FROM orders LIMIT 10;";
  });

  // Toggle schema collapse
  document.getElementById("toggle-schema").addEventListener("click", () => {
    schemaListEl.classList.toggle("hidden");
    const chevron = document.getElementById("schema-chevron");
    if (chevron) {
      chevron.innerHTML = schemaListEl.classList.contains("hidden") ? "&#9656;" : "&#9662;";
    }
  });
}

async function loadProblems() {
  try {
    const res = await fetch("/api/problems?t=" + Date.now());
    allProblems = await res.json();
    renderProblemList();
  } catch (err) {
    console.error("Failed to load problems:", err);
  }
}

async function loadSchemas() {
  try {
    const res = await fetch("/api/schema?t=" + Date.now());
    schemaData = await res.json();
    const count = Object.keys(schemaData).length;
    const headerEl = document.getElementById("schema-header-text");
    if (headerEl) {
      headerEl.textContent = `🗄️ DATABASE SCHEMAS (${count} TABLES)`;
    }
    renderSchemaList();
  } catch (err) {
    console.error("Failed to load schema:", err);
  }
}

function renderProblemList() {
  const selectedTrack = trackSelectEl.value;
  const search = searchInputEl.value.toLowerCase().trim();

  const filtered = allProblems.filter(p => {
    const matchTrack = selectedTrack === "ALL" || p.track.toLowerCase().includes(selectedTrack.toLowerCase());
    const matchSearch = !search || p.title.toLowerCase().includes(search) || p.id.toLowerCase().includes(search);
    return matchTrack && matchSearch;
  });

  const countBadge = document.getElementById("challenge-count");
  if (countBadge) {
    countBadge.textContent = filtered.length;
  }

  problemListEl.innerHTML = "";
  if (filtered.length === 0) {
    problemListEl.innerHTML = `
      <div class="problem-empty-state">
        No challenges found matching this filter.<br>
        <span style="color:var(--accent-cyan); cursor:pointer; text-decoration:underline; font-size:0.75rem; margin-top:4px; display:inline-block;" onclick="document.getElementById('track-select').value='ALL'; document.getElementById('search-input').value=''; renderProblemList();">
          Show all challenges
        </span>
      </div>
    `;
    return;
  }

  filtered.forEach(p => {
    const item = document.createElement("div");
    item.className = `problem-item ${currentProblem && currentProblem.id === p.id ? "active" : ""}`;
    item.innerHTML = `
      <div class="problem-item-header">
        <span class="problem-item-id">${p.id}</span>
        <span class="difficulty-badge ${p.difficulty.toLowerCase()}">${p.difficulty}</span>
      </div>
      <div class="problem-item-title">${p.title}</div>
    `;
    item.addEventListener("click", () => selectProblem(p.id));
    problemListEl.appendChild(item);
  });
}

function renderSchemaList() {
  schemaListEl.innerHTML = "";
  for (const [tbl, info] of Object.entries(schemaData)) {
    const item = document.createElement("div");
    item.className = "schema-item";
    item.innerHTML = `
      <span>${tbl}</span>
      <span style="font-size:0.75rem; color:var(--text-dim);">${info.row_count} rows</span>
    `;
    item.addEventListener("click", () => inspectTable(tbl));
    schemaListEl.appendChild(item);
  }
}

async function selectProblem(probId) {
  try {
    const res = await fetch(`/api/problems/${probId}`);
    currentProblem = await res.json();
    currentHintIndex = 0;

    probIdEl.textContent = currentProblem.id;
    probTitleEl.textContent = currentProblem.title;
    probDiffEl.textContent = currentProblem.difficulty;
    probDiffEl.className = `difficulty-badge ${currentProblem.difficulty.toLowerCase()}`;
    probCatEl.textContent = currentProblem.category;
    probDescEl.textContent = currentProblem.description;

    probTablesEl.innerHTML = "";
    (currentProblem.schema_tables || []).forEach(tbl => {
      const tag = document.createElement("span");
      tag.className = "table-tag";
      tag.textContent = tbl;
      tag.addEventListener("click", () => inspectTable(tbl));
      probTablesEl.appendChild(tag);
    });

    hintBoxEl.classList.add("hidden");
    solutionDrawerEl.classList.add("hidden");
    hintCounterEl.textContent = `(0/${currentProblem.hints.length})`;

    editorEl.value = currentProblem.starter_sql;
    metricsBarEl.textContent = "Ready";
    statusBannerEl.className = "status-banner info";
    statusBannerEl.textContent = "Run your query or submit for grading to verify.";

    renderProblemList();
  } catch (err) {
    console.error("Failed to select problem:", err);
  }
}

function showNextHint() {
  if (!currentProblem || !currentProblem.hints || currentProblem.hints.length === 0) return;
  if (currentHintIndex < currentProblem.hints.length) {
    currentHintIndex++;
  } else {
    currentHintIndex = 1;
  }
  const hintText = currentProblem.hints[currentHintIndex - 1];
  hintBoxEl.innerHTML = `<strong>Hint ${currentHintIndex}/${currentProblem.hints.length}:</strong> ${hintText}`;
  hintBoxEl.classList.remove("hidden");
  hintCounterEl.textContent = `(${currentHintIndex}/${currentProblem.hints.length})`;
}

function resetStarterCode() {
  if (currentProblem) {
    editorEl.value = currentProblem.starter_sql;
  }
}

function toggleSolutionDrawer() {
  if (!currentProblem) return;
  if (!solutionDrawerEl.classList.contains("hidden")) {
    solutionDrawerEl.classList.add("hidden");
    return;
  }

  let html = `
    <div class="drawer-section-title">Reference SQL Solution:</div>
    <pre><code>${escapeHtml(currentProblem.reference_sql)}</code></pre>
  `;

  if (currentProblem.bigquery_notes) {
    html += `
      <div class="drawer-section-title">Google BigQuery Optimization & Idioms:</div>
      <div style="font-size:0.85rem; color:#cbd5e1; line-height:1.5;">${escapeHtml(currentProblem.bigquery_notes)}</div>
    `;
  }

  if (currentProblem.tsql_notes) {
    html += `
      <div class="drawer-section-title">T-SQL (SQL Server) Nuances:</div>
      <div style="font-size:0.85rem; color:#cbd5e1; line-height:1.5;">${escapeHtml(currentProblem.tsql_notes)}</div>
    `;
  }

  if (currentProblem.analytical_breakdown) {
    html += `
      <div class="drawer-section-title">Analytical Interview Defense Strategy:</div>
      <div style="font-size:0.85rem; color:#cbd5e1; line-height:1.5;">${escapeHtml(currentProblem.analytical_breakdown)}</div>
    `;
  }

  solutionContentEl.innerHTML = html;
  solutionDrawerEl.classList.remove("hidden");
}

async function submitGrade() {
  if (isPlaygroundMode) {
    runRaw();
    return;
  }
  if (!currentProblem) return;

  const query = editorEl.value.trim();
  metricsBarEl.textContent = "Testing query against reference assertions...";

  try {
    const res = await fetch("/api/test", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ problem_id: currentProblem.id, query })
    });
    const result = await res.json();

    if (result.passed) {
      statusBannerEl.className = "status-banner pass";
      statusBannerEl.textContent = `>>> [PASSED] Excellent! All assertions satisfied. (${result.candidate.execution_time_ms} ms)`;
      metricsBarEl.textContent = `Passed | ${result.candidate.row_count} rows | ${result.candidate.execution_time_ms} ms`;
    } else {
      statusBannerEl.className = "status-banner fail";
      statusBannerEl.textContent = `>>> [FAILED] ${result.error_type}: ${result.message}`;
      metricsBarEl.textContent = `Failed | ${result.error_type}`;
    }

    // Render candidate output table
    renderTable(outputTableContainerEl, result.candidate.columns, result.candidate.rows);

    // Render reference expected table
    if (result.reference) {
      renderTable(expectedTableContainerEl, result.reference.columns, result.reference.rows);
    }

    // Render diff tab
    if (result.diff) {
      diffContainerEl.textContent = JSON.stringify(result.diff, null, 2);
    } else {
      diffContainerEl.textContent = result.passed ? "No discrepancies detected." : result.message;
    }
  } catch (err) {
    console.error("Grade submission error:", err);
    metricsBarEl.textContent = "Error testing query.";
  }
}

async function runRaw() {
  const query = editorEl.value.trim();
  metricsBarEl.textContent = "Executing query...";

  try {
    const res = await fetch("/api/run_raw", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query })
    });
    const result = await res.json();

    if (result.error) {
      statusBannerEl.className = "status-banner fail";
      statusBannerEl.textContent = `Error: ${result.error}`;
      metricsBarEl.textContent = `Execution failed`;
      outputTableContainerEl.innerHTML = "";
    } else {
      statusBannerEl.className = "status-banner info";
      statusBannerEl.textContent = `Query executed successfully (${result.execution_time_ms} ms, ${result.row_count} rows returned)`;
      metricsBarEl.textContent = `${result.row_count} rows | ${result.execution_time_ms} ms`;
      renderTable(outputTableContainerEl, result.columns, result.rows);
    }
  } catch (err) {
    console.error("Raw run error:", err);
    metricsBarEl.textContent = "Error executing query.";
  }
}

async function inspectTable(tableName) {
  // Switch to inspector tab
  document.querySelectorAll(".res-tab").forEach(t => t.classList.remove("active"));
  document.querySelectorAll(".tab-pane").forEach(p => p.classList.remove("active"));
  document.querySelector('[data-tab="tab-schema-viewer"]').classList.add("active");
  document.getElementById("tab-schema-viewer").classList.add("active");

  try {
    const res = await fetch(`/api/schema/${tableName}`);
    const data = await res.json();
    const cols = schemaData[tableName] ? schemaData[tableName].columns : [];

    let html = `
      <div style="margin-bottom:1rem;">
        <h4 style="color:var(--accent-cyan); font-family:var(--font-mono); margin-bottom:0.5rem;">TABLE: ${tableName}</h4>
        <div style="font-size:0.8rem; color:var(--text-muted); margin-bottom:0.5rem;">Columns:</div>
        <div style="display:flex; flex-wrap:wrap; gap:6px; margin-bottom:1rem;">
          ${cols.map(c => `<span class="table-tag">${c.name} (${c.type})</span>`).join("")}
        </div>
        <div style="font-size:0.8rem; color:var(--text-muted); margin-bottom:0.5rem;">Sample Records (First 10 rows):</div>
      </div>
      <div class="table-responsive" id="inspector-table-host"></div>
    `;
    schemaInspectorEl.innerHTML = html;
    renderTable(document.getElementById("inspector-table-host"), data.columns, data.rows);
  } catch (err) {
    console.error("Schema inspect error:", err);
  }
}

function renderTable(container, columns, rows) {
  if (!columns || columns.length === 0) {
    container.innerHTML = '<div style="padding:1rem; color:var(--text-dim);">No tabular data to display.</div>';
    return;
  }

  let html = '<table class="data-table"><thead><tr>';
  columns.forEach(col => {
    html += `<th>${escapeHtml(col)}</th>`;
  });
  html += '</tr></thead><tbody>';

  if (!rows || rows.length === 0) {
    html += `<tr><td colspan="${columns.length}" style="text-align:center; color:var(--text-dim); padding:1.5rem;">(0 rows returned)</td></tr>`;
  } else {
    rows.forEach(r => {
      html += '<tr>';
      r.forEach(val => {
        const displayVal = val === null ? '<span style="color:var(--text-dim);">NULL</span>' : escapeHtml(String(val));
        html += `<td>${displayVal}</td>`;
      });
      html += '</tr>';
    });
  }

  html += '</tbody></table>';
  container.innerHTML = html;
}

function escapeHtml(str) {
  return str.replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#039;");
}
