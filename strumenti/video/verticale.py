"""Versione verticale (1080x1920) dell'intervista, per i telefoni e per i social.

python verticale.py <lingua it|ja> <video-pulito.mp4> <titoli-verticali.mp4> <uscita.mp4> [--sottotitoli]

Composizione: fascia alta con la domanda in corso, quadrato 1080x1080 al centro preso dal video
senza ingrandirlo, fascia bassa con nome e parole chiave. Sigla, schede dei capitoli e chiusura
restano intere al centro. Con --sottotitoli i sottotitoli sono impressi nell'immagine (copia social).
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FFMPEG = r"C:\Users\domen\OneDrive\Desktop\Faster-Whisper-XXL_r192.3.4_windows\Faster-Whisper-XXL\ffmpeg.exe"
QUI = Path(__file__).parent
FONT_DIR = Path(r"C:\Users\domen\AppData\Local\Microsoft\Windows\Fonts")
JP = QUI / "font-jp"
W, H, FPS = 1080, 1920, 25
DURATA_FRAME = 14897
FONDO = (23, 47, 30)  # come esce dalla decodifica delle grafiche (27, 52, 33)
OLIO = (196, 214, 76)
CREMA = (242, 243, 235)
SCURO = (38, 41, 18)
Y_QUADRO = 420
GRAFICHE = [(0.0, 6.0), (39.0, 43.0), (211.88, 215.88), (358.72, 362.72), (590.88, 600.0)]
CODA = (566.88, 590.88)

DOMANDE_T = [6.00, 43.00, 94.44, 137.60, 215.88, 302.96, 344.16, 362.72, 404.96, 473.36, 499.96, 534.48]
TESTI = {
    "it": {
        "etichetta": "DOMANDA {n} / 12",
        "domande": [
            "Chi sei, e che rapporto hai con gli olivi?",
            "A novembre, in campagna, cosa senti?",
            "Raccontaci una giornata di raccolta, dall’alba al frantoio.",
            "Cosa è cambiato rispetto a quando raccoglievano i tuoi nonni?",
            "Cosa succede quando porti le olive al frantoio?",
            "Come capisci se l’olio è buono?",
            "A casa tua c’è un’usanza per l’olio nuovo?",
            "Come spiegheresti la Coratina a chi non l’ha mai assaggiata?",
            "La regola europea sugli steroli: cosa ha voluto dire a Corato?",
            "Cosa diresti a chi pensa di lasciar perdere gli olivi di famiglia?",
            "Cos’è l’oggetto che hai portato, e da dove viene?",
            "C’è una parola, anche in dialetto, che riassume la raccolta?",
        ],
        "nome": ("Roberto D’Introno", "Programmatore, olivi di famiglia a Corato"),
        "parole": [
            (25.48, "In campagna da quando aveva", "6 anni"),
            (52.36, "A novembre si sente l’odore della", "rugiada"),
            (68.20, "Il legno scosso sa di", "noccioline"),
            (113.84, "I teli sono già stesi", "alle 7"),
            (161.68, "I teli di cotone ora sono di", "nylon"),
            (187.20, "Quando in campagna veniva", "la nonna"),
            (239.28, "Al frantoio, prima di tutto", "la doppia pesata"),
            (285.56, "Al frantoio, occhio alla", "valvola"),
            (312.00, "Più è buono, più è", "verde"),
            (352.00, "Il test dell’olio nuovo", "cime di rape"),
            (379.72, "Appena fatto, con gli ingredienti", "fa a cazzotti"),
            (433.16, "Le olive di Corato finiscono nell’", "olio da taglio"),
            (497.12, "Lasciare gli olivi è lasciare le", "radici"),
            (504.56, "L’oggetto che ha portato", "l’Oki"),
            (539.88, "La parola di inizio raccolta", "Dèu gràzzie"),
        ],
        "capitoli": {},
    },
    "ja": {
        "etichetta": "質問 {n} / 12",
        "domande": [
            "自己紹介と、オリーブの木との関わりは？",
            "11月の畑では、何を感じますか？",
            "収穫の一日を教えてください。夜明けから搾油所まで。",
            "祖父母の時代と比べて、何が変わりましたか？",
            "オリーブを搾油所に持っていくと、何が起きますか？",
            "オイルがおいしいかどうか、どう見分けますか？",
            "家では、新しいオイルの習わしがありますか？",
            "食べたことのない人に、コラティーナをどう説明しますか？",
            "ステロールに関するヨーロッパの規則は、コラートにとって何を意味しましたか？",
            "家のオリーブの木をやめようと考えている人に、何と言いますか？",
            "持ってきたものは何ですか？ どこから来たものですか？",
            "方言で、収穫を表す言葉はありますか？",
        ],
        "nome": ("ロベルト・ディントローノ", "プログラマー。コラートに家族のオリーブ畑"),
        "parole": [
            (25.48, "畑に通い始めたのは", "6歳"),
            (52.36, "11月に感じるのは", "朝露のにおい"),
            (68.20, "揺れる木のにおいは", "ピーナッツ"),
            (113.84, "ネットを広げ終わるのは", "7時"),
            (161.68, "綿のネットは今では", "ナイロン"),
            (187.20, "収穫に来ると大変だったのは", "祖母"),
            (239.28, "搾油所でまず大事なのは", "二重計量"),
            (285.56, "搾油所で気をつけるのは", "バルブ"),
            (312.00, "おいしいオイルの色は", "緑"),
            (352.00, "新しいオイルの試験は", "チーメ・ディ・ラーパ"),
            (379.72, "搾りたては、料理の材料と", "ぶつかり合う"),
            (433.16, "コラートのオリーブの行き先は", "ブレンド用オイル"),
            (497.12, "オリーブの木を手放すのは", "根っこを手放すこと"),
            (504.56, "持ってきたものは", "オキ（痛み止め）"),
            (539.88, "収穫の始まりの言葉", "デウ・グラッツィエ"),
        ],
        "capitoli": {0.0: "コラートのオリーブオイル", 39.0: "収穫", 211.88: "搾油所", 358.72: "コラティーナ"},
    },
}
NOME_T = (11.84, 18.84)
PAROLA_DUR = 3.2


def font(tipo, size, lingua):
    if lingua == "ja":
        f = {"titoli": "NotoSerifJP-Bold.otf", "testo": "NotoSansJP-Regular.otf", "forte": "NotoSansJP-Bold.otf"}[tipo]
        return ImageFont.truetype(str(JP / f), size)
    f = {"titoli": "YoungSerif-Regular.ttf", "testo": "AtkinsonHyperlegibleNext.ttf",
         "forte": "AtkinsonHyperlegibleNext.ttf"}[tipo]
    ft = ImageFont.truetype(str(FONT_DIR / f), size)
    if tipo == "forte":
        try:
            ft.set_variation_by_axes([700])
        except Exception:
            pass
    return ft


def a_capo(testo, f, larg, lingua):
    d = ImageDraw.Draw(Image.new("RGB", (4, 4)))
    unita = list(testo) if lingua == "ja" else testo.split(" ")
    sep = "" if lingua == "ja" else " "
    righe, cur = [], ""
    for u in unita:
        prova = (cur + sep + u) if cur else u
        if d.textlength(prova, font=f) > larg and cur:
            righe.append(cur)
            cur = u
        else:
            cur = prova
    righe.append(cur)
    if lingua == "ja" and len(righe) > 1:
        # stesse regole dei sottotitoli: si va a capo dopo i segni e le particelle, non dentro le parole
        sys.path.insert(0, str(QUI))
        import sottotitoli as S
        per_riga = int(larg / f.size)
        righe = S.dividi(testo, "ja", len(righe), per_riga)
    return [r for r in righe if r]


def spaziato(d, xy, testo, f, col, spazio):
    x, y = xy
    for ch in testo:
        d.text((x, y), ch, font=f, fill=col)
        x += d.textlength(ch, font=f) + spazio


def pannello_domanda(n, testo, lingua):
    img = Image.new("RGBA", (W, Y_QUADRO), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fe = font("forte", 30, lingua)
    ft = font("titoli", 60 if lingua != "ja" else 54, lingua)
    righe = a_capo(testo, ft, W - 150, lingua)
    lh = int(ft.size * 1.28)
    alto = 52 + lh * len(righe)
    y0 = Y_QUADRO - 48 - alto
    d.rectangle([60, y0 + 4, 67, y0 + alto], fill=OLIO)
    et = TESTI[lingua]["etichetta"].format(n=n)
    if lingua == "ja":
        d.text((92, y0), et, font=fe, fill=OLIO)
    else:
        spaziato(d, (92, y0), et, fe, OLIO, 4)
    for i, r in enumerate(righe):
        d.text((92, y0 + 52 + i * lh), r, font=ft, fill=CREMA)
    return np.array(img)


def pannello_parola(etichetta, parola, lingua):
    img = Image.new("RGBA", (W, H - Y_QUADRO - 1080), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fe = font("forte", 30, lingua)
    fp = font("titoli", 96 if lingua != "ja" else 78, lingua)
    et = etichetta.upper() if lingua != "ja" else etichetta
    le = (sum(d.textlength(c, font=fe) + 4 for c in et) if lingua != "ja" else d.textlength(et, font=fe))
    y = 70
    d.rectangle([60, y, 60 + le + 36, y + 54], fill=SCURO)
    if lingua == "ja":
        d.text((78, y + 8), et, font=fe, fill=OLIO)
    else:
        spaziato(d, (78, y + 10), et, fe, OLIO, 4)
    lp = d.textlength(parola, font=fp)
    if lp > W - 160:
        fp = font("titoli", int(fp.size * (W - 160) / lp), lingua)
        lp = d.textlength(parola, font=fp)
    y2 = y + 78
    asc, desc = fp.getmetrics()
    d.rectangle([60, y2, 60 + lp + 48, y2 + asc + desc + 18], fill=OLIO)
    d.text((84, y2 + 6), parola, font=fp, fill=SCURO)
    return np.array(img)


def pannello_nome(nome, ruolo, lingua):
    img = Image.new("RGBA", (W, H - Y_QUADRO - 1080), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fn = font("titoli", 72 if lingua != "ja" else 62, lingua)
    fr = font("testo", 36 if lingua != "ja" else 34, lingua)
    y = 110
    d.rectangle([60, y, 67, y + 150], fill=OLIO)
    d.text((92, y), nome, font=fn, fill=CREMA)
    d.text((92, y + 100), ruolo, font=fr, fill=CREMA)
    return np.array(img)


def pannello_capitolo(testo, lingua):
    img = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font("titoli", 64, lingua)
    d.text((W / 2, 120), testo, font=f, fill=CREMA, anchor="mm")
    return np.array(img)


SOTT_MAX = W - 2 * 60 - 48  # testo dentro lo schermo: 60 px di margine per lato e il bordo del riquadro


def righe_sottotitolo(testo, lingua):
    """Righe che stanno nello schermo: prima le due righe del .vtt, se sono troppo larghe
    si va a capo misurando i pixel (al massimo 3 righe), e solo dopo si rimpicciolisce."""
    d = ImageDraw.Draw(Image.new("RGB", (4, 4)))
    base = 50 if lingua == "ja" else 48
    for size in range(base, base - 12, -2):
        f = font("forte", size, lingua)
        righe = S_due_righe(testo, lingua).split("\n")
        if max(d.textlength(r, font=f) for r in righe) > SOTT_MAX:
            righe = a_capo(testo, f, SOTT_MAX, lingua)
        if len(righe) <= 3 and max(d.textlength(r, font=f) for r in righe) <= SOTT_MAX:
            return f, righe
    return f, righe


def S_due_righe(testo, lingua):
    sys.path.insert(0, str(QUI))
    import sottotitoli as S
    return S.due_righe(testo, lingua)


def pannello_sottotitolo(testo, lingua):
    f, righe = righe_sottotitolo(testo, lingua)
    d = ImageDraw.Draw(Image.new("RGB", (4, 4)))
    lh = int(f.size * 1.35)
    larg = max(d.textlength(r, font=f) for r in righe)
    hh = lh * len(righe) + 28
    img = Image.new("RGBA", (W, hh), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x0 = (W - larg) / 2 - 24
    d.rounded_rectangle([x0, 0, x0 + larg + 48, hh], radius=10, fill=(20, 22, 10, 215))
    for i, r in enumerate(righe):
        d.text((W / 2, 14 + i * lh), r, font=f, fill=(255, 255, 255), anchor="ma")
    return np.array(img)


def incolla(tela, rgba, x, y, alpha=1.0):
    h, w = rgba.shape[:2]
    a = rgba[:, :, 3:4].astype(np.float32) / 255.0 * alpha
    if a.max() <= 0:
        return
    zona = tela[y:y + h, x:x + w].astype(np.float32)
    tela[y:y + h, x:x + w] = (zona * (1 - a) + rgba[:, :, :3].astype(np.float32) * a).astype(np.uint8)


def opacita(t, a, b, fade=0.45):
    if t < a or t >= b:
        return 0.0
    return max(0.0, min(1.0, (t - a) / fade, (b - t) / fade))


def lettore(percorso, w, h):
    p = subprocess.Popen([FFMPEG, "-v", "error", "-i", str(percorso), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         stdout=subprocess.PIPE, bufsize=w * h * 3 * 2)
    def frame():
        buf = p.stdout.read(w * h * 3)
        if len(buf) < w * h * 3:
            return None
        return np.frombuffer(buf, np.uint8).reshape(h, w, 3)
    return frame


def main():
    lingua, pulito, coda, uscita = sys.argv[1:5]
    bruciati = "--sottotitoli" in sys.argv
    T = TESTI[lingua]
    domande = [(DOMANDE_T[i], DOMANDE_T[i + 1] if i + 1 < 12 else CODA[0], pannello_domanda(i + 1, q, lingua))
               for i, q in enumerate(T["domande"])]
    parole = [(t0, t0 + PAROLA_DUR, pannello_parola(e, p, lingua)) for t0, e, p in T["parole"]]
    nome = (NOME_T[0], NOME_T[1], pannello_nome(*T["nome"], lingua))
    capitoli = [(t0, next(b for a, b in GRAFICHE if a == t0), pannello_capitolo(c, lingua))
                for t0, c in T["capitoli"].items()]
    sott = []
    if bruciati:
        sys.path.insert(0, str(QUI))
        import sottotitoli as S
        for a, b, testo, dom in S.cues(lingua):
            if testo.lstrip().startswith(("[", "［")):
                continue  # le indicazioni di musica non servono nella copia social (si sente)
            sott.append((a, b, pannello_sottotitolo(testo, lingua)))

    leggi = lettore(pulito, 1920, 1080)
    leggi_coda = None
    enc = subprocess.Popen([FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "13",
                            "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
                            "-colorspace", "bt709", "-movflags", "+faststart", uscita], stdin=subprocess.PIPE)
    fondo = np.empty((H, W, 3), np.uint8)
    fondo[:] = FONDO
    yb = Y_QUADRO + 1080
    for i in range(DURATA_FRAME):
        t = i / FPS
        f = leggi()
        if f is None:
            break
        tela = fondo.copy()
        if CODA[0] <= t < CODA[1]:
            if leggi_coda is None:
                leggi_coda = lettore(coda, W, H)
            fc = leggi_coda()
            if fc is not None:
                tela[:] = fc
        elif any(a <= t < b for a, b in GRAFICHE):
            img = Image.fromarray(f).resize((W, 608), Image.LANCZOS)
            tela[656:656 + 608] = np.asarray(img)
            for a, b, pan in capitoli:
                if a <= t < b:
                    incolla(tela, pan, 0, 1300, opacita(t, a + 0.3, b - 0.2))
        else:
            tela[Y_QUADRO:yb] = f[:, 420:1500]
            for a, b, pan in domande:
                al = opacita(t, a, b)
                if al > 0:
                    incolla(tela, pan, 0, 0, al)
            al = opacita(t, *nome[:2])
            if al > 0:
                incolla(tela, nome[2], 0, yb, al)
            for a, b, pan in parole:
                al = opacita(t, a, b, 0.35)
                if al > 0:
                    incolla(tela, pan, 0, yb, al)
        for a, b, pan in sott:
            if a <= t < b:
                incolla(tela, pan, 0, yb - 40 - pan.shape[0] if not (CODA[0] <= t) else H - 260)
        enc.stdin.write(tela.tobytes())
        if i % 2500 == 0:
            print(f"{lingua}: {t:.0f} s", flush=True)
    enc.stdin.close()
    enc.wait()
    print("fatto", uscita)


if __name__ == "__main__":
    main()
