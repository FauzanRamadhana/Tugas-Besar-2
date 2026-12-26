const state = {
  mode: "tahap2",
  activeTab: "deteksi",
  samples: [],
  classes: [],
  selectedSample: "",
  uploadedFile: null,
  uploadedPreviewUrl: null,
  hasResult: false,
  activeStage: "hasil",
  activeStageTitle: "",
  currentStages: [],
  calibrationCache: {},
};

const MODE_META = {
  tahap1: {
    brandTitle: "Shape Detector",
    brandSubtitle: "Tahap 1 · Pengenalan Bentuk Geometri 2D",
    calTabLabel: "Aturan",
  },
  tahap2: {
    brandTitle: "ATK Detector",
    brandSubtitle: "Tahap 2 · Real-World Object Detection",
    calTabLabel: "Kalibrasi",
  },
};

const CLASS_ICONS = {
  // Tahap 1
  lingkaran: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="8.5"/></svg>`,
  segitiga: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><polygon points="12 4 21 19 3 19"/></svg>`,
  kotak: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="4" y="4" width="16" height="16" rx="2"/></svg>`,
  bintang: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><polygon points="12 3 14.9 8.9 21.4 9.8 16.7 14.4 17.8 20.9 12 17.8 6.2 20.9 7.3 14.4 2.6 9.8 9.1 8.9"/></svg>`,
  segienam: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><polygon points="12 3 20 7.5 20 16.5 12 21 4 16.5 4 7.5"/></svg>`,
  // Tahap 2
  pulpen: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M17 3a2.85 2.83 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5Z"/></svg>`,
  penghapus: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="m7 21-4.3-4.3c-1-1-1-2.5 0-3.4l9.6-9.6c1-1 2.5-1 3.4 0l5.6 5.6c1 1 1 2.5 0 3.4L13 21"/><path d="M22 21H7"/><path d="m5 11 9 9"/></svg>`,
  tipex: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="6" width="16" height="12" rx="6"/><circle cx="10" cy="12" r="2"/></svg>`,
  gunting: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><line x1="20" x2="8.12" y1="4" y2="15.88"/><line x1="14.47" x2="20" y1="14.48" y2="20"/><line x1="8.12" x2="12" y1="8.12" y2="12"/></svg>`,
  lakban: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/></svg>`,
};

const CHEVRON_SVG = `<svg class="chevron" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 18 6-6-6-6"/></svg>`;

function formatClassLabel(name) {
  if (name === "tipex") return "Tipe-X";
  return name.charAt(0).toUpperCase() + name.slice(1);
}

function switchTab(tabName) {
  state.activeTab = tabName;
  document.querySelectorAll(".nav-pill").forEach((btn) => {
    btn.classList.toggle("is-active", btn.dataset.tab === tabName);
  });
  document.querySelectorAll(".tab-panel").forEach((panel) => {
    panel.classList.toggle("is-active", panel.id === `tab-${tabName}`);
  });

  if (tabName === "kalibrasi") {
    loadCalibration();
  }
}

function clearDetectionResults() {
  state.hasResult = false;
  state.currentStages = [];
  document.getElementById("resultSummaryCard").classList.add("is-hidden");
  document.getElementById("resultsLower").classList.add("is-hidden");
  document.getElementById("stageBar").classList.add("is-hidden");
  document.getElementById("viewerTitle").textContent = "Pratinjau citra input";
}

function showInputPreview(srcUrl, label) {
  clearDetectionResults();
  document.getElementById("emptyPreview").classList.add("is-hidden");
  document.getElementById("previewSkeleton").classList.add("is-hidden");
  const imgEl = document.getElementById("mainStageImg");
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
  document.getElementById("uploadFileName").textContent = "Upload gambar (.jpg, .png, .bmp)";
  state.selectedSample = sampleFile;
  document.getElementById("sampleSelect").value = sampleFile;

  if (!sampleFile) {
    showEmptyInput();
    return;
  }

  const found = state.samples.find((s) => s.file === sampleFile);
  const label = found ? found.id : sampleFile;
  const previewUrl = `/api/preview?mode=${encodeURIComponent(state.mode)}&sample=${encodeURIComponent(sampleFile)}`;
  showInputPreview(previewUrl, label);
}

function selectStage(stageKey) {
  if (!state.hasResult || !state.currentStages.length) return;
  const target = state.currentStages.find((s) => s.key === stageKey) || state.currentStages[state.currentStages.length - 1];
  state.activeStage = target.key;
  state.activeStageTitle = target.title;

  document.querySelectorAll(".stage-pill, .thumb-tile").forEach((el) => {
    el.classList.toggle("is-selected", el.dataset.stage === target.key);
  });
  document.getElementById("viewerTitle").textContent = target.title;
  document.getElementById("mainStageImg").src = target.src;
}

function renderStages(stages) {
  const bar = document.getElementById("stageBar");
  const grid = document.getElementById("thumbGrid");
  bar.innerHTML = "";
  grid.innerHTML = "";
  grid.style.setProperty("--stage-cols", String(stages.length));

  stages.forEach((st) => {
    const pill = document.createElement("button");
    pill.type = "button";
    pill.className = "stage-pill";
    pill.dataset.stage = st.key;
    pill.textContent = st.short;
    pill.addEventListener("click", () => selectStage(st.key));
    bar.appendChild(pill);

    const tile = document.createElement("button");
    tile.type = "button";
    tile.className = "thumb-tile";
    tile.dataset.stage = st.key;
    tile.innerHTML = `
      <div class="thumb-box"><img src="${st.src}" alt="${st.title}"></div>
      <span class="thumb-label">${st.title}</span>
    `;
    tile.addEventListener("click", () => selectStage(st.key));
    grid.appendChild(tile);
  });
}

function renderCountTiles(classes, counts) {
  const grid = document.getElementById("countsGrid");
  grid.innerHTML = "";
  classes.forEach((cls) => {
    const tile = document.createElement("div");
    tile.className = "count-tile";
    tile.innerHTML = `
      <span class="meta-text">${formatClassLabel(cls)}</span>
      <span class="count-num">${counts[cls] ?? 0}</span>
    `;
    grid.appendChild(tile);
  });
}

function renderDetectionsTable(mode, detections) {
  const thead = document.getElementById("detectionsHead");
  const tbody = document.getElementById("detectionsBody");

  if (mode === "tahap1") {
    thead.innerHTML = `
      <tr>
        <th>#</th>
        <th>Kelas</th>
        <th>Area</th>
        <th>Vertices (C/F)</th>
        <th>Circularity</th>
        <th>Solidity</th>
        <th>Rectangularity</th>
        <th>Defects</th>
      </tr>
    `;
  } else {
    thead.innerHTML = `
      <tr>
        <th>#</th>
        <th>Kelas</th>
        <th>Area</th>
        <th>Aspect Ratio</th>
        <th>Circularity</th>
        <th>Solidity</th>
        <th>Rectangularity</th>
        <th>Holes</th>
      </tr>
    `;
  }

  tbody.innerHTML = "";
  if (!detections.length) {
    const tr = document.createElement("tr");
    tr.innerHTML = `<td colspan="8" class="meta-text">Tidak ada objek terdeteksi.</td>`;
    tbody.appendChild(tr);
    return;
  }

  detections.forEach((d) => {
    const tr = document.createElement("tr");
    if (mode === "tahap1") {
      tr.innerHTML = `
        <td>${d.id}</td>
        <td class="label-cell">${d.label}</td>
        <td>${d.area.toFixed(0)}</td>
        <td>${d.vertices}</td>
        <td>${d.circularity.toFixed(3)}</td>
        <td>${d.solidity.toFixed(3)}</td>
        <td>${d.rectangularity.toFixed(3)}</td>
        <td>${d.defects}</td>
      `;
    } else {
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
    }
    tbody.appendChild(tr);
  });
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
  formData.append("mode", state.mode);

  if (state.mode === "tahap1") {
    formData.append("threshold", document.getElementById("thresholdInput").value);
    formData.append("min_area", document.getElementById("minAreaT1").value);
  } else {
    formData.append("morph_ksize", document.getElementById("morphInput").value);
    formData.append("min_area", document.getElementById("minAreaT2").value);
  }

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

    document.getElementById("matchException").classList.toggle("is-hidden", data.is_match !== false);

    renderStages(data.stages);
    renderCountTiles(data.classes, data.counts);
    renderDetectionsTable(data.mode, data.detections);
    selectStage("hasil");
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

    const cleanOutput = item.formatted_output
      ? item.formatted_output.replace(/^Hasil Deteksi (Bentuk|Objek): /, "")
      : "";

    const subtitle = isEvaluated ? cleanOutput : `${item.total_objects} objek pada ground truth`;
    const badgeHtml =
      isEvaluated && !item.is_match ? `<span class="exception-badge">Tidak sesuai</span>` : "";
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

  const payload = { mode: state.mode };
  if (state.mode === "tahap1") {
    payload.threshold = Number(document.getElementById("thresholdInput").value);
    payload.min_area = Number(document.getElementById("minAreaT1").value);
  } else {
    payload.morph_ksize = Number(document.getElementById("morphInput").value);
    payload.min_area = Number(document.getElementById("minAreaT2").value);
  }

  try {
    const res = await fetch("/api/evaluate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();

    document.getElementById("evalSummaryText").textContent =
      `${data.passed_images}/${data.total_images} citra sesuai (${data.correct_objects}/${data.total_objects} objek, ${data.accuracy_pct}%)`;

    renderDatasetRows(data.results, true);
  } finally {
    skEl.classList.add("is-hidden");
    listEl.classList.remove("is-hidden");
    btn.disabled = false;
    btn.textContent = `Uji semua ${state.samples.length} citra`;
  }
}

async function loadCalibration() {
  const mode = state.mode;
  let data = state.calibrationCache[mode];
  if (!data) {
    const res = await fetch(`/api/calibration?mode=${encodeURIComponent(mode)}`);
    data = await res.json();
    state.calibrationCache[mode] = data;
  }

  document.getElementById("calTitle").textContent = data.title;
  document.getElementById("calSubtitle").textContent = data.subtitle;
  document.getElementById("calBadge").textContent = data.badge;

  const grid = document.getElementById("calibrationGrid");
  grid.innerHTML = "";

  data.classes.forEach((cls) => {
    const card = document.createElement("article");
    card.className = "cal-card";
    const icon = CLASS_ICONS[cls.name] || "";
    const metricsHtml = cls.metrics
      .map(([k, v]) => `<span class="cal-label">${k}</span><span class="cal-val">${v}</span>`)
      .join("");

    card.innerHTML = `
      <div class="cal-head">
        <div class="cal-icon">${icon}</div>
        <div class="cal-title">${formatClassLabel(cls.name)}</div>
      </div>
      <div class="cal-metrics">${metricsHtml}</div>
      <div class="cal-rule">${cls.rule}</div>
    `;
    grid.appendChild(card);
  });
}

async function setMode(newMode) {
  state.mode = newMode;
  const meta = MODE_META[newMode];

  document.querySelectorAll(".mode-pill").forEach((btn) => {
    btn.classList.toggle("is-active", btn.dataset.mode === newMode);
  });

  document.getElementById("brandTitle").textContent = meta.brandTitle;
  document.getElementById("brandSubtitle").textContent = meta.brandSubtitle;
  document.getElementById("navCalLabel").textContent = meta.calTabLabel;

  document.getElementById("paramsTahap1").classList.toggle("is-hidden", newMode !== "tahap1");
  document.getElementById("paramsTahap2").classList.toggle("is-hidden", newMode !== "tahap2");

  // Reset input & hasil saat berpindah tahap
  state.selectedSample = "";
  state.uploadedFile = null;
  if (state.uploadedPreviewUrl) {
    URL.revokeObjectURL(state.uploadedPreviewUrl);
    state.uploadedPreviewUrl = null;
  }
  document.getElementById("fileInput").value = "";
  document.getElementById("uploadFileName").textContent = "Upload gambar (.jpg, .png, .bmp)";
  showEmptyInput();

  const res = await fetch(`/api/samples?mode=${encodeURIComponent(newMode)}`);
  const data = await res.json();
  state.samples = data.samples;
  state.classes = data.classes;

  const select = document.getElementById("sampleSelect");
  select.innerHTML = `<option value="">Pilih citra uji...</option>`;
  data.samples.forEach((s) => {
    const opt = document.createElement("option");
    opt.value = s.file;
    opt.textContent = `${s.id} (${s.total_objects} objek)`;
    select.appendChild(opt);
  });

  document.getElementById("evalSummaryText").textContent =
    `${data.samples.length} citra uji siap dipilih atau dievaluasi`;
  document.getElementById("btnRunEval").textContent = `Uji semua ${data.samples.length} citra`;
  renderDatasetRows(data.samples, false);

  if (state.activeTab === "kalibrasi") {
    loadCalibration();
  }
}

document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".mode-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (btn.dataset.mode !== state.mode) {
        setMode(btn.dataset.mode);
      }
    });
  });

  document.querySelectorAll(".nav-pill").forEach((btn) => {
    btn.addEventListener("click", () => switchTab(btn.dataset.tab));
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
    if (state.mode === "tahap1") {
      document.getElementById("thresholdInput").value = "127";
      document.getElementById("minAreaT1").value = "35";
    } else {
      document.getElementById("morphInput").value = "5";
      document.getElementById("minAreaT2").value = "1500";
    }
    if (state.hasResult) {
      clearDetectionResults();
      if (state.uploadedPreviewUrl) {
        document.getElementById("mainStageImg").src = state.uploadedPreviewUrl;
      } else if (state.selectedSample) {
        document.getElementById("mainStageImg").src =
          `/api/preview?mode=${encodeURIComponent(state.mode)}&sample=${encodeURIComponent(state.selectedSample)}`;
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

  setMode("tahap2");
});
