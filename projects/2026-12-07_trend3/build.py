#!/usr/bin/env python3
"""Trend3 rebuild: the reference's exact timeline (cuts, word pops, loop length) with Coach Osama's footage
and OSM identity (Night cards, Inter Black Italic caps, Core Blue accent words, wordmark bug).

  python3 build.py spec      -> work/spec.json
  python3 build.py base      -> work/base.mp4   (footage segments + Night gaps, 1080x1920 30 fps)
  python3 build.py overlay   -> work/ov/        (PNG sequence via render_overlay.js)
  python3 build.py final     -> renders/*.mp4
Times are the reference's (measured per frame on the 60 fps screen recording) snapped to 30 fps.
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(HERE, "work")
FPS = 30
DUR = 15.6                       # reference loop length (loop restarts at 15.60 in the recording)
fr = lambda t: round(t * FPS)
ff = lambda t: fr(t) / FPS

# (out_in, out_out, source, src_in, speed, zoom_from, zoom_to)   reference shot it replaces in the comment
SHOTS = [
    (1.733, 1.917, "reel2", 15.00, 1.0, 1.00, 1.04),  # back view at machine     -> cable rope, close
    (1.917, 2.033, "reel2", 7.05, 1.0, 1.00, 1.03),   # dark wide                -> battle ropes wide
    (2.033, 2.167, "reel1", 3.05, 1.0, 1.00, 1.03),   # side, dark               -> air bike
    (2.167, 2.333, "reel2", 9.30, 1.0, 1.00, 1.08),   # bright, push in          -> lunges, push in
    (2.333, 2.467, "reel1", 8.30, 1.0, 1.00, 1.03),   # action                   -> med-ball slam
    (2.467, 2.567, "reel2", 5.32, 1.0, 1.00, 1.02),   # close                    -> curl close-up
    (2.567, 3.367, "reel1", 6.85, 1.0, 1.00, 1.06),   # long treadmill back shot -> Assault runner, back
    (4.867, 5.033, "reel2", 1.95, 1.0, 1.00, 1.03),   # mirror, frontal          -> frontal close
    (5.033, 5.200, "reel2", 13.25, 1.0, 1.00, 1.03),  # bright                   -> cable station, bright
    (5.200, 5.300, "reel1", 1.90, 1.0, 1.00, 1.02),   # dark                     -> overhead press
    (5.300, 5.500, "reel2", 3.50, 1.0, 1.00, 1.04),   # curl                     -> curl
    (5.500, 5.700, "reel1", 9.75, 1.0, 1.00, 1.04),   # hooded, dark             -> ball slam
    (5.700, 5.867, "reel1", 5.375, 0.9, 1.00, 1.03),  # treadmill feet           -> runner feet
    (8.900, 9.133, "reel2", 10.50, 1.0, 1.00, 1.04),  # treadmill side           -> lunge, low close
    (9.133, 9.268, "reel2", 8.30, 1.0, 1.00, 1.03),   # dark                     -> ropes wide
    (9.268, 9.435, "reel1", 16.60, 1.0, 1.00, 1.04),  # dark                     -> burpee
    (9.435, 9.535, "reel2", 14.10, 1.0, 1.00, 1.02),  # close                    -> cable rope
    (9.535, 9.702, "reel2", 9.30, 1.0, 1.00, 1.08),   # = 2.167 shot repeated    -> same lunge shot
    (9.702, 9.935, "reel1", 6.85, 1.0, 1.00, 1.03),   # = long back shot again   -> same runner shot
    (14.568, 15.600, "reel1", 4.895, 0.45, 1.00, 1.06),  # closing treadmill      -> runner wide, slow motion
]
# OSM look on his (already colour-finished) footage: a touch deeper blacks for the moody reference feel,
# no warm/yellow shift, no glow.
GRADE = "eq=contrast=1.06:brightness=-0.02:saturation=1.03"

U = lambda s: s.upper()
def wd(t, box, c="w", at=None, **k):
    d = dict(t=U(t), box=box, c=c, at=at); d.update(k); return d
CARDS = [
    dict(at=0.400, end=1.733, words=[
        wd("If you", [326, 710, 749, 884], at=0.400, scale=0.80),
        wd("Don't", [414, 924, 666, 1012], "b", at=0.700),
        wd("Fail", [540, 549, 861, 700], "b", at=0.967, align="r")]),
    dict(at=3.367, end=4.867, words=[
        wd("You're not", [125, 595, 660, 723], at=3.367, scale=0.85, align="l"),
        wd("even", [125, 760, 660, 937], "b", at=3.733, align="l", wmax=1.0),
        wd("Trying", [714, 595, 821, 937], at=3.833, vert=True)]),
    dict(at=5.867, end=6.800, words=[
        wd("I'll say it", [300, 656, 780, 790], at=5.867, scale=0.85),
        wd("Again", [379, 817, 700, 924], "b", at=6.133)]),
    dict(at=6.867, end=7.900, words=[
        wd("If you", [259, 702, 379, 1058], at=6.867, vert=True),
        wd("Don't", [414, 702, 990, 862], "b", at=7.100, align="l", wmax=1.0),
        wd("Fail", [414, 897, 907, 1058], "b", at=7.100, align="l")]),
    dict(at=7.933, end=8.867, words=[
        wd("you're not", [280, 664, 800, 771], at=7.933, scale=0.85),
        wd("Even", [280, 811, 559, 924], "b", at=8.200, align="l"),
        wd("Trying", [505, 522, 826, 619], "b", at=8.267, align="r")]),
    dict(at=10.102, end=11.635, words=[
        wd("To get", [200, 718, 666, 857], at=10.102, align="l"),
        wd("Something", [406, 611, 800, 683], "b", at=10.302, align="r"),
        wd("you never had", [240, 892, 840, 985], "b", at=10.702, scale=0.9)]),
    dict(at=11.902, end=13.102, words=[
        wd("You", [264, 549, 580, 683], at=11.902, align="r"),
        wd("Have", [264, 718, 580, 833], at=11.902, align="r"),
        wd("To", [600, 549, 900, 683], "b", at=12.168, align="l"),
        wd("Do", [600, 718, 900, 833], "b", at=12.168, align="l"),
        wd("Something", [190, 897, 890, 1020], "b", at=12.502)]),
    dict(at=13.602, end=14.502, words=[
        wd("You", [205, 678, 371, 1026], "b", at=13.602, vert=True),
        wd("Never", [425, 699, 880, 811], at=13.735, align="l"),
        wd("Did", [425, 852, 880, 1026], "b", at=13.902, align="l")]),
]

def spec():
    for c in CARDS:
        c["at"], c["end"] = ff(c["at"]), ff(c["end"])
        for w in c["words"]: w["at"] = ff(w["at"])
    s = dict(dur=DUR, footage=[[ff(a), ff(b)] for a, b, *_ in SHOTS], cards=CARDS, logo=dict(w=150, y=1330))
    os.makedirs(W, exist_ok=True)
    json.dump(s, open(os.path.join(W, "spec.json"), "w"), indent=1)
    print("spec ok")

def run(cmd): subprocess.run(cmd, check=True)

def base():
    segs = os.path.join(W, "segs"); os.makedirs(segs, exist_ok=True)
    parts, t = [], 0
    def gap(n, i):
        p = os.path.join(segs, f"g{i:02d}.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x0A0F16:s=1080x1920:r={FPS}",
             "-frames:v", str(n), "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", p]); parts.append(p)
    cur = 0
    for i, (a, b, src, sin, sp, z0, z1) in enumerate(SHOTS):
        A, B = fr(a), fr(b)
        if A > cur: gap(A - cur, i)
        n = B - A
        need = n / FPS * sp + 0.2
        zexp = f"{z0}+({z1}-{z0})*on/{max(n-1,1)}"
        vf = (f"setpts=(PTS-STARTPTS)/{sp},fps={FPS},{GRADE},scale=2160:3840:flags=lanczos,"
              f"zoompan=z='{zexp}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps={FPS},"
              f"format=yuv420p,setsar=1")
        p = os.path.join(segs, f"s{i:02d}.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{sin:.4f}", "-t", f"{need:.3f}", "-i",
             os.path.join(HERE, "source", src + ".mp4"), "-vf", vf, "-frames:v", str(n), "-an",
             "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-color_primaries", "bt709",
             "-color_trc", "bt709", "-colorspace", "bt709", p])
        parts.append(p); cur = B
    if fr(DUR) > cur: gap(fr(DUR) - cur, 99)
    lst = os.path.join(W, "concat.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", os.path.join(W, "base.mp4")])
    print("base ok")

def overlay():
    run(["node", os.path.join(HERE, "render_overlay.js"), os.path.join(W, "spec.json"), os.path.join(W, "ov"), "--fps", str(FPS)])

def final():
    out = os.path.join(HERE, "renders"); os.makedirs(out, exist_ok=True)
    vid = os.path.join(out, "video_only.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(W, "base.mp4"), "-framerate", str(FPS), "-i",
         os.path.join(W, "ov", "f_%05d.png"), "-filter_complex", "[0][1]overlay=format=auto,format=yuv420p[v]",
         "-map", "[v]", "-frames:v", str(fr(DUR)), "-c:v", "libx264", "-crf", "16", "-preset", "slow",
         "-profile:v", "high", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
         "-movflags", "+faststart", vid])
    # reference audio: the recording's own track from 0.000 to the loop point, 20 ms fade at the very end
    run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", os.path.join(HERE, "ref", "trend.mp4"), "-map", "0:v",
         "-map", "1:a", "-c:v", "copy", "-af", f"atrim=0:{DUR},afade=t=out:st={DUR-0.02}:d=0.02",
         "-c:a", "aac", "-b:a", "256k", "-t", f"{DUR}", "-movflags", "+faststart",
         os.path.join(out, "with_audio.mp4")])
    print("final ok")

if __name__ == "__main__":
    {"spec": spec, "base": base, "overlay": overlay, "final": final}[sys.argv[1]]()
