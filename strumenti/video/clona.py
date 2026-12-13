"""Dà alle voci del doppiaggio il timbro di Roberto e di chi fa le domande (con il loro consenso).

python clona.py <cartella_openvoice> <cartella_checkpoint> <lingua> [<lingua> ...]

Parte dalle battute già sintetizzate da doppiaggio.py (montaggio/stem/voce-<lingua>/bNNN.mp3)
e cambia solo il timbro con il convertitore di OpenVoice V2, sul computer: nessun audio
esce verso servizi esterni. Il timbro di arrivo si ricava dalla voce originale in voci.wav
(risposte per Roberto, domande per chi intervista). Tempi e accelerazioni restano quelli di
doppiaggio.py, poi la voce viene rimontata e scritta in montaggio/stem/voce-<lingua>.wav.
"""
import json
import subprocess
import sys
import types
from pathlib import Path

import numpy as np

OV, CK = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(OV))
# il convertitore non usa la parte di testo di OpenVoice (che richiede librerie per il cinese)
testo = types.ModuleType("openvoice.text")
testo.text_to_sequence = None
sys.modules["openvoice.text"] = testo
import torch  # noqa: E402
from openvoice.api import OpenVoiceBaseClass, ToneColorConverter  # noqa: E402

QUI = Path(__file__).parent
sys.path.insert(0, str(QUI))
from doppiaggio import FFMPEG, SR, leggi, monta, scrivi  # noqa: E402

RADICE = QUI.parent.parent
STEM = RADICE / "montaggio" / "stem"
SR_OV = 22050
TAU = 0.3


def pezzi(x, sr, cartella, nome, lun=15):
    """Divide un audio lungo in pezzi da `lun` secondi per estrarre il timbro."""
    cartella.mkdir(parents=True, exist_ok=True)
    out = []
    for i in range(0, len(x) - sr * 3, sr * lun):
        f = cartella / f"{nome}-{i // (sr * lun):03d}.wav"
        scrivi(f, x[i:i + sr * lun], sr)
        out.append(str(f))
    return out


def battute_voce(battute, domanda):
    return [i for i, b in enumerate(battute) if b["domanda"] == domanda]


def main():
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    # il costruttore di OpenVoice non accetta enable_watermark: lo si salta e si spegne la filigrana a mano
    conv = ToneColorConverter.__new__(ToneColorConverter)
    OpenVoiceBaseClass.__init__(conv, str(CK / "config.json"), device=dev)
    conv.watermark_model = None
    conv.version = getattr(conv.hps, "_version_", "v1")
    conv.load_ckpt(str(CK / "checkpoint.pth"))
    lavoro = STEM / "clonazione"
    tutte = json.loads((QUI / "testi" / "battute.json").read_text(encoding="utf-8"))

    # timbro di arrivo, dalla voce originale
    orig = leggi(STEM / "voci.wav", SR_OV)
    arrivo = {}
    for nome, dom in (("roberto", False), ("intervista", True)):
        y = np.concatenate([orig[int(b["inizio"] * SR_OV):int(b["fine"] * SR_OV)]
                            for b in tutte["it"] if b["domanda"] == dom])
        arrivo[dom] = conv.extract_se(pezzi(y, SR_OV, lavoro / "rif", nome))

    for lingua in sys.argv[3:]:
        battute = tutte[lingua]
        sorgente = STEM / f"voce-{lingua}"
        uscita = STEM / f"voce-{lingua}-timbro"
        uscita.mkdir(exist_ok=True)
        clip = [None] * len(battute)
        for dom in (False, True):
            indici = battute_voce(battute, dom)
            # timbro di partenza: tutte le battute della stessa voce sintetica
            x = np.concatenate([leggi(sorgente / f"b{i:03d}.mp3", SR_OV) for i in indici])
            partenza = conv.extract_se(pezzi(x, SR_OV, lavoro / lingua, "sint" + ("D" if dom else "R")))
            for i in indici:
                wav = lavoro / lingua / f"b{i:03d}.wav"
                scrivi(wav, leggi(sorgente / f"b{i:03d}.mp3", SR_OV), SR_OV)
                f = uscita / f"b{i:03d}.wav"
                conv.convert(audio_src_path=str(wav), src_se=partenza, tgt_se=arrivo[dom],
                             output_path=str(f), tau=TAU)
                clip[i] = f
        voce, rapporti = monta(battute, clip)

        def rms_parlato(z):
            en = np.sqrt(np.convolve(z ** 2, np.ones(4800) / 4800, "same"))
            return np.sqrt(np.mean(z[en > 0.01] ** 2))
        voce *= rms_parlato(leggi(STEM / "voci.wav")) / (rms_parlato(voce) + 1e-9)
        voce = np.clip(voce, -0.98, 0.98)
        stereo = np.repeat(voce[:, None], 2, axis=1)
        subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                        "-c:a", "pcm_s24le", str(STEM / f"voce-{lingua}.wav")],
                       input=stereo.astype(np.float32).tobytes(), check=True)
        print(lingua, "fatto", flush=True)


if __name__ == "__main__":
    main()
