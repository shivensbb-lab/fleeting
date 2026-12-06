# GTA 6 Unhinged (YouTube Shorts clipping channel)

Faceless GTA 6 funny-moments channel built from the "Faceless Clipping Page" guide, run by Claude Code.

- `tools/scout.py`: fresh streamer clips (yt-dlp, no API key), filtered to the Twitch category "Grand Theft Auto VI"; `tools/streamers.txt` lists who to scout.
- `tools/sheet.sh`: contact sheet, one frame every 2 s, to check facecam, game and payoff (never trust titles).
- `tools/clip.py <spec.json>`: payoff-first stack edit, 1080x1920 @30: facecam top, gameplay below (sized so in-game/streamer captions sit above the Shorts UI), hook text in frame 0, white flash + synthesised whoosh, one slow-mo, punchline on the reaction, credit line, loudnorm -15 LUFS.
- `clips/U-*.json`: one spec per clip (source URL, credit, crops, timings). Raw sources live in the scratchpad and are deleted after posting.
- `brand/`: logo (800x800) and banner (2560x1440), original artwork with no Rockstar marks.

Rules: credit every streamer, no cutscene/story spoilers, no sexual content, slurs or animal harm, never imply it's official,
take anything down the same day if asked. First 3 posts need the owner's approval; then the scheduled routine posts on its own.
