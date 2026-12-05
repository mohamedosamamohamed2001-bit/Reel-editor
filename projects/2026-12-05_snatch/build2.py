"""OSM SNATCH v2 (Coach Osama 2026-12-05): the reference (ref/bar_snatch.mp4, "Power snatch: 8 steps to perfect technique") rebuilt as a
blueprint in 9:16, element by element, with his FRONT + SIDE footage only and OSM colours (Core Blue replaces the neon green/yellow).
Titled "SNATCH" only (his request: no power / deep claim), movement untouched (crop, uniform scale and time only).

Reference structure kept: 8-step left timeline (1 SETUP, 2 STARTING POSITION, 3 1st PULL, 4 2nd PULL, 5 POWER POSITION,
6 FULL EXTENSION, 7 TURNOVER, 8 CATCH), one cue per shot with its headline on top (same cue wording as the reference), body
graphics (joint rings + lines, text along the arm, foot outlines, arrows, vertical extension line, contact ring), view-angle
indicator (0° front / 90° side; he has no 45° camera), brand line bottom-left, hard cuts, full-speed replays, OSM outro.
Joint positions measured by hand on each key frame (analysis/kf_*.jpg grids, 1080x1920 coordinates); graphics only on frozen
frames or where the joints don't move (feet), so nothing drifts off his body.

    .venv/bin/python -I projects/2026-12-05_snatch/build2.py
"""
import json, os, subprocess, sys
from pathlib import Path
from PIL import Image

P = Path(__file__).resolve().parent
ROOT = P.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(P))
import render_edit as R  # noqa: E402
import build as B        # noqa: E402  (seg(), HDR/GFX constants)

FPS = 30
STEPS = [{"name": "Setup", "icon": "gear"}, {"name": "Starting|Position", "icon": "gear"}, {"name": "1st Pull", "icon": "up"},
         {"name": "2nd Pull", "icon": "up"}, {"name": "Power|Position", "icon": "flame"}, {"name": "Full|Extension", "icon": "chev"},
         {"name": "Turnover", "icon": "rot"}, {"name": "Catch", "icon": "lock"}]
W_ = lambda s: [s, False]      # white headline line
A_ = lambda s: [s, True]       # accent headline line
LIMB = lambda p, text=None: {"t": "limb", "p": p, "text": text}
# (src, source start, output s, opts) ; opts: step (0-7), head, view, g (graphics), speed / freeze, flash
SHOTS = [
    ("front", 0.30, 3.2, dict(speed=0.375, step=0, view=0, head=[A_("Feet shoulders width")],
                               g=[{"t": "dot", "x": 460, "y": 1452}, {"t": "dot", "x": 680, "y": 1452},
                                  {"t": "arrow", "x": 420, "y": 1530, "ang": 180, "len": 80}, {"t": "arrow", "x": 720, "y": 1530, "ang": 0, "len": 80}])),
    ("front", 7.95, 3.6, dict(freeze=True, step=1, view=0, head=[W_("Knees & toes"), A_("one direction")], flash=True,
                               g=[{"t": "dot", "x": 370, "y": 1280}, {"t": "dot", "x": 730, "y": 1280},
                                  {"t": "arrow", "x": 370, "y": 1280, "ang": 125, "len": 110}, {"t": "arrow", "x": 730, "y": 1280, "ang": 55, "len": 110},
                                  {"t": "dot", "x": 440, "y": 1488}, {"t": "dot", "x": 690, "y": 1488},
                                  {"t": "tag", "x": 540, "y": 1240, "text": "KNEES", "anchor": "middle"}])),
    ("front", 7.95, 3.6, dict(freeze=True, step=1, view=0, head=[W_("Arms straight"), A_("& relaxed")],
                               g=[LIMB([[410, 1000], [296, 1196], [222, 1342]], "ARM RELAXED"), LIMB([[760, 1000], [870, 1196], [930, 1342]], "ARM RELAXED")])),
    ("side", 0.92, 3.2, dict(freeze=True, step=1, view=90, head=[A_("Back tight")], flash=True,
                              g=[{"t": "dash", "p": [[560, 1010], [640, 1010], [720, 1060], [790, 1150], [820, 1220]]},
                                 {"t": "dot", "x": 570, "y": 1040}, {"t": "dot", "x": 790, "y": 1215}])),
    ("side", 0.92, 3.2, dict(freeze=True, step=1, view=90, head=[W_("Shoulders"), A_("over bar")],
                              g=[{"t": "vline", "x0": 566, "y0": 1040, "x1": 548, "y1": 1540, "dots": [[566, 1040], [548, 1540]]},
                                 {"t": "tag", "x": 610, "y": 1030, "text": "SHOULDER"}, {"t": "tag", "x": 610, "y": 1550, "text": "BAR"}])),
    ("front", 8.00, 2.0, dict(speed=0.25, step=2, view=0, head=[A_("Full [foot][foot] foot")], flash=True,
                               g=[{"t": "arrow", "x": 452, "y": 1620, "ang": -90, "len": 90}, {"t": "arrow", "x": 672, "y": 1620, "ang": -90, "len": 90}])),
    ("side", 0.95, 1.6, dict(speed=0.23, step=2, view=90, head=[W_("Keep the bar"), A_("as close as possible")])),
    ("front", 8.55, 3.2, dict(freeze=True, step=3, view=0, head=[W_("Arms straight"), A_("& relaxed")], flash=True,
                               g=[LIMB([[332, 842], [252, 1020], [202, 1120]], "ARM RELAXED"), LIMB([[672, 842], [782, 1002], [920, 1120]], "ARM RELAXED")])),
    ("side", 1.48, 2.8, dict(freeze=True, step=4, view=90, head=[A_("Point of contact")], flash=True,
                              g=[{"t": "contact", "x": 590, "y": 1120, "r": 62}, {"t": "tag", "x": 668, "y": 1130, "text": "HIPS"}])),
    ("side", 1.40, 1.1, dict(speed=0.15, step=4, view=90, head=[A_("Explosion")],
                              g=[{"t": "arrow", "x": 600, "y": 1640, "ang": -90, "len": 110}])),
    ("side", 1.56, 3.4, dict(freeze=True, step=5, view=90, head=[A_("Full extension")], flash=True,
                              g=[{"t": "vline", "x0": 622, "y0": 1540, "x1": 588, "y1": 520,
                                  "dots": [[618, 1480], [624, 1300], [642, 1080], [600, 720]]}])),
    ("front", 8.75, 2.8, dict(freeze=True, step=5, view=0, head=[A_("Full extension")],
                               g=[{"t": "vline", "x0": 570, "y0": 1500, "x1": 570, "y1": 400, "dots": [[570, 1450], [570, 940], [570, 600]]}])),
    ("front", 8.85, 2.8, dict(freeze=True, step=6, view=0, head=[A_("Elbows up")], flash=True,
                               g=[{"t": "dot", "x": 300, "y": 660}, {"t": "dot", "x": 840, "y": 660},
                                  {"t": "arrow", "x": 300, "y": 630, "ang": -90, "len": 100}, {"t": "arrow", "x": 840, "y": 630, "ang": -90, "len": 100}])),
    ("front", 8.85, 1.6, dict(speed=0.25, step=6, view=0, head=[A_("Spread feet out")],
                               g=[{"t": "arrow", "x": 330, "y": 1530, "ang": 180, "len": 100}, {"t": "arrow", "x": 770, "y": 1530, "ang": 0, "len": 100}])),
    ("side", 1.70, 1.6, dict(speed=0.22, step=6, view=90, head=[W_("Land on"), A_("full foot")],
                              g=[{"t": "feet", "p": [[810, 1450], [900, 1450]], "s": 0.9}])),
    ("front", 9.40, 3.4, dict(freeze=True, step=7, view=0, head=[A_("Active lockout")], flash=True,
                               g=[LIMB([[520, 822], [330, 740], [222, 572]], "LOCKED"), LIMB([[700, 822], [880, 740], [950, 572]], "LOCKED")])),
    ("side", 2.00, 2.0, dict(speed=0.3, step=7, view=90, head=[W_("Stable"), A_("catch")])),
    ("side", 2.40, 1.8, dict(speed=0.6, step=7, view=90, head=[W_("Stand"), A_("tall")])),
    ("front", 7.90, 3.4, dict(step=7, view=0, flash=True)),                 # full speed, front
    ("side", 0.90, 2.6, dict(step=7, view=90, flash=True)),                 # full speed, side
    ("end", 0, 3.0, {}),
]


def main():
    W = P / "work"; (W / "seg").mkdir(parents=True, exist_ok=True); (P / "renders").mkdir(exist_ok=True)
    starts, k = [], 0
    for s in SHOTS:
        starts.append(k); k += B.fr(s[2])
    total = k; T = total / FPS
    st = lambda i: round(starts[i] / FPS, 4)
    en = lambda i: round((starts[i] + B.fr(SHOTS[i][2])) / FPS, 4)
    cues, flashes, prev = [], [], None
    for i, (src, a, dur, o) in enumerate(SHOTS[:-1]):
        step_at = st(i) if o["step"] != prev else cues[-1]["stepAt"]
        prev = o["step"]
        cues.append({"at": st(i), "end": en(i), "step": o["step"], "stepAt": step_at, "head": o.get("head"), "view": o.get("view"),
                     "g": o.get("g"), "key": f"c{i}"})
        if o.get("flash"):
            flashes.append(st(i))
    spec = {"dur": T, "steps": STEPS, "cues": cues, "flashes": flashes, "end": st(len(SHOTS) - 1)}
    (W / "overlay2_spec.json").write_text(json.dumps(spec))
    ov = W / "ov2"
    subprocess.run(["node", str(P / "render_overlay2.js"), str(W / "overlay2_spec.json"), str(ov)], check=True)
    for f in sorted(ov.glob("f_*.png")):
        with Image.open(f) as im:
            if im.mode == "RGBA":
                continue
            tmp = f.with_suffix(".tmp.png"); im.convert("RGBA").save(tmp)
        os.replace(tmp, f)
    files = [B.seg(i, (s[0], s[1], s[2], {k2: v for k2, v in s[3].items() if k2 in ("speed", "freeze", "z")}), W) for i, s in enumerate(SHOTS)]
    lst = W / "seg/list2.txt"; lst.write_text("".join(f"file '{f}'\n" for f in files))
    base = W / "base2.mkv"
    B.ff(["-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(base)])
    assert B.count_frames(base) == total, (B.count_frames(base), total)
    raw = W / "video2.mp4"
    g = (f"[0:v]settb=1/{FPS},setpts=N[b];[1:v]settb=1/{FPS},setpts=N,{B.GFX}[ov];"
         "[b][ov]overlay=format=yuv420p10:eof_action=repeat,setparams=color_primaries=bt2020:color_trc=arib-std-b67:colorspace=bt2020nc:range=tv[v]")
    B.ff(["-i", str(base), "-reinit_filter", "0", "-framerate", str(FPS), "-i", str(ov / "f_%05d.png"), "-filter_complex", g, "-map", "[v]",
          "-frames:v", str(total), "-r", str(FPS), "-fps_mode", "cfr", "-c:v", "libx265", "-pix_fmt", "yuv420p10le", "-x265-params", B.X265,
          "-tag:v", "hvc1", *B.HDR, str(raw)])
    cue = lambda at, snd, gdb, **kw: {"at": round(at, 4), "sound": snd, "gain_db": gdb, **kw}
    sfx = []
    for i, (src, a, dur, o) in enumerate(SHOTS[:-1]):
        sfx.append(cue(st(i), "whoosh_in", -18) if i else cue(0, "thump", -12, freq=45, dur=0.5))
        if o.get("head"):
            sfx.append(cue(st(i) + 0.05, "click", -15))
        if i and o["step"] != SHOTS[i - 1][3]["step"]:
            sfx.append(cue(st(i), "key", -15))
    i_f, i_s = len(SHOTS) - 3, len(SHOTS) - 2
    sfx += [cue(st(i_f) + (8.62 - 7.90), "impact", -10), cue(st(i_f) + (9.02 - 7.90), "thump", -11, freq=50, dur=0.4),
            cue(st(i_s) + (1.57 - 0.90), "impact", -10), cue(st(i_s) + (2.02 - 0.90), "thump", -11, freq=50, dur=0.4)]
    te = st(len(SHOTS) - 1)
    sfx += [cue(te, "reverse_hit", -12, dur=0.5), cue(te, "boom", -8), cue(te + 0.95, "click", -16)]
    music = {"bpm": 100, "key": "D", "mode": "minor", "style": "trap", "seed": 41, "duration": round(T, 3),
             "sections": [{"type": "intro", "until": round(st(1), 3)}, {"type": "groove", "until": round(st(i_f), 3)},
                          {"type": "drop", "until": round(te, 3)}, {"type": "outro", "until": round(T, 3)}]}
    (W / "music2.json").write_text(json.dumps(music))
    subprocess.run([str(ROOT / ".venv/bin/python"), str(ROOT / "tools/music.py"), str(W / "music2.json"), str(W / "music2.wav")], check=True)
    silent = W / "silence2.wav"
    B.ff(["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", f"{T:.3f}", "-c:a", "pcm_s24le", str(silent)])
    R.build_mix(silent, sfx, T, FPS, W / "mix2.wav", {"path": str(W / "music2.wav"), "gain_db": -11, "voice_dip_db": 0})
    R.master_audio(W / "mix2.wav", P / "renders/osm_snatch_v2.mp4", -14.0, -1.0, video=raw)
    R.build_mix(silent, sfx, T, FPS, W / "mixn2.wav", None)
    R.master_audio(W / "mixn2.wav", P / "renders/osm_snatch_v2_sfx_only.mp4", -16.0, -1.0, video=raw)
    raw.unlink()
    print("output", f"{T:.2f}s", total)


if __name__ == "__main__":
    main()
