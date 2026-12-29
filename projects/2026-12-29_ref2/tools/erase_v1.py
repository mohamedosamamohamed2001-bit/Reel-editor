"""Erase the old burned-in English captions of video1.mov (static camera): text pixels are filled from a clean
background plate (per-pixel median of the frames where that pixel is not text); where his body is under the text
(the surroundings do not match the plate) the blob is inpainted (Telea) instead. Source untouched; writes work/video1_clean.mov.
    python erase_v1.py [--test t1,t2]"""
import sys, subprocess, numpy as np, cv2
P = __import__('pathlib').Path(__file__).resolve().parents[1]
SRC = P / 'source/video1.mov'; W, H = 1080, 1920; Y0, Y1 = 860, 1030   # caption band (old captions at y ~900-1000)
NF = 555   # all frames: more frames where each pixel is uncovered (plate); only the first 451 are used

def frames():
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', str(SRC), '-frames:v', str(NF), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)

def white(x):
    x = x.astype(np.int16); return (x.min(2) > 218) & ((x.max(2) - x.min(2)) < 24)

def main():
    test = [float(t) for t in sys.argv[2].split(',')] if len(sys.argv) > 2 and sys.argv[1] == '--test' else None
    F = [f.copy() for f in frames()]; n = len(F)
    band = np.stack([f[Y0:Y1] for f in F])                       # n, h, W, 3
    w = np.stack([white(b) for b in band])
    # static text: white in this frame and in frames -3 and +3 (captions hold >= 0.3 s; his skin/shorts move)
    st = w.copy(); st[3:-3] = w[3:-3] & w[:-6] & w[6:]
    masks = []
    for i in range(n):
        m = st[i].astype(np.uint8)
        # keep only the text line: columns/rows with text clusters; drop isolated specks
        num, lab, stats, _ = cv2.connectedComponentsWithStats(m, 8)
        keep = np.zeros_like(m)
        for k in range(1, num):
            x, y, ww, hh, a = stats[k]
            if a >= 6 and hh <= 70: keep[lab == k] = 1
        # line extent: rows with dense text; restrict to the main line rows
        rows = keep.sum(1); 
        if rows.sum() < 60: masks.append(np.zeros_like(keep)); continue
        r = np.where(rows > 0)[0]; core = np.where(rows > rows.max() * 0.15)[0]
        y0, y1 = max(core[0] - 14, 0), min(core[-1] + 18, keep.shape[0])
        cols = np.where(keep[y0:y1].sum(0) > 0)[0]; x0, x1 = cols[0], cols[-1]
        keep[:y0] = 0; keep[y1:] = 0
        mm = cv2.dilate(keep, np.ones((3, 3), np.uint8), iterations=2)
        # close glyph interiors + soft edges
        mm = cv2.morphologyEx(mm, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
        mm = cv2.dilate(mm, np.ones((3, 3), np.uint8), iterations=4)
        mm[:, :max(x0 - 12, 0)] = 0; mm[:, x1 + 12:] = 0
        masks.append(mm)
    M = np.stack(masks).astype(bool)
    # clean plate: per-pixel median over frames where the pixel is not text
    plate = np.zeros(band.shape[1:], np.uint8); hole = np.zeros(band.shape[1:3], bool)
    for y in range(band.shape[1]):
        v = band[:, y].astype(np.float32); v[M[:, y]] = np.nan
        med = np.nanmedian(v, axis=0); hole[y] = np.isnan(med).any(1)
        plate[y] = np.nan_to_num(med, nan=0).astype(np.uint8)
    plate = cv2.cvtColor(cv2.inpaint(cv2.cvtColor(plate, cv2.COLOR_RGB2BGR), cv2.dilate(hole.astype(np.uint8)*255, np.ones((3,3),np.uint8)), 5, cv2.INPAINT_TELEA), cv2.COLOR_BGR2RGB)
    cv2.imwrite(str(P / 'work/v1_plate.png'), cv2.cvtColor(plate, cv2.COLOR_RGB2BGR))
    out = []
    for i in range(n):
        b = band[i].copy(); m = M[i].astype(np.uint8)
        if m.any():
            num, lab = cv2.connectedComponents(cv2.dilate(m, np.ones((9, 9), np.uint8)), 8)
            inp = cv2.inpaint(cv2.cvtColor(b, cv2.COLOR_RGB2BGR), m * 255, 5, cv2.INPAINT_TELEA)
            inp = cv2.cvtColor(inp, cv2.COLOR_BGR2RGB)
            diff = np.abs(b.astype(np.int16) - plate.astype(np.int16)).max(2) > 22
            for k in range(1, num):
                reg = lab == k; core = reg & (m > 0); ring = reg & (m == 0)
                # per pixel: plate where its neighbourhood is background, inpaint where he is there
                bad = cv2.dilate((diff & ring).astype(np.uint8), np.ones((15, 15), np.uint8)).astype(bool)
                usep = core & ~bad; usei = core & bad
                b[usep] = plate[usep]; b[usei] = inp[usei]
        out.append(b)
    if test:
        rows = []
        for t in test:
            i = int(round(t * 30)); rows.append(np.vstack([band[i], out[i]]))
        cv2.imwrite(str(P / 'work/erase_test.jpg'), cv2.cvtColor(np.vstack(rows), cv2.COLOR_RGB2BGR)); return
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30',
                            '-i', '-', '-c:v', 'libx264', '-crf', '10', '-preset', 'slow', '-pix_fmt', 'yuv420p',
                            '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                            '-vf', 'scale=out_color_matrix=bt709:out_range=tv', str(P / 'work/video1_clean.mov')], stdin=subprocess.PIPE)
    for i, f in enumerate(F[:453]):
        g = f.copy(); g[Y0:Y1] = out[i]; enc.stdin.write(g.tobytes())
    enc.stdin.close(); enc.wait()

main()
