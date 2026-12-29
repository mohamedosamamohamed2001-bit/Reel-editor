"""Reference template (Instagram 'Use template', rainy-street reel) applied to Video 1 and Video 2: one continuous shot, the six
captions (exact text, measured positions and frame-exact timings) and the reference soundtrack. No other edit exists in the reference.
    python3 build.py v1|v2      -> renders/OSM_ref_video1.mp4 / OSM_ref_video2.mp4"""
import subprocess, sys, pathlib, json
P = pathlib.Path(__file__).resolve().parent
N = 451                                   # reel length: 15.05 s at 30 fps (recording frames 88 -> 991 at 60 fps)
CAPS = [("P1", 0, 39), ("P2", 50, 74), ("P3", 74, 113), ("P4", 150, 239), ("P5", 244, 321), ("P6", 321, N)]
AUDIO_IN = 1.5238                         # recording time where the reel's sound starts (end of the scrub silence)
TO_HLG = "zscale=tin=iec61966-2-1:pin=bt709:rin=full:t=arib-std-b67:p=bt2020:m=bt2020nc:r=tv:npl=325"
HLG = ["-c:v", "libx265", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p10le", "-tag:v", "hvc1",
       "-x265-params", "log-level=error:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited",
       "-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc", "-color_range", "tv"]
SDR = ["-c:v", "libx264", "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p", "-color_primaries", "bt709",
       "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"]
VIDEOS = {
    # video1: already a 1080x1920 30 fps SDR export; its old burned-in captions are erased first (tools/erase_v1.py)
    "v1": dict(src=P / "work/video1_clean.mov", hdr=False, pick="setpts=N/30/TB", out="OSM_ref_video1.mp4", caps="design/v1"),
    # video2: iPhone HLG 120 fps (real time): every 4th frame -> 30 fps, colours untouched, delivered in HLG
    "v2": dict(src=P / "source/video2.mov", hdr=True, pick="select='not(mod(n\\,4))',setpts=N/30/TB", out="OSM_ref_video2.mp4", caps="design/v2"),
}

def main(key):
    v = VIDEOS[key]; ins = ["-i", str(v["src"])]; fc = [f"[0:v]{v['pick']},format={'yuv420p10le' if v['hdr'] else 'yuv420p'}[b0]"]
    last = "b0"
    for i, (k, a, b) in enumerate(CAPS):
        ins += ["-loop", "1", "-framerate", "30", "-t", f"{N/30:.4f}", "-i", str(P / v["caps"] / f"{k}.png")]
        j = i + 1
        if v["hdr"]:
            fc.append(f"[{j}:v]format=rgba,split[c{j}][a{j}];[a{j}]alphaextract,format=gray10le[al{j}];"
                      f"[c{j}]format=gbrpf32le,{TO_HLG},format=yuv444p10le[cy{j}];[cy{j}][al{j}]alphamerge,format=yuva444p10le[o{j}]")
            fmt = "yuv444p10"
        else:
            fc.append(f"[{j}:v]format=rgba[o{j}]"); fmt = "yuv420"
        fc.append(f"[{last}][o{j}]overlay=0:0:format={fmt}:eof_action=pass:enable='between(n\\,{a}\\,{b-1})'[b{j}]"); last = f"b{j}"
    fc.append(f"[{last}]format={'yuv420p10le' if v['hdr'] else 'yuv420p'}[out]")
    pic = P / f"work/{key}_picture.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[out]", "-frames:v", str(N),
                    *(HLG if v["hdr"] else SDR), "-r", "30", str(pic)], check=True)
    out = P / "renders" / v["out"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(pic), "-ss", f"{AUDIO_IN:.4f}", "-t", f"{N/30:.6f}", "-i", str(P / "source/reference.mp4"),
                    "-map", "0:v", "-map", "1:a", "-c", "copy", "-movflags", "+faststart", str(out)], check=True)
    print(out)

main(sys.argv[1])
