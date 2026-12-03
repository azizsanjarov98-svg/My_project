"""Sound for «Самое холодное место в Эмиратах»: narrator + Mixkit + the user's real SeaWorld sound. Usage: mix6.py out.wav cuts.json
Music from the first frame, ducked under the narrator, swells on the end card."""
import numpy as np, subprocess, sys, os, wave, json
H = os.path.dirname(os.path.abspath(__file__))
CA = os.path.join(H, '..', '..', 'cartoon', 'audio_src'); AU = os.path.join(H, '..', 'audio'); SV = os.path.join(H, '..', 'src')
SR = 44100; DUR = 35.43; N = int(SR * DUR)
mix = np.zeros((N, 2)); cache = {}
def load(path):
    if path not in cache:
        cmd = ['ffmpeg', '-v', 'error', '-i', path, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
        cache[path] = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
    return cache[path]
def put(path, at, gain=1., dur=None, fade=.02, off=0., pan=0., loop=False, fin=None):
    x = load(path)
    if loop and dur:
        while len(x) < int((off + dur) * SR): x = np.concatenate([x, load(path)])
    x = x[int(off * SR):]
    if dur: x = x[:int(dur * SR)]
    x = x.copy(); f = int(fade * SR); fi = int((fin if fin is not None else fade) * SR)
    if len(x) > f + fi:
        if fi: x[:fi] *= np.linspace(0, 1, fi)[:, None]
        if f: x[-f:] *= np.linspace(1, 0, f)[:, None]
    x *= gain; x[:, 0] *= 1 - max(0, pan); x[:, 1] *= 1 + min(0, pan)
    i = int(at * SR); j = min(N, i + len(x))
    if i < N: mix[i:j] += x[:j - i]
ca = lambda n: os.path.join(CA, n + '.mp3'); au = lambda n: os.path.join(AU, n + '.mp3'); sv = lambda n: os.path.join(SV, n + '.mp4')
vo = lambda n: os.path.join(H, '..', 'vo', n + '.wav')
VO = [('n01', .25), ('n02', 4.9), ('n04', 10.9), ('n05', 17.7), ('n06a', 22.0), ('n06b', 25.75), ('n06c', 28.95)]
C = json.load(open(sys.argv[2]))['starts']   # shot starts from build6
# ---- ambience per shot (the user's real sound where it is their footage)
put(au('under_hum'), 0, .07, dur=DUR, loop=True, fade=1.0, fin=.6)
put(au('bubbles_deep'), 0, .35, dur=2.2, fade=.4, fin=.3)
put(sv('sw2'), C[1], .5, dur=2.5, off=4.0, fade=.15)
put(sv('sw1'), C[2], .7, dur=2.3, off=0.3, fade=.15); put(sv('sw1'), C[3], .7, dur=2.3, off=3.5, fade=.1)
put(sv('sw2'), C[4], .5, dur=2.0, fade=.1); put(au('splash'), C[4] + .1, .3)
put(sv('sw3'), C[5], .5, dur=2.9, off=0.6, fade=.2); put(au('dive'), C[6] - .2, .35)
put(au('under_hum'), C[5], .12, dur=C[10] - C[5], loop=True, fade=.5, fin=.5)
put(au('bubbles_deep'), C[6], .25, dur=2.2, fade=.3); put(sv('sw3'), C[7], .45, dur=2.4, off=9.4, fade=.2)
put(au('bubble'), C[9] + .3, .3); put(au('water_amb'), C[10], .35, dur=2.3, off=12, fade=.2)
put(ca('crowd_mall'), C[11], .2, dur=1.9, off=4, fade=.2); put(au('splash'), C[11] + .2, .4)
put(ca('birds'), C[12], .28, dur=C[14] - C[12], fade=.2)
put(ca('race_speedup'), C[14] - .2, .25, dur=3.0, fade=.4)
put(sv('sw2'), C[16], .35, dur=DUR - C[16], off=4.5, fade=.5)
for k, tr in enumerate(json.load(open(sys.argv[2]))['trans'][:-1]):   # whooshes on the moving transitions
    if tr != 'cut' and tr[0] in ('smoothleft', 'smoothup', 'slideup', 'circleopen'): put(ca('whoosh'), C[k + 1] - .12, .3)
put(ca('magic'), C[1] - .25, .18); put(ca('magic'), C[16] + .6, .2)
# ---- music: «Discover» (Mixkit) from the first frame, ducked under the voice, swells into the end card
mus = load(au('music_587'))[int(12.0 * SR):][:N].copy()
tm = np.arange(len(mus)) / SR
duck = np.ones(len(mus))
for n, at in VO:
    d = len(load(vo(n))) / SR; a, b = at - .25, at + d + .2
    duck -= .45 * np.clip(np.minimum((tm - a) / .25, (b - tm) / .35), 0, 1)
env = np.clip(tm / .6, 0, 1) * .6 * duck * (1 + .35 * np.clip((tm - 31.0) / 1.5, 0, 1))
mix[:len(mus)] += mus * env[:, None]
amb = mix.copy(); mix[:] = 0
for n, at in VO: put(vo(n), at, 1.0, fade=.01)
voc = mix.copy(); mix[:] = amb * .55 + voc * .95
t = np.arange(N) / SR
mix *= (np.clip(t / .05, 0, 1) * np.clip((DUR - t) / .45, 0, 1))[:, None]
mix /= max(np.abs(mix).max(), 1e-9); mix = np.tanh(mix * 1.1) / np.tanh(1.1) * .92
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes())
print('ok')
