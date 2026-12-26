# DIP Studio — Digital Image Processing Web Application

A clean, structured **Flask + NumPy** web application for Digital Image Processing. Users upload an RGB or grayscale image (JPG / PNG), pick the **result they want** (without needing to know algorithm names), and the Python backend applies the corresponding algorithm implemented from the course sections (`copy_of_imp27.py`).

## Screenshots

![DIP Studio Workspace Overview](assets/workspace-overview.png)

| Available Goals | Options & Noise Testing |
| :---: | :---: |
| ![Goal Selector](assets/filter-goals.png) | ![Options and Noise Removal](assets/options-and-noise.png) |

## Features

- **Supports RGB & Grayscale uploads** (JPG / PNG) with automatic RGB → Grayscale conversion when an algorithm requires grayscale.
- **Goal-based interface** covering every requirement in the project PDF:
  - Convert to grayscale (`rgb_to_gray`)
  - Black & white / binary (`binary_threshold`)
  - Brighter / darker (`adjust_brightness`)
  - Improve contrast (`contrast_stretch`, `histogram_equalization`)
  - Fix dark / bright image (`gamma_correction`)
  - Remove noise (`median_filter`, `average_filter`)
  - Blur / smooth (`average_filter`, `gaussian_low_pass_filter`, `butterworth_low_pass_filter`)
  - Detect edges (`sobel_edge_detection`, `laplacian_edge_detection`)
  - Sharpen (`butterworth_high_pass_sharpen`)
  - Frequency filters (`ideal_low_pass_filter`, `ideal_high_pass_filter`, `gaussian_low_pass_filter`, `gaussian_high_pass_filter`)
  - Separate objects / segmentation (`edge_based_segmentation` + hole filling, `knn_color_segmentation`)
- **Side-by-side & interactive split-slider comparison**, plus **Download Result (PNG)** and live **256-bin intensity histograms**.
- **All Bonus features included:**
  - Interactive sliders for threshold, brightness bias, gamma, kernel size, cutoff radius, Butterworth order, sharpen strength, edge sensitivity, Gaussian σ, and KNN `K`.
  - **Add Noise** buttons (Salt & Pepper and Gaussian) to test noise removal immediately.
  - **Filter chaining** ("Chain filter on current result" / "Use Result as Input") with a live pipeline history bar and **Undo Step**.
- **Built-in Sample Image** button so you can demo every filter immediately without hunting for a test photo.

## Project Structure

```text
DIP Project/
├── app.py                  # Flask server & REST API routes
├── requirements.txt        # Python dependencies
├── README.md               # Setup & usage guide
├── dip/
│   ├── __init__.py
│   ├── pipeline.py         # Maps user-friendly goals to algorithm functions & slider metadata
│   ├── utils.py            # Image I/O, base64 encoding, convolution, noise & sample generator
│   └── algorithms/         # Standalone DIP functions organized by section
│       ├── __init__.py
│       ├── basic.py            # Section 1: rgb_to_gray, binary_threshold
│       ├── enhancement.py      # Section 2: brightness, contrast stretch, gamma, histogram eq.
│       ├── spatial_filters.py  # Section 3: average_filter, median_filter
│       ├── edge_detection.py   # Section 4: sobel_edge_detection, laplacian_edge_detection
│       ├── frequency_filters.py # Sections 6 & 7: Ideal, Gaussian, Butterworth LP & HP (FFT)
│       └── segmentation.py     # Edge-based + hole filling, KNN color segmentation
├── templates/
│   └── index.html          # Clean single-page web UI
└── static/
    ├── css/
    │   └── styles.css      # Responsive styling
    └── js/
        └── app.js          # Upload, goal controls, chaining, histograms, download
```

## Installation & Running

1. Open a terminal inside the project folder:
   ```bash
   cd "DIP Project"
   ```

2. Activate the virtual environment (or create one if needed):
   ```bash
   # Linux / macOS
   source .venv/bin/activate

   # Windows (PowerShell)
   .venv\Scripts\Activate.ps1
   ```

   *(If `.venv` doesn't exist yet, create it with `python3 -m venv .venv` first.)*

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the Flask web app:
   ```bash
   python app.py
   ```

5. Open your browser at:
   ```text
   http://127.0.0.1:5000
   ```

## How the Code Maps to the Sections

| Function (`dip/algorithms.py`) | Reference | Formula / Implementation |
| --- | --- | --- |
| `rgb_to_gray(img)` | Section 1 | `0.299R + 0.587G + 0.114B` |
| `binary_threshold(img, threshold=128)` | Section 1 | `255` if `gray >= T` else `0` |
| `adjust_brightness(img, bias=50)` | Section 2 | `clip(img + bias, 0, 255)` |
| `contrast_stretch(img)` | Section 2 | `(c - r_min) * 255 / (r_max - r_min)` per channel |
| `gamma_correction(img, gamma=0.5)` | Section 2 | `clip((img / 255) ** gamma * 255, 0, 255)` |
| `histogram_equalization(img)` | Section 2 | `np.bincount` → CDF → LUT mapping |
| `average_filter(img, kernel_size=3)` | Section 3 | `k×k` mean mask `1 / (k*k)` via `convolve2d` (per channel, edge padded) |
| `median_filter(img, kernel_size=3)` | Section 3 | `k×k` neighborhood median per channel using NumPy slices |
| `sobel_edge_detection(img)` | Section 4 | `Gx` & `Gy` 3×3 kernels → `sqrt(Gx² + Gy²)` normalized to `0–255` |
| `laplacian_edge_detection(img)` | Section 4 | 4-neighbor kernel `[0,-1,0; -1,4,-1; 0,-1,0]` → `abs` normalized to `0–255` |
| `ideal_low_pass_filter` / `ideal_high_pass_filter` | Section 6 | FFT2 + circular mask at radius `R` |
| `gaussian_low_pass_filter` / `gaussian_high_pass_filter` | Section 6 | FFT2 + `exp(-D² / (2R²))` |
| `butterworth_low_pass_filter` | Section 7 | FFT2 + `1 / (1 + (D / D0)^(2n))` |
| `butterworth_high_pass_sharpen` | Section 7 | `img + strength * real(IFFT(H_hp * DFT(img)))` |
| `edge_based_segmentation` | Segmentation | NumPy Gaussian smoothing + Sobel + threshold + BFS flood-fill hole filling |
| `knn_color_segmentation` | Segmentation | `KNeighborsClassifier` trained on the exact Red/Green/Blue samples from the section |

> **Note:** No OpenCV (`cv2.medianBlur`, `cv2.Sobel`, etc.) or `scipy.ndimage` filter functions are used anywhere in the project.
