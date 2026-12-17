(() => {
  "use strict";

  const MAX_BYTES = 10 * 1024 * 1024;
  const ALLOWED_TYPES = new Set(["image/jpeg", "image/png", "image/webp"]);
  const HISTORY_KEY = "padi_cnn_history_v1";
  const MAX_HISTORY = 9;

  let selectedFile = null;
  let previewObjectUrl = null;

  const navTabs = Array.from(document.querySelectorAll(".nav-tab"));
  const viewPanels = Array.from(document.querySelectorAll(".view-panel"));
  const brandWordmark = document.querySelector(".brand-wordmark");

  const uploadForm = document.getElementById("upload-form");
  const dropzone = document.getElementById("dropzone");
  const imageInput = document.getElementById("image-input");
  const dropzoneEmpty = document.getElementById("dropzone-empty");
  const previewWrap = document.getElementById("preview-wrap");
  const previewImg = document.getElementById("preview-img");
  const previewFilename = document.getElementById("preview-filename");
  const btnClearImage = document.getElementById("btn-clear-image");
  const uploadInlineError = document.getElementById("upload-inline-error");
  const btnClassify = document.getElementById("btn-classify");

  const statusAnnouncer = document.getElementById("status-announcer");
  const resultTiming = document.getElementById("result-timing");
  const stateEmpty = document.getElementById("state-empty");
  const stateLoading = document.getElementById("state-loading");
  const stateError = document.getElementById("state-error");
  const stateResult = document.getElementById("state-result");
  const errorMessageText = document.getElementById("error-message-text");
  const btnRetryError = document.getElementById("btn-retry-error");

  const resultBanner = document.getElementById("result-banner");
  const resultStatusTag = document.getElementById("result-status-tag");
  const resultLabelId = document.getElementById("result-label-id");
  const resultClassEn = document.getElementById("result-class-en");
  const resultConfidenceCaption = document.getElementById("result-confidence-caption");
  const resultConfidenceValue = document.getElementById("result-confidence-value");
  const lowConfidenceWarning = document.getElementById("low-confidence-warning");
  const probList = document.getElementById("prob-list");
  const guidanceSection = document.getElementById("guidance-section");
  const guidancePathogen = document.getElementById("guidance-pathogen");
  const guidanceSummary = document.getElementById("guidance-summary");
  const guidanceSymptoms = document.getElementById("guidance-symptoms");
  const guidanceActions = document.getElementById("guidance-actions");
  const guidanceDisclaimer = document.getElementById("guidance-disclaimer");

  const historyEmpty = document.getElementById("history-empty");
  const historyList = document.getElementById("history-list");
  const btnClearHistory = document.getElementById("btn-clear-history");

  const lightbox = document.getElementById("chart-lightbox");
  const lightboxTitle = document.getElementById("lightbox-title");
  const lightboxCaption = document.getElementById("lightbox-caption");
  const lightboxImg = document.getElementById("lightbox-img");
  const lightboxClose = document.getElementById("lightbox-close");
  let lastLightboxTrigger = null;

  function announce(message) {
    statusAnnouncer.textContent = "";
    requestAnimationFrame(() => {
      statusAnnouncer.textContent = message;
    });
  }

  function formatPercent(value) {
    return `${Number(value).toFixed(2).replace(".", ",")}%`;
  }

  function bindTablist(tabs, panels, onActivate) {
    tabs.forEach((tab, index) => {
      tab.addEventListener("click", () => activateTab(tabs, panels, index, onActivate));
      tab.addEventListener("keydown", (event) => {
        let nextIndex = null;
        if (event.key === "ArrowRight") nextIndex = (index + 1) % tabs.length;
        else if (event.key === "ArrowLeft") nextIndex = (index - 1 + tabs.length) % tabs.length;
        else if (event.key === "Home") nextIndex = 0;
        else if (event.key === "End") nextIndex = tabs.length - 1;
        if (nextIndex !== null) {
          event.preventDefault();
          activateTab(tabs, panels, nextIndex, onActivate);
          tabs[nextIndex].focus();
        }
      });
    });
  }

  function activateTab(tabs, panels, activeIdx, onActivate) {
    tabs.forEach((tab, idx) => {
      const selected = idx === activeIdx;
      tab.setAttribute("aria-selected", String(selected));
      tab.tabIndex = selected ? 0 : -1;
      const targetId = tab.getAttribute("aria-controls");
      const panel = panels.find((p) => p.id === targetId);
      if (panel) panel.hidden = !selected;
    });
    if (typeof onActivate === "function") onActivate(tabs[activeIdx]);
  }

  bindTablist(navTabs, viewPanels);

  if (brandWordmark) {
    brandWordmark.addEventListener("click", (event) => {
      event.preventDefault();
      activateTab(navTabs, viewPanels, 0);
    });
  }

  function showResultState(mode) {
    stateEmpty.hidden = mode !== "empty";
    stateLoading.hidden = mode !== "loading";
    stateError.hidden = mode !== "error";
    stateResult.hidden = mode !== "result";
    if (mode !== "result") {
      resultTiming.hidden = true;
    }
  }

  function setUploadError(message) {
    if (!message) {
      uploadInlineError.hidden = true;
      uploadInlineError.textContent = "";
      return;
    }
    uploadInlineError.textContent = message;
    uploadInlineError.hidden = false;
  }

  function clearSelectedFile() {
    selectedFile = null;
    imageInput.value = "";
    if (previewObjectUrl) {
      URL.revokeObjectURL(previewObjectUrl);
      previewObjectUrl = null;
    }
    previewImg.removeAttribute("src");
    previewWrap.hidden = true;
    dropzoneEmpty.hidden = false;
    btnClassify.disabled = true;
    setUploadError("");
  }

  function handleChosenFile(file) {
    setUploadError("");
    if (!file) return;

    if (file.type && !ALLOWED_TYPES.has(file.type)) {
      setUploadError("Format berkas tidak didukung. Pilih foto JPG, PNG, atau WEBP.");
      return;
    }
    if (file.size > MAX_BYTES) {
      setUploadError("Ukuran foto melebihi batas 10 MB. Pilih berkas yang lebih kecil.");
      return;
    }
    if (file.size === 0) {
      setUploadError("Berkas foto kosong (0 byte). Pilih foto lain.");
      return;
    }

    selectedFile = file;
    if (previewObjectUrl) URL.revokeObjectURL(previewObjectUrl);
    previewObjectUrl = URL.createObjectURL(file);

    previewImg.src = previewObjectUrl;
    previewFilename.textContent = file.name;
    dropzoneEmpty.hidden = true;
    previewWrap.hidden = false;
    btnClassify.disabled = false;
  }

  imageInput.addEventListener("change", () => {
    if (imageInput.files && imageInput.files[0]) {
      handleChosenFile(imageInput.files[0]);
    }
  });

  btnClearImage.addEventListener("click", () => {
    clearSelectedFile();
    showResultState("empty");
  });

  ["dragenter", "dragover"].forEach((evtName) => {
    dropzone.addEventListener(evtName, (event) => {
      event.preventDefault();
      dropzone.classList.add("is-dragover");
    });
  });

  ["dragleave", "drop"].forEach((evtName) => {
    dropzone.addEventListener(evtName, (event) => {
      event.preventDefault();
      dropzone.classList.remove("is-dragover");
    });
  });

  dropzone.addEventListener("drop", (event) => {
    const dropped = event.dataTransfer && event.dataTransfer.files && event.dataTransfer.files[0];
    if (dropped) handleChosenFile(dropped);
  });

  async function createThumbnailDataUrl(imgSrc) {
    return new Promise((resolve) => {
      const img = new Image();
      img.onload = () => {
        const size = 96;
        const canvas = document.createElement("canvas");
        canvas.width = size;
        canvas.height = size;
        const ctx = canvas.getContext("2d");
        const scale = Math.max(size / img.width, size / img.height);
        const w = img.width * scale;
        const h = img.height * scale;
        ctx.drawImage(img, (size - w) / 2, (size - h) / 2, w, h);
        try {
          resolve(canvas.toDataURL("image/jpeg", 0.72));
        } catch {
          resolve("");
        }
      };
      img.onerror = () => resolve("");
      img.src = imgSrc;
    });
  }

  function renderResult(data, previewSrcForHistory, saveToHistory = true) {
    const isRejected = !data.is_confident || data.severity === "rejected";
    const isHealthy = !isRejected && data.severity === "healthy";
    resultBanner.classList.toggle("is-healthy", isHealthy);
    resultBanner.classList.toggle("is-disease", !isRejected && !isHealthy);
    resultBanner.classList.toggle("is-rejected", isRejected);

    if (isRejected) {
      resultStatusTag.textContent = data.short_tag || "Tidak Terdeteksi";
      resultStatusTag.className = "status-tag tag-rejected";
      resultLabelId.textContent = data.label_id || "Tidak terdeteksi sebagai daun padi";
      resultClassEn.textContent = `Di bawah ambang batas ${data.threshold || 60}% (foto kemungkinan bukan daun padi)`;
      resultConfidenceCaption.textContent = "Skor tertinggi";
    } else {
      resultStatusTag.textContent = data.short_tag || (isHealthy ? "Kondisi Normal" : "Terdeteksi Penyakit");
      resultStatusTag.className = `status-tag ${isHealthy ? "tag-healthy" : "tag-disease"}`;
      resultLabelId.textContent = data.label_id || data.predicted_class;
      resultClassEn.textContent = `Kelas model: ${data.predicted_class}`;
      resultConfidenceCaption.textContent = "Tingkat keyakinan";
    }
    resultConfidenceValue.textContent = formatPercent(data.confidence);

    const dims = data.image_info ? `${data.image_info.width}x${data.image_info.height} px` : "";
    resultTiming.textContent = `${data.inference_ms} ms${dims ? ` · ${dims}` : ""}`;
    resultTiming.hidden = false;

    lowConfidenceWarning.hidden = !isRejected;

    probList.textContent = "";
    (data.probabilities || []).forEach((item) => {
      const li = document.createElement("li");
      li.className = "prob-row";
      if (!isRejected && item.is_top) {
        li.classList.add("is-top");
        if (item.severity !== "healthy") li.classList.add("is-disease");
      }

      const topRow = document.createElement("div");
      topRow.className = "prob-row-top";

      const nameEl = document.createElement("span");
      nameEl.className = "prob-name";
      nameEl.textContent = `${item.label_id} (${item.class_name})`;

      const valEl = document.createElement("span");
      valEl.className = "prob-value";
      valEl.textContent = formatPercent(item.probability);

      topRow.append(nameEl, valEl);

      const track = document.createElement("div");
      track.className = "prob-track";
      const fill = document.createElement("div");
      fill.className = "prob-fill";
      fill.style.width = `${Math.max(0, Math.min(100, item.probability))}%`;
      track.appendChild(fill);

      li.append(topRow, track);
      probList.appendChild(li);
    });

    if (isRejected || !data.guidance) {
      guidanceSection.hidden = true;
    } else {
      const g = data.guidance;
      guidancePathogen.textContent = g.pathogen || "-";
      guidanceSummary.textContent = g.summary || "";

      guidanceSymptoms.textContent = "";
      (g.symptoms || []).forEach((text) => {
        const li = document.createElement("li");
        li.textContent = text;
        guidanceSymptoms.appendChild(li);
      });

      guidanceActions.textContent = "";
      (g.actions || []).forEach((text) => {
        const li = document.createElement("li");
        li.textContent = text;
        guidanceActions.appendChild(li);
      });

      guidanceDisclaimer.textContent = g.disclaimer || "";
      guidanceSection.hidden = false;
    }

    showResultState("result");
    if (isRejected) {
      announce(`Tidak terdeteksi sebagai daun padi. Skor tertinggi ${formatPercent(data.confidence)}.`);
    } else {
      announce(`Hasil klasifikasi: ${data.label_id}, keyakinan ${formatPercent(data.confidence)}.`);
    }

    if (saveToHistory) {
      recordHistory(data, previewSrcForHistory);
    }
  }

  function showApiError(message) {
    errorMessageText.textContent = message;
    showResultState("error");
    announce(`Gagal: ${message}`);
  }

  async function submitImageBlob(blob, filename, previewSrc) {
    btnClassify.disabled = true;
    showResultState("loading");
    announce("Memproses foto daun padi...");

    const formData = new FormData();
    formData.append("image", blob, filename);

    let payload;
    try {
      const response = await fetch("/api/predict", {
        method: "POST",
        body: formData,
      });
      payload = await response.json().catch(() => ({}));
      if (!response.ok) {
        showApiError(payload.error || "Server menolak permintaan. Periksa format foto lalu coba lagi.");
        return;
      }
    } catch {
      showApiError("Tidak dapat terhubung ke server. Periksa koneksi internet lalu coba lagi.");
      return;
    } finally {
      btnClassify.disabled = !selectedFile;
    }

    renderResult(payload, previewSrc, true);
  }

  uploadForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!selectedFile) {
      setUploadError("Pilih foto daun padi terlebih dahulu sebelum menjalankan klasifikasi.");
      return;
    }
    await submitImageBlob(selectedFile, selectedFile.name, previewObjectUrl);
  });

  async function runSamplePrediction(slug, sampleSrc, sampleName) {
    activateTab(navTabs, viewPanels, 0);
    setUploadError("");

    if (previewObjectUrl) {
      URL.revokeObjectURL(previewObjectUrl);
      previewObjectUrl = null;
    }
    selectedFile = null;
    imageInput.value = "";
    previewImg.src = sampleSrc;
    previewFilename.textContent = sampleName;
    dropzoneEmpty.hidden = true;
    previewWrap.hidden = false;
    btnClassify.disabled = true;

    showResultState("loading");
    announce(`Menguji foto contoh ${sampleName}...`);

    let payload;
    try {
      const response = await fetch(`/api/predict-sample/${encodeURIComponent(slug)}`, {
        method: "POST",
      });
      payload = await response.json().catch(() => ({}));
      if (!response.ok) {
        showApiError(payload.error || "Gagal menjalankan prediksi pada foto contoh.");
        return;
      }
    } catch {
      showApiError("Koneksi ke server terputus. Periksa koneksi internet lalu coba lagi.");
      return;
    }

    renderResult(payload, sampleSrc, true);
  }

  document.querySelectorAll(".sample-btn, .btn-try-from-guide").forEach((button) => {
    button.addEventListener("click", () => {
      const { sampleSlug, sampleSrc, sampleName } = button.dataset;
      runSamplePrediction(sampleSlug, sampleSrc, sampleName);
    });
  });

  btnRetryError.addEventListener("click", () => {
    showResultState("empty");
    imageInput.focus();
  });

  /* Session History (localStorage) */
  function readHistory() {
    try {
      const raw = localStorage.getItem(HISTORY_KEY);
      const parsed = raw ? JSON.parse(raw) : [];
      return Array.isArray(parsed) ? parsed : [];
    } catch {
      return [];
    }
  }

  function saveHistory(items) {
    try {
      localStorage.setItem(HISTORY_KEY, JSON.stringify(items));
    } catch {
      // Ignore quota errors on restricted storage modes.
    }
  }

  async function recordHistory(resultData, previewSrc) {
    const thumb = previewSrc ? await createThumbnailDataUrl(previewSrc) : "";
    const entry = {
      id: `${Date.now()}-${Math.random().toString(16).slice(2, 6)}`,
      timestamp: new Date().toLocaleTimeString("id-ID", { hour: "2-digit", minute: "2-digit", second: "2-digit" }),
      sourceName: resultData.source_name || "Foto daun padi",
      thumb,
      result: resultData,
    };
    const items = [entry, ...readHistory()].slice(0, MAX_HISTORY);
    saveHistory(items);
    renderHistory();
  }

  function renderHistory() {
    const items = readHistory();
    historyList.textContent = "";

    if (items.length === 0) {
      historyEmpty.hidden = false;
      historyList.hidden = true;
      btnClearHistory.hidden = true;
      return;
    }

    historyEmpty.hidden = true;
    historyList.hidden = false;
    btnClearHistory.hidden = false;

    items.forEach((entry) => {
      const li = document.createElement("li");
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "history-item-btn";

      if (entry.thumb) {
        const img = document.createElement("img");
        img.className = "history-thumb";
        img.src = entry.thumb;
        img.alt = "";
        img.width = 48;
        img.height = 48;
        btn.appendChild(img);
      }

      const info = document.createElement("span");
      info.className = "history-info";

      const title = document.createElement("span");
      title.className = "history-title";
      title.textContent = entry.result.label_id || entry.result.predicted_class;

      const meta = document.createElement("span");
      meta.className = "history-meta";
      meta.textContent = `${entry.timestamp} · ${entry.sourceName}`;

      info.append(title, meta);

      const score = document.createElement("span");
      score.className = "history-score";
      score.textContent = formatPercent(entry.result.confidence);

      btn.append(info, score);
      btn.addEventListener("click", () => {
        renderResult(entry.result, "", false);
        stateResult.scrollIntoView({ behavior: "smooth", block: "nearest" });
      });

      li.appendChild(btn);
      historyList.appendChild(li);
    });
  }

  btnClearHistory.addEventListener("click", () => {
    saveHistory([]);
    renderHistory();
    announce("Riwayat pemeriksaan sesi telah dihapus.");
  });

  /* Evaluation chart lightbox using native <dialog> */
  if (lightbox && typeof lightbox.showModal === "function") {
    document.querySelectorAll(".chart-zoom-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        lastLightboxTrigger = btn;
        lightboxTitle.textContent = btn.dataset.lightboxTitle || "";
        lightboxCaption.textContent = btn.dataset.lightboxCaption || "";
        lightboxImg.src = btn.dataset.lightboxSrc || "";
        lightboxImg.alt = btn.dataset.lightboxTitle || "";
        lightbox.showModal();
        lightboxClose.focus();
      });
    });

    lightboxClose.addEventListener("click", () => lightbox.close());

    lightbox.addEventListener("click", (event) => {
      if (event.target === lightbox) lightbox.close();
    });

    lightbox.addEventListener("close", () => {
      if (lastLightboxTrigger) {
        lastLightboxTrigger.focus();
        lastLightboxTrigger = null;
      }
    });
  }

  renderHistory();
  showResultState("empty");
})();
