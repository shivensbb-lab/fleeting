# Daily cold-case short: autonomous playbook

One HyperFrames cold case a day for Under7minutes, picked from what is winning, built, rendered, uploaded and reported without asking.
Times are UTC. Work on branch `claude/quirky-brown-yqeldd`; stage upload files on `yt-upload-tmp` (scratchpad clone `ytstage`, push by URL).

## 1. Score yesterday (about 5 minutes)
- Public counts: vidIQ `vidiq_get_videos_by_ids` for every youtube_id in `u7-uploads/uploads8/9/10/11.json` (no YouTube quota used).
- Retention: YouTube Analytics v2 `reports` (separate quota), `views,averageViewPercentage`, dimension `video`. It lags about 2 days.
- Append one line per video to `u7-uploads/scoreboard.jsonl`: date, id, slug, category, views, vph, avg view %.

## 2. Pick the winner (rules that the data has backed so far)
- Winners so far: D. B. Cooper (280 views in its first ~12 h), Flannan Isles (246 in 24 h), Voynich (222), Tunguska (125). Losers: Antikythera (1), Cambyses (6), Dyatlov (2, batch-posted).
- What winners share: a famous, named case; **people who vanished** (or an object nobody can explain); a concrete number in the title; posted alone, one a day, at 19:41 UTC.
- Take the first unused topic in `u7-uploads/topics.json`, skipping any category whose last two shorts both got under 30 views in 48 h. Mark the chosen topic `"used": "<date>"`.
- When fewer than 4 unused topics remain, add 6 new ones in the same pattern, each with 3-4 facts checked against a reliable source (web search), and never a recent tragedy with living family in the news, a violent crime against children, or a story that is mainly fiction.

## 3. Write and voice (cold-cases/<slug>/)
- `voice/lines.json`: 6 lines, ids v1-v6, voice am_onyx, speed 1.05, pre 0.08/0.25/0.25/0.25/0.4/0.4. v1 = the hook with the number, v2-v4 = "Exhibit one/two/three. ...", v5 = the three options as questions (never speak the letters A/B/C), v6 = "Case still open. What's your verdict?". Write numbers as words in `text`; give digits in `asr`; `sub` is the caption with one `*keyword*`.
- Only facts from the topic's `facts` list (or ones you have just verified). Under about 26 s in total.
- From the library root `/root/lemo-opuscar` (run `sh /home/user/fleeting/.claude/skills/lemo-opuscar/scripts/setup.sh deps voice` first if the folder is missing):
  `.venv/bin/python core/tts/tts.py <case>/voice/lines.json <case>/out/voice`, then
  `.venv/bin/python core/tts/asr_check.py <case>/voice/lines.json <case>/out/voice --model small.en` until it reports 0 mismatches (reword misheard lines; spelling-only differences go in `asr`).
- `python3 cold-cases/engine/cues.py cold-cases/<slug>`, then `.venv/bin/python cold-cases/engine/mix.py cold-cases/<slug> <seed>` (from the library root).

## 4. Build the short (hf-shorts/<slug>/)
- Copy `hyperframes.json` and `package.json` from a sibling project, `assets/mix.wav` from the case's `out/`.
- `build.py` on the shared engine (`hf-shorts/engine/hfcase.py`), modelled on `hf-shorts/flannan/build.py` and `hf-shorts/cooper/build.py`: `init(...)` with a fresh palette, case number, verdict question and three cards; your own `build_hook/ex1/ex2/ex3`.
- Motion rules: frame 0 already shows the title and the subject; something moves the whole time; arrivals `expo.out`, exits `power3.in`; per-word blur-in titles that land and hold; stamps slam on `stamps()`; seams in order: zoom-through, whip, colour flood, iris (verdict scene, `iris_at` = the ex3 stamp centre), blur swap. Text inside x 120-888, y 288-1248; captions sit at 1110-1240, so keep stamps and art above ~1100.
- `python3 build.py`, then `snapshot --at` around 8-10 moments and look at the contact sheet. Fix overlaps, unreadable stamps (use `stamp light` with a background on dark areas) and anything off-screen before rendering.
- Render: `node <SKILLS>/hyperframes/scripts/plugin-cli.mjs render . -o out/hf_video.mp4 --quality high --workers 3 --skill=hyperframes`, then `sh u7-uploads/mux6.sh out/hf_video.mp4 assets/mix.wav out/tmp_final.mp4` and move it to `<slug>-hf.mp4` once `ffprobe` passes. Check -14 LUFS and spot-check 8 frames of the final file. `<SKILLS>` is the HyperFrames skills folder in the scratchpad (`hf/skills`); fetch it again from github.com/heygen-com/hyperframes if the scratchpad was cleared.

## 5. Ship
- Add the entry to `u7-uploads/uploads11.json` (title from the topic, description with the facts and the A/B/C question plus the synthetic-voice note and hashtags, tags, comment, `scheduled_upload`).
- Stage `<file>.mp4`, `<file>.srt` and `uploads11.json` on `yt-upload-tmp`; commit and push everything to `claude/quirky-brown-yqeldd`.
- Schedule the upload for 19:41 UTC the same day with `send_later` (staged SHA, index, the same upload/caption/comment steps as before; on quotaExceeded set `"pending"` for the 08:10 follow-up).

## 6. Report
One short message to the user: what was made, the scheduled time, and yesterday's numbers in one line. Stay quiet otherwise.
