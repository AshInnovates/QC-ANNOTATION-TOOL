"""
validator.py
Validates individual images: checks they open correctly, meet minimum
dimensions, and are in an accepted format. Mirrors the kind of per-image
QC checks used before images enter an annotation/training pipeline.
"""

from pathlib import Path
from PIL import Image

ACCEPTED_FORMATS = {"JPEG", "PNG", "WEBP"}
MIN_WIDTH = 128
MIN_HEIGHT = 128


def validate_image(path: Path) -> dict:
    """
    Attempts to open and inspect a single image.
    Returns a dict describing whether it passed QC and why, if not.
    """
    result = {
        "file": str(path),
        "valid": False,
        "reason": None,
        "width": None,
        "height": None,
        "format": None,
    }

    if not path.exists():
        result["reason"] = "file_not_found"
        return result

    try:
        with Image.open(path) as img:
            img.verify()  # checks for truncated/corrupt data

        # re-open after verify() (verify() invalidates the file handle)
        with Image.open(path) as img:
            width, height = img.size
            fmt = img.format

        result["width"] = width
        result["height"] = height
        result["format"] = fmt

        if fmt not in ACCEPTED_FORMATS:
            result["reason"] = f"unsupported_format_{fmt}"
            return result

        if width < MIN_WIDTH or height < MIN_HEIGHT:
            result["reason"] = "below_minimum_dimensions"
            return result

        result["valid"] = True
        return result

    except Exception as e:
        result["reason"] = f"corrupt_or_unreadable: {e}"
        return result


def validate_folder(folder: Path) -> list[dict]:
    """
    Validates every image file in a folder (non-recursive by default).
    Returns a list of per-image validation results.
    """
    exts = {".jpg", ".jpeg", ".png", ".webp"}
    files = [p for p in folder.iterdir() if p.suffix.lower() in exts]
    return [validate_image(p) for p in files]
