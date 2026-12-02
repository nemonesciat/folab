"""Station jingles made from nothing: Haixin Dongtai's march fanfares (the user, 22 Nov 2026: "a little patriotic jingle
too, giving the sense of a revolutionary broadcast"; of the three takes, "i like all of those"). Brass, a band organ's
reeds, snare rolls, bass drum and cymbal, synthesized here with numpy; the tunes are FOLab's own on a five-note scale
(B-flat: Bb C D F G), not any anthem or song. `jingle(key)` gives one ('P', 'Q', 'S') as heard on an old radio, mono at
RATE; the same every time (fixed seeds)."""
import numpy as np

import radiofx

R = RATE = 24000
rng = np.random.default_rng(7)


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12.0)


def env(n, attack, decay, sustain, release):
    """an ADSR shape n samples long (seconds for the parts)."""
    a, d, r = int(attack * R), int(decay * R), int(release * R)
    e = np.full(n, sustain)
    e[:a] = np.linspace(0, 1, a, endpoint=False)
    e[a:a + d] = np.linspace(1, sustain, len(e[a:a + d]), endpoint=False)
    if r and n > r:
        e[-r:] *= np.linspace(1, 0, r)
    return e


def brass(f, secs, bright=1.0, vib=0.004):
    """a brass note: harmonics that open up as it's blown (the bright part rises with the attack), a little vibrato."""
    n = int(secs * R)
    t = np.arange(n) / R
    e = env(n, 0.04, 0.12, 0.75, min(0.08, secs / 3))
    lift = np.minimum(1, t / 0.07)                      # the brassy opening of the tone
    ph = 2 * np.pi * f * (t + vib / (2 * np.pi * 5.5) * np.sin(2 * np.pi * 5.5 * t) * (t > 0.15))
    out = np.zeros(n)
    for k in range(1, 14):
        if f * k > R / 2 - 500:
            break
        amp = (1.0 / k ** 0.9) * (lift ** (k * 0.35 * bright) if k > 2 else 1)
        out += amp * np.sin(k * ph)
    return out * e


def reed(f, secs):
    """a band organ's reed pipe: a soft square, a quick tremolo."""
    n = int(secs * R)
    t = np.arange(n) / R
    e = env(n, 0.02, 0.05, 0.85, min(0.06, secs / 3)) * (1 + 0.12 * np.sin(2 * np.pi * 7 * t))
    out = sum(np.sin(2 * np.pi * f * k * t) / k for k in (1, 3, 5, 7, 9))
    return out * e


def snare(secs, loud=1.0):
    n = int(secs * R)
    x = rng.standard_normal(n)
    x = np.convolve(x, [1, -0.6], mode='same')          # brighter
    return x * np.exp(-np.arange(n) / (0.045 * R)) * loud


def bass_drum(secs, loud=1.0):
    n = int(secs * R)
    t = np.arange(n) / R
    f = 45 + 70 * np.exp(-t / 0.05)
    return np.sin(2 * np.pi * np.cumsum(f) / R) * np.exp(-t / 0.25) * loud


def cymbal(secs, loud=1.0):
    n = int(secs * R)
    x = rng.standard_normal(n)
    x = x - np.convolve(x, np.ones(6) / 6, mode='same')
    return x * np.exp(-np.arange(n) / (0.9 * R)) * loud


def add(buf, at, x, gain=1.0):
    i = int(at * R)
    end = min(len(buf), i + len(x))
    buf[i:end] += gain * x[:end - i]


def roll(buf, at, secs, start=0.15, end=0.6):
    """a snare roll rising: strokes every 1/24 s."""
    k, step = 0, 1.0 / 24
    while k * step < secs:
        add(buf, at + k * step, snare(0.08), start + (end - start) * k * step / secs)
        k += 1


# The tune: FOLab's own, on a five-note scale (B-flat: Bb C D F G), the way a march of that kind sounds without being
# any particular one. (note, beats); a rest is None. Notes as MIDI numbers.
Bb, C, D_, F, G = 58, 60, 62, 65, 67
UP = 12
TUNES = {
    'P': [(F, 0.5), (G, 0.5), (Bb + UP, 1), (G, 0.5), (Bb + UP, 0.5), (C + UP, 1), (D_ + UP, 0.75), (C + UP, 0.25),
          (Bb + UP, 0.5), (G, 0.5), (F, 0.5), (G, 0.5), (Bb + UP, 2.5)],
    'Q': [(D_, 0.5), (F, 0.5), (G, 0.75), (F, 0.25), (G, 0.5), (Bb + UP, 0.5), (C + UP, 1.5), (D_ + UP, 0.5),
          (F + UP, 1), (D_ + UP, 0.5), (C + UP, 0.5), (Bb + UP, 2.5)],
    'S': [(Bb, 0.5), (D_, 0.5), (F, 1), (F, 0.5), (G, 0.5), (Bb + UP, 1), (G, 0.5), (F, 0.5), (D_, 1),
          (F, 0.5), (G, 0.5), (Bb + UP, 2.5)],
}
TAKES = [('P', 'P. Brass band: snare roll, then the fanfare climbing to a held top note', 'brass', 120),
         ('Q', 'Q. Band organ and brass, a brisker march', 'organ', 132),
         ('S', 'S. Full band, slower and grander, a cymbal at the end', 'brass', 108)]


def bass_line(notes, beat):
    """the tonic and fifth under the tune, on the beat."""
    total = sum(b for _n, b in notes)
    out = []
    t = 0.0
    k = 0
    while t < total - 0.01:
        out.append(((Bb - UP) if k % 2 == 0 else (F - UP), 1.0))
        t += 1
        k += 1
    return out


def make(key, kind, bpm):
    beat = 60.0 / bpm
    notes = TUNES[key]
    lead_in = 1.0 if key != 'Q' else 0.5               # beats of drum roll first
    total = (lead_in + sum(b for _n, b in notes)) * beat + 1.2
    buf = np.zeros(int(total * R))
    roll(buf, 0, lead_in * beat)
    t = lead_in * beat
    for n, b in notes:
        secs = b * beat
        if n is None:
            t += secs
            continue
        long = min(secs * 0.92 + (0.6 if b >= 2 else 0), total - t - 0.05)
        if kind == 'organ':
            add(buf, t, reed(hz(n), long), 0.5)
            add(buf, t, brass(hz(n - 12), long, 0.7), 0.35)
        else:
            add(buf, t, brass(hz(n), long), 0.55)
            add(buf, t, brass(hz(n - 5 if n - 5 in (Bb, C, D_, F, G, Bb + UP - 12) else n - 4), long, 0.8), 0.25)   # a lower part
        t += secs
    # bass and drums on the beat, the last note marked
    t0 = lead_in * beat
    for k, (n, b) in enumerate(bass_line(notes, beat)):
        at = t0 + k * beat
        add(buf, at, brass(hz(n), beat * 0.6, 0.5), 0.35)
        add(buf, at, bass_drum(0.4), 0.5 if k % 2 == 0 else 0.3)
        if k % 2 == 1:
            add(buf, at, snare(0.12), 0.35)
    end = t0 + (sum(b for _n, b in notes) - notes[-1][1]) * beat
    add(buf, end, bass_drum(0.6), 0.8)
    if key == 'S':
        add(buf, end, cymbal(1.6), 0.25)
    else:
        roll(buf, end + 0.05, notes[-1][1] * beat * 0.8, 0.1, 0.35)
    return buf / (np.max(np.abs(buf)) + 1e-9) * 0.8


def on_air(x, seed):
    """radiofx's old set, with less of the limiter (it's made for speech and pumps music)."""
    keep = (radiofx.SQUEEZE, radiofx.DRIVE)
    radiofx.SQUEEZE, radiofx.DRIVE = 0.15, 1.6
    try:
        return radiofx.air(x, R, seed=seed)
    finally:
        radiofx.SQUEEZE, radiofx.DRIVE = keep




def jingle(key):
    """One of the takes, on the radio."""
    global rng
    rng = np.random.default_rng(7 + ord(key))
    k = next(t for t in TAKES if t[0] == key)
    return on_air(make(k[0], k[2], k[3]), seed=ord(key)).astype(np.float32)


KEYS = [t[0] for t in TAKES]
