from typing import Any

GOALS: list[dict[str, Any]] = [
    {
        "id": "grayscale",
        "label": "Convert to grayscale",
        "category": "Tone & Color",
        "description": "Turn a color photo into classic black-and-gray shades.",
        "methods": [
            {
                "id": "luminance",
                "label": "Standard Grayscale",
                "algorithm": "RGB → Gray (0.299R + 0.587G + 0.114B)",
                "needs_grayscale": False,
                "params": [],
            }
        ],
    },
    {
        "id": "binary",
        "label": "Black & white (binary)",
        "category": "Tone & Color",
        "description": "Convert the image to pure black and pure white pixels.",
        "methods": [
            {
                "id": "threshold",
                "label": "Thresholding",
                "algorithm": "Binary Thresholding",
                "needs_grayscale": True,
                "params": [
                    {
                        "name": "threshold",
                        "label": "Threshold (T)",
                        "type": "range",
                        "min": 0,
                        "max": 255,
                        "step": 1,
                        "default": 128,
                    }
                ],
            }
        ],
    },
    {
        "id": "brightness",
        "label": "Brighter / darker",
        "category": "Tone & Color",
        "description": "Make the whole image lighter or darker evenly.",
        "methods": [
            {
                "id": "bias",
                "label": "Brightness Shift",
                "algorithm": "Add Bias + Clip [0–255]",
                "needs_grayscale": False,
                "params": [
                    {
                        "name": "bias",
                        "label": "Brightness Bias",
                        "type": "range",
                        "min": -150,
                        "max": 150,
                        "step": 5,
                        "default": 50,
                    }
                ],
            }
        ],
    },
    {
        "id": "contrast",
        "label": "Improve contrast",
        "category": "Tone & Color",
        "description": "Make washed-out or flat images look clearer and punchier.",
        "methods": [
            {
                "id": "stretch",
                "label": "Balanced (keep color)",
                "algorithm": "Contrast Stretching",
                "needs_grayscale": False,
                "params": [],
            },
            {
                "id": "hist_eq",
                "label": "Strong (grayscale equalization)",
                "algorithm": "Histogram Equalization (CDF LUT)",
                "needs_grayscale": True,
                "params": [],
            },
        ],
    },
    {
        "id": "gamma",
        "label": "Fix dark / bright image",
        "category": "Tone & Color",
        "description": "Recover details in dark shadows or overly bright highlights.",
        "methods": [
            {
                "id": "gamma",
                "label": "Gamma Adjustment",
                "algorithm": "Power-Law Gamma Correction",
                "needs_grayscale": False,
                "params": [
                    {
                        "name": "gamma",
                        "label": "Gamma (γ)",
                        "type": "range",
                        "min": 0.2,
                        "max": 3.0,
                        "step": 0.05,
                        "default": 0.5,
                    }
                ],
            }
        ],
    },
    {
        "id": "denoise",
        "label": "Remove noise",
        "category": "Clean & Smooth",
        "description": "Clean up grainy speckles or black-and-white salt & pepper dots.",
        "methods": [
            {
                "id": "median",
                "label": "Dots & speckles (salt & pepper)",
                "algorithm": "Median Filter",
                "needs_grayscale": False,
                "params": [
                    {
                        "name": "kernel_size",
                        "label": "Filter Size",
                        "type": "range",
                        "min": 3,
                        "max": 7,
                        "step": 2,
                        "default": 3,
                    }
                ],
            },
            {
                "id": "average",
                "label": "Soft grain reduction",
                "algorithm": "Average Filter",
                "needs_grayscale": False,
                "params": [
                    {
                        "name": "kernel_size",
                        "label": "Filter Size",
                        "type": "range",
                        "min": 3,
                        "max": 9,
                        "step": 2,
                        "default": 3,
                    }
                ],
            },
        ],
    },
    {
        "id": "blur",
        "label": "Blur / smooth",
        "category": "Clean & Smooth",
        "description": "Soften details and create a smooth blurring effect.",
        "methods": [
            {
                "id": "average",
                "label": "Classic smooth (keeps color)",
                "algorithm": "Average Filter (Spatial)",
                "needs_grayscale": False,
                "params": [
                    {
                        "name": "kernel_size",
                        "label": "Filter Size",
                        "type": "range",
                        "min": 3,
                        "max": 11,
                        "step": 2,
                        "default": 5,
                    }
                ],
            },
            {
                "id": "gaussian_lp",
                "label": "Natural soft blur (FFT)",
                "algorithm": "Gaussian Low-Pass Filter (FFT)",
                "needs_grayscale": True,
                "params": [
                    {
                        "name": "cutoff",
                        "label": "Cutoff Radius (R)",
                        "type": "range",
                        "min": 5,
                        "max": 150,
                        "step": 1,
                        "default": 50,
                    }
                ],
            },
            {
                "id": "butterworth_lp",
                "label": "Controlled smooth blur (FFT)",
                "algorithm": "Butterworth Low-Pass Filter (FFT)",
                "needs_grayscale": True,
                "params": [
                    {
                        "name": "cutoff",
                        "label": "Cutoff Frequency (D₀)",
                        "type": "range",
                        "min": 5,
                        "max": 150,
                        "step": 1,
                        "default": 40,
                    },
                    {
                        "name": "order",
                        "label": "Filter Order (n)",
                        "type": "range",
                        "min": 1,
                        "max": 6,
                        "step": 1,
                        "default": 2,
                    },
                ],
            },
        ],
    },
    {
        "id": "edges",
        "label": "Detect edges",
        "category": "Detail & Structure",
        "description": "Highlight outlines and boundaries of objects in the image.",
        "methods": [
            {
                "id": "sobel",
                "label": "Strong clean outlines",
                "algorithm": "Sobel Operator (Gx, Gy)",
                "needs_grayscale": True,
                "params": [],
            },
            {
                "id": "laplacian",
                "label": "Fine all-direction outlines",
                "algorithm": "Laplacian (4-Neighborhood)",
                "needs_grayscale": True,
                "params": [],
            },
        ],
    },
    {
        "id": "sharpen",
        "label": "Sharpen",
        "category": "Detail & Structure",
        "description": "Make blurry details and edges crisper and more defined.",
        "methods": [
            {
                "id": "butterworth_hp",
                "label": "High-pass sharpening",
                "algorithm": "Butterworth High-Pass Sharpening (FFT)",
                "needs_grayscale": True,
                "params": [
                    {
                        "name": "cutoff",
                        "label": "Cutoff Frequency (D₀)",
                        "type": "range",
                        "min": 5,
                        "max": 120,
                        "step": 1,
                        "default": 30,
                    },
                    {
                        "name": "order",
                        "label": "Filter Order (n)",
                        "type": "range",
                        "min": 1,
                        "max": 6,
                        "step": 1,
                        "default": 2,
                    },
                    {
                        "name": "strength",
                        "label": "Sharpen Strength",
                        "type": "range",
                        "min": 0.2,
                        "max": 3.0,
                        "step": 0.1,
                        "default": 1.0,
                    },
                ],
            }
        ],
    },
    {
        "id": "frequency",
        "label": "Frequency filters",
        "category": "Frequency Domain",
        "description": "Filter low (smooth) or high (detail/edge) frequencies via FFT.",
        "methods": [
            {
                "id": "ideal_lp",
                "label": "Ideal Low Pass (keep smooth)",
                "algorithm": "Ideal Low-Pass Filter (FFT)",
                "needs_grayscale": True,
                "params": [
                    {
                        "name": "cutoff",
                        "label": "Cutoff Radius (R)",
                        "type": "range",
                        "min": 5,
                        "max": 150,
                        "step": 1,
                        "default": 50,
                    }
                ],
            },
            {
                "id": "ideal_hp",
                "label": "Ideal High Pass (keep edges)",
                "algorithm": "Ideal High-Pass Filter (FFT)",
                "needs_grayscale": True,
                "params": [
                    {
                        "name": "cutoff",
                        "label": "Cutoff Radius (R)",
                        "type": "range",
                        "min": 5,
                        "max": 150,
                        "step": 1,
                        "default": 50,
                    }
                ],
            },
            {
                "id": "gaussian_lp",
                "label": "Gaussian Low Pass (smooth)",
                "algorithm": "Gaussian Low-Pass Filter (FFT)",
                "needs_grayscale": True,
                "params": [
                    {
                        "name": "cutoff",
                        "label": "Cutoff Radius (R)",
                        "type": "range",
                        "min": 5,
                        "max": 150,
                        "step": 1,
                        "default": 50,
                    }
                ],
            },
            {
                "id": "gaussian_hp",
                "label": "Gaussian High Pass (edges)",
                "algorithm": "Gaussian High-Pass Filter (FFT)",
                "needs_grayscale": True,
                "params": [
                    {
                        "name": "cutoff",
                        "label": "Cutoff Radius (R)",
                        "type": "range",
                        "min": 5,
                        "max": 150,
                        "step": 1,
                        "default": 50,
                    }
                ],
            },
            {
                "id": "butterworth_lp",
                "label": "Butterworth Low Pass (smooth)",
                "algorithm": "Butterworth Low-Pass Filter (FFT)",
                "needs_grayscale": True,
                "params": [
                    {
                        "name": "cutoff",
                        "label": "Cutoff Frequency (D₀)",
                        "type": "range",
                        "min": 5,
                        "max": 150,
                        "step": 1,
                        "default": 40,
                    },
                    {
                        "name": "order",
                        "label": "Filter Order (n)",
                        "type": "range",
                        "min": 1,
                        "max": 6,
                        "step": 1,
                        "default": 2,
                    },
                ],
            },
            {
                "id": "butterworth_hp",
                "label": "Butterworth High Pass (edges)",
                "algorithm": "Butterworth High-Pass Filter (FFT)",
                "needs_grayscale": True,
                "params": [
                    {
                        "name": "cutoff",
                        "label": "Cutoff Frequency (D₀)",
                        "type": "range",
                        "min": 5,
                        "max": 150,
                        "step": 1,
                        "default": 40,
                    },
                    {
                        "name": "order",
                        "label": "Filter Order (n)",
                        "type": "range",
                        "min": 1,
                        "max": 6,
                        "step": 1,
                        "default": 2,
                    },
                ],
            },
        ],
    },
    {
        "id": "segment",
        "label": "Separate objects (segmentation)",
        "category": "Segmentation",
        "description": "Isolate objects by shape outlines or group pixels by color.",
        "methods": [
            {
                "id": "edge_fill",
                "label": "By object outline (fill shapes)",
                "algorithm": "Edge-Based Segmentation + Hole Filling",
                "needs_grayscale": True,
                "params": [
                    {
                        "name": "threshold",
                        "label": "Edge Threshold",
                        "type": "range",
                        "min": 0.05,
                        "max": 0.80,
                        "step": 0.01,
                        "default": 0.15,
                    },
                    {
                        "name": "sigma",
                        "label": "Smoothing (σ)",
                        "type": "range",
                        "min": 0.5,
                        "max": 3.0,
                        "step": 0.1,
                        "default": 1.0,
                    },
                ],
            },
            {
                "id": "knn_color",
                "label": "By color (Red / Green / Blue)",
                "algorithm": "KNN Color Segmentation",
                "needs_grayscale": False,
                "params": [
                    {
                        "name": "n_neighbors",
                        "label": "Neighbors (K)",
                        "type": "range",
                        "min": 1,
                        "max": 5,
                        "step": 2,
                        "default": 3,
                    },
                    {
                        "name": "palette",
                        "label": "Output Palette",
                        "type": "select",
                        "options": [
                            {"value": "rgb", "label": "Red / Green / Blue"},
                            {"value": "viridis", "label": "Viridis (notebook)"},
                        ],
                        "default": "rgb",
                    },
                ],
            },
        ],
    },
]
