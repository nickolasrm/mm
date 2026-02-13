# Photo Frame (Python)

Minimal fullscreen Python app that displays images from a folder. Enter a date in `MM/YYYY` and the app picks the image whose embedded date (EXIF DateTimeOriginal) or file modification time is closest to the supplied month.

Setup

1. Create and activate a virtualenv (recommended):

```bash
python -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

Run

```bash
python app.py --folder /path/to/your/photos
```

If `--folder` is omitted the app will prompt you to choose a folder.

Usage

- Type a date like `06/2020` into the entry box and press `Show`.
- The app chooses the image whose EXIF `DateTimeOriginal` (preferred) or filesystem mtime (fallback) is closest to the middle of the month supplied.
- Use left/right arrow keys to navigate nearby images. Press `Esc` to exit.

Notes & Implementation details

- Image date extraction: `image_finder.get_image_date()` tries EXIF tags `DateTimeOriginal`, `DateTime`, then falls back to file modification time.
- Only top-level images in the provided folder are considered (extensions: `.jpg`, `.jpeg`, `.png`, `.tiff`, `.bmp`, `.gif`).
- Images are resized with `thumbnail()` to fit the screen while preserving aspect ratio and centered on a black background.

Files

- `app.py` — main tkinter fullscreen app
- `image_finder.py` — helpers to extract dates and find the closest image
- `requirements.txt` — runtime dependency list
