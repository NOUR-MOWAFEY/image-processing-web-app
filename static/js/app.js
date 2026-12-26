(() => {
  const GOAL_ICONS = {
    grayscale: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" width="16" height="16"><circle cx="12" cy="12" r="9"/><path d="M12 3a9 9 0 000 18z" fill="currentColor"/></svg>`,
    binary: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" width="16" height="16"><rect x="3" y="3" width="18" height="18" rx="3"/><path d="M12 3v18H6a3 3 0 01-3-3V6a3 3 0 013-3z" fill="currentColor"/></svg>`,
    brightness: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" width="16" height="16"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M4.9 4.9l1.4 1.4m11.4 11.4l1.4 1.4M2 12h2m16 0h2M4.9 19.1l1.4-1.4m11.4-11.4l1.4-1.4"/></svg>`,
    contrast: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" width="16" height="16"><path d="M4 18h16M4 14l4-4 4 3 4-6 4 5"/></svg>`,
    gamma: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" width="16" height="16"><path d="M4 20Q8 6 20 4"/><line x1="4" y1="20" x2="20" y2="20"/><line x1="4" y1="4" x2="4" y2="20"/></svg>`,
    denoise: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" width="16" height="16"><path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/></svg>`,
    blur: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" width="16" height="16"><circle cx="12" cy="12" r="8" stroke-dasharray="3 3"/><circle cx="12" cy="12" r="3"/></svg>`,
    edges: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" width="16" height="16"><polygon points="12 3 21 19 3 19"/></svg>`,
    sharpen: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" width="16" height="16"><path d="M12 2L4 20l8-5 8 5z"/></svg>`,
    frequency: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" width="16" height="16"><path d="M2 12c2-6 4-6 6 0s4 6 6 0 4-6 6 0 2 0 2 0"/></svg>`,
    segment: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" width="16" height="16"><rect x="3" y="3" width="8" height="8" rx="2"/><rect x="13" y="13" width="8" height="8" rx="2"/><circle cx="17" cy="7" r="4"/><circle cx="7" cy="17" r="4"/></svg>`,
  };

  const state = {
    catalog: [],
    selectedGoalId: null,
    selectedModeId: null,
    paramValues: {},
    originalFileName: "",
    originalDataUrl: null,
    originalInfo: null,
    currentInputDataUrl: null,
    currentInputInfo: null,
    resultDataUrl: null,
    resultInfo: null,
    history: [],
    viewMode: "side-by-side",
    busy: false,
  };

  const el = {
    imageInput: document.getElementById("imageInput"),
    dropZone: document.getElementById("dropZone"),
    uploadInfo: document.getElementById("uploadInfo"),
    uploadFileName: document.getElementById("uploadFileName"),
    uploadMeta: document.getElementById("uploadMeta"),
    goalList: document.getElementById("goalList"),
    goalDescription: document.getElementById("goalDescription"),
    modeWrapper: document.getElementById("modeWrapper"),
    modeSelect: document.getElementById("modeSelect"),
    paramsContainer: document.getElementById("paramsContainer"),
    chainToggle: document.getElementById("chainToggle"),
    btnApply: document.getElementById("btnApply"),
    btnSample: document.getElementById("btnSample"),
    btnReset: document.getElementById("btnReset"),
    btnUndo: document.getElementById("btnUndo"),
    btnUseResult: document.getElementById("btnUseResult"),
    btnDownload: document.getElementById("btnDownload"),
    noiseStrength: document.getElementById("noiseStrength"),
    noiseStrengthValue: document.getElementById("noiseStrengthValue"),
    btnSaltPepper: document.getElementById("btnSaltPepper"),
    btnGaussianNoise: document.getElementById("btnGaussianNoise"),
    errorBanner: document.getElementById("errorBanner"),
    historyBar: document.getElementById("historyBar"),
    historyChips: document.getElementById("historyChips"),
    sourceCardTitle: document.getElementById("sourceCardTitle"),
    sourceInfo: document.getElementById("sourceInfo"),
    resultInfo: document.getElementById("resultInfo"),
    originalEmpty: document.getElementById("originalEmpty"),
    originalImg: document.getElementById("originalImg"),
    resultEmpty: document.getElementById("resultEmpty"),
    resultImg: document.getElementById("resultImg"),
    sideBySideView: document.getElementById("sideBySideView"),
    splitView: document.getElementById("splitView"),
    splitOriginal: document.getElementById("splitOriginal"),
    splitResult: document.getElementById("splitResult"),
    splitOverlay: document.getElementById("splitOverlay"),
    splitDivider: document.getElementById("splitDivider"),
    splitRange: document.getElementById("splitRange"),
    splitInfo: document.getElementById("splitInfo"),
    algoCard: document.getElementById("algoCard"),
    algoName: document.getElementById("algoName"),
    algoSection: document.getElementById("algoSection"),
    autoGrayBadge: document.getElementById("autoGrayBadge"),
    histogramSection: document.getElementById("histogramSection"),
    histOriginalCanvas: document.getElementById("histOriginalCanvas"),
    histResultCanvas: document.getElementById("histResultCanvas"),
  };

  function showError(message) {
    if (!message) {
      el.errorBanner.classList.add("hidden");
      el.errorBanner.textContent = "";
      return;
    }
    el.errorBanner.textContent = message;
    el.errorBanner.classList.remove("hidden");
  }

  function setBusy(isBusy) {
    state.busy = isBusy;
    const spinner = el.btnApply.querySelector(".spinner");
    const label = el.btnApply.querySelector(".btn-label");
    spinner.classList.toggle("hidden", !isBusy);
    label.textContent = isBusy ? "Processing…" : "Apply";
    updateButtons();
  }

  function updateButtons() {
    const hasImage = Boolean(state.currentInputDataUrl);
    const hasResult = Boolean(state.resultDataUrl);

    el.btnApply.disabled = !hasImage || !state.selectedGoalId || state.busy;
    el.btnSaltPepper.disabled = !hasImage || state.busy;
    el.btnGaussianNoise.disabled = !hasImage || state.busy;
    el.btnReset.disabled = !hasImage || state.busy;
    el.btnUndo.disabled = state.history.length === 0 || state.busy;
    el.btnUseResult.disabled = !hasResult || state.busy;
    el.btnDownload.disabled = !hasResult || state.busy;
  }

  function formatInfo(info) {
    if (!info) return "No image";
    return `${info.width}×${info.height} • ${info.mode}`;
  }

  function getSelectedGoal() {
    return state.catalog.find((g) => g.id === state.selectedGoalId) || null;
  }

  function getSelectedMode() {
    const goal = getSelectedGoal();
    if (!goal) return null;
    return goal.modes.find((m) => m.id === state.selectedModeId) || goal.modes[0] || null;
  }

  function renderGoals() {
    el.goalList.innerHTML = "";
    state.catalog.forEach((goal) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "goal-btn" + (goal.id === state.selectedGoalId ? " active" : "");
      btn.setAttribute("role", "radio");
      btn.setAttribute("aria-checked", goal.id === state.selectedGoalId ? "true" : "false");
      btn.innerHTML = `
        <span class="goal-icon">${GOAL_ICONS[goal.id] || ""}</span>
        <span>${goal.label}</span>
      `;
      btn.addEventListener("click", () => selectGoal(goal.id));
      el.goalList.appendChild(btn);
    });
  }

  function selectGoal(goalId) {
    state.selectedGoalId = goalId;
    const goal = getSelectedGoal();
    state.selectedModeId = goal ? goal.default_mode : null;
    state.paramValues = {};
    renderGoals();
    renderOptions();
    updateButtons();
  }

  function renderOptions() {
    const goal = getSelectedGoal();
    const mode = getSelectedMode();
    if (!goal || !mode) return;

    el.goalDescription.textContent = goal.description;

    if (goal.modes.length > 1) {
      el.modeWrapper.classList.remove("hidden");
      el.modeSelect.innerHTML = "";
      goal.modes.forEach((m) => {
        const opt = document.createElement("option");
        opt.value = m.id;
        opt.textContent = m.label;
        opt.selected = m.id === state.selectedModeId;
        el.modeSelect.appendChild(opt);
      });
    } else {
      el.modeWrapper.classList.add("hidden");
    }

    el.paramsContainer.innerHTML = "";
    mode.params.forEach((p) => {
      const currentVal = state.paramValues[p.name] ?? p.default;
      state.paramValues[p.name] = currentVal;

      const wrap = document.createElement("div");
      wrap.className = "param-item";

      const header = document.createElement("div");
      header.className = "slider-header";

      const label = document.createElement("label");
      label.className = "field-label";
      label.htmlFor = `param-${p.name}`;
      label.textContent = p.label;

      const valueSpan = document.createElement("span");
      valueSpan.className = "slider-value";
      valueSpan.textContent = formatParamValue(p, currentVal);

      header.append(label, valueSpan);

      const slider = document.createElement("input");
      slider.type = "range";
      slider.id = `param-${p.name}`;
      slider.min = p.min;
      slider.max = p.max;
      slider.step = p.step;
      slider.value = currentVal;

      slider.addEventListener("input", () => {
        const num = Number(slider.value);
        state.paramValues[p.name] = num;
        valueSpan.textContent = formatParamValue(p, num);
      });

      wrap.append(header, slider);

      if (p.hint) {
        const hint = document.createElement("p");
        hint.className = "param-hint";
        hint.textContent = p.hint;
        wrap.appendChild(hint);
      }

      el.paramsContainer.appendChild(wrap);
    });
  }

  function formatParamValue(param, val) {
    if (param.name === "kernel_size") return `${val}×${val}`;
    if (Number.isInteger(param.step)) return String(val);
    return Number(val).toFixed(2).replace(/0+$/, "").replace(/\.$/, "");
  }

  function loadFile(file) {
    if (!file) return;
    if (!file.type.startsWith("image/")) {
      showError("Please choose a JPG or PNG image file.");
      return;
    }

    const reader = new FileReader();
    reader.onload = () => {
      const dataUrl = reader.result;
      const probe = new Image();
      probe.onload = () => {
        setOriginalImage(dataUrl, file.name, {
          width: probe.naturalWidth,
          height: probe.naturalHeight,
          mode: "Auto",
        });
      };
      probe.onerror = () => showError("Could not decode the selected image.");
      probe.src = dataUrl;
    };
    reader.readAsDataURL(file);
  }

  function setOriginalImage(dataUrl, fileName, info) {
    showError("");
    state.originalDataUrl = dataUrl;
    state.originalFileName = fileName;
    state.originalInfo = info;
    state.currentInputDataUrl = dataUrl;
    state.currentInputInfo = info;
    state.resultDataUrl = null;
    state.resultInfo = null;
    state.history = [];

    el.uploadFileName.textContent = fileName;
    el.uploadMeta.textContent = formatInfo(info);
    el.uploadInfo.classList.remove("hidden");

    el.originalImg.src = dataUrl;
    el.originalImg.classList.remove("hidden");
    el.originalEmpty.classList.add("hidden");
    el.sourceCardTitle.textContent = "Original";
    el.sourceInfo.textContent = formatInfo(info);

    el.resultImg.classList.add("hidden");
    el.resultEmpty.classList.remove("hidden");
    el.resultInfo.textContent = "Waiting";

    el.algoCard.classList.add("hidden");
    el.histogramSection.classList.add("hidden");
    renderHistory();
    updateSplitImages();
    updateButtons();
  }

  function renderHistory() {
    if (state.history.length === 0) {
      el.historyBar.classList.add("hidden");
      return;
    }
    el.historyBar.classList.remove("hidden");
    el.historyChips.innerHTML = "";

    const originChip = document.createElement("span");
    originChip.className = "chip";
    originChip.textContent = "Original";
    el.historyChips.appendChild(originChip);

    state.history.forEach((step, idx) => {
      const arrow = document.createElement("span");
      arrow.className = "chip-arrow";
      arrow.textContent = "→";
      el.historyChips.appendChild(arrow);

      const chip = document.createElement("span");
      chip.className = "chip" + (idx === state.history.length - 1 ? " chip-latest" : "");

      const text = document.createElement("span");
      text.textContent = step.label;
      chip.appendChild(text);

      const removeBtn = document.createElement("button");
      removeBtn.type = "button";
      removeBtn.className = "chip-remove";
      removeBtn.textContent = "×";
      removeBtn.title = `Remove ${step.label}`;
      removeBtn.setAttribute("aria-label", `Remove ${step.label}`);
      removeBtn.disabled = state.busy;
      removeBtn.addEventListener("click", () => removeStep(idx));
      chip.appendChild(removeBtn);

      el.historyChips.appendChild(chip);
    });
  }

  function drawHistogram(canvas, bins, color) {
    if (!bins || !bins.length) return;
    const ctx = canvas.getContext("2d");
    const w = canvas.width;
    const h = canvas.height;
    ctx.clearRect(0, 0, w, h);

    ctx.strokeStyle = "#e2e8f0";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(0, h - 1);
    ctx.lineTo(w, h - 1);
    ctx.moveTo(0, Math.round(h / 2));
    ctx.lineTo(w, Math.round(h / 2));
    ctx.stroke();

    const maxVal = Math.max(...bins, 1);
    const barW = w / bins.length;
    ctx.fillStyle = color;

    for (let i = 0; i < bins.length; i++) {
      const barH = (bins[i] / maxVal) * (h - 8);
      ctx.fillRect(i * barW, h - barH - 1, Math.ceil(barW), barH);
    }
  }

  function updateSplitImages() {
    const beforeUrl = state.originalDataUrl || state.currentInputDataUrl;
    if (!beforeUrl) return;
    el.splitOriginal.src = el.originalImg.src || beforeUrl;
    if (state.resultDataUrl) {
      el.splitResult.src = state.resultDataUrl;
      el.splitResult.style.display = "block";
      el.splitInfo.textContent = state.resultInfo ? formatInfo(state.resultInfo) : "";
    } else {
      el.splitResult.style.display = "none";
      el.splitInfo.textContent = "Apply a filter to compare";
    }
  }

  function showResult(data) {
    state.resultDataUrl = data.result;
    state.resultInfo = data.output_info;
    if (data.input_info && state.history.length === 0 && state.currentInputDataUrl === state.originalDataUrl) {
      state.originalInfo = data.input_info;
      el.sourceInfo.textContent = formatInfo(data.input_info);
      el.uploadMeta.textContent = formatInfo(data.input_info);
    }

    el.resultImg.src = data.result;
    el.resultImg.classList.remove("hidden");
    el.resultEmpty.classList.add("hidden");
    el.resultInfo.textContent = formatInfo(data.output_info);

    el.algoName.textContent = data.meta.algorithm;
    el.algoSection.textContent = data.meta.section || "Noise Test";
    el.autoGrayBadge.classList.toggle("hidden", !data.meta.auto_converted_to_gray);
    el.algoCard.classList.remove("hidden");

    el.histogramSection.classList.remove("hidden");
    drawHistogram(el.histOriginalCanvas, data.input_histogram, "#64748b");
    drawHistogram(el.histResultCanvas, data.output_histogram, "#2563eb");
  }

  function applyResultUI(data, stepLabel, inputUrlUsed, stepSpec, append) {
    showResult(data);

    const entry = {
      label: stepLabel,
      spec: stepSpec,
      inputDataUrl: inputUrlUsed,
      dataUrl: data.result,
      info: data.output_info,
      meta: data.meta,
      inputHist: data.input_histogram,
      outputHist: data.output_histogram,
    };

    if (append) {
      state.history.push(entry);
    } else {
      state.history = [entry];
    }

    renderHistory();
    updateSplitImages();
    updateButtons();
  }

  async function executeStep(stepSpec, imageData) {
    const endpoint = stepSpec.type === "noise" ? "/api/noise" : "/api/process";
    const body = stepSpec.type === "noise"
      ? {
          image_data: imageData,
          noise_type: stepSpec.noiseType,
          strength: stepSpec.strength,
        }
      : {
          image_data: imageData,
          goal: stepSpec.goalId,
          mode: stepSpec.modeId,
          params: stepSpec.params,
        };

    const res = await fetch(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Failed to process image.");
    return data;
  }

  async function runFilter() {
    if (!state.currentInputDataUrl || state.busy) return;
    const goal = getSelectedGoal();
    const mode = getSelectedMode();
    if (!goal || !mode) return;

    showError("");
    setBusy(true);
    renderHistory();

    const isChaining = el.chainToggle.checked && Boolean(state.resultDataUrl);
    const inputToSend = isChaining ? state.resultDataUrl : state.currentInputDataUrl;
    const stepSpec = {
      type: "filter",
      goalId: goal.id,
      modeId: mode.id,
      params: { ...state.paramValues },
    };

    try {
      const data = await executeStep(stepSpec, inputToSend);
      applyResultUI(data, data.meta.algorithm, inputToSend, stepSpec, isChaining);
    } catch (err) {
      showError(err.message);
    } finally {
      setBusy(false);
      renderHistory();
    }
  }

  async function runNoise(noiseType) {
    if (!state.currentInputDataUrl || state.busy) return;
    showError("");
    setBusy(true);
    renderHistory();

    const pct = Number(el.noiseStrength.value);
    const strength = noiseType === "gaussian" ? pct * 2.5 : pct / 100.0;
    const isChaining = el.chainToggle.checked && Boolean(state.resultDataUrl);
    const inputToSend = isChaining ? state.resultDataUrl : state.currentInputDataUrl;
    const stepSpec = {
      type: "noise",
      noiseType,
      strength,
    };

    try {
      const data = await executeStep(stepSpec, inputToSend);
      applyResultUI(data, data.meta.algorithm, inputToSend, stepSpec, isChaining);
    } catch (err) {
      showError(err.message);
    } finally {
      setBusy(false);
      renderHistory();
    }
  }

  async function loadSampleImage() {
    showError("");
    try {
      const res = await fetch("/api/sample");
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Could not generate sample image.");
      setOriginalImage(data.image, "sample_shapes.png", {
        width: data.width,
        height: data.height,
        mode: data.mode,
      });
    } catch (err) {
      showError(err.message);
    }
  }

  function clearResultToInput() {
    state.resultDataUrl = null;
    state.resultInfo = null;
    el.resultImg.classList.add("hidden");
    el.resultEmpty.classList.remove("hidden");
    el.resultInfo.textContent = "Waiting";
    el.algoCard.classList.add("hidden");
    el.histogramSection.classList.add("hidden");
  }

  async function removeStep(index) {
    if (state.busy || index < 0 || index >= state.history.length) return;
    showError("");

    const removed = state.history[index];
    const keptBefore = state.history.slice(0, index);
    const toReplay = state.history.slice(index + 1);

    if (keptBefore.length === 0 && toReplay.length === 0) {
      state.history = [];
      clearResultToInput();
      renderHistory();
      updateSplitImages();
      updateButtons();
      return;
    }

    if (toReplay.length === 0) {
      state.history = keptBefore;
      const prev = keptBefore[keptBefore.length - 1];
      showResult({
        result: prev.dataUrl,
        output_info: prev.info,
        meta: prev.meta,
        input_histogram: prev.inputHist,
        output_histogram: prev.outputHist,
      });
      renderHistory();
      updateSplitImages();
      updateButtons();
      return;
    }

    setBusy(true);
    renderHistory();
    try {
      let currentInput = removed.inputDataUrl;
      const replayed = [];
      let lastData = null;

      for (const step of toReplay) {
        const data = await executeStep(step.spec, currentInput);
        replayed.push({
          label: step.label,
          spec: step.spec,
          inputDataUrl: currentInput,
          dataUrl: data.result,
          info: data.output_info,
          meta: data.meta,
          inputHist: data.input_histogram,
          outputHist: data.output_histogram,
        });
        currentInput = data.result;
        lastData = data;
      }

      state.history = keptBefore.concat(replayed);
      showResult(lastData);
      renderHistory();
      updateSplitImages();
    } catch (err) {
      showError(`Could not rebuild pipeline: ${err.message}`);
    } finally {
      setBusy(false);
      renderHistory();
    }
  }

  function undoStep() {
    if (state.history.length === 0) return;
    removeStep(state.history.length - 1);
  }

  function useResultAsInput() {
    if (!state.resultDataUrl) return;
    state.currentInputDataUrl = state.resultDataUrl;
    state.currentInputInfo = state.resultInfo;
    el.originalImg.src = state.resultDataUrl;
    el.sourceCardTitle.textContent = "Current Input";
    el.sourceInfo.textContent = formatInfo(state.resultInfo);
    updateSplitImages();
  }

  function downloadResult() {
    if (!state.resultDataUrl) return;
    const baseName = (state.originalFileName || "image").replace(/\.[^.]+$/, "");
    const goalSlug = state.selectedGoalId || "processed";
    const link = document.createElement("a");
    link.href = state.resultDataUrl;
    link.download = `${baseName}_${goalSlug}.png`;
    document.body.appendChild(link);
    link.click();
    link.remove();
  }

  function setViewMode(mode) {
    state.viewMode = mode;
    document.querySelectorAll(".tab-btn").forEach((btn) => {
      const active = btn.dataset.view === mode;
      btn.classList.toggle("active", active);
      btn.setAttribute("aria-selected", active ? "true" : "false");
    });
    el.sideBySideView.classList.toggle("hidden", mode !== "side-by-side");
    el.splitView.classList.toggle("hidden", mode !== "split");
  }

  el.dropZone.addEventListener("click", () => el.imageInput.click());
  el.dropZone.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      el.imageInput.click();
    }
  });
  el.dropZone.addEventListener("dragover", (e) => {
    e.preventDefault();
    el.dropZone.classList.add("dragover");
  });
  el.dropZone.addEventListener("dragleave", () => el.dropZone.classList.remove("dragover"));
  el.dropZone.addEventListener("drop", (e) => {
    e.preventDefault();
    el.dropZone.classList.remove("dragover");
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      loadFile(e.dataTransfer.files[0]);
    }
  });

  el.imageInput.addEventListener("change", () => {
    if (el.imageInput.files && el.imageInput.files[0]) {
      loadFile(el.imageInput.files[0]);
    }
  });

  el.modeSelect.addEventListener("change", () => {
    state.selectedModeId = el.modeSelect.value;
    state.paramValues = {};
    renderOptions();
  });

  el.btnApply.addEventListener("click", runFilter);
  el.btnSample.addEventListener("click", loadSampleImage);
  el.btnReset.addEventListener("click", () => {
    if (state.originalDataUrl) {
      setOriginalImage(state.originalDataUrl, state.originalFileName, state.originalInfo);
    }
  });
  el.btnUndo.addEventListener("click", undoStep);
  el.btnUseResult.addEventListener("click", useResultAsInput);
  el.btnDownload.addEventListener("click", downloadResult);

  el.noiseStrength.addEventListener("input", () => {
    el.noiseStrengthValue.textContent = `${el.noiseStrength.value}%`;
  });
  el.btnSaltPepper.addEventListener("click", () => runNoise("salt_pepper"));
  el.btnGaussianNoise.addEventListener("click", () => runNoise("gaussian"));

  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => setViewMode(btn.dataset.view));
  });

  el.splitRange.addEventListener("input", () => {
    const pct = el.splitRange.value;
    el.splitOverlay.style.clipPath = `inset(0 0 0 ${pct}%)`;
    el.splitDivider.style.left = `${pct}%`;
  });

  async function init() {
    try {
      const res = await fetch("/api/filters");
      const data = await res.json();
      state.catalog = data.filters || [];
      if (state.catalog.length > 0) {
        selectGoal(state.catalog[0].id);
      }
    } catch {
      showError("Could not load filter catalog from backend.");
    }
    updateButtons();
  }

  init();
})();
