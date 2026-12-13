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
        pref[b.getAttribute("data-pref")] = b.getAttribute("data-valore");
        salva(pref); applica(pref);
        annuncia(msg("cambiata") + " " + b.textContent.trim());
      });
    });

    // Testo più grande / più piccolo
    var piu = document.getElementById("testo-piu");
    var meno = document.getElementById("testo-meno");
    if (piu) piu.addEventListener("click", function () {
      pref.dimensione = Math.min(3, pref.dimensione + 1); salva(pref); applica(pref);
      annuncia(msg("grande"));
    });
    if (meno) meno.addEventListener("click", function () {
      pref.dimensione = Math.max(-1, pref.dimensione - 1); salva(pref); applica(pref);
      annuncia(msg("piccolo"));
    });

    // Ripristina e cancella tutto quello che è stato salvato
    var reset = document.getElementById("ripristina");
    if (reset) reset.addEventListener("click", function () {
      try { localStorage.removeItem(CHIAVE); } catch (e) {}
      pref = Object.assign({}, predefinite); applica(pref);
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
