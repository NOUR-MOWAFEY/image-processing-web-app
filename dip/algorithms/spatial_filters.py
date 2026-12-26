import numpy as np

from ..utils import convolve2d


def _ensure_odd_kernel(kernel_size: int) -> int:
    k = int(np.clip(kernel_size, 3, 11))
    if k % 2 == 0:
        k += 1
    return k


def average_filter(img: np.ndarray, kernel_size: int = 3) -> np.ndarray:
    k = _ensure_odd_kernel(kernel_size)
    mask = np.ones((k, k), dtype=np.float64) / float(k * k)

    if img.ndim == 2:
        filtered = convolve2d(img, mask)
        return np.clip(filtered, 0, 255).astype(np.uint8)

    output = np.zeros_like(img, dtype=np.uint8)
    for c in range(img.shape[2]):
        filtered = convolve2d(img[:, :, c], mask)
        output[:, :, c] = np.clip(filtered, 0, 255).astype(np.uint8)
    return output


def _median_channel(channel: np.ndarray, k: int) -> np.ndarray:
    pad = k // 2
    padded = np.pad(channel, ((pad, pad), (pad, pad)), mode="edge")
    rows, cols = channel.shape

    neighbors = []
    for di in range(k):
        for dj in range(k):
            neighbors.append(padded[di : di + rows, dj : dj + cols])

    stacked = np.stack(neighbors, axis=0)
    return np.median(stacked, axis=0).astype(np.uint8)


def median_filter(img: np.ndarray, kernel_size: int = 3) -> np.ndarray:
    k = _ensure_odd_kernel(kernel_size)

    if img.ndim == 2:
        return _median_channel(img, k)

    output = np.zeros_like(img, dtype=np.uint8)
    for c in range(img.shape[2]):
        output[:, :, c] = _median_channel(img[:, :, c], k)
    return output
