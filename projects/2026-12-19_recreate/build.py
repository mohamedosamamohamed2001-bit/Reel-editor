"""Reference recreation (Coach Osama 2026-12-19): Vid 1 (a screen recording of another creator's Instagram Reel, "Runner's
plyometrics") is the editing reference; Vid 2 (his own plyometrics footage, iPhone HLG 1080x1920 30 fps) is edited to match it.

Kept from the reference, frame-exact: every cut point (measured by frame difference on the reel area), shot lengths,
the exercise-label slots (bold italic, centred, on/off exactly on the cuts), the type-on title (one letter at a time,
same speed, same layout), its fade-out, the closing "Save & Follow for more" and the reel's total length.
His footage: exercise order unchanged (his clips are used in his recorded order; the closing recap and CTA montage reuse
his own takes in the same order, as the reference does with its takes).
Colours: NOT changed. The plates carry only the HLG -> BT.709 conversion needed to show the iPhone file as recorded
(no grade, no LUT, no sharpening, no filter). Crops/zooms are geometric only.
OSM brand on text and graphics only: Inter (brand typeface; Inter Italic for the labels), brand white #E5EBF1, Core Blue
#56A0FB on the one highlighted phrase, OSM wordmark with the closing message (lighten blend, pixels unchanged).
No audio (he records his own later). The reference's spoken-word captions are another creator's voice-over: not copied.

    python3 projects/2026-12-19_recreate/build.py
"""
import json, math, subprocess, sys
from pathlib import Path

P = Path(__file__).resolve().parent
ROOT = P.parents[1]
W = P / "work"
FPS = 30
REF0 = 0.0            # the reel starts at 0 (Coach Osama 2026-12-19: the opening 1.38 s added; the voice-over starts at 0.72 s)
T_OPEN_END = 1.383    # opening: "Save & Follow for more" over three quick pogo shots, then the title
REF_END = 45.020      # end of the recording = end of the closing CTA
NATIVE = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,"
          "tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")


def of(ref):
    """reference time -> output frame"""
    return int(math.floor((ref - REF0) * FPS + 0.5))


# his clips (cut points measured by frame difference): S1 0-4.433 heel drops wide | S2 4.433-8.533 heel drops close |
# S3 8.533-13.633 snap downs | S4 13.633-18.6 single-leg snap downs | S5 18.6-21.367 depth drops close |
# S6 21.367-24.033 depth drops wide | S7 24.033-30.167 depth jumps | S8 30.167-33.433 assisted pogos wide |
# S9 33.433-37.167 assisted pogos close | S10 37.167-42.067 double-leg pogos | S11 42.067-45.4 single-leg pogos |
# S12 45.4-49.2 forward/backward pogos | S13 49.2-52.533 alternating pogos | S14 52.533-55.1 lateral pogos |
# S15 55.1-58.5 single-leg pogos (front) | S16 58.5-59.40 single-leg pogos (front; after ~59.4 s the camera is picked up)
# (ref cut a, ref cut b, his source in, zoom, focusX, focusY)
SHOTS = [
    # opening (reference: three quick pogo shots under "Save & Follow for more"); his pogo takes in his order
    (0.000, 0.250, 33.150, 1.00, .5, .5),     # assisted pogos (wide)
    (0.250, 0.717, 36.700, 1.00, .5, .5),     # assisted pogos (close)
    (0.717, 1.383, 37.200, 1.00, .5, .5),     # double-leg pogos
    # title + intro (reference: close leg shots under the type-on title, then wider shots)
    (1.383, 1.983, 4.483, 1.00, .5, .5),
    (1.983, 2.617, 5.083, 1.30, .5, .70),   # zoomed on the legs: he bends into the top of this take
    (2.617, 3.083, 5.717, 1.55, .5, .72),
    (3.083, 4.917, 6.183, 1.30, .5, .70),
    (4.917, 6.583, 0.000, 1.00, .5, .5),
    (6.583, 8.050, 1.667, 1.22, .5, .62),
    (8.050, 9.350, 3.133, 1.00, .5, .5),
    (9.350, 10.083, 7.800, 1.00, .5, .5),     # Heel drops
    (10.083, 11.150, 9.100, 1.00, .5, .5),    # Snap downs
    (11.150, 11.850, 13.700, 1.00, .5, .5),   # Single-leg snap downs
    (11.850, 12.550, 14.500, 1.20, .5, .62),  # framed so his face stays above the label on the snap
    (12.550, 13.050, 15.300, 1.35, .5, .65),
    (13.050, 14.817, 15.833, 1.20, .5, .62),
    (14.817, 16.250, 18.850, 1.00, .5, .5),   # Depth drops (close)
    (16.250, 17.683, 21.400, 1.00, .5, .5),   # Depth drops (wide)
    (17.683, 19.583, 22.133, 1.25, .55, .55),  # (reference: single-leg depth drops; his footage has none -> depth drops continue)
    (19.583, 20.317, 27.550, 1.00, .5, .5),   # Depth jumps
    (20.317, 21.750, 28.283, 1.20, .55, .5),
    (21.750, 23.183, 30.250, 1.00, .5, .5),   # Assisted pogos
    (23.183, 24.117, 31.683, 1.20, .5, .5),
    (24.117, 26.383, 33.500, 1.00, .5, .5),
    (26.383, 27.817, 38.000, 1.00, .5, .5),   # Double-leg pogos
    (27.817, 28.917, 42.500, 1.00, .5, .5),   # Single-leg pogos
    (28.917, 30.083, 46.000, 1.00, .5, .5),   # Forward/Backward pogos
    (30.083, 31.483, 49.600, 1.00, .5, .5),   # Alternating pogos
    (31.483, 33.417, 52.800, 1.00, .5, .5),   # Lateral pogos
    (33.417, 34.783, 55.500, 1.00, .5, .5),   # Single-leg pogos (front)
    # recap montage (reference: quick recap of the earlier exercises), his takes in his order
    (34.783, 36.150, 56.867, 1.25, .5, .62),  # single-leg pogos continue, closer (the reference cuts to a close-up here)
    (36.150, 37.217, 12.200, 1.00, .5, .5),
    (37.217, 38.183, 17.633, 1.00, .5, .5),
    (38.183, 38.517, 19.800, 1.15, .5, .55),
    (38.517, 39.150, 21.800, 1.00, .5, .5),
    (39.150, 40.117, 27.600, 1.15, .55, .5),
    (40.117, 41.083, 28.567, 1.00, .5, .5),
    # closing CTA montage (reference: quick pogo shots under "Save & Follow for more")
    (41.083, 41.183, 32.700, 1.00, .5, .5),
    (41.183, 42.017, 35.900, 1.00, .5, .5),
    (42.017, 42.483, 40.000, 1.00, .5, .5),
    (42.483, 42.983, 44.000, 1.00, .5, .5),
    (42.983, 43.483, 47.600, 1.00, .5, .5),
    (43.483, 43.950, 51.400, 1.00, .5, .5),
    (43.950, 44.417, 54.600, 1.00, .5, .5),
    (44.417, 45.020, 58.500, 1.00, .5, .5),
]
# exercise labels: (ref on, ref off, text) - on/off exactly on the reference cuts
LABELS = [
    (9.350, 10.083, "Heel drops"),
    (10.083, 11.150, "Snap downs"),
    (11.150, 14.817, "Single-leg snap downs"),
    (14.817, 19.583, "Depth drops"),
    (19.583, 21.750, "Depth jumps"),
    (21.750, 26.383, "Assisted pogos"),
    (26.383, 27.817, "Double-leg pogos"),
    (27.817, 28.917, "Single-leg pogos"),
    (28.917, 30.083, "Forward/Backward pogos"),
    (30.083, 31.483, "Alternating pogos"),
    (31.483, 33.417, "Lateral pogos"),
    (33.417, 34.783, "Single-leg pogos"),
]
CLIPS = [0, 4.433, 8.533, 13.633, 18.6, 21.367, 24.033, 30.167, 33.433, 37.167, 42.067, 45.4, 49.2, 52.533, 55.1, 58.5, 59.40]
TEXT = {
    "title1": "Runner\u2019s plyometrics", "title2a": "to become ", "title2b": "STRONG & FAST",
    "cta1": "Save & Follow for more", "cta2": "Osama Strength Method",
}
# reference timings (s, reference clock)
T_LINE1, R_LINE1 = 1.383, 0.050      # one letter every 50 ms
T_LINE2, R_LINE2 = 2.360, 0.0432     # one letter every 43 ms
T_FADE0, T_FADE1 = 4.600, 4.917      # the reference fades to 5.25 s; here it ends on the cut (his head is in the next shot)
T_CTA = 41.317


def timeline():
    total = of(REF_END)
    frames = []
    for a, b, *_ in SHOTS:
        frames.append(of(b) - of(a))
    assert sum(frames) == total, (sum(frames), total)
    for i in range(len(SHOTS) - 1):
        assert abs(SHOTS[i][1] - SHOTS[i + 1][0]) < 1e-6
    # every source range must stay inside its own clip
    for (a, b, s, *_), n in zip(SHOTS, frames):
        e = s + n / FPS
        k = max(i for i, c in enumerate(CLIPS) if c <= s + 1e-6)
        assert e <= CLIPS[k + 1] + 1e-3, f"shot {a} src {s}-{e:.3f} crosses clip end {CLIPS[k+1]}"
    return total, frames


def overlay_spec(total):
    lab = [{"on": of(a), "off": of(b), "text": t} for a, b, t in LABELS]
    return {
        "frames": total, "fps": FPS, "text": TEXT, "labels": lab,
        "line1": {"start": (T_LINE1 - REF0) * FPS, "step": R_LINE1 * FPS},
        "line2": {"start": (T_LINE2 - REF0) * FPS, "step": R_LINE2 * FPS},
        "fade": [(T_FADE0 - REF0) * FPS, of(T_FADE1)],
        "cta": of(T_CTA), "open": of(T_OPEN_END),
    }


def main():
    W.mkdir(exist_ok=True)
    total, frames = timeline()
    src = P / "source/vid2.mov"
    native = W / "vid2_709.mp4"
    if not native.exists():   # HLG -> BT.709 conversion only (no grade), frame-exact 30 fps, near-lossless
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-an", "-vf", NATIVE + ",fps=30", "-c:v", "libx264",
                        "-preset", "slow", "-crf", "6", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
                        "-colorspace", "bt709", str(native)], check=True)
    (W / "overlay.json").write_text(json.dumps(overlay_spec(total), indent=1))
    # picture: trims of the converted file, geometric crop only
    fc = [f"[0:v]split={len(SHOTS)}" + "".join(f"[s{i}]" for i in range(len(SHOTS)))]
    for i, ((a, b, s, z, fx, fy), n) in enumerate(zip(SHOTS, frames)):
        sf = int(round(s * FPS))
        chain = f"[s{i}]trim=start_frame={sf}:end_frame={sf + n},setpts=PTS-STARTPTS"
        if z != 1.0:
            cw, ch = 1080 / z, 1920 / z
            x, y = min(max(fx * 1080 - cw / 2, 0), 1080 - cw), min(max(fy * 1920 - ch / 2, 0), 1920 - ch)
            chain += f",crop={cw:.2f}:{ch:.2f}:{x:.2f}:{y:.2f},scale=1080:1920:flags=lanczos+accurate_rnd+full_chroma_int"
        fc.append(chain + ",setsar=1,format=yuv420p" + f"[c{i}]")
    fc.append("".join(f"[c{i}]" for i in range(len(SHOTS))) + f"concat=n={len(SHOTS)}:v=1:a=0[pic]")
    (W / "picture.fc").write_text(";\n".join(fc))
    print(f"total {total} frames = {total / FPS:.3f} s, {len(SHOTS)} shots")
    # text layers (Chromium, transparent PNG per frame), then picture + OSM wordmark (lighten) + text -> video only
    subprocess.run(["node", str(P / "overlay/render.js"), str(W / "overlay.json"), str(W / "ovl")], check=True)
    compose(total)


def compose(N):
    spec = json.loads((W / "overlay.json").read_text()); cta = spec["cta"]
    fc = (W/"picture.fc").read_text()
    op = spec["open"]
    lg = ("scale=flags=accurate_rnd+full_chroma_int:in_color_matrix=bt709:in_range=tv,format=gbrp[{r}];"
          "[{l}]loop=loop={n}:size=1:start=0,setpts=N/30/TB[{l}l];"
          "[{r}][{l}l]blend=all_mode=lighten:shortest=1,scale=flags=accurate_rnd+full_chroma_int:out_color_matrix=bt709:out_range=tv,format=yuv420p")
    # the wordmark goes on only where the closing message is shown (opening + CTA); the frames in between are untouched
    fc += (f";\n[pic]split=3[pa][pb][pc];"
           "[2:v]scale=300:-1:flags=lanczos,format=gbrp,pad=1080:1920:390:1052:black,split[lga][lgc];"
           f"[pa]trim=end_frame={op},setpts=PTS-STARTPTS," + lg.format(r="ra", l="lga", n=op) + "[p0];"
           f"[pb]trim=start_frame={op}:end_frame={cta},setpts=PTS-STARTPTS[p1];"
           f"[pc]trim=start_frame={cta},setpts=PTS-STARTPTS," + lg.format(r="rc", l="lgc", n=N - cta) + "[p2];"
           "[p0][p1][p2]concat=n=3:v=1:a=0[pic2];"
           "[1:v]format=rgba[ov];[pic2][ov]overlay=0:0:format=yuv420:shortest=1,format=yuv420p[out]")
    (W/"final.fc").write_text(fc)
    cmd = ["ffmpeg","-v","error","-y","-i",str(W / "vid2_709.mp4"),"-framerate","30","-i",str(W / "ovl/%05d.png"),"-i",str(ROOT / "brand/logo/osm-wordmark-780x264.jpg"),
           "-filter_complex_script",str(W / "final.fc"),"-map","[out]","-frames:v",str(N),"-c:v","libx264","-preset","slow","-crf","12","-profile:v","high",
           "-pix_fmt","yuv420p","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709","-color_range","tv","-movflags","+faststart",
           str(P / "renders/OSM_plyometrics_recreate.mp4")]
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    main()
