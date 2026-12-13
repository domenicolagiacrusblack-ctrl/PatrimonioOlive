/* =========================================================
   Lettore dell'intervista
   - video in HLS (segmenti piccoli, tutto sul nostro sito)
   - sul telefono tenuto in verticale: versione verticale
   - cambio della lingua della voce senza ricaricare il video
   - trascrizione che segue il video e permette di saltare a un punto
   Niente YouTube, niente cookie. Il video si scarica solo dopo "play".
   ========================================================= */
(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", function () {
    var video = document.getElementById("video-intervista");
    if (!video) return;

    /* ---------- Quale versione ---------- */
    var telefono = window.matchMedia && window.matchMedia("(max-width: 760px) and (orientation: portrait)").matches;
    var sorgente = video.getAttribute(telefono ? "data-verticale" : "data-orizzontale");
    var lettore = video.closest(".lettore");
    if (telefono) {
      if (lettore) lettore.classList.add("verticale");
      var pv = video.getAttribute("data-poster-verticale");
      if (pv) video.setAttribute("poster", pv);
    }

    // Prima hls.js (permette di cambiare la lingua della voce ovunque); la lettura nativa
    // dell'HLS resta come ripiego, per esempio sugli iPhone più vecchi.
    var hls = null;
    var nativo = video.canPlayType("application/vnd.apple.mpegurl");
    if (window.Hls && window.Hls.isSupported()) {
      var src = video.querySelector("source");
      if (src) src.parentNode.removeChild(src);
      hls = new window.Hls({ enableWorker: false, autoStartLoad: false, capLevelToPlayerSize: true });
      hls.loadSource(sorgente);
      hls.attachMedia(video);
      video.hls = hls; // per i controlli dalla console
      var avviato = false;
      video.addEventListener("play", function () {
        if (!avviato) { avviato = true; hls.startLoad(); }
      });
      video.addEventListener("seeking", function () {
        if (!avviato) { avviato = true; hls.startLoad(); }
      });
    } else if (nativo) {
      var s = video.querySelector("source");
      if (s) s.src = sorgente;
      video.load();
    }

    /* ---------- Lingua della voce ----------
       Ogni lingua è una traccia audio dello stesso video. */
    var scelta = document.getElementById("lingua-audio");
    var avviso = document.getElementById("avviso-voce");
    function applicaVoce() {
      var lingua = scelta.value;
      if (hls) {
        var tracce = hls.audioTracks || [];
        for (var i = 0; i < tracce.length; i++) {
          if (tracce[i].lang === lingua) { hls.audioTrack = i; break; }
        }
      } else if (video.audioTracks) {
        for (var j = 0; j < video.audioTracks.length; j++) {
          video.audioTracks[j].enabled = video.audioTracks[j].language === lingua;
        }
      }
      var opzione = scelta.options[scelta.selectedIndex];
      if (avviso) avviso.hidden = opzione.getAttribute("data-sintetica") !== "si";
    }
    if (scelta) {
      scelta.addEventListener("change", applicaVoce);
      if (hls) hls.on(window.Hls.Events.AUDIO_TRACKS_UPDATED, function () { if (scelta.value !== "it") applicaVoce(); });
      if (video.audioTracks && video.audioTracks.addEventListener) {
        video.audioTracks.addEventListener("addtrack", function () { if (scelta.value !== "it") applicaVoce(); });
      }
    }

    /* ---------- Trascrizione collegata ----------
       Ogni paragrafo ha data-inizio in secondi. */
    var righe = Array.prototype.slice.call(document.querySelectorAll(".trascrizione [data-inizio]"));
    var modello = (document.querySelector(".trascrizione") || document.body).getAttribute("data-vai") || "{t}";
    righe.forEach(function (riga) {
      var vai = document.createElement("button");
      vai.type = "button";
      vai.className = "vai-al-punto";
      var sec = Number(riga.getAttribute("data-inizio"));
      var etichetta = Math.floor(sec / 60) + ":" + String(Math.floor(sec % 60)).padStart(2, "0");
      vai.textContent = etichetta;
      vai.setAttribute("aria-label", modello.replace("{t}", etichetta));
      vai.addEventListener("click", function () {
        video.currentTime = sec;
        video.focus();
      });
      riga.insertBefore(vai, riga.firstChild);
      riga.insertBefore(document.createTextNode(" "), vai.nextSibling);
    });

    var segui = document.getElementById("segui-trascrizione");
    video.addEventListener("timeupdate", function () {
      var t = video.currentTime;
      var attiva = null;
      righe.forEach(function (r) {
        if (Number(r.getAttribute("data-inizio")) <= t) attiva = r;
        r.classList.remove("attiva");
      });
      if (attiva) {
        attiva.classList.add("attiva");
        // scorre solo se chi legge l'ha chiesto: il movimento automatico può disorientare
        if (segui && segui.checked) attiva.scrollIntoView({ block: "nearest" });
      }
    });
  });
})();
