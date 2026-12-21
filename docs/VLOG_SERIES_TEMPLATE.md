# OSM VLOG SERIES: master editing template

Established with **VLOG 01** (`projects/2026-12-21_vlog01`, Coach Osama 2026-12-21). Every later episode follows this
system so the series reads as one show. Code: `projects/_vlog/vlog.py` (layout, sound, music, voice, composite) and
`projects/_vlog/overlay.html` (all graphics + captions). An episode's `build.py` only describes its story.

## 1. Structure and rhythm
| Beat | What | Rule |
|---|---|---|
| Hook (0 to ~1.7 s) | his first line, on camera, from frame 1 | the strongest stake of the day (VLOG 01: "2 weeks to the competition"); hook title on his chest |
| Signature sting (1.5 s) | Night card: `OSM · COACH OSAMA` eyebrow, **VLOG** letters rise, Core Blue bar draws, the episode number rolls (odometer: one full turn, lands on the number), wordmark | placed on the jump cut after the hook, over his own words (captions stay on top) |
| Day plan | `TODAY · N SESSIONS` + numbered rows on the words that name them | only when he states the plan |
| Chapters | `CHAPTER 0N` + title + bar, left aligned, 2.2 s, with a **zoom-settle** transition (1.10 -> 1.0, 0.25 s) + whoosh | one per time/place change: MORNING, SESSION 1 · …, EVENING, SESSION 2 · …, END OF DAY |
| Story | his narration at 1x, untouched; pauses cut; silent stretches ramped (2–2.5x, "air"); a punch-in (1.12–1.15x) on a jump cut in a selfie | every effect has a reason; straight cuts everywhere else |
| Training montage | hard cuts, thumps on cuts | under his own music |
| Sign-off | his closing words; `COMING SOON · VLOG 0N+1` on "the next vlogs" | then the OSM end card (end photo + "OSM Coach Osama") |
Target length: 60–75 s for a full day.

## 2. Look
- **Colours: EXACTLY his file** (Coach Osama, VLOG 01: "الالوان نفس الوان الفيديو اللي انا بعته"). Delivery = his iPhone HLG /
  BT.2020 10-bit HEVC, cut/ramped/zoomed in 10 bit and written back in the same format (`vlog.render_original`): no conversion,
  no grade, no sharpen. Graphics are converted INTO HLG at the BT.2408 graphics white (75 %). The 8-bit studio render (HLG ->
  BT.709) is only a working preview.
- Palette: Night #0A0F16, Core Blue #56A0FB (one accent per screen + bars), Text White #E5EBF1, Signal Cyan #7DD2EC (eyebrows only).
- Type: titles Inter Black 900 Italic CAPS −2 % + short Core Blue bar drawn after the title lands; numbers Barlow Condensed Bold.
- Motion: rise + fade 10 frames (expo-out), bar draws after landing, fade-out 6 frames. No blur, glow, shadow or haze. Deterministic.
- Captions: the LOCKED bar (#56A0FB, white IBM Plex Sans Arabic 700 66 px / Inter 62 px for English runs), centre y 1530,
  short phrases (his exact words), 0.94 -> 1 scale settle.
- Layout (1080x1920): all text between y 1170 and 1590 (chest / lower body band) on solid Night cards (radius 24, no blur), never in the top/bottom 14 %, never on/above his head.

## 3. Sound
- **His original sound** (voice + the music he put in his file), never replaced (Coach Osama, VLOG 01: "شيل الموسيقى بتاعتك ...
  عايز الموسيقى بتاعت الفيديو زي ما هي"): cut with the clips (15 ms fades), ramped clips keep normal-speed sound, master to −14 LUFS.
  NO OSM music track in the vlogs.
- SFX vocabulary (`vlog.py`): sting = whoosh + key tick + impact/thump on the number; chapter = whoosh + click; hook title = thump;
  plan row = blip; ramp = air; montage cut = thump; next-episode = click; end card = reverse hit + boom + click.

## 4. Content rules
- Competition naming (his brief): the competition is **AlphaX**. On screen write "ALPHAX" or "COMPETITION", never "HYROX" for it.
  HYROX appears only as his own training (plan row / chapter / his spoken words in captions), never as the event.
- Sponsor reads stay as he said them; the store name / code in the captions must be confirmed by him.
- Usual studio rules: no AI people, never alter him, no prices/app payment steps, captions = his exact words, cover with every video.

## 5. New episode checklist
1. `projects/YYYY-MM-DD_vlogNN/`: copy VLOG 01's `build.py`, set `EP`, source sha256.
2. Separate the voice, transcribe (medium + large-v3), map the story and his speech spans.
3. Fill `CLIPS` (chapters, ramps, punch-ins, montage + drop), `SPANS`, `CAPS`, `PLAN`, `HOOK`, `NEXT`.
4. `build.py edit` -> `build.py stills` (look) -> `render_edit` (working preview + end card) -> `build.py overlay`.
5. `build.py original` (delivery: HLG picture + his sound), QA, head check, cover (`tools/make_cover.py`), deliver video + cover.
