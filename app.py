import base64
import io
import json
import os
import time
from typing import Any

import numpy as np
from flask import Flask, jsonify, render_template, request
from PIL import Image, ImageDraw, ImageOps
from werkzeug.exceptions import RequestEntityTooLarge

from image_processing import (
    GOALS,
    add_gaussian_noise,
    add_salt_and_pepper_noise,
    apply_goal,
    compute_histogram,
)

app = Flask(__name__)
MAX_REQUEST_BYTES = 16 * 1024 * 1024
app.config["MAX_CONTENT_LENGTH"] = MAX_REQUEST_BYTES
app.config["MAX_FORM_MEMORY_SIZE"] = MAX_REQUEST_BYTES

MAX_DIMENSION = 1024
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}


def _pil_to_numpy(pil_img: Image.Image) -> np.ndarray:
    pil_img = ImageOps.exif_transpose(pil_img)

    if max(pil_img.size) > MAX_DIMENSION:
        pil_img.thumbnail((MAX_DIMENSION, MAX_DIMENSION), Image.Resampling.LANCZOS)

    if pil_img.mode in ("L", "1"):
        return np.array(pil_img.convert("L"), dtype=np.uint8)
    return np.array(pil_img.convert("RGB"), dtype=np.uint8)


def _numpy_to_data_url(arr: np.ndarray) -> str:
    mode = "L" if arr.ndim == 2 else "RGB"
    pil_img = Image.fromarray(arr.astype(np.uint8), mode=mode)
    buf = io.BytesIO()
    pil_img.save(buf, format="PNG")
    encoded = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def _decode_request_image() -> tuple[np.ndarray, dict[str, Any]]:
    if "image" in request.files and request.files["image"].filename:
        file_obj = request.files["image"]
        filename = file_obj.filename
        ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
        if ext not in ALLOWED_EXTENSIONS:
            raise ValueError("Please upload a JPG or PNG image.")
        pil_img = Image.open(file_obj.stream)
        arr = _pil_to_numpy(pil_img)
    else:
        data_url = request.form.get("image_data", "")
        if not data_url:
            raise ValueError("No image provided. Please upload a JPG or PNG file.")
        if "," in data_url:
            data_url = data_url.split(",", 1)[1]
        raw_bytes = base64.b64decode(data_url)
        pil_img = Image.open(io.BytesIO(raw_bytes))
        arr = _pil_to_numpy(pil_img)

    info = {
        "width": int(arr.shape[1]),
        "height": int(arr.shape[0]),
        "mode": "Grayscale" if arr.ndim == 2 else "RGB",
    }
    return arr, info


def _build_sample_image() -> np.ndarray:
    w, h = 640, 420
    y_grad = np.linspace(22, 68, h, dtype=np.float32)[:, None]
    x_grad = np.linspace(28, 92, w, dtype=np.float32)[None, :]
    bg = np.zeros((h, w, 3), dtype=np.uint8)
    bg[:, :, 0] = np.clip(y_grad + 10, 0, 255).astype(np.uint8)
    bg[:, :, 1] = np.clip((x_grad + y_grad) * 0.55, 0, 255).astype(np.uint8)
    bg[:, :, 2] = np.clip(x_grad + 35, 0, 255).astype(np.uint8)

    pil_img = Image.fromarray(bg, mode="RGB")
    draw = ImageDraw.Draw(pil_img)

    draw.ellipse((55, 70, 225, 240), fill=(235, 45, 45), outline=(255, 245, 245), width=4)
    draw.ellipse((110, 125, 170, 185), fill=(40, 50, 75))

    draw.rounded_rectangle(
        (250, 90, 405, 245), radius=24, fill=(38, 210, 82), outline=(240, 255, 245), width=4
    )
    draw.polygon(
        [(515, 72), (600, 238), (430, 238)],
        fill=(48, 105, 245),
        outline=(240, 248, 255),
        width=4,
    )

    tile = 20
    start_x, start_y = 55, 285
    for row in range(4):
        for col in range(14):
            color = (245, 245, 245) if (row + col) % 2 == 0 else (30, 35, 45)
            x0 = start_x + col * tile
            y0 = start_y + row * tile
            draw.rectangle((x0, y0, x0 + tile, y0 + tile), fill=color)

    for i in range(240):
        val = int(i / 239 * 255)
        draw.line((360 + i, 285, 360 + i, 365), fill=(val, val, val))
    draw.rectangle((360, 285, 600, 365), outline=(220, 230, 245), width=2)

    return np.array(pil_img, dtype=np.uint8)


@app.errorhandler(RequestEntityTooLarge)
def handle_file_too_large(_exc):
    limit_mb = MAX_REQUEST_BYTES // (1024 * 1024)
    return (
        jsonify(
            {
                "error": (
                    f"Image is too large. Please keep uploads under {limit_mb} MB."
                )
            }
        ),
        413,
    )


@app.route("/")
def index():
    return render_template("index.html", goals=GOALS)


@app.route("/api/goals", methods=["GET"])
def list_goals():
    return jsonify({"goals": GOALS})


@app.route("/api/sample", methods=["GET"])
def sample_image():
    arr = _build_sample_image()
    return jsonify(
        {
            "image_data": _numpy_to_data_url(arr),
            "info": {
                "width": int(arr.shape[1]),
                "height": int(arr.shape[0]),
                "mode": "RGB",
                "name": "sample_scene.png",
            },
            "histogram": compute_histogram(arr),
        }
    )


@app.route("/api/inspect", methods=["POST"])
def inspect_image():
    try:
        arr, info = _decode_request_image()
        return jsonify(
            {
                "image_data": _numpy_to_data_url(arr),
                "info": info,
                "histogram": compute_histogram(arr),
            }
        )
    except RequestEntityTooLarge:
        raise
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception:
        return jsonify({"error": "Could not read this image file."}), 400


@app.route("/api/process", methods=["POST"])
def process_image():
    try:
        arr, input_info = _decode_request_image()
        goal_id = request.form.get("goal", "").strip()
        method_id = request.form.get("method", "").strip() or None
        raw_params = request.form.get("params", "{}")
        params = json.loads(raw_params) if raw_params else {}

        result, meta = apply_goal(arr, goal_id=goal_id, method_id=method_id, params=params)
        meta["input_mode"] = input_info["mode"]

        return jsonify(
            {
                "image_data": _numpy_to_data_url(result),
                "meta": meta,
                "input_histogram": compute_histogram(arr),
                "result_histogram": compute_histogram(result),
            }
        )
    except RequestEntityTooLarge:
        raise
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:
        app.logger.exception("Error processing image")
        return jsonify({"error": f"Processing failed: {exc}"}), 500


@app.route("/api/noise", methods=["POST"])
def add_noise():
    try:
        arr, input_info = _decode_request_image()
        noise_type = request.form.get("noise_type", "salt_pepper")
        amount = float(request.form.get("amount", 0.05))
        sigma = float(request.form.get("sigma", 22.0))

        start = time.perf_counter()
        if noise_type == "gaussian":
            result = add_gaussian_noise(arr, sigma=sigma)
            algorithm = f"Gaussian Noise (σ={sigma:g})"
            goal_label = "Add Gaussian Noise"
            params_used = {"sigma": sigma}
        else:
            result = add_salt_and_pepper_noise(arr, amount=amount)
            algorithm = f"Salt & Pepper Noise ({amount * 100:.0f}%)"
            goal_label = "Add Salt & Pepper Noise"
            params_used = {"amount": amount}

        elapsed_ms = round((time.perf_counter() - start) * 1000.0, 1)

        meta = {
            "goal": goal_label,
            "method": "Synthetic Noise",
            "algorithm": algorithm,
            "auto_grayscaled": False,
            "params": params_used,
            "elapsed_ms": elapsed_ms,
            "input_mode": input_info["mode"],
            "result_mode": "Grayscale" if result.ndim == 2 else "RGB",
            "width": int(result.shape[1]),
            "height": int(result.shape[0]),
        }

        return jsonify(
            {
                "image_data": _numpy_to_data_url(result),
                "meta": meta,
                "input_histogram": compute_histogram(arr),
                "result_histogram": compute_histogram(result),
            }
        )
    except RequestEntityTooLarge:
        raise
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:
        app.logger.exception("Error adding noise")
        return jsonify({"error": f"Failed to add noise: {exc}"}), 500


if __name__ == "__main__":
    debug_mode = os.environ.get("FLASK_DEBUG", "").lower() in ("1", "true", "yes")
    app.run(host="127.0.0.1", port=5000, debug=debug_mode)
