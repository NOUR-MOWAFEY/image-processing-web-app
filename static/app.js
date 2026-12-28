(() => {
  "use strict";

  const goals = window.DIP_GOALS || [];

  const state = {
    originalDataUrl: null,
    originalInfo: null,
    originalHistogram: null,
    history: [],
    inputHistogram: null,
    lastResultHistogram: null,
    isBusy: false,
  };

  const el = {
    dropZone: document.getElementById("drop-zone"),
    fileInput: document.getElementById("file-input"),
    btnLoadSample: document.getElementById("btn-load-sample"),
    btnEmptyUpload: document.getElementById("btn-empty-upload"),
    btnEmptySample: document.getElementById("btn-empty-sample"),
    btnResetAll: document.getElementById("btn-reset-all"),
    btnNoiseSP: document.getElementById("btn-noise-sp"),
    btnNoiseGauss: document.getElementById("btn-noise-gauss"),
    imageMeta: document.getElementById("image-meta"),
    metaName: document.getElementById("meta-name"),
    metaDims: document.getElementById("meta-dims"),
    metaMode: document.getElementById("meta-mode"),
    goalSelect: document.getElementById("goal-select"),
    goalDescription: document.getElementById("goal-description"),
    methodField: document.getElementById("method-field"),
    methodSelect: document.getElementById("method-select"),
    algoName: document.getElementById("algo-name"),
    algoGrayNote: document.getElementById("algo-gray-note"),
    paramsContainer: document.getElementById("params-container"),
    chainToggle: document.getElementById("chain-toggle"),
    btnApply: document.getElementById("btn-apply"),
    btnApplyLabel: document.getElementById("btn-apply-label"),
    btnSpinner: document.getElementById("btn-spinner"),
    errorBanner: document.getElementById("error-banner"),
    pipelineBar: document.getElementById("pipeline-bar"),
    pipelineSteps: document.getElementById("pipeline-steps"),
    btnUseResult: document.getElementById("btn-use-result"),
    btnUndo: document.getElementById("btn-undo"),
    emptyState: document.getElementById("empty-state"),
    compareGrid: document.getElementById("compare-grid"),
    inputCardTitle: document.getElementById("input-card-title"),
    inputCardSub: document.getElementById("input-card-sub"),
    inputBadge: document.getElementById("input-badge"),
    imgOriginal: document.getElementById("img-original"),
    imgResult: document.getElementById("img-result"),
    resultPlaceholder: document.getElementById("result-placeholder"),
    resultCardSub: document.getElementById("result-card-sub"),
    btnDownload: document.getElementById("btn-download"),
    histPanel: document.getElementById("histogram-panel"),
    btnToggleHist: document.getElementById("btn-toggle-hist"),
    histChevron: document.getElementById("hist-chevron"),
    histBody: document.getElementById("hist-body"),
    histInput: document.getElementById("hist-input"),
    histResult: document.getElementById("hist-result"),
  };

  function showError(msg) {
    if (!msg) {
      el.errorBanner.classList.add("hidden");
      el.errorBanner.textContent = "";
      return;
    }
    el.errorBanner.textContent = msg;
    el.errorBanner.classList.remove("hidden");
  }

  function setBusy(busy, label = "Processing...") {
    state.isBusy = busy;
    el.btnSpinner.classList.toggle("hidden", !busy);
    el.btnApplyLabel.textContent = busy ? label : "Apply Filter";
    syncButtons();
  }

  function getInputAndResultEntries() {
    if (state.history.length === 0) {
      return { inputEntry: null, resultEntry: null };
    }
    return {
      inputEntry: state.history[0],
      resultEntry:
        state.history.length > 1
          ? state.history[state.history.length - 1]
          : null,
    };
  }

  function getActiveGoal() {
    return goals.find((g) => g.id === el.goalSelect.value) || goals[0];
  }

  function getActiveMethod() {
    const goal = getActiveGoal();
    if (!goal) return null;
    return (
      goal.methods.find((m) => m.id === el.methodSelect.value) ||
      goal.methods[0]
    );
  }

  function syncButtons() {
    const hasImage = Boolean(state.originalDataUrl);
    const { resultEntry } = getInputAndResultEntries();
    const hasResult = Boolean(resultEntry);
    el.btnApply.disabled = !hasImage || state.isBusy;
    el.btnNoiseSP.disabled = !hasImage || state.isBusy;
    el.btnNoiseGauss.disabled = !hasImage || state.isBusy;
    el.btnResetAll.disabled = !hasImage || state.isBusy;
    el.btnDownload.disabled = !hasResult || state.isBusy;
    el.btnUseResult.disabled = !hasResult || state.isBusy;
    el.btnUndo.disabled = state.history.length <= 1 || state.isBusy;
    el.pipelineSteps.querySelectorAll(".crumb-remove").forEach((btn) => {
      btn.disabled = state.isBusy;
    });
  }

  function initGoals() {
    const groups = new Map();
    for (const goal of goals) {
      if (!groups.has(goal.category)) {
        groups.set(goal.category, []);
      }
      groups.get(goal.category).push(goal);
    }

    el.goalSelect.innerHTML = "";
    for (const [category, items] of groups.entries()) {
      const optgroup = document.createElement("optgroup");
      optgroup.label = category;
      for (const item of items) {
        const option = document.createElement("option");
        option.value = item.id;
        option.textContent = item.label;
        optgroup.appendChild(option);
      }
      el.goalSelect.appendChild(optgroup);
    }

    updateGoalUI();
  }

  function updateGoalUI() {
    const goal = getActiveGoal();
    if (!goal) return;

    el.goalDescription.textContent = goal.description;
    el.methodSelect.innerHTML = "";
    for (const m of goal.methods) {
      const option = document.createElement("option");
      option.value = m.id;
      option.textContent = m.label;
      el.methodSelect.appendChild(option);
    }
    el.methodField.classList.toggle("hidden", goal.methods.length <= 1);
    updateMethodUI();
  }

  function updateMethodUI() {
    const method = getActiveMethod();
    if (!method) return;

    el.algoName.textContent = method.algorithm;
    el.algoGrayNote.classList.toggle("hidden", !method.needs_grayscale);

    el.paramsContainer.innerHTML = "";
    if (!method.params || method.params.length === 0) {
      el.paramsContainer.classList.add("hidden");
      return;
    }

    el.paramsContainer.classList.remove("hidden");
    for (const spec of method.params) {
      const group = document.createElement("div");
      group.className = "param-group";

      if (spec.type === "range") {
        const header = document.createElement("div");
        header.className = "param-header";

        const label = document.createElement("label");
        label.htmlFor = `param-${spec.name}`;
        label.textContent = spec.label;

        const valBadge = document.createElement("span");
        valBadge.className = "param-value";
        valBadge.id = `val-${spec.name}`;
        valBadge.textContent = String(spec.default);

        const input = document.createElement("input");
        input.type = "range";
        input.id = `param-${spec.name}`;
        input.dataset.paramName = spec.name;
        input.min = String(spec.min);
        input.max = String(spec.max);
        input.step = String(spec.step);
        input.value = String(spec.default);
        input.addEventListener("input", () => {
          valBadge.textContent = input.value;
        });

        header.appendChild(label);
        header.appendChild(valBadge);
        group.appendChild(header);
        group.appendChild(input);
      } else if (spec.type === "select") {
        const label = document.createElement("label");
        label.htmlFor = `param-${spec.name}`;
        label.textContent = spec.label;

        const select = document.createElement("select");
        select.className = "select";
        select.id = `param-${spec.name}`;
        select.dataset.paramName = spec.name;
        for (const opt of spec.options) {
          const option = document.createElement("option");
          option.value = opt.value;
          option.textContent = opt.label;
          if (opt.value === spec.default) option.selected = true;
          select.appendChild(option);
        }
        group.appendChild(label);
        group.appendChild(select);
      }

      el.paramsContainer.appendChild(group);
    }
  }

  function collectParams() {
    const params = {};
    const inputs = el.paramsContainer.querySelectorAll("[data-param-name]");
    for (const input of inputs) {
      params[input.dataset.paramName] = input.value;
    }
    return params;
  }

  function renderPipeline() {
    if (state.history.length === 0) {
      el.pipelineBar.classList.add("hidden");
      return;
    }
    el.pipelineBar.classList.remove("hidden");
    el.pipelineSteps.innerHTML = "";
    state.history.forEach((step, idx) => {
      if (idx > 0) {
        const sep = document.createElement("span");
        sep.className = "crumb-sep";
        sep.textContent = "→";
        el.pipelineSteps.appendChild(sep);
      }
      const crumb = document.createElement("span");
      const isLast = idx === state.history.length - 1;
      crumb.className =
        "crumb" +
        (idx > 0 ? " removable" : "") +
        (isLast ? " active" : "");

      const text = document.createElement("span");
      text.textContent = step.label;
      crumb.appendChild(text);

      if (idx > 0) {
        const removeBtn = document.createElement("button");
        removeBtn.type = "button";
        removeBtn.className = "crumb-remove";
        removeBtn.textContent = "×";
        removeBtn.title = `Remove "${step.label}"`;
        removeBtn.setAttribute("aria-label", `Remove ${step.label}`);
        removeBtn.disabled = state.isBusy;
        removeBtn.addEventListener("click", () => removeStep(idx));
        crumb.appendChild(removeBtn);
      }

      el.pipelineSteps.appendChild(crumb);
    });
  }

  function drawHistogram(canvas, bins, barColor) {
    const ctx = canvas.getContext("2d");
    const w = canvas.width;
    const h = canvas.height;
    ctx.clearRect(0, 0, w, h);

    if (!bins || bins.length === 0) {
      ctx.fillStyle = "#a8a29e";
      ctx.font = "12px sans-serif";
      ctx.textAlign = "center";
      ctx.fillText("No data yet", w / 2, h / 2);
      return;
    }

    const maxVal = Math.max(...bins, 1);
    const barW = w / bins.length;
    ctx.fillStyle = barColor;
    for (let i = 0; i < bins.length; i++) {
      const barH = (bins[i] / maxVal) * (h - 10);
      ctx.fillRect(i * barW, h - barH, Math.max(barW, 1), barH);
    }
  }

  function updateHistograms() {
    if (el.histBody.classList.contains("hidden")) return;
    drawHistogram(el.histInput, state.inputHistogram, "#78716c");
    drawHistogram(el.histResult, state.lastResultHistogram, "#0f766e");
  }

  function showLoadedImage(dataUrl, info, histogram) {
    state.originalDataUrl = dataUrl;
    state.originalInfo = info;
    state.originalHistogram = histogram;
    state.history = [
      {
        label: "Original",
        dataUrl,
        info,
        histogram,
        meta: null,
        op: null,
      },
    ];

    el.metaName.textContent = info.name || "uploaded_image";
    el.metaDims.textContent = `${info.width} × ${info.height} px`;
    el.metaMode.textContent = info.mode;
    el.imageMeta.classList.remove("hidden");

    el.emptyState.classList.add("hidden");
    el.compareGrid.classList.remove("hidden");
    el.histPanel.classList.remove("hidden");

    renderWorkspace();
    showError("");
  }

  function renderWorkspace() {
    const { inputEntry, resultEntry } = getInputAndResultEntries();
    if (!inputEntry) return;

    const isOriginalInput = inputEntry.dataUrl === state.originalDataUrl;
    el.imgOriginal.src = inputEntry.dataUrl;
    el.inputCardTitle.textContent = isOriginalInput ? "Original Image" : "Current Input";
    el.inputCardSub.textContent = isOriginalInput
      ? "Uploaded source image"
      : "Promoted from previous result";
    el.inputBadge.textContent = `${inputEntry.info.mode} · ${inputEntry.info.width}×${inputEntry.info.height}`;
    state.inputHistogram = inputEntry.histogram;

    if (!resultEntry) {
      el.imgResult.classList.add("hidden");
      el.imgResult.removeAttribute("src");
      el.resultPlaceholder.classList.remove("hidden");
      el.resultCardSub.textContent = "Click “Apply Filter” to process";
      state.lastResultHistogram = null;
    } else {
      const meta = resultEntry.meta;
      el.imgResult.src = resultEntry.dataUrl;
      el.imgResult.classList.remove("hidden");
      el.resultPlaceholder.classList.add("hidden");
      el.resultCardSub.textContent = meta.goal;
      state.lastResultHistogram = resultEntry.histogram;
    }

    renderPipeline();
    updateHistograms();
    syncButtons();
  }

  async function runOperation(sourceDataUrl, op) {
    const formData = new FormData();
    formData.append("image_data", sourceDataUrl);

    let endpoint = "/api/process";
    if (op.kind === "noise") {
      endpoint = "/api/noise";
      formData.append("noise_type", op.noise_type);
      formData.append("amount", op.amount);
      formData.append("sigma", op.sigma);
    } else {
      formData.append("goal", op.goal);
      formData.append("method", op.method || "");
      formData.append("params", JSON.stringify(op.params || {}));
    }

    const res = await fetch(endpoint, { method: "POST", body: formData });
    const data = await res.json();
    if (!res.ok) {
      throw new Error(
        data.error ||
          (op.kind === "noise" ? "Could not add noise." : "Processing failed.")
      );
    }

    return {
      label: data.meta.goal,
      dataUrl: data.image_data,
      info: {
        width: data.meta.width,
        height: data.meta.height,
        mode: data.meta.result_mode,
      },
      histogram: data.result_histogram,
      meta: data.meta,
      op,
    };
  }

  async function uploadFile(file) {
    if (!file) return;
    const ext = file.name.split(".").pop().toLowerCase();
    if (!["jpg", "jpeg", "png"].includes(ext)) {
      showError("Please upload a JPG or PNG image.");
      return;
    }

    showError("");
    setBusy(true, "Loading...");
    try {
      const formData = new FormData();
      formData.append("image", file);
      const res = await fetch("/api/inspect", { method: "POST", body: formData });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Failed to load image.");
      data.info.name = file.name;
      showLoadedImage(data.image_data, data.info, data.histogram);
    } catch (err) {
      showError(err.message);
    } finally {
      setBusy(false);
    }
  }

  async function loadSampleImage() {
    showError("");
    setBusy(true, "Loading sample...");
    try {
      const res = await fetch("/api/sample");
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Failed to load sample image.");
      showLoadedImage(data.image_data, data.info, data.histogram);
    } catch (err) {
      showError(err.message);
    } finally {
      setBusy(false);
    }
  }

  async function applyFilter() {
    if (state.history.length === 0) return;

    const goal = getActiveGoal();
    const method = getActiveMethod();
    const op = {
      kind: "process",
      goal: goal.id,
      method: method ? method.id : "",
      params: collectParams(),
    };

    const appendToLast =
      el.chainToggle.checked || state.history.length === 1;
    const baseIndex = appendToLast
      ? state.history.length - 1
      : state.history.length - 2;
    const sourceEntry = state.history[baseIndex];

    showError("");
    setBusy(true, "Processing...");
    try {
      const nextStep = await runOperation(sourceEntry.dataUrl, op);
      state.history = state.history.slice(0, baseIndex + 1);
      state.history.push(nextStep);
      renderWorkspace();
    } catch (err) {
      showError(err.message);
    } finally {
      setBusy(false);
    }
  }

  async function addNoise(noiseType) {
    if (state.history.length === 0) return;

    const sourceEntry = state.history[state.history.length - 1];
    const op = {
      kind: "noise",
      noise_type: noiseType,
      amount: "0.06",
      sigma: "22",
    };

    showError("");
    setBusy(true, "Adding noise...");
    try {
      const nextStep = await runOperation(sourceEntry.dataUrl, op);
      state.history.push(nextStep);
      renderWorkspace();
    } catch (err) {
      showError(err.message);
    } finally {
      setBusy(false);
    }
  }

  async function removeStep(index) {
    if (state.isBusy || index <= 0 || index >= state.history.length) return;

    if (index === state.history.length - 1) {
      state.history.pop();
      showError("");
      renderWorkspace();
      return;
    }

    const prefix = state.history.slice(0, index);
    const remainingOps = state.history.slice(index + 1).map((step) => step.op);

    showError("");
    setBusy(true, "Updating pipeline...");
    try {
      const rebuilt = [...prefix];
      let currentSource = rebuilt[rebuilt.length - 1].dataUrl;
      for (const op of remainingOps) {
        const step = await runOperation(currentSource, op);
        rebuilt.push(step);
        currentSource = step.dataUrl;
      }
      state.history = rebuilt;
      renderWorkspace();
    } catch (err) {
      showError(`Could not remove filter: ${err.message}`);
    } finally {
      setBusy(false);
    }
  }

  function promoteResultAsInput() {
    if (state.history.length <= 1) return;
    const latest = state.history[state.history.length - 1];
    state.history = [
      {
        ...latest,
        label: "Original",
        meta: null,
        op: null,
      },
    ];
    showError("");
    renderWorkspace();
  }

  function undoStep() {
    if (state.history.length <= 1) return;
    state.history.pop();
    showError("");
    renderWorkspace();
  }

  function resetToOriginal() {
    if (!state.originalDataUrl) return;
    showLoadedImage(
      state.originalDataUrl,
      state.originalInfo,
      state.originalHistogram
    );
  }

  function downloadResult() {
    const { resultEntry } = getInputAndResultEntries();
    if (!resultEntry) return;
    const rawName = (state.originalInfo?.name || "image").replace(/\.[^.]+$/, "");
    const algoSlug = (resultEntry.meta?.goal || "filtered")
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, "_")
      .replace(/^_|_$/g, "");
    const link = document.createElement("a");
    link.href = resultEntry.dataUrl;
    link.download = `${rawName}_${algoSlug}.png`;
    document.body.appendChild(link);
    link.click();
    link.remove();
  }

  el.goalSelect.addEventListener("change", updateGoalUI);
  el.methodSelect.addEventListener("change", updateMethodUI);
  el.btnApply.addEventListener("click", applyFilter);
  el.btnDownload.addEventListener("click", downloadResult);
  el.btnLoadSample.addEventListener("click", loadSampleImage);
  el.btnEmptySample.addEventListener("click", loadSampleImage);
  el.btnEmptyUpload.addEventListener("click", () => el.fileInput.click());
  el.btnResetAll.addEventListener("click", resetToOriginal);
  el.btnUseResult.addEventListener("click", promoteResultAsInput);
  el.btnUndo.addEventListener("click", undoStep);
  el.btnNoiseSP.addEventListener("click", () => addNoise("salt_pepper"));
  el.btnNoiseGauss.addEventListener("click", () => addNoise("gaussian"));

  el.fileInput.addEventListener("change", (event) => {
    const file = event.target.files?.[0];
    if (file) uploadFile(file);
    event.target.value = "";
  });

  ["dragenter", "dragover"].forEach((evtName) => {
    el.dropZone.addEventListener(evtName, (e) => {
      e.preventDefault();
      el.dropZone.classList.add("dragover");
    });
  });

  ["dragleave", "drop"].forEach((evtName) => {
    el.dropZone.addEventListener(evtName, (e) => {
      e.preventDefault();
      el.dropZone.classList.remove("dragover");
    });
  });

  el.dropZone.addEventListener("drop", (e) => {
    const file = e.dataTransfer?.files?.[0];
    if (file) uploadFile(file);
  });

  el.btnToggleHist.addEventListener("click", () => {
    const willOpen = el.histBody.classList.contains("hidden");
    el.histBody.classList.toggle("hidden", !willOpen);
    el.btnToggleHist.setAttribute("aria-expanded", String(willOpen));
    el.histChevron.textContent = willOpen ? "Hide" : "Show";
    if (willOpen) updateHistograms();
  });

  initGoals();
  syncButtons();
})();
