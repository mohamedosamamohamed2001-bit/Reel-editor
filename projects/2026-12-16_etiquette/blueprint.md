# Gym Floor Etiquette — series blueprint (Coach Osama 2026-12-16)

3 raw videos (Drive folder 1eB5Yow2NVzOFQcLkomkLp4xyD0dJI6Ka, 8 files, sha256 in `source/sha256.txt`) → 6 edits
(`projects/2026-12-16_etq<1|2|3><A|B>`), built by `build.py`.

| Video | Takes (story order) | Rule |
|---|---|---|
| 1 | one1 hook (he stands by the member on the machine) → one3 skit ("ممكن أبدّل؟" / "معايا مجموعتين بس" / "اتنين؟") → one2 lesson | RULE 01 · SHARE THE MACHINE |
| 2 | two3 hook (hooded member scrolling on the machine) → two2 + two1 lesson | RULE 02 · NO SCROLLING ON THE MACHINE |
| 3 | three2 action (sits, curls, drops the dumbbells on the floor, walks off) + hook → three1 lesson | RULE 03 · RE-RACK YOUR WEIGHTS |

Footage: iPhone HEVC HLG, 1080×1920 after rotation, mostly 120 fps (real slow motion available). 1080×1920 is the
highest resolution the footage supports (no 4K source), so the deliverables are 1080×1920 30 fps.

## Creative direction: "the gym floor is the referee"
The series looks like a sports broadcast of the gym floor: floor-tape lines, a rule number, a referee's call, a replay.
Only Night / white / Core Blue #56A0FB, Barlow Condensed titles, IBM Plex Arabic captions on the locked #56A0FB bar.
No blur/haze/glow behind text; no text on or above his head (head_check on every render).

### Series sting — `motion/pieces/etiquette_rule` (1.8 s)
A rubber gym floor in perspective with floor-tape markings slides toward camera; two tape slashes cut across; "RULE" +
the number spring in with a hard 3D extrusion; the rule is written; "GYM FLOOR ETIQUETTE / آداب الفلور"; one Core Blue tape
band wipes the frame into the next shot. Sound: whip, slam + thump on the number, blip/key on the text, whoosh into the wipe.

### Version A — "FOUL CALL"
His hook line first ("لو انت بتعمل كده في الجيم فانت لازم تبقى عارف آداب الفلور") with a slow push-in and a tracking
ring on the offence → a referee FREEZE-FRAME on the offender (zoom transition, shutter + whistle + impact, camera shake,
"FOUL!" slam with the offence as eyebrow) → RULE sting → skit → lesson.

### Version B — "INSTANT REPLAY"
Cold open on the offence in REAL slow motion from the 120 fps footage (video 3: the whole set as a 3× time-lapse, then
the drop in slow motion with a metal clank) with a broadcast REPLAY badge, a tracking ring and a question title
("IS THIS YOU?" / "SET OR SCROLL?" / "WHO'S PUTTING THESE BACK?") → rewind sound into the RULE sting → his hook line →
skit → lesson.

Everything after the opening is the same edit in A and B, so the test measures the opening only.

### Main edit (shared)
- Skit: punch-ins on each speaker's line, tracking label on the phone ("2 SETS... + SCROLLING"), "2 SETS?" slam.
- Lesson: his voice is continuous (voiceTrack); the picture alternates wide / 1.22× punch-ins on phrase boundaries and
  cuts to the offence (slow-mo phone, dumbbells on the floor) under the matching words; icon tiles (lucide) for each idea,
  titles on the key line, a 2–3 item checklist as the takeaway, end card with "GYM FLOOR ETIQUETTE · RULE 0N".

## Sound design
In-house kit (`tools/sfx.py`, synthesised, no licences) + 4 new gym sounds made for this series: `whistle` (referee pea
whistle), `clank` (dumbbell on steel), `rewind` (tape rewind into a replay), `shutter` (freeze frame). Every cut, title,
icon, label, checklist tick, freeze, shake and the sting has its own cue (43–60 cues per reel), levelled under the voice
(minor 20–24 dB, medium 15–19, major 9–13), sidechain-ducked. Original 120 bpm "drive" track per video (`tools/music.py`),
stop before the sting, drop on the lesson.

## Motion plan (osm-motion-design)
Kinetic hierarchy: sting (3D-extruded number) > FOUL!/question titles (slam / smooth + depth) > icon tiles > labels >
captions. Speed ramps: 0.35–0.42× real slow motion on the offence, 3× time-lapse on the set (video 3B). Camera: slow push
on the hook, settle punch-ins, zoom / whip / flash transitions on the beat changes, shakes on impacts only.

## Colour
`plates.grade: "auto"` (HLG → BT.709 measured per shot; every clip PASS in the preview), CAS 0.25.

## Captions
His exact Egyptian words (ref/*.txt), from three Whisper passes (large-v3 and medium, with and without a dialect prompt).
Words to confirm by ear: in the skit the member's reply after "إيه" (a word Whisper could not read is left out:
caption "إيه؟"); "تمرّن التمرينة اللي بعدها" and "يخبط في الوزن يقع" (video 3).

## Colour — CHANGED (Coach Osama 2026-12-16, after the first render)
"مش عايزك تلعب في الوان الفيديو، عايز الوان الفيديو الحقيقي": no grade. The plates get ONLY the technical HLG → BT.709
conversion (`NATIVE` in build.py) that any SDR player applies to show iPhone HDR footage; no white balance, contrast,
saturation or vibrance change. Covers use the same chain (`frame.grade`).
