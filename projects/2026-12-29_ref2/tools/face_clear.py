"""Check: no caption pixel (text or its box) on/above his face. YuNet face box (widened 25 %, extended 40 px under the chin for
the beard) on every 2nd output frame of the render; overlap with the alpha of the caption shown on that frame.
    .venv/bin/python tools/face_clear.py v1|v2"""
import sys, subprocess, pathlib, numpy as np, cv2
from PIL import Image
P = pathlib.Path(__file__).resolve().parents[1]
sys.argv += []; key = sys.argv[1]
CAPS = [("P1", 0, 39), ("P2", 50, 74), ("P3", 74, 113), ("P4", 150, 239), ("P5", 244, 321), ("P6", 321, 451)]
cd = P / ("design/v1" if key == "v1" else "design/v2")
A = {k: np.asarray(Image.open(cd / f"{k}.png"))[..., 3] > 0 for k, _, _ in CAPS}
src = P / ("work/video1_clean.mov" if key == "v1" else "source/video2.mov")
vf = "setpts=N/30/TB" if key == "v1" else "select='not(mod(n\\,4))',setpts=N/30/TB,zscale=t=linear:npl=325,tonemap=mobius,zscale=t=bt709:p=bt709:m=bt709"
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(src), "-vf", vf + ",format=bgr24,scale=540:960", "-frames:v", "451",
                      "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
det = cv2.FaceDetectorYN.create(str(pathlib.Path.home() / ".cache/osm-models/yunet.onnx"), "", (540, 960), 0.6, 0.3, 50)
n = 0; bad = []; minGap = 1e9
while True:
    b = p.stdout.read(540 * 960 * 3)
    if len(b) < 540 * 960 * 3: break
    if n % 2 == 0:
        _, fc = det.detect(np.frombuffer(b, np.uint8).reshape(960, 540, 3).copy())
        cap = next((k for k, a, e in CAPS if a <= n < e), None)
        if fc is not None and cap:
            for f in fc:
                x, y, w, h = f[:4] * 2
                if w < 60: continue            # people far in the background
                x0, x1 = int(max(0, x - .25 * w)), int(min(1080, x + 1.25 * w)); y1 = int(min(1920, y + h + 40))
                zone = A[cap][:y1, x0:x1]
                if zone.any(): bad.append((n, cap))
                ys = np.where(A[cap][:, x0:x1].any(1))[0]
                if len(ys): minGap = min(minGap, ys.min() - (y + h))
    n += 1
print(key, "frames", n, "overlaps", bad[:10], "count", len(bad), "| min gap caption top - chin (px):", round(float(minGap), 1))
