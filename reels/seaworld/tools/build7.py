"""SeaWorld sales reel — music-driven montage, a new angle every 2-3 s, real transitions, no stills.
Usage: S=<scratch> python3 tools/build7.py   (writes $S/sw7_cut.mp4 and $S/sw7_cuts.json)
Shot = (file, start, dur, crop, transition_into_next).  crop: 'full' | (w,h,x,y) | ('pan', w,h,x0,x1,y)
transition: 'cut' or (xfade_type, dur)."""
import json, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(H, '..'))
S = os.environ.get('S', '/tmp')
HD = lambda x: (608, 1080, x, 0)          # 9:16 out of 1920x1080
LD = lambda x: (405, 720, x, 0)           # 9:16 out of 1280x720
SHOTS = [
    ('stock/4466.mp4', 3.0, 1.9, HD(1240), 'cut'),                   # sun through water
    ('stock/4466.mp4', 14.0, 1.6, HD(500), ('fadewhite', .45)),      # palms, second angle -> white flash
    ('src/sw2.mp4', 4.0, 2.4, 'full', ('smoothleft', .3)),           # pink Antarctica
    ('src/sw1.mp4', 0.8, 2.0, (720, 1280, 300, 300), 'cut'),         # colony, closer
    ('src/sw1.mp4', 3.8, 2.3, (640, 1138, 400, 420), ('fade', .3)),   # king penguins
    ('src/sw3.mp4', 0.6, 2.6, 'full', 'cut'),                        # cave reveal
    ('src/sw3.mp4', 6.5, 1.8, 'full', 'cut'),                        # ocean window
    ('stock/4291.mp4', 2.5, 1.8, HD(400), ('slideup', .3)),          # fish school
    ('stock/4406.mp4', 4.0, 1.8, ('pan', 608, 1080, 760, 1060, 0), 'cut'),  # shark
    ('stock/4133.mp4', 3.6, 1.5, HD(820), 'cut'),                    # dolphins
    ('stock/32410.mp4', 4.0, 1.3, LD(400), 'cut'),                   # dolphin show
    ('stock/4681.mp4', 5.0, 1.4, HD(950), 'cut'),                    # flamingos
    ('stock/45182.mp4', 3.3, 1.5, LD(560), ('fade', .3)),            # coaster
    ('src/sw2.mp4', 0.0, 2.0, (720, 1280, 240, 420), 'cut'),         # penguin swims to you
    ('src/sw1.mp4', 4.4, 2.2, 'full', ('fade', .3)),                 # king penguins, wide
    ('src/sw2.mp4', 5.0, 2.3, 'full', None),                         # end: Antarctica (slowed), emblem
]
END_SLOW = 1.35
args, fl = [], []
for k, (f, ss, d, crop, tr) in enumerate(SHOTS):
    last = k == len(SHOTS) - 1
    args += ['-ss', str(ss), '-t', str(d), '-i', f]
    own = f.startswith('src/')
    if crop == 'full': c = ''
    elif crop[0] == 'pan':
        _, w, h, x0, x1, y = crop
        c = f"crop={w}:{h}:'{x0}+({x1}-{x0})*t/{d}':{y},"
    else: c = 'crop=%d:%d:%d:%d,' % crop
    sharp = '' if own else (',unsharp=5:5:0.6' if crop != 'full' and crop[1] == 720 else ',unsharp=5:5:0.35')
    grade = 'eq=contrast=1.04:saturation=1.05,colorbalance=bs=.03:rs=-.02' if own else 'eq=contrast=1.04:saturation=1.03'
    slow = f',setpts={END_SLOW}*(PTS-STARTPTS)' if last else ',setpts=PTS-STARTPTS'
    fl.append(f"[{k}:v]{c}scale=1080:1920:flags=lanczos{sharp},setsar=1,{grade}{slow},fps=30,format=yuv420p,settb=1/30[s{k}]")
lens = [d * (END_SLOW if k == len(SHOTS) - 1 else 1) for k, (_, _, d, _, _) in enumerate(SHOTS)]
cur, L, starts = 's0', lens[0], [0.0]
for k in range(1, len(SHOTS)):
    tr = SHOTS[k - 1][4]; out = f'x{k}'
    if tr == 'cut':
        fl.append(f'[{cur}][s{k}]concat=n=2:v=1:a=0,settb=1/30[{out}]'); starts.append(L); L += lens[k]
    else:
        t, td = tr; off = L - td
        fl.append(f'[{cur}][s{k}]xfade=transition={t}:duration={td}:offset={off:.3f}[{out}]'); starts.append(off); L = off + lens[k]
    cur = out
cmd = ['ffmpeg', '-loglevel', 'error', '-y', *args, '-filter_complex', ';\n'.join(fl), '-map', f'[{cur}]',
       '-r', '30', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-an', f'{S}/sw7_cut.mp4']
subprocess.run(cmd, check=True)
json.dump({'starts': starts, 'dur': L, 'trans': [s[4] for s in SHOTS]}, open(f'{S}/sw7_cuts.json', 'w'), indent=1)
print('dur %.2f' % L); print(' '.join('%.2f' % s for s in starts))
