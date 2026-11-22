// AgriShield AI Frontend Logic

let currentImageFile = null;
let webcamStream = null;
let allDiseasesData = [];

// Initialize on page load
document.addEventListener("DOMContentLoaded", () => {
  if (window.lucide) {
    lucide.createIcons();
  }
  setupDropZone();
  loadDemoSamples();
  loadDiseaseLibrary();
  loadScanHistory();
  loadMetricsReport();
});

// Tab Switching
function switchTab(tabId) {
  document.querySelectorAll(".tab-pane").forEach(el => el.classList.add("hidden"));
  document.querySelectorAll(".nav-btn").forEach(el => el.classList.remove("active"));
  
  const targetTab = document.getElementById(`tab-${tabId}`);
  const targetNav = document.getElementById(`nav-${tabId}`);
  
  if (targetTab) targetTab.classList.remove("hidden");
  if (targetNav) targetNav.classList.add("active");
  
  if (tabId === "history") loadScanHistory();
  if (tabId === "metrics") loadMetricsReport();
  if (tabId === "library" && allDiseasesData.length === 0) loadDiseaseLibrary();
  
  if (window.lucide) lucide.createIcons();
}

// Solution Sub-Tab Switching
function switchSolutionTab(subTabId) {
  document.querySelectorAll(".sol-pane").forEach(el => el.classList.add("hidden"));
  document.querySelectorAll(".sol-tab").forEach(el => {
    el.classList.remove("active", "border-brand-600", "text-brand-700");
    el.classList.add("border-transparent", "text-slate-600");
  });

  const targetPane = document.getElementById(`subtab-${subTabId}`);
  const targetBtn = document.getElementById(`soltab-${subTabId}`);

  if (targetPane) targetPane.classList.remove("hidden");
  if (targetBtn) {
    targetBtn.classList.add("active", "border-brand-600", "text-brand-700");
    targetBtn.classList.remove("border-transparent", "text-slate-600");
  }
}

// Drag & Drop Setup
function setupDropZone() {
  const dropZone = document.getElementById("drop-zone");
  const fileInput = document.getElementById("file-input");

  dropZone.addEventListener("click", (e) => {
    if (e.target.closest("button")) return;
    fileInput.click();
  });

  fileInput.addEventListener("change", (e) => {
    if (e.target.files && e.target.files[0]) {
      handleSelectedFile(e.target.files[0]);
    }
  });

  ["dragenter", "dragover"].forEach(evt => {
    dropZone.addEventListener(evt, (e) => {
      e.preventDefault();
      e.stopPropagation();
      dropZone.classList.add("dragover");
    });
  });

  ["dragleave", "drop"].forEach(evt => {
    dropZone.addEventListener(evt, (e) => {
      e.preventDefault();
      e.stopPropagation();
      dropZone.classList.remove("dragover");
    });
  });

  dropZone.addEventListener("drop", (e) => {
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleSelectedFile(e.dataTransfer.files[0]);
    }
  });
}

function handleSelectedFile(file) {
  if (!file.type.startsWith("image/")) {
    alert("Please select a valid image file (JPEG, PNG, WebP).");
    return;
  }
  currentImageFile = file;

  const reader = new FileReader();
  reader.onload = (e) => {
    const preview = document.getElementById("image-preview");
    preview.src = e.target.result;
    document.getElementById("upload-prompt").classList.add("hidden");
    document.getElementById("preview-wrapper").classList.remove("hidden");
    document.getElementById("btn-diagnose").removeAttribute("disabled");
  };
  reader.readAsDataURL(file);
}

function clearSelectedImage(e) {
  if (e) e.stopPropagation();
  currentImageFile = null;
  document.getElementById("file-input").value = "";
  document.getElementById("image-preview").src = "";
  document.getElementById("preview-wrapper").classList.add("hidden");
  document.getElementById("upload-prompt").classList.remove("hidden");
  document.getElementById("btn-diagnose").setAttribute("disabled", "true");
}

// Quick Sample Load
async function loadDemoSamples() {
  try {
    const res = await fetch("/api/samples");
    if (!res.ok) return;
    const samples = await res.json();
    const container = document.getElementById("sample-chips");
    container.innerHTML = "";

    // Show first 10 sample thumbnails
    samples.slice(0, 10).forEach(s => {
      const chip = document.createElement("div");
      chip.className = "group relative rounded-xl overflow-hidden border border-slate-200 bg-slate-100 cursor-pointer hover:border-brand-500 hover:ring-2 hover:ring-brand-400/40 transition shadow-xs";
      chip.title = s.label;
      chip.innerHTML = `
        <img src="${s.url}" alt="${s.label}" class="w-full h-14 object-cover group-hover:scale-105 transition-transform">
        <div class="p-1 bg-white/95 text-[10px] font-semibold text-slate-700 truncate text-center">
          ${s.class_id.split("___").pop().replace(/_/g, " ")}
        </div>
      `;
      chip.addEventListener("click", () => selectSampleImage(s));
      container.appendChild(chip);
    });
  } catch (err) {
    console.error("Could not load samples:", err);
  }
}

async function selectSampleImage(sample) {
  try {
    const res = await fetch(sample.url);
    const blob = await res.blob();
    const file = new File([blob], `${sample.class_id}.jpg`, { type: "image/jpeg" });
    handleSelectedFile(file);
    // Auto-diagnose when clicking a demo sample for seamless UX
    submitDiagnosis();
  } catch (e) {
    console.error("Error selecting sample:", e);
  }
}

// Live Camera Modal Setup
async function openCameraModal() {
  const modal = document.getElementById("camera-modal");
  const video = document.getElementById("webcam-video");
  modal.classList.remove("hidden");

  try {
    webcamStream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: "environment", width: { ideal: 640 }, height: { ideal: 480 } }
    });
    video.srcObject = webcamStream;
  } catch (err) {
    console.error("Webcam access error:", err);
    alert("Camera access denied or unavailable. Please use image upload instead.");
    closeCameraModal();
  }
}

function closeCameraModal() {
  const modal = document.getElementById("camera-modal");
  const video = document.getElementById("webcam-video");
  if (webcamStream) {
    webcamStream.getTracks().forEach(track => track.stop());
    webcamStream = null;
  }
  video.srcObject = null;
  modal.classList.add("hidden");
}

function captureWebcamSnapshot() {
  const video = document.getElementById("webcam-video");
  const canvas = document.getElementById("webcam-canvas");
  canvas.width = video.videoWidth || 640;
  canvas.height = video.videoHeight || 480;
  const ctx = canvas.getContext("2d");
  ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

  canvas.toBlob((blob) => {
    if (blob) {
      const file = new File([blob], "camera_capture.jpg", { type: "image/jpeg" });
      handleSelectedFile(file);
      closeCameraModal();
    }
  }, "image/jpeg", 0.95);
}

// Submit Diagnosis to API
async function submitDiagnosis() {
  if (!currentImageFile) return;

  const emptyState = document.getElementById("result-empty");
  const loadingState = document.getElementById("result-loading");
  const resultContainer = document.getElementById("result-container");
  const btn = document.getElementById("btn-diagnose");
  const btnText = document.getElementById("btn-diagnose-text");

  emptyState.classList.add("hidden");
  resultContainer.classList.add("hidden");
  loadingState.classList.remove("hidden");
  btn.setAttribute("disabled", "true");
  btnText.textContent = "Analyzing...";

  const formData = new FormData();
  formData.append("file", currentImageFile);

  try {
    const res = await fetch("/api/predict", {
      method: "POST",
      body: formData
    });

    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || "Diagnosis failed");
    }

    const data = await res.json();
    renderDiagnosisResult(data);
  } catch (err) {
    alert("Error diagnosing image: " + err.message);
    emptyState.classList.remove("hidden");
  } finally {
    loadingState.classList.add("hidden");
    btn.removeAttribute("disabled");
    btnText.textContent = "Identify Disease";
  }
}

// Render Results on UI
function renderDiagnosisResult(data) {
  const container = document.getElementById("result-container");
  container.classList.remove("hidden");
  container.classList.add("fade-in");

  // Status Badge
  const badge = document.getElementById("res-badge");
  const severity = document.getElementById("res-severity");
  if (data.is_healthy) {
    badge.className = "px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wide bg-emerald-100 text-emerald-800 border border-emerald-300";
    badge.textContent = "Healthy Specimen";
    severity.textContent = "Condition: Optimal Health";
    severity.className = "px-2.5 py-0.5 rounded-full text-xs font-medium bg-emerald-50 text-emerald-700";
  } else {
    badge.className = "px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wide bg-rose-100 text-rose-800 border border-rose-300";
    badge.textContent = "Infection Detected";
    severity.textContent = `Severity: ${data.severity}`;
    severity.className = "px-2.5 py-0.5 rounded-full text-xs font-medium bg-amber-100 text-amber-800";
  }

  // Titles
  document.getElementById("res-condition").textContent = `${data.plant_name} — ${data.condition}`;
  document.getElementById("res-pathogen").textContent = `Pathogen: ${data.pathogen}`;
  document.getElementById("res-confidence").textContent = data.confidence.toFixed(1);

  // Top 3 Bars
  const top3Container = document.getElementById("res-top3-bars");
  top3Container.innerHTML = "";
  if (data.top_predictions && data.top_predictions.length > 0) {
    data.top_predictions.forEach((item, idx) => {
      const barColor = idx === 0 
        ? (item.is_healthy ? "bg-emerald-500" : "bg-rose-500") 
        : "bg-slate-400";
      const div = document.createElement("div");
      div.className = "space-y-1";
      div.innerHTML = `
        <div class="flex justify-between text-xs font-medium text-slate-700">
          <span class="truncate max-w-[280px]">${item.plant} - ${item.condition}</span>
          <span class="font-bold">${item.confidence}%</span>
        </div>
        <div class="w-full bg-slate-100 rounded-full h-2 overflow-hidden">
          <div class="${barColor} h-2 rounded-full transition-all duration-500" style="width: ${item.confidence}%"></div>
        </div>
      `;
      top3Container.appendChild(div);
    });
  }

  // Symptoms & Cause
  const symptomsList = document.getElementById("res-symptoms-list");
  symptomsList.innerHTML = "";
  data.symptoms.forEach(sym => {
    const li = document.createElement("li");
    li.className = "flex items-start gap-2";
    li.innerHTML = `<span class="text-amber-500 font-bold">•</span><span>${sym}</span>`;
    symptomsList.appendChild(li);
  });
  document.getElementById("res-cause").textContent = data.cause;

  // Organic List
  const organicList = document.getElementById("res-organic-list");
  organicList.innerHTML = "";
  data.organic_remedies.forEach(rem => {
    const li = document.createElement("li");
    li.className = "flex items-start gap-2 p-2.5 rounded-xl bg-emerald-50/70 border border-emerald-100";
    li.innerHTML = `<span class="text-emerald-600 font-bold">✓</span><span>${rem}</span>`;
    organicList.appendChild(li);
  });

  // Chemical List
  const chemicalList = document.getElementById("res-chemical-list");
  chemicalList.innerHTML = "";
  data.chemical_treatments.forEach(chem => {
    const li = document.createElement("li");
    li.className = "flex items-start gap-2 p-2.5 rounded-xl bg-blue-50/70 border border-blue-100";
    li.innerHTML = `<span class="text-blue-600 font-bold">🧪</span><span>${chem}</span>`;
    chemicalList.appendChild(li);
  });

  // Prevention List
  const prevList = document.getElementById("res-prevention-list");
  prevList.innerHTML = "";
  data.preventive_measures.forEach(prev => {
    const li = document.createElement("li");
    li.className = "flex items-start gap-2 p-2.5 rounded-xl bg-amber-50/70 border border-amber-100";
    li.innerHTML = `<span class="text-amber-600 font-bold">🛡️</span><span>${prev}</span>`;
    prevList.appendChild(li);
  });

  // Reset to first solution tab
  switchSolutionTab("immediate");
  if (window.lucide) lucide.createIcons();
}

// Load Disease Library
async function loadDiseaseLibrary() {
  try {
    const res = await fetch("/api/diseases");
    if (!res.ok) return;
    allDiseasesData = await res.json();
    renderDiseaseCards(allDiseasesData);
  } catch (err) {
    console.error("Error loading disease library:", err);
  }
}

function filterDiseaseLibrary() {
  const crop = document.getElementById("crop-filter").value;
  if (crop === "all") {
    renderDiseaseCards(allDiseasesData);
  } else {
    const filtered = allDiseasesData.filter(d => d.plant.toLowerCase().includes(crop.toLowerCase()));
    renderDiseaseCards(filtered);
  }
}

function renderDiseaseCards(diseases) {
  const container = document.getElementById("disease-library-grid");
  container.innerHTML = "";

  diseases.forEach(d => {
    const card = document.createElement("div");
    card.className = "bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden flex flex-col hover:border-brand-500 hover:shadow-md transition";
    
    const badgeBg = d.is_healthy ? "bg-emerald-100 text-emerald-800" : "bg-rose-100 text-rose-800";
    const sampleImg = d.sample_url 
      ? `<img src="${d.sample_url}" alt="${d.condition}" class="w-full h-44 object-cover bg-slate-100">`
      : `<div class="w-full h-44 bg-slate-100 flex items-center justify-center text-slate-400"><i data-lucide="image" class="w-10 h-10"></i></div>`;

    card.innerHTML = `
      ${sampleImg}
      <div class="p-5 flex-1 flex flex-col justify-between space-y-3">
        <div class="space-y-1">
          <div class="flex items-center justify-between">
            <span class="px-2.5 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wider ${badgeBg}">
              ${d.is_healthy ? "Healthy" : d.category}
            </span>
            <span class="text-xs text-slate-400 font-medium">${d.severity || "None"}</span>
          </div>
          <h3 class="font-display font-bold text-lg text-slate-900">${d.plant}</h3>
          <h4 class="text-sm font-semibold text-brand-700">${d.condition}</h4>
          <p class="text-xs text-slate-500 italic">Pathogen: ${d.pathogen}</p>
        </div>
        <button onclick="viewDiseaseDetailsModal('${d.class_id}')" class="w-full py-2 px-3 rounded-xl border border-slate-200 hover:bg-brand-50 hover:text-brand-700 hover:border-brand-300 text-xs font-semibold text-slate-700 transition flex items-center justify-center gap-1.5">
          <i data-lucide="external-link" class="w-3.5 h-3.5"></i>
          View Symptoms & Treatments
        </button>
      </div>
    `;
    container.appendChild(card);
  });
  if (window.lucide) lucide.createIcons();
}

async function viewDiseaseDetailsModal(classId) {
  try {
    const res = await fetch(`/api/diseases/${classId}`);
    if (!res.ok) return;
    const data = await res.json();
    data.confidence = 100.0;
    data.top_predictions = [];
    renderDiagnosisResult(data);
    switchTab("diagnose");
    window.scrollTo({ top: 300, behavior: "smooth" });
  } catch (e) {
    console.error("Error viewing disease:", e);
  }
}

// Load Scan History
async function loadScanHistory() {
  try {
    const [scansRes, statsRes] = await Promise.all([
      fetch("/api/history"),
      fetch("/api/stats")
    ]);

    if (statsRes.ok) {
      const stats = await statsRes.json();
      renderHistoryStats(stats);
    }

    if (scansRes.ok) {
      const scans = await scansRes.json();
      renderHistoryTable(scans);
    }
  } catch (err) {
    console.error("Error loading history:", err);
  }
}

function renderHistoryStats(stats) {
  const row = document.getElementById("history-stats-row");
  row.innerHTML = `
    <div class="bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
      <span class="text-xs font-bold uppercase text-slate-400">Total Scans Logged</span>
      <p class="text-2xl font-display font-extrabold text-slate-800 mt-1">${stats.total_scans}</p>
    </div>
    <div class="bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
      <span class="text-xs font-bold uppercase text-emerald-600">Healthy Leaves</span>
      <p class="text-2xl font-display font-extrabold text-emerald-600 mt-1">${stats.healthy_scans}</p>
    </div>
    <div class="bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
      <span class="text-xs font-bold uppercase text-rose-600">Infections Identified</span>
      <p class="text-2xl font-display font-extrabold text-rose-600 mt-1">${stats.diseased_scans}</p>
    </div>
  `;
}

function renderHistoryTable(scans) {
  const tbody = document.getElementById("history-table-body");
  const emptyMsg = document.getElementById("history-empty-msg");
  tbody.innerHTML = "";

  if (scans.length === 0) {
    emptyMsg.classList.remove("hidden");
    return;
  }
  emptyMsg.classList.add("hidden");

  scans.forEach(s => {
    const tr = document.createElement("tr");
    tr.className = "hover:bg-slate-50 transition";
    const statusBadge = s.is_healthy
      ? `<span class="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-100 text-emerald-800">Healthy</span>`
      : `<span class="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-rose-100 text-rose-800">Infected</span>`;

    tr.innerHTML = `
      <td class="py-3 px-4 text-xs text-slate-500 whitespace-nowrap">${s.timestamp}</td>
      <td class="py-3 px-4">
        <img src="${s.image_url}" alt="Leaf" class="w-10 h-10 object-cover rounded-lg border border-slate-200 bg-slate-100">
      </td>
      <td class="py-3 px-4">
        <p class="font-semibold text-slate-800">${s.plant_name}</p>
        <p class="text-xs text-slate-500">${s.condition}</p>
      </td>
      <td class="py-3 px-4">
        <span class="font-bold text-brand-700">${s.confidence.toFixed(1)}%</span>
      </td>
      <td class="py-3 px-4">${statusBadge}</td>
      <td class="py-3 px-4 text-right">
        <button onclick="deleteScanRecord(${s.id})" class="p-1.5 text-slate-400 hover:text-red-600 rounded-lg hover:bg-red-50 transition" title="Delete entry">
          <i data-lucide="trash-2" class="w-4 h-4"></i>
        </button>
      </td>
    `;
    tbody.appendChild(tr);
  });
  if (window.lucide) lucide.createIcons();
}

async function deleteScanRecord(scanId) {
  if (!confirm("Are you sure you want to delete this scan record?")) return;
  try {
    const res = await fetch(`/api/history/${scanId}`, { method: "DELETE" });
    if (res.ok) {
      loadScanHistory();
    }
  } catch (e) {
    console.error("Error deleting scan:", e);
  }
}

// Load Model Evaluation Metrics
async function loadMetricsReport() {
  try {
    const res = await fetch("/api/metrics");
    if (!res.ok) return;
    const data = await res.json();
    if (data.status === "pending_or_training") return;

    document.getElementById("kpi-acc").textContent = `${data.overall_accuracy}%`;
    document.getElementById("kpi-f1").textContent = `${data.macro_f1_score}%`;
    document.getElementById("kpi-prec").textContent = `${data.macro_precision}%`;
    document.getElementById("kpi-rec").textContent = `${data.macro_recall}%`;

    // Render Per-Class Table
    const tbody = document.getElementById("per-class-table-body");
    tbody.innerHTML = "";
    data.per_class_metrics.forEach(row => {
      const tr = document.createElement("tr");
      tr.className = "hover:bg-slate-50 transition";
      const statusBadge = row.is_healthy
        ? `<span class="px-2 py-0.5 rounded-full text-xs font-semibold bg-emerald-100 text-emerald-800">Healthy</span>`
        : `<span class="px-2 py-0.5 rounded-full text-xs font-semibold bg-amber-100 text-amber-800">Diseased</span>`;

      tr.innerHTML = `
        <td class="py-2.5 px-4 font-semibold text-slate-800">${row.display_name}</td>
        <td class="py-2.5 px-4">${statusBadge}</td>
        <td class="py-2.5 px-4 font-medium">${row.precision}%</td>
        <td class="py-2.5 px-4 font-medium">${row.recall}%</td>
        <td class="py-2.5 px-4 font-bold text-brand-700">${row.f1_score}%</td>
        <td class="py-2.5 px-4 text-slate-500">${row.support}</td>
      `;
      tbody.appendChild(tr);
    });

    // Render Confusion Matrix
    renderConfusionMatrix(data.classes, data.confusion_matrix);
  } catch (err) {
    console.error("Error loading metrics:", err);
  }
}

function renderConfusionMatrix(classes, matrix) {
  const wrapper = document.getElementById("confusion-matrix-wrapper");
  if (!matrix || matrix.length === 0) return;

  let tableHtml = `<table class="border-collapse text-center"><thead><tr><th class="matrix-header">Actual \\ Pred</th>`;
  classes.forEach(c => {
    const short = c.split("___").pop().replace(/_/g, " ").slice(0, 8);
    tableHtml += `<th class="matrix-header" title="${c}">${short}</th>`;
  });
  tableHtml += `</tr></thead><tbody>`;

  matrix.forEach((row, i) => {
    const rowName = classes[i].split("___").pop().replace(/_/g, " ").slice(0, 10);
    tableHtml += `<tr><td class="matrix-header text-left" title="${classes[i]}">${rowName}</td>`;
    row.forEach((val, j) => {
      let bg = "bg-slate-50 text-slate-400";
      if (i === j && val > 0) {
        bg = "bg-brand-600 text-white font-bold";
      } else if (val > 0) {
        bg = "bg-rose-100 text-rose-700";
      }
      tableHtml += `<td class="matrix-cell ${bg}">${val}</td>`;
    });
    tableHtml += `</tr>`;
  });
  tableHtml += `</tbody></table>`;
  wrapper.innerHTML = tableHtml;
}

// About Modal
function openAboutModal() {
  document.getElementById("about-modal").classList.remove("hidden");
}

function closeAboutModal() {
  document.getElementById("about-modal").classList.add("hidden");
}
