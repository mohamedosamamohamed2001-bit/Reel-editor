# Face-swap trial, 3 s (Coach Osama approved 2026-12-30, trend videos only)
- Tool: projects/2026-12-30_dog_trend/tools/faceswap.py (YuNet + ArcFace w600k_r50 + inswapper_128, CPU onnxruntime).
- His identity = mean of 30 face embeddings from his own earlier videos (presenter, snatch, vlog, recreate, trend4, ref2 video2).
- Source: the dog-trend reference, 5.0-8.0 s, the driver's face replaced. 180 frames, 5.5 min on 4 CPUs (~55 min for 30 s).
- Models: InsightFace buffalo_l v0.7 + inswapper_128 (NON-COMMERCIAL licence). Body/hands/car = the other creator's video.

## v3 (after "مش حلو، طوّر الموضوع")
- 1080 wide (Lanczos 1.84x before the swap), landmark-shaped mask (2d106det) instead of a rectangle, LAB colour match to the scene,
  GFPGAN 1.4 restore (80 %), keypoint smoothing, face tracking + score >= 0.75 (v1 swapped a beard onto a jacket fold on some frames).
- Identity similarity to him (ArcFace): v1 0.05-0.25 -> v3 mean 0.68, min 0.57, 180/180 frames. 12 min for 3 s on 4 CPUs.
- Still visible: a beard edge along the jaw, expression/teeth are the other man's, sunglasses become clear frames.
