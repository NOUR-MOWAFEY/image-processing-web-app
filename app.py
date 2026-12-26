import json
from flask import Flask, jsonify, render_template, request

from dip import FILTER_CATALOG, apply_goal, apply_noise
from dip.utils import (
    array_to_data_url,
    compute_histogram,
    decode_data_url,
    generate_sample_image,
    load_image_from_bytes,
)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024


def _read_request_image():
    if "image" in request.files and request.files["image"].filename:
        file_bytes = request.files["image"].read()
        return load_image_from_bytes(file_bytes)

    image_data = request.form.get("image_data")
    if image_data:
        return load_image_from_bytes(decode_data_url(image_data))

    if request.is_json:
        payload = request.get_json(silent=True) or {}
        if payload.get("image_data"):
            return load_image_from_bytes(decode_data_url(payload["image_data"]))

    raise ValueError("Please upload a JPG or PNG image first.")


def _parse_params() -> dict:
    if request.is_json:
        payload = request.get_json(silent=True) or {}
        return payload.get("params") or {}

    raw_params = request.form.get("params")
    if raw_params:
        try:
            return json.loads(raw_params)
        except json.JSONDecodeError as exc:
            raise ValueError("Invalid parameter JSON.") from exc
    return {}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/filters", methods=["GET"])
def get_filters():
    return jsonify({"filters": FILTER_CATALOG})


@app.route("/api/sample", methods=["GET"])
def get_sample():
    sample = generate_sample_image()
    height, width = sample.shape[:2]
    return jsonify(
        {
            "image": array_to_data_url(sample),
            "width": width,
            "height": height,
            "mode": "RGB",
            "histogram": compute_histogram(sample),
        }
    )


@app.route("/api/process", methods=["POST"])
def process_image():
    try:
        img, is_gray = _read_request_image()
        if request.is_json:
            payload = request.get_json(silent=True) or {}
            goal_id = payload.get("goal", "")
            mode_id = payload.get("mode") or None
        else:
            goal_id = request.form.get("goal", "")
            mode_id = request.form.get("mode") or None

        params = _parse_params()
        result, meta = apply_goal(img, goal_id=goal_id, mode_id=mode_id, params=params)

        h_in, w_in = img.shape[:2]
        h_out, w_out = result.shape[:2]

        return jsonify(
            {
                "result": array_to_data_url(result),
                "meta": meta,
                "input_info": {
                    "width": w_in,
                    "height": h_in,
                    "mode": "Grayscale" if is_gray else "RGB",
                },
                "output_info": {
                    "width": w_out,
                    "height": h_out,
                    "mode": meta["output_mode"],
                },
                "input_histogram": compute_histogram(img),
                "output_histogram": compute_histogram(result),
            }
        )
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:
        return jsonify({"error": f"Processing failed: {exc}"}), 500


@app.route("/api/noise", methods=["POST"])
def add_noise():
    try:
        img, is_gray = _read_request_image()
        if request.is_json:
            payload = request.get_json(silent=True) or {}
            noise_type = payload.get("noise_type", "salt_pepper")
            strength = float(payload.get("strength", 0.05))
        else:
            noise_type = request.form.get("noise_type", "salt_pepper")
            strength = float(request.form.get("strength", 0.05))

        result, meta = apply_noise(img, noise_type=noise_type, strength=strength)
        h_out, w_out = result.shape[:2]

        return jsonify(
            {
                "result": array_to_data_url(result),
                "meta": meta,
                "output_info": {
                    "width": w_out,
                    "height": h_out,
                    "mode": "Grayscale" if is_gray else meta["output_mode"],
                },
                "input_histogram": compute_histogram(img),
                "output_histogram": compute_histogram(result),
            }
        )
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:
        return jsonify({"error": f"Could not add noise: {exc}"}), 500


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
