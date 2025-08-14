import io
import os
from typing import Tuple
from flask import Flask, request, send_file, render_template, jsonify
import numpy as np
import cv2

app = Flask(__name__)

# --- Config ---
MAX_DIM = int(os.environ.get("MAX_DIM", 1600))  # max width/height to avoid memory spikes

def read_image_from_bytes(file_storage) -> np.ndarray:
    """Read uploaded image into a BGR numpy array with OpenCV."""
    file_bytes = np.frombuffer(file_storage.read(), np.uint8)
    img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Invalid image")
    return img

def resize_to_safe_dim(img: np.ndarray, max_dim: int = MAX_DIM) -> np.ndarray:
    h, w = img.shape[:2]
    scale = min(max_dim / max(h, w), 1.0)
    if scale < 1.0:
        img = cv2.resize(img, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)
    return img

def pencil_sketch(
    img_bgr: np.ndarray,
    blur_ksize: int = 21,
    blend_strength: float = 1.0
) -> np.ndarray:
    """
    Convert BGR image to a pencil sketch.
    - blur_ksize: odd integer [3..101]
    - blend_strength: [0.1 .. 2.0], higher -> stronger lines
    """
    # Ensure odd kernel size
    if blur_ksize % 2 == 0:
        blur_ksize += 1
    blur_ksize = max(3, min(101, blur_ksize))

    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    inv = 255 - gray
    blur = cv2.GaussianBlur(inv, (blur_ksize, blur_ksize), 0)

    # dodge blend
    dodge = cv2.divide(gray, 255 - blur, scale=256.0)

    # Adjust blend strength
    blend_strength = float(max(0.1, min(2.0, blend_strength)))
    sketch = cv2.convertScaleAbs(dodge, alpha=blend_strength, beta=0)

    return sketch

def encode_png(img: np.ndarray) -> bytes:
    ok, buf = cv2.imencode(".png", img)
    if not ok:
        raise RuntimeError("Encoding failed")
    return buf.tobytes()

@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")

@app.route("/healthz", methods=["GET"])
def healthz():
    return jsonify({"status": "ok"})

@app.route("/api/sketch", methods=["POST"])
def api_sketch():
    if "image" not in request.files:
        return jsonify({"error": "No file uploaded with key 'image'"}), 400

    file = request.files["image"]
    try:
        img = read_image_from_bytes(file)
        img = resize_to_safe_dim(img, MAX_DIM)

        # Read optional params
        blur_ksize = int(request.form.get("blur", 21))
        blend_strength = float(request.form.get("strength", 1.0))

        sketch = pencil_sketch(img, blur_ksize=blur_ksize, blend_strength=blend_strength)

        # Convert single channel sketch back to 3 channel for browser display if needed
        sketch_bgr = cv2.cvtColor(sketch, cv2.COLOR_GRAY2BGR)
        png_bytes = encode_png(sketch_bgr)

        return send_file(
            io.BytesIO(png_bytes),
            mimetype="image/png",
            as_attachment=False,
            download_name="sketch.png",
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 400

if __name__ == "__main__":
    app.run(debug=True)
