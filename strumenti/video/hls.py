"""Prepara il video per il sito in HLS (segmenti fMP4 da 6 s, tutti molto sotto i 100 MB di GitHub).

python hls.py video <ingresso.mp4> <nome> <larghezza> <altezza> <kbps> [filtro]   # due passate, solo immagine;
                                                                      # filtro: ffmpeg -vf messo prima della scala
python hls.py audio <ingresso.wav> <lingua>                              # traccia audio AAC
python hls.py master                                                     # scrive le playlist principali

Struttura in docs/video/hls/: o1080, o540 (orizzontale), v1920, v960 (verticale), audio-<lingua>,
master-orizzontale.m3u8 e master-verticale.m3u8. Ogni lingua dell'audio è una traccia alternativa
dello stesso video: il lettore la cambia senza ricaricare l'immagine.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

FFMPEG = r"C:\Users\domen\OneDrive\Desktop\Faster-Whisper-XXL_r192.3.4_windows\Faster-Whisper-XXL\ffmpeg.exe"
RADICE = Path(__file__).resolve().parent.parent.parent
HLS = RADICE / "docs" / "video" / "hls"
LINGUE = ["it", "en", "fr", "es", "ar", "ro", "sq", "uk", "ja"]
NOMI = {"it": "Italiano", "en": "English", "fr": "Français", "es": "Español", "ar": "العربية",
        "ro": "Română", "sq": "Shqip", "uk": "Українська", "ja": "日本語"}


def video(ingresso, nome, w, h, kbps, filtro=""):
    out = HLS / nome
    out.mkdir(parents=True, exist_ok=True)
    w, h, kbps = int(w), int(h), int(kbps)
    livello = "4.1" if w * h > 1280 * 720 else "3.1"
    scala = f"scale={w}:{h}:flags=lanczos,format=yuv420p"
    comune = ["-an", "-vf", f"{filtro},{scala}" if filtro else scala, "-c:v", "libx264", "-preset", "slow",
              "-profile:v", "high", "-level:v", livello, "-b:v", f"{kbps}k", "-maxrate", f"{int(kbps * 1.6)}k",
              "-bufsize", f"{kbps * 3}k", "-g", "50", "-keyint_min", "50", "-sc_threshold", "0",
              "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-r", "25"]
    with tempfile.TemporaryDirectory() as d:
        log = str(Path(d) / "pass")
        tmp = str(Path(d) / "v.mp4")
        subprocess.run([FFMPEG, "-v", "error", "-y", "-i", ingresso] + comune + ["-pass", "1", "-passlogfile", log,
                        "-f", "mp4", "NUL"], check=True)
        subprocess.run([FFMPEG, "-v", "error", "-y", "-i", ingresso] + comune + ["-pass", "2", "-passlogfile", log,
                        "-movflags", "+faststart", tmp], check=True)
        segmenta(tmp, out)
    info = {"w": w, "h": h, "kbps": kbps, "codec": "avc1.640029" if livello == "4.1" else "avc1.64001f"}
    (out / "info.json").write_text(json.dumps(info), encoding="utf-8")


def segmenta(ingresso, out):
    for f in out.glob("*.m4s"):
        f.unlink()
    subprocess.run([FFMPEG, "-v", "error", "-y", "-i", str(Path(ingresso).resolve()), "-c", "copy", "-f", "hls", "-hls_time", "6",
                    "-hls_playlist_type", "vod", "-hls_segment_type", "fmp4",
                    "-hls_fmp4_init_filename", "init.mp4", "-hls_segment_filename", "s%03d.m4s",
                    "index.m3u8"], check=True, cwd=out)  # cwd: ffmpeg scrive init.mp4 nella cartella corrente


def audio(ingresso, lingua):
    out = HLS / f"audio-{lingua}"
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        tmp = str(Path(d) / "a.mp4")
        subprocess.run([FFMPEG, "-v", "error", "-y", "-i", ingresso, "-vn", "-c:a", "aac", "-b:a", "128k",
                        "-ar", "48000", "-ac", "2", "-metadata:s:a:0", f"language={lingua}", tmp], check=True)
        segmenta(tmp, out)


def banda(cartella):
    """Banda massima e media misurate sui segmenti (bit/s)."""
    pl = (cartella / "index.m3u8").read_text(encoding="utf-8").splitlines()
    durate, nomi = [], []
    for i, r in enumerate(pl):
        if r.startswith("#EXTINF:"):
            durate.append(float(r[8:].split(",")[0]))
            nomi.append(pl[i + 1])
    bits = [(cartella / n).stat().st_size * 8 for n in nomi]
    picco = max(b / d for b, d in zip(bits, durate))
    media = sum(bits) / sum(durate)
    return int(picco), int(media)


def master():
    a_picco, a_media = banda(HLS / "audio-it")
    righe_audio = []
    for l in LINGUE:
        if not (HLS / f"audio-{l}" / "index.m3u8").exists():
            continue
        orig = l == "it"
        righe_audio.append(
            f'#EXT-X-MEDIA:TYPE=AUDIO,GROUP-ID="aud",LANGUAGE="{l}",NAME="{NOMI[l]}",'
            f'DEFAULT={"YES" if orig else "NO"},AUTOSELECT={"YES" if orig else "NO"},CHANNELS="2",'
            f'URI="audio-{l}/index.m3u8"')
    for nome, varianti in (("orizzontale", ["o1080", "o540"]), ("verticale", ["v1920", "v960"])):
        righe = ["#EXTM3U", "#EXT-X-VERSION:7", "#EXT-X-INDEPENDENT-SEGMENTS"] + righe_audio
        for v in varianti:
            c = HLS / v
            if not (c / "index.m3u8").exists():
                continue
            info = json.loads((c / "info.json").read_text(encoding="utf-8"))
            picco, media = banda(c)
            righe.append(f'#EXT-X-STREAM-INF:BANDWIDTH={picco + a_picco},AVERAGE-BANDWIDTH={media + a_media},'
                         f'RESOLUTION={info["w"]}x{info["h"]},FRAME-RATE=25.000,'
                         f'CODECS="{info["codec"]},mp4a.40.2",AUDIO="aud"')
            righe.append(f"{v}/index.m3u8")
        (HLS / f"master-{nome}.m3u8").write_text("\n".join(righe) + "\n", encoding="utf-8")
    print("playlist scritte")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "video":
        video(*sys.argv[2:8])
    elif cmd == "audio":
        audio(sys.argv[2], sys.argv[3])
    elif cmd == "master":
        master()
