import numpy as np

from .basic import to_grayscale


def _ensure_odd_kernel(kernel_size: int, minimum: int = 3, maximum: int = 11) -> int:
    k = int(kernel_size)
    k = max(minimum, min(maximum, k))
    if k % 2 == 0:
        k += 1
    return min(k, maximum)


def _convolve2d(channel: np.ndarray, kernel: np.ndarray) -> np.ndarray:
    kh, kw = kernel.shape
    pad_h, pad_w = kh // 2, kw // 2
    padded = np.pad(channel.astype(np.float64), ((pad_h, pad_h), (pad_w, pad_w)), mode="edge")
    rows, cols = channel.shape
    output = np.zeros((rows, cols), dtype=np.float64)

    for ki in range(kh):
        for kj in range(kw):
            weight = kernel[ki, kj]
            if weight != 0:
                output += weight * padded[ki : ki + rows, kj : kj + cols]

    return output


def average_filter(img: np.ndarray, kernel_size: int = 3) -> np.ndarray:
    k = _ensure_odd_kernel(kernel_size, minimum=3, maximum=11)
    mask = np.ones((k, k), dtype=np.float64) / (k * k)

    if img.ndim == 2:
        result = _convolve2d(img, mask)
        return np.clip(result, 0, 255).astype(np.uint8)

    output = np.zeros_like(img, dtype=np.uint8)
    for c in range(img.shape[2]):
        result = _convolve2d(img[:, :, c], mask)
        output[:, :, c] = np.clip(result, 0, 255).astype(np.uint8)
    return output


def median_filter(img: np.ndarray, kernel_size: int = 3) -> np.ndarray:
    k = _ensure_odd_kernel(kernel_size, minimum=3, maximum=9)
    pad = k // 2

    def _median_channel(channel: np.ndarray) -> np.ndarray:
        rows, cols = channel.shape
        padded = np.pad(channel, ((pad, pad), (pad, pad)), mode="edge")
        neighbors = np.empty((k * k, rows, cols), dtype=channel.dtype)
        idx = 0
        for di in range(k):
            for dj in range(k):
                neighbors[idx] = padded[di : di + rows, dj : dj + cols]
                idx += 1
        neighbors.sort(axis=0)
        return neighbors[(k * k) // 2]

    if img.ndim == 2:
        return _median_channel(img).astype(np.uint8)

    output = np.zeros_like(img, dtype=np.uint8)
    for c in range(img.shape[2]):
        output[:, :, c] = _median_channel(img[:, :, c])
    return output


def sobel_gradients(gray_float: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    gx_kernel = np.array(
        [
            [-1, 0, 1],
            [-2, 0, 2],
            [-1, 0, 1],
        ],
        dtype=np.float64,
    )
    gy_kernel = np.array(
        [
            [-1, -2, -1],
            [0, 0, 0],
            [1, 2, 1],
        ],
        dtype=np.float64,
    )

    gradient_x = _convolve2d(gray_float, gx_kernel)
    gradient_y = _convolve2d(gray_float, gy_kernel)
    magnitude = np.sqrt(gradient_x**2 + gradient_y**2)
    return gradient_x, gradient_y, magnitude


def sobel_edges(img: np.ndarray) -> np.ndarray:
    gray = to_grayscale(img).astype(np.float64)
    _, _, magnitude = sobel_gradients(gray)

    max_val = magnitude.max()
    if max_val > 0:
        magnitude = (magnitude / max_val) * 255.0
    return np.clip(magnitude, 0, 255).astype(np.uint8)


def laplacian_edges(img: np.ndarray) -> np.ndarray:
    gray = to_grayscale(img).astype(np.float64)

    kernel = np.array(
        [
            [0, -1, 0],
            [-1, 4, -1],
            [0, -1, 0],
        ],
        dtype=np.float64,
    )

    laplacian = np.abs(_convolve2d(gray, kernel))
    max_val = laplacian.max()
    if max_val > 0:
        laplacian = (laplacian / max_val) * 255.0
    return np.clip(laplacian, 0, 255).astype(np.uint8)


def gaussian_smooth(gray_float: np.ndarray, sigma: float = 1.0) -> np.ndarray:
    sigma = max(float(sigma), 0.1)
    radius = max(1, int(np.ceil(3.0 * sigma)))
    coords = np.arange(-radius, radius + 1, dtype=np.float64)
    kernel_1d = np.exp(-(coords**2) / (2.0 * sigma**2))
    kernel_1d /= kernel_1d.sum()

    temp = _convolve2d(gray_float, kernel_1d.reshape(1, -1))
    return _convolve2d(temp, kernel_1d.reshape(-1, 1))


def add_salt_and_pepper_noise(img: np.ndarray, amount: float = 0.05) -> np.ndarray:
    amount = float(np.clip(amount, 0.0, 0.5))
    noisy = img.copy()
    rng = np.random.default_rng()

    hw = img.shape[:2]
    probs = rng.random(hw)
    salt_mask = probs < (amount / 2.0)
    pepper_mask = (probs >= (amount / 2.0)) & (probs < amount)

    if noisy.ndim == 2:
        noisy[salt_mask] = 255
        noisy[pepper_mask] = 0
    else:
        noisy[salt_mask, :] = 255
        noisy[pepper_mask, :] = 0
    return noisy


def add_gaussian_noise(img: np.ndarray, sigma: float = 20.0) -> np.ndarray:
    sigma = float(np.clip(sigma, 1.0, 80.0))
    rng = np.random.default_rng()
    noise = rng.normal(0.0, sigma, size=img.shape)
    noisy = img.astype(np.float64) + noise
    return np.clip(noisy, 0, 255).astype(np.uint8)
