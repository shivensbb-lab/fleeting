# Paste into the Composio workbench (session "than"). Prints one compact JSON report.
# Reads: recent uploads + live counts (last 48h), 7-day analytics ranking, channel totals.
import json, datetime as dt, io, contextlib

def _run(slug, args):
    with contextlib.redirect_stdout(io.StringIO()):
        r = run_composio_tool(slug, args)
    if isinstance(r, tuple):
        r, err = r
        if err: return {'error': str(err)[:200]}
    return r.get('data', r)

now = dt.datetime.utcnow()
rep = {'at': now.strftime('%Y-%m-%dT%H:%MZ')}

ch = _run('YOUTUBE_GET_CHANNEL_STATISTICS', {'mine': True, 'part': 'statistics'})
try:
    s = ch['items'][0]['statistics']
    rep['channel'] = {k: int(s[k]) for k in ('subscriberCount', 'viewCount', 'videoCount')}
except Exception:
    rep['channel'] = str(ch)[:200]

lst = _run('YOUTUBE_LIST_PLAYLIST_ITEMS', {'playlistId': 'UUfdcOnxEvYUI8OsP8PqNgZw', 'part': 'snippet', 'maxResults': 30})
ids = [i['snippet']['resourceId']['videoId'] for i in lst.get('items', [])]
det = _run('YOUTUBE_GET_VIDEO_DETAILS_BATCH', {'id': ids, 'parts': ['snippet', 'statistics', 'status']}) if ids else {}
vids = {}
for v in det.get('items', []):
    if v.get('status', {}).get('privacyStatus') != 'public':
        continue
    pub = dt.datetime.strptime(v['snippet']['publishedAt'][:19], '%Y-%m-%dT%H:%M:%S')
    hrs = (now - pub).total_seconds() / 3600
    st = v.get('statistics', {})
    vids[v['id']] = {'title': v['snippet']['title'][:70], 'age_h': round(hrs, 1),
                     'views': int(st.get('viewCount', 0)), 'likes': int(st.get('likeCount', 0)),
                     'comments': int(st.get('commentCount', 0))}
rep['fresh_48h'] = sorted([dict(id=k, **v, vph=round(v['views'] / max(v['age_h'], 1), 1))
                           for k, v in vids.items() if v['age_h'] <= 48], key=lambda x: -x['views'])

end = now.date(); start = end - dt.timedelta(days=7)
an = _run('YOUTUBE_QUERY_ANALYTICS', {'ids': 'channel==MINE', 'startDate': str(start), 'endDate': str(end),
          'dimensions': 'video', 'metrics': 'views,averageViewPercentage,averageViewDuration,subscribersGained',
          'sort': '-views', 'maxResults': 25})
rows = an.get('rows') or []
rep['rank_7d'] = [{'id': r[0], 'title': vids.get(r[0], {}).get('title', '?'), 'views': r[1],
                   'pct': round(r[2], 1), 'avd_s': round(r[3], 1), 'subs': r[4]} for r in rows]
if not rows:
    rep['rank_7d_note'] = str(an)[:200]
print(json.dumps(rep, ensure_ascii=False))
