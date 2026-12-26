import numpy as np

from .basic import rgb_to_gray


def adjust_brightness(img: np.ndarray, bias: int = 50) -> np.ndarray:
    bright = img.astype(np.int32) + int(bias)
    return np.clip(bright, 0, 255).astype(np.uint8)


def contrast_stretch(img: np.ndarray) -> np.ndarray:
    if img.ndim == 2:
        channel = img.astype(np.float32)
        r_min = float(np.min(channel))
        r_max = float(np.max(channel))
        if r_max > r_min:
            return np.clip(
                (channel - r_min) * 255.0 / (r_max - r_min), 0, 255
            ).astype(np.uint8)
        return img.copy()

    stretched = np.zeros_like(img, dtype=np.uint8)
    for c in range(img.shape[2]):
        channel = img[:, :, c].astype(np.float32)
        r_min = float(np.min(channel))
        r_max = float(np.max(channel))
        if r_max > r_min:
            stretched[:, :, c] = np.clip(
                (channel - r_min) * 255.0 / (r_max - r_min), 0, 255
            ).astype(np.uint8)
        else:
            stretched[:, :, c] = channel.astype(np.uint8)
    return stretched


def gamma_correction(img: np.ndarray, gamma: float = 0.5) -> np.ndarray:
    gamma = float(max(gamma, 0.05))
    normalized = img.astype(np.float32) / 255.0
    corrected = np.power(normalized, gamma)
    return np.clip(corrected * 255.0, 0, 255).astype(np.uint8)


def histogram_equalization(img: np.ndarray) -> np.ndarray:
    gray = rgb_to_gray(img)

    hist = np.bincount(gray.ravel(), minlength=256)

    cdf = hist.cumsum()

    nonzero = cdf[cdf > 0]
    if nonzero.size == 0:
        return gray.copy()
    cdf_min = int(nonzero.min())
    total_pixels = int(gray.size)

    if total_pixels > cdf_min:
        lut = np.round((cdf - cdf_min) * 255.0 / (total_pixels - cdf_min))
        lut = np.clip(lut, 0, 255).astype(np.uint8)
    else:
        lut = np.arange(256, dtype=np.uint8)

    return lut[gray]
