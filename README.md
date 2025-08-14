# Image to Pencil Sketch App

A minimal full-stack web app that converts uploaded images into pencil sketches using OpenCV.
Built with Flask (Python) for the backend and HTML/CSS/JavaScript on the frontend.

## Features
- Drag & drop or file-picker upload
- Adjustable sketch parameters (blur strength, detail level)
- Instant preview of the processed image
- Download the sketch as a PNG
- Simple scraper scaffold to build a dataset

## Tech
- Python, Flask
- OpenCV (opencv-python-headless), NumPy, Pillow
- HTML, CSS, Vanilla JS

## Quickstart

```
# 1) Create & activate a virtual environment (optional but recommended)
python -m venv .venv && source .venv/bin/activate  # on Windows: .venv\Scripts\activate

# 2) Install dependencies
pip install -r requirements.txt

# 3) Run the app
python app.py
# Open http://127.0.0.1:5000 in your browser
```

## How it works
We convert the image to grayscale, invert it, apply Gaussian blur, and then "dodge blend"
(gray / (255 - blurred)) to produce a pencil sketch effect. Two sliders let you tune the blur
kernel size and blend strength.

## Dataset (optional)
Use `scraper.py` with a list of image URLs in `image_urls.txt` to build a simple dataset:

```
python scraper.py --urls image_urls.txt --out dataset/raw --max 200
```

Please only download images you are allowed to, and respect each site's robots.txt and terms.

## Project Structure
```
pencil-sketch-app/
├─ app.py
├─ requirements.txt
├─ templates/
│  └─ index.html
├─ static/
│  ├─ css/
│  │  └─ styles.css
│  └─ js/
│     └─ main.js
├─ scraper.py
├─ image_urls.txt
└─ dataset/
   ├─ raw/
   └─ processed/
```
