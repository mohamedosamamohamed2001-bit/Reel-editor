"""Erase the old burned-in English captions of video1.mov (v2 method, Coach Osama has no clean original).
Mask: the old text is pure white (min RGB > 236, low saturation; the sky here is 200-218), grown 7 px for its soft edges.
Fill, per frame and per pixel: the value of the same pixel in the NEAREST frame (in time, either side, up to 5 s, 18.5 s of
footage available) where that pixel is not text, accepted only where the 45x45 neighbourhood (text excluded) matches this frame
(mean |diff| < TH): so static sky/fence comes from a clean moment, and where his body is under the text it comes from a moment
his body was in the same place. Pixels never matched are inpainted (Telea). Source untouched; writes work/video1_clean.mov
(x264 CRF 10, same 30 fps, first 453 frames).     python erase_v1b.py [--test t1,t2,...]"""
import sys, subprocess, numpy as np, cv2, pathlib
P = pathlib.Path(__file__).resolve().parents[1]
SRC = P / 'source/video1.mov'; W, H = 1080, 1920; Y0, Y1 = 840, 1060; KMAX = 150; TH = 12.0; MG = 12; NOUT = 453

def load():
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', str(SRC), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    F = []
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        F.append(np.frombuffer(b, np.uint8).reshape(H, W, 3))
    return F

def main():
    test = [float(t) for t in sys.argv[2].split(',')] if len(sys.argv) > 2 and sys.argv[1] == '--test' else None
    F = load(); n = len(F)
    band = np.stack([f[Y0:Y1] for f in F]).astype(np.float32)
    bandM = np.stack([f[Y0 - MG:Y1 + MG] for f in F]).astype(np.float32)
    # camera drift (tripod settles ~2 px): per-frame shift vs frame 0, phase correlation on the fence at both sides (no body there)
    g0 = [cv2.cvtColor(F[0], cv2.COLOR_RGB2GRAY).astype(np.float32)]
    SH = []
    for f in F:
        g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY).astype(np.float32); acc = []
        for x0, x1 in ((0, 300), (800, 1080)):
            acc.append(cv2.phaseCorrelate(g0[0][650:1150, x0:x1], g[650:1150, x0:x1])[0])
        SH.append(np.mean(acc, 0))
    SH = np.array(SH)
    def aligned(j, i):
        dx, dy = SH[i] - SH[j]   # move frame j's content to frame i's position
        m = np.float32([[1, 0, dx], [0, 1, dy]])
        return cv2.warpAffine(bandM[j], m, (W, Y1 - Y0 + 2 * MG), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[MG:-MG]
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
    M = []
    for i in range(n):
        x = band[i]; core = ((x.min(2) > 236) & ((x.max(2) - x.min(2)) < 22)).astype(np.uint8)
        num, lab, st, _ = cv2.connectedComponentsWithStats(core, 8)
        keep = np.zeros_like(core)
        for k in range(1, num):
            if st[k, 3] <= 60 and st[k, 4] >= 3: keep[lab == k] = 1
        M.append(cv2.dilate(keep, ker).astype(bool))
    M = np.stack(M)
    order = [d for k in range(1, KMAX + 1) for d in (k, -k)]
    out = []; stats = []
    idx = range(n if not test else 0)
    frames = [int(round(t * 30)) for t in test] if test else range(min(n, NOUT))
    for i in frames:
        x = band[i]; rem = M[i].copy(); res = x.copy(); filled = 0; tot = rem.sum()
        valid_i = (~M[i]).astype(np.float32)
        for d in order:
            if not rem.any(): break
            j = i + d
            if j < 0 or j >= n: continue
            cand = rem & ~M[j]
            if not cand.any(): continue
            v = valid_i * (~M[j]).astype(np.float32); bj = aligned(j, i)
            diff = np.abs(x - bj).mean(2) * v
            num = cv2.boxFilter(diff, -1, (45, 45), normalize=False); den = cv2.boxFilter(v, -1, (45, 45), normalize=False)
            loc = num / np.maximum(den, 1); ok = cand & (den > 150) & (loc < TH)
            res[ok] = bj[ok]; rem &= ~ok
        if rem.any():  # pass 2 (his body under the text): motion-compensated fill from nearby frames (optical flow)
            def ginp(k):
                g = cv2.cvtColor(band[k].astype(np.uint8), cv2.COLOR_RGB2GRAY)
                return cv2.inpaint(g, M[k].astype(np.uint8) * 255, 3, cv2.INPAINT_TELEA)
            gi = ginp(i); bestv = np.full(rem.shape, 1e9, np.float32); bestc = res.copy()
            for d in [d for k in range(1, 25) for d in (k, -k)]:
                if not rem.any(): break
                j = i + d
                if j < 0 or j >= n: continue
                cand = rem & ~M[j]
                if cand.sum() < 5: continue
                fl = cv2.calcOpticalFlowFarneback(gi, ginp(j), None, 0.5, 4, 31, 5, 7, 1.5, 0)
                gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(Y1 - Y0, dtype=np.float32))
                wj = cv2.remap(band[j], gx + fl[..., 0], gy + fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
                wm = cv2.remap(M[j].astype(np.float32), gx + fl[..., 0], gy + fl[..., 1], cv2.INTER_LINEAR) > 0.01
                cand = rem & ~wm
                v = valid_i * (~wm).astype(np.float32)
                diff = np.abs(x - wj).mean(2) * v
                num = cv2.boxFilter(diff, -1, (45, 45), normalize=False); den = cv2.boxFilter(v, -1, (45, 45), normalize=False)
                loc = num / np.maximum(den, 1)
                ok = cand & (den > 150) & (loc < TH)
                res[ok] = wj[ok]; rem &= ~ok
                upd = rem & cand & (den > 150) & (loc < bestv); bestv[upd] = loc[upd]; bestc[upd] = wj[upd]
            okb = rem & (bestv < 2.2 * TH); res[okb] = bestc[okb]; rem &= ~okb   # closest motion-matched candidate
        if rem.any():
            bgr = cv2.cvtColor(np.clip(res, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)
            res = cv2.cvtColor(cv2.inpaint(bgr, rem.astype(np.uint8) * 255, 4, cv2.INPAINT_TELEA), cv2.COLOR_BGR2RGB).astype(np.float32)
        stats.append((i, int(tot), int(rem.sum())))
        out.append(np.clip(res, 0, 255).astype(np.uint8))
    print('frames, text px, inpainted px (last 5):', stats[-5:], ' total inpainted share', round(sum(s[2] for s in stats) / max(1, sum(s[1] for s in stats)), 3))
    if test:
        rows = [np.vstack([band[i].astype(np.uint8), o]) for i, o in zip(frames, out)]
        cv2.imwrite(str(P / 'work/erase_test.jpg'), cv2.cvtColor(np.vstack(rows), cv2.COLOR_RGB2BGR)); return
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                            '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-crf', '10', '-preset', 'slow',
                            '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', str(P / 'work/video1_clean.mov')],
                           stdin=subprocess.PIPE)
    for i, o in zip(frames, out):
        g = F[i].copy(); g[Y0:Y1] = o; enc.stdin.write(g.tobytes())
    enc.stdin.close(); enc.wait()

main()
