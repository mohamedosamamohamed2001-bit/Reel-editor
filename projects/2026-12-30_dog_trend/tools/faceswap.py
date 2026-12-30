"""OSM face swap (Coach Osama approved 2026-12-30, trend videos only: "موافق، جرب تبديل الوش").
Pipeline (onnxruntime only, CPU): YuNet face + 5 landmarks -> ArcFace (w600k_r50) identity -> inswapper_128 -> paste back with a
feathered mask. Models in ~/.cache/osm-models (InsightFace buffalo_l v0.7 + inswapper_128.onnx, NON-COMMERCIAL licence).
    identity: .venv/bin/python tools/faceswap.py identity OUT.npy IMG [IMG ...]   (mean of normalised embeddings = "his face")
    swap:     .venv/bin/python tools/faceswap.py swap ID.npy IN.mp4 OUT.mp4 [--ss S --t T] [--pick right|largest]"""
import sys, subprocess, json, pathlib, numpy as np, cv2, onnx, onnxruntime as ort
from onnx import numpy_helper
M = pathlib.Path.home() / ".cache/osm-models"
ARC = np.array([[38.2946, 51.6963], [73.5318, 51.5014], [56.0252, 71.7366], [41.5493, 92.3655], [70.7299, 92.2041]], np.float32)
_det = {}
def detect(bgr, score=0.6):
    h, w = bgr.shape[:2]
    if (w, h) not in _det: _det[(w, h)] = cv2.FaceDetectorYN.create(str(M / "yunet.onnx"), "", (w, h), score, 0.3, 50)
    _, f = _det[(w, h)].detect(bgr)
    return [] if f is None else [dict(box=r[:4], kps=r[4:14].reshape(5, 2), score=r[14]) for r in f]
def norm_M(kps, size):
    dst = ARC * (size / 112.0) if size % 112 == 0 else ARC + np.array([8.0, 0])
    m, _ = cv2.estimateAffinePartial2D(kps.astype(np.float32), dst.astype(np.float32), method=cv2.LMEDS)
    return m
opts = ort.SessionOptions(); opts.intra_op_num_threads = 4
_arc = ort.InferenceSession(str(M / "insightface/buffalo_l/w600k_r50.onnx"), opts, providers=["CPUExecutionProvider"])
def embed(bgr, kps):
    a = cv2.warpAffine(bgr, norm_M(kps, 112), (112, 112), borderValue=0)
    blob = cv2.dnn.blobFromImage(a, 1 / 127.5, (112, 112), (127.5, 127.5, 127.5), swapRB=True)
    e = _arc.run(None, {_arc.get_inputs()[0].name: blob})[0][0]; return e / np.linalg.norm(e)
_sw = None
def swapper():
    global _sw
    if _sw is None:
        p = M / "insightface/inswapper_128.onnx"; emap = numpy_helper.to_array(onnx.load(str(p)).graph.initializer[-1])
        _sw = (ort.InferenceSession(str(p), opts, providers=["CPUExecutionProvider"]), emap)
    return _sw
def swap_face(bgr, face, ident):
    s, emap = swapper(); m = norm_M(face["kps"], 128)
    a = cv2.warpAffine(bgr, m, (128, 128), borderValue=0)
    blob = cv2.dnn.blobFromImage(a, 1 / 255.0, (128, 128), (0, 0, 0), swapRB=True)
    lat = (ident.reshape(1, -1) @ emap); lat /= np.linalg.norm(lat)
    names = [i.name for i in s.get_inputs()]
    out = s.run(None, {names[0]: blob, names[1]: lat.astype(np.float32)})[0][0]
    fake = np.clip(out.transpose(1, 2, 0)[:, :, ::-1] * 255, 0, 255).astype(np.uint8)
    im = cv2.invertAffineTransform(m); h, w = bgr.shape[:2]
    back = cv2.warpAffine(fake, im, (w, h), borderValue=0)
    mask = np.zeros((128, 128), np.float32); cv2.rectangle(mask, (6, 6), (121, 121), 1, -1)
    mk = cv2.warpAffine(mask, im, (w, h), borderValue=0)
    ys, xs = np.where(mk > 0.5)
    if len(ys) == 0: return bgr
    size = int(np.sqrt((ys.max() - ys.min()) * (xs.max() - xs.min())))
    k = max(size // 10, 3); mk = cv2.erode(mk, np.ones((k, k), np.uint8))
    b = max(size // 20, 3) * 2 + 1; mk = cv2.GaussianBlur(mk, (b, b), 0)[..., None]   # feather of the face patch edge (inside the video, not a text effect)
    return (back * mk + bgr * (1 - mk)).astype(np.uint8)
# ---------- v2: landmark-shaped mask, GFPGAN 1.4 restore, colour match, temporal smoothing, 2x working size ----------
_lm = ort.InferenceSession(str(M / "insightface/buffalo_l/2d106det.onnx"), opts, providers=["CPUExecutionProvider"])
_gf = None
FFHQ = np.array([[192.98138, 239.94708], [318.90277, 240.1936], [256.63416, 314.01935], [201.26117, 371.41043], [313.08905, 371.15118]], np.float32)
def lm106(bgr, box):
    x, y, w, h = box; c = (x + w / 2, y + h / 2); sc = 192 / (max(w, h) * 1.5)
    m = np.array([[sc, 0, 96 - sc * c[0]], [0, sc, 96 - sc * c[1]]], np.float32)
    a = cv2.warpAffine(bgr, m, (192, 192), borderValue=0)
    p = _lm.run(None, {"data": cv2.dnn.blobFromImage(a, 1.0, (192, 192), (0, 0, 0), swapRB=True)})[0].reshape(-1, 2)
    p = (p + 1) * 96; return cv2.transform(p[None], cv2.invertAffineTransform(m))[0]
def hull_mask(shape, pts, face_h):
    """face hull from 106 landmarks; brows raised 12 % (forehead start), jaw kept so the beard follows his jawline; soft edge."""
    h, w = shape[:2]; pts = pts.copy(); top = pts[:, 1].min()
    pts[pts[:, 1] < top + 0.25 * face_h, 1] -= 0.12 * face_h
    m = np.zeros((h, w), np.float32); cv2.fillConvexPoly(m, cv2.convexHull(pts.astype(np.int32)), 1.0)
    k = max(int(face_h * 0.06), 2); m = cv2.erode(m, np.ones((k, k), np.uint8))
    b = int(face_h * 0.10) * 2 + 1; return cv2.GaussianBlur(m, (b, b), 0)
def color_match(src, ref, m):
    """match LAB mean/std of the swapped face to the original face under the mask (his skin tone in the scene's light)."""
    sel = m > 0.5
    if sel.sum() < 50: return src
    a = cv2.cvtColor(src, cv2.COLOR_BGR2LAB).astype(np.float32); b = cv2.cvtColor(ref, cv2.COLOR_BGR2LAB).astype(np.float32)
    for c in range(3):
        ms, ss = a[..., c][sel].mean(), a[..., c][sel].std() + 1e-3; mr, sr = b[..., c][sel].mean(), b[..., c][sel].std() + 1e-3
        k = 0.5 if c == 0 else 1.0   # lightness: half way (keep his features' contrast), colour: full match
        a[..., c] = (a[..., c] - ms) * (1 + k * (sr / ss - 1)) + ms + k * (mr - ms)
    return cv2.cvtColor(np.clip(a, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
def restore(bgr, kps, mask, amount=0.8):
    global _gf
    if _gf is None: _gf = ort.InferenceSession(str(M / "insightface/gfpgan_1.4.onnx"), opts, providers=["CPUExecutionProvider"])
    m, _ = cv2.estimateAffinePartial2D(kps.astype(np.float32), FFHQ, method=cv2.LMEDS)
    a = cv2.warpAffine(bgr, m, (512, 512), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    blob = cv2.dnn.blobFromImage(a, 1 / 127.5, (512, 512), (127.5, 127.5, 127.5), swapRB=True)
    o = _gf.run(None, {"input": blob})[0][0].transpose(1, 2, 0)
    o = np.clip((o + 1) * 127.5, 0, 255).astype(np.uint8)[:, :, ::-1]
    h, w = bgr.shape[:2]; back = cv2.warpAffine(o, cv2.invertAffineTransform(m), (w, h), flags=cv2.INTER_CUBIC)
    mm = (mask * amount)[..., None]; return (back * mm + bgr * (1 - mm)).astype(np.uint8)
def swap_face_v2(bgr, face, ident, enhance=True):
    s, emap = swapper(); m = norm_M(face["kps"], 128)
    a = cv2.warpAffine(bgr, m, (128, 128), borderValue=0)
    lat = ident.reshape(1, -1) @ emap; lat /= np.linalg.norm(lat); names = [i.name for i in s.get_inputs()]
    out = s.run(None, {names[0]: cv2.dnn.blobFromImage(a, 1 / 255.0, (128, 128), (0, 0, 0), swapRB=True), names[1]: lat.astype(np.float32)})[0][0]
    fake = np.clip(out.transpose(1, 2, 0)[:, :, ::-1] * 255, 0, 255).astype(np.uint8)
    h, w = bgr.shape[:2]; back = cv2.warpAffine(fake, cv2.invertAffineTransform(m), (w, h), flags=cv2.INTER_CUBIC)
    fh = face["box"][3]; mask = hull_mask(bgr.shape, lm106(bgr, face["box"]), fh)
    back = color_match(back, bgr, mask)
    res = (back * mask[..., None] + bgr * (1 - mask[..., None])).astype(np.uint8)
    return restore(res, face["kps"], mask) if enhance else res

def main():
    cmd = sys.argv[1]
    if cmd == "identity":
        out, imgs = sys.argv[2], sys.argv[3:]; es = []
        for p in imgs:
            im = cv2.imread(p); fs = detect(im, 0.8)
            if not fs: print("no face", p); continue
            f = max(fs, key=lambda f: f["box"][2] * f["box"][3]); es.append(embed(im, f["kps"]))
        E = np.mean(es, 0); E /= np.linalg.norm(E)
        es = [e for e in es if e @ E >= 0.6]   # drop other people / bad angles (similarity to the mean < 0.6), then re-average
        E = np.mean(es, 0); E /= np.linalg.norm(E); np.save(out, E)
        print("faces used", len(es), "similarity of each to the mean", [round(float(e @ E), 3) for e in es])
    elif cmd == "swap2":
        # v2: upscale to OUT_W wide (Lanczos), smooth landmarks over time, landmark mask + colour match + GFPGAN restore
        ident = np.load(sys.argv[2]); src, dst = sys.argv[3], sys.argv[4]; a = sys.argv
        ss = a[a.index("--ss") + 1] if "--ss" in a else "0"; t = a[a.index("--t") + 1] if "--t" in a else None
        W = int(a[a.index("--width") + 1]) if "--width" in a else 1080
        pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height,r_frame_rate",
                                        "-of", "json", src], capture_output=True, text=True).stdout)["streams"][0]
        sw0, sh0 = pr["width"], pr["height"]
        if "--crop" in a:                                   # crop=w:h:x:y -> scale from the CROPPED size
            sw0, sh0 = [int(v) for v in a[a.index("--crop") + 1].split("=")[1].split(":")[:2]]
        H = int(round(sh0 * W / sw0 / 2) * 2); fps = pr["r_frame_rate"]
        vf = f"scale={W}:{H}:flags=lanczos"
        if "--crop" in a: vf = a[a.index("--crop") + 1] + "," + vf
        dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", ss, *(["-t", t] if t else []), "-i", src, "-vf", vf, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", fps, "-i", "-",
                                "-ss", ss, *(["-t", t] if t else []), "-i", src, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "14",
                                "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest", dst], stdin=subprocess.PIPE)
        prev = None; n = sw = 0
        while True:
            b = dec.stdout.read(W * H * 3)
            if len(b) < W * H * 3: break
            fr = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
            fs = [f for f in detect(fr, 0.5) if f["box"][0] + f["box"][2] / 2 > W * 0.4]   # the driver (right side), never the dog
            fs = [f for f in fs if f["score"] >= 0.75]                                      # weak hits = jacket folds, hands
            if fs and prev is not None:                                                    # follow the same face as the last frame
                pc = prev.mean(0); f = min(fs, key=lambda f: np.linalg.norm(f["kps"].mean(0) - pc))
                if np.linalg.norm(f["kps"].mean(0) - pc) > 0.6 * f["box"][3]: fs = [max(fs, key=lambda f: f["score"])]
            if fs:
                f = min(fs, key=lambda f: np.linalg.norm(f["kps"].mean(0) - prev.mean(0))) if prev is not None else max(fs, key=lambda f: f["score"])
                if prev is not None and np.abs(f["kps"] - prev).mean() < 0.08 * f["box"][3]:
                    f["kps"] = 0.55 * f["kps"] + 0.45 * prev          # temporal smoothing (less jitter), off on fast moves
                prev = f["kps"]; fr = swap_face_v2(fr, f, ident, "--no-enhance" not in a); sw += 1
            else: prev = None
            enc.stdin.write(fr.tobytes()); n += 1
        enc.stdin.close(); enc.wait(); print(f"frames {n}, swapped {sw}, size {W}x{H}")
    elif cmd == "swap":
        ident = np.load(sys.argv[2]); src, dst = sys.argv[3], sys.argv[4]
        a = sys.argv; ss = a[a.index("--ss") + 1] if "--ss" in a else "0"; t = a[a.index("--t") + 1] if "--t" in a else None
        pick = a[a.index("--pick") + 1] if "--pick" in a else "largest"
        pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height,r_frame_rate",
                                        "-of", "json", src], capture_output=True, text=True).stdout)["streams"][0]
        w, h = pr["width"], pr["height"]; fps = pr["r_frame_rate"]
        dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", ss, *(["-t", t] if t else []), "-i", src, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", fps, "-i", "-",
                                "-ss", ss, *(["-t", t] if t else []), "-i", src, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "14",
                                "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest", dst], stdin=subprocess.PIPE)
        n = swapped = 0; sims = []
        while True:
            b = dec.stdout.read(w * h * 3)
            if len(b) < w * h * 3: break
            fr = np.frombuffer(b, np.uint8).reshape(h, w, 3).copy(); fs = detect(fr, 0.5)
            if pick == "right": fs = [f for f in fs if f["box"][0] + f["box"][2] / 2 > w * 0.4]
            if fs:
                f = max(fs, key=lambda f: f["box"][2] * f["box"][3]); fr = swap_face(fr, f, ident); swapped += 1
                g = detect(fr, 0.5)
                if g: sims.append(float(embed(fr, max(g, key=lambda f: f["box"][2] * f["box"][3])["kps"]) @ ident))
            enc.stdin.write(fr.tobytes()); n += 1
        enc.stdin.close(); enc.wait()
        print(f"frames {n}, swapped {swapped}, identity similarity after swap: mean {np.mean(sims):.3f} min {np.min(sims):.3f}" if sims else f"frames {n}, swapped {swapped}")
main()
