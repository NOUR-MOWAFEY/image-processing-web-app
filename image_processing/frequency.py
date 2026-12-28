import numpy as np

from .basic import to_grayscale


def _distance_matrix(rows: int, cols: int) -> np.ndarray:
    crow, ccol = rows // 2, cols // 2
    y, x = np.ogrid[:rows, :cols]
    return np.sqrt((x - ccol) ** 2 + (y - crow) ** 2)


def _apply_frequency_mask(gray: np.ndarray, mask: np.ndarray) -> np.ndarray:
    dft = np.fft.fft2(gray.astype(np.float64))
    dft_shift = np.fft.fftshift(dft)
    filtered_shift = dft_shift * mask
    img_back = np.abs(np.fft.ifft2(np.fft.ifftshift(filtered_shift)))
    return np.clip(img_back, 0, 255).astype(np.uint8)


def ideal_low_pass(img: np.ndarray, cutoff: float = 50) -> np.ndarray:
    gray = to_grayscale(img)
    cutoff = max(float(cutoff), 1.0)
    distance = _distance_matrix(*gray.shape)
    mask_low = (distance <= cutoff).astype(np.float64)
    return _apply_frequency_mask(gray, mask_low)


def ideal_high_pass(img: np.ndarray, cutoff: float = 50) -> np.ndarray:
    gray = to_grayscale(img)
    cutoff = max(float(cutoff), 1.0)
    distance = _distance_matrix(*gray.shape)
    mask_high = (distance > cutoff).astype(np.float64)
    return _apply_frequency_mask(gray, mask_high)


def gaussian_low_pass(img: np.ndarray, cutoff: float = 50) -> np.ndarray:
    gray = to_grayscale(img)
    cutoff = max(float(cutoff), 1.0)
    distance = _distance_matrix(*gray.shape)
    mask_g_low = np.exp(-(distance**2) / (2.0 * (cutoff**2)))
    return _apply_frequency_mask(gray, mask_g_low)


def gaussian_high_pass(img: np.ndarray, cutoff: float = 50) -> np.ndarray:
    gray = to_grayscale(img)
    cutoff = max(float(cutoff), 1.0)
    distance = _distance_matrix(*gray.shape)
    mask_g_low = np.exp(-(distance**2) / (2.0 * (cutoff**2)))
    mask_g_high = 1.0 - mask_g_low
    return _apply_frequency_mask(gray, mask_g_high)


def butterworth_low_pass(
    img: np.ndarray, cutoff: float = 40, order: int = 2
) -> np.ndarray:
    gray = to_grayscale(img)
    cutoff = max(float(cutoff), 1.0)
    order = max(int(order), 1)
    distance = _distance_matrix(*gray.shape)
    mask = 1.0 / (1.0 + (distance / cutoff) ** (2 * order))
    return _apply_frequency_mask(gray, mask)


def butterworth_high_pass(
    img: np.ndarray, cutoff: float = 40, order: int = 2
) -> np.ndarray:
    gray = to_grayscale(img)
    cutoff = max(float(cutoff), 1.0)
    order = max(int(order), 1)
    distance = _distance_matrix(*gray.shape)
    low_pass_mask = 1.0 / (1.0 + (distance / cutoff) ** (2 * order))
    high_pass_mask = 1.0 - low_pass_mask
    return _apply_frequency_mask(gray, high_pass_mask)


def butterworth_sharpen(
    img: np.ndarray,
    cutoff: float = 30,
    order: int = 2,
    strength: float = 1.0,
) -> np.ndarray:
    gray = to_grayscale(img).astype(np.float64)
    cutoff = max(float(cutoff), 1.0)
    order = max(int(order), 1)
    strength = max(float(strength), 0.0)

    dft = np.fft.fft2(gray)
    dft_shift = np.fft.fftshift(dft)

    distance = _distance_matrix(*gray.shape)
    low_pass_mask = 1.0 / (1.0 + (distance / cutoff) ** (2 * order))
    high_pass_mask = 1.0 - low_pass_mask

    fshift = dft_shift * high_pass_mask
    high_freq_edges = np.real(np.fft.ifft2(np.fft.ifftshift(fshift)))

    sharpened = gray + (strength * high_freq_edges)
    return np.clip(sharpened, 0, 255).astype(np.uint8)
