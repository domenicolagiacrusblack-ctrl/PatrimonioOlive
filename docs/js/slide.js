/* =========================================================
   Scorrimento a slide (pagine con class="a-slide" su <html>).
   Rotella, touchpad, frecce, Pagina su/giu' e barra spaziatrice portano
   alla sezione dopo o a quella prima. Solo su schermi grandi: sul telefono
   e sugli schermi bassi si scorre normalmente.
   Se una sezione e' piu' alta dello schermo (testo ingrandito, spiegazione aperta)
   prima la si legge fino in fondo, poi si passa alla successiva.
   Con "Animazioni no" (pannello Lettura) o "riduci movimento" del sistema
   il salto e' istantaneo invece che animato.
   Non interviene nei campi di testo, nei menu aperti, con Ctrl/Alt/Cmd.
   ========================================================= */
(function () {
  "use strict";
  var radice = document.documentElement;
  if (!radice.classList.contains("a-slide")) return;

  var adatto = window.matchMedia("(min-width: 861px) and (min-height: 521px)");
  var calmoSistema = window.matchMedia("(prefers-reduced-motion: reduce)");
  var SOGLIA = 25, bloccato = false, accumulo = 0, azzera, inizio = 0, ultimo = 0;

  function calmo() { return calmoSistema.matches || radice.getAttribute("data-movimento") === "ridotto"; }
  // spazio in alto: la barra dei capitoli, o lo scroll-padding del CSS se e' piu' grande.
  // Devono coincidere, altrimenti l'aggancio del CSS ferma la pagina prima della sezione
  // e lo script crede di essere ancora in quella di prima (blocco sulla home, 13/12/2026).
  function barra() {
    var b = document.querySelector(".capitoli-pagina");
    var h = b && getComputedStyle(b).position === "sticky" ? b.offsetHeight : 0;
    return Math.max(h, parseFloat(getComputedStyle(radice).scrollPaddingTop) || 0);
  }
  function sezioni() {
    return Array.prototype.slice.call(document.querySelectorAll(".testata, .meta, .giallo, .piena, .prossimo-grande, .piede"));
  }
  function attuale(lista, alto) {
    var i = 0;
    lista.forEach(function (el, n) { if (el.getBoundingClientRect().top <= alto + 8) i = n; });
    return i;
  }
  function vai(verso) {
    var alto = barra(), lista = sezioni(), i = attuale(lista, alto), el = lista[i];
    var r = el.getBoundingClientRect(), modo = calmo() ? "auto" : "smooth";
    // sezione piu' alta dello schermo: prima si scorre dentro di lei
    if (verso > 0 && r.bottom > window.innerHeight + 4) {
      window.scrollBy({ top: Math.min(r.bottom - window.innerHeight, (window.innerHeight - alto) * 0.85), behavior: modo });
      return;
    }
    if (verso < 0 && r.top < alto - 4) {
      window.scrollBy({ top: Math.max(r.top - alto, -(window.innerHeight - alto) * 0.85), behavior: modo });
      return;
    }
    var j = Math.max(0, Math.min(lista.length - 1, i + verso)), dopo = lista[j];
    // se la sezione "dopo" e' gia' al suo posto, si salta alla successiva: mai fermi
    while (dopo !== el && Math.abs(dopo.getBoundingClientRect().top - alto) < 12 && j + verso >= 0 && j + verso < lista.length) {
      j += verso; dopo = lista[j];
    }
    if (dopo === el) return;
    if (dopo.classList.contains("piede")) {
      window.scrollTo({ top: document.documentElement.scrollHeight, behavior: modo });
    } else if (verso < 0 && dopo.classList.contains("testata")) {
      window.scrollTo({ top: 0, behavior: modo });
    } else {
      window.scrollTo({ top: window.scrollY + dopo.getBoundingClientRect().top - alto, behavior: modo });
    }
  }
  // il blocco resta finche' arriva l'inerzia del touchpad: si sblocca dopo una breve pausa
  function blocca() {
    bloccato = true; inizio = ultimo = Date.now();
    var minimo = calmo() ? 250 : 650;
    (function controlla() {
      var ora = Date.now();
      if (ora - inizio >= minimo && ora - ultimo > 160) { bloccato = false; accumulo = 0; }
      else window.setTimeout(controlla, 50);
    })();
  }
  function libero(t) {
    return !t.closest || !t.closest("input, textarea, select, [contenteditable], .lingue-menu[open], .pannello:not([hidden]), .trascrizione");
  }

  window.addEventListener("wheel", function (e) {
    if (!adatto.matches || e.ctrlKey || Math.abs(e.deltaX) > Math.abs(e.deltaY) || !libero(e.target)) return;
    e.preventDefault();
    if (bloccato) { ultimo = Date.now(); return; }
    accumulo += e.deltaY;
    window.clearTimeout(azzera);
    azzera = window.setTimeout(function () { accumulo = 0; }, 200);
    if (Math.abs(accumulo) >= SOGLIA) { vai(accumulo > 0 ? 1 : -1); blocca(); }
  }, { passive: false });

  window.addEventListener("keydown", function (e) {
    if (!adatto.matches || e.ctrlKey || e.altKey || e.metaKey || !libero(e.target)) return;
    var tag = e.target.tagName, verso = 0;
    var spazioLibero = tag !== "SUMMARY" && tag !== "BUTTON" && tag !== "A" && tag !== "VIDEO";
    if (e.key === "ArrowDown" || e.key === "PageDown" || (e.key === " " && !e.shiftKey && spazioLibero)) verso = 1;
    if (e.key === "ArrowUp" || e.key === "PageUp" || (e.key === " " && e.shiftKey && spazioLibero)) verso = -1;
    if (!verso) return;
    e.preventDefault();
    if (bloccato) return;
    vai(verso); blocca();
  });
})();
