"""Sound for «В мире пингвинов»: narrator + Mixkit + the user's real SeaWorld sound. Usage: mix4.py out.wav
Heat without music → music enters with the first penguin, ducked under the narrator, swells on the end card."""
import numpy as np, subprocess, sys, os, wave, json
H = os.path.dirname(os.path.abspath(__file__))
CA = os.path.join(H, '..', '..', 'cartoon', 'audio_src'); AU = os.path.join(H, '..', 'audio'); SV = os.path.join(H, '..', 'src')
SR = 44100; DUR = 39.5; N = int(SR * DUR)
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
VO = [('v01', .4), ('v02', 4.5), ('v03', 7.9), ('v04', 9.8), ('v05', 16.4), ('v06', 19.8), ('v07', 23.15), ('v08', 25.35), ('v09', 31.6), ('v10', 34.3)]
# ---- heat 0–7.6: traffic, cicadas, no music
put(ca('city'), 0, .5, dur=7.6, off=40, fade=.15, fin=.05)
put(ca('insect'), 0, .25, dur=7.6, loop=True, fade=.15, fin=.05)
put(ca('car_driveby'), .8, .35, pan=-.3)
# ---- 7.6 the first penguin: cold whoosh + splash, then the cool world
put(ca('windy_swoosh'), 7.45, .3, dur=1.2); put(au('splash'), 7.65, .45)
put(sv('sw2'), 7.6, .45, dur=2.0, fade=.15)
put(au('under_hum'), 9.6, .08, dur=DUR - 9.6, loop=True, fade=1.0, fin=.5)
put(sv('sw3'), 9.6, .5, dur=6.6, fade=.2, fin=.2); put(sv('sw3'), 16.2, .5, dur=3.5, off=8.3, fade=.2)
put(au('bubbles_deep'), 16.3, .3)
put(sv('sw2'), 19.7, .4, dur=3.3, off=4.0, fade=.2)
put(au('water_amb'), 19.7, .45, dur=DUR - 19.7, off=5, fade=.8, fin=.4)
put(sv('sw1'), 23.0, .7, dur=2.2, off=3.4, fade=.15)
put(au('dive'), 31.35, .45)
put(ca('magic'), 34.5, .22)
# ---- music: «Discover» (Mixkit), from the first penguin; ducked under the voice
mus = load(au('music_587'))[int(13.5 * SR):][:N - int(7.6 * SR)].copy()
tm = np.arange(len(mus)) / SR + 7.6
duck = np.ones(len(mus))
for n, at in VO:
    d = len(load(vo(n))) / SR; a, b = at - .25, at + d + .2
    duck -= .5 * np.clip(np.minimum((tm - a) / .25, (b - tm) / .35), 0, 1)
env = np.clip((tm - 7.6) / .4, 0, 1) * .55 * duck * (1 + .35 * np.clip((tm - 33.5) / 1.5, 0, 1))
mix[int(7.6 * SR):int(7.6 * SR) + len(mus)] += mus * env[:, None]
# ---- narrator (on top, centred)
amb = mix.copy(); mix[:] = 0
for n, at in VO: put(vo(n), at, 1.0, fade=.01)
voc = mix.copy(); mix[:] = amb * .55 + voc * .95
t = np.arange(N) / SR
mix *= (np.clip(t / .05, 0, 1) * np.clip((DUR - t) / .45, 0, 1))[:, None]
mix /= max(np.abs(mix).max(), 1e-9); mix = np.tanh(mix * 1.1) / np.tanh(1.1) * .92
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes())
print('ok')
