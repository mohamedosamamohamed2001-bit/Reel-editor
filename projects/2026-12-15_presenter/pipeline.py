"""Presenter-in-front Reels (Coach Osama 2026-12-15): he talks to camera in the car; the car is replaced by footage that
illustrates what he says, he stays in front, full size, exactly as filmed.

Sources (sha256 in sha256.txt): source/a.mov (protein, 27.2 s), source/b.mov (program changes / plateau, 22.5 s), iPhone HLG.
Background footage: Coverr stock (real, non-AI, free licence; source/stock/manifest.json), his B-roll library
(none used: his rowing clip put a second him behind him), his iFit product photo (../2026-12-13_trend4/piece/products.png).

Steps per reel (output time = his source time; his voice is never cut):
  fg     his take, measured grade (tools/grade.py auto chain)            -> work/<r>_fg.mp4
  alpha  MODNet portrait matte per frame (tools/cutout.matte), EMA 0.35   -> work/<r>_alpha.mp4 (grey)
  bg     background track from SEGMENTS (cover-crop to 9:16 at a chosen x, mild darken so he stays the subject,
         short cross-dissolves between shots)                             -> work/<r>_bg.mp4
  comp   bg + fg through the matte, his audio copied                      -> work/<r>_comp.mp4
The studio then cuts nothing; projects/2026-12-15_protein|program/build.py adds punch-ins, captions, graphics, SFX, end card.

    .venv/bin/python -I projects/2026-12-15_presenter/pipeline.py a all
"""
import json, subprocess, sys
from pathlib import Path

import numpy as np

P = Path(__file__).resolve().parent
ROOT = P.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
FPS, W, H = 30, 1080, 1920
TM = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,"
      "tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
BG_LOOK = "eq=brightness=-0.05:contrast=1.04:saturation=0.92,vignette=angle=0.55"
XF = 0.24  # cross-dissolve between background shots (s)
ST = "source/stock/coverr-"

# (until_output_s, source, source_in_s, crop_x_centre[, extra_filter]) ; each shot runs from the previous "until"
SEGMENTS = {
    "a": [
        (3.10, ST + "cracking-an-egg-into-a-bowl-378.mp4", 2.0, 0.50),   # "protein powder better than food?"
        (5.68, ST + "man-starting-his-squatting-workout-4958.mp4", 6.0, 0.80),  # "your body doesn't care"
        (6.82, "trend4:products", 0.0, 0.5),                               # "...from a supplement"
        (8.10, ST + "men-grilling-chicken-7212.mp4", 4.0, 0.56),           # "or food like chicken"
        (9.70, ST + "cutting-steak-1062.mp4", 3.0, 0.42),                  # "or meat"
        (11.50, ST + "a-man-squatting-in-the-gym-2016.mp4", 2.0, 0.45),    # "what matters: hit your protein need"
        (14.20, ST + "sports-equipment-in-a-gym-7635.mp4", 1.0, 0.30),     # "whey is not a magic substitute"
        (17.60, ST + "a-young-man-using-a-smartphone-at-work-5494.mp4", 2.0, 0.42),  # "easy and fast"
        (19.66, ST + "urban-call-woman-on-the-phone.mp4", 3.0, 0.58),      # "your whole day outside"
        (27.24, "trend4:products", 0.0, 0.5),                              # iFit + code
    ],
    "b": [
        (2.92, ST + "july-calendar-5192.mp4", 2.0, 0.55),                  # "change your program every month"
        (4.82, ST + "a-man-squatting-in-the-gym-2016.mp4", 1.0, 0.45),     # "...so you don't plateau?"
        (9.20, ST + "back-training-in-the-gym-9672.mp4", 1.5, 0.28),       # rows, rep after rep: "just because you repeat it"
        (12.70, ST + "man-starting-his-squatting-workout-4958.mp4", 10.0, 0.80),  # "progress in the exercise itself"
        (13.78, ST + "sports-equipment-in-a-gym-7635.mp4", 4.0, 0.30),     # "the weights"
        (14.96, ST + "a-man-squatting-in-the-gym-2016.mp4", 6.0, 0.45),    # "the reps"
        (17.18, ST + "man-starting-his-squatting-workout-4958.mp4", 18.0, 0.80),  # "the technique"
        (22.47, ST + "july-calendar-5192.mp4", 6.0, 0.55),                 # "don't change it just because a month passed"
    ],
}


def run(c, **k):
    print(" ".join(map(str, c))[:300]); return subprocess.run(list(map(str, c)), check=True, **k)


def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                capture_output=True, text=True).stdout)


def fg(r):
    g = json.loads(subprocess.run([str(ROOT / ".venv/bin/python"), str(ROOT / "tools/grade.py"), str(P / f"source/{r}.mov"), "--json"],
                                  capture_output=True, text=True, check=True).stdout)["grade"]
    (P / f"work/{r}_grade.txt").write_text(g)
    run(["ffmpeg", "-v", "error", "-y", "-i", P / f"source/{r}.mov", "-vf", f"{g},format=yuv420p", "-c:v", "libx264", "-preset", "slow",
         "-crf", "10", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "copy", P / f"work/{r}_fg.mp4"])


def alpha(r):
    import onnxruntime as ort
    from cutout import MODEL, matte
    sess = ort.InferenceSession(str(MODEL), providers=["CPUExecutionProvider"])
    src = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(P / f"work/{r}_fg.mp4"), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    out = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "slow", "-crf", "8", "-pix_fmt", "yuv420p", str(P / f"work/{r}_alpha.mp4")],
                           stdin=subprocess.PIPE)
    prev, n = None, 0
    while True:
        buf = src.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        m = matte(sess, np.frombuffer(buf, np.uint8).reshape(H, W, 3))
        prev = m if prev is None else 0.35 * prev + 0.65 * m
        out.stdin.write((np.clip(prev, 0, 1) * 255).astype(np.uint8).tobytes())
        n += 1
        if n % 60 == 0:
            print(f"alpha {r}: {n} frames", flush=True)
    out.stdin.close(); out.wait(); src.wait()
    print(f"alpha {r}: {n} frames done")


def shot_filter(src, cx):
    hdr = src.upper().endswith(".MOV")
    pre = f"{TM}," if hdr else ""
    # cover-crop to 9:16 around cx, then scale; 60/120 fps sources resampled to 30
    return (f"{pre}fps={FPS},crop='min(iw,ih*9/16)':ih:'max(0,min(iw-ih*9/16,iw*{cx}-ih*9/32))':0,scale={W}:{H}:flags=lanczos,"
            f"setsar=1,{BG_LOOK},format=yuv420p")


def bg(r):
    total = dur(P / f"source/{r}.mov")
    segs, t0, parts = SEGMENTS[r], 0.0, []
    for i, (until, src, sin, cx) in enumerate(segs):
        until = min(until, total)
        length = until - t0 + (XF if i < len(segs) - 1 else 0)
        out = P / f"work/{r}_bg{i:02d}.mp4"
        if src == "trend4:products":
            img = ROOT / "projects/2026-12-13_trend4/piece/products.png"
            zf = 0.0006 if i else 0.0004
            run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", FPS, "-i", img, "-vf",
                 f"scale=-2:{int(H * 1.25)},crop={int(W * 1.25)}:{int(H * 1.25)},zoompan=z='1+{zf}*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},"
                 f"setsar=1,{BG_LOOK},format=yuv420p", "-t", f"{length:.4f}", "-c:v", "libx264", "-crf", "12", "-preset", "fast", out])
        else:
            run(["ffmpeg", "-v", "error", "-y", "-ss", sin, "-i", P / src, "-vf", shot_filter(src, cx), "-t", f"{length:.4f}", "-an",
                 "-c:v", "libx264", "-crf", "12", "-preset", "fast", out])
        parts.append((out, until - t0))
        t0 = until
    # chain cross-dissolves: each shot overlaps the next by XF, the cut point stays on the word
    inputs, fc, last, acc = [], [], "0:v", 0.0
    for i, (f, d) in enumerate(parts):
        inputs += ["-i", f]
    for i in range(1, len(parts)):
        acc += parts[i - 1][1]
        fc.append(f"[{last}][{i}:v]xfade=transition=fade:duration={XF}:offset={acc - XF / 2:.4f}[x{i}]")
        last = f"x{i}"
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", f"[{last}]", "-t", f"{total:.4f}",
         "-c:v", "libx264", "-crf", "12", "-preset", "slow", "-pix_fmt", "yuv420p", P / f"work/{r}_bg.mp4"])


def comp(r):
    run(["ffmpeg", "-v", "error", "-y", "-i", P / f"work/{r}_bg.mp4", "-i", P / f"work/{r}_fg.mp4", "-i", P / f"work/{r}_alpha.mp4",
         "-filter_complex", "[2:v]format=gray[a];[1:v][a]alphamerge[p];[0:v][p]overlay=format=auto:shortest=1,format=yuv420p[v]",
         "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-crf", "12", "-preset", "slow", "-color_primaries", "bt709",
         "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "copy", P / f"work/{r}_comp.mp4"])


# v2 (Coach Osama 2026-12-15): he is bigger and the footage behind him recedes. The background is softened (gaussian blur)
# and dimmed so it reads as context and never competes with his face. He is NOT scaled here: the edit enlarges the whole
# frame per clip (zoom 1.2-1.26) with a focusY computed from his measured hair line (work/headpos.json), so the top of his
# head is never cut (a fixed bottom-anchored 1.15x scale cropped his hair whenever he raised his chin).
BG_SOFT = "gblur=sigma=16:steps=2,eq=brightness=-0.09:saturation=0.82"


def comp2(r):
    run(["ffmpeg", "-v", "error", "-y", "-i", P / f"work/{r}_bg.mp4", "-i", P / f"work/{r}_fg.mp4", "-i", P / f"work/{r}_alpha.mp4",
         "-filter_complex", f"[0:v]{BG_SOFT}[b];[2:v]format=gray[a];[1:v][a]alphamerge[p];"
                            "[b][p]overlay=format=auto:shortest=1,format=yuv420p[v]",
         "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-crf", "12", "-preset", "slow", "-color_primaries", "bt709",
         "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "copy", P / f"work/{r}_comp2.mp4"])


# v3 (Coach Osama 2026-12-15, after v2): "my picture covers the video behind me: make me a bit smaller, I want the
# background clear and visible". He is scaled FG3_SCALE and hung from the top (hair stays in frame, chin rises well above
# the captions); his cut-out fades out softly over the bottom FG3_FADE_B and side FG3_FADE_S px of his scaled frame
# (fade_mask), so the straight edges of the original frame (shoulders, bottom) never show as hard lines. Background: no blur, only a light dim.
FG3_SCALE, FG3_TOP = 0.86, 40
FG3_FADE_B, FG3_FADE_S = 240, 60      # soft falloff (px) at the bottom and side edges of his scaled frame
BG_CLEAR = "eq=brightness=-0.03:saturation=0.97"


def fg3_box():
    w, h = round(1080 * FG3_SCALE / 2) * 2, round(1920 * FG3_SCALE / 2) * 2
    return w, h, (1080 - w) // 2, FG3_TOP


def fade_mask():
    """static 1080x1920 gray mask (output frame): 1 inside his scaled frame, a short smooth falloff at its bottom and side
    edges, so the straight edges of the original frame (shoulders, bottom) never show as hard lines."""
    import numpy as np
    from PIL import Image
    w, h, x0, y0 = fg3_box()
    m = np.zeros((1920, 1080), np.float32)
    ys, xs = np.arange(h, dtype=np.float32), np.arange(w, dtype=np.float32)
    sm = lambda v: v * v * (3 - 2 * v)
    fy = sm(np.clip((h - ys) / FG3_FADE_B, 0, 1))
    fx = sm(np.clip(np.minimum(xs, w - 1 - xs) / FG3_FADE_S, 0, 1))
    m[y0:y0 + h, x0:x0 + w] = fy[:, None] * fx[None, :]
    out = P / "work/fg3_mask.png"
    Image.fromarray((m * 255).round().astype(np.uint8)).save(out)
    return out


def comp3(r):
    w, h, x0, y0 = fg3_box()
    mask = fade_mask()
    fit = f"scale={w}:{h}:flags=lanczos,pad=1080:1920:{x0}:{y0}:color=black"
    run(["ffmpeg", "-v", "error", "-y", "-i", P / f"work/{r}_bg.mp4", "-i", P / f"work/{r}_fg.mp4", "-i", P / f"work/{r}_alpha.mp4",
         "-loop", "1", "-i", mask,
         "-filter_complex", f"[0:v]{BG_CLEAR}[b];[1:v]{fit}[f];[2:v]format=gray,{fit}[a0];[3:v]format=gray[m];"
                            "[a0][m]blend=all_mode=multiply[a];[f][a]alphamerge[p];"
                            "[b][p]overlay=format=auto:shortest=1,format=yuv420p[v]",
         "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-crf", "12", "-preset", "slow", "-color_primaries", "bt709",
         "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "copy", "-shortest", P / f"work/{r}_comp3.mp4"])


if __name__ == "__main__":
    r, step = sys.argv[1], sys.argv[2]
    steps = {"fg": fg, "alpha": alpha, "bg": bg, "comp": comp, "comp2": comp2, "comp3": comp3}
    for s in (["fg", "alpha", "bg", "comp"] if step == "all" else step.split(",")):
        steps[s](r)
