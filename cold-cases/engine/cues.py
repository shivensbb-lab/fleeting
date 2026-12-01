"""Cue timing, score events and SRT for a voiced cold case (HyperFrames pipeline).
usage: python3 engine/cues.py <case-dir>
Reads voice/lines.json + out/voice/dur.json; writes voice/cues.json, events.json and subtitles_en.srt.
Each line starts `pre` s after the previous one ends; captions hold 0.6 s past the voice (the last one 1.6 s);
stamps land on each exhibit (v2 + 2.4, v3 + 2.4, v4 + 1.8), wipes on cue starts v2-v5, the big stamp 0.5 s into v6.
"""
import json, os, sys
D = sys.argv[1]
lines = json.load(open(os.path.join(D, 'voice', 'lines.json')))
dur = json.load(open(os.path.join(D, 'out', 'voice', 'dur.json')))
cues = []; t = 0.0
for i, L in enumerate(lines):
    t0 = round(t + L.get('pre', .25), 3); end = round(t0 + dur[L['id']], 3)
    cues.append(dict(id=L['id'], t0=t0, vo_end=end, text=L['sub'], t1=round(end + (1.6 if i == len(lines) - 1 else .6), 3)))
    t = end
DUR = round(cues[-1]['vo_end'] + 2.2, 2)
json.dump(dict(dur=DUR, cues=cues), open(os.path.join(D, 'voice', 'cues.json'), 'w'), indent=1)
T = {c['id']: c['t0'] for c in cues}
ev = [dict(t=0.9, type='stamp'), dict(t=0, type='hit')] + [dict(t=T[k], type='wipe') for k in ('v2', 'v3', 'v4', 'v5')]
ev += [dict(t=round(T['v2'] + 2.4, 3), type='stamp'), dict(t=round(T['v3'] + 2.4, 3), type='stamp'), dict(t=round(T['v4'] + 1.8, 3), type='stamp'),
       dict(t=round(T['v6'] + 0.5, 3), type='bigstamp')]
json.dump(dict(dur=DUR, ev=ev), open(os.path.join(D, 'events.json'), 'w'))
def ts(x): h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60; return f'{h:02d}:{m:02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}'
open(os.path.join(D, 'subtitles_en.srt'), 'w').write('\n'.join(f"{i + 1}\n{ts(c['t0'])} --> {ts(c['t1'])}\n{c['text'].replace('*', '')}\n" for i, c in enumerate(cues)))
print(os.path.basename(D), 'dur', DUR)
