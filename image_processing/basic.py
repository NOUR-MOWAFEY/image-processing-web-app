import numpy as np


def to_grayscale(img: np.ndarray) -> np.ndarray:
    if img.ndim == 2:
        return img.copy()

    r = img[:, :, 0].astype(np.float64)
    g = img[:, :, 1].astype(np.float64)
    b = img[:, :, 2].astype(np.float64)

    gray = (0.299 * r + 0.587 * g + 0.114 * b).astype(np.uint8)
    return gray


def binary_threshold(img: np.ndarray, threshold: int = 128) -> np.ndarray:
    gray = to_grayscale(img)
    threshold = int(np.clip(threshold, 0, 255))

    binary = np.zeros_like(gray, dtype=np.uint8)
    binary[gray >= threshold] = 255
    return binary


def adjust_brightness(img: np.ndarray, bias: int = 50) -> np.ndarray:
    bright = img.astype(np.int32) + int(bias)
    return np.clip(bright, 0, 255).astype(np.uint8)


def contrast_stretching(img: np.ndarray) -> np.ndarray:
    if img.ndim == 2:
        channel = img.astype(np.float32)
        r_min = np.min(channel)
        r_max = np.max(channel)
        if r_max > r_min:
            return np.clip(
                (channel - r_min) * 255.0 / (r_max - r_min), 0, 255
            ).astype(np.uint8)
        return channel.astype(np.uint8)

    stretched = np.zeros_like(img, dtype=np.uint8)
    for c in range(img.shape[2]):
        channel = img[:, :, c].astype(np.float32)
        r_min = np.min(channel)
        r_max = np.max(channel)
        if r_max > r_min:
            stretched[:, :, c] = np.clip(
                (channel - r_min) * 255.0 / (r_max - r_min), 0, 255
            ).astype(np.uint8)
        else:
            stretched[:, :, c] = channel.astype(np.uint8)

    return stretched


def gamma_correction(img: np.ndarray, gamma: float = 0.5) -> np.ndarray:
    gamma = max(float(gamma), 0.05)
    normalized = img.astype(np.float32) / 255.0
    corrected = np.power(normalized, gamma)
    return np.clip(corrected * 255.0, 0, 255).astype(np.uint8)


def histogram_equalization(img: np.ndarray) -> np.ndarray:
    gray = to_grayscale(img)

    hist = np.bincount(gray.ravel(), minlength=256)
    cdf = hist.cumsum()

    nonzero_cdf = cdf[cdf > 0]
    if nonzero_cdf.size == 0:
        return gray.copy()

    cdf_min = nonzero_cdf.min()
    total_pixels = gray.size

    if total_pixels > cdf_min:
        lut = np.round((cdf - cdf_min) * 255.0 / (total_pixels - cdf_min))
        lut = np.clip(lut, 0, 255).astype(np.uint8)
    else:
        lut = np.arange(256, dtype=np.uint8)

    return lut[gray]


def compute_histogram(img: np.ndarray) -> list[int]:
    gray = to_grayscale(img)
    return np.bincount(gray.ravel(), minlength=256).tolist()
