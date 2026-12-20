"""Speed-ramped picture + untouched voice (Coach Osama 2026-12-20, Snatch video 2).

Every moment he speaks plays at 1x, picture and voice together, so the live coaching stays in sync (his voice is
copied sample for sample, never stretched). Every stretch where he is silent (client reps, resets, set-up) plays
faster: smooth speed ramps 1x -> 2.5x -> 1x (3x on the two pure set-up waits before the teaching starts), with a
180-degree shutter blend at speed so the movement reads as motion, not as skipped frames. The tail after his last
word is cut, as in video 1. Picture: HLG -> BT.709 conversion only (his real colours), blended in YUV (no RGB trip).
Silent stretches carry the room's own ambience (a quiet stretch of this recording, looped), never digital silence.

    .venv/bin/python -I projects/2026-12-20_snatch2/remap.py      # -> work/remap.mp4 (+ work/remap.json map)
"""
import json, math, subprocess, sys
from pathlib import Path
import numpy as np

P = Path(__file__).resolve().parent
W = P / "work"
SRC = P / "source/main.mov"
FPS, NSRC = 30, 7550
WD, HT = 1080, 1920
SR = 48000
NATIVE = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,"
          "tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
GAP_MIN = 0.6          # pauses shorter than this stay at 1x (natural speech rhythm)
V_DEMO, V_WAIT = 2.5, 3.0
WAITS = [(11.0, 14.5), (20.9, 25.3)]   # set-up waits before the teaching starts (nothing to learn there)
END_SRC = None          # set from the last word
# (start, end) sound in the voice band (250-3000 Hz) inside a pause: a short word the transcript missed (large-v3 heard
# it, or 0.2 s+ at floor +18 dB). Kept at 1x so no spoken word ever lands in a sped-up stretch (some may be bar sounds).
EXTRA = [(7.33, 7.83), (9.75, 10.25), (10.27, 10.77), (10.63, 11.05), (10.73, 11.23), (17.56, 18.06), (17.9, 18.56), (18.16, 18.66), (23.98, 24.48), (31.16, 31.92), (51.98, 52.48), (62.06, 62.56), (80.44, 80.88), (81.47, 81.97), (87.31, 87.81), (89.09, 89.59), (99.85, 100.35), (101.23, 101.73), (110.33, 110.75), (111.31, 111.81), (111.89, 112.39), (117.91, 118.41), (119.67, 120.17), (125.99, 126.39), (129.94, 130.44), (133.77, 134.27), (140.15, 140.65), (142.67, 143.09), (155.5, 156.0), (160.94, 161.4), (160.96, 161.46), (165.34, 166.02), (168.12, 168.64), (168.18, 168.68), (183.01, 183.47), (188.65, 189.15), (190.47, 191.01), (190.55, 191.05), (195.83, 196.33), (201.46, 201.96), (205.48, 205.88), (205.6, 206.1), (207.04, 208.22), (207.88, 208.38), (216.72, 217.5), (235.69, 236.09), (235.72, 236.22), (243.27, 243.83), (243.33, 243.83)]


def audio_src():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(SRC), "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2)


def spans(a):
    ws = []
    for f in ("tx",):   # whisper stretches word ends over pauses, so a word counts for 0.8 s at most
        d = json.loads((W / f / "main.words.json").read_text())
        ws += [(w["start"], min(w["end"], w["start"] + 0.8)) for s in d["segments"] for w in s["words"] if w["start"] < 250.7]
    ws += [tuple(x) for x in EXTRA]
    ws.sort()
    sp = []
    for s, e in ws:
        s, e = s - 0.10, e + 0.15
        if sp and s - sp[-1][1] < GAP_MIN:
            sp[-1][1] = max(sp[-1][1], e)
        else:
            sp.append([max(0.0, s), e])
    # widen an edge while the voice is still sounding (word timings drift): 20 ms energy > floor + 12 dB, max 0.3 s
    mono = a.mean(1); hop = SR // 50
    db = 20 * np.log10(np.sqrt(np.add.reduceat(mono[: len(mono) // hop * hop] ** 2, np.arange(0, len(mono) // hop * hop, hop)) / hop) + 1e-9)
    floor = np.percentile(db, 20)
    for s in sp:
        for _ in range(15):
            i = int(s[0] * 50) - 1
            if i > 0 and db[i] > floor + 12: s[0] -= 0.02
            else: break
        for _ in range(15):
            i = int(s[1] * 50)
            if i < len(db) and db[i] > floor + 12: s[1] += 0.02
            else: break
    out = []
    for s_, e_ in sp:
        f = [int(round(s_ * FPS)), int(round(e_ * FPS))]
        if out and f[0] - out[-1][1] < GAP_MIN * FPS:
            out[-1][1] = max(out[-1][1], f[1])
        else:
            out.append(f)
    out[0][0] = 0
    return out


def profile(G, vt):
    """output-frame velocities that cover exactly G source frames: ramp 1 -> V, hold, ramp V -> 1"""
    r = max(1, min(6, G // 5))
    p = max(0, int(round((G - r - r * vt) / vt)))
    V = (G - r) / (r + p)
    up = [1 + (V - 1) * (i + 1) / (r + 1) for i in range(r)]
    v = up + [V] * p + up[::-1]
    v = [x * G / sum(v) for x in v]       # exact
    return v, V


def build_map(sp):
    segs, pos, k = [], 0, 0          # segs: (kind, src0, src1, out0, out1, peak)
    vel = []
    for i, (a, b) in enumerate(sp):
        if a > pos:
            G = a - pos
            mid = (pos + a) / 2 / FPS
            vt = V_WAIT if any(x <= mid <= y for x, y in WAITS) else V_DEMO
            v, V = profile(G, vt)
            segs.append(("fast", pos, a, k, k + len(v), round(V, 2))); vel += v; k += len(v)
        segs.append(("talk", a, b, k, k + b - a, 1.0)); vel += [1.0] * (b - a); k += b - a
        pos = b
    starts = np.concatenate([[sp[0][0]], sp[0][0] + np.cumsum(vel)[:-1]])
    return segs, np.array(vel), starts


def picture(vel, starts):
    n = len(vel)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(SRC), "-an", "-vf", NATIVE, "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"],
                           stdout=subprocess.PIPE, bufsize=10 ** 8)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{WD}x{HT}", "-r", str(FPS),
                            "-i", "-", "-i", str(W / "remap_audio.wav"), "-map", "0:v", "-map", "1:a",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "8", "-pix_fmt", "yuv420p",
                            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
                            "-c:a", "pcm_f32le", str(W / "remap.mov")], stdin=subprocess.PIPE)
    fsz = WD * HT * 3 // 2
    buf, nxt = {}, 0

    def get(i):
        nonlocal nxt
        i = min(i, NSRC - 1)
        while nxt <= i:
            b = dec.stdout.read(fsz)
            if len(b) < fsz:
                return buf[max(buf)]
            buf[nxt] = np.frombuffer(b, np.uint8); nxt += 1
        return buf[i]

    for k in range(n):
        p, v = starts[k], vel[k]
        if v < 1.3:
            fr = get(int(round(p)))
        else:   # 180-degree shutter: average the source frames inside half of this frame's travel
            m = int(math.ceil(v * 0.5)) + 1
            idx = [int(round(p + j * (v * 0.5) / (m - 1))) for j in range(m)]
            fr = (sum(get(i).astype(np.uint16) for i in idx) + m // 2) // m
            fr = fr.astype(np.uint8)
        enc.stdin.write(fr.tobytes())
        lo = int(p) - 2
        for key in [x for x in buf if x < lo]:
            del buf[key]
        if k % 600 == 0:
            print(f"picture {k}/{n}", flush=True)
    enc.stdin.close(); enc.wait(); dec.kill()


def audio(a, segs, n):
    out = np.zeros((int(round(n / FPS * SR)), 2), np.float32)   # float end to end: his voice's own overs are kept
    # room tone: the quietest 3 s of the recording, looped with 0.5 s crossfades
    mono = np.abs(a.mean(1)); L = 3 * SR
    cs = np.cumsum(np.concatenate([[0], mono ** 2]))
    best = min(range(0, len(mono) - L, SR // 4), key=lambda i: cs[i + L] - cs[i])
    tone = a[best:best + L].copy()
    xf = SR // 2
    loop = np.zeros((len(out) + L, 2), np.float32); pos = 0
    ramp = np.linspace(0, 1, xf)[:, None]
    while pos < len(out):
        t = tone.copy(); t[:xf] *= ramp; t[-xf:] *= ramp[::-1]
        loop[pos:pos + L] += t; pos += L - xf
    fade = int(0.03 * SR)
    for kind, s0, s1, o0, o1, _ in segs:
        os_, oe = int(round(o0 / FPS * SR)), int(round(o1 / FPS * SR))
        if kind == "talk":
            seg = a[int(round(s0 / FPS * SR)):int(round(s0 / FPS * SR)) + (oe - os_)].copy()
        else:
            seg = loop[os_:oe].copy()
        m = min(fade, len(seg) // 2)
        if m:
            seg[:m] *= np.linspace(0, 1, m)[:, None]; seg[-m:] *= np.linspace(1, 0, m)[:, None]
        # every piece starts exactly on its frame time (talk = sample-exact under its own picture); the 30 ms fades
        # sit in the pauses, so the joins are inaudible
        a0 = os_
        out[a0:a0 + len(seg)] += seg[: len(out) - a0]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le",
                    str(W / "remap_audio.wav")], input=out.astype("<f4").tobytes(), check=True)


def main():
    a = audio_src()
    sp = spans(a)
    segs, vel, starts = build_map(sp)
    n = len(vel)
    talk = sum(s[4] - s[3] for s in segs if s[0] == "talk"); fast_src = sum(s[2] - s[1] for s in segs if s[0] == "fast")
    print(f"source used {sp[-1][1] / FPS:.2f} s -> output {n / FPS:.2f} s ({sp[-1][1] / n:.2f}x overall); "
          f"talking {talk / FPS:.1f} s at 1x, silent {fast_src / FPS:.1f} s -> {(n - talk) / FPS:.1f} s")
    (W / "remap.json").write_text(json.dumps({"frames": n, "segs": segs}, indent=0))
    if "--plan" in sys.argv:
        return
    if "--audio-only" in sys.argv:   # rebuild the sound and re-mux it onto the existing picture (video stream copied)
        audio(a, segs, n)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(W / "remap.mov"), "-i", str(W / "remap_audio.wav"), "-map", "0:v",
                        "-map", "1:a", "-c", "copy", str(W / "remap_fix.mov")], check=True)
        (W / "remap_fix.mov").replace(W / "remap.mov")
        return
    audio(a, segs, n)
    picture(vel, starts)


if __name__ == "__main__":
    main()
