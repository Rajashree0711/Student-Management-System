const state = {
  allStudents: [],
  displayedStudents: [],
  analytics: null,
  demoMode: false,
  editingRollNo: null,
  pendingDeleteStudent: null,
  activeDrawerStudent: null,
  searchQuery: "",
  tierFilter: null,
  subjectFilter: null,
  sortBy: "default",
  viewMode: localStorage.getItem("sms_view_mode") || "table",
  theme: localStorage.getItem("sms_theme") || "dark",
};

const TIER_RANGES = {
  "9.0 - 10.0 (Outstanding)": [9.0, 10.01],
  "8.0 - 8.99 (Excellent)": [8.0, 9.0],
  "7.0 - 7.99 (Good)": [7.0, 8.0],
  "6.0 - 6.99 (Average)": [6.0, 7.0],
  "0.0 - 5.99 (Needs Focus)": [0.0, 6.0],
};

const els = {
  toast: document.getElementById("toast"),
  demoBadge: document.getElementById("demoBadge"),
  navAddBtn: document.getElementById("navAddBtn"),
  heroAddBtn: document.getElementById("heroAddBtn"),
  emptyStateBox: document.getElementById("emptyStateBox"),
  emptyAddBtn: document.getElementById("emptyAddBtn"),
  emptySeedBtn: document.getElementById("emptySeedBtn"),
  themeToggleBtn: document.getElementById("themeToggleBtn"),
  themeIcon: document.getElementById("themeIcon"),
  heroPillText: document.getElementById("heroPillText"),
  heroTiltCard: document.getElementById("heroTiltCard"),
  heroGaugeArc: document.getElementById("heroGaugeArc"),
  heroAvgValue: document.getElementById("heroAvgValue"),
  heroTopScholar: document.getElementById("heroTopScholar"),
  heroTopMeta: document.getElementById("heroTopMeta"),
  heroSubjectCount: document.getElementById("heroSubjectCount"),
  heroTopSubject: document.getElementById("heroTopSubject"),
  excellenceBadge: document.getElementById("excellenceBadge"),
  kpiTotal: document.getElementById("kpiTotal"),
  kpiTotalSub: document.getElementById("kpiTotalSub"),
  kpiAvg: document.getElementById("kpiAvg"),
  kpiHigh: document.getElementById("kpiHigh"),
  kpiHighName: document.getElementById("kpiHighName"),
  kpiLow: document.getElementById("kpiLow"),
  kpiLowName: document.getElementById("kpiLowName"),
  distributionList: document.getElementById("distributionList"),
  podiumGrid: document.getElementById("podiumGrid"),
  leaderboardList: document.getElementById("leaderboardList"),
  subjectsList: document.getElementById("subjectsList"),
  resetFiltersBtn: document.getElementById("resetFiltersBtn"),
  directoryMeta: document.getElementById("directoryMeta"),
  activeFilterChips: document.getElementById("activeFilterChips"),
  searchInput: document.getElementById("searchInput"),
  clearSearchBtn: document.getElementById("clearSearchBtn"),
  sortSelect: document.getElementById("sortSelect"),
  tableViewBtn: document.getElementById("tableViewBtn"),
  gridViewBtn: document.getElementById("gridViewBtn"),
  tableViewWrap: document.getElementById("tableViewWrap"),
  cardGridWrap: document.getElementById("cardGridWrap"),
  studentTableBody: document.getElementById("studentTableBody"),
  drawerBackdrop: document.getElementById("drawerBackdrop"),
  closeDrawerBtn: document.getElementById("closeDrawerBtn"),
  studentDrawer: document.getElementById("studentDrawer"),
  drawerAvatar: document.getElementById("drawerAvatar"),
  drawerRoll: document.getElementById("drawerRoll"),
  drawerName: document.getElementById("drawerName"),
  drawerCgpa: document.getElementById("drawerCgpa"),
  drawerTierBadge: document.getElementById("drawerTierBadge"),
  drawerDelta: document.getElementById("drawerDelta"),
  drawerSubjects: document.getElementById("drawerSubjects"),
  drawerAiBtn: document.getElementById("drawerAiBtn"),
  drawerAiContainer: document.getElementById("drawerAiContainer"),
  drawerPeersList: document.getElementById("drawerPeersList"),
  drawerEditBtn: document.getElementById("drawerEditBtn"),
  drawerDeleteBtn: document.getElementById("drawerDeleteBtn"),
  studentModal: document.getElementById("studentModal"),
  studentModalTitle: document.getElementById("studentModalTitle"),
  studentForm: document.getElementById("studentForm"),
  formRollNo: document.getElementById("formRollNo"),
  formName: document.getElementById("formName"),
  formCgpa: document.getElementById("formCgpa"),
  formSubjects: document.getElementById("formSubjects"),
  formError: document.getElementById("formError"),
  confirmModal: document.getElementById("confirmModal"),
  confirmMessage: document.getElementById("confirmMessage"),
  confirmDeleteBtn: document.getElementById("confirmDeleteBtn"),
  infoModal: document.getElementById("infoModal"),
  infoModalTitle: document.getElementById("infoModalTitle"),
  infoModalSubtitle: document.getElementById("infoModalSubtitle"),
  infoModalBody: document.getElementById("infoModalBody"),
  cmdModal: document.getElementById("cmdModal"),
  cmdInput: document.getElementById("cmdInput"),
  cmdResults: document.getElementById("cmdResults"),
};

function applyTheme(theme) {
  state.theme = theme;
  document.documentElement.setAttribute("data-theme", theme);
  localStorage.setItem("sms_theme", theme);
  els.themeIcon.textContent = theme === "dark" ? "☀" : "☾";
}

function showToast(message, kind = "success") {
  els.toast.textContent = message;
  els.toast.className = `toast ${kind}`;
  clearTimeout(showToast._timer);
  showToast._timer = setTimeout(() => {
    els.toast.classList.add("hidden");
  }, 4000);
}

function getInitials(name) {
  const parts = String(name || "").trim().split(/\s+/).filter(Boolean);
  if (!parts.length) return "?";
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
  return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
}

function cgpaTierClass(cgpa) {
  if (cgpa >= 9.0) return "tier-outstanding";
  if (cgpa >= 8.0) return "tier-excellent";
  if (cgpa >= 7.0) return "tier-good";
  return "tier-low";
}

function cgpaTierLabel(cgpa) {
  if (cgpa >= 9.0) return "Outstanding";
  if (cgpa >= 8.0) return "Excellent";
  if (cgpa >= 7.0) return "Good";
  if (cgpa >= 6.0) return "Average";
  return "Needs Focus";
}

async function apiRequest(url, options = {}) {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.detail || `Request failed (${response.status})`);
  }
  return data;
}

function appendInlineBold(parent, text) {
  const parts = String(text).split(/(\*\*[^*]+\*\*)/g);
  parts.forEach((part) => {
    if (part.startsWith("**") && part.endsWith("**") && part.length > 4) {
      const strong = document.createElement("strong");
      strong.textContent = part.slice(2, -2);
      parent.appendChild(strong);
    } else if (part) {
      parent.appendChild(document.createTextNode(part));
    }
  });
}

function renderMarkdownInto(container, markdownText) {
  container.replaceChildren();
  const lines = String(markdownText || "").split(/\r?\n/);
  let currentList = null;

  lines.forEach((rawLine) => {
    const line = rawLine.trim();
    if (!line) {
      currentList = null;
      return;
    }

    if (line.startsWith("#")) {
      currentList = null;
      const h4 = document.createElement("h4");
      h4.textContent = line.replace(/^#+\s*/, "").replace(/\*\*/g, "");
      container.appendChild(h4);
      return;
    }

    if (/^[-*•]\s+/.test(line)) {
      if (!currentList) {
        currentList = document.createElement("ul");
        container.appendChild(currentList);
      }
      const li = document.createElement("li");
      appendInlineBold(li, line.replace(/^[-*•]\s+/, ""));
      currentList.appendChild(li);
      return;
    }

    currentList = null;
    const p = document.createElement("p");
    p.style.margin = "6px 0";
    appendInlineBold(p, line);
    container.appendChild(p);
  });
}

function getFilteredAndSortedStudents() {
  let list = [...state.displayedStudents];

  if (state.tierFilter && TIER_RANGES[state.tierFilter]) {
    const [low, high] = TIER_RANGES[state.tierFilter];
    list = list.filter((s) => s.cgpa >= low && s.cgpa < high);
  }

  if (state.subjectFilter) {
    const targetSub = state.subjectFilter.toLowerCase();
    list = list.filter((s) =>
      s.subjects.some((sub) => sub.trim().toLowerCase() === targetSub)
    );
  }

  if (state.sortBy === "cgpa_desc") {
    list.sort((a, b) => b.cgpa - a.cgpa || a.name.localeCompare(b.name));
  } else if (state.sortBy === "cgpa_asc") {
    list.sort((a, b) => a.cgpa - b.cgpa || a.name.localeCompare(b.name));
  } else if (state.sortBy === "name_asc") {
    list.sort((a, b) => a.name.localeCompare(b.name));
  } else if (state.sortBy === "roll_asc") {
    list.sort((a, b) => a.roll_no.localeCompare(b.roll_no));
  }

  return list;
}

function renderFilterChips() {
  els.activeFilterChips.replaceChildren();
  const hasFilter = Boolean(state.tierFilter || state.subjectFilter);
  els.resetFiltersBtn.classList.toggle("hidden", !hasFilter);

  if (state.tierFilter) {
    const chip = document.createElement("button");
    chip.type = "button";
    chip.className = "active-filter-chip";
    chip.textContent = `Tier: ${state.tierFilter} ×`;
    chip.addEventListener("click", () => {
      state.tierFilter = null;
      renderAllViews();
    });
    els.activeFilterChips.appendChild(chip);
  }

  if (state.subjectFilter) {
    const chip = document.createElement("button");
    chip.type = "button";
    chip.className = "active-filter-chip";
    chip.textContent = `Subject: ${state.subjectFilter} ×`;
    chip.addEventListener("click", () => {
      state.subjectFilter = null;
      renderAllViews();
    });
    els.activeFilterChips.appendChild(chip);
  }
}

function renderDirectory() {
  const students = getFilteredAndSortedStudents();
  const q = state.searchQuery.trim();
  const hasAnyStudents = state.allStudents.length > 0;
  els.clearSearchBtn.classList.toggle("hidden", !q);
  els.directoryMeta.textContent = q
    ? `${students.length} match(es) for "${q}"`
    : `Showing ${students.length} of ${state.allStudents.length} scholar(s)`;

  renderFilterChips();

  if (!hasAnyStudents && !q && !state.tierFilter && !state.subjectFilter) {
    els.tableViewWrap.classList.add("hidden");
    els.cardGridWrap.classList.add("hidden");
    els.emptyStateBox.classList.remove("hidden");
    return;
  }

  els.emptyStateBox.classList.add("hidden");
  const isCards = state.viewMode === "cards";
  els.tableViewBtn.classList.toggle("active", !isCards);
  els.gridViewBtn.classList.toggle("active", isCards);
  els.tableViewWrap.classList.toggle("hidden", isCards);
  els.cardGridWrap.classList.toggle("hidden", !isCards);

  if (isCards) {
    renderCardGrid(students);
  } else {
    renderTable(students);
  }
}

function renderTable(students) {
  els.studentTableBody.replaceChildren();
  if (!students.length) {
    const tr = document.createElement("tr");
    const td = document.createElement("td");
    td.colSpan = 5;
    td.className = "muted";
    td.textContent = "No matching student records found.";
    tr.appendChild(td);
    els.studentTableBody.appendChild(tr);
    return;
  }

  students.forEach((student) => {
    const tr = document.createElement("tr");
    tr.addEventListener("click", () => openStudentDrawer(student));

    const nameTd = document.createElement("td");
    const cell = document.createElement("div");
    cell.className = "student-cell";
    const avatar = document.createElement("span");
    avatar.className = "avatar";
    avatar.textContent = getInitials(student.name);
    const nameText = document.createElement("strong");
    nameText.textContent = student.name;
    cell.append(avatar, nameText);
    if (typeof student.match_score === "number") {
      const matchBadge = document.createElement("span");
      matchBadge.className = "chip";
      matchBadge.textContent = `${Math.round(student.match_score * 100)}%`;
      cell.appendChild(matchBadge);
    }
    nameTd.appendChild(cell);

    const rollTd = document.createElement("td");
    const rollSpan = document.createElement("span");
    rollSpan.className = "roll-pill";
    rollSpan.textContent = student.roll_no;
    rollTd.appendChild(rollSpan);

    const cgpaTd = document.createElement("td");
    const cgpaBadge = document.createElement("span");
    cgpaBadge.className = `cgpa-pill ${cgpaTierClass(student.cgpa)}`;
    cgpaBadge.textContent = `${Number(student.cgpa).toFixed(2)} · ${cgpaTierLabel(student.cgpa)}`;
    cgpaTd.appendChild(cgpaBadge);

    const subjectsTd = document.createElement("td");
    const chipWrap = document.createElement("div");
    chipWrap.className = "subject-chips";
    student.subjects.forEach((subj) => {
      const chip = document.createElement("span");
      chip.className = "chip";
      chip.textContent = subj;
      chipWrap.appendChild(chip);
    });
    subjectsTd.appendChild(chipWrap);

    const actionsTd = document.createElement("td");
    const actionsWrap = document.createElement("div");
    actionsWrap.className = "row-actions";

    const inspectBtn = document.createElement("button");
    inspectBtn.type = "button";
    inspectBtn.className = "btn btn-accent btn-sm";
    inspectBtn.textContent = "Inspect";
    inspectBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      openStudentDrawer(student);
    });

    if (!state.demoMode) {
      const editBtn = document.createElement("button");
      editBtn.type = "button";
      editBtn.className = "btn btn-ghost btn-sm";
      editBtn.textContent = "Edit";
      editBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        openEditModal(student);
      });

      const delBtn = document.createElement("button");
      delBtn.type = "button";
      delBtn.className = "btn btn-danger btn-sm";
      delBtn.textContent = "Delete";
      delBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        openDeleteConfirm(student);
      });

      actionsWrap.append(inspectBtn, editBtn, delBtn);
    } else {
      actionsWrap.append(inspectBtn);
    }
    actionsTd.appendChild(actionsWrap);

    tr.append(nameTd, rollTd, cgpaTd, subjectsTd, actionsTd);
    els.studentTableBody.appendChild(tr);
  });
}

function renderCardGrid(students) {
  els.cardGridWrap.replaceChildren();
  if (!students.length) {
    const p = document.createElement("p");
    p.className = "muted";
    p.textContent = "No matching student records found.";
    els.cardGridWrap.appendChild(p);
    return;
  }

  students.forEach((student) => {
    const card = document.createElement("article");
    card.className = "student-card";
    card.addEventListener("click", () => openStudentDrawer(student));

    const head = document.createElement("div");
    head.className = "sc-head";
    const left = document.createElement("div");
    left.className = "student-cell";
    const avatar = document.createElement("span");
    avatar.className = "avatar";
    avatar.textContent = getInitials(student.name);
    const meta = document.createElement("div");
    const nameEl = document.createElement("strong");
    nameEl.textContent = student.name;
    const rollEl = document.createElement("div");
    rollEl.className = "roll-pill";
    rollEl.textContent = student.roll_no;
    meta.append(nameEl, rollEl);
    left.append(avatar, meta);

    const badge = document.createElement("span");
    badge.className = `cgpa-pill ${cgpaTierClass(student.cgpa)}`;
    badge.textContent = Number(student.cgpa).toFixed(2);
    head.append(left, badge);

    const chips = document.createElement("div");
    chips.className = "subject-chips";
    student.subjects.forEach((subj) => {
      const chip = document.createElement("span");
      chip.className = "chip";
      chip.textContent = subj;
      chips.appendChild(chip);
    });

    const footer = document.createElement("div");
    footer.className = "row-actions";
    const inspectBtn = document.createElement("button");
    inspectBtn.type = "button";
    inspectBtn.className = "btn btn-accent btn-sm";
    inspectBtn.textContent = "Inspect & AI";
    inspectBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      openStudentDrawer(student);
    });
    if (!state.demoMode) {
      const editBtn = document.createElement("button");
      editBtn.type = "button";
      editBtn.className = "btn btn-ghost btn-sm";
      editBtn.textContent = "Edit";
      editBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        openEditModal(student);
      });
      footer.append(inspectBtn, editBtn);
    } else {
      footer.append(inspectBtn);
    }

    card.append(head, chips, footer);
    els.cardGridWrap.appendChild(card);
  });
}

function renderAnalytics(data) {
  state.analytics = data;
  const { summary, distribution, leaderboard, subject_popularity } = data;
  const total = summary.total_students;
  const avg = total ? summary.average_cgpa : 0;

  // Hero & KPI updates (friendly states when empty)
  els.heroPillText.textContent = total
    ? `LIVE COHORT · ${total} SCHOLAR${total === 1 ? "" : "S"}`
    : "COHORT READY · ADD OR SEED DATA";
  els.heroAvgValue.textContent = total ? avg.toFixed(2) : "—";
  const circumference = 314.16;
  const offset = circumference - (Math.min(Math.max(avg, 0), 10) / 10) * circumference;
  els.heroGaugeArc.style.strokeDashoffset = String(offset);

  const excellentCount = state.allStudents.filter((s) => s.cgpa >= 8.0).length;
  const excellentPct = total ? Math.round((excellentCount / total) * 100) : 0;
  els.excellenceBadge.textContent = total ? `${excellentPct}% Excellence` : "Awaiting Data";

  if (summary.top_students.length) {
    const top = summary.top_students[0];
    els.heroTopScholar.textContent = `${top.name} · ${Number(top.cgpa).toFixed(2)}`;
    els.heroTopMeta.textContent = `${top.roll_no} (${top.subjects.slice(0, 2).join(", ")})`;
  } else {
    els.heroTopScholar.textContent = "No scholars yet";
    els.heroTopMeta.textContent = "Add or seed sample data";
  }

  els.heroSubjectCount.textContent = `${subject_popularity.length} Subject${subject_popularity.length === 1 ? "" : "s"}`;
  els.heroTopSubject.textContent = subject_popularity.length
    ? `Top: ${subject_popularity[0].subject} (${subject_popularity[0].count})`
    : "Add students to map";

  els.kpiTotal.textContent = String(total);
  els.kpiTotalSub.textContent = total
    ? `${subject_popularity.length} unique subjects`
    : "Add your first scholar";
  els.kpiAvg.textContent = total ? avg.toFixed(2) : "—";
  els.kpiHigh.textContent = total ? summary.highest_cgpa.toFixed(2) : "—";
  els.kpiHighName.textContent = summary.top_students.map((s) => `${s.name} (${s.roll_no})`).join(", ") || "Waiting for records";
  els.kpiLow.textContent = total ? summary.lowest_cgpa.toFixed(2) : "—";
  els.kpiLowName.textContent = summary.lowest_students.map((s) => `${s.name} (${s.roll_no})`).join(", ") || "Waiting for records";

  // Interactive Distribution Bars
  els.distributionList.replaceChildren();
  const maxDist = Math.max(...distribution.map((d) => d.count), 1);
  distribution.forEach((tier) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "filter-bar-btn" + (state.tierFilter === tier.label ? " active" : "");
    btn.addEventListener("click", () => {
      state.tierFilter = state.tierFilter === tier.label ? null : tier.label;
      renderAllViews();
    });

    const head = document.createElement("div");
    head.className = "bar-item-head";
    const label = document.createElement("span");
    label.textContent = tier.label;
    const val = document.createElement("strong");
    const pct = total ? Math.round((tier.count / total) * 100) : 0;
    val.textContent = `${tier.count} (${pct}%)`;
    head.append(label, val);

    const track = document.createElement("div");
    track.className = "bar-track";
    const fill = document.createElement("div");
    fill.className = "bar-fill";
    fill.style.width = `${Math.round((tier.count / maxDist) * 100)}%`;
    track.appendChild(fill);

    btn.append(head, track);
    els.distributionList.appendChild(btn);
  });

  // Podium & Remaining Leaderboard
  els.podiumGrid.replaceChildren();
  els.leaderboardList.replaceChildren();
  if (!leaderboard.length) {
    const p = document.createElement("p");
    p.className = "muted";
    p.textContent = "Add scholars to unlock the Top Performers podium.";
    els.leaderboardList.appendChild(p);
  } else {
    const medals = ["🥇", "🥈", "🥉"];
    leaderboard.slice(0, 3).forEach((student, idx) => {
      const pod = document.createElement("div");
      pod.className = `podium-item ${idx === 0 ? "rank-1" : ""}`;
      pod.addEventListener("click", () => openStudentDrawer(student));

      const medal = document.createElement("span");
      medal.className = "podium-medal";
      medal.textContent = medals[idx];
      const name = document.createElement("span");
      name.className = "podium-name";
      name.textContent = student.name;
      const score = document.createElement("span");
      score.className = "podium-score";
      score.textContent = Number(student.cgpa).toFixed(2);
      pod.append(medal, name, score);
      els.podiumGrid.appendChild(pod);
    });

    leaderboard.slice(3).forEach((student, idx) => {
      const row = document.createElement("div");
      row.className = "leader-row";
      row.addEventListener("click", () => openStudentDrawer(student));

      const left = document.createElement("span");
      left.textContent = `#${idx + 4}  ${student.name} (${student.roll_no})`;
      const score = document.createElement("span");
      score.className = `cgpa-pill ${cgpaTierClass(student.cgpa)}`;
      score.textContent = Number(student.cgpa).toFixed(2);
      row.append(left, score);
      els.leaderboardList.appendChild(row);
    });
  }

  // Interactive Subject Bars
  els.subjectsList.replaceChildren();
  const maxSub = Math.max(...subject_popularity.map((s) => s.count), 1);
  if (!subject_popularity.length) {
    const p = document.createElement("p");
    p.className = "muted";
    p.textContent = "No subjects enrolled.";
    els.subjectsList.appendChild(p);
  } else {
    subject_popularity.slice(0, 6).forEach((entry) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "filter-bar-btn" + (state.subjectFilter === entry.subject ? " active" : "");
      btn.addEventListener("click", () => {
        state.subjectFilter = state.subjectFilter === entry.subject ? null : entry.subject;
        renderAllViews();
      });

      const head = document.createElement("div");
      head.className = "bar-item-head";
      const label = document.createElement("span");
      label.textContent = entry.subject;
      const val = document.createElement("strong");
      val.textContent = `${entry.count} scholar${entry.count === 1 ? "" : "s"}`;
      head.append(label, val);

      const track = document.createElement("div");
      track.className = "bar-track";
      const fill = document.createElement("div");
      fill.className = "bar-fill";
      fill.style.width = `${Math.round((entry.count / maxSub) * 100)}%`;
      track.appendChild(fill);

      btn.append(head, track);
      els.subjectsList.appendChild(btn);
    });
  }
}

function renderAllViews() {
  if (state.analytics) {
    renderAnalytics(state.analytics);
  }
  renderDirectory();
}

function applyDemoModeUi() {
  els.demoBadge.classList.toggle("hidden", !state.demoMode);
  els.navAddBtn.classList.toggle("hidden", state.demoMode);
  els.heroAddBtn.classList.toggle("hidden", state.demoMode);
  els.drawerEditBtn.classList.toggle("hidden", state.demoMode);
  els.drawerDeleteBtn.classList.toggle("hidden", state.demoMode);
}

async function resetDemoData() {
  try {
    const res = await apiRequest("/api/demo/reset", { method: "POST" });
    showToast(res.message || "Sample dataset loaded.");
    await refreshAll();
  } catch (err) {
    showToast(err.message, "error");
  }
}

async function refreshAll() {
  try {
    const q = state.searchQuery.trim();
    const calls = [
      apiRequest("/api/health"),
      apiRequest("/api/students"),
      apiRequest("/api/analytics?limit=5"),
    ];
    if (q) {
      calls.push(apiRequest(`/api/students?q=${encodeURIComponent(q)}`));
    }
    const [healthData, allData, analyticsData, searchData] = await Promise.all(calls);
    state.demoMode = Boolean(healthData.demo_mode);
    applyDemoModeUi();
    state.allStudents = allData.students;
    state.displayedStudents = q && searchData ? searchData.students : allData.students;
    renderAnalytics(analyticsData);
    renderDirectory();
  } catch (err) {
    showToast(err.message, "error");
  }
}

async function openStudentDrawer(student) {
  state.activeDrawerStudent = student;
  els.drawerAvatar.textContent = getInitials(student.name);
  els.drawerRoll.textContent = student.roll_no;
  els.drawerName.textContent = student.name;
  els.drawerCgpa.textContent = Number(student.cgpa).toFixed(2);
  els.drawerTierBadge.className = `cgpa-pill ${cgpaTierClass(student.cgpa)}`;
  els.drawerTierBadge.textContent = cgpaTierLabel(student.cgpa);

  const avg = state.analytics?.summary?.total_students ? state.analytics.summary.average_cgpa : null;
  if (avg !== null) {
    const diff = student.cgpa - avg;
    const sign = diff >= 0 ? "+" : "";
    els.drawerDelta.textContent = `${sign}${diff.toFixed(2)} vs class average (${avg.toFixed(2)})`;
  } else {
    els.drawerDelta.textContent = "";
  }

  els.drawerSubjects.replaceChildren();
  student.subjects.forEach((subj) => {
    const chip = document.createElement("span");
    chip.className = "chip";
    chip.textContent = subj;
    els.drawerSubjects.appendChild(chip);
  });

  els.drawerAiContainer.className = "ai-surface muted";
  els.drawerAiContainer.textContent =
    'Click "Generate Plan" for a personalized summary, subject study tips, and a 2-week roadmap.';

  els.drawerBackdrop.classList.remove("hidden");
  els.studentDrawer.classList.remove("hidden");

  els.drawerPeersList.replaceChildren();
  const loading = document.createElement("p");
  loading.className = "muted";
  loading.textContent = "Finding peers with overlapping subjects...";
  els.drawerPeersList.appendChild(loading);

  try {
    const simData = await apiRequest(`/api/students/${encodeURIComponent(student.roll_no)}/similar`);
    els.drawerPeersList.replaceChildren();
    if (!simData.matches.length) {
      const p = document.createElement("p");
      p.className = "muted";
      p.textContent = "No peers share subjects with this scholar yet.";
      els.drawerPeersList.appendChild(p);
      return;
    }

    simData.matches.slice(0, 6).forEach((match) => {
      const row = document.createElement("div");
      row.className = "peer-row";
      row.addEventListener("click", () => openStudentDrawer(match.student));

      const left = document.createElement("div");
      const title = document.createElement("strong");
      title.textContent = `${match.student.name} (${match.student.roll_no})`;
      const sub = document.createElement("div");
      sub.className = "muted";
      sub.textContent = `Shared: ${match.shared_subjects.join(", ")}`;
      left.append(title, sub);

      const pill = document.createElement("span");
      pill.className = "cgpa-pill tier-outstanding";
      pill.textContent = `${Math.round(match.similarity * 100)}%`;

      row.append(left, pill);
      els.drawerPeersList.appendChild(row);
    });
  } catch (err) {
    els.drawerPeersList.textContent = err.message;
  }
}

function closeDrawer() {
  els.drawerBackdrop.classList.add("hidden");
  els.studentDrawer.classList.add("hidden");
  state.activeDrawerStudent = null;
}

async function generateDrawerAiPlan() {
  const student = state.activeDrawerStudent;
  if (!student) return;
  els.drawerAiBtn.disabled = true;
  els.drawerAiContainer.className = "ai-surface muted";
  els.drawerAiContainer.textContent = "Generating personalized study plan...";

  try {
    const res = await apiRequest(`/api/ai/student/${encodeURIComponent(student.roll_no)}`, {
      method: "POST",
    });
    if (!res.success) {
      els.drawerAiContainer.className = "ai-surface form-error";
      els.drawerAiContainer.textContent = res.error || "Unable to generate AI plan.";
    } else {
      els.drawerAiContainer.className = "ai-surface";
      renderMarkdownInto(els.drawerAiContainer, res.content);
    }
  } catch (err) {
    els.drawerAiContainer.className = "ai-surface form-error";
    els.drawerAiContainer.textContent = err.message;
  } finally {
    els.drawerAiBtn.disabled = false;
  }
}

async function openCohortAiInsights() {
  els.infoModalTitle.textContent = "AI Cohort Audit & Peer Groups";
  els.infoModalSubtitle.textContent = "Analyzing all enrolled scholars...";
  els.infoModalBody.textContent = "Contacting AI assistant, please wait...";
  els.infoModal.classList.remove("hidden");

  try {
    const res = await apiRequest("/api/ai/cohort", { method: "POST" });
    els.infoModalSubtitle.textContent = res.model ? `Model: ${res.model}` : "Cohort Summary";
    if (!res.success) {
      const errP = document.createElement("p");
      errP.className = "form-error";
      errP.textContent = res.error || "Failed to generate cohort insights.";
      els.infoModalBody.replaceChildren(errP);
    } else {
      renderMarkdownInto(els.infoModalBody, res.content);
    }
  } catch (err) {
    const errP = document.createElement("p");
    errP.className = "form-error";
    errP.textContent = err.message;
    els.infoModalBody.replaceChildren(errP);
  }
}

function openAddModal() {
  state.editingRollNo = null;
  els.studentModalTitle.textContent = "Add New Scholar";
  els.formRollNo.value = "";
  els.formRollNo.disabled = false;
  els.formName.value = "";
  els.formCgpa.value = "";
  els.formSubjects.value = "";
  els.formError.classList.add("hidden");
  els.studentModal.classList.remove("hidden");
  els.formRollNo.focus();
}

function openEditModal(student) {
  state.editingRollNo = student.roll_no;
  els.studentModalTitle.textContent = `Edit ${student.name} (${student.roll_no})`;
  els.formRollNo.value = student.roll_no;
  els.formRollNo.disabled = true;
  els.formName.value = student.name;
  els.formCgpa.value = String(student.cgpa);
  els.formSubjects.value = student.subjects.join(", ");
  els.formError.classList.add("hidden");
  els.studentModal.classList.remove("hidden");
  els.formName.focus();
}

async function handleStudentSubmit(event) {
  event.preventDefault();
  els.formError.classList.add("hidden");

  const subjects = els.formSubjects.value
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);
  const cgpa = Number.parseFloat(els.formCgpa.value);

  if (Number.isNaN(cgpa) || cgpa < 0 || cgpa > 10) {
    els.formError.textContent = "CGPA must be a number between 0 and 10.";
    els.formError.classList.remove("hidden");
    return;
  }

  try {
    let saved;
    if (state.editingRollNo) {
      saved = await apiRequest(`/api/students/${encodeURIComponent(state.editingRollNo)}`, {
        method: "PUT",
        body: JSON.stringify({ name: els.formName.value.trim(), cgpa, subjects }),
      });
      showToast(`Updated ${saved.name} (${saved.roll_no}).`);
    } else {
      saved = await apiRequest("/api/students", {
        method: "POST",
        body: JSON.stringify({
          roll_no: els.formRollNo.value.trim(),
          name: els.formName.value.trim(),
          cgpa,
          subjects,
        }),
      });
      showToast(`Added ${saved.name} (${saved.roll_no}).`);
    }
    els.studentModal.classList.add("hidden");
    await refreshAll();
    if (state.activeDrawerStudent && state.activeDrawerStudent.roll_no === saved.roll_no) {
      openStudentDrawer(saved);
    }
  } catch (err) {
    els.formError.textContent = err.message;
    els.formError.classList.remove("hidden");
  }
}

function openDeleteConfirm(student) {
  state.pendingDeleteStudent = student;
  els.confirmMessage.textContent = `Permanently remove ${student.name} (${student.roll_no}) from records?`;
  els.confirmModal.classList.remove("hidden");
}

async function executeDelete() {
  const student = state.pendingDeleteStudent;
  if (!student) return;
  try {
    const res = await apiRequest(`/api/students/${encodeURIComponent(student.roll_no)}`, {
      method: "DELETE",
    });
    els.confirmModal.classList.add("hidden");
    if (state.activeDrawerStudent && state.activeDrawerStudent.roll_no === student.roll_no) {
      closeDrawer();
    }
    state.pendingDeleteStudent = null;
    showToast(res.message || `Removed ${student.roll_no}.`);
    await refreshAll();
  } catch (err) {
    showToast(err.message, "error");
  }
}

function exportCsv() {
  const rows = getFilteredAndSortedStudents();
  if (!rows.length) {
    showToast("No student rows to export.", "error");
    return;
  }
  const escapeCell = (val) => `"${String(val).replace(/"/g, '""')}"`;
  const lines = [
    ["Roll No", "Name", "CGPA", "Subjects"].join(","),
    ...rows.map((s) =>
      [escapeCell(s.roll_no), escapeCell(s.name), s.cgpa.toFixed(2), escapeCell(s.subjects.join("; "))].join(",")
    ),
  ];
  const blob = new Blob([lines.join("\n")], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "students_export.csv";
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
  showToast(`Exported ${rows.length} student record(s) to CSV.`);
}

function renderCommandResults(queryText) {
  const q = queryText.trim().toLowerCase();
  els.cmdResults.replaceChildren();

  const actions = [
    ...(!state.demoMode
      ? [
          { label: "+ Add New Scholar", tag: "Action", run: () => openAddModal() },
          { label: "↺ Load / Reset 12 Sample Students", tag: "Data", run: () => resetDemoData() },
        ]
      : []),
    { label: "✨ Run AI Cohort Audit", tag: "AI", run: () => openCohortAiInsights() },
    { label: "⬇ Export Students CSV", tag: "Export", run: () => exportCsv() },
    {
      label: state.theme === "dark" ? "☀ Switch to Light Theme" : "☾ Switch to Dark Theme",
      tag: "Theme",
      run: () => applyTheme(state.theme === "dark" ? "light" : "dark"),
    },
    { label: "↗ Open Swagger API Docs (/docs)", tag: "API", run: () => window.open("/docs", "_blank") },
  ];

  const matchingActions = actions.filter((a) => !q || a.label.toLowerCase().includes(q));
  const matchingStudents = state.allStudents
    .filter(
      (s) =>
        !q ||
        s.name.toLowerCase().includes(q) ||
        s.roll_no.toLowerCase().includes(q) ||
        s.subjects.some((sub) => sub.toLowerCase().includes(q))
    )
    .slice(0, 6);

  matchingStudents.forEach((student) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "cmd-item";
    const left = document.createElement("span");
    left.textContent = `${student.name} (${student.roll_no}) · CGPA ${Number(student.cgpa).toFixed(2)}`;
    const right = document.createElement("span");
    right.className = "muted-tag";
    right.textContent = "Inspect";
    btn.append(left, right);
    btn.addEventListener("click", () => {
      els.cmdModal.classList.add("hidden");
      openStudentDrawer(student);
    });
    els.cmdResults.appendChild(btn);
  });

  matchingActions.forEach((act) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "cmd-item";
    const left = document.createElement("span");
    left.textContent = act.label;
    const right = document.createElement("span");
    right.className = "muted-tag";
    right.textContent = act.tag;
    btn.append(left, right);
    btn.addEventListener("click", () => {
      els.cmdModal.classList.add("hidden");
      act.run();
    });
    els.cmdResults.appendChild(btn);
  });
}

function openCmdPalette() {
  els.cmdInput.value = "";
  renderCommandResults("");
  els.cmdModal.classList.remove("hidden");
  els.cmdInput.focus();
}

// 3D Tilt effect on Hero Pulse Card
els.heroTiltCard.addEventListener("mousemove", (event) => {
  const rect = els.heroTiltCard.getBoundingClientRect();
  const x = (event.clientX - rect.left) / rect.width - 0.5;
  const y = (event.clientY - rect.top) / rect.height - 0.5;
  els.heroTiltCard.style.transform = `rotateY(${x * 8}deg) rotateX(${-y * 8}deg)`;
});

els.heroTiltCard.addEventListener("mouseleave", () => {
  els.heroTiltCard.style.transform = "rotateY(0deg) rotateX(0deg)";
});

// Event Wiring
applyTheme(state.theme);
els.themeToggleBtn.addEventListener("click", () =>
  applyTheme(state.theme === "dark" ? "light" : "dark")
);

document.getElementById("navAddBtn").addEventListener("click", openAddModal);
document.getElementById("heroAddBtn").addEventListener("click", openAddModal);
els.emptyAddBtn.addEventListener("click", openAddModal);
els.emptySeedBtn.addEventListener("click", resetDemoData);
document.getElementById("cohortAiBtn").addEventListener("click", openCohortAiInsights);
document.getElementById("exportCsvBtn").addEventListener("click", exportCsv);
document.getElementById("cmdPaletteBtn").addEventListener("click", openCmdPalette);

els.studentForm.addEventListener("submit", handleStudentSubmit);
els.confirmDeleteBtn.addEventListener("click", executeDelete);

els.closeDrawerBtn.addEventListener("click", closeDrawer);
els.drawerBackdrop.addEventListener("click", closeDrawer);
els.drawerAiBtn.addEventListener("click", generateDrawerAiPlan);
els.drawerEditBtn.addEventListener("click", () => {
  if (state.activeDrawerStudent) openEditModal(state.activeDrawerStudent);
});
els.drawerDeleteBtn.addEventListener("click", () => {
  if (state.activeDrawerStudent) openDeleteConfirm(state.activeDrawerStudent);
});

els.searchInput.addEventListener("input", () => {
  state.searchQuery = els.searchInput.value;
  refreshAll();
});

els.clearSearchBtn.addEventListener("click", () => {
  els.searchInput.value = "";
  state.searchQuery = "";
  refreshAll();
});

els.sortSelect.addEventListener("change", () => {
  state.sortBy = els.sortSelect.value;
  renderDirectory();
});

els.tableViewBtn.addEventListener("click", () => {
  state.viewMode = "table";
  localStorage.setItem("sms_view_mode", "table");
  renderDirectory();
});

els.gridViewBtn.addEventListener("click", () => {
  state.viewMode = "cards";
  localStorage.setItem("sms_view_mode", "cards");
  renderDirectory();
});

els.resetFiltersBtn.addEventListener("click", () => {
  state.tierFilter = null;
  state.subjectFilter = null;
  renderAllViews();
});

els.cmdInput.addEventListener("input", () => renderCommandResults(els.cmdInput.value));

document.querySelectorAll("[data-close-modal]").forEach((btn) => {
  btn.addEventListener("click", () => {
    const id = btn.getAttribute("data-close-modal");
    document.getElementById(id).classList.add("hidden");
  });
});

[els.studentModal, els.confirmModal, els.infoModal, els.cmdModal].forEach((modal) => {
  modal.addEventListener("click", (event) => {
    if (event.target === modal) modal.classList.add("hidden");
  });
});

window.addEventListener("keydown", (event) => {
  if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
    event.preventDefault();
    openCmdPalette();
  } else if (event.key === "Escape") {
    closeDrawer();
    [els.studentModal, els.confirmModal, els.infoModal, els.cmdModal].forEach((m) =>
      m.classList.add("hidden")
    );
  }
});

refreshAll();
