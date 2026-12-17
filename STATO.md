# A che punto siamo

Aggiornato alla notte tra il 13 e il 14 dicembre 2026.

## Fatto

- Sito completo in `docs/`: 9 pagine in 9 lingue (italiano, inglese, francese, spagnolo, arabo, rumeno, albanese, ucraino, giapponese), 81 pagine in tutto, generate da `strumenti/genera.py`.
- Nessun cookie, nessuna statistica, nessuna risorsa esterna. Caratteri, foto e script sono tutti dentro il sito.
- Accessibilità:
  - pannello "Lettura" (dimensione del testo, contrasto, tema, spaziatura, animazioni sì/no);
  - lettura ad alta voce;
  - "In parole semplici" nelle pagine lunghe;
  - glossario, che ora si chiama "Parole del mestiere" in tutte le lingue ("Parole difficili" giudicava chi legge);
  - lettore video con sottotitoli in 9 lingue, voce in 9 lingue, audiodescrizione e trascrizione completa.
- Foto da Wikimedia Commons con licenza libera, crediti su ogni foto e nella pagina Privacy. Nella Molitura c'è il frantoio moderno, con l'olio che esce dal beccuccio.
- Animazioni del percorso:
  - barra in cima a ogni pagina del percorso;
  - passaggi che si accendono uno dopo l'altro;
  - schede che entrano in fila;
  - ramo che si muove.

  Si spengono da "Lettura" e con l'impostazione "riduci movimento" del sistema.
- Intervista: domande per un uomo di 39 anni, col tu.
  - `lavoro/domande-intervistato.txt` è la lista da mandargli.
  - `lavoro/intervista.md` è la traccia per noi, con rilanci e risposte di riferimento.
- Niente versione in LIS: decisione del gruppo.
- Linguaggio neutro in tutte le 8 lingue, senza asterischi né schwa: "chi", "persona", "chiunque", forme impersonali. In arabo il lettore non è chiamato col "tu" maschile: i pulsanti usano il nome verbale (استماع, مشاهدة). Restano al loro genere solo le persone reali (l'intervistato, la volontaria).

## Il nuovo stile (12 dicembre)

Approvato dopo aver guardato cerin.it, Mammut Eiger Extreme e travelshift.com. La prova è in `lavoro/prova-stile/coratina.html`: si apre con un doppio clic, i caratteri sono dentro il file.

- **Una idea per schermata, a slide.** Inizio, Tradizione, Raccolta, Molitura e Coratina sono fatte di slide alte quanto lo schermo: metà foto e metà testo, oppure una slide di solo testo grande (passaggi numerati, tabella "Ieri e oggi", tre numeri). Nessuna slide è vuota: ognuna ha una frase e qualcosa da leggere sotto (righe, passaggi, confronto, parole del glossario). Controllato a 1280×720, 1366×768 e 1920×1080 in tutte le 8 lingue: tutto entra, tranne due slide che sforano di pochi pixel (francese Raccolta a 1280×720, arabo Coratina a 1920×1080), dove si scorre un attimo dentro la slide prima di passare alla successiva.
- **Scorrimento a slide** (`docs/js/slide.js`): una piccola rotella o le frecce, PagGiù/PagSu e lo spazio portano alla slide dopo. Funziona solo su schermi da computer; sul telefono si scorre normalmente. Con "Animazioni no" il salto è immediato. Se il testo è ingrandito e una slide è più alta dello schermo, prima si scorre dentro la slide.
- **Palette** con la regola aurea partendo da `#636b2f` (oliva): scuri e chiari a passi divisi per φ, arancio terra `#a4492a`, giallo olio `#c4d64c`, azzurro (angolo aureo 205°) solo per il contorno di attivazione. Contrasti verificati: testo sempre almeno 4,5:1. Su fondo oliva il testo piccolo usa `--su-notte`.
- **Testo grande:** il pannello Lettura ora ingrandisce tutta la pagina (variabile `--scala` sulla radice). Prima i titoli e le righe delle slide restavano fermi.
- Intervista, Glossario, Accessibilità e Privacy restano a pagina normale, con la nuova palette.
- **Testi nuovi** (frasi delle slide, righe, capitoli) tradotti senza madrelingua in tutte le lingue: vanno riletti insieme al resto.
- **Non perdere mai:** pannello Lettura, Ascolta, lingue, menu sul telefono, "In parole semplici", parole del glossario, crediti delle foto con i link, licenza, barra del percorso. E niente stile scritto dentro le pagine: la protezione dei contenuti lo blocca, va tutto in `docs/css/stile.css`.
- **Da non copiare da quei siti:** scorrimento bloccato, schermate di caricamento, video che partono da soli, testo minuscolo grigio, testo giustificato.
- Video stock per il montaggio in `montaggio/video-stock/` e musiche di sottofondo in `montaggio/musica/`, ognuna con il suo `CREDITI.md`. Animazioni (sigla, sottopancia, capitoli, sei passaggi, transizione, titoli di coda, chiusura) in `montaggio/animazioni/`, progetto EffectCraft modificabile, istruzioni in `LEGGIMI.md`. Le musiche sono tutte CC BY: vanno bene con qualsiasi licenza del video, basta citarle.


## Notte 13-14 dicembre: sito online (richiesto da Dom)

Decisioni di Dom: video v3 approvato; liberatoria ok (video, nome, voce IA); musica di sottofondo costante; titoli di coda con Domenico Giulio De Palma, Mariagiulia Lotito, Vito Strippoli per If In Apulia APS; l'oggetto è l'Oki (ketoprofene), battuta sulla fatica della raccolta; nona lingua giapponese; sul telefono il video verticale; copia verticale in giapponese per Roberto; sito online ma poco trovabile su Google.

Fatto:
- **Video**: musica «Lucky Acoustic» sotto tutto il video, più alta su titolo, capitoli e coda, circa 20 dB sotto la voce; titoli di coda veri (anche verticali, italiano e giapponese). Progetto FilmCraft salvato con la coda nuova.
- **Sul sito il video è a segmenti (HLS)** in `docs/video/hls/`: orizzontale 1080p e 540p, verticale 1080×1920 e 540×960, il lettore sceglie da solo. Nessun file sopra i 5 MB.
- **Voce in 9 lingue**: l'originale più 8 doppiaggi. Le frasi tradotte le legge edge-tts con voci maschili standard, poi `clona.py` (OpenVoice V2, sul computer) dà loro il timbro di Roberto e dell'intervistatore, con il loro consenso (rifatto il 13 dicembre mattina). Controllo in giapponese: somiglianza del timbro 0,82 con Roberto e 0,92 con l'intervistatore; Whisper ritrova il 96% del testo. L'avviso sul sito dice solo "Tradotto con IA".
- **Sottotitoli in 9 lingue** e **trascrizione completa** nella pagina, con le domande, le risposte e l'audiodescrizione tra parentesi quadre; ogni paragrafo ha il pulsante per andare a quel punto del video.
- **Giapponese**: tutto il sito, i sottotitoli e la voce; caratteri Noto JP ridotti a quelli usati (circa 730 KB).
- **Foto dell'oggetto**: Roberto con la confezione di Oki (fotogramma del video, `docs/img/oki.jpg`).
- Piè di pagina con curatori e ente; licenze separate: testi CC BY-NC-SA 4.0, video CC BY-SA 4.0. Contatto: segnalazioni su GitHub (nessuna email personale).
- `noindex, nofollow` in ogni pagina: online, ma fuori dai risultati di Google.
- `Per Roberto/olio-di-corato-intervista-giapponese-verticale.mp4`: copia verticale in giapponese con sottotitoli impressi e voce giapponese. Fuori da GitHub.

- **Scorrimento a slide sbloccato** (13 dicembre): la home si fermava prima di "La Coratina in tre numeri" (lo spazio per la barra dei capitoli c'era anche dove la barra non c'è) e la pagina Coratina si fermava con la rotella sopra le schede gialle. Provato con frecce e rotella, in su e in giù, su tutte le pagine a slide in 5 lingue e 2 dimensioni dello schermo.

- **Chiusura del video senza la frase "Il sito ha sottotitoli e testi in otto lingue"** (ridondante e ormai sbagliata): coperta con una striscia del fondo copiata dallo stesso fotogramma (`hls.py video … [filtro]`, filtri in fondo al README del video). Tolta anche dal progetto EffectCraft (copia di prima: `animazioni-olio-corato.prima-della-frase.ecproj.bak`); `07-chiusura.mp4` e i file in `montaggio/stem/` la contengono ancora: al prossimo montaggio va riesportata la chiusura.
- **Sottotitoli giapponesi** al massimo 18 caratteri per riga (prima 22): sul telefono in verticale stanno su due righe. Nella copia impressa per Roberto si va a capo misurando i pixel.
- **Per Roberto**: `oki-giapponese-1-minuto.mp4` (8:19-9:18, l'Oki, «Dèu gràzzie» e l'itadakimasu), 59 secondi.

- **Controllo con Modern Web Guidance** (guide del team di Chrome, lette dal pacchetto npm `modern-web-guidance` 1.0.4) e axe-core 4.14 su tutte le 81 pagine, computer e telefono: zero violazioni dopo le correzioni. Corretti due contrasti (numeri arancio sulla home 2,53:1, titoletti gialli sulle slide oliva 3,55:1), il menu delle voci che a 320 px usciva dallo schermo, i titoli di una parola lunga ("Confidențialitate") che uscivano con il testo ingrandito; `fetchpriority="high"` sulla prima foto delle pagine a slide. Lasciati com'erano: il ramo che ondeggia (si ferma da Lettura e con "riduci movimento"), `font-size-adjust` (effetto incerto con `font-display: swap`).

Da controllare (Dom):
- Frase incerta nella trascrizione italiana: "per conferirgli una maggiore sapidità, note più decise" (riga 88 di `strumenti/video/testi/it.txt`). Ascoltare il punto e correggere se serve, poi rilanciare `sottotitoli.py` e `genera.py`.
- Le traduzioni (sito, sottotitoli, doppiaggio) vanno rilette da persone madrelingua, giapponese compreso.
- Il doppiaggio a volte accelera per stare nei tempi (fino a 1,45 volte): ascoltare almeno inglese e giapponese.
- `montaggio/intervista-olio-corato-1080p.mp4` (vecchia versione da 4:06) e `intervista-BOZZA-720p.mp4` si possono cancellare: la versione buona è `intervista-olio-corato-v3-1080p.mp4` (senza la musica nuova).
- Il dialetto coratino nel glossario resta da aggiungere: l'intervista ne ha una sola parola ("Dèu gràzzie").

## Locandina e sticker (13 dicembre)

In `lavoro/locandina/`, fatti in VectorCraft con palette e caratteri del sito. Tre cartelle:

- `finale/`: quello da stampare.
  - `locandina-coratina.pdf` (vettoriale, formato ISO: A3 o A4 senza ritocchi), `.png` (A3 a 300 dpi), `.vectorcraft`. "la" piccolo e COR / ATI / NA in Young Serif ingrassato giallo olio su verde scuro; ciuffetto di tre olive con la buccia vera (scura, invaiata, verde, ricolorate a script dalla foto di Habib M'henni) e foglie del ramo di Coratina di MerchantAdventurer; contorni chiari delle lettere sopra le foto, retini e linee con stella come nell'ispirazione; QR bianco senza riquadro.
  - `sticker/`: tondo, a forma di oliva lucida (QR su piastra viola scuro, senza non si legge), quadrato con le foglie. PNG trasparenti @3x, `sticker-coratina.pdf` e `.vectorcraft`, `mockup-sticker@2x.png`. Sullo sticker quadrato manca il credito delle foglie: va messo dove si distribuiscono.
  - QR a correzione alta (H), letti con OpenCV fino a un quarto della misura. Portano a https://domenicolagiacrusblack-ctrl.github.io/PatrimonioOlive/: se cambia l'indirizzo vanno rifatti.
- `versioni-precedenti/`: `locandina-v1` (chiara, foto del frantoio), `v2` (ramo scontornato, prima prova sull'ispirazione), `v3` (OLIO DI CORATO, olive e getto d'olio), `v4` (oliva gigante lucida, "troppo finta"); `sticker-v1/` (sticker chiari).
- `materiali/`: `foto-originali/` (Wikimedia Commons, CC BY-SA 4.0: olive di Habib M'henni, ramo di MerchantAdventurer, olio dal frantoio di PROPOLI87), `ritagli/` (scontorni e olive ritoccate a script), `qr/` (SVG), `marchio.svg`. I `.vectorcraft` hanno le immagini incorporate: spostare i materiali non li rompe.
- **Viola oliva Coratina `#3e1437`**: colore della buccia matura (tono medio delle olive della v4 e della locandina finale). Si usa per la grafica di locandina e sticker, non è nella palette del sito.
- Locandine e sticker derivano da foto CC BY-SA 4.0: vanno condivisi con la stessa licenza.
- **Nuova locandina `Cor (2).svg` (17 dicembre)**: la foto delle quattro olive bagnate è di Dom, non serve credito. Versione col QR in `finale/con-qr/`, fatta in VectorCraft (`.vectorcraft` modificabile): QR a puntini viola su lastra lime con "SCOPRI IL SITO", in basso a destra in linea con "NA"; alone viola `#3e1437` di 2,2 px dietro i contorni lime delle lettere, per staccare A e T dall'oliva verde e dalla foglia. La I di ATI resta quella originale (scelta di Dom). Foto rifatta con scontorno pulito (`materiali/ritagli/olive-locandina-pulite-4x.png`: bordo liscio, niente filo nero né alone verde), bordino lime di 4 px sulla sua sagoma, tolto sulle lettere e lungo i bordi del foglio; oggetto "Bordino foto". Pagina 736×1030 pt, non A4: stampare "adatta alla pagina".

## Prima di pubblicare (fatto)

Nomi dei volontari, ente e contatto; indirizzo del sito; licenza del video CC BY-SA 4.0 con gli autori degli spezzoni nei titoli di coda e nella pagina Privacy; `montaggio/`, `Per Roberto/` e `materiale informativo/` esclusi da GitHub nel `.gitignore`. Restano la rilettura madrelingua e i controlli di accessibilità del README.
