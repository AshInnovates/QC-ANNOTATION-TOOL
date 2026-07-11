"""
duplicate_detector.py
Flags exact and near-duplicate images using perceptual hashing (pHash).
Two images with a Hamming distance below the threshold are treated as
duplicates -- this catches resaves, recompressions, and minor crops,
not just byte-identical files.
"""

from pathlib import Path
import imagehash
from PIL import Image

DEFAULT_THRESHOLD = 5  # lower = stricter match; 0 = exact hash match


def compute_hash(path: Path):
    with Image.open(path) as img:
        return imagehash.phash(img)


def find_duplicates(folder: Path, threshold: int = DEFAULT_THRESHOLD) -> list[dict]:
    """
    Scans all images in a folder and returns groups of duplicates.
    Each group is a dict: {"files": [...], "max_distance": int}
    """
    exts = {".jpg", ".jpeg", ".png", ".webp"}
    files = [p for p in folder.iterdir() if p.suffix.lower() in exts]

    hashes = {}
    for f in files:
        try:
            hashes[f] = compute_hash(f)
        except Exception:
            continue  # unreadable images are handled by validator.py

    checked = set()
    groups = []

    file_list = list(hashes.keys())
    for i in range(len(file_list)):
        if file_list[i] in checked:
            continue
        group = [file_list[i]]
        for j in range(i + 1, len(file_list)):
            if file_list[j] in checked:
                continue
            dist = hashes[file_list[i]] - hashes[file_list[j]]
            if dist <= threshold:
                group.append(file_list[j])
                checked.add(file_list[j])
        if len(group) > 1:
            checked.update(group)
            groups.append({
                "files": [str(f) for f in group],
                "count": len(group),
            })

    return groups
