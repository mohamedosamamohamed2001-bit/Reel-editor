"""OSM SNATCH technique breakdown (Coach Osama 2026-12-05). Titled "SNATCH" only, at his request: no "power"/"deep" claim; his movement
is shown exactly as performed (crop + uniform scale + time only, never warped).

Reference (ref/bar_snatch.mp4, 2:50 breakdown): left phase timeline, big phase labels, cue words, freeze frames / slow motion per phase.
Reel version (~22 s): title over his setup -> the lift at full speed (front) -> breakdown on the SIDE view (120 fps: real slow motion):
STARTING POSITION (freeze) -> 1st PULL -> 2nd PULL -> FULL EXTENSION (freeze) -> TURNOVER -> RECEIVING POSITION (+ freeze) ->
FRONT VIEW receiving -> RECOVERY -> full speed with the tracked bar path -> OSM outro. Bar path = the plate hub tracked per frame
(Hough circle, side view), median-smoothed, drawn up to the current source time. Picture: his iPhone HLG kept in HLG (no grade);
graphics sRGB -> HLG at 203-nit white. Sound: SFX on the lift moments + a low original track (tools/music.py), no-music copy too.

    .venv/bin/python -I projects/2026-12-05_snatch/build.py
"""
import json, os, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image

P = Path(__file__).resolve().parent
ROOT = P.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import render_edit as R  # noqa: E402

FPS = 30
SRC = {"front": P / "source/front.MOV", "side": P / "source/side.MOV"}
HDR = ["-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc", "-color_range", "tv"]
GFX = ("format=rgba,split[c][a];[c]format=gbrpf32le,zscale=tin=iec61966-2-1:pin=bt709:min=gbr:t=arib-std-b67:p=bt2020:m=bt2020nc:r=tv:"
       "npl=203,format=yuv420p10le[cy];[a]alphaextract,format=gray10le[al];[cy][al]alphamerge")
SDR2HLG = "format=gbrpf32le,zscale=tin=bt709:pin=bt709:min=gbr:rin=full:t=arib-std-b67:p=bt2020:m=bt2020nc:r=tv:npl=203,format=yuv420p10le"
X265 = "crf=12:preset=medium:pools=4:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:log-level=error"
PHASES = ["Start", "1st Pull", "2nd Pull", "Extension", "Turnover", "Receiving", "Recovery"]
# (src, source start, output seconds, opts): speed (<1 real 120 fps slow motion), freeze, z=(from,to), phase/label/chip, path
SHOTS = [
    ("front", 0.30, 1.8, dict(z=(1.0, 1.04), title=True)),
    ("front", 8.00, 2.8, dict(z=(1.04, 1.0), flash=True)),                                   # the lift, full speed
    ("side", 0.92, 1.4, dict(freeze=True, z=(1.0, 1.05), phase=0, label="Starting<br><b>Position</b>", chip="Arms straight", flash=True)),
    ("side", 0.95, 1.23, dict(speed=0.3, phase=1, label="1st <b>Pull</b>", path=True)),
    ("side", 1.32, 0.92, dict(speed=0.25, phase=2, label="2nd <b>Pull</b>", path=True)),
    ("side", 1.56, 1.0, dict(freeze=True, phase=3, label="Full<br><b>Extension</b>", path=True)),
    ("side", 1.58, 1.23, dict(speed=0.3, phase=4, label="<b>Turnover</b>", chip="Elbows up", path=True)),
    ("side", 1.95, 1.17, dict(speed=0.3, phase=5, label="Receiving<br><b>Position</b>", path=True)),
    ("side", 2.30, 1.3, dict(freeze=True, phase=5, label="Receiving<br><b>Position</b>", chip="Locked out overhead", path=True)),
    ("front", 9.05, 1.88, dict(speed=0.4, phase=5, label="Front <b>View</b>", timeline=False, flash=True)),
    ("side", 2.40, 1.83, dict(speed=0.6, phase=6, label="<b>Recovery</b>", chip="Stand tall")),
    ("side", 0.90, 2.6, dict(label="Bar <b>Path</b>", fullpath=True, flash=True)),
    ("end", 0, 3.0, {}),
]


def fr(x):
    return round(x * FPS)


def ff(a):
    subprocess.run(["ffmpeg", "-hide_banner", "-v", "error", "-y", *a], check=True)


def bar_path():
    """Tracked plate hub (work/barpath.npy, 540x960 coords of the side view) -> smoothed, full-res, cut at the catch."""
    p = np.load(P / "work/barpath.npy")
    t, x, y = p[:, 0], p[:, 1] * 2, p[:, 2] * 2
    keep = t <= 2.32
    t, x, y = t[keep], x[keep], y[keep]
    k = 9
    pad = lambda a: np.pad(a, k // 2, mode="edge")
    med = lambda a: np.array([np.median(pad(a)[i:i + k]) for i in range(len(a))])
    x, y = med(x), med(y)
    return [[round(float(a), 4), round(float(b), 1), round(float(c), 1)] for a, b, c in zip(t, x, y)]


def seg(i, s, W):
    src, a, dur, o = s
    n = fr(dur)
    out = W / "seg" / f"s{i:02d}.mkv"
    enc = ["-c:v", "libx265", "-pix_fmt", "yuv420p10le", "-x265-params", "crf=6:preset=fast:pools=4:log-level=error", "-tag:v", "hvc1",
           *HDR, "-frames:v", str(n), "-r", str(FPS), str(out)]
    if src == "end":
        ff(["-f", "lavfi", "-i", f"color=c=0x0A0F16:s=1080x1920:r={FPS}:d={n / FPS + 0.1}", "-vf", "format=rgb24," + SDR2HLG, *enc])
        return out
    z0, z1 = o.get("z", (1.0, 1.0))
    Z = f"({z0}+({z1}-{z0})*t/{n / FPS:.4f})"
    if o.get("freeze"):
        f = (f"trim=start={a}:end={a + 0.05},setpts=PTS-STARTPTS,trim=end_frame=1,loop=loop={n - 1}:size=1:start=0,setpts=N/{FPS}/TB")
    else:
        sp = o.get("speed", 1.0)
        f = f"trim=start={a}:end={a + dur * sp + 0.2},setpts=(PTS-STARTPTS)/{sp},fps={FPS},trim=end_frame={n},setpts=PTS-STARTPTS"
    f += (f",scale=w='2*trunc(540*{Z})':h='2*trunc(960*{Z})':eval=frame:flags=lanczos,crop=1080:1920:x='(iw-1080)/2':y='(ih-1920)/2',"
          "format=yuv420p10le,setsar=1")
    ff(["-i", str(SRC[src]), "-vf", f, "-an", *enc])
    return out


def count_frames(p):
    return int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries", "stream=nb_read_packets",
                               "-of", "csv=p=0", str(p)], capture_output=True, text=True, check=True).stdout.strip().strip(","))


def main():
    W = P / "work"; (W / "seg").mkdir(parents=True, exist_ok=True); (P / "renders").mkdir(exist_ok=True)
    starts, k = [], 0
    for s in SHOTS:
        starts.append(k); k += fr(s[2])
    total = k; T = total / FPS
    st = lambda i: round(starts[i] / FPS, 4)
    en = lambda i: round((starts[i] + fr(SHOTS[i][2])) / FPS, 4)
    sections, paths, flashes = [], [], []
    for i, (src, a, dur, o) in enumerate(SHOTS):
        if o.get("label"):
            sections.append({"at": st(i), "end": en(i), "phase": o.get("phase", 6), "label": o["label"], "chip": o.get("chip"),
                             "eyebrow": "OSM · SNATCH", "timeline": o.get("timeline", True)})
        if o.get("path") or o.get("fullpath"):
            paths.append({"at": st(i), "end": en(i), "src": a, "speed": o.get("speed", 1.0), "freeze": bool(o.get("freeze")),
                          "fadeOut": bool(o.get("fullpath"))})
        if o.get("flash"):
            flashes.append(st(i))
    b0 = next(st(i) for i, s in enumerate(SHOTS) if s[3].get("phase") == 0)
    spec = {"dur": T, "phases": PHASES, "title": {"at": st(0) + 0.15, "end": en(0)}, "breakdown": [b0, en(10)], "sections": sections,
            "path": paths, "pts": bar_path(), "flashes": flashes, "end": st(len(SHOTS) - 1)}
    (W / "overlay_spec.json").write_text(json.dumps(spec))
    ov = W / "ov"
    subprocess.run(["node", str(P / "render_overlay.js"), str(W / "overlay_spec.json"), str(ov)], check=True)
    for f in sorted(ov.glob("f_*.png")):
        with Image.open(f) as im:
            if im.mode == "RGBA":
                continue
            tmp = f.with_suffix(".tmp.png"); im.convert("RGBA").save(tmp)
        os.replace(tmp, f)
    files = [seg(i, s, W) for i, s in enumerate(SHOTS)]
    lst = W / "seg/list.txt"; lst.write_text("".join(f"file '{f}'\n" for f in files))
    base = W / "base.mkv"
    ff(["-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(base)])
    assert count_frames(base) == total, (count_frames(base), total)
    raw = W / "video.mp4"
    g = (f"[0:v]settb=1/{FPS},setpts=N[b];[1:v]settb=1/{FPS},setpts=N,{GFX}[ov];"
         "[b][ov]overlay=format=yuv420p10:eof_action=repeat,setparams=color_primaries=bt2020:color_trc=arib-std-b67:colorspace=bt2020nc:range=tv[v]")
    ff(["-i", str(base), "-reinit_filter", "0", "-framerate", str(FPS), "-i", str(ov / "f_%05d.png"), "-filter_complex", g, "-map", "[v]",
        "-frames:v", str(total), "-r", str(FPS), "-fps_mode", "cfr", "-c:v", "libx265", "-pix_fmt", "yuv420p10le", "-x265-params", X265,
        "-tag:v", "hvc1", *HDR, str(raw)])
    # sound
    cue = lambda at, snd, gdb, **kw: {"at": round(at, 4), "sound": snd, "gain_db": gdb, **kw}
    cues = [cue(st(0) + 0.15, "slam", -11), cue(st(0) + 0.15, "thump", -12, freq=45, dur=0.6)]
    cues += [cue(st(1) + (8.62 - 8.0), "impact", -9), cue(st(1) + (9.02 - 8.0), "thump", -11, freq=50, dur=0.4)]  # floor break, catch
    for i, (src, a, dur, o) in enumerate(SHOTS[2:-1], 2):
        cues.append(cue(st(i), "whoosh_in", -16) if not o.get("freeze") else cue(st(i), "click", -14))
        if o.get("label"):
            cues.append(cue(st(i) + 0.02, "key", -18))
    cues += [cue(st(4) + 0.2, "swell", -17, dur=0.7), cue(st(5), "impact", -11), cue(st(7) + (2.02 - 1.95) / 0.3, "thump", -10, freq=48, dur=0.6),
             cue(st(11) + (1.57 - 0.90), "impact", -11), cue(st(11) + (2.02 - 0.90), "thump", -11, freq=50, dur=0.5)]
    te = st(len(SHOTS) - 1)
    cues += [cue(te, "reverse_hit", -12, dur=0.5), cue(te, "boom", -8), cue(te + 0.35, "slam", -14), cue(te + 1.15, "click", -16)]
    music = {"bpm": 100, "key": "D", "mode": "minor", "style": "trap", "seed": 41, "duration": round(T, 3),
             "sections": [{"type": "intro", "until": round(st(2), 3)}, {"type": "groove", "until": round(te - 2.6, 3)},
                          {"type": "drop", "until": round(te, 3)}, {"type": "outro", "until": round(T, 3)}]}
    (W / "music.json").write_text(json.dumps(music))
    subprocess.run([str(ROOT / ".venv/bin/python"), str(ROOT / "tools/music.py"), str(W / "music.json"), str(W / "music.wav")], check=True)
    silent = W / "silence.wav"
    ff(["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", f"{T:.3f}", "-c:a", "pcm_s24le", str(silent)])
    mix = W / "mix.wav"
    R.build_mix(silent, cues, T, FPS, mix, {"path": str(W / "music.wav"), "gain_db": -11, "voice_dip_db": 0})
    R.master_audio(mix, P / "renders/osm_snatch.mp4", -14.0, -1.0, video=raw)
    mixn = W / "mixn.wav"
    R.build_mix(silent, cues, T, FPS, mixn, None)
    R.master_audio(mixn, P / "renders/osm_snatch_sfx_only.mp4", -16.0, -1.0, video=raw)
    raw.unlink()
    print("output", f"{T:.2f}s", total, "frames")


if __name__ == "__main__":
    main()
