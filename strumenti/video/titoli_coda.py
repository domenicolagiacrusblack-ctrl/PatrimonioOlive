"""Titoli di coda del video: rende i fotogrammi con PIL e li codifica con ffmpeg.

Uso: python titoli_coda.py <lingua it|ja> <orizzontale|verticale> <uscita.mp4>
Stessi colori e caratteri delle animazioni (fondo #1b3421, giallo olio #c4d64c).
"""
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FFMPEG = r"C:\Users\domen\OneDrive\Desktop\Faster-Whisper-XXL_r192.3.4_windows\Faster-Whisper-XXL\ffmpeg.exe"
FONT_DIR = Path(r"C:\Users\domen\AppData\Local\Microsoft\Windows\Fonts")
JP_DIR = Path(__file__).with_name("font-jp")
FONDO = (27, 52, 33)
OLIO = (196, 214, 76)
CREMA = (242, 243, 235)
GRIGIO = (199, 203, 171)
FPS = 25
DURATA = 24.0

CREDITI = {
    "it": {
        "titolo": "L’olio di Corato",
        "blocchi": [
            ("Intervista a", ["Roberto D’Introno"]),
            ("A cura di", ["Domenico Giulio De Palma", "Mariagiulia Lotito", "Vito Strippoli"]),
            ("Un progetto del Servizio Civile Universale", ["If In Apulia APS"]),
            ("Musica", ["«Lucky Acoustic», Jesse Keller", "CC BY 3.0, da Jamendo"]),
            ("Immagini di repertorio", ["Jared Gulian, CC BY 3.0", "Quahadi Añtó, CC BY-SA 3.0",
                                        "Anna.Massini, CC BY-SA 4.0", "Wikimedia Commons",
                                        "Cesar Casanova, Attila Pergel", "e altri video Pexels"]),
            ("Versioni in altre lingue", ["voce generata con l’intelligenza artificiale"]),
            ("Licenza del video", ["CC BY-SA 4.0"]),
        ],
        "fine": "Corato, 2026",
    },
    "ja": {
        "titolo": "コラートのオリーブオイル",
        "blocchi": [
            ("インタビュー", ["ロベルト・ディントローノ", "Roberto D’Introno"]),
            ("制作", ["Domenico Giulio De Palma", "Mariagiulia Lotito", "Vito Strippoli"]),
            ("イタリア国民市民奉仕活動（Servizio Civile Universale）のプロジェクト", ["If In Apulia APS"]),
            ("音楽", ["「Lucky Acoustic」Jesse Keller", "CC BY 3.0（Jamendo）"]),
            ("資料映像", ["Jared Gulian, CC BY 3.0", "Quahadi Añtó, CC BY-SA 3.0",
                        "Anna.Massini, CC BY-SA 4.0", "Wikimedia Commons",
                        "Cesar Casanova, Attila Pergel", "ほかPexelsの映像"]),
            ("日本語の音声", ["AI による合成音声"]),
            ("映像のライセンス", ["CC BY-SA 4.0"]),
        ],
        "fine": "コラート、2026年",
    },
}


def font(nome, size, lingua):
    if lingua == "ja":
        f = {"titoli": "NotoSerifJP-Bold.otf", "testo": "NotoSansJP-Regular.otf", "forte": "NotoSansJP-Bold.otf"}[nome]
        return ImageFont.truetype(str(JP_DIR / f), size)
    f = {"titoli": "YoungSerif-Regular.ttf", "testo": "AtkinsonHyperlegibleNext.ttf", "forte": "AtkinsonHyperlegibleNext.ttf"}[nome]
    ft = ImageFont.truetype(str(FONT_DIR / f), size)
    if nome == "forte":
        try:
            ft.set_variation_by_axes([700])
        except Exception:
            pass
    return ft


def impagina(lingua, W):
    """Restituisce l'immagine alta con tutti i titoli e la y del centro della riga finale."""
    k = W / 1920 if W >= 1920 else W / 1080 * 1.4
    c = CREDITI[lingua]
    f_tit = font("titoli", int(92 * k), lingua)
    f_ruolo = font("forte", int(27 * k), lingua)
    f_nome = font("titoli", int(50 * k), lingua)
    f_fine = font("titoli", int(60 * k), lingua)
    righe = [("tit", c["titolo"], f_tit, CREMA, int(150 * k))]
    for ruolo, nomi in c["blocchi"]:
        righe.append(("ruolo", ruolo.upper() if lingua != "ja" else ruolo, f_ruolo, OLIO, int(26 * k)))
        for i, n in enumerate(nomi):
            righe.append(("nome", n, f_nome, CREMA if i == 0 or ruolo not in ("Musica", "音楽") else GRIGIO,
                          int(110 * k) if i == len(nomi) - 1 else int(18 * k)))
    righe.append(("fine", c["fine"], f_fine, OLIO, 0))
    larg_max = W - int(160 * k)
    alt = 0
    misure = []
    for tipo, testo, f, col, dopo in righe:
        # spezza a parole se troppo lungo (serve al verticale e al giapponese)
        linee = [testo]
        d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
        if d.textlength(testo, font=f) > larg_max:
            # in giapponese si può andare a capo tra i caratteri, ma non dentro le parole latine (nomi, titoli)
            parti = re.findall(r"[0-9A-Za-zÀ-ÿ’'.,()\-\u00a0]+ ?|.", testo) if lingua == "ja" else testo.split(" ")
            sep = "" if lingua == "ja" else " "
            linee, cur = [], ""
            for p in parti:
                prova = (cur + sep + p) if cur else p
                if d.textlength(prova, font=f) > larg_max and cur:
                    linee.append(cur)
                    cur = p
                else:
                    cur = prova
            linee.append(cur)
            linee = [x.strip() for x in linee]
        asc, desc = f.getmetrics()
        h = (asc + desc) * len(linee) + int((asc + desc) * 0.15) * (len(linee) - 1)
        misure.append((tipo, linee, f, col, dopo, h, asc + desc))
        alt += h + dopo
    img = Image.new("RGB", (W, alt + 10), FONDO)
    d = ImageDraw.Draw(img)
    y = 0
    y_fine = 0
    for tipo, linee, f, col, dopo, h, lh in misure:
        yy = y
        for ln in linee:
            spaz = int(f.size * 0.12) if tipo == "ruolo" and lingua != "ja" else 0
            if spaz:
                larg = sum(d.textlength(ch, font=f) for ch in ln) + spaz * (len(ln) - 1)
                x = (W - larg) / 2
                for ch in ln:
                    d.text((x, yy), ch, font=f, fill=col)
                    x += d.textlength(ch, font=f) + spaz
            else:
                d.text((W / 2, yy), ln, font=f, fill=col, anchor="ma")
            yy += lh + int(lh * 0.15)
        if tipo == "fine":
            y_fine = y + h / 2
        if tipo == "tit":
            # filetto giallo olio sotto il titolo
            lw = int(120 * k)
            d.rectangle([W / 2 - lw / 2, y + h + int(40 * k), W / 2 + lw / 2, y + h + int(40 * k) + max(3, int(5 * k))], fill=OLIO)
        y += h + dopo
    return img, y_fine


def main():
    lingua, formato, uscita = sys.argv[1], sys.argv[2], sys.argv[3]
    W, H = (1920, 1080) if formato == "orizzontale" else (1080, 1920)
    alto, y_fine = impagina(lingua, W)
    n = int(DURATA * FPS)
    t_fermo = DURATA - 3.5  # la riga finale si ferma al centro e resta
    y0 = -H  # inizio: tutto sotto lo schermo
    y1 = y_fine - H / 2
    cmd = [FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "12", "-pix_fmt", "yuv420p",
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", uscita]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        t = i / FPS
        u = min(1.0, t / t_fermo)
        # velocità costante con frenata morbida nell'ultimo 15%
        if u < 0.85:
            s = u / 0.85 * 0.9
        else:
            v = (u - 0.85) / 0.15
            s = 0.9 + 0.1 * (1 - (1 - v) ** 2)
        y = y0 + (y1 - y0) * s
        frame = Image.new("RGB", (W, H), FONDO)
        frame.paste(alto, (0, int(round(-y))))
        a = 1.0
        if t < 0.6:
            a = t / 0.6
        if a < 1:
            frame = Image.blend(Image.new("RGB", (W, H), FONDO), frame, a)
        p.stdin.write(frame.tobytes())
    p.stdin.close()
    p.wait()


if __name__ == "__main__":
    main()
