"""Sound for «Самое холодное место в Эмиратах»: narrator + Mixkit + the user's real SeaWorld sound. Usage: mix4.py out.wav
Music from the first frame, ducked under the narrator, swells on the end card."""
import numpy as np, subprocess, sys, os, wave, json
H = os.path.dirname(os.path.abspath(__file__))
CA = os.path.join(H, '..', '..', 'cartoon', 'audio_src'); AU = os.path.join(H, '..', 'audio'); SV = os.path.join(H, '..', 'src')
SR = 44100; DUR = 34.8; N = int(SR * DUR)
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
VO = [('n01', .3), ('n02', 5.0), ('n03', 10.4), ('n04', 13.4), ('n05', 19.7), ('n06a', 24.05), ('n06b', 25.7), ('n06c', 27.5), ('v10', 29.85)]
# ---- ambience per scene (the user's real sound where it is their footage)
put(au('under_hum'), 0, .07, dur=DUR, loop=True, fade=1.0, fin=.6)
put(sv('sw2'), 0, .45, dur=3.3, off=4.0, fade=.2, fin=.4)
put(au('water_amb'), 0, .4, dur=10.3, off=5, fade=.4, fin=.4)
put(sv('sw1'), 4.9, .7, dur=2.7, off=0.3, fade=.1); put(sv('sw1'), 7.6, .7, dur=2.7, off=3.8, fade=.15)
put(au('splash'), 10.3, .4); put(sv('sw2'), 10.3, .45, dur=2.2, fade=.1); put(au('dive'), 12.45, .35)
put(sv('sw3'), 13.3, .5, dur=3.3, off=2.0, fade=.2); put(au('bubbles_deep'), 16.6, .3)
put(au('under_hum'), 13.3, .1, dur=10.3, loop=True, fade=.5, fin=.5)
put(au('water_amb'), 19.6, .4, dur=4.3, off=12, fade=.3)
put(ca('crowd_mall'), 23.9, .18, dur=1.7, off=4, fade=.2); put(au('splash'), 24.1, .35)
put(ca('birds'), 25.6, .25, dur=1.8, fade=.2)
put(ca('race_speedup'), 27.3, .22, dur=2.3, fade=.3); put(ca('whoosh'), 27.6, .35)
put(ca('magic'), 30.0, .22)
# ---- music: «Discover» (Mixkit) from the first frame, ducked under the voice, swells into the end card
mus = load(au('music_587'))[int(12.0 * SR):][:N].copy()
tm = np.arange(len(mus)) / SR
duck = np.ones(len(mus))
for n, at in VO:
    d = len(load(vo(n))) / SR; a, b = at - .25, at + d + .2
    duck -= .45 * np.clip(np.minimum((tm - a) / .25, (b - tm) / .35), 0, 1)
env = np.clip(tm / .6, 0, 1) * .6 * duck * (1 + .35 * np.clip((tm - 29.0) / 1.5, 0, 1))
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
