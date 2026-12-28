import time
from typing import Any

import numpy as np

from .basic import (
    adjust_brightness,
    binary_threshold,
    compute_histogram,
    contrast_stretching,
    gamma_correction,
    histogram_equalization,
    to_grayscale,
)
from .catalog import GOALS
from .frequency import (
    butterworth_high_pass,
    butterworth_low_pass,
    butterworth_sharpen,
    gaussian_high_pass,
    gaussian_low_pass,
    ideal_high_pass,
    ideal_low_pass,
)
from .segmentation import edge_based_segmentation, knn_color_segmentation
from .spatial import (
    add_gaussian_noise,
    add_salt_and_pepper_noise,
    average_filter,
    laplacian_edges,
    median_filter,
    sobel_edges,
)

_GOAL_INDEX = {goal["id"]: goal for goal in GOALS}


def apply_goal(
    img: np.ndarray,
    goal_id: str,
    method_id: str | None = None,
    params: dict[str, Any] | None = None,
) -> tuple[np.ndarray, dict[str, Any]]:
    if goal_id not in _GOAL_INDEX:
        raise ValueError(f"Unknown goal: {goal_id}")

    goal = _GOAL_INDEX[goal_id]
    methods = goal["methods"]
    if method_id:
        method = next((m for m in methods if m["id"] == method_id), None)
        if method is None:
            raise ValueError(f"Unknown method '{method_id}' for goal '{goal_id}'")
    else:
        method = methods[0]

    raw_params = params or {}
    resolved: dict[str, Any] = {}
    for spec in method["params"]:
        name = spec["name"]
        value = raw_params.get(name, spec["default"])
        if spec["type"] == "range":
            if isinstance(spec["step"], int) and isinstance(spec["default"], int):
                resolved[name] = int(float(value))
            else:
                resolved[name] = float(value)
        else:
            resolved[name] = str(value)

    was_rgb = img.ndim == 3
    auto_grayscaled = bool(was_rgb and method["needs_grayscale"])

    start = time.perf_counter()

    if goal_id == "grayscale":
        result = to_grayscale(img)
    elif goal_id == "binary":
        result = binary_threshold(img, threshold=resolved["threshold"])
    elif goal_id == "brightness":
        result = adjust_brightness(img, bias=resolved["bias"])
    elif goal_id == "contrast":
        if method["id"] == "stretch":
            result = contrast_stretching(img)
        else:
            result = histogram_equalization(img)
    elif goal_id == "gamma":
        result = gamma_correction(img, gamma=resolved["gamma"])
    elif goal_id == "denoise":
        if method["id"] == "median":
            result = median_filter(img, kernel_size=resolved["kernel_size"])
        else:
            result = average_filter(img, kernel_size=resolved["kernel_size"])
    elif goal_id == "blur":
        if method["id"] == "average":
            result = average_filter(img, kernel_size=resolved["kernel_size"])
        elif method["id"] == "gaussian_lp":
            result = gaussian_low_pass(img, cutoff=resolved["cutoff"])
        else:
            result = butterworth_low_pass(
                img, cutoff=resolved["cutoff"], order=resolved["order"]
            )
    elif goal_id == "edges":
        if method["id"] == "sobel":
            result = sobel_edges(img)
        else:
            result = laplacian_edges(img)
    elif goal_id == "sharpen":
        result = butterworth_sharpen(
            img,
            cutoff=resolved["cutoff"],
            order=resolved["order"],
            strength=resolved["strength"],
        )
    elif goal_id == "frequency":
        if method["id"] == "ideal_lp":
            result = ideal_low_pass(img, cutoff=resolved["cutoff"])
        elif method["id"] == "ideal_hp":
            result = ideal_high_pass(img, cutoff=resolved["cutoff"])
        elif method["id"] == "gaussian_lp":
            result = gaussian_low_pass(img, cutoff=resolved["cutoff"])
        elif method["id"] == "gaussian_hp":
            result = gaussian_high_pass(img, cutoff=resolved["cutoff"])
        elif method["id"] == "butterworth_lp":
            result = butterworth_low_pass(
                img, cutoff=resolved["cutoff"], order=resolved["order"]
            )
        else:
            result = butterworth_high_pass(
                img, cutoff=resolved["cutoff"], order=resolved["order"]
            )
    elif goal_id == "segment":
        if method["id"] == "edge_fill":
            result = edge_based_segmentation(
                img, threshold=resolved["threshold"], sigma=resolved["sigma"]
            )
        else:
            result = knn_color_segmentation(
                img,
                n_neighbors=resolved["n_neighbors"],
                palette=resolved["palette"],
            )
    else:
        raise ValueError(f"Unhandled goal: {goal_id}")

    elapsed_ms = round((time.perf_counter() - start) * 1000.0, 1)

    metadata = {
        "goal": goal["label"],
        "method": method["label"],
        "algorithm": method["algorithm"],
        "auto_grayscaled": auto_grayscaled,
        "params": resolved,
        "elapsed_ms": elapsed_ms,
        "result_mode": "Grayscale" if result.ndim == 2 else "RGB",
        "width": int(result.shape[1]),
        "height": int(result.shape[0]),
    }
    return result, metadata


__all__ = [
    "GOALS",
    "apply_goal",
    "compute_histogram",
    "to_grayscale",
    "binary_threshold",
    "adjust_brightness",
    "contrast_stretching",
    "gamma_correction",
    "histogram_equalization",
    "average_filter",
    "median_filter",
    "sobel_edges",
    "laplacian_edges",
    "ideal_low_pass",
    "ideal_high_pass",
    "gaussian_low_pass",
    "gaussian_high_pass",
    "butterworth_low_pass",
    "butterworth_high_pass",
    "butterworth_sharpen",
    "edge_based_segmentation",
    "knn_color_segmentation",
    "add_salt_and_pepper_noise",
    "add_gaussian_noise",
]
