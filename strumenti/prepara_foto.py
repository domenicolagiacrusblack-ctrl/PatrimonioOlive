"""Aggiunge una foto scaricata da Wikimedia (tramite i dati di Openverse) a docs/img/foto e a strumenti/foto.json.
Uso interno: python strumenti/prepara_foto.py <file_scaricato> <dati_openverse.json> <id> <nome> [lingua_titolo] [ritaglio]"""
import json, sys, pathlib
from PIL import Image
RADICE = pathlib.Path(__file__).resolve().parent.parent
src, ovfile, k8, nome = sys.argv[1:5]
lingua = sys.argv[5] if len(sys.argv) > 5 else "en"
ritaglio = sys.argv[6] if len(sys.argv) > 6 else ""
T = json.load(open(ovfile, encoding="utf-8"))
x = T[[k for k in T if k.startswith(k8)][0]]
im = Image.open(src).convert("RGB")
w, h = im.size
if w / h < 1.5 and w >= h:              # orizzontale ma troppo alta: porto a 3:2
    nh = round(w / 1.5); top = (h - nh) // 2
    im = im.crop((0, top, w, top + nh))
lato = 1400 if im.width >= im.height else 1000
if im.width > lato:
    im = im.resize((lato, round(im.height * lato / im.width)), Image.LANCZOS)
im.save(RADICE / "docs/img/foto" / f"{nome}.jpg", "JPEG", quality=70, optimize=True, progressive=True)  # senza EXIF
titolo = x["title"].removeprefix("File:")
if titolo.lower().endswith((".jpg", ".jpeg", ".png")):
    titolo = titolo.rsplit(".", 1)[0]
lic = "CC0 1.0" if x["license"] == "cc0" else f'CC {x["license"].upper()} {x["license_version"]}'
D = json.load(open(RADICE / "strumenti/foto.json", encoding="utf-8"))
D["foto"][nome] = dict(file=f"{nome}.jpg", w=im.width, h=im.height, ritaglio=ritaglio, titolo=titolo,
                       autore=x.get("creator") or "Wikimedia Commons", licenza=lic,
                       url_licenza=x["license_url"], pagina=x["foreign_landing_url"], usata=True, lingua_titolo=lingua)
json.dump(D, open(RADICE / "strumenti/foto.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(nome, im.size, lic, D["foto"][nome]["autore"], "|", titolo)
