# L'olio di Corato

Sito del progetto di formazione del Servizio Civile sulla tradizione dell'olio a Corato: raccolta, molitura, cultivar Coratina e un'intervista video a un abitante.

## Cartelle

```
docs/                  il sito (è questa la cartella che GitHub Pages pubblica)
  index.html … privacy.html   le 9 pagine in italiano
  en/ fr/ es/ ar/ ro/ sq/ uk/ ja/  le stesse 9 pagine nelle altre 8 lingue (ar si legge da destra)
  css/stile.css        unico foglio di stile (colori e misure in cima, come variabili)
  fonts/               Young Serif, Atkinson Hyperlegible Next, Noto (cirillico, arabo, giapponese ridotto ai caratteri usati): tutti in locale
  img/                 marchio.svg e le illustrazioni vettoriali (ramo, olivo; oliveto e macina non più usate)
  img/foto/            foto con licenza libera da Wikimedia Commons (crediti in strumenti/foto.json e nella pagina Privacy)
  js/accessibilita.js  pannello "Lettura", lettura ad alta voce, menu delle lingue, animazioni del percorso
  js/hls.min.js        hls.js 1.6 (Apache 2.0, licenza in strumenti/video/LICENZA-hls.js.txt): legge il video a segmenti
  js/video.js          lettore: versione verticale sul telefono, lingua della voce, trascrizione collegata
  video/hls/           il video in segmenti da 6 s: orizzontale (1080p, 540p), verticale (1080×1920, 540×960), 9 tracce audio
  video/sottotitoli/   sottotitoli .vtt in 9 lingue e audiodescrizione
strumenti/
  genera.py            costruisce TUTTE le pagine html di docs/
  testi/<lingua>.json  i testi del sito, uno per lingua
  foto.json            dati e crediti delle foto
  prepara_foto.py      ridimensiona una foto di Commons e ne registra i crediti
  video/               programmi del video: sottotitoli.py, doppiaggio.py, musica.py, titoli_coda.py, verticale.py, hls.py, font_jp.py
  video/testi/         il parlato dell'intervista, una riga per battuta, in 9 lingue (da qui nascono sottotitoli e trascrizione)
lavoro/                materiali per noi, NON fanno parte del sito
  intervista.md        domande, risposte di riferimento, scaletta del montato
  domande-intervistato.txt  la lista di domande da mandare alla persona intervistata
  ricerca.md           fonti e cose da verificare
  liberatoria.md       modello di consenso
  identita.html        studio di identità grafica: marchio, colori, caratteri, illustrazione, tono, prove
montaggio/              video-stock/ e musica/ con licenza libera per il montaggio, crediti in CREDITI.md (NON caricare su GitHub)
materiale informativo/ foto delle slide della formazione (NON caricare su GitHub)
Per Roberto/           copia verticale in giapponese per l'intervistato (NON caricare su GitHub)
STATO.md               a che punto siamo e cosa fare quando arriva l'intervista
```

## Cambiare un testo

Le pagine HTML non si modificano a mano: si cambia il testo in `strumenti/testi/it.json` (e nelle altre lingue), poi dalla cartella del progetto si lancia

```
python strumenti/genera.py
```

Il programma riscrive tutte le 81 pagine. Se cambiano i testi giapponesi, rilanciare anche `python strumenti/video/font_jp.py` (riduce i caratteri giapponesi a quelli usati). Le traduzioni le abbiamo fatte noi con l'aiuto dell'IA: **prima di pubblicare vanno rilette da persone madrelingua** (si possono chiedere ai mediatori culturali o alle associazioni del territorio).

L'indirizzo del sito è in `INDIRIZZO` in cima a `genera.py`. Ogni pagina ha `<meta name="robots" content="noindex, nofollow">`: il sito è online ma i motori di ricerca non lo mettono nei risultati. Per farlo trovare su Google basta togliere quella riga da `genera.py` e rigenerare.

## Vedere il sito sul computer

Basta aprire `docs/index.html` con il browser. Per il video e i sottotitoli alcuni browser vogliono un piccolo server locale: dalla cartella `docs` lanciare `python -m http.server` e aprire `http://localhost:8000`.

## Pubblicare su GitHub Pages

Il sito sta in `https://github.com/domenicolagiacrusblack-ctrl/PatrimonioOlive`, pubblicato da GitHub Pages (branch `main`, cartella `/docs`) su `https://domenicolagiacrusblack-ctrl.github.io/PatrimonioOlive/`. Dopo ogni modifica: rigenerare, poi `git add -A`, `git commit`, `git push`. Pages si aggiorna da solo in un paio di minuti.

Attenzione: il repository di GitHub Pages gratuito è pubblico. Anche la cartella `lavoro/` sarà leggibile da chi apre il repository. Le liberatorie firmate e qualsiasi dato personale **non vanno mai** caricati: tenerle su carta o in una cartella fuori dal progetto.

Limiti di GitHub: file al massimo 100 MB, sito al massimo 1 GB. Per questo il video è diviso in segmenti di pochi MB (vedi sotto).

## Regole per non raccogliere dati

Il sito oggi non usa cookie, statistiche, font esterni, video incorporati da altri siti. Per restare così:

- niente Google Fonts, Google Analytics, YouTube, Vimeo, Google Maps, pulsanti social, moduli di contatto esterni;
- immagini, caratteri, video: tutto copiato dentro `docs/`;
- ogni pagina ha una Content-Security-Policy che blocca le risorse da altri siti. Se qualcosa "non si carica", probabilmente arriva da fuori: va scaricato e messo nel sito, non va tolta la protezione.

## Il video

Il montaggio si fa in FilmCraft (`montaggio/intervista-olio-corato.fcproj`, fuori da GitHub). Dal montaggio si esportano tre file in `montaggio/stem/`: `voci.wav` (solo le voci), `video-orizzontale.mp4` (video senza audio) e `video-pulito.mp4` (senza le scritte delle tracce V3 e V4, per il verticale). Poi, dalla cartella del progetto:

1. `python strumenti/video/musica.py tappeto …` crea il tappeto musicale che si abbassa sotto le voci; `musica.py mix voce musica uscita` unisce voce e musica a -16 LUFS.
2. `python strumenti/video/sottotitoli.py` divide le battute di `strumenti/video/testi/<lingua>.txt` (tempi in `tempi.json`) e scrive i `.vtt` in 9 lingue.
3. `doppiaggio.py <lingua> voci.wav uscita.wav` crea la voce sintetica di ogni lingua con edge-tts (a Microsoft arriva solo il testo tradotto), ogni battuta al suo tempo. Poi `clona.py <cartella OpenVoice> <checkpoint converter> <lingue…>` dà alle battute il timbro di Roberto e dell'intervistatore, ricavato da `voci.wav`, e riscrive `voce-<lingua>.wav`. Gira sul computer con OpenVoice V2 (https://github.com/myshell-ai/OpenVoice, pesi `myshell-ai/OpenVoiceV2` su Hugging Face, cartella `converter`) in un ambiente Python con torch, librosa e soundfile. Dopo, `musica.py mix voce-<lingua>.wav musica.wav mix-<lingua>.wav` e `hls.py audio mix-<lingua>.wav <lingua>`.
4. `titoli_coda.py` e `verticale.py` fanno i titoli di coda e la versione verticale per il telefono (le domande sopra, le parole chiave sotto).
5. `hls.py video …`, `hls.py audio …`, `hls.py master` preparano i segmenti in `docs/video/hls/`. La chiusura negli stem ha ancora una frase da togliere: si passa come filtro a `hls.py video`, per l'orizzontale `split[a][b];[b]crop=1920:48:0:760[p];[a][p]overlay=0:694:enable='gte(t,591.2)'` e per il verticale `split[a][b];[b]crop=1080:36:0:1090[p];[a][p]overlay=0:1043:enable='gte(t,591.2)'`. Non serve più se si riesporta la chiusura dal progetto EffectCraft.

Il lettore (`docs/js/video.js`) sceglie da solo la versione verticale sui telefoni tenuti in verticale e cambia la lingua della voce senza ricaricare il video. Safari legge i segmenti da solo, gli altri browser usano hls.js.

### Sottotitoli

Massimo 2 righe, circa 42 caratteri per riga (22 in giapponese), domande in corsivo, musica tra parentesi quadre. Il testo di partenza è la trascrizione di Whisper corretta a mano. Ogni traduzione va **riletta da una persona madrelingua** (in città ci sono di sicuro: associazioni, scuole di italiano per stranieri, CPIA).

### Audiodescrizione (per chi non vede)

Le descrizioni stanno in `strumenti/testi/<lingua>.json` (intervista > descr), con i tempi in `DESCRIZIONI` dentro `genera.py`. Finiscono sia in un `.vtt` di tipo "descriptions" sia nella trascrizione, tra parentesi quadre, dove il lettore di schermo le legge.

### Doppiaggio con IA

Autorizzato da Roberto e da chi fa le domande, anche per la copia del timbro della voce. Il timbro è stato copiato solo sul computer, e nessun audio è stato mandato a servizi esterni. Sul sito, quando si sceglie una lingua doppiata, compare l'avviso "Tradotto con IA", come chiede il Regolamento europeo sull'IA (AI Act, art. 50). Il doppiaggio non sostituisce i sottotitoli: li affianca.

### Lingua dei segni (LIS)

Scelta del gruppo: niente versione in LIS. Il sito non la promette da nessuna parte.

## Controlli di accessibilità prima di pubblicare

- [ ] Navigare tutto il sito **solo con la tastiera**: si vede sempre dove si è?
- [ ] Ascoltare almeno due pagine con un lettore di schermo: [NVDA](https://www.nvaccess.org/) (Windows, gratuito) o TalkBack sul telefono.
- [ ] Zoom del browser al 200%: si legge tutto, niente testo tagliato?
- [ ] Ogni foto ha un `alt` che descrive cosa si vede (non "foto1.jpg", non "immagine di").
- [ ] Il video ha sottotitoli in italiano corretti e la trascrizione completa.
- [ ] Controllo automatico con [WAVE](https://wave.webaim.org/) o con Lighthouse (in Chrome: F12 → Lighthouse → Accessibility). Gli strumenti automatici trovano solo una parte dei problemi: i test con le persone valgono di più.
- [ ] Far provare il sito ad almeno una persona con una disabilità e a una persona che non parla bene l'italiano.
