import { app } from "../../scripts/app.js";

const MINIMAX_CN_RATIOS = ["1:1", "16:9", "4:3", "3:2", "2:3", "3:4", "9:16", "21:9"];
const MINIMAX_CN_LIVE_RATIOS = MINIMAX_CN_RATIOS.filter((ratio) => ratio !== "21:9");

// T2V model -> supported resolutions (first is default)
const T2V_MODEL_RESOLUTIONS = {
    "MiniMax-Hailuo-2.3": ["768P", "1080P"],
    "MiniMax-Hailuo-02": ["768P", "1080P"],
    "T2V-01-Director": ["720P"],
    "T2V-01": ["720P"],
};
// "model|resolution" -> supported durations
const T2V_DURATIONS = {
    "MiniMax-Hailuo-2.3|768P": [6, 10],
    "MiniMax-Hailuo-2.3|1080P": [6],
    "MiniMax-Hailuo-02|768P": [6, 10],
    "MiniMax-Hailuo-02|1080P": [6],
    "T2V-01-Director|720P": [6],
    "T2V-01|720P": [6],
};
const T2V_FAST_PRETREATMENT_MODELS = ["MiniMax-Hailuo-2.3", "MiniMax-Hailuo-02"];

// I2V mode constants
const I2V_MODELS = [
    "MiniMax-Hailuo-2.3", "MiniMax-Hailuo-2.3-Fast", "MiniMax-Hailuo-02",
    "I2V-01-Director", "I2V-01-live", "I2V-01",
];
const I2V_MODEL_RESOLUTIONS = {
    "MiniMax-Hailuo-2.3": ["768P", "1080P"],
    "MiniMax-Hailuo-2.3-Fast": ["768P", "1080P"],
    "MiniMax-Hailuo-02": ["512P", "768P", "1080P"],
    "I2V-01-Director": ["720P"],
    "I2V-01-live": ["720P"],
    "I2V-01": ["720P"],
};
const I2V_DURATIONS = {
    "MiniMax-Hailuo-2.3|768P": [6, 10],
    "MiniMax-Hailuo-2.3|1080P": [6],
    "MiniMax-Hailuo-2.3-Fast|768P": [6, 10],
    "MiniMax-Hailuo-2.3-Fast|1080P": [6],
    "MiniMax-Hailuo-02|512P": [6, 10],
    "MiniMax-Hailuo-02|768P": [6, 10],
    "MiniMax-Hailuo-02|1080P": [6],
    "I2V-01-Director|720P": [6],
    "I2V-01-live|720P": [6],
    "I2V-01|720P": [6],
};
const I2V_FAST_PRETREATMENT_MODELS = [
    "MiniMax-Hailuo-2.3", "MiniMax-Hailuo-2.3-Fast", "MiniMax-Hailuo-02",
];
const FL2V_RESOLUTIONS = ["768P", "1080P"];
const FL2V_DURATIONS = { "768P": [6, 10], "1080P": [6] };

function findWidget(node, name) {
    return node.widgets?.find((widget) => widget.name === name);
}

function setWidgetVisible(node, name, visible) {
    const widget = findWidget(node, name);
    if (!widget) return;

    if (!Object.hasOwn(widget, "mediaHubOriginalComputeSize")) {
        widget.mediaHubOriginalComputeSize = widget.computeSize;
        widget.mediaHubOriginalType = widget.type;
        widget.mediaHubOriginalDraw = widget.draw;
    }
    widget.type = visible ? widget.mediaHubOriginalType : "hidden";
    widget.draw = visible ? widget.mediaHubOriginalDraw : () => {};
    widget.computeSize = visible
        ? widget.mediaHubOriginalComputeSize
        : () => [0, -4];
}

function setComboValues(widget, values) {
    if (!widget) return;
    widget.options ??= {};
    widget.options.values = values;
    if (!values.includes(widget.value)) {
        widget.value = values[0];
    }
}

function refreshNodeSize(node) {
    node.size[1] = node.computeSize()[1];
    node.onResize?.(node.size);
    node.graph?.setDirtyCanvas(true, true);
}

function scheduleMiniMaxCNWidgetUpdate(node) {
    requestAnimationFrame(() => {
        updateMiniMaxCNWidgets(node);
        requestAnimationFrame(() => updateMiniMaxCNWidgets(node));
    });
}

function scheduleT2VWidgetUpdate(node) {
    requestAnimationFrame(() => {
        updateT2VWidgets(node);
        requestAnimationFrame(() => updateT2VWidgets(node));
    });
}

function scheduleI2VWidgetUpdate(node) {
    requestAnimationFrame(() => {
        updateI2VWidgets(node);
        requestAnimationFrame(() => updateI2VWidgets(node));
    });
}

function updateMiniMaxCNWidgets(node) {
    const model = findWidget(node, "model")?.value;
    const sizeMode = findWidget(node, "size_mode")?.value;
    const useSeed = findWidget(node, "use_seed")?.value;
    const useStyle = findWidget(node, "use_style")?.value;
    const isLive = model === "image-01-live";
    const isCustom = sizeMode === "custom";

    setComboValues(
        findWidget(node, "aspect_ratio"),
        isLive ? MINIMAX_CN_LIVE_RATIOS : MINIMAX_CN_RATIOS,
    );
    if (isLive && isCustom) {
        findWidget(node, "size_mode").value = "aspect_ratio";
    }

    setWidgetVisible(node, "aspect_ratio", !isCustom || isLive);
    setWidgetVisible(node, "width", isCustom && !isLive);
    setWidgetVisible(node, "height", isCustom && !isLive);
    setWidgetVisible(node, "seed", useSeed);
    setWidgetVisible(node, "use_style", isLive);
    setWidgetVisible(node, "style_type", isLive && useStyle);
    setWidgetVisible(node, "style_weight", isLive && useStyle);
    refreshNodeSize(node);
}

function updateI2IWidgets(node) {
    const model = findWidget(node, "model")?.value;
    const useSeed = findWidget(node, "use_seed")?.value;
    const useStyle = findWidget(node, "use_style")?.value;
    const isLive = model === "image-01-live";

    setComboValues(
        findWidget(node, "aspect_ratio"),
        isLive ? MINIMAX_CN_LIVE_RATIOS : MINIMAX_CN_RATIOS,
    );

    setWidgetVisible(node, "width", false);
    setWidgetVisible(node, "height", false);
    setWidgetVisible(node, "seed", useSeed);
    setWidgetVisible(node, "use_style", isLive);
    setWidgetVisible(node, "style_type", isLive && useStyle);
    setWidgetVisible(node, "style_weight", isLive && useStyle);
    refreshNodeSize(node);
}

function updateT2VWidgets(node) {
    const model = findWidget(node, "model")?.value;
    const resolutions = T2V_MODEL_RESOLUTIONS[model] || ["768P"];
    const resolutionWidget = findWidget(node, "resolution");
    setComboValues(resolutionWidget, resolutions);

    const resolution = resolutionWidget?.value;
    const durations = T2V_DURATIONS[`${model}|${resolution}`] || [6];
    const durationWidget = findWidget(node, "duration");
    setComboValues(durationWidget, durations);
    if (durationWidget && !durations.includes(durationWidget.value)) {
        durationWidget.value = durations[durations.length - 1];
    }

    const supportsFast = T2V_FAST_PRETREATMENT_MODELS.includes(model);
    setWidgetVisible(node, "fast_pretreatment", supportsFast);
    if (!supportsFast) {
        const fastWidget = findWidget(node, "fast_pretreatment");
        if (fastWidget) fastWidget.value = false;
    }

    refreshNodeSize(node);
}

function updateI2VWidgets(node) {
    const mode = findWidget(node, "mode")?.value;
    if (!mode) return;

    if (mode === "i2v") {
        const modelWidget = findWidget(node, "model");
        setComboValues(modelWidget, I2V_MODELS);
        const model = modelWidget?.value;

        const resolutions = I2V_MODEL_RESOLUTIONS[model] || ["768P"];
        const resolutionWidget = findWidget(node, "resolution");
        setComboValues(resolutionWidget, resolutions);

        const resolution = resolutionWidget?.value;
        const durations = I2V_DURATIONS[`${model}|${resolution}`] || [6];
        const durationWidget = findWidget(node, "duration");
        setComboValues(durationWidget, durations);
        if (durationWidget && !durations.includes(durationWidget.value)) {
            durationWidget.value = durations[durations.length - 1];
        }

        const supportsFast = I2V_FAST_PRETREATMENT_MODELS.includes(model);
        setWidgetVisible(node, "fast_pretreatment", supportsFast);
        if (!supportsFast) {
            const fastWidget = findWidget(node, "fast_pretreatment");
            if (fastWidget) fastWidget.value = false;
        }

        setWidgetVisible(node, "resolution", true);
        setWidgetVisible(node, "duration", true);
        setWidgetVisible(node, "model", true);
        setWidgetVisible(node, "first_frame_image", true);
        setWidgetVisible(node, "last_frame_image", false);
        setWidgetVisible(node, "subject_image", false);
    } else if (mode === "fl2v") {
        const modelWidget = findWidget(node, "model");
        setComboValues(modelWidget, ["MiniMax-Hailuo-02"]);
        setWidgetVisible(node, "model", false);

        const resolutionWidget = findWidget(node, "resolution");
        setComboValues(resolutionWidget, FL2V_RESOLUTIONS);

        const resolution = resolutionWidget?.value;
        const durations = FL2V_DURATIONS[resolution] || [6];
        const durationWidget = findWidget(node, "duration");
        setComboValues(durationWidget, durations);
        if (durationWidget && !durations.includes(durationWidget.value)) {
            durationWidget.value = durations[durations.length - 1];
        }

        setWidgetVisible(node, "resolution", true);
        setWidgetVisible(node, "duration", true);
        setWidgetVisible(node, "first_frame_image", true);
        setWidgetVisible(node, "last_frame_image", true);
        setWidgetVisible(node, "fast_pretreatment", false);
        setWidgetVisible(node, "subject_image", false);

        const fastWidget = findWidget(node, "fast_pretreatment");
        if (fastWidget) fastWidget.value = false;
    } else if (mode === "s2v") {
        const modelWidget = findWidget(node, "model");
        setComboValues(modelWidget, ["S2V-01"]);
        setWidgetVisible(node, "model", false);
        setWidgetVisible(node, "resolution", false);
        setWidgetVisible(node, "duration", false);
        setWidgetVisible(node, "fast_pretreatment", false);
        setWidgetVisible(node, "first_frame_image", false);
        setWidgetVisible(node, "last_frame_image", false);
        setWidgetVisible(node, "subject_image", true);

        const fastWidget = findWidget(node, "fast_pretreatment");
        if (fastWidget) fastWidget.value = false;
    }

    refreshNodeSize(node);
}

function wrapWidgetCallback(node, name, callback) {
    const widget = findWidget(node, name);
    if (!widget) return;
    const originalCallback = widget.callback;
    widget.callback = function () {
        const result = originalCallback?.apply(this, arguments);
        callback(node);
        return result;
    };
}

function addAPIKeyVisibilityToggle(node) {
    const apiKeyWidget = findWidget(node, "api_key");
    if (!apiKeyWidget) return;

    const originalIndex = node.widgets.indexOf(apiKeyWidget);
    const initialValue = apiKeyWidget.value ?? "";
    apiKeyWidget.onRemove?.();
    node.widgets.splice(originalIndex, 1);

    const container = document.createElement("div");
    container.className = "mediahub-api-key-row";
    container.style.display = "flex";
    container.style.alignItems = "center";
    container.style.gap = "6px";
    container.style.width = "100%";
    container.style.height = "28px";

    const input = document.createElement("input");
    input.type = "password";
    input.placeholder = "API Key";
    input.autocomplete = "off";
    input.value = initialValue;
    input.style.flex = "1";
    input.style.minWidth = "0";
    input.style.height = "28px";
    input.style.boxSizing = "border-box";

    const toggle = document.createElement("button");
    toggle.type = "button";
    toggle.title = "Show API Key";
    toggle.textContent = "Show";
    toggle.style.height = "28px";
    toggle.style.padding = "0 8px";
    toggle.addEventListener("click", () => {
        const masked = input.type === "password";
        input.type = masked ? "text" : "password";
        toggle.title = masked ? "Hide API Key" : "Show API Key";
        toggle.textContent = masked ? "Hide" : "Show";
    });

    container.append(input, toggle);

    const passwordWidget = node.addDOMWidget("api_key", "string", container, {
        getValue: () => input.value,
        setValue: (value) => {
            input.value = value ?? "";
        },
    });
    node.widgets.splice(originalIndex, 0, node.widgets.pop());

    passwordWidget.serializeValue = () => input.value;
    passwordWidget.computeSize = () => [0, 34];
    node.setSize([Math.max(node.size[0], 300), 72]);
}

app.registerExtension({
    name: "ComfyUI.MediaHub",
    async nodeCreated(node) {
        if (node.comfyClass === "MiniMaxCNT2IConfig") {
            wrapWidgetCallback(node, "model", updateMiniMaxCNWidgets);
            wrapWidgetCallback(node, "size_mode", updateMiniMaxCNWidgets);
            wrapWidgetCallback(node, "use_seed", updateMiniMaxCNWidgets);
            wrapWidgetCallback(node, "use_style", updateMiniMaxCNWidgets);
            const originalOnConfigure = node.onConfigure;
            node.onConfigure = function () {
                originalOnConfigure?.apply(this, arguments);
                scheduleMiniMaxCNWidgetUpdate(this);
            };
            scheduleMiniMaxCNWidgetUpdate(node);
        }

        if (node.comfyClass === "MiniMaxCNI2IConfig") {
            wrapWidgetCallback(node, "model", updateI2IWidgets);
            wrapWidgetCallback(node, "use_seed", updateI2IWidgets);
            wrapWidgetCallback(node, "use_style", updateI2IWidgets);
            const originalOnConfigure = node.onConfigure;
            node.onConfigure = function () {
                originalOnConfigure?.apply(this, arguments);
                requestAnimationFrame(() => {
                    updateI2IWidgets(this);
                    requestAnimationFrame(() => updateI2IWidgets(this));
                });
            };
            requestAnimationFrame(() => {
                updateI2IWidgets(node);
                requestAnimationFrame(() => updateI2IWidgets(node));
            });
        }

        if (node.comfyClass === "MiniMaxCNT2VConfig") {
            wrapWidgetCallback(node, "model", updateT2VWidgets);
            wrapWidgetCallback(node, "resolution", updateT2VWidgets);
            const originalOnConfigure = node.onConfigure;
            node.onConfigure = function () {
                originalOnConfigure?.apply(this, arguments);
                scheduleT2VWidgetUpdate(this);
            };
            scheduleT2VWidgetUpdate(node);
        }

        if (node.comfyClass === "MiniMaxCNI2VConfig") {
            wrapWidgetCallback(node, "mode", updateI2VWidgets);
            wrapWidgetCallback(node, "model", updateI2VWidgets);
            wrapWidgetCallback(node, "resolution", updateI2VWidgets);
            const originalOnConfigure = node.onConfigure;
            node.onConfigure = function () {
                originalOnConfigure?.apply(this, arguments);
                scheduleI2VWidgetUpdate(this);
            };
            scheduleI2VWidgetUpdate(node);
        }

        if (node.comfyClass === "MediaHubAPIKey") {
            addAPIKeyVisibilityToggle(node);
        }

        if (node.comfyClass === "AgnesVideo20T2VConfig" || node.comfyClass === "AgnesVideo20I2VConfig") {
            const updateSeed = (target) => {
                setWidgetVisible(target, "seed", Boolean(findWidget(target, "use_seed")?.value));
                refreshNodeSize(target);
            };
            wrapWidgetCallback(node, "use_seed", updateSeed);
            requestAnimationFrame(() => updateSeed(node));
        }
    },
});
