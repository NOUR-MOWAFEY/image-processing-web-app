from typing import Any, Callable
import numpy as np

from . import algorithms as alg
from .utils import add_gaussian_noise, add_salt_and_pepper_noise


def _param(
    name: str,
    label: str,
    min_val: float,
    max_val: float,
    step: float,
    default: float,
    hint: str = "",
) -> dict[str, Any]:
    return {
        "name": name,
        "label": label,
        "min": min_val,
        "max": max_val,
        "step": step,
        "default": default,
        "hint": hint,
    }


FILTER_CATALOG: list[dict[str, Any]] = [
    {
        "id": "grayscale",
        "label": "Convert to grayscale",
        "description": "Turn a color photo into classic shades of gray.",
        "needs_gray": True,
        "default_mode": "luminance",
        "modes": [
            {
                "id": "luminance",
                "label": "Standard luminance",
                "algorithm": "RGB → Gray (0.299R + 0.587G + 0.114B)",
                "section": "Section 1",
                "params": [],
            }
        ],
    },
    {
        "id": "binary",
        "label": "Black & white (binary)",
        "description": "Turn the image into pure black and pure white pixels.",
        "needs_gray": True,
        "default_mode": "threshold",
        "modes": [
            {
                "id": "threshold",
                "label": "Thresholding",
                "algorithm": "Binary Thresholding",
                "section": "Section 1",
                "params": [
                    _param(
                        "threshold",
                        "Threshold (T)",
                        0,
                        255,
                        1,
                        128,
                        "Pixels brighter than T become white.",
                    )
                ],
            }
        ],
    },
    {
        "id": "brightness",
        "label": "Brighter / darker",
        "description": "Lift shadows or dim an overly bright photo.",
        "needs_gray": False,
        "default_mode": "bias",
        "modes": [
            {
                "id": "bias",
                "label": "Brightness shift",
                "algorithm": "Brightness Adjustment (add bias + clip 0–255)",
                "section": "Section 2",
                "params": [
                    _param(
                        "bias",
                        "Brightness bias",
                        -150,
                        150,
                        5,
                        50,
                        "Negative darkens, positive brightens.",
                    )
                ],
            }
        ],
    },
    {
        "id": "contrast",
        "label": "Improve contrast",
        "description": "Make washed-out or flat images pop with stronger separation.",
        "needs_gray": False,
        "default_mode": "stretch",
        "modes": [
            {
                "id": "stretch",
                "label": "Keep colors (balanced stretch)",
                "algorithm": "Contrast Stretching",
                "section": "Section 2",
                "params": [],
            },
            {
                "id": "hist_eq",
                "label": "Maximum detail (grayscale)",
                "algorithm": "Histogram Equalization (CDF)",
                "section": "Section 2",
                "needs_gray": True,
                "params": [],
            },
        ],
    },
    {
        "id": "gamma",
        "label": "Fix dark / bright image",
        "description": "Smoothly brighten dark photos or recover bright highlights.",
        "needs_gray": False,
        "default_mode": "gamma",
        "modes": [
            {
                "id": "gamma",
                "label": "Gamma correction",
                "algorithm": "Gamma Correction (power law)",
                "section": "Section 2",
                "params": [
                    _param(
                        "gamma",
                        "Gamma (γ)",
                        0.1,
                        3.5,
                        0.05,
                        0.5,
                        "Below 1 brightens dark images; above 1 darkens bright ones.",
                    )
                ],
            }
        ],
    },
    {
        "id": "denoise",
        "label": "Remove noise",
        "description": "Clean up speckled dots (salt & pepper) or grainy texture.",
        "needs_gray": False,
        "default_mode": "median",
        "modes": [
            {
                "id": "median",
                "label": "Salt & pepper dots",
                "algorithm": "Median Filter",
                "section": "Section 3",
                "params": [
                    _param(
                        "kernel_size",
                        "Filter size",
                        3,
                        9,
                        2,
                        3,
                        "Larger window removes heavier dots but softens details.",
                    )
                ],
            },
            {
                "id": "average",
                "label": "Light grain / soft cleanup",
                "algorithm": "Average (Mean) Filter",
                "section": "Section 3",
                "params": [
                    _param(
                        "kernel_size",
                        "Filter size",
                        3,
                        9,
                        2,
                        3,
                        "Averages neighboring pixels in a k×k window.",
                    )
                ],
            },
        ],
    },
    {
        "id": "blur",
        "label": "Blur / smooth",
        "description": "Soften fine textures or reduce sharp detail smoothly.",
        "needs_gray": False,
        "default_mode": "average",
        "modes": [
            {
                "id": "average",
                "label": "Standard blur (keeps color)",
                "algorithm": "Average Filter (Spatial)",
                "section": "Section 3",
                "params": [
                    _param(
                        "kernel_size",
                        "Blur size",
                        3,
                        11,
                        2,
                        5,
                        "Larger kernel produces a stronger blur.",
                    )
                ],
            },
            {
                "id": "gaussian_lp",
                "label": "Smooth blur (FFT)",
                "algorithm": "Gaussian Low-Pass Filter (FFT)",
                "section": "Section 6",
                "needs_gray": True,
                "params": [
                    _param(
                        "cutoff",
                        "Cutoff radius (R)",
                        5,
                        150,
                        5,
                        40,
                        "Lower radius = stronger blur.",
                    )
                ],
            },
            {
                "id": "butterworth_lp",
                "label": "Controlled smooth (FFT)",
                "algorithm": "Butterworth Low-Pass Filter (FFT)",
                "section": "Section 7",
                "needs_gray": True,
                "params": [
                    _param(
                        "cutoff",
                        "Cutoff radius (D0)",
                        5,
                        150,
                        5,
                        40,
                        "Lower radius = stronger blur.",
                    ),
                    _param(
                        "order",
                        "Order (n)",
                        1,
                        6,
                        1,
                        2,
                        "Higher order creates a sharper cutoff.",
                    ),
                ],
            },
        ],
    },
    {
        "id": "edges",
        "label": "Detect edges",
        "description": "Highlight outlines and object boundaries.",
        "needs_gray": True,
        "default_mode": "sobel",
        "modes": [
            {
                "id": "sobel",
                "label": "Clear outlines",
                "algorithm": "Sobel Edge Detection",
                "section": "Section 4",
                "params": [],
            },
            {
                "id": "laplacian",
                "label": "Fine sharp edges",
                "algorithm": "Laplacian Edge Detection (4-neighbor)",
                "section": "Section 4",
                "params": [],
            },
        ],
    },
    {
        "id": "sharpen",
        "label": "Sharpen",
        "description": "Boost crispness and bring out subtle edges.",
        "needs_gray": True,
        "default_mode": "butterworth_hp",
        "modes": [
            {
                "id": "butterworth_hp",
                "label": "Edge boost",
                "algorithm": "Butterworth High-Pass Sharpening (FFT)",
                "section": "Section 7",
                "params": [
                    _param(
                        "cutoff",
                        "Cutoff radius (D0)",
                        5,
                        100,
                        5,
                        30,
                        "Controls which detail frequencies are boosted.",
                    ),
                    _param(
                        "order",
                        "Order (n)",
                        1,
                        6,
                        1,
                        2,
                        "Controls roll-off steepness.",
                    ),
                    _param(
                        "strength",
                        "Sharpen strength",
                        0.2,
                        3.0,
                        0.1,
                        1.0,
                        "Higher values give crisper edges.",
                    ),
                ],
            }
        ],
    },
    {
        "id": "frequency",
        "label": "Frequency filters",
        "description": "Filter low or high spatial frequencies via FFT.",
        "needs_gray": True,
        "default_mode": "ideal_lp",
        "modes": [
            {
                "id": "ideal_lp",
                "label": "Ideal Low-Pass",
                "algorithm": "Ideal Low-Pass Filter (FFT)",
                "section": "Section 6",
                "params": [
                    _param("cutoff", "Cutoff radius (R)", 5, 160, 5, 50)
                ],
            },
            {
                "id": "ideal_hp",
                "label": "Ideal High-Pass",
                "algorithm": "Ideal High-Pass Filter (FFT)",
                "section": "Section 6",
                "params": [
                    _param("cutoff", "Cutoff radius (R)", 5, 160, 5, 50)
                ],
            },
            {
                "id": "gaussian_lp",
                "label": "Gaussian Low-Pass",
                "algorithm": "Gaussian Low-Pass Filter (FFT)",
                "section": "Section 6",
                "params": [
                    _param("cutoff", "Cutoff radius (R)", 5, 160, 5, 50)
                ],
            },
            {
                "id": "gaussian_hp",
                "label": "Gaussian High-Pass",
                "algorithm": "Gaussian High-Pass Filter (FFT)",
                "section": "Section 6",
                "params": [
                    _param("cutoff", "Cutoff radius (R)", 5, 160, 5, 50)
                ],
            },
        ],
    },
    {
        "id": "segment",
        "label": "Separate objects",
        "description": "Isolate objects by their outlines or group pixels by color.",
        "needs_gray": False,
        "default_mode": "edge_fill",
        "modes": [
            {
                "id": "edge_fill",
                "label": "Outline + fill objects",
                "algorithm": "Edge-Based Segmentation + Hole Filling",
                "section": "Segmentation",
                "needs_gray": True,
                "params": [
                    _param(
                        "threshold",
                        "Edge sensitivity",
                        0.05,
                        1.0,
                        0.02,
                        0.15,
                        "Lower detects more edges; higher keeps strong outlines only.",
                    ),
                    _param(
                        "sigma",
                        "Smoothing (σ)",
                        0.5,
                        3.0,
                        0.1,
                        1.0,
                        "Gaussian smoothing before detecting edges.",
                    ),
                ],
            },
            {
                "id": "knn_color",
                "label": "Group by color (R / G / B)",
                "algorithm": "KNN Color Segmentation (KNeighborsClassifier)",
                "section": "Segmentation",
                "needs_gray": False,
                "params": [
                    _param(
                        "k",
                        "Neighbors (K)",
                        1,
                        6,
                        1,
                        3,
                        "Number of nearest Red/Green/Blue training samples.",
                    )
                ],
            },
        ],
    },
]

_GOAL_INDEX: dict[str, dict[str, Any]] = {g["id"]: g for g in FILTER_CATALOG}

_DISPATCH: dict[tuple[str, str], Callable[[np.ndarray, dict[str, Any]], np.ndarray]] = {
    ("grayscale", "luminance"): lambda img, p: alg.rgb_to_gray(img),
    ("binary", "threshold"): lambda img, p: alg.binary_threshold(
        img, threshold=int(p.get("threshold", 128))
    ),
    ("brightness", "bias"): lambda img, p: alg.adjust_brightness(
        img, bias=int(p.get("bias", 50))
    ),
    ("contrast", "stretch"): lambda img, p: alg.contrast_stretch(img),
    ("contrast", "hist_eq"): lambda img, p: alg.histogram_equalization(img),
    ("gamma", "gamma"): lambda img, p: alg.gamma_correction(
        img, gamma=float(p.get("gamma", 0.5))
    ),
    ("denoise", "median"): lambda img, p: alg.median_filter(
        img, kernel_size=int(p.get("kernel_size", 3))
    ),
    ("denoise", "average"): lambda img, p: alg.average_filter(
        img, kernel_size=int(p.get("kernel_size", 3))
    ),
    ("blur", "average"): lambda img, p: alg.average_filter(
        img, kernel_size=int(p.get("kernel_size", 5))
    ),
    ("blur", "gaussian_lp"): lambda img, p: alg.gaussian_low_pass_filter(
        img, cutoff=float(p.get("cutoff", 40))
    ),
    ("blur", "butterworth_lp"): lambda img, p: alg.butterworth_low_pass_filter(
        img, cutoff=float(p.get("cutoff", 40)), order=int(p.get("order", 2))
    ),
    ("edges", "sobel"): lambda img, p: alg.sobel_edge_detection(img),
    ("edges", "laplacian"): lambda img, p: alg.laplacian_edge_detection(img),
    ("sharpen", "butterworth_hp"): lambda img, p: alg.butterworth_high_pass_sharpen(
        img,
        cutoff=float(p.get("cutoff", 30)),
        order=int(p.get("order", 2)),
        strength=float(p.get("strength", 1.0)),
    ),
    ("frequency", "ideal_lp"): lambda img, p: alg.ideal_low_pass_filter(
        img, cutoff=float(p.get("cutoff", 50))
    ),
    ("frequency", "ideal_hp"): lambda img, p: alg.ideal_high_pass_filter(
        img, cutoff=float(p.get("cutoff", 50))
    ),
    ("frequency", "gaussian_lp"): lambda img, p: alg.gaussian_low_pass_filter(
        img, cutoff=float(p.get("cutoff", 50))
    ),
    ("frequency", "gaussian_hp"): lambda img, p: alg.gaussian_high_pass_filter(
        img, cutoff=float(p.get("cutoff", 50))
    ),
    ("segment", "edge_fill"): lambda img, p: alg.edge_based_segmentation(
        img,
        threshold=float(p.get("threshold", 0.15)),
        sigma=float(p.get("sigma", 1.0)),
    ),
    ("segment", "knn_color"): lambda img, p: alg.knn_color_segmentation(
        img, k=int(p.get("k", 3))
    ),
}


def apply_goal(
    img: np.ndarray,
    goal_id: str,
    mode_id: str | None = None,
    params: dict[str, Any] | None = None,
) -> tuple[np.ndarray, dict[str, Any]]:
    if goal_id not in _GOAL_INDEX:
        raise ValueError(f"Unknown goal: {goal_id}")

    goal = _GOAL_INDEX[goal_id]
    selected_mode_id = mode_id or goal["default_mode"]
    mode = next((m for m in goal["modes"] if m["id"] == selected_mode_id), None)
    if mode is None:
        raise ValueError(f"Unknown mode '{selected_mode_id}' for goal '{goal_id}'")

    fn = _DISPATCH[(goal_id, selected_mode_id)]
    safe_params = params or {}

    input_is_rgb = img.ndim == 3
    needs_gray = bool(mode.get("needs_gray", goal.get("needs_gray", False)))
    result = fn(img, safe_params)

    meta = {
        "goal_id": goal_id,
        "goal_label": goal["label"],
        "mode_id": selected_mode_id,
        "mode_label": mode["label"],
        "algorithm": mode["algorithm"],
        "section": mode["section"],
        "auto_converted_to_gray": input_is_rgb and needs_gray,
        "output_mode": "Grayscale" if result.ndim == 2 else "RGB",
        "params": safe_params,
    }
    return result, meta


def apply_noise(
    img: np.ndarray, noise_type: str = "salt_pepper", strength: float = 0.05
) -> tuple[np.ndarray, dict[str, Any]]:
    if noise_type == "gaussian":
        sigma = float(np.clip(strength, 1.0, 100.0))
        result = add_gaussian_noise(img, sigma=sigma)
        label = f"Gaussian noise (σ={sigma:.0f})"
    else:
        amount = float(np.clip(strength, 0.01, 0.4))
        result = add_salt_and_pepper_noise(img, amount=amount)
        label = f"Salt & pepper noise ({int(round(amount * 100))}%)"

    return result, {
        "algorithm": label,
        "output_mode": "Grayscale" if result.ndim == 2 else "RGB",
    }
