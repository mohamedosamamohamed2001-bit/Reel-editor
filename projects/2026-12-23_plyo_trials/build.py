"""Two Trial-Reel versions of the posted Plyometrics Reel (Coach Osama 2026-12-23).

source/posted.mov = the Reel as he posted it: his own fall hook ("آه", frames 0-43) + the 2026-12-19 voice-over edit.
Each version keeps his hook (those 44 frames, picture and sound, untouched) and his voice-over untouched, and re-edits
everything after the hook from the ORIGINAL footage (2026-12-19_recreate/source/vid2.mov), so it is a different edit:
  A: numbered exercise labels (01 ... 12), punch-in framing on alternate shots, a new music bed, SAVE as the CTA accent.
  B: longer caption groups (two short groups merged), punch-ins on the other shots, another music bed.
Colours: LOCKED COLOUR RULE. His HLG/BT.2020 footage stays HLG (no tone-map, no grade); graphics are converted INTO HLG
(npl 325) as in tools/hdr_master.py. Written as HEVC 10-bit hvc1 HLG, audio -14 LUFS / -1 dBTP.

    .venv/bin/python -I projects/2026-12-23_plyo_trials/build.py A B
"""
import json, re, subprocess, sys
from pathlib import Path

P = Path(__file__).resolve().parent
ROOT = P.parents[1]
REC = ROOT / "projects/2026-12-19_recreate"
sys.path.insert(0, str(REC))
import build_vo as V  # noqa: E402
B, RE = V.B, V.RE
FPS, HOOK = 30, 44                       # posted.mov: the fall hook is frames 0-43, the old edit starts on frame 44
POSTED = P / "source/posted.mov"
VID = REC / "source/vid2.mov"
X265 = ["-c:v", "libx265", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p10le", "-tag:v", "hvc1",
        "-x265-params", "log-level=error:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited",
        "-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc", "-color_range", "tv"]
TO_HLG = "zscale=tin=iec61966-2-1:pin=bt709:rin=full:t=arib-std-b67:p=bt2020:m=bt2020nc:r=tv:npl=325"

VARIANTS = {
    "A": dict(number=True, merge=False, parity=0, zoom=1.12, fy=0.55,
              music={"seed": 23, "key": "A", "style": "drive", "progression": [0, 3, -2, -4]},
              cta='<span class="k">SAVE</span> &amp; FOLLOW FOR MORE'),
    "B": dict(number=False, merge=True, parity=1, zoom=1.15, fy=0.52,
              music={"seed": 41, "key": "D", "style": "drive", "progression": [0, -2, -4, 3]},
              cta='SAVE &amp; <span class="k">FOLLOW</span> FOR MORE'),
}


def merged(caps, end):
    """two short neighbouring groups -> one (his words unchanged, only grouped differently)"""
    out, i = [], 0
    while i < len(caps):
        t, txt = caps[i]
        if i + 1 < len(caps):
            nxt = caps[i + 2][0] if i + 2 < len(caps) else end
            both = f"{txt} {caps[i + 1][1]}"
            if nxt - t <= 1.25 and len(both) <= 19:
                out.append((t, both)); i += 2; continue
        out.append((t, txt)); i += 1
    return out


def run(name):
    cfg = VARIANTS[name]
    W = P / "work" / name
    W.mkdir(parents=True, exist_ok=True)
    V.W = W
    V.MUSIC = dict(V.MUSIC, **cfg["music"])
    V.CAPS = merged(V.CAPS, V.CAP_END) if cfg["merge"] else list(V.CAPS)
    body = [s for s in B.SHOTS if 9.35 <= s[0] < 34.783 and s[3] == 1.0 and s[0] not in V.REFRAME]   # exercise shots only
    V.REFRAME = dict(V.REFRAME)
    for i, s in enumerate(body):
        if i % 2 == cfg["parity"]:
            V.REFRAME[s[0]] = (cfg["zoom"], 0.5, cfg["fy"])

    OP, TS, runs, frames, starts = V.plan()
    st, kcta = V.states(OP, TS, runs)
    if cfg["number"]:
        order = []
        for s in st:
            if s["lab"] and s["lab"] not in order:
                order.append(s["lab"])
        for s in st:
            if s["lab"]:
                s["lab"] = f"{order.index(s['lab']) + 1:02d}  {s['lab']}"
    N = len(st)
    T = dict(B.TEXT)
    T.update({"title2bA": "STRONG &", "title2bB": "FAST", "cta1html": cfg["cta"]})
    spec = {"frames": N, "fps": FPS, "text": T, "states": st, "capY": V.CAP_Y,
            "labelTexts": sorted({s["lab"] for s in st if s["lab"]})}
    (W / "overlay.json").write_text(json.dumps(spec, ensure_ascii=False))
    subprocess.run(["node", str(REC / "overlay/render.js"), str(W / "overlay.json"), str(W / "ovl"), "overlay_vo.html"], check=True)

    # picture: his HLG frames trimmed/cropped in 10 bit (no conversion), graphics converted INTO HLG
    plates = W / "plates.nut"
    parts = []
    for i, (sh, n) in enumerate(runs if not plates.exists() else []):        # one shot at a time (a 45-way split of the 10-bit file ran out of memory)
        a, _, src, z, fx, fy = B.SHOTS[sh]
        z, fx, fy = V.REFRAME.get(a, (z, fx, fy))
        sf = int(round(src * FPS))
        vf = f"trim=start={(sf - 0.5) / FPS:.6f}:end={(sf + n - 0.5) / FPS:.6f},setpts=PTS-STARTPTS"
        if z != 1.0:
            cw, ch = 1080 / z, 1920 / z
            x, y = min(max(fx * 1080 - cw / 2, 0), 1080 - cw), min(max(fy * 1920 - ch / 2, 0), 1920 - ch)
            vf += f",crop={cw:.2f}:{ch:.2f}:{x:.2f}:{y:.2f},scale=1080:1920:flags=lanczos+accurate_rnd+full_chroma_int"
        part = W / f"shot{i:02d}.nut"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, sf / FPS - 1):.3f}", "-copyts", "-i", str(VID), "-an",
                        "-vf", vf + ",setsar=1,format=yuv420p10le", "-frames:v", str(n), "-c:v", "ffv1", "-level", "3",
                        str(part)], check=True)
        got = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries",
                                  "stream=nb_read_frames", "-of", "csv=p=0", str(part)], capture_output=True, text=True).stdout)
        assert got == n, (i, got, n)
        parts.append(part)
    lst = "".join(f"[{i}:v]" for i in range(len(parts)))
    ins = [x for pt in parts for x in ("-i", str(pt))]
    if parts:
      subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", f"{lst}concat=n={len(parts)}:v=1:a=0,setpts=N/30/TB[v]",
                    "-map", "[v]", "-c:v", "ffv1", "-level", "3", str(plates)], check=True)
    for pt in parts:
        pt.unlink()
    fc = "[0:v]setpts=N/30/TB[pic]"
    rgb_in = "zscale=min=bt2020nc:rin=tv:tin=arib-std-b67:pin=bt2020:m=bt2020nc:t=arib-std-b67:p=bt2020:r=full,format=gbrpf32le"
    rgb_out = "zscale=m=bt2020nc:r=tv:t=arib-std-b67:p=bt2020,format=yuv420p10le"
    # wordmark under the opening / closing message: lighten blend (as in the posted edit), enabled on those frames only
    # (no split of the picture: a 3-way split buffered the whole 10-bit video and ran out of memory)
    fc += (";\n[pic]" + rgb_in + "[ra];"
           f"[2:v]scale=300:-1:flags=lanczos,format=gbrpf32le,{TO_HLG.replace('m=bt2020nc:r=tv', 'r=full')},format=gbrpf32le,"
           f"pad=1080:1920:390:1052:black,loop=loop={N}:size=1:start=0,setpts=N/30/TB[la];"
           f"[ra][la]blend=all_mode=lighten:shortest=1:enable='lt(n\\,{OP})+gte(n\\,{kcta})'," + rgb_out + "[pic2];"
           "[1:v]format=rgba,split[c][a];[a]alphaextract,format=gray10le[al];"
           f"[c]format=gbrpf32le,{TO_HLG},format=yuv444p10le[cy];[cy][al]alphamerge,format=yuva444p10le[ov];"
           "[pic2][ov]overlay=0:0:format=yuv444p10:shortest=1,format=yuv420p10le[body];"
           f"[3:v]trim=end_frame={HOOK},setpts=PTS-STARTPTS,format=yuv420p10le[hook];"
           "[hook][body]concat=n=2:v=1:a=0,setpts=N/30/TB[out]")
    (W / "final.fc").write_text(fc)
    pic = W / "picture.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(plates), "-framerate", "30", "-i", str(W / "ovl/%05d.png"),
                    "-i", str(ROOT / "brand/logo/osm-wordmark-780x264.jpg"), "-i", str(POSTED),
                    "-filter_complex_script", str(W / "final.fc"), "-map", "[out]", "-frames:v", str(HOOK + N), *X265,
                    "-movflags", "+faststart", str(pic)], check=True)

    # sound: his hook sound untouched, then his voice-over + the new bed + SFX
    body_mix = V.audio(runs, kcta)
    hook = W / "hook.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(POSTED), "-vn", "-af",
                    f"aresample=48000,aformat=channel_layouts=stereo,atrim=end={HOOK / FPS:.6f},afade=t=out:st={HOOK / FPS - 0.008:.6f}:d=0.008",
                    "-c:a", "pcm_s24le", str(hook)], check=True)
    # the hook keeps its own level relative to the body: bring it to the body's voice level (-14 before the master)
    hi, _ = RE.measure(hook)
    mix = W / "mix.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(hook), "-i", str(body_mix), "-filter_complex",
                    "[1:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.008[b];[0:a][b]concat=n=2:v=0:a=1[a]",
                    "-map", "[a]", "-c:a", "pcm_s24le", str(mix)], check=True)
    out = P / f"renders/OSM_plyometrics_trial_{name}.mp4"
    out.parent.mkdir(exist_ok=True)
    RE.master_audio(mix, out, -14.0, -1.0, video=pic)
    print("wrote", out, f"{HOOK + N} frames; hook {hi:.1f} LUFS")


if __name__ == "__main__":
    for n in sys.argv[1:] or ["A", "B"]:
        run(n)
