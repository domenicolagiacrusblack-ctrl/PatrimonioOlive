"""Sottotitoli (VTT) e battute (JSON) dell'intervista in tutte le lingue.

Ingresso: testi/<lingua>.txt (una riga per segmento di Whisper; "D " = domanda,
"+" = unisci alla riga prima) e testi/tempi.json (inizio e fine di ogni segmento).
Uscita: docs/video/sottotitoli/intervista.<lingua>.vtt e testi/battute.json.
"""
import json
import re
from pathlib import Path

QUI = Path(__file__).parent
RADICE = QUI.parent.parent
LINGUE = ["it", "en", "fr", "es", "ar", "ro", "sq", "uk", "ja"]
MUSICA = {"it": "[Musica]", "en": "[Music]", "fr": "[Musique]", "es": "[Música]", "ar": "[موسيقى]",
          "ro": "[Muzică]", "sq": "[Muzikë]", "uk": "[Музика]", "ja": "［音楽］"}
FINE_VOCI = 566.88


def battute(lingua):
    """Lista di dict {inizio, fine, domanda, testo} con le righe '+' unite."""
    tempi = json.loads((QUI / "testi" / "tempi.json").read_text(encoding="utf-8"))
    righe = (QUI / "testi" / f"{lingua}.txt").read_text(encoding="utf-8").splitlines()
    assert len(righe) == len(tempi), (lingua, len(righe), len(tempi))
    out = []
    for (a, b), r in zip(tempi, righe):
        if r.strip() == "+":
            out[-1]["fine"] = b
            continue
        dom = r.startswith("D ")
        out.append({"inizio": a, "fine": b, "domanda": dom, "testo": r[2:] if dom else r})
    return out


def larghezza(lingua):
    return 18 if lingua == "ja" else 42  # 18: due righe giapponesi stanno anche sul telefono in verticale


JA_DOPO = set("）」』をがはへ")
JA_DOPO2 = set("にでの")
JA_PRIMA = set("「（『")


def unita_e_costi(testo, lingua):
    """Pezzi minimi e, per ogni confine tra pezzi, quanto costa tagliare lì (0 = ottimo)."""
    if lingua == "ja":
        u = list(testo)
        costi = []
        for i in range(1, len(u)):
            if u[i - 1] in "、。！？":
                costi.append(0)
            elif u[i - 1] in JA_DOPO or u[i] in JA_PRIMA:
                costi.append(25)
            elif u[i - 1] in JA_DOPO2:
                costi.append(80)
            elif "\u3040" <= u[i - 1] <= "\u309f" and not ("\u3040" <= u[i] <= "\u309f") and u[i] not in "ー、。":
                costi.append(60)  # da hiragana a kanji o katakana: di solito confine tra parole
            else:
                costi.append(400)
        return u, costi, ""
    u = testo.split(" ")
    costi = []
    for i in range(1, len(u)):
        w = u[i - 1]
        if re.search(r"[.;:?!]$", w) or w.endswith("»") or w.endswith("”"):
            costi.append(0)
        elif w.endswith(","):
            costi.append(10)
        elif re.fullmatch(r"(e|o|di|a|da|in|con|su|per|tra|fra|il|lo|la|i|gli|le|un|una|che|the|a|an|of|to|and|de|la|le|les|el|los|las|y|que|și|de|la|cu|e|të|në|me|і|й|в|з|у|на|та|до|по)", w, re.I):
            costi.append(60)
        else:
            costi.append(20)
    return u, costi, " "


def dividi(testo, lingua, n, massimo):
    """Divide in n pezzi equilibrati (programmazione dinamica), ognuno <= massimo se possibile."""
    u, costi, sep = unita_e_costi(testo, lingua)
    if n <= 1 or len(u) < n:
        return [testo]
    pref = [0]
    for x in u:
        pref.append(pref[-1] + len(x) + len(sep))
    def lung(i, j):
        return pref[j] - pref[i] - len(sep)
    tot = lung(0, len(u))
    obiettivo = tot / n
    INF = float("inf")
    import functools

    @functools.lru_cache(None)
    def best(i, k):
        if k == 1:
            L = lung(i, len(u))
            return ((L - obiettivo) ** 2 + (10 ** 6 if L > massimo else 0), (len(u),))
        migliore = (INF, ())
        for j in range(i + 1, len(u) - k + 2):
            L = lung(i, j)
            c = (L - obiettivo) ** 2 + (10 ** 6 if L > massimo else 0) + costi[j - 1] * 4
            if c >= migliore[0]:
                if L > obiettivo * 2:
                    break
                continue
            r = best(j, k - 1)
            if c + r[0] < migliore[0]:
                migliore = (c + r[0], (j,) + r[1])
        return migliore
    tagli = (0,) + best(0, n)[1]
    return [sep.join(u[tagli[k]:tagli[k + 1]]).strip() for k in range(n)]


def spezza(testo, lingua, max_cue):
    import math
    n = max(1, math.ceil(len(testo) / max_cue))
    return dividi(testo, lingua, n, max_cue)


def due_righe(testo, lingua):
    w = larghezza(lingua)
    if len(testo) <= w:
        return testo
    return "\n".join(dividi(testo, lingua, 2, w + 4))


def ts(s):
    h, r = divmod(s, 3600)
    m, r = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{r:06.3f}"


def cues(lingua):
    out = [(0.4, 5.6, MUSICA[lingua], False)]
    bb = battute(lingua)
    max_cue = larghezza(lingua) * 2
    for i, b in enumerate(bb):
        pezzi = spezza(b["testo"], lingua, max_cue)
        durata = b["fine"] - b["inizio"]
        tot = sum(len(p) for p in pezzi)
        t = b["inizio"]
        for p in pezzi:
            d = durata * len(p) / tot
            out.append((t, t + d, p, b["domanda"]))
            t += d
    out.append((FINE_VOCI + 0.3, 590.5, MUSICA[lingua], False))
    # durata minima 1 s senza sovrapporsi alla successiva
    fin = []
    for j, (a, b, testo, dom) in enumerate(out):
        nxt = out[j + 1][0] if j + 1 < len(out) else 10 ** 6
        b = min(max(b, a + 1.0), nxt - 0.04) if b < nxt else nxt - 0.04
        fin.append((a, b, testo, dom))
    return fin


def vtt(lingua):
    righe = ["WEBVTT", "", "NOTE", "Intervista a Roberto D’Introno. Le domande sono in corsivo.", ""]
    for n, (a, b, testo, dom) in enumerate(cues(lingua), 1):
        t = due_righe(testo, lingua)
        t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        if dom:
            t = "\n".join(f"<i>{r}</i>" for r in t.split("\n"))
        righe += [str(n), f"{ts(a)} --> {ts(b)}" + (" line:85%" if False else ""), t, ""]
    return "\n".join(righe)


def main():
    dest = RADICE / "docs" / "video" / "sottotitoli"
    dest.mkdir(parents=True, exist_ok=True)
    tutte = {}
    for l in LINGUE:
        (dest / f"intervista.{l}.vtt").write_text(vtt(l), encoding="utf-8")
        tutte[l] = battute(l)
    (QUI / "testi" / "battute.json").write_text(json.dumps(tutte, ensure_ascii=False, indent=1), encoding="utf-8")
    print("ok", {l: len(tutte[l]) for l in LINGUE})


if __name__ == "__main__":
    main()
