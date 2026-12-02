"""Sound for «Пингвин идёт на работу» (Mixkit + the user's own SeaWorld sound). Usage: mix.py out.wav
Score: jazz + traffic on the commute → cold whoosh at the door → hum, water, the real SeaWorld sound, ambient music building to the emblem."""
import numpy as np, subprocess, sys, os, wave, json
H = os.path.dirname(os.path.abspath(__file__))
CA = os.path.join(H, '..', '..', 'cartoon', 'audio_src'); AU = os.path.join(H, '..', 'audio'); SV = os.path.join(H, '..', 'src')
SR = 44100; DUR = 30.1; N = int(SR * DUR)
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
# ---- 0–7.9 morning mirror + commute: playful jazz from the first frame
mj = load(au('music_820'))[int(2.0 * SR):][:int(8.05 * SR)].copy(); f = int(.3 * SR); mj[-f:] *= np.linspace(1, 0, f)[:, None]
mix[:len(mj)] += mj * .5
put(ca('birds'), 0, .18, dur=3.0, fade=.3)
put(ca('magic'), 1.5, .12, dur=.8, fade=.2)
put(ca('city'), 3.0, .35, dur=4.9, off=40, fade=.2, fin=.15)
put(ca('insect'), 3.0, .2, dur=4.9, loop=True, fade=.2, fin=.15)
# ---- 7.9 into the cave: cold whoosh, hum, mist; ambient music builds to the end
put(ca('windy_swoosh'), 7.75, .35, dur=1.4)
put(au('under_hum'), 7.9, .09, dur=DUR - 7.9, loop=True, fade=1.0, fin=.5)
put(sv('sw3'), 7.9, .3, dur=3.0, off=0.5, fade=.2, fin=.4)
put(sv('sw3'), 10.9, .55, dur=2.5, off=2.5, fade=.2); put(sv('sw3'), 13.4, .55, dur=2.8, off=8.5, fade=.2)
put(au('bubbles_deep'), 13.5, .35)
put(au('dive'), 16.15, .5); put(sv('sw2'), 16.2, .5, dur=2.0, fade=.15)
put(sv('sw1'), 18.2, .7, dur=2.4, off=3.8, fade=.15)
put(au('water_amb'), 16.2, .6, dur=DUR - 16.2, off=5, fade=.8, fin=.4)
put(sv('sw2'), 20.6, .45, dur=2.2, off=4.0, fade=.3)
put(sv('sw1'), 22.8, .5, dur=2.9, off=0.0, fade=.3)
mus = load(au('music_593'))[int(20.0 * SR):][:N - int(8.3 * SR)].copy()
tm = np.arange(len(mus)) / SR
env = np.clip(tm / 1.2, 0, 1) * (.45 + .4 * np.clip((tm - 6) / 10, 0, 1))
mix[int(8.3 * SR):int(8.3 * SR) + len(mus)] += mus * env[:, None] * .9
put(ca('pop'), 23.4, .25)
put(ca('magic'), 27.6, .25)
t = np.arange(N) / SR
mix *= (np.clip(t / .05, 0, 1) * np.clip((DUR - t) / .45, 0, 1))[:, None]
mix /= max(np.abs(mix).max(), 1e-9); mix = np.tanh(mix * 1.2) / np.tanh(1.2) * .92
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes())
print('ok')
