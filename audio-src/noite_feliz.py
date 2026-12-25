# Noite Feliz (Silent Night, F. X. Gruber, 1818 — domínio público)
# Arranjo sintetizado: caixinha de música + cordas suaves + baixo + sinos, com reverb.
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt
SR = 44100
rng = np.random.default_rng(7)
BPM = 76
Q = 60 / BPM  # duração da semínima

def hz(n):
    names = {'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
    s = names[n[0]] + (1 if '#' in n else 0)
    o = int(n[-1])
    return 440 * 2 ** ((s + 12*(o+1) - 69) / 12)

MEL = [('G4',1.5),('A4',.5),('G4',1),('E4',3),('G4',1.5),('A4',.5),('G4',1),('E4',3),
       ('D5',2),('D5',1),('B4',3),('C5',2),('C5',1),('G4',3),
       ('A4',2),('A4',1),('C5',1.5),('B4',.5),('A4',1),('G4',1.5),('A4',.5),('G4',1),('E4',3),
       ('A4',2),('A4',1),('C5',1.5),('B4',.5),('A4',1),('G4',1.5),('A4',.5),('G4',1),('E4',3),
       ('D5',2),('D5',1),('F5',1.5),('D5',.5),('B4',1),('C5',3),('E5',3),
       ('C5',1),('G4',1),('E4',1),('G4',1.5),('F4',.5),('D4',1),('C4',3)]
CH = {'C':['C3','G3','C4','E4'],'G7':['G2','F3','B3','D4'],'F':['F2','F3','A3','C4'],'Am':['A2','E3','A3','C4']}
BARS = ['C','C','C','C','G7','G7','C','C','F','F','C','C','F','F','C','C','G7','G7','C','Am','C','G7','C']
assert abs(sum(d for _,d in MEL) - 3*len(BARS)) < 1e-9

def env_ad(n, a, d):
    t = np.arange(n) / SR
    e = np.exp(-t / d)
    na = max(1, int(a*SR)); e[:na] *= np.linspace(0, 1, na)
    return e

def musicbox(f, dur, vel=1.0):
    n = int((dur + 3.0) * SR); t = np.arange(n) / SR
    parts = [(1,1.0,1.6),(2.0,.35,.9),(3.0,.12,.5),(4.16,.10,.35),(5.43,.06,.25),(6.8,.03,.15)]
    y = np.zeros(n)
    for r, a, d in parts:
        y += a * np.sin(2*np.pi*f*r*t + rng.uniform(0,6.28)) * np.exp(-t/d)
    click = rng.standard_normal(int(.004*SR)) * np.linspace(1,0,int(.004*SR)) * .15
    y[:len(click)] += click
    y[:int(.002*SR)] *= np.linspace(0,1,int(.002*SR))
    return y * vel * .22

def pad(freqs, dur):
    n = int((dur + 1.2) * SR); t = np.arange(n) / SR
    y = np.zeros(n)
    for f in freqs:
        for det in (-0.12, 0.0, 0.11):
            ff = f * 2 ** (det/12)
            # "saw" suave com poucos harmônicos
            for k in range(1, 7):
                y += np.sin(2*np.pi*ff*k*t + rng.uniform(0,6.28)) / (k**1.6)
    a, r = .9, 1.2
    e = np.ones(n); na = int(a*SR); e[:na] = np.linspace(0,1,na)**2
    nr = int(r*SR); e[-nr:] *= np.linspace(1,0,nr)**2
    return y * e * .010

def bass(f, dur):
    n = int((dur + .8) * SR); t = np.arange(n) / SR
    y = np.sin(2*np.pi*f*t) + .25*np.sin(4*np.pi*f*t)
    return y * env_ad(n, .02, 1.4) * .09

def sleigh(n_hits_dur):
    n = int(.35*SR)
    nz = rng.standard_normal(n)
    sos = butter(4, [6500, 12000], btype='band', fs=SR, output='sos')
    y = sosfilt(sos, nz) * env_ad(n, .003, .06)
    return y * .11

def chime(f):
    n = int(4*SR); t = np.arange(n)/SR
    y = sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t/d) for r,a,d in [(1,1,2.5),(2.76,.4,1.2),(5.4,.2,.6),(8.93,.1,.3)])
    return y*.06

def add(buf, x, at, pan=0.0):
    i = int(at*SR)
    if i >= buf.shape[1]: return
    j = min(buf.shape[1], i + len(x))
    l, r = np.cos((pan+1)*np.pi/4), np.sin((pan+1)*np.pi/4)
    buf[0, i:j] += x[:j-i]*l*1.41; buf[1, i:j] += x[:j-i]*r*1.41

verse = sum(d for _,d in MEL) * Q
intro = 3*Q*2
total = intro + verse*2 + 6
buf = np.zeros((2, int(total*SR)))

# intro: sinos e acorde de C
for k, n in enumerate(['G5','E5','C6','G5','E6','C6']):
    add(buf, chime(hz(n)), k*Q, pan=rng.uniform(-.6,.6))
add(buf, pad([hz(x) for x in CH['C']], intro), 0)

for v in range(2):
    t0 = intro + v*verse
    # melodia
    t = t0
    for n, d in MEL:
        f = hz(n) * 2  # oitava acima: timbre de caixinha
        add(buf, musicbox(f, d*Q, .9 + rng.uniform(-.08,.08)), t + rng.uniform(0,.008), pan=-.1)
        if v == 1:
            add(buf, musicbox(f*2, d*Q, .28), t + .012, pan=.35)   # brilho na segunda volta
        t += d*Q
    # harmonia
    for b, c in enumerate(BARS):
        tb = t0 + b*3*Q
        add(buf, pad([hz(x) for x in CH[c][1:]], 3*Q), tb)
        add(buf, bass(hz(CH[c][0]), 3*Q), tb)
        # arpejo leve de celesta nos tempos 2 e 3
        arp = CH[c][2:]
        for k, nn in enumerate(arp):
            add(buf, musicbox(hz(nn)*2, Q, .22), tb + (k+1)*Q, pan=.4 if k else -.4)
        if v == 1:
            for k in range(3):
                add(buf, sleigh(0) * (1 if k == 0 else .6), tb + k*Q + .02, pan=.5)
                pass

# final: acorde sustentado + sinos
tf = intro + verse*2
for k, n in enumerate(['C6','G5','E5','C5']):
    add(buf, chime(hz(n)), tf + k*.35, pan=rng.uniform(-.5,.5))

# reverb (IR estéreo sintetizado, 2.8 s)
irn = int(2.8*SR); ti = np.arange(irn)/SR
ir = rng.standard_normal((2, irn)) * np.exp(-ti/0.75)
sos = butter(2, 7000, btype='low', fs=SR, output='sos')
ir = sosfilt(sos, ir); ir[:, :int(.012*SR)] = 0
ir /= np.abs(ir).sum(axis=1, keepdims=True) ** .5 * 6
wet = np.stack([fftconvolve(buf[c], ir[c])[:buf.shape[1]] for c in range(2)])
out = buf*.75 + wet*.55

# fade final e normalização
nf = int(4*SR); out[:, -nf:] *= np.linspace(1, 0, nf)
out /= np.abs(out).max() / 0.89
import wave
pcm = (out.T * 32767).astype('<i2')
with wave.open('/tmp/noite.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print(f'{total:.1f}s')
