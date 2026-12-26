from collections import deque
import numpy as np
from sklearn.neighbors import KNeighborsClassifier

from ..utils import convolve2d
from .basic import rgb_to_gray


def _gaussian_kernel_2d(sigma: float) -> np.ndarray:
    sigma = max(float(sigma), 0.3)
    radius = max(1, int(np.ceil(3.0 * sigma)))
    coords = np.arange(-radius, radius + 1, dtype=np.float64)
    xx, yy = np.meshgrid(coords, coords)
    kernel = np.exp(-(xx**2 + yy**2) / (2.0 * sigma**2))
    kernel /= np.sum(kernel)
    return kernel


def _fill_holes_binary(binary_mask: np.ndarray) -> np.ndarray:
    rows, cols = binary_mask.shape
    exterior = np.zeros((rows, cols), dtype=bool)
    queue: deque[tuple[int, int]] = deque()

    for c in range(cols):
        if not binary_mask[0, c] and not exterior[0, c]:
            exterior[0, c] = True
            queue.append((0, c))
        if not binary_mask[rows - 1, c] and not exterior[rows - 1, c]:
            exterior[rows - 1, c] = True
            queue.append((rows - 1, c))
    for r in range(rows):
        if not binary_mask[r, 0] and not exterior[r, 0]:
            exterior[r, 0] = True
            queue.append((r, 0))
        if not binary_mask[r, cols - 1] and not exterior[r, cols - 1]:
            exterior[r, cols - 1] = True
            queue.append((r, cols - 1))

    while queue:
        r, c = queue.popleft()
        if r > 0 and not binary_mask[r - 1, c] and not exterior[r - 1, c]:
            exterior[r - 1, c] = True
            queue.append((r - 1, c))
        if r + 1 < rows and not binary_mask[r + 1, c] and not exterior[r + 1, c]:
            exterior[r + 1, c] = True
            queue.append((r + 1, c))
        if c > 0 and not binary_mask[r, c - 1] and not exterior[r, c - 1]:
            exterior[r, c - 1] = True
            queue.append((r, c - 1))
        if c + 1 < cols and not binary_mask[r, c + 1] and not exterior[r, c + 1]:
            exterior[r, c + 1] = True
            queue.append((r, c + 1))

    return ~exterior


def edge_based_segmentation(
    img: np.ndarray, threshold: float = 0.15, sigma: float = 1.0
) -> np.ndarray:
    gray = rgb_to_gray(img).astype(np.float64) / 255.0

    g_kernel = _gaussian_kernel_2d(sigma)
    smoothed = convolve2d(gray, g_kernel)

    gx_kernel = np.array(
        [[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=np.float64
    )
    gy_kernel = np.array(
        [[-1, -2, -1], [0, 0, 0], [1, 2, 1]], dtype=np.float64
    )
    gx = convolve2d(smoothed, gx_kernel)
    gy = convolve2d(smoothed, gy_kernel)
    magnitude = np.sqrt(gx**2 + gy**2)

    thresh = float(np.clip(threshold, 0.01, 2.0))
    edges = magnitude > thresh

    filled = _fill_holes_binary(edges)
    return (filled.astype(np.uint8)) * 255


def knn_color_segmentation(img: np.ndarray, k: int = 3) -> np.ndarray:
    if img.ndim == 2:
        rgb = np.stack([img, img, img], axis=-1)
    else:
        rgb = img

    x_train = np.array(
        [
            [255, 0, 0],
            [250, 10, 10],
            [0, 255, 0],
            [10, 250, 10],
            [0, 0, 255],
            [10, 10, 250],
        ],
        dtype=np.float32,
    )
    y_train = np.array([0, 0, 1, 1, 2, 2])

    k_val = int(np.clip(k, 1, len(x_train)))
    knn = KNeighborsClassifier(n_neighbors=k_val)
    knn.fit(x_train, y_train)

    pixels = rgb.reshape(-1, 3).astype(np.float32)
    labels = knn.predict(pixels).reshape(rgb.shape[:2])

    palette = np.array(
        [
            [230, 57, 70],
            [42, 185, 110],
            [59, 130, 246],
        ],
        dtype=np.uint8,
    )
    return palette[labels]
