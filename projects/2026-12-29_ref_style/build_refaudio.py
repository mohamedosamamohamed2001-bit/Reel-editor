"""Version with the reference reel's audio (his explicit request, 2026-12-29). Picture = work/picture.mp4 from build.py, unchanged.
Song = reference.mp4 audio from 3.42 s (where the screen recording restarts the reel at 0:00), shifted so his crossing
(frame 240, 8.01 s) lands where the reference man crosses (song 8.98 s). No processing of the song: level as recorded,
only a 0.25 s fade at the cut end. His own gym audio and the whoosh are not in this version."""
import subprocess, pathlib
P = pathlib.Path(__file__).resolve().parent
SONG0 = 3.42            # recording time of song 0:00 (end of the silent gap 2.64-3.42 s)
OFFSET = 0.97           # song seconds skipped: 8.98 (reference crossing) - 8.01 (his crossing)
DUR = 614 / (30000 / 1001)
pic, out = P / "work/picture.mp4", P / "renders/OSM_NYE_2027_ref_audio.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(pic), "-ss", f"{SONG0 + OFFSET:.3f}", "-t", f"{DUR:.6f}",
                "-i", str(P / "source/reference.mp4"), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-af", f"aresample=48000,afade=t=out:st={DUR - 0.25:.4f}:d=0.25,apad=whole_dur={DUR:.6f}",
                "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", str(out)], check=True)
print(out)
