"""Compatibility shim for older imports.

This module previously contained scanning and EXIF parsing logic. That
functionality has been moved to :mod:`photo_frame.media_utils` to keep the
responsibilities separated. The names below are re-exported for backwards
compatibility so other parts of the package (or external callers) do not
need to change.
"""

from photo_frame.media_utils import (
    IMAGE_EXTS,
    VIDEO_EXTS,
    MEDIA_EXTS,
    list_media,
    get_image_date,
    get_all_images_with_dates,
    find_closest_index,
)

__all__ = [
    "IMAGE_EXTS",
    "VIDEO_EXTS",
    "MEDIA_EXTS",
    "list_media",
    "get_image_date",
    "get_all_images_with_dates",
    "find_closest_index",
]

