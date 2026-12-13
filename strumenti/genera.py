"""
Costruisce il sito "L'olio di Corato" in tutte le lingue.

  python strumenti/genera.py

I TESTI stanno in strumenti/testi/<lingua>.json: si cambiano lì, poi si rilancia
questo script. Non modificare a mano gli .html dentro docs/: verrebbero sovrascritti.
L'italiano va in docs/, le altre lingue in docs/<codice>/.
"""
import json, re, pathlib, html, unicodedata

RADICE = pathlib.Path(__file__).resolve().parent.parent
DOCS = RADICE / "docs"
TESTI = pathlib.Path(__file__).resolve().parent / "testi"
LINGUE = ["it", "en", "fr", "es", "ar", "ro", "sq", "uk", "ja"]
# Indirizzo del sito una volta pubblicato, per esempio "https://nomeutente.github.io/olio-corato/".
# Se c'è, i collegamenti tra le lingue (hreflang) diventano assoluti, come chiede Google.
INDIRIZZO = "https://domenicolagiacrusblack-ctrl.github.io/PatrimonioOlive/"
REPO = "https://github.com/domenicolagiacrusblack-ctrl/PatrimonioOlive"
# Chi cura il progetto (nomi e ente compaiono nel piede e nella pagina Privacy)
CURATORI = ["Domenico Giulio De Palma", "Mariagiulia Lotito", "Vito Strippoli"]
ENTE = "If In Apulia APS"
TRASCRIZIONE = pathlib.Path(__file__).resolve().parent / "video" / "testi" / "battute.json"

PAGINE = ["index", "tradizione", "raccolta", "molitura", "coratina", "intervista", "glossario", "accessibilita", "privacy"]
PERCORSO = ["tradizione", "raccolta", "molitura", "coratina", "intervista"]
ILLUS = {  # illustrazione dell'intestazione e ritaglio
    "index": ("ramo.svg", ""), "tradizione": ("olivo.svg", ""), "raccolta": ("oliveto.svg", "pos-basso"),
    "molitura": ("macina.svg", ""), "coratina": ("ramo.svg", ""), "intervista": ("olivo.svg", ""),
    "glossario": ("ramo.svg", ""), "accessibilita": ("olivo.svg", ""), "privacy": ("olivo.svg", ""),
}
SEMPLICE = {"tradizione", "raccolta", "molitura", "coratina"}
# Pagine a slide: ogni sezione alta uno schermo, scorrimento a scatti (docs/js/slide.js)
SLIDE = {"index", "tradizione", "raccolta", "molitura", "coratina"}
# Foto con licenza libera: dati e crediti in strumenti/foto.json, descrizioni (alt) nei testi di ogni lingua.
FOTO_DATI = json.loads((pathlib.Path(__file__).resolve().parent / "foto.json").read_text(encoding="utf-8"))
# Audiodescrizione: secondo del video e frase (le frasi sono in testi/<lingua>.json, intervista > descr)
DESCRIZIONI = [(0.0, "apertura"), (6.0, "ritratto"), (25.0, "scritte"), (30.72, "controluce"), (39.0, "cap_raccolta"),
               (52.44, "ramo"), (57.44, "reti"), (106.84, "drone"), (145.68, "vento"), (211.88, "cap_frantoio"),
               (274.64, "gramola"), (314.8, "bottiglia"), (349.88, "pane"), (358.72, "cap_coratina"), (438.68, "drone"),
               (504.56, "oki"), (566.88, "coda"), (590.88, "chiusura")]
PROSSIMA = {"tradizione": "raccolta", "raccolta": "molitura", "molitura": "coratina", "coratina": "intervista"}
PAROLE = {
    "tradizione": ["cultivar", "capasa", "frantoio"],
    "raccolta": ["campagna-olearia", "brucatura", "bacchiatura", "agevolatore", "scuotitore"],
    "molitura": ["frangitura", "gramolatura", "fiscolo", "decanter", "sansa"],
    "coratina": ["cultivar", "polifenoli", "steroli", "coi", "monovarietale"],
}
GLOSSARIO_ORDINE = ["agevolatore", "bacchiatura", "brucatura", "campagna-olearia", "capasa", "coi", "coratina", "cultivar",
                    "decanter", "extravergine", "fiscolo", "frangitura", "frantoio", "gramolatura", "molitura",
                    "monovarietale", "pertica", "polifenoli", "sansa", "scuotitore", "steroli"]
NOMI_LINGUE = {"it": "Italiano", "en": "English", "fr": "Français", "es": "Español", "ar": "العربية",
               "ro": "Română", "sq": "Shqip", "uk": "Українська", "ja": "日本語"}

MARCHIO = '<svg viewBox="0 0 64 80" aria-hidden="true" focusable="false"><path d="M32 3 C26 20 8 38 8 54 A24 24 0 0 0 56 54 C56 38 38 20 32 3Z" fill="#f2f3eb"/><path d="M32 3 C38 20 56 38 56 54 A24 24 0 0 1 33 78 C35 56 33 30 32 3Z" fill="#c4d64c"/></svg>'
ICONE = {
    "testo": '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 19 8 5l5 14M4.8 14h6.4M15 19v-6.5a3 3 0 0 1 6 0V19M15 15.5h6"/></svg>',
    "voce": '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 9v6h4l5 4V5L8 9H4zM16.5 8.5a5 5 0 0 1 0 7M19 6a8.5 8.5 0 0 1 0 12"/></svg>',
    "lingue": '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.8 3 2.8 15 0 18M12 3c-2.8 3-2.8 15 0 18"/></svg>',
    "menu": '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg>',
    "play": '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" class="gira"><path d="M8 5v14l11-7z" fill="currentColor"/></svg>',
    "foto": '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"><path d="M3 8h4l2-3h6l2 3h4v11H3z"/><circle cx="12" cy="13" r="3.5"/></svg>',
}
CSP = ("default-src 'self'; img-src 'self' data:; media-src 'self' blob:; style-src 'self'; "
       "script-src 'self'; font-src 'self'; connect-src 'none'; object-src 'none'; "
       "frame-src 'none'; base-uri 'self'; form-action 'none'")


def a(s):  # attributo HTML sicuro
    return html.escape(s, quote=True)


def link_lingua(da, verso, pagina):
    f = f"{pagina}.html"
    if da == "it":
        return f if verso == "it" else f"{verso}/{f}"
    return f"../{f}" if verso == "it" else f"../{verso}/{f}"


def lista(voci, rientro=10):
    sp = " " * rientro
    return "\n".join(f"{sp}<li>{v}</li>" for v in voci)


def costruisci(lc, T, G):
    u = T["ui"]
    P = "" if lc == "it" else "../"
    cartella = DOCS if lc == "it" else DOCS / lc

    def immagine(id_foto, alt=None, pigra=False):
        f = FOTO_DATI["foto"][id_foto]
        testo_alt = T["foto_alt"][id_foto] if alt is None else alt
        classi = f' class="{f["ritaglio"]}"' if f.get("ritaglio") else ""
        attesa = ' loading="lazy"' if pigra else ""
        return f'<img src="{P}img/foto/{f["file"]}" alt="{a(testo_alt)}"{classi} width="{f["w"]}" height="{f["h"]}"{attesa} decoding="async">'

    def credito(id_foto):
        f = FOTO_DATI["foto"][id_foto]
        return (f'<p class="credito">{u["foto"]}: <a href="{a(f["pagina"])}" hreflang="en">{f["autore"]}</a>, '
                f'<a href="{a(f["url_licenza"])}" rel="license">{f["licenza"]}</a></p>')

    def intestazione(pg, extra=""):
        t = T[pg]
        img, cls = ILLUS[pg]
        luogo = f'<p class="luogo">{t["luogo"]}</p>' if pg == "index" else ""
        h1 = t.get("h1", t["titolo"])
        semplice = ""
        if pg in SEMPLICE:
            voci = "".join(f"<li>{v}</li>" for v in t["breve"])
            semplice = f'\n        <details class="semplice"><summary>{u["semplice"]}</summary><ul>{voci}</ul></details>'
        foto = FOTO_DATI["pagine"].get(pg)
        if foto:
            img_html = immagine(foto) + credito(foto)
        else:
            img_html = f'<img src="{P}img/{img}" alt="{a(t["alt"])}" class="{cls}" width="640" height="520">'
        classe = "intestazione sfondo" if foto else "intestazione"
        return f"""    <header class="{classe}">
      <div class="testo">
        {luogo}
        <h1>{h1}</h1>
        <p class="attacco">{t["attacco"]}</p>{semplice}{extra}
      </div>
      <div class="illus">{img_html}</div>
    </header>"""

    def eroe(pg, foto=None, extra=""):
        t = T[pg]
        foto = foto or FOTO_DATI["pagine"][pg]
        semplice = ""
        if pg in SEMPLICE:
            voci = "".join(f"<li>{v}</li>" for v in t["breve"])
            semplice = f'<details class="semplice"><summary>{u["semplice"]}</summary><ul>{voci}</ul></details>'
        return f"""    <header class="eroe">
      {immagine(foto)}
      {credito(foto)}
      <h1>{t.get("h1", t["titolo"])}</h1>
      <div class="fascia"><div class="dentro"><p class="attacco">{t["attacco"]}</p>{semplice}{extra}</div></div>
    </header>"""

    def capitoli_pagina(t, ancore, nomi=None):
        voci = "".join(f'<li><a href="#{i}">{x}</a></li>' for i, x in zip(ancore, nomi or t["capitoli"]))
        return f"""    <nav class="capitoli-pagina" aria-label="{a(T["coratina"]["in_pagina"])}">
      <ol>{voci}</ol>
      <span class="avanza" aria-hidden="true"></span>
    </nav>"""

    def parole_riga(pg):
        voci = "".join(f'<li><a href="glossario.html#{i}">{G[i][0]}</a></li>' for i in PAROLE[pg])
        return f"""        <aside class="parole-riga" aria-labelledby="parole-pagina">
          <h2 id="parole-pagina">{u["parole_pagina"]}</h2>
          <ul>{voci}</ul>
        </aside>"""

    def parole(pg):
        voci = "".join(f'<li><a href="glossario.html#{i}">{G[i][0]}</a></li>' for i in PAROLE[pg])
        return f"""        <aside class="a-lato riquadro" aria-labelledby="parole-pagina">
          <h2 id="parole-pagina">{u["parole_pagina"]}</h2>
          <ul>{voci}</ul>
        </aside>"""

    def continua(pg, notte=False, grande=False):
        dopo = PROSSIMA[pg]
        if grande:
            return f"""    <nav class="prossimo-grande" aria-label="{a(u["continua"])}">
      <a href="{dopo}.html"><small>{u["continua"]}</small><span>{T[dopo]["titolo"]} <span class="freccia" aria-hidden="true">→</span></span></a>
    </nav>"""
        return f"""    <nav class="banda {'notte' if notte else 'foglia'}" aria-label="{a(u["continua"])}">
      <div class="dentro continua">
        <a class="prossimo" href="{dopo}.html"><span><small>{u["continua"]}</small>{T[dopo]["titolo"]}</span><span class="freccia" aria-hidden="true">→</span></a>
      </div>
    </nav>"""

    def sezioni(lst):
        out = []
        for i, (h2, ps) in enumerate(lst):
            corpo = "\n".join(f"          <p>{p}</p>" for p in ps)
            out.append(f'        <section aria-labelledby="s{i}">\n          <h2 id="s{i}">{h2}</h2>\n{corpo}\n        </section>')
        return out

    def passaggi(lst):
        return "\n".join(f"          <li><h3>{h}</h3><p>{p}</p></li>" for h, p in lst)

    # ---- Pezzi delle slide (stile del 12/12/2026)
    def foto_lato(id_foto):
        return f'      <figure>{immagine(id_foto, pigra=True)}{credito(id_foto)}</figure>'

    def righe_html(lst, rientro=8):
        sp = " " * rientro
        voci = "".join(f"<div><dt>{x}</dt><dd>{y}</dd></div>" for x, y in lst)
        return f'{sp}<dl class="righe">{voci}</dl>'

    def tempo_html(lst, futuro_ultimo=True):
        voci = "".join(f'<li{" class=\"futuro\"" if futuro_ultimo and i == len(lst) - 1 else ""}><strong>{q}</strong><p>{x}</p></li>' for i, (q, x) in enumerate(lst))
        return f'          <ol class="tempo">{voci}</ol>'

    def giallo(resa, aria, linee, foto):
        voci = "".join(f'<li><figure>{immagine(f, pigra=True)}{credito(f)}</figure></li>' for f in foto)
        return f"""    <section class="giallo" aria-label="{a(aria)}">
      <div class="resa entra">
        <div class="linee" aria-hidden="true">{linee}</div>
        <div><p class="numero">{resa[0]}</p><p class="sotto">{resa[1]}</p></div>
      </div>
      <ul class="striscia" tabindex="0" aria-label="{a(u["foto"])}">{voci}</ul>
    </section>"""

    corpi = {}

    # ---------------- Inizio, a slide
    t = T["index"]
    azioni = f'<div class="azioni"><a class="bottone pieno" href="intervista.html">{ICONE["play"]}{t["bott_video"]}</a></div>'
    cifre = "".join(f'<div><p class="numero">{b}</p><p>{s}</p><p class="fonte">{f}</p></div>' for b, s, f in t["cifre"][:3])
    SCHEDE = {"tradizione": "mani-cassetta", "raccolta": "raccolta-reti", "molitura": "frantoio-moderno", "coratina": "coratina-maturazione", "intervista": "olio-nuovo"}
    voci = "\n".join(
        f'          <li><span class="num">0{i + 1}</span><div><h3><a href="{pg}.html">{T[pg]["titolo"]}</a></h3><p>{t["capitoli"][pg]}</p></div>{immagine(SCHEDE[pg], alt="", pigra=True)}</li>'
        for i, pg in enumerate(PERCORSO))
    corpi["index"] = f"""{eroe("index", "uliveto-muretto", azioni)}

    <section class="piena" aria-labelledby="numeri">
      <div class="dentro entra">
        <h2 class="titolo-slide" id="numeri">{t["cifre_h2"]}</h2>
        <p class="sotto-frase">{t["cifre_intro"]}</p>
        <div class="tre-numeri">{cifre}</div>
      </div>
    </section>

    <section class="piena scuro" aria-labelledby="percorso">
      <div class="dentro entra">
        <h2 class="titolo-slide" id="percorso">{t["perc_h2"]}</h2>
        <ol class="indice">
{voci}
        </ol>
      </div>
    </section>
"""

    # ---------------- Tradizione, a slide
    t = T["tradizione"]
    corpi["tradizione"] = f"""{eroe("tradizione")}

{capitoli_pagina(t, ["s0", "s1", "s2", "s3"])}

    <section class="meta" id="s0" aria-labelledby="t-s0">
{foto_lato("uliveto-muretto")}
      <div class="lato entra">
        <p class="titoletto"><span class="num">01</span> {t["capitoli"][0]}</p>
        <h2 class="frase" id="t-s0">{t["s0_frase"]}</h2>
{righe_html(t["s0_righe"])}
      </div>
    </section>

    <section class="meta oliva scuro" id="s1" aria-labelledby="t-s1">
      <div class="lato entra">
        <p class="titoletto"><span class="num">02</span> {t["capitoli"][1]}</p>
        <h2 class="frase" id="t-s1">{t["s1_frase"]}</h2>
        <p class="sotto-frase">{t["s1_sotto"]}</p>
      </div>
{foto_lato("coratina-canosa")}
    </section>

    <section class="piena sabbia" id="s2" aria-labelledby="t-s2">
      <div class="dentro due entra">
        <div>
          <p class="titoletto"><span class="num">03</span> {t["capitoli"][2]}</p>
          <h2 class="frase" id="t-s2">{t["s2_frase"]}</h2>
        </div>
{righe_html(t["s2_righe"])}
      </div>
    </section>

    <section class="meta" id="s3" aria-labelledby="t-s3">
{foto_lato("frantoio-moderno")}
      <div class="lato entra">
        <p class="titoletto"><span class="num">04</span> {t["capitoli"][3]}</p>
        <h2 class="frase" id="t-s3">{t["s3_frase"]}</h2>
{righe_html(t["s3_righe"])}
{parole_riga("tradizione")}
      </div>
    </section>

{continua("tradizione", grande=True)}"""

    # ---------------- Raccolta, a slide
    t = T["raccolta"]
    livelli = [0, 1, 2, 1, 0]
    mesi = "".join(f'<li class="mese l{l}">{m}</li>' for m, l in zip(t["mesi"], livelli))
    nomi = [t["quando_h2"], t["come_h2"], t["chi_h2"]]
    corpi["raccolta"] = f"""{eroe("raccolta")}

{capitoli_pagina(t, ["s0", "s1", "s2"], nomi)}

    <section class="meta" id="s0" aria-labelledby="t-s0">
{foto_lato("coratina-maturazione")}
      <div class="lato entra">
        <h2 class="titoletto" id="t-s0"><span class="num">01</span> {nomi[0]}</h2>
        <p class="numero parola">{t["numero"]}</p>
        <p class="sotto">{t["sotto"]}</p>
        <ul class="mesi" aria-label="{a(t["mesi_aria"])}">{mesi}</ul>
        <p class="nota">{t["mesi_nota"]}</p>
{righe_html(t["s0_righe"])}
      </div>
    </section>

    <section class="piena scuro" id="s1" aria-labelledby="t-s1">
      <div class="dentro entra">
        <p class="titoletto"><span class="num">02</span> {nomi[1]}</p>
        <h2 class="titolo-slide" id="t-s1">{t["passi_frase"]}</h2>
        <ol class="passi-grandi">
{passaggi(t["passi"])}
        </ol>
      </div>
    </section>

    <section class="meta" id="s2" aria-labelledby="t-s2">
      <div class="lato entra">
        <p class="titoletto"><span class="num">03</span> {nomi[2]}</p>
        <h2 class="frase" id="t-s2">{t["s2_frase"]}</h2>
{righe_html(t["s2_righe"])}
{parole_riga("raccolta")}
      </div>
{foto_lato("mani-cassetta")}
    </section>

{continua("raccolta", grande=True)}"""

    # ---------------- Molitura, a slide
    t = T["molitura"]
    h = t["tab_head"]
    righe = "\n".join(f'              <tr><th scope="row">{r[0]}</th><td data-l="{a(h[1])}">{r[1]}</td><td data-l="{a(h[2])}">{r[2]}</td></tr>' for r in t["tab_righe"])
    corpi["molitura"] = f"""{eroe("molitura")}

{capitoli_pagina(t, ["s0", "s1", "s2"])}

    <section class="piena sabbia" id="s0" aria-labelledby="t-s0">
      <div class="dentro entra">
        <p class="titoletto"><span class="num">01</span> {t["capitoli"][0]}</p>
        <h2 class="titolo-slide" id="t-s0">{t["fasi_h2"]}</h2>
        <ol class="passi-grandi">
{passaggi(t["fasi"])}
        </ol>
      </div>
    </section>

    <section class="piena scuro" id="s1" aria-labelledby="t-s1">
      <div class="dentro entra">
        <p class="titoletto"><span class="num">02</span> {t["capitoli"][1]}</p>
        <div class="scorre">
          <table class="stack ieri-oggi">
            <caption class="titolo-slide" id="t-s1">{t["tab_caption"]}</caption>
            <thead><tr><th scope="col">{h[0]}</th><th scope="col">{h[1]}</th><th scope="col">{h[2]}</th></tr></thead>
            <tbody>
{righe}
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="meta oliva scuro" id="s2" aria-labelledby="t-s2">
{foto_lato("olio-beccuccio")}
      <div class="lato entra">
        <p class="titoletto"><span class="num">03</span> {t["capitoli"][2]}</p>
        <h2 class="frase" id="t-s2">{t["nuovo_frase"]}</h2>
{righe_html(t["nuovo_righe"])}
{parole_riga("molitura")}
      </div>
    </section>

{continua("molitura", grande=True)}"""

    # ---------------- Coratina, a slide (prova in lavoro/prova-stile/coratina-scene.html)
    t = T["coratina"]
    linee = "".join('<span class="olio"></span>' if i >= 20 else "<span></span>" for i in range(25))
    c1, c2 = t["confronto"]
    corpi["coratina"] = f"""{eroe("coratina")}

{capitoli_pagina(t, ["s0", "s1", "s2"])}

    <section class="meta" id="s0" aria-labelledby="t-s0">
{foto_lato("uliveto-muretto")}
      <div class="lato entra">
        <h2 class="titoletto" id="t-s0"><span class="num">01</span> {t["capitoli"][0]}</h2>
        <p class="numero">{t["ettari"][0]}</p>
        <p class="sotto">{t["ettari"][1]}</p>
{righe_html(t["righe"])}
      </div>
    </section>

    <section class="meta oliva scuro" id="s1" aria-labelledby="t-s1">
      <div class="lato entra">
        <p class="titoletto"><span class="num">02</span> {t["capitoli"][1]}</p>
        <h2 class="frase" id="t-s1">{t["frase"]}</h2>
{righe_html(t["righe2"])}
      </div>
{foto_lato("olio-nuovo")}
    </section>

{giallo(t["resa"], t["resa_aria"], linee, ["coratina-maturazione", "raccolta-reti", "mani-cassetta"])}

    <section id="s2" aria-labelledby="t-s2">
      <div class="meta">
{foto_lato("olio-beccuccio")}
        <div class="lato entra">
          <p class="titoletto"><span class="num">03</span> {t["capitoli"][2]} · {t["mese"]}</p>
          <h2 class="frase" id="t-s2">{t["notizie_frase"]}</h2>
          <div class="confronto">
            <div class="legge"><p class="numero">1000<span class="unita">mg/kg</span></p><p>{c1}</p></div>
            <div><p class="numero">800<span class="unita">mg/kg</span></p><p>{c2}</p></div>
          </div>
          <details class="perche"><summary>{t["steroli"][0]}</summary><p>{t["steroli"][1]}</p></details>
        </div>
      </div>
      <div class="piena scuro">
        <div class="dentro">
          <p class="conclusione entra">{t["conclusione"]}</p>
{tempo_html(t["tempo"])}
{parole_riga("coratina")}
          <!-- PRIMA DI PUBBLICARE: controllare se la procedura europea è andata avanti. Fonti in lavoro/ricerca.md -->
        </div>
      </div>
    </section>

{continua("coratina", grande=True)}"""

    # ---------------- Intervista
    t = T["intervista"]
    tracce = []
    for c in LINGUE:
        tipo = "captions" if c == "it" else "subtitles"
        etichetta = NOMI_LINGUE[c] + (" · CC" if c == "it" else "")
        tracce.append(f'            <track kind="{tipo}" src="{P}video/sottotitoli/intervista.{c}.vtt" srclang="{c}" label="{etichetta}"{" default" if c == lc else ""}>')
    tracce.append(f'            <track kind="descriptions" src="{P}video/sottotitoli/intervista.descrizioni.{lc}.vtt" srclang="{lc}" label="{a(t["descrizioni"])}">')
    voci = [f'              <option value="it" data-sintetica="no">{t["voce_orig"]}</option>']
    for c in LINGUE[1:]:
        voci.append(f'              <option value="{c}" data-sintetica="si" lang="{c}">{NOMI_LINGUE[c]} · {t["voce_sint"]}</option>')
    modi = "\n".join(f"          <li><b>{b}</b><span>{s}</span></li>" for b, s in t["modi"])
    # Trascrizione: battute (domande e risposte) e audiodescrizione, in ordine di tempo.
    # Le battute di Roberto vicine vengono unite in un solo paragrafo.
    battute = json.loads(TRASCRIZIONE.read_text(encoding="utf-8"))[lc]
    eventi = [(d0, "descr", t["descr"][k]) for d0, k in DESCRIZIONI] + \
             [(x["inizio"], "dom" if x["domanda"] else "risp", x["testo"]) for x in battute]
    eventi.sort(key=lambda e: (e[0], e[1] != "descr"))
    paragrafi = []
    for t0, tipo, testo in eventi:
        if tipo == "risp" and paragrafi and paragrafi[-1][1] == "risp":
            paragrafi[-1][2].append(testo)
        else:
            paragrafi.append([t0, tipo, [testo]])
    sep = "" if lc == "ja" else " "
    ap, ch = ("［", "］") if lc == "ja" else ("[", "]")
    righe_tr = []
    for t0, tipo, testi in paragrafi:
        testo = sep.join(testi)
        if tipo == "descr":
            righe_tr.append(f'          <p class="suono" data-inizio="{int(t0)}">{ap}{testo}{ch}</p>')
        else:
            chi = t["chi_volontaria"] if tipo == "dom" else t["chi_intervistato"]
            righe_tr.append(f'          <p class="{"domanda" if tipo == "dom" else "risposta"}" data-inizio="{int(t0)}"><span class="chi">{chi}:</span> {testo}</p>')
    # Audiodescrizione in forma di testo, come traccia del video
    cue = ["WEBVTT", ""]
    for n, (d0, k) in enumerate(DESCRIZIONI):
        d1 = min(d0 + 5, DESCRIZIONI[n + 1][0] - 0.1) if n + 1 < len(DESCRIZIONI) else d0 + 5
        hh = lambda x: f"{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{x % 60:06.3f}"
        cue += [str(n + 1), f"{hh(d0)} --> {hh(d1)}", t["descr"][k], ""]
    (DOCS / "video" / "sottotitoli" / f"intervista.descrizioni.{lc}.vtt").write_text("\n".join(cue), encoding="utf-8")
    corpi["intervista"] = f"""    <section class="banda notte apertura-video" aria-labelledby="titolo-video">
      <div class="dentro">
        <h1 id="titolo-video">{t["titolo"]}</h1>
        <p class="attacco">{t["attacco"]}</p>
        <div class="lettore">
          <video id="video-intervista" controls preload="none" playsinline poster="{P}img/poster-intervista.jpg" aria-describedby="descrizione-video" data-orizzontale="{P}video/hls/master-orizzontale.m3u8" data-verticale="{P}video/hls/master-verticale.m3u8" data-poster-verticale="{P}img/poster-intervista-verticale.jpg">
            <source src="{P}video/hls/master-orizzontale.m3u8" type="application/vnd.apple.mpegurl">
{chr(10).join(tracce)}
            <p>{t["fallback"]}</p>
          </video>
        </div>
        <p id="descrizione-video" class="sr-only">{t["video_desc"]}</p>
        <div class="sotto-video">
          <div>
            <label for="lingua-audio">{t["voce_label"]}</label>
            <select id="lingua-audio">
{chr(10).join(voci)}
            </select>
          </div>
        </div>
        <p id="avviso-voce" class="avviso" hidden>{t["avviso"]}</p>
        <ul class="modi spazio-sopra">
{modi}
        </ul>
      </div>
    </section>

    <section class="banda">
      <div class="dentro">
        <h2 id="titolo-trascrizione">{t["trasc_h2"]}</h2>
        <p><label class="interruttore"><input type="checkbox" id="segui-trascrizione"> {t["segui"]}</label></p>
        <div class="trascrizione" role="region" aria-labelledby="titolo-trascrizione" tabindex="0" data-vai="{a(t["vai"])}">
{chr(10).join(righe_tr)}
        </div>
      </div>
    </section>

    <section class="banda foglia" aria-labelledby="oggetto">
      <div class="dentro coppia">
        <figure class="foto-oggetto"><img src="{P}img/oki.jpg" alt="{a(t["ogg_alt"])}" width="900" height="900" loading="lazy"></figure>
        <div>
          <h2 id="oggetto">{t["ogg_h2"]}</h2>
          <p>{t["ogg_p"]}</p>
        </div>
      </div>
    </section>"""

    # ---------------- Glossario
    t = T["glossario"]
    blocchi = []
    def chiave(i):
        n = unicodedata.normalize("NFKD", G[i][0]).casefold()
        return "".join(c for c in n if not unicodedata.combining(c))
    for i in sorted(GLOSSARIO_ORDINE, key=chiave):
        termine, definizione = G[i]
        orig = "" if lc == "it" else f'<span class="origine" lang="it">{t["in_italiano"]}: {ITALIANO_G[i][0]}</span>'
        blocchi.append(f'          <div><dt id="{i}">{termine}</dt><dd>{definizione}{orig}</dd></div>')
    corpi["glossario"] = f"""{intestazione("glossario")}
    <section class="banda" aria-label="{a(t["titolo"])}">
      <div class="dentro">
        <dl class="glossario">
{chr(10).join(blocchi)}
        </dl>
      </div>
    </section>"""

    # ---------------- Accessibilità
    t = T["accessibilita"]
    regole = "\n".join(f"          <p>{p}</p>" for p in t["regole_p"])
    corpi["accessibilita"] = f"""{intestazione("accessibilita")}
    <section class="banda" aria-labelledby="come-usare">
      <div class="dentro">
        <h2 id="come-usare">{t["come_h2"]}</h2>
        <ol class="passaggi">
{passaggi(t["passi"])}
        </ol>
      </div>
    </section>
    <section class="banda foglia" aria-labelledby="regole">
      <div class="dentro articolo">
        <div>
          <h2 id="regole">{t["regole_h2"]}</h2>
{regole}
          <h2>{t["video_h2"]}</h2>
          <p>{t["video_p"]}</p>
        </div>
        <aside class="a-lato riquadro" aria-labelledby="manca">
          <h2 id="manca">{t["manca_h2"]}</h2>
          <p>{t["manca_p"]}</p>
          <h2 class="spazio-sopra">{t["problema_h2"]}</h2>
          <p>{t["problema_p"]} <a href="{REPO}/issues">{u["segnala"]}</a></p>
          <p>{t["controllo"]}</p>
        </aside>
      </div>
    </section>"""

    # ---------------- Privacy
    t = T["privacy"]
    corpi["privacy"] = f"""{intestazione("privacy")}
    <div class="banda">
      <div class="dentro articolo">
{chr(10).join(sezioni(t["sezioni"]))}
        <section aria-labelledby="crediti" id="foto-crediti">
          <h2 id="crediti">{t["crediti_h2"]}</h2>
          <p>{t["crediti_p"]}</p>
          <ul>
{chr(10).join(f'            <li lang="{f.get("lingua_titolo", "en")}"><a href="{a(f["pagina"])}">{f["titolo"]}</a>, {f["autore"]}, <a href="{a(f["url_licenza"])}" rel="license">{f["licenza"]}</a></li>' for f in FOTO_DATI["foto"].values() if f.get("usata"))}
          </ul>
          <h3>{t["crediti_video_h3"]}</h3>
          <ul>
            <li lang="en"><a href="https://commons.wikimedia.org/wiki/File:Olive_harvest_2014.webm">Olive harvest 2014</a>, Jared Gulian, <a href="https://creativecommons.org/licenses/by/3.0/" rel="license">CC BY 3.0</a></li>
            <li lang="hr"><a href="https://commons.wikimedia.org/wiki/File:Maestral_i_masline_130321.webm">Maestral i masline</a>, Quahadi Añtó, <a href="https://creativecommons.org/licenses/by-sa/3.0/" rel="license">CC BY-SA 3.0</a></li>
            <li lang="it"><a href="https://commons.wikimedia.org/wiki/File:L_Olio-dalla-potatura-della-pianta-di-olivo-alla-fettunta_in_Rignano_sull%27Arno_-_Reggello.mpg">L'olio, dalla potatura della pianta di olivo alla fettunta</a>, Anna.Massini, <a href="https://creativecommons.org/licenses/by-sa/4.0/" rel="license">CC BY-SA 4.0</a></li>
            <li><a href="https://www.pexels.com/video/close-up-on-pouting-oil-on-bread-11424271/">Cesar Casanova</a>, <a href="https://www.pexels.com/video/a-winding-road-in-tuscany-italy-captured-from-above-snakes-through-a-landscape-of-orderly-olive-groves-and-lush-greenery-the-aerial-view-highlights-the-region-s-scenic-agricultural-pat-27402080/">Attila Pergel</a>, {t["altri_pexels"]}, <a href="https://www.pexels.com/license/" rel="license">Pexels License</a></li>
            <li>{t["musica"]}: <a href="https://www.jamendo.com/track/1540859" lang="en">Lucky Acoustic</a>, Jesse Keller, <a href="https://creativecommons.org/licenses/by/3.0/" rel="license">CC BY 3.0</a></li>
          </ul>
        </section>
        <section aria-labelledby="chi-cura">
          <h2 id="chi-cura">{t["chi_h2"]}</h2>
          <p>{t["chi_p"].replace("{nomi}", ", ".join(CURATORI)).replace("{ente}", ENTE)} <a href="{REPO}/issues">{u["segnala"]}</a></p>
        </section>
      </div>
    </div>"""

    # ---------------- Guscio comune
    for pg in PAGINE:
        t = T[pg]
        nav = "\n".join(f'          <li><a href="{p}.html"{" aria-current=\"page\"" if p == pg else ""}>{u["nav"][p]}</a></li>' for p in PERCORSO)
        lingue = "\n".join(
            f'            <li><a href="{link_lingua(lc, c, pg)}" hreflang="{c}" lang="{c}"{" aria-current=\"true\"" if c == lc else ""}>{NOMI_LINGUE[c]}<small>{c.upper()}</small></a></li>'
            for c in LINGUE)
        def assoluto(c):
            if not INDIRIZZO:
                return link_lingua(lc, c, pg)
            return INDIRIZZO + ("" if c == "it" else c + "/") + f"{pg}.html"
        alternate = "\n".join(f'  <link rel="alternate" hreflang="{c}" href="{assoluto(c)}">' for c in LINGUE)
        alternate += f'\n  <link rel="alternate" hreflang="x-default" href="{assoluto("it")}">'
        titolo_pagina = u["sito"] if pg == "index" else f'{t["titolo"]} · {u["sito"]}'
        script = (f'\n  <script src="{P}js/hls.min.js" defer></script>\n  <script src="{P}js/video.js" defer></script>'
                  if pg == "intervista" else "")
        if pg in SLIDE:
            script += f'\n  <script src="{P}js/slide.js" defer></script>'
        classe_html = ' class="a-slide"' if pg in SLIDE else ""
        # Barra del percorso: cinque tratti, quelli già fatti pieni, quello attuale si riempie scorrendo. Solo decorativa.
        if pg in PERCORSO:
            k = PERCORSO.index(pg)
            tratti = "".join(f'<span class="{"fatto" if i < k else "ora" if i == k else ""}"></span>' for i in range(len(PERCORSO)))
            barra = f'\n  <div class="percorso-barra" aria-hidden="true">{tratti}</div>'
        else:
            barra = ""
        piede_perc = "".join(f'<li><a href="{p}.html">{T[p]["titolo"]}</a></li>' for p in PERCORSO)
        piede_tutti = "".join(f'<li><a href="{p}.html">{u["nav"][p]}</a></li>' for p in ["accessibilita", "glossario", "privacy"])
        piede_lingue = "".join(f'<li><a href="{link_lingua(lc, c, pg)}" hreflang="{c}" lang="{c}">{NOMI_LINGUE[c]}</a></li>' for c in LINGUE if c != lc)
        out = f"""<!DOCTYPE html>
<html lang="{lc}" dir="{T["dir"]}"{classe_html}>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="Content-Security-Policy" content="{CSP}">
  <meta name="referrer" content="no-referrer">
  <meta name="robots" content="noindex, nofollow">
  <title>{titolo_pagina}</title>
  <meta name="description" content="{a(t["descrizione"])}">
  <meta name="theme-color" content="#262912">
  <link rel="icon" href="{P}img/marchio.svg" type="image/svg+xml">
{alternate}
  <link rel="stylesheet" href="{P}css/stile.css">
  <script src="{P}js/accessibilita.js"></script>{script}
</head>
<body>
  <a class="salta" href="#contenuto">{u["salta"]}</a>
  <div id="annunci" class="sr-only" aria-live="polite" data-cambiata="{a(u["msg_cambiata"])}" data-ripristinate="{a(u["msg_ripristinate"])}" data-grande="{a(u["msg_grande"])}" data-piccolo="{a(u["msg_piccolo"])}" data-novoce="{a(u["msg_novoce"])}"></div>

  <header class="testata">
    <div class="dentro">
      <a class="marchio" href="index.html">{MARCHIO}<span>{u["sito"]}</span></a>
      <nav class="nav" id="menu" aria-label="{a(u["menu_principale"])}">
        <ul>
{nav}
        </ul>
      </nav>
      <div class="utilita">
        <details class="lingue-menu">
          <summary>{ICONE["lingue"]}<span class="etichetta-corta">{NOMI_LINGUE[lc]}</span><span class="sr-only"> · {u["lingua_scegli"]}</span></summary>
          <ul class="lingue-lista">
{lingue}
          </ul>
        </details>
        <button type="button" class="pill" id="apri-pannello" aria-expanded="false" aria-controls="pannello-lettura">{ICONE["testo"]}<span class="etichetta-corta">{u["lettura"]}</span></button>
        <button type="button" class="pill" id="leggi-pagina" aria-pressed="false" data-ascolta="{a(u["ascolta"])}" data-ferma="{a(u["ferma"])}">{ICONE["voce"]}<span class="etichetta etichetta-corta">{u["ascolta"]}</span></button>
        <button type="button" class="pill menu-bottone" id="menu-bottone" aria-expanded="false" aria-controls="menu">{ICONE["menu"]}<span class="etichetta-corta">{u["menu"]}</span></button>
      </div>
    </div>
    <div class="dentro">
      <section id="pannello-lettura" class="pannello" aria-labelledby="titolo-pannello" hidden>
        <h2 id="titolo-pannello">{u["lettura_lungo"]}</h2>
        <fieldset>
          <legend>{u["grandezza"]}: <span id="dimensione-attuale">100%</span></legend>
          <div class="scelte">
            <button type="button" id="testo-meno">{u["piu_piccolo"]}</button>
            <button type="button" id="testo-piu">{u["piu_grande"]}</button>
          </div>
        </fieldset>
        <fieldset>
          <legend>{u["colori"]}</legend>
          <div class="scelte">
            <button type="button" data-pref="tema" data-valore="auto">{u["come_dispositivo"]}</button>
            <button type="button" data-pref="tema" data-valore="chiaro">{u["chiaro"]}</button>
            <button type="button" data-pref="tema" data-valore="scuro">{u["scuro"]}</button>
          </div>
        </fieldset>
        <fieldset>
          <legend>{u["contrasto"]}</legend>
          <div class="scelte">
            <button type="button" data-pref="contrasto" data-valore="normale">{u["normale"]}</button>
            <button type="button" data-pref="contrasto" data-valore="alto">{u["alto"]}</button>
          </div>
        </fieldset>
        <fieldset>
          <legend>{u["spazi"]}</legend>
          <div class="scelte">
            <button type="button" data-pref="lettura" data-valore="normale">{u["spazi_normali"]}</button>
            <button type="button" data-pref="lettura" data-valore="facile">{u["piu_spazio"]}</button>
            <button type="button" data-pref="movimento" data-valore="auto">{u["anim_si"]}</button>
            <button type="button" data-pref="movimento" data-valore="ridotto">{u["anim_no"]}</button>
          </div>
        </fieldset>
        <p class="piedino"><button type="button" class="bottone-chiaro" id="ripristina">{u["ripristina"]}</button> {u["nota_pannello"]}</p>
      </section>
    </div>
  </header>{barra}

  <main id="contenuto" tabindex="-1">
{corpi[pg]}
  </main>

  <footer class="piede">
    <div class="dentro">
      <div>
        <a class="marchio" href="index.html">{MARCHIO}<span>{u["sito"]}</span></a>
        <p>{u["piede_descr"]}</p>
      </div>
      <nav aria-label="{a(u["piede_tutti"])}"><ul>{piede_tutti}</ul></nav>
      <p class="crediti-piede">{u["a_cura"]} {", ".join(CURATORI)} · {u["progetto_di"]} {ENTE} · Corato, 2026</p>
      <p class="fondo"><span>{u["licenza"]} <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/" rel="license">CC BY-NC-SA 4.0</a>. {u["licenza_video"]} <a href="https://creativecommons.org/licenses/by-sa/4.0/" rel="license">CC BY-SA 4.0</a>.</span><span>{u["nocookie"]}</span></p>
    </div>
    <p class="gigante" aria-hidden="true">{re.split("[,،、]", T["index"]["luogo"])[0]}</p>
  </footer>
</body>
</html>
"""
        cartella.mkdir(parents=True, exist_ok=True)
        (cartella / f"{pg}.html").write_text(out, encoding="utf-8")


def carica(lc):
    return json.loads((TESTI / f"{lc}.json").read_text(encoding="utf-8"))


ITALIANO = carica("it")
ITALIANO_G = ITALIANO["glossario"]["voci"]

if __name__ == "__main__":
    import sys
    scelte = sys.argv[1:] or LINGUE
    for lc in scelte:
        if not (TESTI / f"{lc}.json").exists():
            print(f"manca testi/{lc}.json: salto"); continue
        T = carica(lc)
        costruisci(lc, T, T["glossario"]["voci"])
        print(f"{lc}: {len(PAGINE)} pagine")
