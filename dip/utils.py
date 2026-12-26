import base64
import io
import numpy as np
from PIL import Image, ImageDraw


def load_image_from_bytes(image_bytes: bytes) -> tuple[np.ndarray, bool]:
    with Image.open(io.BytesIO(image_bytes)) as pil_img:
        if pil_img.mode in ("L", "1", "LA"):
            gray = pil_img.convert("L")
            return np.array(gray, dtype=np.uint8), True

        rgb = pil_img.convert("RGB")
        arr = np.array(rgb, dtype=np.uint8)
        if np.array_equal(arr[:, :, 0], arr[:, :, 1]) and np.array_equal(
            arr[:, :, 1], arr[:, :, 2]
        ):
            return arr[:, :, 0].copy(), True
        return arr, False


def decode_data_url(data_url: str) -> bytes:
    if "," in data_url:
        _, encoded = data_url.split(",", 1)
    else:
        encoded = data_url
    return base64.b64decode(encoded)


def array_to_data_url(img: np.ndarray, fmt: str = "PNG") -> str:
    img_uint8 = np.clip(img, 0, 255).astype(np.uint8)
    if img_uint8.ndim == 2:
        pil_img = Image.fromarray(img_uint8, mode="L")
    else:
        pil_img = Image.fromarray(img_uint8, mode="RGB")

    buffer = io.BytesIO()
    pil_img.save(buffer, format=fmt)
    b64 = base64.b64encode(buffer.getvalue()).decode("ascii")
    mime = "image/png" if fmt.upper() == "PNG" else "image/jpeg"
    return f"data:{mime};base64,{b64}"


def compute_histogram(img: np.ndarray) -> list[int]:
    if img.ndim == 3:
        r = img[:, :, 0].astype(np.float32)
        g = img[:, :, 1].astype(np.float32)
        b = img[:, :, 2].astype(np.float32)
        gray = (0.299 * r + 0.587 * g + 0.114 * b).astype(np.uint8)
    else:
        gray = img.astype(np.uint8)

    hist = np.bincount(gray.ravel(), minlength=256)
    return hist.astype(int).tolist()


def convolve2d(channel: np.ndarray, kernel: np.ndarray) -> np.ndarray:
    kh, kw = kernel.shape
    pad_h = kh // 2
    pad_w = kw // 2

    channel_f = channel.astype(np.float64)
    padded = np.pad(channel_f, ((pad_h, pad_h), (pad_w, pad_w)), mode="edge")
    rows, cols = channel_f.shape
    output = np.zeros((rows, cols), dtype=np.float64)

    for ki in range(kh):
        for kj in range(kw):
            weight = kernel[ki, kj]
            if weight != 0:
                output += weight * padded[ki : ki + rows, kj : kj + cols]

    return output


def normalize_to_uint8(arr: np.ndarray) -> np.ndarray:
    max_val = float(np.max(arr))
    if max_val > 0:
        scaled = (arr / max_val) * 255.0
    else:
        scaled = arr
    return np.clip(scaled, 0, 255).astype(np.uint8)


def add_salt_and_pepper_noise(
    img: np.ndarray, amount: float = 0.05, seed: int | None = None
) -> np.ndarray:
    amount = float(np.clip(amount, 0.0, 0.5))
    rng = np.random.default_rng(seed)
    noisy = img.copy()

    rows, cols = noisy.shape[:2]
    random_map = rng.random((rows, cols))
    half = amount / 2.0

    salt_mask = random_map < half
    pepper_mask = (random_map >= half) & (random_map < amount)

    if noisy.ndim == 3:
        noisy[salt_mask] = [255, 255, 255]
        noisy[pepper_mask] = [0, 0, 0]
    else:
        noisy[salt_mask] = 255
        noisy[pepper_mask] = 0

    return noisy


def add_gaussian_noise(
    img: np.ndarray, sigma: float = 25.0, seed: int | None = None
) -> np.ndarray:
    sigma = float(np.clip(sigma, 1.0, 100.0))
    rng = np.random.default_rng(seed)
    noise = rng.normal(loc=0.0, scale=sigma, size=img.shape)
    noisy = img.astype(np.float64) + noise
    return np.clip(noisy, 0, 255).astype(np.uint8)


def generate_sample_image(width: int = 560, height: int = 380) -> np.ndarray:
    y_grad = np.linspace(28, 225, height, dtype=np.float32)[:, None]
    x_grad = np.linspace(220, 48, width, dtype=np.float32)[None, :]
    r = np.clip(0.35 * y_grad + 0.15 * x_grad + 35, 0, 255)
    g = np.clip(0.42 * y_grad + 0.10 * x_grad + 40, 0, 255)
    b = np.clip(0.28 * y_grad + 0.55 * x_grad + 30, 0, 255)
    bg = np.stack([r, g, b], axis=-1).astype(np.uint8)

    pil_img = Image.fromarray(bg, mode="RGB")
    draw = ImageDraw.Draw(pil_img)

    draw.ellipse([55, 70, 205, 220], fill=(235, 45, 45), outline=(255, 255, 255), width=3)
    draw.rectangle([235, 115, 385, 265], fill=(34, 210, 68), outline=(20, 20, 20), width=3)
    draw.polygon(
        [(445, 65), (520, 225), (370, 225)],
        fill=(38, 86, 240),
        outline=(255, 255, 255),
    )

    square = 16
    start_x, start_y = 55, 290
    for row in range(3):
        for col in range(28):
            color = (245, 245, 245) if (row + col) % 2 == 0 else (28, 28, 32)
            x0 = start_x + col * square
            y0 = start_y + row * square
            draw.rectangle([x0, y0, x0 + square - 1, y0 + square - 1], fill=color)

    draw.ellipse([275, 26, 335, 86], fill=(252, 232, 110), outline=(40, 40, 40), width=2)
    draw.ellipse([110, 125, 150, 165], fill=(240, 240, 245))

    return np.array(pil_img, dtype=np.uint8)
