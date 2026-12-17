/* =========================================================
   Preferenze di lettura e "leggi ad alta voce".
   Le scelte restano SOLO nel browser di chi visita
   (localStorage): il sito non le riceve e non le invia a nessuno.
   Il sito funziona anche con JavaScript spento.
   ========================================================= */
(function () {
  "use strict";

  var radice = document.documentElement;
  radice.classList.add("js");   // senza JavaScript il menu resta sempre aperto
  var CHIAVE = "olio-corato-preferenze";

  var predefinite = {
    dimensione: 0,       // passi: -1, 0, 1, 2, 3
    contrasto: "normale",
    tema: "auto",
    lettura: "normale",
    movimento: "auto"
  };

  function leggi() {
    try {
      var salvate = JSON.parse(localStorage.getItem(CHIAVE) || "{}");
      return Object.assign({}, predefinite, salvate);
    } catch (e) {
      return Object.assign({}, predefinite);
    }
  }

  function salva(pref) {
    try { localStorage.setItem(CHIAVE, JSON.stringify(pref)); } catch (e) { /* modalità privata: pazienza */ }
  }

  function applica(pref) {
    var scala = [1, 1.125, 1.3, 1.5, 1.75];  // indice = dimensione + 1
    radice.style.setProperty("--dimensione", scala[pref.dimensione + 1] + "rem");
    // --scala ingrandisce la base della pagina: cresce anche cio' che e' misurato in rem (titoli e righe delle slide)
    radice.style.setProperty("--scala", scala[pref.dimensione + 1] / 1.125);
    radice.setAttribute("data-contrasto", pref.contrasto);
    radice.setAttribute("data-lettura", pref.lettura);
    radice.setAttribute("data-movimento", pref.movimento);
    if (pref.tema === "auto") radice.removeAttribute("data-tema");
    else radice.setAttribute("data-tema", pref.tema);

    // Aggiorna lo stato dei bottoni (aria-pressed) per i lettori di schermo
    document.querySelectorAll("[data-pref]").forEach(function (b) {
      var nome = b.getAttribute("data-pref");
      var valore = b.getAttribute("data-valore");
      if (valore !== null) b.setAttribute("aria-pressed", String(pref[nome] === valore));
    });
    var indicatore = document.getElementById("dimensione-attuale");
    if (indicatore) indicatore.textContent = Math.round(scala[pref.dimensione + 1] * 100 / 1.125) + "%";
  }

  var pref = leggi();
  applica(pref);  // subito, per evitare il "lampo" di stile sbagliato

  function msg(k) {
    var z = document.getElementById("annunci");
    return (z && z.getAttribute("data-" + k)) || "";
  }

  function annuncia(testo) {
    var zona = document.getElementById("annunci");
    if (!zona) return;
    zona.textContent = "";
    setTimeout(function () { zona.textContent = testo; }, 50);
  }

  document.addEventListener("DOMContentLoaded", function () {
    applica(pref);

    // La barra in alto resta fissa mentre si scorre: il CSS usa la sua altezza (--alto-testata)
    // per mettere sotto di lei la barra dei capitoli e per fermare i link interni al punto giusto.
    // Col menu aperto sul telefono la barra si allunga: l'altezza resta quella da chiuso.
    var testata = document.querySelector(".testata");
    if (testata) {
      var stretto = window.matchMedia("(max-width: 980px)");
      var misura = function () {
        if (stretto.matches && testata.querySelector(".nav.aperto")) return;
        radice.style.setProperty("--alto-testata", testata.offsetHeight + "px");
      };
      misura();
      if (window.ResizeObserver) new ResizeObserver(misura).observe(testata);
      else window.addEventListener("resize", misura);
    }

    // Apri / chiudi il pannello
    var apri = document.getElementById("apri-pannello");
    var pannello = document.getElementById("pannello-lettura");
    if (apri && pannello) {
      apri.addEventListener("click", function () {
        var aperto = apri.getAttribute("aria-expanded") === "true";
        apri.setAttribute("aria-expanded", String(!aperto));
        pannello.hidden = aperto;
        if (!aperto) pannello.querySelector("button").focus();
      });
      // Esc chiude il pannello e riporta il focus al bottone
      pannello.addEventListener("keydown", function (e) {
        if (e.key === "Escape") {
          pannello.hidden = true;
          apri.setAttribute("aria-expanded", "false");
          apri.focus();
        }
      });
    }

    // Bottoni con valore fisso (contrasto, tema, lettura, movimento)
    document.querySelectorAll("[data-pref][data-valore]").forEach(function (b) {
      b.addEventListener("click", function () {
        var nome = b.getAttribute("data-pref"), valore = b.getAttribute("data-valore");
        var colori = (nome === "tema" || nome === "contrasto") && pref[nome] !== valore;
        pref[nome] = valore;
        salva(pref);
        if (colori) cambiaColori(b, function () { applica(pref); });
        else if (nome === "lettura") cambiaMisure(function () { applica(pref); });
        else applica(pref);
        annuncia(msg("cambiata") + " " + b.textContent.trim());
      });
    });

    // Testo più grande / più piccolo
    var piu = document.getElementById("testo-piu");
    var meno = document.getElementById("testo-meno");
    if (piu) piu.addEventListener("click", function () {
      var prima = pref.dimensione;
      pref.dimensione = Math.min(3, pref.dimensione + 1); salva(pref);
      if (pref.dimensione !== prima) cambiaMisure(function () { applica(pref); });
      annuncia(msg("grande"));
    });
    if (meno) meno.addEventListener("click", function () {
      var prima = pref.dimensione;
      pref.dimensione = Math.max(-1, pref.dimensione - 1); salva(pref);
      if (pref.dimensione !== prima) cambiaMisure(function () { applica(pref); });
      annuncia(msg("piccolo"));
    });

    // Ripristina e cancella tutto quello che è stato salvato
    var reset = document.getElementById("ripristina");
    if (reset) reset.addEventListener("click", function () {
      try { localStorage.removeItem(CHIAVE); } catch (e) {}
      var colori = pref.tema !== predefinite.tema || pref.contrasto !== predefinite.contrasto;
      pref = Object.assign({}, predefinite);
      if (colori) cambiaColori(reset, function () { applica(pref); });
      else cambiaMisure(function () { applica(pref); });
      annuncia(msg("ripristinate"));
    });

    impostaLetturaVoce();

    // Menu delle lingue: si chiude con Esc o cliccando fuori
    var lingue = document.querySelector(".lingue-menu");
    if (lingue) {
      document.addEventListener("click", function (e) {
        if (lingue.open && !lingue.contains(e.target)) lingue.open = false;
      });
      lingue.addEventListener("keydown", function (e) {
        if (e.key === "Escape" && lingue.open) { lingue.open = false; lingue.querySelector("summary").focus(); }
      });
    }

    // Menu a scomparsa sugli schermi piccoli
    var menuBottone = document.getElementById("menu-bottone");
    var menu = document.getElementById("menu");
    if (menuBottone && menu) {
      menuBottone.addEventListener("click", function () {
        var aperto = menuBottone.getAttribute("aria-expanded") === "true";
        menuBottone.setAttribute("aria-expanded", String(!aperto));
        menu.classList.toggle("aperto", !aperto);
      });
    }
  });

  /* ---------- Cambio di colori: i nuovi colori si allargano a cerchio dal bottone premuto ----------
     Senza View Transitions, o con "Animazioni no" / riduci movimento, i colori cambiano e basta. */
  function senzaPassaggi() {
    return !document.startViewTransition ||
      window.matchMedia("(prefers-reduced-motion: reduce)").matches ||
      radice.getAttribute("data-movimento") === "ridotto";
  }

  /* Grandezza del testo e spazi: morph. Ogni blocco sullo schermo (titolo, paragrafo, foto,
     bottone) riceve per un attimo un nome di passaggio, così cresce e scivola dalla misura
     vecchia a quella nuova invece di saltare. Solo i blocchi vicini allo schermo: gli altri non si vedono. */
  // Un blocco viaggia intero con quello che contiene (il menu, la lista delle lingue, una voce con foto):
  // oltre una trentina di pezzi il browser perde fotogrammi. Solo il pannello Lettura si divide nei suoi
  // gruppi (titolo, scelte, nota), così il riquadro si allunga e i gruppi gli scivolano dentro.
  var BLOCCHI = "nav, .lingue-lista, .pannello, .pannello > *, .fascia, h1, h2, h3, h4, p, li, a, img, video, figure, blockquote, button, summary, label, .bottone";
  var MASSIMO = 28;
  function cambiaMisure(cambia) {
    if (senzaPassaggi()) { cambia(); return; }
    var alto = -innerHeight * 0.15, basso = innerHeight * 1.15;
    var scelti = [], testi = {};
    document.querySelectorAll(BLOCCHI).forEach(function (el) {
      if (scelti.length >= MASSIMO) return;
      // la barra in alto non fa passaggi di misura: cambia subito, ferma sopra la pagina (il pannello sì)
      if (el.closest(".testata") && !el.closest(".pannello")) return;
      for (var p = el.parentElement; p; p = p.parentElement)                         // viaggia già col suo blocco
        if (p._morph && !p.classList.contains("pannello")) return;
      var r = el.getBoundingClientRect();
      if (!r.width || r.bottom < alto || r.top > basso) return;
      if (getComputedStyle(el).viewTransitionName !== "none") return;                // foto e testata hanno già il loro
      var nome = "morph-" + scelti.length;
      el._morph = true;
      el.style.viewTransitionName = nome;
      // il riquadro del pannello (vuoto: i suoi gruppi viaggiano a parte) si stira fino alla misura nuova;
      // le scritte crescono davvero, dalla grandezza dei caratteri vecchia a quella nuova
      var riquadro = el.classList.contains("pannello");
      // quello che sta nella barra in alto resta sopra la pagina, come la barra
      el.style.viewTransitionClass = (riquadro ? "morph riquadro" : "morph") + (el.closest(".testata") ? " testa" : "");
      if (!riquadro) testi[nome] = { el: el, corpo: parseFloat(getComputedStyle(el).fontSize) };
      scelti.push(el);
    });
    radice.classList.add("dolce");
    var t = document.startViewTransition(cambia);
    var scale = [];
    t.ready.then(function () { scale = soloScala(testi); }).catch(function () {});
    t.finished.finally(function () {
      // le scale restano ferme sull'ultimo fotogramma finché non si tolgono: non devono toccare il passaggio dopo
      scale.forEach(function (a) { a.cancel(); });
      radice.classList.remove("dolce");
      scelti.forEach(function (el) { el._morph = false; el.style.viewTransitionName = ""; el.style.viewTransitionClass = ""; });
    });
  }

  /* Di suo il browser anima larghezza e altezza di ogni riquadro: ricalcoli a ogni fotogramma.
     Qui si anima solo spostamento e scala, che la scheda grafica fa da sola, senza perdere fotogrammi.
     - riquadri (pannello, barra in alto): restano della misura finale e partono stirati a quella vecchia
     - scritte: il riquadro si sposta e basta; dentro, il testo vecchio cresce fino alla grandezza nuova
       e quello nuovo parte dalla grandezza vecchia: si vede il testo crescere (o calare), mai deformato,
       e lo scambio fra i due avviene a metà strada, quando hanno la stessa misura */
  function soloScala(testi) {
    var durata = 600, curva = "cubic-bezier(.22, 1, .36, 1)", fatte = [];
    document.getAnimations().forEach(function (a) {
      var e = a.effect, p = e && e.pseudoElement;
      if (!p || p.indexOf("::view-transition-group(") !== 0 || p.indexOf("(root)") > 0) return;
      var k = e.getKeyframes();
      if (k.length < 2 || !k[0].width) return;
      var w0 = parseFloat(k[0].width), h0 = parseFloat(k[0].height);
      var w1 = parseFloat(k[k.length - 1].width), h1 = parseFloat(k[k.length - 1].height);
      if (!w1 || !h1) return;
      var nome = p.slice(24, -1), testo = testi[nome];
      var inizio = testo ? k[0].transform : k[0].transform + " scale(" + (w0 / w1) + ", " + (h0 / h1) + ")";
      e.setKeyframes([
        { transform: inizio, width: w1 + "px", height: h1 + "px" },
        { transform: k[k.length - 1].transform, width: w1 + "px", height: h1 + "px" }
      ]);
      if (!testo) return;
      // quanto cresce il testo: dalla grandezza dei caratteri; con gli spazi (caratteri uguali) dalla larghezza
      var fattore = parseFloat(getComputedStyle(testo.el).fontSize) / testo.corpo;
      if (Math.abs(fattore - 1) < 0.01) fattore = w1 / w0;
      if (!isFinite(fattore) || Math.abs(fattore - 1) < 0.01) return;
      var tempi = { duration: durata, easing: curva, fill: "both" };
      fatte.push(radice.animate({ transform: ["scale(1)", "scale(" + fattore + ")"] },
        Object.assign({ pseudoElement: "::view-transition-old(" + nome + ")" }, tempi)));
      fatte.push(radice.animate({ transform: ["scale(" + (1 / fattore) + ")", "scale(1)"] },
        Object.assign({ pseudoElement: "::view-transition-new(" + nome + ")" }, tempi)));
    });
    return fatte;
  }

  function cambiaColori(bottone, cambia) {
    if (senzaPassaggi()) { cambia(); return; }
    var r = bottone.getBoundingClientRect();
    var x = r.left + r.width / 2, y = r.top + r.height / 2;
    if (!r.width) { x = innerWidth / 2; y = innerHeight / 2; }   // bottone nascosto: dal centro
    // raggio fino all'angolo più lontano dello schermo
    var raggio = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
    radice.classList.add("wipe");
    var t = document.startViewTransition(cambia);
    t.ready.then(function () {
      radice.animate(
        { clipPath: ["circle(0px at " + x + "px " + y + "px)", "circle(" + raggio + "px at " + x + "px " + y + "px)"] },
        { duration: 850, easing: "cubic-bezier(.22, 1, .36, 1)", pseudoElement: "::view-transition-new(root)" }
      );
    }).catch(function () {});
    t.finished.finally(function () { radice.classList.remove("wipe"); });
  }

  /* ---------- Leggi ad alta voce ----------
     Usa la sintesi vocale del sistema operativo.
     Scegliamo SOLO voci locali (localService): alcune voci
     "online" del browser manderebbero il testo a server esterni. */
  function impostaLetturaVoce() {
    var bottone = document.getElementById("leggi-pagina");
    if (!bottone) return;
    if (!("speechSynthesis" in window)) { bottone.hidden = true; return; }

    var sintesi = window.speechSynthesis;
    function etichetta(t) {
      var e = bottone.querySelector(".etichetta");
      if (e) e.textContent = t; else bottone.textContent = t;
    }
    var inLettura = false;

    function voceLocale(lingua) {
      var voci = sintesi.getVoices().filter(function (v) { return v.localService; });
      return voci.find(function (v) { return v.lang.toLowerCase().indexOf(lingua) === 0; }) || null;
    }

    bottone.addEventListener("click", function () {
      if (inLettura) {
        sintesi.cancel(); inLettura = false;
        bottone.setAttribute("aria-pressed", "false");
        etichetta(bottone.getAttribute("data-ascolta"));
        return;
      }
      var lingua = (document.documentElement.lang || "it").slice(0, 2);
      var voce = voceLocale(lingua);
      if (!voce) {
        annuncia(msg("novoce"));
        return;
      }
      var contenuto = document.getElementById("contenuto");
      var testo = contenuto ? contenuto.innerText : document.body.innerText;
      var frase = new SpeechSynthesisUtterance(testo);
      frase.voice = voce; frase.lang = voce.lang; frase.rate = 0.95;
      frase.onend = function () {
        inLettura = false;
        bottone.setAttribute("aria-pressed", "false");
        etichetta(bottone.getAttribute("data-ascolta"));
      };
      sintesi.cancel();
      sintesi.speak(frase);
      inLettura = true;
      bottone.setAttribute("aria-pressed", "true");
      etichetta(bottone.getAttribute("data-ferma"));
    });
    // Alcuni browser caricano le voci in ritardo
    if (sintesi.onvoiceschanged !== undefined) sintesi.onvoiceschanged = function () {};
  }
})();

/* =========================================================
   Animazioni del percorso: le parti entrano quando arrivano sullo schermo.
   Senza JavaScript, o con "Animazioni: no", tutto è già visibile e fermo.
   ========================================================= */
(function () {
  "use strict";
  if (!("IntersectionObserver" in window)) return;
  var parti = document.querySelectorAll(".passaggi, .capitoli, .continua");
  if (!parti.length) return;
  document.documentElement.classList.add("anima");
  var osserva = new IntersectionObserver(function (voci) {
    voci.forEach(function (v) {
      if (v.isIntersecting) { v.target.classList.add("visto"); osserva.unobserve(v.target); }
    });
  }, { rootMargin: "0px 0px -12% 0px" });
  parti.forEach(function (p) { osserva.observe(p); });
})();

/* =========================================================
   Gesti curati (17/12/2026). Senza JavaScript tutto funziona uguale, solo senza questi dettagli.
   - pillola che scivola sotto la scelta attiva del pannello Lettura
   - interruttori (Ascolta, Lettura) che si schiacciano quando cambiano stato
   - il pannello Lettura nasce dal punto in cui si trova il suo bottone
   - le foto che arrivano tardi hanno un segnaposto, poi si mettono a fuoco
   ========================================================= */
(function () {
  "use strict";

  function pronto(fn) {
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", fn);
    else fn();
  }

  pronto(function () {
    /* --- Pillola: una per ogni gruppo di scelte (tema, contrasto, spazi, animazioni) --- */
    var pillole = [];
    document.querySelectorAll(".scelte").forEach(function (gruppo) {
      var nomi = [];
      gruppo.querySelectorAll("[data-pref][data-valore]").forEach(function (b) {
        var n = b.getAttribute("data-pref");
        if (nomi.indexOf(n) < 0) nomi.push(n);
      });
      if (!nomi.length) return;
      gruppo.classList.add("con-pillola");
      nomi.forEach(function (n) {
        var p = document.createElement("span");
        p.className = "pillola";
        p.setAttribute("aria-hidden", "true");
        gruppo.insertBefore(p, gruppo.firstChild);
        pillole.push({ el: p, gruppo: gruppo, nome: n });
      });
    });

    function mettiPillole(subito) {
      pillole.forEach(function (x) {
        var attivo = x.gruppo.querySelector('[data-pref="' + x.nome + '"][aria-pressed="true"]');
        if (!attivo || !attivo.offsetWidth) return;   // pannello chiuso: si misura quando si apre
        if (subito || !x.el.classList.contains("pronta")) {
          x.el.classList.remove("pronta");
          x.el.style.transition = "none";
        }
        x.el.style.width = attivo.offsetWidth + "px";
        x.el.style.height = attivo.offsetHeight + "px";
        x.el.style.translate = attivo.offsetLeft + "px " + attivo.offsetTop + "px";
        if (!x.el.classList.contains("pronta")) {
          void x.el.offsetWidth;          // fissa la posizione di partenza senza animarla
          x.el.style.transition = "";
          x.el.classList.add("pronta");
        }
      });
    }
    if (pillole.length) {
      // aria-pressed lo cambia applica(): basta osservarlo
      new MutationObserver(function () { mettiPillole(false); })
        .observe(document.getElementById("pannello-lettura") || document.body, { attributes: true, subtree: true, attributeFilter: ["aria-pressed"] });
      window.addEventListener("resize", function () { mettiPillole(true); });
      // cambiando la grandezza del testo i bottoni cambiano misura
      new MutationObserver(function () { requestAnimationFrame(function () { mettiPillole(true); }); })
        .observe(document.documentElement, { attributes: true, attributeFilter: ["style", "data-lettura"] });
    }

    /* --- Il pannello nasce dal suo bottone; gli interruttori si schiacciano --- */
    var apri = document.getElementById("apri-pannello");
    var pannello = document.getElementById("pannello-lettura");
    if (apri && pannello) {
      // dopo il gestore che apre: il pannello e' gia' visibile e si puo' misurare.
      // offsetLeft non risente della scala dell'animazione, getBoundingClientRect si'.
      apri.addEventListener("click", function () {
        if (pannello.hidden) return;
        var x = apri.offsetLeft + apri.offsetWidth / 2 - pannello.offsetLeft;
        pannello.style.setProperty("--origine-x", Math.round(x) + "px");
        mettiPillole(true);
      });
      // banner in sovrapposizione: un clic fuori lo chiude
      document.addEventListener("click", function (e) {
        if (pannello.hidden || pannello.contains(e.target) || apri.contains(e.target)) return;
        pannello.hidden = true;
        apri.setAttribute("aria-expanded", "false");
      });
    }
    document.querySelectorAll("#leggi-pagina, #apri-pannello").forEach(function (b) {
      b.addEventListener("click", function () {
        b.classList.remove("schiaccia");
        void b.offsetWidth;
        b.classList.add("schiaccia");
      });
      b.addEventListener("animationend", function () { b.classList.remove("schiaccia"); });
    });

    /* --- Segnaposto delle foto: solo per quelle che non sono ancora arrivate --- */
    document.querySelectorAll("main img[loading='lazy']").forEach(function (img) {
      if (img.complete && img.naturalWidth) return;
      img.classList.add("in-attesa");
      function fine() {
        img.classList.remove("in-attesa");
        img.classList.add("arrivata");
        img.addEventListener("animationend", function () { img.classList.remove("arrivata"); }, { once: true });
      }
      img.addEventListener("load", fine, { once: true });
      img.addEventListener("error", function () { img.classList.remove("in-attesa"); }, { once: true });
    });
  });
})();
