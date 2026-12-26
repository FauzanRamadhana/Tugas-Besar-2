const state = {
  samples: [],
  selectedSample: "",
  uploadedFile: null,
  uploadedPreviewUrl: null,
  hasResult: false,
  activeStage: "hasil",
  activeStageTitle: "5. Hasil Deteksi Akhir",
  currentStages: null,
  calibrationLoaded: false,
  evaluationResults: null,
};

const CLASS_ICONS = {
  pulpen: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M17 3a2.85 2.83 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5Z"/></svg>`,
  penghapus: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="m7 21-4.3-4.3c-1-1-1-2.5 0-3.4l9.6-9.6c1-1 2.5-1 3.4 0l5.6 5.6c1 1 1 2.5 0 3.4L13 21"/><path d="M22 21H7"/><path d="m5 11 9 9"/></svg>`,
  tipex: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="6" width="16" height="12" rx="6"/><circle cx="10" cy="12" r="2"/></svg>`,
  gunting: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><line x1="20" x2="8.12" y1="4" y2="15.88"/><line x1="14.47" x2="20" y1="14.48" y2="20"/><line x1="8.12" x2="12" y1="8.12" y2="12"/></svg>`,
  lakban: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/></svg>`,
};

const CHEVRON_SVG = `<svg class="chevron" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 18 6-6-6-6"/></svg>`;

function switchTab(tabName) {
  document.querySelectorAll(".nav-pill").forEach((btn) => {
    btn.classList.toggle("is-active", btn.dataset.tab === tabName);
  });
  document.querySelectorAll(".tab-panel").forEach((panel) => {
    panel.classList.toggle("is-active", panel.id === `tab-${tabName}`);
  });

  if (tabName === "kalibrasi" && !state.calibrationLoaded) {
    loadCalibration();
  }
}

function clearDetectionResults() {
  state.hasResult = false;
  state.currentStages = null;
  document.getElementById("resultSummaryCard").classList.add("is-hidden");
  document.getElementById("resultsLower").classList.add("is-hidden");
  document.getElementById("stageBar").classList.add("is-hidden");
  document.getElementById("viewerTitle").textContent = "Pratinjau citra input";
}

function showInputPreview(srcUrl, label) {
  clearDetectionResults();
  const emptyEl = document.getElementById("emptyPreview");
  const skEl = document.getElementById("previewSkeleton");
  const imgEl = document.getElementById("mainStageImg");

  emptyEl.classList.add("is-hidden");
  skEl.classList.add("is-hidden");
  imgEl.src = srcUrl;
  imgEl.classList.remove("is-hidden");

  document.getElementById("activeSourceLabel").textContent = label;
  document.getElementById("btnRunDetect").disabled = false;
}

function showEmptyInput() {
  clearDetectionResults();
  document.getElementById("emptyPreview").classList.remove("is-hidden");
  document.getElementById("previewSkeleton").classList.add("is-hidden");
  document.getElementById("mainStageImg").classList.add("is-hidden");
  document.getElementById("viewerTitle").textContent = "Pratinjau citra";
  document.getElementById("activeSourceLabel").textContent = "Belum ada citra dipilih";
  document.getElementById("btnRunDetect").disabled = true;
}

function selectSampleOnly(sampleFile) {
  state.uploadedFile = null;
  if (state.uploadedPreviewUrl) {
    URL.revokeObjectURL(state.uploadedPreviewUrl);
    state.uploadedPreviewUrl = null;
  }
  document.getElementById("fileInput").value = "";
  document.getElementById("uploadFileName").textContent = "Upload foto (.jpg, .png)";
  state.selectedSample = sampleFile;
  document.getElementById("sampleSelect").value = sampleFile;

  if (!sampleFile) {
    showEmptyInput();
    return;
  }

  const found = state.samples.find((s) => s.file === sampleFile);
  const label = found ? found.id : sampleFile;
  showInputPreview(`/api/preview?sample=${encodeURIComponent(sampleFile)}`, label);
}

function selectStage(stageKey, title) {
  if (!state.hasResult || !state.currentStages) return;
  state.activeStage = stageKey;
  if (title) state.activeStageTitle = title;

  document.querySelectorAll(".stage-pill, .thumb-tile").forEach((el) => {
    el.classList.toggle("is-selected", el.dataset.stage === stageKey);
  });
  document.getElementById("viewerTitle").textContent = state.activeStageTitle;
  document.getElementById("mainStageImg").src = state.currentStages[stageKey];
}

async function runDetection() {
  if (!state.uploadedFile && !state.selectedSample) return;

  const btn = document.getElementById("btnRunDetect");
  const skEl = document.getElementById("previewSkeleton");
  const imgEl = document.getElementById("mainStageImg");

  btn.disabled = true;
  btn.textContent = "Memproses...";
  imgEl.classList.add("is-hidden");
  skEl.classList.remove("is-hidden");

  const formData = new FormData();
  formData.append("morph_ksize", document.getElementById("morphInput").value);
  formData.append("min_area", document.getElementById("minAreaInput").value);

  if (state.uploadedFile) {
    formData.append("file", state.uploadedFile);
  } else {
    formData.append("sample", state.selectedSample);
  }

  try {
    const res = await fetch("/api/detect", { method: "POST", body: formData });
    const data = await res.json();
    if (!res.ok) {
      document.getElementById("resultSummaryCard").classList.remove("is-hidden");
      document.getElementById("consoleOutput").textContent = data.error || "Deteksi gagal.";
      return;
    }

    state.hasResult = true;
    state.currentStages = data.stages;

    document.getElementById("resultSummaryCard").classList.remove("is-hidden");
    document.getElementById("resultsLower").classList.remove("is-hidden");
    document.getElementById("stageBar").classList.remove("is-hidden");

    document.getElementById("consoleOutput").textContent = data.formatted_output;
    document.getElementById("activeSourceLabel").textContent = data.source;
    document.getElementById("detectedCountLabel").textContent = `${data.total_detected} objek`;

    const mismatchBadge = document.getElementById("matchException");
    mismatchBadge.classList.toggle("is-hidden", data.is_match !== false);

    ["asli", "normalisasi", "segmentasi", "morfologi", "hasil"].forEach((key) => {
      document.getElementById(`thumb-${key}`).src = data.stages[key];
    });

    ["pulpen", "penghapus", "tipex", "gunting", "lakban"].forEach((cls) => {
      document.getElementById(`count-${cls}`).textContent = data.counts[cls] ?? 0;
    });

    const tbody = document.getElementById("detectionsBody");
    tbody.innerHTML = "";
    if (!data.detections.length) {
      const tr = document.createElement("tr");
      tr.innerHTML = `<td colspan="8" class="meta-text">Tidak ada objek terdeteksi.</td>`;
      tbody.appendChild(tr);
    } else {
      data.detections.forEach((d) => {
        const tr = document.createElement("tr");
        tr.innerHTML = `
          <td>${d.id}</td>
          <td class="label-cell">${d.label}</td>
          <td>${d.area.toFixed(0)}</td>
          <td>${d.aspect_ratio.toFixed(2)}</td>
          <td>${d.circularity.toFixed(3)}</td>
          <td>${d.solidity.toFixed(3)}</td>
          <td>${d.rectangularity.toFixed(3)}</td>
          <td>${d.num_holes}</td>
        `;
        tbody.appendChild(tr);
      });
    }

    selectStage("hasil", "5. Hasil Deteksi Akhir");
  } catch (err) {
    document.getElementById("resultSummaryCard").classList.remove("is-hidden");
    document.getElementById("consoleOutput").textContent = "Koneksi ke server gagal.";
  } finally {
    skEl.classList.add("is-hidden");
    imgEl.classList.remove("is-hidden");
    btn.disabled = false;
    btn.textContent = "Jalankan deteksi";
  }
}

function renderDatasetRows(items, isEvaluated) {
  const listEl = document.getElementById("datasetList");
  listEl.innerHTML = "";

  items.forEach((item) => {
    const row = document.createElement("button");
    row.type = "button";
    row.className = "dataset-row";

    const subtitle = isEvaluated
      ? item.formatted_output.replace("Hasil Deteksi Objek: ", "")
      : `${item.total_objects} objek pada ground truth`;

    const badgeHtml =
      isEvaluated && !item.is_match
        ? `<span class="exception-badge">Tidak sesuai</span>`
        : "";

    const rightCount = isEvaluated
      ? `${item.matched_objects}/${item.total_objects}`
      : `${item.total_objects} objek`;

    row.innerHTML = `
      <div class="row-main">
        <span class="row-title">${item.id}</span>
        <span class="row-sub">${subtitle}</span>
      </div>
      <div class="row-right">
        ${badgeHtml}
        <span class="meta-text">${rightCount}</span>
        ${CHEVRON_SVG}
      </div>
    `;

    row.addEventListener("click", () => {
      switchTab("deteksi");
      selectSampleOnly(item.file);
    });

    listEl.appendChild(row);
  });
}

async function runBatchEvaluation() {
  const listEl = document.getElementById("datasetList");
  const skEl = document.getElementById("evalSkeleton");
  const btn = document.getElementById("btnRunEval");

  listEl.classList.add("is-hidden");
  skEl.classList.remove("is-hidden");
  btn.disabled = true;
  btn.textContent = "Mengevaluasi...";

  try {
    const res = await fetch("/api/evaluate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        morph_ksize: Number(document.getElementById("morphInput").value),
        min_area: Number(document.getElementById("minAreaInput").value),
      }),
    });
    const data = await res.json();
    state.evaluationResults = data.results;

    document.getElementById("evalSummaryText").textContent =
      `${data.passed_images}/${data.total_images} citra sesuai (${data.correct_objects}/${data.total_objects} objek, ${data.accuracy_pct}%)`;

    renderDatasetRows(data.results, true);
  } finally {
    skEl.classList.add("is-hidden");
    listEl.classList.remove("is-hidden");
    btn.disabled = false;
    btn.textContent = "Uji semua 10 citra";
  }
}

async function loadCalibration() {
  const grid = document.getElementById("calibrationGrid");
  const res = await fetch("/api/calibration");
  const data = await res.json();
  state.calibrationLoaded = true;

  grid.innerHTML = "";
  data.classes.forEach((cls) => {
    const card = document.createElement("article");
    card.className = "cal-card";
    const icon = CLASS_ICONS[cls.name] || "";

    card.innerHTML = `
      <div class="cal-head">
        <div class="cal-icon">${icon}</div>
        <div class="cal-title">${cls.name}</div>
      </div>
      <div class="cal-metrics">
        <span class="cal-label">Aspect Ratio</span>
        <span class="cal-val">${cls.aspect_ratio[0]} - ${cls.aspect_ratio[1]}</span>
        <span class="cal-label">Circularity</span>
        <span class="cal-val">${cls.circularity[0]} - ${cls.circularity[1]}</span>
        <span class="cal-label">Solidity</span>
        <span class="cal-val">${cls.solidity[0]} - ${cls.solidity[1]}</span>
        <span class="cal-label">Rectangularity</span>
        <span class="cal-val">${cls.rectangularity[0]} - ${cls.rectangularity[1]}</span>
        <span class="cal-label">Jumlah Lubang</span>
        <span class="cal-val">${cls.num_holes[0]}</span>
      </div>
      <div class="cal-rule">${cls.rule}</div>
    `;
    grid.appendChild(card);
  });
}

async function initApp() {
  const res = await fetch("/api/samples");
  const data = await res.json();
  state.samples = data.samples;

  const select = document.getElementById("sampleSelect");
  select.innerHTML = `<option value="">Pilih citra uji...</option>`;
  data.samples.forEach((s) => {
    const opt = document.createElement("option");
    opt.value = s.file;
    opt.textContent = `${s.id} (${s.total_objects} objek)`;
    select.appendChild(opt);
  });

  renderDatasetRows(data.samples, false);
  showEmptyInput();
}

document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".nav-pill").forEach((btn) => {
    btn.addEventListener("click", () => switchTab(btn.dataset.tab));
  });

  document.querySelectorAll(".stage-pill, .thumb-tile").forEach((el) => {
    el.addEventListener("click", () => {
      selectStage(el.dataset.stage, el.dataset.title);
    });
  });

  document.getElementById("sampleSelect").addEventListener("change", (e) => {
    selectSampleOnly(e.target.value);
  });

  document.getElementById("btnUpload").addEventListener("click", () => {
    document.getElementById("fileInput").click();
  });

  document.getElementById("fileInput").addEventListener("change", (e) => {
    const file = e.target.files[0];
    if (!file) return;
    if (state.uploadedPreviewUrl) {
      URL.revokeObjectURL(state.uploadedPreviewUrl);
    }
    state.uploadedFile = file;
    state.selectedSample = "";
    document.getElementById("sampleSelect").value = "";
    document.getElementById("uploadFileName").textContent = file.name;

    state.uploadedPreviewUrl = URL.createObjectURL(file);
    showInputPreview(state.uploadedPreviewUrl, file.name);
  });

  document.getElementById("btnRunDetect").addEventListener("click", runDetection);

  document.getElementById("btnResetParams").addEventListener("click", () => {
    document.getElementById("morphInput").value = "5";
    document.getElementById("minAreaInput").value = "1500";
    if (state.hasResult) {
      clearDetectionResults();
      if (state.uploadedPreviewUrl) {
        document.getElementById("mainStageImg").src = state.uploadedPreviewUrl;
      } else if (state.selectedSample) {
        document.getElementById("mainStageImg").src = `/api/preview?sample=${encodeURIComponent(state.selectedSample)}`;
      }
    }
  });

  document.getElementById("btnRunEval").addEventListener("click", runBatchEvaluation);

  document.getElementById("btnCopyOutput").addEventListener("click", async () => {
    const text = document.getElementById("consoleOutput").textContent;
    const btn = document.getElementById("btnCopyOutput");
    try {
      await navigator.clipboard.writeText(text);
      btn.textContent = "Tersalin";
      setTimeout(() => (btn.textContent = "Salin"), 1500);
    } catch {
      btn.textContent = "Gagal";
    }
  });

  initApp();
});
