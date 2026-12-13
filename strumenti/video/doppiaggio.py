"""Doppiaggio con voce sintetica dell'intervista (con il consenso di Roberto).

python doppiaggio.py <lingua> <voci.wav> <uscita.wav>

Voci sintetiche standard di edge-tts: a Microsoft arriva solo il testo tradotto, che è comunque
pubblico. Il timbro delle persone vere lo mette dopo clona.py, sul computer.
Ogni battuta parte quando parte l'originale; se è più lunga dello spazio disponibile viene accelerata
(al massimo 1,45 volte), altrimenti resta alla sua velocità naturale.
"""
import asyncio
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

FFMPEG = r"C:\Users\domen\OneDrive\Desktop\Faster-Whisper-XXL_r192.3.4_windows\Faster-Whisper-XXL\ffmpeg.exe"
QUI = Path(__file__).parent
SR = 48000
DURATA = 595.88
# Voci di partenza, entrambe maschili (Roberto, chi fa le domande): clona.py poi dà a ognuna
# il timbro della persona vera. Dove c'è una sola voce maschile standard la usano tutte e due.
EDGE = {"en": ("en-GB-RyanNeural", "en-GB-ThomasNeural"),
        "fr": ("fr-FR-HenriNeural", "fr-FR-YvesNeural"),
        "es": ("es-ES-AlvaroNeural", "es-ES-AlvaroNeural"),
        "ar": ("ar-SA-HamedNeural", "ar-SA-HamedNeural"),
        "ja": ("ja-JP-KeitaNeural", "ja-JP-KeitaNeural"),
        "ro": ("ro-RO-EmilNeural", "ro-RO-EmilNeural"),
        "sq": ("sq-AL-IlirNeural", "sq-AL-IlirNeural"),
        "uk": ("uk-UA-OstapNeural", "uk-UA-OstapNeural")}
def leggi(percorso, sr=SR):
    raw = subprocess.run([FFMPEG, "-v", "error", "-i", str(percorso), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def scrivi(percorso, x, sr=SR):
    subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-",
                    "-c:a", "pcm_s16le", str(percorso)], input=x.astype(np.float32).tobytes(), check=True)


def accelera(x, fattore):
    if fattore <= 1.001:
        return x
    with tempfile.TemporaryDirectory() as d:
        a, b = Path(d) / "a.wav", Path(d) / "b.wav"
        scrivi(a, x)
        filtri = []
        f = fattore
        while f > 2.0:
            filtri.append("atempo=2.0")
            f /= 2.0
        filtri.append(f"atempo={f:.4f}")
        subprocess.run([FFMPEG, "-v", "error", "-y", "-i", str(a), "-af", ",".join(filtri), str(b)], check=True)
        return leggi(b)


def taglia_silenzi(x, soglia_db=-45):
    en = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same"))
    v = np.where(en > 10 ** (soglia_db / 20))[0]
    if len(v) == 0:
        return x
    return x[max(0, v[0] - 1200):min(len(x), v[-1] + 2400)]


async def _edge(testo, voce, f, rate="+0%"):
    import edge_tts
    await edge_tts.Communicate(testo, voce, rate=rate).save(str(f))


def sintesi_edge(battute, lingua, cartella):
    uomo, chiede = EDGE[lingua]
    clip = []
    for i, b in enumerate(battute):
        f = Path(cartella) / f"b{i:03d}.mp3"
        voce = chiede if b["domanda"] else uomo
        fine_max = battute[i + 1]["inizio"] - 0.15 if i + 1 < len(battute) else 566.6
        spazio = max(0.5, fine_max - b["inizio"])
        rate = 0
        for passaggio in range(2):
            for tentativo in range(5):
                try:
                    asyncio.run(_edge(b["testo"], voce, f, f"+{rate}%"))
                    break
                except Exception:
                    if tentativo == 4:
                        raise
            dur = len(taglia_silenzi(leggi(f))) / SR
            if dur <= spazio * 1.03 or passaggio == 1:
                break
            # troppo lunga: la fa dire più veloce al sintetizzatore (al massimo +45%)
            rate = min(45, int((dur / spazio - 1) * 100) + 4)
        clip.append(f)
    return clip


def monta(battute, clip):
    out = np.zeros(int(DURATA * SR) + SR * 5)
    rapporti = []
    for i, (b, f) in enumerate(zip(battute, clip)):
        x = taglia_silenzi(leggi(f))
        inizio = b["inizio"]
        # spazio: fino all'inizio della battuta dopo (meno un respiro), ma non oltre la fine delle voci
        fine_max = battute[i + 1]["inizio"] - 0.15 if i + 1 < len(battute) else 566.6
        spazio = max(0.5, fine_max - inizio)
        dur = len(x) / SR
        fattore = 1.0
        if dur > spazio:
            fattore = min(1.45, dur / spazio)
            x = accelera(x, fattore)
        massimo = int((spazio + (0.25 if fattore >= 1.45 else 0)) * SR)
        if len(x) > massimo:  # caso raro: dissolve la coda
            x = x[:massimo]
            k = min(len(x), int(0.15 * SR))
            x[-k:] *= np.linspace(1, 0, k)
        i0 = int(inizio * SR)
        out[i0:i0 + len(x)] += x
        rapporti.append(round(fattore, 2))
    return out[:int(DURATA * SR)], rapporti


def main():
    lingua, voci, uscita = sys.argv[1], sys.argv[2], sys.argv[3]
    battute = json.loads((QUI / "testi" / "battute.json").read_text(encoding="utf-8"))[lingua]
    cartella = Path(uscita).with_suffix("")
    cartella.mkdir(parents=True, exist_ok=True)
    clip = sintesi_edge(battute, lingua, cartella)
    voce, rapporti = monta(battute, clip)
    # stessa intensità della voce originale
    orig = leggi(voci)
    def rms_parlato(z):
        en = np.sqrt(np.convolve(z ** 2, np.ones(4800) / 4800, "same"))
        return np.sqrt(np.mean(z[en > 0.01] ** 2))
    voce *= rms_parlato(orig) / (rms_parlato(voce) + 1e-9)
    voce = np.clip(voce, -0.98, 0.98)
    stereo = np.repeat(voce[:, None], 2, axis=1)
    subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    "-c:a", "pcm_s24le", uscita], input=stereo.astype(np.float32).tobytes(), check=True)
    accel = [r for r in rapporti if r > 1.0]
    print(lingua, "battute", len(battute), "accelerate", len(accel), "max", max(rapporti))


if __name__ == "__main__":
    main()
