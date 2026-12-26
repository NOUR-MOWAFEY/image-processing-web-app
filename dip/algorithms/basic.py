import numpy as np


def rgb_to_gray(img: np.ndarray) -> np.ndarray:
    if img.ndim == 2:
        return img.copy()

    r = img[:, :, 0].astype(np.float64)
    g = img[:, :, 1].astype(np.float64)
    b = img[:, :, 2].astype(np.float64)

    return (0.299 * r + 0.587 * g + 0.114 * b).astype(np.uint8)


def binary_threshold(img: np.ndarray, threshold: int = 128) -> np.ndarray:
    gray = rgb_to_gray(img)
    t = int(np.clip(threshold, 0, 255))

    binary = np.zeros_like(gray, dtype=np.uint8)
    binary[gray >= t] = 255
    return binary
