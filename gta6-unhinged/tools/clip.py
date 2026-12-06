"""clip.py spec.json : render one payoff-first GTA 6 clip, 1080x1920 @30 fps (stack layout).
Spec (all times are SOURCE seconds; crops are x,y,w,h in source pixels):
{
 "src": "c06.mp4", "out": "U-001.mp4", "credit": "@cohhcarnage (Twitch)",
 "facecam": [0,330,430,300], "game": [480,0,960,1080],
 "teaser": {"start": 17.0, "end": 19.4, "text": "HE STOLE IT. IT CAME BACK."},
 "keep": [[8.0, 26.5]],
 "slowmo": {"start": 17.6, "end": 18.6, "speed": 0.45},
 "punchlines": [{"start": 21.5, "end": 25.5, "text": "RETURNED TO SENDER"}],
 "volume": 1.0
}
Order: teaser (with hook text) -> white flash + whoosh -> keep ranges (slow-mo inside) -> ends on the reaction.
Text: Archivo Black, white with a black outline, always in the gameplay panel (never over the face). No emoji.
"""
import json, os, subprocess, sys, tempfile
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = '/home/user/fleeting/cold-cases/engine/fonts/ArchivoBlack-Regular.ttf'
MONO = '/home/user/fleeting/cold-cases/engine/fonts/JetBrainsMono.ttf'
W, H, FC_H = 1080, 1920, 560           # facecam panel height; gameplay below at its own aspect, brand band under it
BAND = '0x170A2E'
spec = json.load(open(sys.argv[1])); base = os.path.dirname(os.path.abspath(sys.argv[1]))
src = os.path.join(base, spec['src']); out = os.path.join(base, spec['out'])
tmp = tempfile.mkdtemp(prefix='clip_')
run = lambda *a: subprocess.run(list(a), check=True, capture_output=True)

def esc(t):  # drawtext escaping
    return t.replace('\\', '\\\\').replace(':', r'\:').replace("'", r"\'").replace('%', r'\%')

# 1. stacked full-length master: facecam on top, gameplay below, both cropped to fill
fx, fy, fw, fh = spec['facecam']; gx, gy, gw, gh = spec['game']
vf = (f"[0:v]crop={fw}:{fh}:{fx}:{fy},scale={W}:{FC_H}:force_original_aspect_ratio=increase,crop={W}:{FC_H}[fc];"
      f"[0:v]crop={gw}:{gh}:{gx}:{gy},scale={W}:-2,pad={W}:{H - FC_H}:0:0:color={BAND}[gm];"
      f"[fc][gm]vstack,fps=30,format=yuv420p[v]")
stack = os.path.join(tmp, 'stack.mp4')
run('ffmpeg', '-y', '-i', src, '-filter_complex', vf, '-map', '[v]', '-map', '0:a?', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14',
    '-c:a', 'pcm_s16le', '-ar', '48000', '-ac', '2', stack.replace('.mp4', '.mov'))
stack = stack.replace('.mp4', '.mov')

# 2. timeline: list of (src_start, src_end, speed); then map source times to output times
segs = [(spec['teaser']['start'], spec['teaser']['end'], 1.0)]
sm = spec.get('slowmo')
for a, b in spec['keep']:
    if sm and a < sm['start'] < b:
        segs += [(a, sm['start'], 1.0), (sm['start'], sm['end'], sm['speed']), (sm['end'], b, 1.0)]
    else:
        segs.append((a, b, 1.0))
t = 0.0; tl = []
for a, b, sp in segs:
    tl.append((a, b, sp, t)); t += (b - a) / sp
DUR = t; T_FLASH = tl[0][3] + (tl[0][1] - tl[0][0])

def out_time(s, after=0):
    """first output time at which source second s plays, skipping the teaser when after=1"""
    for a, b, sp, o in tl[after:]:
        if a <= s <= b:
            return o + (s - a) / sp
    return None

# 3. cut and join the segments (video speed via setpts, audio via atempo)
parts = []
for i, (a, b, sp, o) in enumerate(tl):
    p = os.path.join(tmp, f's{i}.mov')
    af = f'atempo={sp}' if sp >= 0.5 else f'atempo=0.5,atempo={sp / 0.5}'
    run('ffmpeg', '-y', '-ss', f'{a}', '-to', f'{b}', '-i', stack, '-vf', f'setpts=PTS/{sp}', '-af', af,
        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-c:a', 'pcm_s16le', p)
    parts.append(p)
lst = os.path.join(tmp, 'list.txt'); open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
joined = os.path.join(tmp, 'joined.mov')
run('ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', joined)

# 4. whoosh at the flash (synthesised, so no third-party sound)
sr = 48000; n = int(0.5 * sr); x = np.arange(n) / sr
noise = np.random.default_rng(7).standard_normal(n)
from scipy.signal import butter, lfilter
b_, a_ = butter(2, [800 / (sr / 2), 6000 / (sr / 2)], 'band'); wh = lfilter(b_, a_, noise)
wh *= np.sin(np.pi * x / 0.5) ** 2 * 0.35
whoosh = os.path.join(tmp, 'whoosh.wav'); sf.write(whoosh, np.stack([wh, wh], 1).astype(np.float32), sr)

# 5. text, flash, credit, audio
def text_filter(txt, t0, t1, y, size=78, blur_in=True):
    lines = txt.split('\\n') if '\\n' in txt else wrap(txt, int(1000 / (size * 0.72)))
    fs = []
    for k, line in enumerate(lines):
        fs.append(f"drawtext=fontfile={FONT}:text='{esc(line)}':fontsize={size}:fontcolor=white:borderw=9:bordercolor=black:"
                  f"x=(w-text_w)/2:y={y + k * int(size * 1.12)}:enable='between(t,{t0:.3f},{t1:.3f})'")
    return fs
def wrap(t, n=16):
    words, lines, cur = t.split(), [], ''
    for w in words:
        if len(cur) + len(w) + 1 > n and cur: lines.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    return lines + [cur]
GY = FC_H + 60                      # top of the gameplay panel, clear of the face
f = []
f += text_filter(spec['teaser']['text'], 0, T_FLASH, GY)
for p in spec.get('punchlines', []):
    t0 = out_time(p['start'], after=1); t1 = out_time(p['end'], after=1) or DUR
    if t0 is not None: f += text_filter(p['text'], t0, t1, GY - 20, size=p.get('size', 64))
f.append(f"drawtext=fontfile={MONO}:text='{esc(spec['credit'])}':fontsize=30:fontcolor=white@0.85:borderw=3:bordercolor=black:x=24:y={FC_H - 46}")
f.append(f"drawbox=x=0:y={FC_H - 4}:w={W}:h=8:color=black:t=fill")
vf2 = ','.join(f)
flash = f"[0:v]{vf2}[t];color=white:s={W}x{H}:d={DUR:.3f}:r=30,format=rgba,fade=t=in:st={T_FLASH - 0.06:.3f}:d=0.06:alpha=1,fade=t=out:st={T_FLASH:.3f}:d=0.22:alpha=1[w];[t][w]overlay=format=auto[v]"
vol = spec.get('volume', 1.0)
af2 = f"[0:a]volume={vol}[a0];[1:a]adelay={int((T_FLASH - 0.25) * 1000)}|{int((T_FLASH - 0.25) * 1000)}[wh];[a0][wh]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5:LRA=11[a]"
run('ffmpeg', '-y', '-i', joined, '-i', whoosh, '-filter_complex', flash + ';' + af2, '-map', '[v]', '-map', '[a]',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
    '-movflags', '+faststart', '-t', f'{DUR:.3f}', out)
print(f'{os.path.basename(out)}  {DUR:.1f}s  flash at {T_FLASH:.2f}s  segments {[(round(a,2), round(b,2), sp) for a, b, sp, _ in tl]}')
