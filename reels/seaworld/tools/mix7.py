"""Sound for «Самое холодное место в Эмиратах»: narrator + Mixkit + the user's real SeaWorld sound. Usage: mix6.py out.wav cuts.json
Music from the first frame, ducked under the narrator, swells on the end card."""
import numpy as np, subprocess, sys, os, wave, json
H = os.path.dirname(os.path.abspath(__file__))
CA = os.path.join(H, '..', '..', 'cartoon', 'audio_src'); AU = os.path.join(H, '..', 'audio'); SV = os.path.join(H, '..', 'src')
SR = 44100; DUR = 29.25; N = int(SR * DUR)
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
VO = [('s01', .2), ('s02', 3.55), ('s03', 6.3), ('s04', 9.6), ('s05', 18.9), ('s06', 22.9)]
C = json.load(open(sys.argv[2]))['starts']   # shot starts from build7
put(au('under_hum'), 0, .07, dur=DUR, loop=True, fade=1.0, fin=.6)
put(au('bubbles_deep'), 0, .35, dur=3.0, fade=.4, fin=.3)
put(sv('sw2'), C[2], .5, dur=2.4, off=4.0, fade=.15)
put(sv('sw1'), C[3], .7, dur=2.0, off=0.8, fade=.15); put(sv('sw1'), C[4], .7, dur=2.3, off=3.8, fade=.1)
put(sv('sw3'), C[5], .5, dur=2.6, off=0.6, fade=.2); put(sv('sw3'), C[6], .5, dur=1.8, off=6.5, fade=.1)
put(au('under_hum'), C[5], .12, dur=C[9] - C[5], loop=True, fade=.5, fin=.5)
put(au('dive'), C[7] - .2, .35); put(au('bubbles_deep'), C[7], .25, dur=3.3, fade=.3)
put(au('water_amb'), C[9], .35, dur=1.5, off=12, fade=.15)
put(ca('crowd_mall'), C[10], .2, dur=1.3, off=4, fade=.15); put(au('splash'), C[10] + .1, .4)
put(ca('birds'), C[11], .28, dur=1.4, fade=.15)
put(ca('race_speedup'), C[12] - .2, .25, dur=1.9, fade=.3)
put(sv('sw2'), C[13], .5, dur=2.0, fade=.1); put(au('splash'), C[13] + .1, .25)
put(sv('sw1'), C[14], .6, dur=2.2, off=4.4, fade=.2)
put(sv('sw2'), C[15], .35, dur=DUR - C[15], off=5.0, fade=.5)
for k, tr in enumerate(json.load(open(sys.argv[2]))['trans'][:-1]):
    if tr != 'cut' and tr[0] in ('smoothleft', 'smoothup', 'slideup', 'circleopen'): put(ca('whoosh'), C[k + 1] - .12, .3)
for k in (9, 10, 11, 12): put(ca('whoosh'), C[k] - .08, .12)   # light hits on the fast cuts
put(ca('magic'), C[2] - .3, .18); put(ca('magic'), 27.2, .2)
# ---- music: «Discover» (Mixkit) from the first frame, ducked under the voice, swells into the end card
mus = load(au('music_587'))[int(12.0 * SR):][:N].copy()
tm = np.arange(len(mus)) / SR
duck = np.ones(len(mus))
for n, at in VO:
    d = len(load(vo(n))) / SR; a, b = at - .25, at + d + .2
    duck -= .45 * np.clip(np.minimum((tm - a) / .25, (b - tm) / .35), 0, 1)
env = np.clip(tm / .6, 0, 1) * .6 * duck * (1 + .35 * np.clip((tm - 27.0) / 1.2, 0, 1))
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
