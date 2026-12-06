"""Scout fresh GTA 6 streamer clips: python3 scout.py [hours=24] [top=30] > candidates.json
Lists each streamer's recent Twitch clips with yt-dlp (no API key), keeps English clips created in the last N hours,
10-60 s long, sorted by views. Titles are NOT proof of the game: every pick still needs a contact-sheet check.
"""
import json, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
HOURS = float(sys.argv[1]) if len(sys.argv) > 1 else 24; TOP = int(sys.argv[2]) if len(sys.argv) > 2 else 30
STREAMERS = [l.strip() for l in open(__file__.replace('scout.py', 'streamers.txt')) if l.strip() and not l.startswith('#')]
def clips(s):
    try:
        out = subprocess.run(['yt-dlp', '--flat-playlist', '-J', '--playlist-end', '60', f'https://www.twitch.tv/{s}/clips?filter=clips&range=24hr'],
                             capture_output=True, text=True, timeout=150).stdout
        return [dict(e, streamer=s) for e in (json.loads(out).get('entries') or [])]
    except Exception:
        return []
now = time.time(); allc = []
with ThreadPoolExecutor(8) as ex:
    for r in ex.map(clips, STREAMERS): allc += r
keep = [c for c in allc if c.get('timestamp') and now - c['timestamp'] < HOURS * 3600 and (c.get('language') or 'EN').upper().startswith('EN')
        and 10 <= (c.get('duration') or 0) <= 60]
keep.sort(key=lambda c: -(c.get('view_count') or 0))
def cat(c):   # the clip's Twitch category (the flat list doesn't carry it)
    try:
        d = json.loads(subprocess.run(['yt-dlp', '-J', '--skip-download', c['url']], capture_output=True, text=True, timeout=60).stdout)
        c['category'] = (d.get('categories') or [''])[0]
    except Exception:
        c['category'] = ''
    return c
GAME = 'grand theft auto vi'
# stage 1: which streamers are on GTA 6 right now? (category of each streamer's 3 newest fresh clips)
by = {}
for c in sorted(keep, key=lambda c: -c['timestamp']):
    by.setdefault(c['streamer'], []).append(c)
probe = [c for v in by.values() for c in v[:3]]
with ThreadPoolExecutor(16) as ex:
    probe = list(ex.map(cat, probe))
active = {c['streamer'] for c in probe if c['category'].lower() == GAME}
print('# on GTA 6:', sorted(active), file=sys.stderr)
# stage 2: categories of all fresh clips from those streamers, most viewed first
cand = [c for c in keep if c['streamer'] in active and 'category' not in c][:int(sys.argv[3]) if len(sys.argv) > 3 else 300]
with ThreadPoolExecutor(16) as ex:
    checked = probe + list(ex.map(cat, cand))
from collections import Counter
print('# categories:', Counter(c['category'] for c in checked).most_common(8), file=sys.stderr)
keep = [c for c in checked if c['category'].lower() == GAME]
json.dump([{k: c.get(k) for k in ('streamer', 'title', 'url', 'duration', 'view_count', 'timestamp', 'category')} for c in keep[:TOP]], sys.stdout, indent=1)
print(f'\n# scanned {len(allc)} clips from {len(STREAMERS)} streamers, {len(keep)} fresh', file=sys.stderr)
