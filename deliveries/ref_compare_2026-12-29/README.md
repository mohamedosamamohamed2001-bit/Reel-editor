# Reference-template edits for comparison (2026-12-29)

Reference ("References .mp4"): an Instagram "Use template" reel, ONE continuous shot (no cuts, no transitions, no effects, no SFX),
someone else's Egyptian-Arabic voice-over on music, and six bilingual captions that switch with hard cuts at fixed positions:

| # | reel time (s) | Arabic | English |
|---|---|---|---|
| 1 | 0.00-1.30 | وأنا مش عارف أنا عديت | And I don't know how I got through |
| 2 | 1.67-2.47 | بكل ده إزاي | all of this. |
| 3 | 2.47-3.77 | بس اللي متأكد منه | But what I am certain of |
| 4 | 5.00-7.97 | إن ربنا هو اللي كان بيقوّيني وقتها | is that Allah was the One giving me |
| 5 | 8.13-10.70 | والحمد لله على كل حاجة | And praise be to Allah for everything. |
| 6 | 10.70-15.03 | وأملي فيه كبير إنه هيعوضني | I have great hope that He will make it / up to me. |

Reel length 15.03 s (451 frames at 30 fps). Caption frames measured on every frame of the screen recording; ink boxes measured and
mapped to 1080x1920 (the reel fills the phone screen). Fonts: Amiri (Arabic) and EB Garamond 500 (English), both OFL,
off-white rgb(246,246,246), no shadow / box (as in the reference).
Audio: the reference's own AAC stream copied bit-for-bit from the moment the reel starts (no re-encode, no level change;
its peak of +0.2 dBFS is in the reference file itself).

- OSM_ref_video2.mp4: Video 2 (IMG_6756), first 15.03 s, 120 fps -> 30 fps (every 4th frame), HLG colours untouched (HEVC 10-bit).
  v2 (his feedback "the text doesn't show with the lighting, and keep it off my face"): same captions, fonts, sizes, line spacing
  and timings, moved below his chin (block top y 1290; checked on every 2nd frame with YuNet: no overlap, min gap 114 px) on a
  solid Night box (#0A0F16, 70 %, hard edges, no blur) so they read on his light shirt and the bright windows.
- OSM_ref_video1.mp4: Video 1, first 15.03 s, SDR as delivered (no colour change). No clean original exists, so the old
  burned-in English captions were erased with tools/erase_v1b.py (pixels taken from the nearest frame where that spot is clean,
  drift-aligned, motion-compensated over his body; 29.5 % of text pixels inpainted). Sky/fence come out clean; small smears remain
  near his arms/dumbbells on some frames. Same captions/box/timings/audio as video 2, at the reference positions
  (P2/P3 moved 48 px down: his chin reaches them at frame 72); face check: no overlap, min gap 47 px.

## Covers (2026-12-31, tools/make_cover.py, template motion/cover/cover.html)
Headline from the reel's own caption "والحمد لله على كل حاجة", sub-line from caption 4 ("ربنا هو اللي كان بيقوّيني"), chip 2026.
- OSM_ref_video1_cover: frame at 12.5 s of the erased video 1 (hands on hips, facing camera); fade starts higher (760) so the
  small eraser smears on the shorts sit under the solid fade. cover_v1.json.
- OSM_ref_video2_cover: frame at 13.5 s of IMG_6756 (looking at camera), HLG -> SDR for the still only. cover_v2.json.
Automatic checks: no fails on either (size, grid crop, head column, chip #56A0FB, upscale <= 1.6x); check sheets looked at.
