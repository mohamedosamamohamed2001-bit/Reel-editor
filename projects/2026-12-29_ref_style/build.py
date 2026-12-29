"""New Year's Eve template (reference: Instagram '2026 | 2027' trend) on IMG_6765, native HLG, his audio untouched + one whoosh.
Run: python3 build.py   ->  renders/OSM_NYE_2027.mp4"""
import subprocess, sys, json, pathlib
import numpy as np
P = pathlib.Path(__file__).resolve().parent; ROOT = P.parents[1]
sys.path.insert(0, str(ROOT / "tools")); import sfx
SRC = P / "source/IMG_6765.MOV"; W = P / "work"; R = P / "renders"; W.mkdir(exist_ok=True); R.mkdir(exist_ok=True)
FPS = 30000 / 1001
CROSS = 240            # first frame with his body centre past the centre line (8.01 s), measured frame by frame (226-290)
WHOOSH_DB = -21.0      # whoosh peak, dBFS (his ambient audio is about -33 LUFS; the whoosh sits just above it)
X265 = ["-c:v", "libx265", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p10le", "-tag:v", "hvc1",
        "-x265-params", "log-level=error:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited",
        "-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc", "-color_range", "tv"]
TO_HLG = "zscale=tin=iec61966-2-1:pin=bt709:rin=full:t=arib-std-b67:p=bt2020:m=bt2020nc:r=tv:npl=325"

def run(*a): subprocess.run(list(a), check=True)

def main():
    run("node", str(P / "design/ovl.js"), str(P / "design/overlay.html"), str(W))
    n = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                            "stream=nb_read_frames", "-of", "csv=p=0", str(SRC)], capture_output=True, text=True).stdout.strip().strip(","))
    def ov(i, tag):
        return (f"[{i}:v]format=rgba,split[c{tag}][a{tag}];[a{tag}]alphaextract,format=gray10le[al{tag}];"
                f"[c{tag}]format=gbrpf32le,{TO_HLG},format=yuv444p10le[cy{tag}];[cy{tag}][al{tag}]alphamerge,format=yuva444p10le,"
                f"loop=loop={n}:size=1:start=0,setpts=N/({FPS})/TB[o{tag}];")
    fc = (ov(1, "b") + ov(2, "a") +
          "[0:v]setpts=N/(%s)/TB,format=yuv420p10le[v0];" % FPS +
          f"[v0][ob]overlay=0:0:format=yuv444p10:enable='lt(t\\,{(CROSS-0.5)/FPS:.5f})'[v1];"
          f"[v1][oa]overlay=0:0:format=yuv444p10:enable='gte(t\\,{(CROSS-0.5)/FPS:.5f})',format=yuv420p10le[out]")
    pic = W / "picture.mp4"
    run("ffmpeg", "-v", "error", "-y", "-i", str(SRC), "-i", str(W / "ovl_before.png"), "-i", str(W / "ovl_after.png"),
        "-filter_complex", fc, "-map", "[out]", "-frames:v", str(n), *X265, "-r", "30000/1001", str(pic))
    # audio: his original AAC track decoded untouched; one whoosh whose hit lands on the crossing frame
    orig = W / "orig.wav"
    run("ffmpeg", "-v", "error", "-y", "-i", str(SRC), "-map", "0:2", "-c:a", "pcm_f32le", str(orig))
    s, hit = sfx.whoosh_in(0.62)
    s = s / np.max(np.abs(s)) * 10 ** (WHOOSH_DB / 20)
    start = CROSS / FPS - hit / sfx.SR
    wh = W / "whoosh.wav"; sfx.write_wav(wh, s)
    mix = W / "mix.wav"
    run("ffmpeg", "-v", "error", "-y", "-i", str(orig), "-i", str(wh), "-filter_complex",
        f"[1:a]adelay={start*1000:.1f}|{start*1000:.1f}[w];[0:a][w]amix=inputs=2:normalize=0:duration=first,apad=whole_dur={n/FPS:.6f}[m]",
        "-map", "[m]", "-c:a", "pcm_f32le", str(mix))
    out = R / "OSM_NYE_2027.mp4"
    run("ffmpeg", "-v", "error", "-y", "-i", str(pic), "-i", str(mix), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
        "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", str(out))
    json.dump({"frames": n, "cross_frame": CROSS, "whoosh_start_s": start}, open(W / "build.json", "w"), indent=1)
    print(out)

if __name__ == "__main__":
    main()
