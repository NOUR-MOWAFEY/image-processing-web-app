# DIP Studio — Digital Image Processing Web Application

A clean, modular Python + Flask web application that lets users upload an image (RGB or grayscale, JPG or PNG), choose the **goal** they want without memorizing algorithm names, view the original and processed images side by side, and download the result.

Every algorithm is implemented directly from the course section code using NumPy and Python loops (no ready-made filter functions like `cv2.medianBlur` or `cv2.Sobel`), with each algorithm organized in its own clean function.

![DIP Studio Home](assets/Home.png)

---

## Features

- **All 11 required goals**:
  | User Goal | Algorithm(s) Used | Course Section | Function |
  |---|---|---|---|
  | Convert to grayscale | `0.299R + 0.587G + 0.114B` | Section 1 | `to_grayscale(img)` |
  | Black & white (binary) | Thresholding (default `T = 128`) | Section 1 | `binary_threshold(img, threshold)` |
  | Brighter / darker | Add bias + clip `[0–255]` | Section 2 | `adjust_brightness(img, bias)` |
  | Improve contrast | Contrast stretching, Histogram equalization (CDF LUT) | Section 2 | `contrast_stretching(img)`, `histogram_equalization(img)` |
  | Fix dark / bright image | Power-law gamma correction | Section 2 | `gamma_correction(img, gamma)` |
  | Remove noise | Median filter, Average filter | Section 3 | `median_filter(img, kernel_size)`, `average_filter(img, kernel_size)` |
  | Blur / smooth | Average filter, Gaussian LPF (FFT), Butterworth LPF (FFT) | Sections 3, 6, 7 | `average_filter`, `gaussian_low_pass`, `butterworth_low_pass` |
  | Detect edges | Sobel (`Gx`, `Gy`), Laplacian (4-neighbor) | Section 4 | `sobel_edges(img)`, `laplacian_edges(img)` |
  | Sharpen | Butterworth high-pass sharpening | Section 7 | `butterworth_sharpen(img, cutoff, order, strength)` |
  | Frequency filters | Ideal, Gaussian, and Butterworth LP / HP (FFT) | Sections 6 & 7 | `ideal_low_pass`, `ideal_high_pass`, `gaussian_low_pass`, `gaussian_high_pass`, `butterworth_low_pass`, `butterworth_high_pass` |
  | Separate objects (segmentation) | Edge-based segmentation + hole filling, KNN color segmentation (`K=3`) | Segmentation | `edge_based_segmentation(img, threshold, sigma)`, `knn_color_segmentation(img, n_neighbors, palette)` |

- **Automatic RGB → Grayscale conversion** for filters that operate on grayscale images.
- **Side-by-side comparison**: keeps the **Original** image on the left and the latest **Result** on the right with a one-click **Download** button.
- **Bonus features included**:
  - Interactive **parameter sliders** (threshold, brightness bias, gamma, filter size, cutoff radius, filter order, sharpen strength, edge threshold, smoothing sigma, KNN `K`).
  - **Add noise** buttons (**Salt & Pepper** and **Gaussian**) to test denoising right inside the app.
  - **Filter pipeline chaining** (enabled by default): stack multiple filters sequentially, remove any specific filter with its `×` button (downstream filters automatically re-run), plus **Undo**, **Use Result as Input**, and **Reset to Original**.
  - **Expandable grayscale intensity histogram** comparison rendered offline via HTML5 `<canvas>`.
  - **Built-in sample image** for quick demos during lab discussions.
  - Automatic server-side resizing to a max side of `1024 px` (supporting uploads and form payloads up to `16 MB`).

---

## Project Structure

```text
DIP Project/
├── app.py                     # Flask backend and API routes
├── image_processing/
│   ├── __init__.py            # Dispatcher (apply_goal) and package exports
│   ├── catalog.py             # Goal/method registry (GOALS) and slider definitions
│   ├── basic.py               # Sections 1 & 2: grayscale, binary, brightness, contrast, gamma, histogram eq
│   ├── spatial.py             # Sections 3 & 4: average, median, Sobel, Laplacian, noise helpers
│   ├── frequency.py           # Sections 6 & 7: FFT Ideal / Gaussian / Butterworth LP & HP, sharpening
│   └── segmentation.py        # Edge-based segmentation + BFS hole filling, KNN color segmentation
├── templates/
│   └── index.html             # Main web page
├── static/
│   ├── style.css              # Clean, responsive UI styles
│   └── app.js                 # Upload, dynamic sliders, pipeline chaining, histogram, download
├── assets/
│   └── Home.png               # App screenshot
├── .gitignore                 # Ignores __pycache__, *.pyc, .venv, .env
├── requirements.txt           # Python dependencies
└── README.md
```

---

## Installation & Running

### 1. Create and activate a virtual environment (recommended)

```bash
python3 -m venv .venv
source .venv/bin/activate        # Linux / macOS
# .venv\Scripts\activate         # Windows
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the web application

```bash
python app.py
```

For local development with auto-reload and debug mode enabled:

```bash
FLASK_DEBUG=1 python app.py
```

### 4. Open in your browser

Visit **http://127.0.0.1:5000**
