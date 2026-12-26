import numpy as np

from ..utils import normalize_to_uint8
from .basic import rgb_to_gray


def _frequency_distance(rows: int, cols: int) -> np.ndarray:
    crow, ccol = rows // 2, cols // 2
    y, x = np.ogrid[:rows, :cols]
    return np.sqrt((x - ccol) ** 2 + (y - crow) ** 2)


def _apply_fft_mask(
    gray: np.ndarray, mask: np.ndarray, normalize: bool = False
) -> np.ndarray:
    f = np.fft.fft2(gray.astype(np.float64))
    fshift = np.fft.fftshift(f)
    filtered_shift = fshift * mask
    img_back = np.abs(np.fft.ifft2(np.fft.ifftshift(filtered_shift)))

    if normalize:
        return normalize_to_uint8(img_back)
    return np.clip(img_back, 0, 255).astype(np.uint8)


def ideal_low_pass_filter(img: np.ndarray, cutoff: float = 50.0) -> np.ndarray:
    gray = rgb_to_gray(img)
    r = max(float(cutoff), 1.0)
    distance = _frequency_distance(*gray.shape)
    mask_low = (distance <= r).astype(np.float64)
    return _apply_fft_mask(gray, mask_low, normalize=False)


def ideal_high_pass_filter(img: np.ndarray, cutoff: float = 50.0) -> np.ndarray:
    gray = rgb_to_gray(img)
    r = max(float(cutoff), 1.0)
    distance = _frequency_distance(*gray.shape)
    mask_high = (distance > r).astype(np.float64)
    return _apply_fft_mask(gray, mask_high, normalize=True)


def gaussian_low_pass_filter(img: np.ndarray, cutoff: float = 50.0) -> np.ndarray:
    gray = rgb_to_gray(img)
    r = max(float(cutoff), 1.0)
    distance = _frequency_distance(*gray.shape)
    mask_g_low = np.exp(-(distance**2) / (2.0 * (r**2)))
    return _apply_fft_mask(gray, mask_g_low, normalize=False)


def gaussian_high_pass_filter(img: np.ndarray, cutoff: float = 50.0) -> np.ndarray:
    gray = rgb_to_gray(img)
    r = max(float(cutoff), 1.0)
    distance = _frequency_distance(*gray.shape)
    mask_g_low = np.exp(-(distance**2) / (2.0 * (r**2)))
    mask_g_high = 1.0 - mask_g_low
    return _apply_fft_mask(gray, mask_g_high, normalize=True)


def butterworth_low_pass_filter(
    img: np.ndarray, cutoff: float = 40.0, order: int = 2
) -> np.ndarray:
    gray = rgb_to_gray(img)
    d0 = max(float(cutoff), 1.0)
    n = max(int(order), 1)
    distance = _frequency_distance(*gray.shape)
    mask = 1.0 / (1.0 + (distance / d0) ** (2 * n))
    return _apply_fft_mask(gray, mask, normalize=False)


def butterworth_high_pass_sharpen(
    img: np.ndarray,
    cutoff: float = 30.0,
    order: int = 2,
    strength: float = 1.0,
) -> np.ndarray:
    gray = rgb_to_gray(img).astype(np.float64)
    d0 = max(float(cutoff), 1.0)
    n = max(int(order), 1)
    strength = float(max(strength, 0.0))

    dft = np.fft.fft2(gray)
    dft_shift = np.fft.fftshift(dft)

    distance = _frequency_distance(*gray.shape)
    low_pass_mask = 1.0 / (1.0 + (distance / d0) ** (2 * n))
    high_pass_mask = 1.0 - low_pass_mask

    fshift = dft_shift * high_pass_mask
    high_freq_edges = np.real(np.fft.ifft2(np.fft.ifftshift(fshift)))

    sharpened = gray + (strength * high_freq_edges)
    return np.clip(sharpened, 0, 255).astype(np.uint8)
