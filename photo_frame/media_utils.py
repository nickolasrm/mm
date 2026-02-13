"""Media utilities: scanning, metadata extraction, and date helpers.

This module centralizes single-responsibility functions for discovering
media files in a folder and extracting their representative datetimes.

Functions here are written to be small and testable so the UI code can
import them without carrying parsing logic.
"""
from __future__ import annotations

import os
from datetime import datetime
from typing import List, Optional, Tuple

from PIL import Image, ExifTags


IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".tiff", ".bmp", ".gif"}
VIDEO_EXTS = {".mp4", ".mov", ".avi", ".mkv", ".webm"}
MEDIA_EXTS = IMAGE_EXTS.union(VIDEO_EXTS)


def list_media(folder: str) -> List[str]:
    """Return sorted list of media file paths in a folder.

    Only files whose extensions appear in :data:`MEDIA_EXTS` are returned.
    The list is sorted alphabetically to provide deterministic ordering.
    """
    files: List[str] = []
    for entry in os.listdir(folder):
        path = os.path.join(folder, entry)
        if os.path.isfile(path) and os.path.splitext(entry.lower())[1] in MEDIA_EXTS:
            files.append(path)
    return sorted(files)


def _exif_date_from_image(path: str) -> Optional[datetime]:
    """Try to read a datetime from an image's EXIF tags.

    Returns a :class:`datetime` when an EXIF date is available and parseable,
    otherwise returns ``None``.
    """
    try:
        img = Image.open(path)
        exif = img._getexif()
        if not exif:
            return None
        tag_map = {ExifTags.TAGS.get(k, k): v for k, v in exif.items()}
        for tag in ("DateTimeOriginal", "DateTime", "DateTimeDigitized"):
            if tag in tag_map and tag_map[tag]:
                s = tag_map[tag]
                try:
                    return datetime.strptime(s, "%Y:%m:%d %H:%M:%S")
                except Exception:
                    continue
    except Exception:
        return None
    return None


def _file_mtime(path: str) -> datetime:
    """Return the file modification time as a :class:`datetime`.

    This is used as a fallback when EXIF metadata isn't present.
    """
    return datetime.fromtimestamp(os.path.getmtime(path))


def get_image_date(path: str) -> datetime:
    """Return the best-available datetime for a media file.

    Prefers EXIF-derived datetimes for images and falls back to file
    modification time otherwise.
    """
    d = _exif_date_from_image(path)
    if d:
        return d
    return _file_mtime(path)


def get_all_images_with_dates(folder: str) -> List[Tuple[str, datetime]]:
    """Return list of tuples ``(path, datetime)`` for media in ``folder``.

    Files that raise while being read are skipped so callers (UI) can show
    robust behaviour when encountering unreadable files.
    """
    imgs: List[Tuple[str, datetime]] = []
    for p in list_media(folder):
        try:
            d = get_image_date(p)
            imgs.append((p, d))
        except Exception:
            # skip unreadable images
            continue
    imgs.sort(key=lambda x: x[1])
    return imgs


def find_closest_index(images: List[Tuple[str, datetime]], target: datetime) -> Optional[int]:
    """Find index of media item whose datetime is closest to ``target``.

    Returns ``None`` when the ``images`` list is empty.
    """
    if not images:
        return None
    best_i: Optional[int] = None
    best_diff: Optional[float] = None
    for i, (_, d) in enumerate(images):
        diff = abs((d - target).total_seconds())
        if best_diff is None or diff < best_diff:
            best_diff = diff
            best_i = i
    return best_i


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        folder = sys.argv[1]
    else:
        folder = "."
    for p, d in get_all_images_with_dates(folder):
        print(d.isoformat(), p)
