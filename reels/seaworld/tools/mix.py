"""Sound for «Даже пингвину жарко» (Mixkit + the user's own SeaWorld sound). Usage: mix.py out.wav
Score: heat (traffic, cicadas, no music) → chat → 0.4 s near-silence → cold inside (hum, water, real room tone) → music enters on the reveal and builds to the end card."""
import numpy as np, subprocess, sys, os, wave, json
H = os.path.dirname(os.path.abspath(__file__))
CA = os.path.join(H, '..', '..', 'cartoon', 'audio_src'); AU = os.path.join(H, '..', 'audio'); SV = os.path.join(H, '..', 'src')
SR = 44100; DUR = 32.5; N = int(SR * DUR)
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
# ---- HEAT 0–13.4: traffic + cicadas, no music
put(ca('city'), 0, .55, dur=13.4, off=40, fade=.35, fin=.05)
put(ca('insect'), 0, .28, dur=13.4, loop=True, fade=.35, fin=.05)
put(ca('car_driveby'), .5, .45, pan=-.3); put(ca('car_driveby'), 2.4, .25, pan=.4)
# chat insert 6.6–13.8
C0 = 6.6
TT = json.load(open(os.path.join(H, '..', 'chat', 'type_times.json')))
for k, tt in enumerate(TT):
    if k < 19 or k % 2 == 0: put(ca('click'), C0 + tt, .18, pan=.1)
put(ca('msg_pop'), C0 + 1.5, .8); put(ca('msg_pop'), C0 + 3.7, .8)
put(ca('msg_pop'), C0 + 5.0, .9); put(ca('msg_pop'), C0 + 6.0, .9); put(ca('correct'), C0 + 6.05, .22)
# ---- 13.4–13.8 near-silence, then the cold: cave → aquarium
put(au('under_hum'), 13.8, .09, dur=DUR - 13.8, loop=True, fade=1.0, fin=.6)
put(sv('sw3'), 13.8, .55, dur=4.5, fade=.2, fin=.4); put(sv('sw3'), 18.3, .55, dur=3.3, off=8.3, fade=.2)
put(ca('windy_swoosh'), 13.65, .22, dur=1.2)
put(au('bubbles_deep'), 18.4, .35)
# penguin under water, kings, pink Antarctica — the user's real sound under it
put(au('dive'), 21.55, .5); put(sv('sw2'), 21.6, .5, dur=2.0, fade=.15)
put(sv('sw1'), 23.6, .7, dur=2.6, off=3.8, fade=.15)
put(au('water_amb'), 21.6, .6, dur=DUR - 21.6, off=5, fade=.8, fin=.4)
put(sv('sw2'), 26.2, .45, dur=3.3, off=4.0, fade=.4)
# ---- music: enters on the reveal, quiet, builds into the end card (Mixkit «Opalescent»)
mus = load(au('music_593'))[int(17.0 * SR):][:N - int(13.8 * SR)].copy()
tm = np.arange(len(mus)) / SR
env = np.clip(tm / 1.5, 0, 1) * (.35 + .45 * np.clip((tm - 6) / 10, 0, 1))
mix[int(13.8 * SR):int(13.8 * SR) + len(mus)] += mus * env[:, None] * .9
put(ca('magic'), 29.8, .25)
t = np.arange(N) / SR
mix *= (np.clip(t / .05, 0, 1) * np.clip((DUR - t) / .45, 0, 1))[:, None]
mix /= max(np.abs(mix).max(), 1e-9); mix = np.tanh(mix * 1.2) / np.tanh(1.2) * .92
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes())
print('ok')
