# Face-swap trial, 3 s (Coach Osama approved 2026-12-30, trend videos only)
- Tool: projects/2026-12-30_dog_trend/tools/faceswap.py (YuNet + ArcFace w600k_r50 + inswapper_128, CPU onnxruntime).
- His identity = mean of 30 face embeddings from his own earlier videos (presenter, snatch, vlog, recreate, trend4, ref2 video2).
- Source: the dog-trend reference, 5.0-8.0 s, the driver's face replaced. 180 frames, 5.5 min on 4 CPUs (~55 min for 30 s).
- Models: InsightFace buffalo_l v0.7 + inswapper_128 (NON-COMMERCIAL licence). Body/hands/car = the other creator's video.
