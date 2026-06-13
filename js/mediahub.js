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

function updateMiniMaxCNWidgets(node) {
    const provider = findWidget(node, "provider")?.value;
    if (provider !== "MiniMax CN") return;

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
    const provider = findWidget(node, "provider")?.value;
    if (provider !== "MiniMax CN") return;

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
    const provider = findWidget(node, "provider")?.value;
    if (provider !== "MiniMax CN") return;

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

    const input = document.createElement("input");
    input.type = "password";
    input.placeholder = "API Key";
    input.autocomplete = "off";
    input.value = initialValue;
    input.style.width = "100%";
    input.style.boxSizing = "border-box";

    const passwordWidget = node.addDOMWidget("api_key", "string", input, {
        getValue: () => input.value,
        setValue: (value) => {
            input.value = value ?? "";
        },
    });
    node.widgets.splice(originalIndex, 0, node.widgets.pop());

    const toggle = node.addWidget("button", "Show API Key", null, () => {
        const masked = input.type === "password";
        input.type = masked ? "text" : "password";
        toggle.name = masked ? "Hide API Key" : "Show API Key";
        node.graph?.setDirtyCanvas(true, true);
    }, { serialize: false });

    passwordWidget.serializeValue = () => input.value;
}

app.registerExtension({
    name: "ComfyUI.MediaHub",
    async nodeCreated(node) {
        if (node.comfyClass === "MediaHubTextToImage") {
            wrapWidgetCallback(node, "provider", updateMiniMaxCNWidgets);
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

        if (node.comfyClass === "MediaHubImageToImage") {
            wrapWidgetCallback(node, "provider", updateI2IWidgets);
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

        if (node.comfyClass === "MediaHubT2VSubmit") {
            wrapWidgetCallback(node, "provider", updateT2VWidgets);
            wrapWidgetCallback(node, "model", updateT2VWidgets);
            wrapWidgetCallback(node, "resolution", updateT2VWidgets);
            const originalOnConfigure = node.onConfigure;
            node.onConfigure = function () {
                originalOnConfigure?.apply(this, arguments);
                scheduleT2VWidgetUpdate(this);
            };
            scheduleT2VWidgetUpdate(node);
        }

        if (node.comfyClass === "MediaHubAPIKey") {
            addAPIKeyVisibilityToggle(node);
        }
    },
});
