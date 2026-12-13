"""Tappeto musicale costante per tutta l'intervista e mix finale voce + musica.

python musica.py tappeto <brano.mp3> <uscita.wav>
python musica.py mix <voce.wav> <musica.wav> <uscita.wav> [lufs=-16]
"""
import json
import re
import subprocess
import sys

FFMPEG = r"C:\Users\domen\OneDrive\Desktop\Faster-Whisper-XXL_r192.3.4_windows\Faster-Whisper-XXL\ffmpeg.exe"
DURATA = 595.88
BRANO = 202.0  # durata di Lucky Acoustic
# Livelli in dB rispetto al brano: pieno su sigla e coda, medio sulle schede dei capitoli, basso sotto le voci.
PIENO, MEDIO, SOTTO = -9.0, -12.0, -19.0
SCHEDE = [(39.0, 43.0), (211.88, 215.88), (358.72, 362.72)]
INIZIO_VOCI, FINE_VOCI = 6.0, 566.88


def inviluppo(t):
    """Guadagno in dB per ogni istante (array numpy)."""
    import numpy as np
    db = np.full_like(t, SOTTO)
    db[t < INIZIO_VOCI - 1.0] = PIENO
    r = (t >= INIZIO_VOCI - 1.0) & (t < INIZIO_VOCI)
    db[r] = PIENO + (SOTTO - PIENO) * (t[r] - (INIZIO_VOCI - 1.0))
    r = (t >= FINE_VOCI - 1.2) & (t < FINE_VOCI)
    db[r] = SOTTO + (PIENO - SOTTO) * (t[r] - (FINE_VOCI - 1.2)) / 1.2
    db[t >= FINE_VOCI] = PIENO
    for a, b in SCHEDE:
        r = (t >= a - 0.1) & (t < a + 0.7)
        db[r] = SOTTO + (MEDIO - SOTTO) * (t[r] - (a - 0.1)) / 0.8
        db[(t >= a + 0.7) & (t < b - 0.4)] = MEDIO
        r = (t >= b - 0.4) & (t < b + 0.4)
        db[r] = MEDIO + (SOTTO - MEDIO) * (t[r] - (b - 0.4)) / 0.8
    return db


def tappeto(brano, uscita):
    """Tre passate del brano (0 s, 199 s, l'ultima finisce col video) con dissolvenze, poi l'inviluppo."""
    import numpy as np
    SR = 48000
    raw = subprocess.run([FFMPEG, "-v", "error", "-i", brano, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
    # toglie il silenzio all'inizio e alla fine del brano
    en = np.sqrt(np.convolve((x ** 2).mean(1), np.ones(2400) / 2400, "same"))
    vivo = np.where(en > 10 ** (-45 / 20))[0]
    x = x[vivo[0]:vivo[-1] - 8 * SR]  # senza la dissolvenza finale del brano: la fa il ciclo
    n = len(x)
    def fade(sig, dentro, fuori):
        sig = sig.copy()
        if dentro:
            k = int(dentro * SR); sig[:k] *= np.linspace(0, 1, k)[:, None]
        if fuori:
            k = int(fuori * SR); sig[-k:] *= np.linspace(1, 0, k)[:, None]
        return sig
    N = int(DURATA * SR)
    out = np.zeros((N + n, 2))
    # ripetizioni continue con dissolvenze incrociate di 4 s
    start = 0.0
    primo = True
    while start < DURATA:
        sig = fade(x, 0 if primo else 4, 4)
        i = int(start * SR)
        out[i:i + len(sig)] += sig[:max(0, len(out) - i)]
        start += n / SR - 4.0
        primo = False
    out = out[:N]
    t = np.arange(N) / SR
    out *= (10 ** (inviluppo(t) / 20))[:, None]
    k = int(5 * SR)  # dissolvenza finale sulla chiusura
    out[-k:] *= np.linspace(1, 0, k)[:, None]
    out = np.clip(out, -1, 1).astype(np.float32)
    subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    "-c:a", "pcm_s24le", uscita], input=out.tobytes(), check=True)


def misura(percorso, filtro=""):
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", percorso, "-af", (filtro + "," if filtro else "") +
                        "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S).group(0))


def mix(voce, musica, uscita, lufs=-16.0):
    pre = (f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo[v];"
           f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo[m];"
           f"[v][m]amix=inputs=2:normalize=0:duration=longest,atrim=0:{DURATA}")
    tmp = uscita + ".tmp.wav"
    subprocess.run([FFMPEG, "-v", "error", "-y", "-i", voce, "-i", musica, "-filter_complex", pre + "[o]",
                    "-map", "[o]", "-c:a", "pcm_s24le", tmp], check=True)
    m = misura(tmp)
    ln = (f"loudnorm=I={lufs}:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run([FFMPEG, "-v", "error", "-y", "-i", tmp, "-af", ln + ",aresample=48000", "-c:a", "pcm_s24le",
                    uscita], check=True)
    import os
    os.remove(tmp)


if __name__ == "__main__":
    if sys.argv[1] == "tappeto":
        tappeto(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == "mix":
        mix(sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5]) if len(sys.argv) > 5 else -16.0)
