# HyperFrames cold-case shorts

Vertical (1080×1920, 30 fps) Under7minutes shorts rendered with HyperFrames (HTML + GSAP, seeked frame by frame).

- `engine/hfcase.py`: the shared engine. It reads the narration timing (`cold-cases/<case>/voice/cues.json`, `out/voice/words.json`) and the score's hit times (`events.json`). It provides the verdict, end card and captions scenes, plus helpers for gears, per-word blur-ins, stamps and shakes.
- `<case>/build.py`: the case's own hook and three exhibits; running `python3 build.py` writes `index.html` and `compositions/*.html`.
- Motion: render-time motion blur (`data-motion-blur="on"`), `expo.out` arrivals, `power3.in` exits, and per-word blur-in titles that land and hold. Each seam is a different transition, caused by something on screen: zoom through an object, a whip, a colour flood, an iris out of a stamp, and a blur swap.
- Render: `npx hyperframes render . -o out/hf_video.mp4 --quality high`, then `u7-uploads/mux6.sh out/hf_video.mp4 assets/mix.wav <case>-hf.mp4` (loudnorm to −14 LUFS).
