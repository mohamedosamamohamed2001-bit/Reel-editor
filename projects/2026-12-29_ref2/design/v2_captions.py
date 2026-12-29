"""Video 2 captions (Coach Osama 2026-12-29: 'make the text visible and not on my face'): the reference captions (design/P?.png,
exact text/fonts/sizes/line spacing/centring) moved below his chin (block top at y TOP; his chin is at most y 1233 in video 2,
YuNet on every 20th frame) and given a HARD dark outline (dilated glyph shape in Night #0A0F16, no blur, no glow)
so the off-white text reads on his light shirt and the bright windows.
    .venv/bin/python design/v2_captions.py [--style box|outline] [--keep]  -> design/v2/P?.png (or design/v1 with --keep)"""
import sys, pathlib, numpy as np, cv2
from PIL import Image
P = pathlib.Path(__file__).resolve().parents[1]
TOP = 1290; R = 4
KEEP_DY = {"P2": 48, "P3": 48}   # video 1: his chin reaches y ~890 while P2/P3 are on (frame 72): moved down just enough                                   # block top; outline radius px
style = sys.argv[sys.argv.index("--style") + 1] if "--style" in sys.argv else "box"
# --keep: video 1 (his face stays above the reference positions: YuNet chin <= 1029 while each caption is on) -> no shift
keep = "--keep" in sys.argv
out = P / ("design/v1" if keep else "design/v2"); out.mkdir(exist_ok=True)
for k in ["P1", "P2", "P3", "P4", "P5", "P6"]:
    a = np.asarray(Image.open(P / f"design/{k}.png")).copy()
    ys = np.where(a[..., 3].max(1) > 0)[0]; dy = KEEP_DY.get(k, 0) if keep else TOP - ys.min()
    a = np.roll(a, dy, axis=0)
    al = a[..., 3]
    if style == "outline":
        k_ = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * R + 1, 2 * R + 1))
        ol = cv2.dilate(al, k_)
        base = np.zeros_like(a); base[..., :3] = (10, 15, 22); base[..., 3] = ol
    else:  # solid Night box behind each line, 70 % opacity, hard edges
        base = np.zeros_like(a); rows = np.where(al.max(1) > 0)[0]
        groups = np.split(rows, np.where(np.diff(rows) > 12)[0] + 1)
        for g in groups:
            cols = np.where(al[g[0]:g[-1] + 1].max(0) > 0)[0]
            base[g[0] - 12:g[-1] + 13, cols[0] - 22:cols[-1] + 23] = (10, 15, 22, 178)
    img = Image.fromarray(base); img.alpha_composite(Image.fromarray(a)); img.save(out / f"{k}.png")
    print(k, "shift", dy)
