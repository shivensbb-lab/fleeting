# GTA 6 Unhinged: autopilot

The user approved full autonomy (2026-12-06): no per-clip approvals. Runs 4 times a day (01:41, 13:41, 17:41, 21:41 UTC), one post per run.
Branch `claude/quirky-brown-yqeldd`; stage upload files on `yt-upload-tmp` (scratchpad clone `ytstage`, push by URL). Composio workbench session "than".

## Hard rules (from the guide, never relaxed)
- No paying, signing up or upgrading anything. No DMs or messages to anyone. No profile changes beyond what the user asked for.
- Never imply official status. No leaks, exploits, sexual content, slurs, animal cruelty, story spoilers or cutscenes. No VTubers, no tiny facecams.
- Credit every clip (on screen and in the description). A removal request from a streamer or the user: make the video private the same day and log it in `takedowns.md`.
- Never post the same source clip twice (`posted.jsonl` is the ledger; check `source_url` before cutting).
- Skip any moment other channels have already posted (user rule, Dec 20: U-035/U-036 stalled at 0-2 views after 3 channels posted the same moments 2-5 days earlier). Before queuing, and again right before posting, run 2-3 searches with no API quota: `yt-dlp --flat-playlist --print "%(channel)s | %(title)s | %(duration)s" "ytsearch15:<streamer> gta 6 <what happens>"` plus one without the streamer name. Skip the clip if another channel has a short or video of that moment. A multi-streamer compilation that only names the streamer is not enough to skip, but log it. Prefer clips under 24 h old: older moments are more likely already up.
- At most one post per run, at least 2.5 h apart. No post within 2 h of a profile edit.
- API keys stay in env vars, never printed.

## Each run
1. **Post.** Take the first entry in `posts.json` with no `youtube_id` and whose `slot` is not in the future (or the run's time if no slot). **Upload through vidIQ** (since Dec 27; Composio's upload route shares a daily upload limit with other users and kept hitting 429): stage the mp4 + `posts.json` on yt-upload-tmp, `vidiq_video_upload` with url=raw.githubusercontent.com/shivensbb-lab/fleeting/<sha>/gta6/U-NNN.mp4 -> uploadId; `vidiq_social_post_draft_create` with media=[{type:video,id:uploadId}], text=description, YOUTUBE destination platformAccountId `UCfdcOnxEvYUI8OsP8PqNgZw`, title, tags, categoryId 20, **privacyStatus "public" (always set it: vidIQ defaults to private)**, containsSyntheticMedia false; `vidiq_social_post_publish` with postId + revision; poll `vidiq_social_post_status` for postUrl/platformPostId. Free plan: 3 vidIQ uploads a day, reset 08:00 UTC; 0 credits. Then post the first comment through Composio: POST /commentThreads with `comment`. Composio stays for stats and comments only. Write `youtube_id` and `posted_at` into `posts.json` and append a line to `posted.jsonl`. If the comment hits quotaExceeded, set `"pending": "comment"`; every run first posts pending comments (after 08:00 UTC) and clears the flag.
2. **Score.** vidIQ `vidiq_get_videos_by_ids` for every posted id (no YouTube quota). Append to `scoreboard.csv`: date, id, streamer, hook, views, likes, comments, hours since post. Retention from YouTube Analytics v2 once a day. Write what wins/loses (hook style, streamer, length) into `learning.md`, and bias picks toward it.
3. **Keep the queue at 3+.** If fewer than 3 unposted entries remain:
   - `python3 tools/scout.py 24 40 > <scratch>/clips/cand.json` (GTA 6 category clips only), skip anything already in `posted.jsonl`.
   - Download the best candidates (views, short, clear funny payoff), `tools/sheet.sh` contact sheets, look at them. Reject cutscenes, missions, VTubers, menus, anything against the rules.
   - Write `clips/U-NNN.json` (facecam/game crops from a frame, teaser = the payoff itself, starting on the peak frame, at most 2 s, total length under 18 s, hook text gives context in under 6 words with "GTA 6", one slow-mo, punchline), render with `python3 tools/clip.py clips/U-NNN.json`, check a frame sheet (text clear of the face, inside y 288-1248, nothing cut off). Redo if wrong; drop the clip if it can't be fixed.
   - **Original joke on every clip (user rule, Dec 21):** each clip must carry our own commentary so it is never a plain repost. Write 2-3 punchlines that are jokes in the channel's own voice (reaction, roast, "nobody: / gta 6 physics:" style setup and payoff), not a description of what happens and never a quote put in the streamer's mouth. At least one joke must land on the payoff beat, and one should run across the reaction at the end. Voiceover: only with a free tool that sounds natural; never buy credits (vidIQ voiceover is paid, so it is out). If no natural free TTS is available, use captions only.
   - Add the `posts.json` entry: lowercase first-person story title (never "GTA 6 X gone wrong" or third person) with #gta6, description (hook line, credit with channel link, fan-page line, 3-5 hashtags), tags, an honest first-comment question. Never "official", "leak", "giveaway"; title never ends on a question.
4. **Commit and push** specs, posts.json, ledger and scoreboard (not mp4s). Delete raw source clips in the scratchpad once posted.
5. **Report** only on the 21:41 run: one line (posted today, best video, subs). Message the user mid-day only if something broke that blocks posting.

## Download rule (added 2026-12-15)
Download every candidate into a fresh, empty folder with `yt-dlp --force-overwrites`. Before cutting, check the file's duration against `yt-dlp -j <url>`. yt-dlp silently skips a file that already exists, and an old file under a reused name once nearly got a clip credited to the wrong streamer.

## Hourly check (added 2026-12-16)
Run tools/yt_check.py in the Composio workbench (session "than"). Save a short summary to stats/<UTC time>.md only when something changed. Fold what it shows into learning.md "Performance rules", the titles of queued clips, and scout picks. No posting or commenting from the hourly check. It stays silent.
