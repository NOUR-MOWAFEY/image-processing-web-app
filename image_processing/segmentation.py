from collections import deque

import numpy as np
from sklearn.neighbors import KNeighborsClassifier

from .basic import to_grayscale
from .spatial import gaussian_smooth, sobel_gradients


def _fill_holes(binary_mask: np.ndarray) -> np.ndarray:
    rows, cols = binary_mask.shape
    exterior = np.zeros((rows, cols), dtype=bool)
    queue: deque[tuple[int, int]] = deque()

    def _enqueue(r: int, c: int) -> None:
        if not binary_mask[r, c] and not exterior[r, c]:
            exterior[r, c] = True
            queue.append((r, c))

    for c in range(cols):
        _enqueue(0, c)
        _enqueue(rows - 1, c)
    for r in range(rows):
        _enqueue(r, 0)
        _enqueue(r, cols - 1)

    while queue:
        r, c = queue.popleft()
        if r > 0:
            _enqueue(r - 1, c)
        if r + 1 < rows:
            _enqueue(r + 1, c)
        if c > 0:
            _enqueue(r, c - 1)
        if c + 1 < cols:
            _enqueue(r, c + 1)

    return ~exterior


def edge_based_segmentation(
    img: np.ndarray, threshold: float = 0.15, sigma: float = 1.0
) -> np.ndarray:
    gray = to_grayscale(img).astype(np.float64) / 255.0
    smoothed = gaussian_smooth(gray, sigma=sigma)

    _, _, magnitude = sobel_gradients(smoothed)
    edges = magnitude > float(threshold)
    filled = _fill_holes(edges)

    return (filled.astype(np.uint8)) * 255


def knn_color_segmentation(
    img: np.ndarray, n_neighbors: int = 3, palette: str = "rgb"
) -> np.ndarray:
    if img.ndim == 2:
        rgb = np.stack([img, img, img], axis=-1)
    else:
        rgb = img[:, :, :3]

    x_train = np.array(
        [
            [255, 0, 0],
            [250, 10, 10],
            [0, 255, 0],
            [10, 250, 10],
            [0, 0, 255],
            [10, 10, 250],
        ],
        dtype=np.float64,
    )
    y_train = np.array([0, 0, 1, 1, 2, 2])

    k = max(1, min(int(n_neighbors), len(x_train)))
    knn = KNeighborsClassifier(n_neighbors=k)
    knn.fit(x_train, y_train)

    pixels = rgb.reshape(-1, 3).astype(np.float64)
    labels = knn.predict(pixels)
    segmented = labels.reshape(rgb.shape[:2])

    if palette == "viridis":
        class_colors = np.array(
            [
                [68, 1, 84],
                [33, 145, 140],
                [253, 231, 37],
            ],
            dtype=np.uint8,
        )
    else:
        class_colors = np.array(
            [
                [239, 68, 68],
                [34, 197, 94],
                [59, 130, 246],
            ],
            dtype=np.uint8,
        )

    return class_colors[segmented]
