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
