"""After-voice-over version (Coach Osama 2026-12-19): his recorded voice-over ("After voice over", source/after_vo.mov,
recorded over the first 43.6 s edit and with two short pieces of picture removed by him) edited exactly like the reference
(Vid 1), with every element in the OSM brand.

Timeline
- His voice is the spine, untouched: it starts at 0.733 s, as the reference voice-over starts over the opening shots.
- Opening 0-1.383 s = the reference opening (three quick pogo shots under the closing message), as in the 45 s edit.
- Picture under his voice = his own after-voice-over cut (measured frame by frame against the first edit:
  frames 0-594 = edit frames +0, 595-807 = +13, 808-1279 = +28), so every label still lands on the word he says.
  The 0.66 s the opening adds before the title is taken out of the three shots after the title (7+7+6 frames).
  A removed piece inside a shot shortens that shot at its end (no 2-3 frame fragments).
- Footage: from the ORIGINAL file (source/vid2.mov) with only the HLG -> BT.709 conversion (no grade, no filter);
  his re-export (which changed brightness) is used for its sound only.

Brand pass (every element): Text White #E5EBF1 + Core Blue #56A0FB only.
- Title, labels and closing message: Inter Black 900 Italic CAPS, tracking -2%, with the short Core Blue bar under the
  title/labels (brand title style); one Core Blue accent per screen ("STRONG & FAST", "FOLLOW").
- Captions: his exact Egyptian words, word-group by word-group like the reference, in the locked OSM caption bar
  (#56A0FB, white IBM Plex Sans Arabic 700, English terms in Inter). No shadows, no glows, no blur.
- Wordmark with the closing message (lighten blend, logo pixels unchanged).
Sound: his voice + an original OSM music bed (tools/music.py, soft, ducked under the voice, like the reference's bed)
+ soft synthesised thumps on the exercise changes (tools/sfx.py). Nothing from the reference's audio is used.

    python3 projects/2026-12-19_recreate/build_vo.py
"""
import json, subprocess, sys
from pathlib import Path

P = Path(__file__).resolve().parent
sys.path.insert(0, str(P))
import build as B  # noqa: E402

ROOT, W, FPS = B.ROOT, B.W, B.FPS
sys.path.insert(0, str(ROOT / "tools"))
import render_edit as RE  # noqa: E402

OUT = P / "renders/OSM_plyometrics_voiceover.mp4"
D = 22                      # voice delay in frames (0.733 s; reference voice-over starts at 0.72 s)
AVO_N = 1280                # frames in his after-voice-over file
JUMPS = [(0, 0), (595, 13), (808, 28)]   # (after_vo frame, offset into the first edit's v1 timeline)
V1_AT = 42                  # v1 frame 0 = frame 42 of the 45 s edit (frame-matched)
N = D + AVO_N

LABEL_TEXT = {"Single-leg pogos@33.417": "Single-leg hops"}   # he says "Single-leg hops" on the last one

# his words (Egyptian Arabic as spoken; English training terms stay English), group start = his voice clock (s).
# Times from the word-level transcript (faster-whisper medium + large-v3), text checked against both and the script.
CAPS = [
    (0.00, "لو انت"), (0.44, "بتجري"), (0.74, "ومعملتش"), (1.18, "بلايومتركس"), (1.78, "قبل كده"), (2.24, "ما تبدأش"),
    (2.70, "بالـPogos"), (3.28, "ده اللي"), (3.70, "معظم الناس"), (4.22, "بتعمله"), (4.72, "بس كده"), (5.10, "انت بتبدأ"),
    (5.64, "بالترتيب الغلط"), (6.52, "يلا نبدأ"), (7.14, "من هنا"), (7.48, "أول حاجة"), (8.14, "Heel drops"),
    (8.88, "بعد كده"), (9.26, "Snap downs"), (10.10, "بعد كده"), (10.48, "Single-leg snap downs"), (11.50, "عشان الجري"),
    (12.04, "أصلاً"), (12.38, "رجل واحدة"), (12.90, "في كل خطوة"), (13.52, "وبعد كده"), (13.92, "Depth drops"),
    (14.60, "ركّز فيها دي"), (15.20, "عشان بتحسّن"), (16.08, "الـLanding بتاعك"), (16.84, "لما تيجي"), (17.20, "تلمس الأرض"),
    (18.08, "وبعد كده"), (18.46, "تطلع للـDepth jumps"), (19.76, "ودلوقتي"), (20.22, "تقدر تبدأ"), (20.90, "الـAssisted pogos"),
    (21.98, "ده أنا"), (22.26, "ببدأ بيه"), (22.86, "مع الـClients"), (23.58, "بتوعي"), (23.88, "في الأول"), (24.84, "بعدها"),
    (25.22, "Double-leg"), (26.30, "Single-leg"), (27.28, "Forward and backward"), (28.50, "بعد كده"), (28.90, "رجل ورجل"),
    (29.76, "بعد كده"), (30.26, "Lateral pogos"), (31.16, "في الآخر"), (31.52, "Single-leg hops"), (32.80, "اعمل Save"),
    (33.44, "للفيديو"), (33.92, "وأعمل الـFollow"), (34.60, "لو انت مهتم"), (35.48, "تعرف أكتر"), (36.06, "عن التمرينات"),
    (36.76, "البلايومتركس"), (37.70, "وازاي تحسّن"), (38.32, "سرعتك"), (38.74, "في الملعب"), (39.60, "قولّي في"),
    (40.00, "الـComments"), (40.48, "عايزين نتكلم"), (41.14, "عن إيه"), (41.48, "في الفيديوز"), (42.06, "اللي جاية"),
]
CAP_END = 42.60
T_CTA_VOICE = 32.80          # "اعمل Save": the closing message appears on his words, as in the reference
CAP_Y = int(0.72 * 1920)     # reference caption height (0.70-0.72)

# recap shots that now sit under the closing message (it appears on his "اعمل Save", earlier than in the reference):
# his head dips into the message band on the snap-downs, so these two are framed as landing close-ups (crop only)
REFRAME = {36.150: (1.60, .5, .80), 37.217: (1.70, .5, .84)}

MUSIC = {"bpm": 120, "key": "E", "mode": "minor", "progression": [0, -4, 3, -2], "style": "drive", "seed": 19,
         "sections": [{"type": "break", "bars": 4}, {"type": "intro", "bars": 12}, {"type": "break", "bars": 5},
                      {"type": "outro", "bars": 1}], "duration": round(N / FPS, 3)}
MUSIC_LUFS = -27.0           # bed level before ducking (reference bed sits ~12 dB under its voice)


def off(i):
    return [o for a, o in JUMPS if i >= a][-1]


def plan():
    total, frames = B.timeline()
    starts = [sum(frames[:s]) for s in range(len(frames))]

    def shot_of(r):
        return max(s for s in range(len(starts)) if starts[s] <= r)

    OP = B.of(B.T_OPEN_END)
    TS = B.of(B.T_FADE1)                 # first shot after the title
    HD = B.of(9.350)                     # first label shot (heel drops)
    rmap = lambda k: (k - D) + off(k - D) + V1_AT
    K0 = next(k for k in range(TS, N) if rmap(k) >= HD)
    seq = []
    for k in range(N):
        if k < TS:
            r = k
        elif k < K0:                     # the 0.66 s the opening adds comes out of these shots, evenly
            r = TS + int((k - TS) * (HD - TS) / (K0 - TS))
        else:
            r = rmap(k)
        seq.append(shot_of(min(r, total - 1)))
    # runs of the same shot -> that shot from its own start for the run length
    runs = []
    for s in seq:
        if runs and runs[-1][0] == s:
            runs[-1][1] += 1
        else:
            runs.append([s, 1])
    assert len({s for s, _ in runs}) == len(runs), "a shot came back twice"
    return OP, TS, runs, frames, starts


def states(OP, TS, runs):
    T = B.TEXT
    t1 = T["title1"]; t2n = len(T["title2a"]) + len("STRONG &") + len("FAST")
    l1s, l1d = B.T_LINE1 * FPS, B.R_LINE1 * FPS
    l2s, l2d = B.T_LINE2 * FPS, B.R_LINE2 * FPS
    f0, f1 = B.T_FADE0 * FPS, B.of(B.T_FADE1)
    l1end = l1s + len(t1) * l1d
    lab_of = {}
    for a, b, t in B.LABELS:
        lab_of[a] = LABEL_TEXT.get(f"{t}@{a}", t)
    kcta = D + round(T_CTA_VOICE * FPS)
    caps = [(D + round(t * FPS), txt) for t, txt in CAPS]
    caps_end = []
    for i, (k, txt) in enumerate(caps):
        nxt = caps[i + 1][0] if i + 1 < len(caps) else D + round(CAP_END * FPS)
        caps_end.append((k, min(nxt, k + 36), txt))      # a group stays until the next one (max 1.2 s)
    out, k = [], 0
    for s, n in runs:
        a = B.SHOTS[s][0]
        for _ in range(n):
            n1 = 0 if k < l1s else min(len(t1), int((k - l1s) // l1d) + 1)
            n2 = 0 if k < l2s else min(t2n, int((k - l2s) // l2d) + 1)
            al = 1.0 if k <= f0 else max(0.0, 1 - (k - f0) / (f1 - f0))
            if k < OP or k >= f1:
                n1 = n2 = 0; al = 0.0
            bp = min(1.0, max(0.0, (k - l1end) / 10)); bp = 1 - (1 - bp) ** 3     # bar draws after the title lands
            cap = next((t for k0, k1, t in caps_end if k0 <= k < k1), "")
            out.append({"n1": n1, "n2": n2, "a": round(al, 3), "bar": round(bp, 3), "lab": lab_of.get(a, ""),
                        "cta": k < OP or k >= kcta, "cap": cap})
            k += 1
    return out, kcta


def picture_fc(runs, frames):
    fc = [f"[0:v]split={len(runs)}" + "".join(f"[s{i}]" for i in range(len(runs)))]
    for i, (s, n) in enumerate(runs):
        a, b, src, z, fx, fy = B.SHOTS[s]
        z, fx, fy = REFRAME.get(a, (z, fx, fy))
        assert n <= frames[s]
        sf = int(round(src * FPS))
        chain = f"[s{i}]trim=start_frame={sf}:end_frame={sf + n},setpts=PTS-STARTPTS"
        if z != 1.0:
            cw, ch = 1080 / z, 1920 / z
            x, y = min(max(fx * 1080 - cw / 2, 0), 1080 - cw), min(max(fy * 1920 - ch / 2, 0), 1920 - ch)
            chain += f",crop={cw:.2f}:{ch:.2f}:{x:.2f}:{y:.2f},scale=1080:1920:flags=lanczos+accurate_rnd+full_chroma_int"
        fc.append(chain + ",setsar=1,format=yuv420p" + f"[c{i}]")
    fc.append("".join(f"[c{i}]" for i in range(len(runs))) + f"concat=n={len(runs)}:v=1:a=0[pic]")
    return ";\n".join(fc)


def audio(runs, kcta):
    raw = W / "vo_dialogue.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(P / "source/after_vo.mov"), "-vn", "-af",
                    f"aresample=48000,aformat=channel_layouts=stereo,adelay={D * 1000 / FPS:.3f}:all=1,apad,atrim=end={N / FPS:.6f}",
                    "-c:a", "pcm_s24le", str(raw)], check=True)
    i, _ = RE.measure(raw)    # voice to -14 LUFS before the mix, so the bed/SFX levels mean the same as in every reel
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", f"volume={-14 - i:.2f}dB", "-c:a", "pcm_s24le",
                    str(W / "vo_dialogue_n.wav")], check=True)
    spec = W / "vo_music.json"; spec.write_text(json.dumps(MUSIC))
    mus = W / "vo_music.wav"
    subprocess.run([str(ROOT / ".venv/bin/python"), str(ROOT / "tools/music.py"), str(spec), str(mus)], check=True)
    mi, _ = RE.measure(mus)
    # soft thumps on every exercise change (the cut where a new label appears) + the closing message
    cues, k, last = [], 0, None
    for s, n in runs:
        a = B.SHOTS[s][0]
        lab = next((t for a0, b0, t in B.LABELS if a0 == a), None)
        if lab and lab != last:
            cues.append({"at": k / FPS, "sound": "thump", "gain_db": -20})
        last = lab or last
        k += n
    cues.append({"at": kcta / FPS, "sound": "thump", "gain_db": -18})
    mixed = W / "vo_mix.wav"
    placed = RE.build_mix(W / "vo_dialogue_n.wav", cues, N / FPS, FPS, mixed,
                          {"path": str(mus), "gain_db": round(MUSIC_LUFS - mi, 2), "duck_ratio": 4})
    print(f"music bed {mi:.1f} LUFS -> {MUSIC_LUFS} before ducking; sfx cues {len(placed)}")
    return mixed


def compose(kcta, OP, fc):
    lg = ("scale=flags=accurate_rnd+full_chroma_int:in_color_matrix=bt709:in_range=tv,format=gbrp[{r}];"
          "[{l}]loop=loop={n}:size=1:start=0,setpts=N/30/TB[{l}l];"
          "[{r}][{l}l]blend=all_mode=lighten:shortest=1,scale=flags=accurate_rnd+full_chroma_int:out_color_matrix=bt709:out_range=tv,format=yuv420p")
    fc += (f";\n[pic]split=3[pa][pb][pc];"
           "[2:v]scale=300:-1:flags=lanczos,format=gbrp,pad=1080:1920:390:1052:black,split[lga][lgc];"
           f"[pa]trim=end_frame={OP},setpts=PTS-STARTPTS," + lg.format(r="ra", l="lga", n=OP) + "[p0];"
           f"[pb]trim=start_frame={OP}:end_frame={kcta},setpts=PTS-STARTPTS[p1];"
           f"[pc]trim=start_frame={kcta},setpts=PTS-STARTPTS," + lg.format(r="rc", l="lgc", n=N - kcta) + "[p2];"
           "[p0][p1][p2]concat=n=3:v=1:a=0[pic2];"
           "[1:v]format=rgba[ov];[pic2][ov]overlay=0:0:format=yuv420:shortest=1,format=yuv420p[out]")
    (W / "vo_final.fc").write_text(fc)
    raw = W / "vo_picture.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(W / "vid2_709.mp4"), "-framerate", "30", "-i", str(W / "ovl_vo/%05d.png"),
                    "-i", str(ROOT / "brand/logo/osm-wordmark-780x264.jpg"), "-filter_complex_script", str(W / "vo_final.fc"),
                    "-map", "[out]", "-frames:v", str(N), "-c:v", "libx264", "-preset", "slow", "-crf", "12", "-profile:v", "high",
                    "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-color_range", "tv", "-movflags", "+faststart", str(raw)], check=True)
    return raw


def main():
    OP, TS, runs, frames, starts = plan()
    st, kcta = states(OP, TS, runs)
    assert len(st) == N
    print(f"{N} frames = {N / FPS:.3f} s, {len(runs)} shots; closing message at {kcta / FPS:.2f} s")
    for s, n in runs:
        print(f"  shot {B.SHOTS[s][0]:6.3f} src {B.SHOTS[s][2]:6.3f}  {n:3d}/{frames[s]:3d} fr")
    T = dict(B.TEXT)
    T.update({"title2bA": "STRONG &", "title2bB": "FAST",
              "cta1html": 'SAVE &amp; <span class="k">FOLLOW</span> FOR MORE'})
    spec = {"frames": N, "fps": FPS, "text": T, "states": st, "capY": CAP_Y,
            "labelTexts": sorted({s["lab"] for s in st if s["lab"]})}
    (W / "overlay_vo.json").write_text(json.dumps(spec, ensure_ascii=False))
    (W / "overlay_vo_open.json").write_text(json.dumps({"open": OP, "cta": kcta, "frames": N}))
    if "--audio-only" not in sys.argv:
        subprocess.run(["node", str(P / "overlay/render.js"), str(W / "overlay_vo.json"), str(W / "ovl_vo"), "overlay_vo.html"], check=True)
        raw = compose(kcta, OP, picture_fc(runs, frames))
    else:
        raw = W / "vo_picture.mp4"
    mixed = audio(runs, kcta)
    RE.master_audio(mixed, OUT, -14.0, -1.0, video=raw)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
