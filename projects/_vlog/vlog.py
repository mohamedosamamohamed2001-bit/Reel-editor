"""OSM VLOG SERIES: master editing template (Coach Osama, Vlog 01, 2026-12-21). Spec: docs/VLOG_SERIES_TEMPLATE.md.

Every episode's build.py only describes its own story (clips, caption phrases, chapters, plan rows). Everything that makes
the episodes one series lives here and in overlay.html: layout, sting, chapter grammar, caption bar, grade policy, sound
vocabulary, music recipe, voice handling, final composite. Change it here only when Coach Osama changes the series.
"""
import json
import math
import os
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "projects/_c5"))
sys.path.insert(0, str(ROOT / "tools"))
from common import Timeline, cue, end_card, end_card_sfx, write_edit, END_DUR  # noqa: E402,F401

FPS = 30
SR = 48000

# ---- layout (px, 1080x1920). Text never in the top/bottom 14 % (269 px), never on/above his head: every block sits
# on the chest / lower body band (selfie chins measured <= ~1100 px), the caption bar under it.
LAYOUT = {"cap": 1530,
          "hookEb": 1200, "hookT": 1285,
          "planEb": 1200, "planRow0": 1280, "planRowGap": 88,
          "chapX": 72, "chapEb": 1230, "chapT": 1305,
          "nextEb": 1215, "nextT": 1300,
          "stEb": 610, "stWord": 770, "stBar": 915, "stNum": 1085, "stLogo": 1300}

STING_DUR = 1.5          # the signature opening: Night card, VLOG letters rise, bar draws, the episode number rolls in
STING_EYEBROW = "OSM · COACH OSAMA"
CHAPTER_DUR = 2.2        # chapter label: "CHAPTER 0N" + title + bar, left aligned, on every chapter cut (with a whip)
TRANSITION = {"type": "whip", "dir": "left"}   # chapter cuts only; everything else is a straight cut

# ---- colour (Coach Osama 2026-12-21, during Vlog 01: "متلعبش في الوان الفيديو، عايز الألوان الأصلية"): his REAL colours.
# The plates carry ONLY the iPhone HLG/BT.2020 -> BT.709 conversion (without it HLG reads dull and yellow): no grade,
# no white balance, no contrast, no saturation. Same chain as the Gym Floor Etiquette series.
NATIVE = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,"
          "tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")


# ---- sound vocabulary (tools/sfx.py), levels in dB as cue gain (voice at -16 LUFS before the master)
def sfx_sting(at):
    return [cue(at, "whoosh_in", -13), cue(at + 0.22, "key", -21), cue(at + 0.62, "impact", -12), cue(at + 0.62, "thump", -16)]


def sfx_chapter(at):
    return [cue(at, "whoosh_in", -17), cue(at + 0.25, "click", -21)]


def sfx_title(at):
    return [cue(at + 0.08, "thump", -15)]


def sfx_row(at):
    return [cue(at, "blip", -21)]


def sfx_ramp(at):
    return [cue(at, "air", -20)]


def sfx_cut(at):           # hard cuts inside a training montage (no voice): on the beat
    return [cue(at, "thump", -13)]


# ---- music: original OSM track (tools/music.py), 120 bpm drive in E minor. Intro under the hook and sting, groove under
# the day, a one-bar build that stops dead, the DROP exactly on the first cut of the training montage, a break under the
# closing words, outro on the end card. Low-passed at 15 kHz: the synth kicks start with a near-instant step that AAC
# turned into +3.5 dB inter-sample overs (Vlog 01 first render).
def music(proj, drop_t, total, seed=21, gain_db=-9):
    bar = 2.0
    pre = max(1, math.floor((drop_t - 3 * bar) / bar))   # groove bars before the build
    spec = {"bpm": 120, "key": "E", "mode": "minor", "progression": [0, -4, 3, -2], "style": "drive", "seed": seed,
            "sections": [{"type": "intro", "bars": 2}, {"type": "groove", "bars": pre}, {"type": "build", "bars": 1, "stop": True},
                         {"type": "drop", "bars": 3}, {"type": "break", "bars": 40}],
            "duration": round(total + 4, 3)}
    out = proj / "work/music"
    out.mkdir(parents=True, exist_ok=True)
    (out / "spec.json").write_text(json.dumps(spec, indent=1))
    raw = out / "raw.wav"
    subprocess.run([str(ROOT / ".venv/bin/python"), str(ROOT / "tools/music.py"), str(out / "spec.json"), str(raw)], check=True,
                   stdout=subprocess.DEVNULL)
    grid = json.loads((out / "raw.grid.json").read_text())
    d0 = grid["drops"][0]
    shift = drop_t - d0                                  # move the track so its drop lands on drop_t exactly
    af = (f"adelay={int(shift * 1000)}|{int(shift * 1000)}" if shift > 0 else f"atrim=start={-shift:.4f},asetpts=PTS-STARTPTS")
    fade_at = total - 0.2
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af",
                    f"{af},lowpass=f=15000:p=2,afade=t=out:st={fade_at:.3f}:d=2.6,apad,atrim=end={total + END_DUR:.3f}", "-ar", str(SR),
                    str(out / "music.wav")], check=True)
    return {"src": "work/music/music.wav", "gain_db": gain_db}, round(d0 + shift, 3)


# ---- his voice: separated stem (his own file already carries a music bed), gated to his speech spans, placed on the
# output timeline clip by clip (picture start frame = round(in*fps), same as the studio), 8 ms fades at real cuts.
def read_wav(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2)


def voice_track(stem, tl, spans, dst):
    x = read_wav(stem)
    gate = np.zeros(len(x), np.float32)
    ramp = int(0.04 * SR)
    for a, b in spans:
        i0, i1 = int(a * SR), int(b * SR)
        gate[i0:i1] = 1
        r = np.linspace(0, 1, ramp, dtype=np.float32)
        k = i0 - max(0, i0 - ramp)
        if k:
            gate[i0 - k:i0] = np.maximum(gate[i0 - k:i0], r[ramp - k:])
        gate[i1:i1 + ramp] = np.maximum(gate[i1:i1 + ramp], r[::-1][:len(gate[i1:i1 + ramp])])
    xs = x * gate[:, None]
    N = round(tl.total() * SR)
    out = np.zeros((N + SR, 2), np.float32)
    fade = int(0.008 * SR)
    for c, s in zip(tl.clips, tl.starts):
        if c.get("speed", 1) != 1 or c.get("freeze"):
            continue
        a = math.floor(c["in"] * FPS + 0.5) / FPS
        n = round(Timeline.frames(c) / FPS * SR)
        seg = xs[int(a * SR):int(a * SR) + n].copy()
        w = np.ones(len(seg), np.float32)
        w[:fade] = np.linspace(0, 1, fade)
        w[-fade:] = np.linspace(1, 0, fade)
        seg *= w[:, None]
        o = round(s / FPS * SR)
        out[o:o + len(seg)] += seg
    out = out[:N]
    # float WAV: his own recording already peaks at 0 dBFS, so no integer clipping here (the master limiter handles it)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", str(dst)],
                   input=out.astype("<f4").tobytes(), check=True)


# ---- graphics layer
def render_overlay(spec_path, out_dir, stills=None):
    cmd = ["node", str(HERE / "render_overlay.js"), str(spec_path), str(out_dir)]
    if stills:
        cmd += ["--stills", ",".join(map(str, stills))]
    subprocess.run(cmd, check=True)


def composite(base, ov_dir, dst):
    # graphics RGB -> YUV with the BT.709 matrix the file is tagged with (the default BT.601 shifted #56A0FB to (77,156,254))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(base), "-framerate", str(FPS), "-i", str(Path(ov_dir) / "f_%05d.png"),
                    "-filter_complex", "[1:v]scale=out_color_matrix=bt709:out_range=tv,format=yuva444p[o];[0:v]format=yuv444p[b];"
                    "[b][o]overlay=eof_action=pass:format=yuv444,format=yuv420p[v]", "-map", "[v]", "-map", "0:a",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high", "-color_primaries", "bt709",
                    "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", "-c:a", "copy", str(dst)], check=True)


# ================= ORIGINAL-MASTER PIPELINE (Coach Osama 2026-12-21, after VLOG 01 v1) =================
# "شيل الموسيقى بتاعتك، عايز الموسيقى بتاعت الفيديو زي ما هي ... والألوان نفس ألوان الفيديو اللي بعته":
#  - picture: HIS pixels, never converted: the iPhone HLG / BT.2020 10-bit HEVC is cut, ramped and zoomed in 10 bit and
#    written back as HLG / BT.2020 10-bit HEVC (hvc1), exactly the format he sent. Only the graphics are converted INTO his
#    format, at the BT.2408 graphics white (HLG 75 %: zscale npl GFX_NPL), so they show as normal white on his phone.
#  - sound: HIS original audio (voice + his own music) cut with the clips, nothing replaced; our SFX on top; level to -14 LUFS.
#  - chapter transition: zoom-settle (1.10 -> 1.0 expo-out in 0.25 s) + whoosh (the studio whip needs the 8-bit compositor).
GFX_NPL = 325
# colour converted by zscale; ALPHA kept apart and full range (zscale's r=tv squeezed alpha to 940/1023 = see-through cards)
TO_HLG_RGB = f"format=gbrpf32le,zscale=tin=iec61966-2-1:pin=bt709:rin=full:t=arib-std-b67:p=bt2020:m=bt2020nc:r=tv:npl={GFX_NPL},format=yuv444p10le"
SDR_TO_HLG = (f"zscale=tin=bt709:min=bt709:pin=bt709:rin=tv:t=arib-std-b67:p=bt2020:m=bt2020nc:r=tv:npl={GFX_NPL},format=yuv420p10le")
X265 = ["-c:v", "libx265", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p10le", "-tag:v", "hvc1",
        "-x265-params", "log-level=error:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited",
        "-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc", "-color_range", "tv"]


def clip_filter(i, c, n, settle, first=None):
    """10-bit picture of one clip: exact frame count n, speed ramp (frame blend), static or pushed zoom, zoom-settle in."""
    f = [f"trim=start_frame={first}"] if first is not None else []
    sp = c.get("speed", 1)
    if sp != 1:
        k = max(2, min(6, round(sp)))
        f += [f"tmix=frames={k}", f"setpts=(PTS-STARTPTS)/{sp}", f"fps={FPS}"]
    else:
        f += ["setpts=PTS-STARTPTS"]
    z = c.get("zoom", 1)
    z0, z1 = (z if isinstance(z, list) else [z, z])
    D = n / FPS
    zexpr = f"({z0}+({z1}-{z0})*min(t/{D:.4f},1))"
    if settle:
        zexpr += "*(1+0.10*pow(2,-10*t/0.25))"
    fx, fy = c.get("focusX", 0.5), c.get("focusY", 0.5)
    if z0 != 1 or z1 != 1 or settle:
        f += [f"scale=w='2*trunc(540*{zexpr})':h='2*trunc(960*{zexpr})':eval=frame:flags=lanczos",
              f"crop=1080:1920:x='(iw-1080)*{fx}':y='(ih-1920)*{fy}'"]
    f += [f"trim=end_frame={n}", "setpts=PTS-STARTPTS", "format=yuv420p10le", "setsar=1", f"settb=1/{FPS * 20}"]
    return f"[{i}:v]" + ",".join(f) + f"[c{i}]"


def render_original(proj, src, tl, settle_idx, ov_dir, sdr_render, dst):
    """Separate steps, each measured frame-exact (one big graph drifted 1 frame; the concat demuxer dropped frames):
    1) the cut picture, 10-bit lossless FFV1; 2) + graphics; 3) end card from the studio render; 4) joined -> HLG HEVC."""
    inputs, chains = [], []
    for i, c in enumerate(tl.clips):
        first = math.floor(c["in"] * FPS + 0.5)
        n = Timeline.frames(c)
        dur = n * c.get("speed", 1) / FPS + 0.5
        # frame-exact by NUMBER (trim=start_frame): an input -ss landed 2 frames early on his iPhone HEVC (measured
        # against the source frame by frame), so each clip decodes from the start of the file up to its end
        inputs += ["-t", f"{first / FPS + dur:.3f}", "-i", str(src)]
        chains.append(clip_filter(i, c, n, i in settle_idx, first))
    k = len(tl.clips)
    N = tl.total_frames()
    chains.append("".join(f"[c{i}]" for i in range(k)) + f"concat=n={k}:v=1:a=0,setpts=N/{FPS}/TB,settb=1/{FPS}[pic]")
    W = Path(proj) / "work"
    cut, lay, end = W / "v2_cut.nut", W / "v2_layered.nut", W / "v2_end.nut"
    ffv1 = ["-c:v", "ffv1", "-level", "3", "-pix_fmt", "yuv420p10le"]
    run = lambda *a: subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)
    run(*inputs, "-filter_complex", ";".join(chains), "-map", "[pic]", "-an", "-fps_mode", "passthrough", *ffv1, cut)
    # graphics over the cut (both streams renumbered from frame 0 at 1/30 s)
    run("-i", cut, "-framerate", FPS, "-i", Path(ov_dir) / "f_%05d.png", "-filter_complex",
        f"[0:v]setpts=N/{FPS}/TB[p];[1:v]format=rgba,setpts=N/{FPS}/TB,split[ovc][ova];[ova]alphaextract[al];[ovc]{TO_HLG_RGB}[ovy];"
        f"[al]format=gray10le[al10];[ovy][al10]alphamerge,format=yuva444p10le[ov];"
        "[p][ov]overlay=eof_action=pass:format=yuv444p10,format=yuv420p10le[v]",
        "-map", "[v]", "-an", "-fps_mode", "passthrough", "-frames:v", N, *ffv1, lay)
    E = round(END_DUR * FPS)   # end card = the studio render's frames N .. N+E, taken by NUMBER
    run("-i", sdr_render, "-vf", f"trim=start_frame={N}:end_frame={N + E},setpts=N/{FPS}/TB,{SDR_TO_HLG},setsar=1",
        "-an", "-fps_mode", "passthrough", *ffv1, end)
    # concat FILTER with every frame renumbered (the concat demuxer + -r 30 dropped 23 frames, measured 1995 of 2090)
    run("-i", lay, "-i", end, "-filter_complex",
        f"[0:v]setpts=N/{FPS}/TB[a];[1:v]setpts=N/{FPS}/TB[b];[a][b]concat=n=2:v=1:a=0,setpts=N/{FPS}/TB,settb=1/{FPS}[v]",
        "-map", "[v]", "-an", "-fps_mode", "passthrough", "-frames:v", N + E, *X265, dst)
    if not os.environ.get("VLOG_KEEP"):
        for f in (cut, lay, end):
            f.unlink()


def original_audio(src, tl, total, dst):
    """His own sound (voice + his music), clip by clip on the output timeline; a ramped clip keeps its sound at normal
    speed from the clip's first frame (no pitch change); 15 ms fades at every cut."""
    x = read_wav(src)
    out = np.zeros((round(total * SR) + SR, 2), np.float32)
    fade = int(0.015 * SR)
    for c, s in zip(tl.clips, tl.starts):
        a = math.floor(c["in"] * FPS + 0.5) / FPS
        n = round(Timeline.frames(c) / FPS * SR)
        seg = x[int(a * SR):int(a * SR) + n].copy()
        w = np.ones(len(seg), np.float32)
        w[:fade] = np.linspace(0, 1, fade)
        w[-fade:] = np.linspace(1, 0, fade)
        seg *= w[:, None]
        o = round(s / FPS * SR)
        out[o:o + len(seg)] += seg
    out = out[:round(total * SR)]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", str(dst)],
                   input=out.astype("<f4").tobytes(), check=True)
