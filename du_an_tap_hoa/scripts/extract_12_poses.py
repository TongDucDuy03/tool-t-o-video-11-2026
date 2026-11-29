import os
from collections import deque
import numpy as np
from PIL import Image, ImageFilter

ASSETS_DIR = r"c:\Users\IEC\Documents\Video\du_an_tap_hoa\assets"
OUT_DIR = os.path.join(ASSETS_DIR, "poses")
os.makedirs(OUT_DIR, exist_ok=True)

SHEETS = [
    (
        os.path.join(ASSETS_DIR, "sheet1.jpg"),
        [
            "pose_01_explain.png",
            "pose_02_coffee.png",
            "pose_03_shock.png",
            "pose_04_laptop.png",
            "pose_05_mic.png",
            "pose_06_shrug.png",
        ],
    ),
    (
        os.path.join(ASSETS_DIR, "sheet2.jpg"),
        [
            "pose_07_thumbsup.png",
            "pose_08_magnifier.png",
            "pose_09_cash.png",
            "pose_10_think.png",
            "pose_11_stop.png",
            "pose_12_cry.png",
        ],
    ),
]


def remove_bg_clean(img_rgba: Image.Image) -> Image.Image:
    """Seal dark cartoon outlines by 1px before flood-filling exterior white background
    so white shirt & eye sclera are 100% preserved with zero holes."""
    arr = np.array(img_rgba, dtype=np.uint8)
    h, w, _ = arr.shape
    r, g, b = arr[:, :, 0].astype(np.int16), arr[:, :, 1].astype(np.int16), arr[:, :, 2].astype(np.int16)

    # Pure near-white background pixels (very bright and very low saturation)
    max_c = np.maximum(np.maximum(r, g), b)
    min_c = np.minimum(np.minimum(r, g), b)
    is_bg_candidate = (min_c >= 238) & ((max_c - min_c) <= 14)

    # Seal dark outlines (luma < 110) by dilating 1px to prevent leaks through tiny gaps
    luma = (0.299 * r + 0.587 * g + 0.114 * b)
    dark_mask = Image.fromarray((luma < 115).astype(np.uint8) * 255)
    sealed_outline = np.array(dark_mask.filter(ImageFilter.MaxFilter(3))) > 0

    passable = is_bg_candidate & (~sealed_outline)

    visited = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        if passable[0, x]:
            visited[0, x] = True
            q.append((0, x))
        if passable[h - 1, x]:
            visited[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if passable[y, 0] and not visited[y, 0]:
            visited[y, 0] = True
            q.append((y, 0))
        if passable[y, w - 1] and not visited[y, w - 1]:
            visited[y, w - 1] = True
            q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and passable[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    # Remove 1px fringe of white pixels directly adjacent to visited background
    vis_img = Image.fromarray(visited.astype(np.uint8) * 255)
    vis_dilated = np.array(vis_img.filter(ImageFilter.MaxFilter(3))) > 0
    fringe = vis_dilated & (~visited) & (min_c >= 210) & ((max_c - min_c) <= 25)
    final_bg = visited | fringe

    arr[final_bg, 3] = 0
    alpha = arr[:, :, 3]
    ys, xs = np.where(alpha > 0)
    if len(ys) == 0:
        return Image.fromarray(arr)
    pad = 6
    y0, y1 = max(0, ys.min() - pad), min(h, ys.max() + pad)
    x0, x1 = max(0, xs.min() - pad), min(w, xs.max() + pad)
    return Image.fromarray(arr[y0:y1, x0:x1])


def main():
    for sheet_path, names in SHEETS:
        img = Image.open(sheet_path).convert("RGBA")
        w, h = img.size
        cw, ch = w // 3, h // 2
        idx = 0
        for row in range(2):
            for col in range(3):
                crop = img.crop((col * cw, row * ch, (col + 1) * cw, (row + 1) * ch))
                cleaned = remove_bg_clean(crop)
                out_path = os.path.join(OUT_DIR, names[idx])
                cleaned.save(out_path)
                print(f"Saved {names[idx]} ({cleaned.size[0]}x{cleaned.size[1]})")
                idx += 1


if __name__ == "__main__":
    main()
