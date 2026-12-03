"""SeaWorld v3 — music-driven montage, a new angle every 2-3 s, real transitions, no stills.
Usage: S=<scratch> python3 tools/build6.py   (writes $S/sw6_cut.mp4 and $S/sw6_cuts.json)
Shot = (file, start, dur, crop, transition_into_next).  crop: 'full' | (w,h,x,y) | ('pan', w,h,x0,x1,y)
transition: 'cut' or (xfade_type, dur)."""
import json, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(H, '..'))
S = os.environ.get('S', '/tmp')
HD = lambda x: (608, 1080, x, 0)          # 9:16 out of 1920x1080
LD = lambda x: (405, 720, x, 0)           # 9:16 out of 1280x720
SHOTS = [
    # hook: blazing sun through water -> flash -> ice
    ('stock/4466.mp4', 3.0, 2.3, HD(1240), ('fadewhite', .45)),
    ('src/sw2.mp4', 4.0, 2.5, 'full', 'cut'),                       # pink Antarctica, wide
    ('src/sw1.mp4', 0.3, 2.3, 'full', ('smoothleft', .3)),          # colony, moving camera
    ('src/sw1.mp4', 3.5, 2.3, (640, 1138, 400, 420), 'cut'),         # king penguins, close
    ('src/sw2.mp4', 0.0, 2.0, (720, 1280, 240, 420), ('fade', .35)),  # penguin swimming, close
    ('src/sw3.mp4', 0.6, 2.9, 'full', 'cut'),                        # cave -> ocean window reveal
    ('stock/4291.mp4', 1.0, 2.2, HD(700), 'cut'),                    # fish school
    ('src/sw3.mp4', 9.4, 2.4, (720, 1280, 180, 160), ('slideup', .3)),  # ray over the window
    ('stock/4406.mp4', 2.6, 2.6, ('pan', 608, 1080, 640, 980, 0), 'cut'),  # shark glides
    ('stock/48366.mp4', 2.0, 1.9, LD(330), ('circleopen', .35)),     # ray on sand
    ('stock/4133.mp4', 3.4, 2.3, HD(820), 'cut'),                    # dolphins underwater
    ('stock/32410.mp4', 3.0, 1.9, LD(380), ('smoothup', .3)),        # dolphin show
    ('stock/4681.mp4', 2.0, 2.0, HD(900), 'cut'),                    # flamingos, wide
    ('stock/30677.mp4', 3.0, 1.6, LD(560), ('smoothleft', .3)),      # flamingo, close
    ('stock/45183.mp4', 2.4, 1.6, LD(440), 'cut'),                   # coaster loop
    ('stock/45182.mp4', 3.4, 1.7, LD(560), ('fadeblack', .5)),       # coaster, second angle
    ('src/sw2.mp4', 4.5, 2.8, 'full', None),                         # end: Antarctica again (slowed)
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
       '-r', '30', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-an', f'{S}/sw6_cut.mp4']
subprocess.run(cmd, check=True)
json.dump({'starts': starts, 'dur': L, 'trans': [s[4] for s in SHOTS]}, open(f'{S}/sw6_cuts.json', 'w'), indent=1)
print('dur %.2f' % L); print(' '.join('%.2f' % s for s in starts))
