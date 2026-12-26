import numpy as np

from ..utils import convolve2d, normalize_to_uint8
from .basic import rgb_to_gray


def sobel_edge_detection(img: np.ndarray) -> np.ndarray:
    gray = rgb_to_gray(img).astype(np.float64)

    gx_kernel = np.array(
        [[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=np.float64
    )
    gy_kernel = np.array(
        [[-1, -2, -1], [0, 0, 0], [1, 2, 1]], dtype=np.float64
    )

    gradient_x = convolve2d(gray, gx_kernel)
    gradient_y = convolve2d(gray, gy_kernel)

    magnitude = np.sqrt(gradient_x**2 + gradient_y**2)
    return normalize_to_uint8(magnitude)


def laplacian_edge_detection(img: np.ndarray) -> np.ndarray:
    gray = rgb_to_gray(img).astype(np.float64)

    kernel = np.array(
        [[0, -1, 0], [-1, 4, -1], [0, -1, 0]], dtype=np.float64
    )

    laplacian = np.abs(convolve2d(gray, kernel))
    return normalize_to_uint8(laplacian)
