"""Trend 5 (Coach Osama 2026-12-15): the "lose 30 kg in 14 days" POV trend.

Reference: a screen recording of another creator's Reel (git-ignored ref/trend.mp4). The Reel is one continuous ~6 s shot
over a Spanish witch chant; it restarts in the recording at 1.51 s (audio) and loops at 7.47 s. The face swap he asked for
was declined (deepfake of another person); he chose two versions:
  v1 "ritual": his own take of the ritual (shot list in shotlist.md). Needs his footage: `build.py v1 SOURCE START`.
  v2 "stare":  IMG_7549 (his take: looking down, then a serious stare). Source starts at 0.1 s so his eyes come up on
               "secretos" (2.4 s), the hardest hit in the chant; one continuous shot like the original, slow push-in, the
               last frame held (with the push continuing) to the end of the music.
Text: his exact line, OSM caption-bar style (overlay.html), waist level, static for the whole Reel like the original.
Audio: the original chant, cut from the recording (internal sync guide; never committed). Two files per version:
  *_WithMusic.mp4 (chant + SFX) and *_VideoOnly.mp4 (silent, he adds the original sound in Instagram with "Use audio").

    .venv/bin/python -I projects/2026-12-15_trend5/build.py v2          # edit.json + work/music.wav + text still
    .venv/bin/python tools/render_edit.py projects/2026-12-15_trend5
    .venv/bin/python -I projects/2026-12-15_trend5/build.py final OSM_POV_Stare
"""
import json, subprocess, sys
from pathlib import Path

P = Path(__file__).resolve().parent
ROOT = P.parents[1]
sys.path.insert(0, str(ROOT / "projects/_c5"))
from common import cue, write_edit  # noqa: E402

FPS = 30
REF_IN, REF_OUT, REEL0 = 1.51, 7.47, 0.08   # chant in the recording, and where that sample sits in Reel time
TEXT_TOP = 1180                              # px: waist level (his face ends ~y 860 in v2)


def run(c):
    print(" ".join(map(str, c))); subprocess.run(list(map(str, c)), check=True)


def music(total):
    (P / "work").mkdir(exist_ok=True)
    run(["ffmpeg", "-v", "error", "-y", "-i", P / "ref/trend.mp4", "-af",
         f"atrim=start={REF_IN}:end={REF_OUT},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
         f"adelay={int(REEL0 * 1000)}:all=1,apad,atrim=end={total:.4f},afade=t=out:st={total - 0.03:.4f}:d=0.03",
         "-c:a", "pcm_s24le", P / "work/music.wav"])


def text_still(total):
    (P / "work/spec_text.json").write_text(json.dumps({"dur": total, "top": TEXT_TOP}))
    run(["node", P / "render_overlay.js", P / "work/spec_text.json", P / "work/text", "--stills", "0"])


def v2():
    a, b = 0.1, 4.7333                       # IMG_7549 is 4.733 s
    n1 = round((b - a) * FPS)                # 139 frames
    n2 = 181 - n1                            # hold to 181 frames = 6.033 s (chant ends 6.04)
    total = (n1 + n2) / FPS
    z_rate = 0.10 / (n1 / FPS)
    clips = [{"src": "take", "in": a, "out": round(a + n1 / FPS, 4), "zoom": [1.0, 1.10], "focusY": 0.35},
             {"src": "take", "in": round(a + (n1 - 1) / FPS, 4), "out": round(a + (n1 - 1) / FPS + n2 / FPS, 4), "freeze": True,
              "zoom": [1.10, round(1.10 + z_rate * n2 / FPS, 4)], "focusY": 0.35}]
    music(total); text_still(total)
    cues = [cue(0.00, "air", -24), cue(2.40, "impact", -15), cue(2.40, "thump", -18), cue(4.82, "thump", -20)]
    write_edit(P, {
        "title": "POV 30 kg in 14 days (stare)", "fps": FPS, "width": 1080, "height": 1920,
        "media": {"take": "source/IMG_7549.MOV"},
        "plates": {"grade": "auto", "sharpen": "cas=strength=0.2"}, "clips": clips, "overlays": [],
        "sfx": {"cues": cues}, "voiceTrack": "work/music.wav",
    })
    print(f"v2: {n1}+{n2} frames = {total:.3f}s")


def final(name):
    base = P / f"renders/{P.name}.mp4"
    D = P / "renders"
    with_music = D / f"{name}_WithMusic.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", base, "-loop", "1", "-i", P / "work/text/still_0.00.png",
         "-filter_complex", "[0:v][1:v]overlay=shortest=1:format=auto,format=yuv420p[v]", "-map", "[v]", "-map", "0:a",
         "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high", "-color_primaries", "bt709", "-color_trc", "bt709",
         "-colorspace", "bt709", "-movflags", "+faststart", "-c:a", "copy", with_music])
    run(["ffmpeg", "-v", "error", "-y", "-i", with_music, "-map", "0:v", "-c", "copy", "-movflags", "+faststart",
         D / f"{name}_VideoOnly.mp4"])


if __name__ == "__main__":
    {"v2": v2, "final": lambda: final(sys.argv[2])}[sys.argv[1]]()
