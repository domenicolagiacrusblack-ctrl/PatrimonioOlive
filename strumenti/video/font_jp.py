"""Riduce Noto Sans JP e Noto Serif JP ai soli caratteri usati nelle pagine giapponesi.

python strumenti/video/font_jp.py   (dopo genera.py; da rilanciare se cambiano i testi giapponesi)
Richiede fonttools e brotli. I file originali (OFL) stanno in strumenti/video/font-jp/.
"""
import html
import re
from pathlib import Path

from fontTools import subset

QUI = Path(__file__).parent
RADICE = QUI.parent.parent
FONTS = RADICE / "docs" / "fonts"


def caratteri():
    testo = ""
    for f in (RADICE / "docs" / "ja").glob("*.html"):
        t = f.read_text(encoding="utf-8")
        t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)
        testo += html.unescape(re.sub(r"<[^>]+>", " ", t))
        testo += " ".join(re.findall(r'(?:alt|aria-label|title|content|data-[a-z-]+)="([^"]*)"', t))
    testo += "".join(chr(c) for c in range(0x20, 0x7F))  # ASCII completo
    testo += "「」『』（）、。・ー…！？：；〜％"
    return "".join(sorted(set(testo)))


def riduci(sorgente, destinazione, testo):
    opz = subset.Options()
    opz.flavor = "woff2"
    opz.layout_features = ["*"]
    opz.name_IDs = ["*"]
    opz.notdef_outline = True
    f = subset.load_font(str(sorgente), opz)
    s = subset.Subsetter(opz)
    s.populate(text=testo)
    s.subset(f)
    subset.save_font(f, str(destinazione), opz)
    print(destinazione.name, destinazione.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    testo = caratteri()
    print(len(testo), "caratteri")
    riduci(QUI / "font-jp" / "NotoSansJP-Regular.otf", FONTS / "noto-sans-jp-400.woff2", testo)
    riduci(QUI / "font-jp" / "NotoSansJP-Bold.otf", FONTS / "noto-sans-jp-700.woff2", testo)
    riduci(QUI / "font-jp" / "NotoSerifJP-Bold.otf", FONTS / "noto-serif-jp-700.woff2", testo)
    (FONTS / "OFL-noto-jp.txt").write_text((QUI / "font-jp" / "OFL.txt").read_text(encoding="utf-8"), encoding="utf-8")
