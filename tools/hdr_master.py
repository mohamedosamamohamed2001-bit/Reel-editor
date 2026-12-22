#!/usr/bin/env python3
"""HDR ORIGINAL-COLOUR master of a studio edit (Coach Osama 2026-12-22: "متغيرش الوان الفيديو اللي أنا بعتهولك نهائي").

    .venv/bin/python tools/hdr_master.py projects/<p>        (after the normal render_edit.py render of <p>)

His iPhone footage is HLG / BT.2020 10-bit. Any conversion to SDR (BT.709) changes how his colours look on his phone,
so this master never converts his picture:
  1. plates carry his HLG code values untouched (YUV -> R'G'B' with the BT.2020 matrix, no transfer / gamut / tone
     change, no sharpening). Remotion only frames them (crop, zoom, speed, transitions, shakes) as it does for any edit.
     SDR clips inside the edit (the RULE sting) are converted INTO HLG at the graphics white.
  2. the picture pass (debugLayer "footage") and the graphics pass (debugLayer "alpha": captions + titles + icons on a
     transparent background) are rendered as PNG sequences.
  3. the picture is re-tagged as what it is (HLG / BT.2020, matrix only), the graphics are converted INTO HLG at the
     BT.2408 graphics white (npl 325, same as the VLOG original master) with their alpha kept full range, laid on top;
     the end card comes from the normal render, converted into HLG; written as HLG HEVC 10-bit hvc1 with the normal
     render's mastered audio copied bit for bit.
Output: renders/<p>_HDR.mp4. Intermediates in renders/_hdr/ (deleted unless HDR_KEEP=1).
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STUDIO = ROOT / "studio"
FPS = 30
GFX_NPL = 325
HLG_CARRY = "scale=in_color_matrix=bt2020:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int,format=gbrp"
SDR_INTO_HLG_RGB = ("scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=gbrpf32le,"
                    f"zscale=tin=bt709:pin=bt709:rin=full:t=arib-std-b67:p=bt2020:r=full:npl={GFX_NPL},format=gbrp")
PIC_TAG = "format=gbrpf32le,zscale=tin=arib-std-b67:pin=bt2020:rin=full:t=arib-std-b67:p=bt2020:m=bt2020nc:r=tv,format=yuv444p10le"
GFX_TO_HLG = (f"format=gbrpf32le,zscale=tin=iec61966-2-1:pin=bt709:rin=full:t=arib-std-b67:p=bt2020:m=bt2020nc:r=tv:npl={GFX_NPL},"
              "format=yuv444p10le")
SDR_TO_HLG = f"zscale=tin=bt709:min=bt709:pin=bt709:rin=tv:t=arib-std-b67:p=bt2020:m=bt2020nc:r=tv:npl={GFX_NPL},format=yuv420p10le"
X265 = ["-c:v", "libx265", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p10le", "-tag:v", "hvc1",
        "-x265-params", "log-level=error:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited",
        "-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc", "-color_range", "tv"]


def run(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)


def remotion(props, mode, out_dir):
    p = dict(props)
    p["edit"] = dict(props["edit"], debugLayer=mode)
    pf = out_dir.parent / f"{mode}.json"
    pf.write_text(json.dumps(p, ensure_ascii=False))
    out_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run(["npx", "remotion", "render", "src/index.ts", "ReelEdit", str(out_dir), f"--props={pf}", "--sequence",
                    "--image-format=png", "--concurrency=4", "--log=error", "--muted"], cwd=STUDIO, check=True)
    pf.unlink()


def main():
    proj = Path(sys.argv[1]).resolve()
    name = proj.name
    sdr = proj / "renders" / f"{name}.mp4"
    if not sdr.exists():
        raise SystemExit(f"render the normal version first: {sdr}")
    # 1) a sibling project with the same edit, plates carrying his HLG values (render_edit builds plates + props)
    twin = proj.parent / f"{name}_hdrtwin"
    if twin.exists():
        shutil.rmtree(twin)
    twin.mkdir()
    edit = json.loads((proj / "edit.json").read_text())
    edit["plates"] = {"grade": HLG_CARRY}
    for c in edit["clips"]:
        if str(c.get("src", "")).startswith("sting"):
            c["grade"] = SDR_INTO_HLG_RGB
    (twin / "edit.json").write_text(json.dumps(edit, ensure_ascii=False, indent=1))
    for f in ("project.json",):
        if (proj / f).exists():
            shutil.copy(proj / f, twin / f)
    for d in ("work",):   # words / sfx / music the edit points at by relative path
        if (proj / d).exists() and not (twin / d).exists():
            (twin / d).symlink_to(proj / d)
    subprocess.run([sys.executable, str(ROOT / "tools/render_edit.py"), str(twin), "--props-only"], check=True)
    props = json.loads((twin / "renders/_props.json").read_text())
    e = props["edit"]
    end = next(o for o in e["overlays"] if o["type"] == "endCard")
    N = round(end["at"] * FPS)
    total = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries",
                                "stream=nb_read_frames", "-of", "csv=p=0", str(sdr)], capture_output=True, text=True).stdout)
    W = proj / "renders/_hdr"
    W.mkdir(parents=True, exist_ok=True)
    # 2) picture pass + graphics pass
    pic, gfx = W / "pic", W / "gfx"
    remotion(props, "footage", pic)
    remotion(props, "alpha", gfx)
    first = lambda d: sorted(d.glob("*.png"))[0].name
    pat = lambda d: str(d / (first(d).rsplit("-", 1)[0] + "-%0" + str(len(first(d).rsplit("-", 1)[1].split(".")[0])) + "d.png")) \
        if "-" in first(d) else str(d / "%d.png")
    ffv1 = ["-c:v", "ffv1", "-level", "3", "-pix_fmt", "yuv420p10le"]
    lay, endv = W / "lay.nut", W / "end.nut"
    run("-framerate", FPS, "-start_number", 0, "-i", pat(pic), "-framerate", FPS, "-start_number", 0, "-i", pat(gfx), "-filter_complex",
        f"[0:v]{PIC_TAG},setpts=N/{FPS}/TB[p];[1:v]format=rgba,setpts=N/{FPS}/TB,split[c][a];[a]alphaextract,format=gray10le[al];"
        f"[c]{GFX_TO_HLG}[cy];[cy][al]alphamerge,format=yuva444p10le[ov];[p][ov]overlay=eof_action=pass:format=yuv444p10,"
        "format=yuv420p10le[v]", "-map", "[v]", "-frames:v", N, "-fps_mode", "passthrough", *ffv1, lay)
    run("-i", sdr, "-vf", f"trim=start_frame={N}:end_frame={total},setpts=N/{FPS}/TB,{SDR_TO_HLG},setsar=1", "-an",
        "-fps_mode", "passthrough", *ffv1, endv)
    dst = proj / "renders" / f"{name}_HDR.mp4"
    run("-i", lay, "-i", endv, "-i", sdr, "-filter_complex",
        f"[0:v]setpts=N/{FPS}/TB[a];[1:v]setpts=N/{FPS}/TB[b];[a][b]concat=n=2:v=1:a=0,setpts=N/{FPS}/TB,settb=1/{FPS}[v]",
        "-map", "[v]", "-map", "2:a", "-c:a", "copy", "-fps_mode", "passthrough", "-frames:v", total, *X265,
        "-movflags", "+faststart", dst)
    if not os.environ.get("HDR_KEEP"):
        shutil.rmtree(W)
    shutil.rmtree(twin)
    media = STUDIO / "public/media" / twin.name
    if media.exists():
        shutil.rmtree(media)
    print(f"done {dst} ({total} frames, end card from frame {N})")


if __name__ == "__main__":
    main()
