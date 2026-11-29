import os
from collections import deque
import numpy as np
from PIL import Image

SHEET_PATH = r"c:\Users\IEC\Documents\Video\du_an_thu_nghiem\assets\mascot_cao_kinh_te_sheet.png"
OUT_DIR = r"c:\Users\IEC\Documents\Video\du_an_thu_nghiem\assets\poses"
os.makedirs(OUT_DIR, exist_ok=True)

NAMES = [
    "pose_1_explain.png",
    "pose_2_coffee.png",
    "pose_3_shock.png",
    "pose_4_laptop.png",
    "pose_5_mic.png",
    "pose_6_shrug.png",
]


def remove_outer_white_bg(img_rgba: Image.Image, thresh: int = 235) -> Image.Image:
    """Flood-fill from outer border to remove only exterior white background,
    preserving white dress shirt & eyes enclosed inside thick black outlines."""
    arr = np.array(img_rgba, dtype=np.uint8)
    h, w, _ = arr.shape
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    is_white = (r >= thresh) & (g >= thresh) & (b >= thresh)

    visited = np.zeros((h, w), dtype=bool)
    q = deque()

    # Seed from all 4 borders
    for x in range(w):
        if is_white[0, x]:
            visited[0, x] = True
            q.append((0, x))
        if is_white[h - 1, x]:
            visited[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if is_white[y, 0] and not visited[y, 0]:
            visited[y, 0] = True
            q.append((y, 0))
        if is_white[y, w - 1] and not visited[y, w - 1]:
            visited[y, w - 1] = True
            q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_white[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    # Slightly feather 1px edge touching background to avoid white halo
    arr[visited, 3] = 0
    # Crop tight bounding box
    alpha = arr[:, :, 3]
    ys, xs = np.where(alpha > 0)
    if len(ys) == 0:
        return Image.fromarray(arr)
    pad = 8
    y0, y1 = max(0, ys.min() - pad), min(h, ys.max() + pad)
    x0, x1 = max(0, xs.min() - pad), min(w, xs.max() + pad)
    return Image.fromarray(arr[y0:y1, x0:x1])


def main():
    img = Image.open(SHEET_PATH).convert("RGBA")
    w, h = img.size
    cell_w, cell_h = w // 3, h // 2
    idx = 0
    for row in range(2):
        for col in range(3):
            crop = img.crop((col * cell_w, row * cell_h, (col + 1) * cell_w, (row + 1) * cell_h))
            cleaned = remove_outer_white_bg(crop, thresh=232)
            out_path = os.path.join(OUT_DIR, NAMES[idx])
            cleaned.save(out_path)
            print(f"Saved {out_path} ({cleaned.size[0]}x{cleaned.size[1]})")
            idx += 1


if __name__ == "__main__":
    main()
