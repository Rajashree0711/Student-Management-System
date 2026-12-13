const state = {
  editingRollNo: null,
  searchQuery: "",
};

const els = {
  toast: document.getElementById("toast"),
  kpiTotal: document.getElementById("kpiTotal"),
  kpiAvg: document.getElementById("kpiAvg"),
  kpiHigh: document.getElementById("kpiHigh"),
  kpiHighName: document.getElementById("kpiHighName"),
  kpiLow: document.getElementById("kpiLow"),
  kpiLowName: document.getElementById("kpiLowName"),
  directoryMeta: document.getElementById("directoryMeta"),
  searchInput: document.getElementById("searchInput"),
  clearSearchBtn: document.getElementById("clearSearchBtn"),
  studentTableBody: document.getElementById("studentTableBody"),
  distributionList: document.getElementById("distributionList"),
  leaderboardList: document.getElementById("leaderboardList"),
  subjectsList: document.getElementById("subjectsList"),
  studentModal: document.getElementById("studentModal"),
  studentModalTitle: document.getElementById("studentModalTitle"),
  studentForm: document.getElementById("studentForm"),
  formRollNo: document.getElementById("formRollNo"),
  formName: document.getElementById("formName"),
  formCgpa: document.getElementById("formCgpa"),
  formSubjects: document.getElementById("formSubjects"),
  formError: document.getElementById("formError"),
  infoModal: document.getElementById("infoModal"),
  infoModalTitle: document.getElementById("infoModalTitle"),
  infoModalSubtitle: document.getElementById("infoModalSubtitle"),
  infoModalBody: document.getElementById("infoModalBody"),
};

function showToast(message, kind = "success") {
  els.toast.textContent = message;
  els.toast.className = `toast ${kind}`;
  clearTimeout(showToast._timer);
  showToast._timer = setTimeout(() => {
    els.toast.classList.add("hidden");
  }, 4000);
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

function renderStudents(students, query) {
  els.studentTableBody.replaceChildren();
  if (query) {
    els.directoryMeta.textContent = `${students.length} match(es) for "${query}"`;
    els.clearSearchBtn.classList.remove("hidden");
  } else {
    els.directoryMeta.textContent = `Showing ${students.length} student record(s)`;
    els.clearSearchBtn.classList.add("hidden");
  }

  if (!students.length) {
    const tr = document.createElement("tr");
    const td = document.createElement("td");
    td.colSpan = 5;
    td.className = "muted";
    td.textContent = query ? `No students matched "${query}".` : "No student records yet. Click + Add Student to begin.";
    tr.appendChild(td);
    els.studentTableBody.appendChild(tr);
    return;
  }

  students.forEach((student) => {
    const tr = document.createElement("tr");

    const rollTd = document.createElement("td");
    const rollSpan = document.createElement("span");
    rollSpan.className = "roll-pill";
    rollSpan.textContent = student.roll_no;
    rollTd.appendChild(rollSpan);

    const nameTd = document.createElement("td");
    nameTd.textContent = student.name;
    if (typeof student.match_score === "number") {
      const matchBadge = document.createElement("span");
      matchBadge.className = "chip";
      matchBadge.style.marginLeft = "8px";
      matchBadge.textContent = `${Math.round(student.match_score * 100)}% match`;
      nameTd.appendChild(matchBadge);
    }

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

    const peersBtn = document.createElement("button");
    peersBtn.type = "button";
    peersBtn.className = "btn btn-ghost btn-sm";
    peersBtn.textContent = "Peers";
    peersBtn.addEventListener("click", () => openSimilarSubjects(student.roll_no));

    const aiBtn = document.createElement("button");
    aiBtn.type = "button";
    aiBtn.className = "btn btn-accent btn-sm";
    aiBtn.textContent = "AI Plan";
    aiBtn.addEventListener("click", () => openStudentAiInsights(student));

    const editBtn = document.createElement("button");
    editBtn.type = "button";
    editBtn.className = "btn btn-ghost btn-sm";
    editBtn.textContent = "Edit";
    editBtn.addEventListener("click", () => openEditModal(student));

    const delBtn = document.createElement("button");
    delBtn.type = "button";
    delBtn.className = "btn btn-danger btn-sm";
    delBtn.textContent = "Delete";
    delBtn.addEventListener("click", () => handleDeleteStudent(student));

    actionsWrap.append(peersBtn, aiBtn, editBtn, delBtn);
    actionsTd.appendChild(actionsWrap);

    tr.append(rollTd, nameTd, cgpaTd, subjectsTd, actionsTd);
    els.studentTableBody.appendChild(tr);
  });
}

function renderAnalytics(data) {
  const { summary, distribution, leaderboard, subject_popularity } = data;
  els.kpiTotal.textContent = String(summary.total_students);
  els.kpiAvg.textContent = summary.total_students ? summary.average_cgpa.toFixed(2) : "0.00";
  els.kpiHigh.textContent = summary.total_students ? summary.highest_cgpa.toFixed(2) : "0.00";
  els.kpiHighName.textContent = summary.top_students.map((s) => `${s.name} (${s.roll_no})`).join(", ");
  els.kpiLow.textContent = summary.total_students ? summary.lowest_cgpa.toFixed(2) : "0.00";
  els.kpiLowName.textContent = summary.lowest_students.map((s) => `${s.name} (${s.roll_no})`).join(", ");

  // CGPA Distribution
  els.distributionList.replaceChildren();
  const maxDist = Math.max(...distribution.map((d) => d.count), 1);
  distribution.forEach((tier) => {
    const item = document.createElement("div");
    const head = document.createElement("div");
    head.className = "bar-item-head";
    const label = document.createElement("span");
    label.textContent = tier.label;
    const val = document.createElement("strong");
    val.textContent = `${tier.count}`;
    head.append(label, val);

    const track = document.createElement("div");
    track.className = "bar-track";
    const fill = document.createElement("div");
    fill.className = "bar-fill";
    fill.style.width = `${Math.round((tier.count / maxDist) * 100)}%`;
    track.appendChild(fill);

    item.append(head, track);
    els.distributionList.appendChild(item);
  });

  // Leaderboard
  els.leaderboardList.replaceChildren();
  const medals = ["🥇", "🥈", "🥉"];
  if (!leaderboard.length) {
    const p = document.createElement("p");
    p.className = "muted";
    p.textContent = "No students available.";
    els.leaderboardList.appendChild(p);
  } else {
    leaderboard.forEach((student, idx) => {
      const row = document.createElement("div");
      row.className = "leader-row";

      const left = document.createElement("div");
      left.className = "leader-left";
      const rank = document.createElement("span");
      rank.textContent = medals[idx] || `#${idx + 1}`;
      const info = document.createElement("span");
      info.textContent = `${student.name} (${student.roll_no})`;
      left.append(rank, info);

      const score = document.createElement("span");
      score.className = `cgpa-pill ${cgpaTierClass(student.cgpa)}`;
      score.textContent = Number(student.cgpa).toFixed(2);

      row.append(left, score);
      els.leaderboardList.appendChild(row);
    });
  }

  // Subject Popularity
  els.subjectsList.replaceChildren();
  const maxSub = Math.max(...subject_popularity.map((s) => s.count), 1);
  if (!subject_popularity.length) {
    const p = document.createElement("p");
    p.className = "muted";
    p.textContent = "No subjects enrolled.";
    els.subjectsList.appendChild(p);
  } else {
    subject_popularity.slice(0, 8).forEach((entry) => {
      const item = document.createElement("div");
      const head = document.createElement("div");
      head.className = "bar-item-head";
      const label = document.createElement("span");
      label.textContent = entry.subject;
      const val = document.createElement("strong");
      val.textContent = `${entry.count} student(s)`;
      head.append(label, val);

      const track = document.createElement("div");
      track.className = "bar-track";
      const fill = document.createElement("div");
      fill.className = "bar-fill";
      fill.style.width = `${Math.round((entry.count / maxSub) * 100)}%`;
      track.appendChild(fill);

      item.append(head, track);
      els.subjectsList.appendChild(item);
    });
  }
}

async function refreshAll() {
  try {
    const q = state.searchQuery.trim();
    const studentUrl = q ? `/api/students?q=${encodeURIComponent(q)}` : "/api/students";
    const [studentsData, analyticsData] = await Promise.all([
      apiRequest(studentUrl),
      apiRequest("/api/analytics?limit=5"),
    ]);
    renderStudents(studentsData.students, q);
    renderAnalytics(analyticsData);
  } catch (err) {
    showToast(err.message, "error");
  }
}

function openAddModal() {
  state.editingRollNo = null;
  els.studentModalTitle.textContent = "Add Student";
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
    if (state.editingRollNo) {
      await apiRequest(`/api/students/${encodeURIComponent(state.editingRollNo)}`, {
        method: "PUT",
        body: JSON.stringify({
          name: els.formName.value.trim(),
          cgpa,
          subjects,
        }),
      });
      showToast(`Updated student ${state.editingRollNo}.`);
    } else {
      const created = await apiRequest("/api/students", {
        method: "POST",
        body: JSON.stringify({
          roll_no: els.formRollNo.value.trim(),
          name: els.formName.value.trim(),
          cgpa,
          subjects,
        }),
      });
      showToast(`Added ${created.name} (${created.roll_no}).`);
    }
    els.studentModal.classList.add("hidden");
    await refreshAll();
  } catch (err) {
    els.formError.textContent = err.message;
    els.formError.classList.remove("hidden");
  }
}

async function handleDeleteStudent(student) {
  if (!window.confirm(`Remove ${student.name} (${student.roll_no})?`)) {
    return;
  }
  try {
    const res = await apiRequest(`/api/students/${encodeURIComponent(student.roll_no)}`, {
      method: "DELETE",
    });
    showToast(res.message || `Removed ${student.roll_no}.`);
    await refreshAll();
  } catch (err) {
    showToast(err.message, "error");
  }
}

async function openSimilarSubjects(rollNo) {
  els.infoModalTitle.textContent = "Students with Similar Subjects";
  els.infoModalSubtitle.textContent = `Loading peers for ${rollNo}...`;
  els.infoModalBody.replaceChildren();
  els.infoModal.classList.remove("hidden");

  try {
    const data = await apiRequest(`/api/students/${encodeURIComponent(rollNo)}/similar`);
    els.infoModalSubtitle.textContent = `Target: ${data.target.name} (${data.target.roll_no}) — ${data.target.subjects.join(", ")}`;

    if (!data.matches.length) {
      const p = document.createElement("p");
      p.className = "muted";
      p.textContent = "No other students share subjects with this student.";
      els.infoModalBody.appendChild(p);
      return;
    }

    data.matches.forEach((match) => {
      const row = document.createElement("div");
      row.className = "peer-row";

      const left = document.createElement("div");
      const title = document.createElement("strong");
      title.textContent = `${match.student.name} (${match.student.roll_no}) · CGPA ${Number(match.student.cgpa).toFixed(2)}`;
      const shared = document.createElement("div");
      shared.className = "muted";
      shared.textContent = `Shared: ${match.shared_subjects.join(", ")}`;
      left.append(title, shared);

      const sim = document.createElement("span");
      sim.className = "cgpa-pill tier-outstanding";
      sim.textContent = `${Math.round(match.similarity * 100)}% overlap`;

      row.append(left, sim);
      els.infoModalBody.appendChild(row);
    });
  } catch (err) {
    const p = document.createElement("p");
    p.className = "form-error";
    p.textContent = err.message;
    els.infoModalBody.appendChild(p);
  }
}

function renderAiResult(title, subtitle, res) {
  els.infoModalTitle.textContent = title;
  els.infoModalSubtitle.textContent = res.model ? `${subtitle} · Model: ${res.model}` : subtitle;
  els.infoModalBody.replaceChildren();

  if (!res.success) {
    const errP = document.createElement("p");
    errP.className = "form-error";
    errP.textContent = res.error || "Failed to generate AI insights.";
    els.infoModalBody.appendChild(errP);
    return;
  }

  const block = document.createElement("div");
  block.className = "ai-block";
  block.textContent = res.content;
  els.infoModalBody.appendChild(block);
}

async function openStudentAiInsights(student) {
  els.infoModalTitle.textContent = `AI Study Plan — ${student.name}`;
  els.infoModalSubtitle.textContent = "Generating personalized insights...";
  els.infoModalBody.textContent = "Contacting AI assistant, please wait...";
  els.infoModal.classList.remove("hidden");

  try {
    const res = await apiRequest(`/api/ai/student/${encodeURIComponent(student.roll_no)}`, {
      method: "POST",
    });
    renderAiResult(`AI Study Plan — ${student.name} (${student.roll_no})`, `CGPA ${Number(student.cgpa).toFixed(2)}`, res);
  } catch (err) {
    renderAiResult(`AI Study Plan — ${student.name}`, "Error", { success: false, error: err.message });
  }
}

async function openCohortAiInsights() {
  els.infoModalTitle.textContent = "AI Cohort Overview";
  els.infoModalSubtitle.textContent = "Analyzing all student records...";
  els.infoModalBody.textContent = "Contacting AI assistant, please wait...";
  els.infoModal.classList.remove("hidden");

  try {
    const res = await apiRequest("/api/ai/cohort", { method: "POST" });
    renderAiResult("AI Cohort Overview & Peer Groups", "All enrolled students", res);
  } catch (err) {
    renderAiResult("AI Cohort Overview", "Error", { success: false, error: err.message });
  }
}

document.getElementById("addStudentBtn").addEventListener("click", openAddModal);
document.getElementById("cohortAiBtn").addEventListener("click", openCohortAiInsights);
els.studentForm.addEventListener("submit", handleStudentSubmit);

els.searchInput.addEventListener("input", () => {
  state.searchQuery = els.searchInput.value;
  refreshAll();
});

els.clearSearchBtn.addEventListener("click", () => {
  els.searchInput.value = "";
  state.searchQuery = "";
  refreshAll();
});

document.querySelectorAll("[data-close-modal]").forEach((btn) => {
  btn.addEventListener("click", () => {
    const targetId = btn.getAttribute("data-close-modal");
    document.getElementById(targetId).classList.add("hidden");
  });
});

[els.studentModal, els.infoModal].forEach((modal) => {
  modal.addEventListener("click", (event) => {
    if (event.target === modal) {
      modal.classList.add("hidden");
    }
  });
});

refreshAll();
