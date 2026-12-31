"""Yeni BTK kararlarını veri/kararlar.json'a ekler. GitHub Actions haftada bir çalıştırır.

python -m rag.karar.yenile

Bütün arşivi yeniden indirmez: islenen.txt'te adı olmayan PDF'ler yeni sayılır. Konusu tanınmayan ihlal
tabloya yazılmaz, ekrana uyarı olarak basılır; rag/karar/demo.py içindeki KURALLAR'a elle eklenir.
"""

from __future__ import annotations

import json
import pathlib
import socket
import sys
import time

from . import topla
from .demo import CIKTI, karar_isle, veri_kur, yaz

ISLENEN = pathlib.Path(__file__).resolve().parent / "islenen.txt"
SAYFA = 5  # sayfada 10 karar var; haftada en çok birkaç karar yayımlanıyor


def pdf_adi(k: dict) -> str:
    return k["pdf"].rsplit("/", 1)[-1]


def yeniler(sayfalar: list[str], islenen: set[str]) -> list[dict]:
    bulunan: dict[str, dict] = {}
    for p, t in enumerate(sayfalar, 1):
        for k in topla.sayfa_oku(p, t):
            if k["pdf"] and pdf_adi(k) not in islenen:
                bulunan.setdefault(pdf_adi(k), k)
    return list(bulunan.values())


def metni_oku(icerik: bytes) -> tuple[list[str], str]:
    import pymupdf

    try:
        with pymupdf.open(stream=icerik, filetype="pdf") as b:
            return [s.get_text(sort=True) for s in b], ""
    except Exception as hata:
        return [], f"açılmadı: {type(hata).__name__}"


def main() -> None:
    islenen = set(ISLENEN.read_text(encoding="utf-8").split())
    sayfalar = []
    for p in range(1, SAYFA + 1):
        sayfalar.append(topla.getir(topla.ADRES.format(p)).decode("utf-8", "replace"))
        time.sleep(topla.ARALIK)
    if not topla.sayfa_oku(1, sayfalar[0]):
        sys.exit("BTK liste sayfası okunamadı: sayfa yapısı değişmiş olabilir.")
    yeni = yeniler(sayfalar, islenen)
    print("yeni karar:", len(yeni))
    if not yeni:
        return
    veri = json.loads(CIKTI.read_text(encoding="utf-8"))
    sonuc = {(x["no"], x["isletmeci"], x["yaptirim"]): x for x in veri["satirlar"]}
    onceki, eksik = len(sonuc), []
    sayac = {"okundu": veri["okunan"], "okunamadi": veri["okunamayan"], "kapsam_disi": 0}
    for k in yeni:
        metin, hata = metni_oku(topla.getir(k["pdf"]))
        sayac[karar_isle({**k, "sayfalar": metin, "hata": hata}, sonuc, eksik)] += 1
        islenen.add(pdf_adi(k))
        print(" ", k["no"], k["ad"][:90])
        time.sleep(topla.ARALIK)
    for e in eksik:
        print("::warning::" + e)
    yaz(veri_kur(sonuc, sayac["okundu"], sayac["okunamadi"]))
    ISLENEN.write_text("\n".join(sorted(islenen)) + "\n", encoding="utf-8", newline="\n")
    print("tabloya eklenen satır:", len(sonuc) - onceki)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    socket.getaddrinfo = topla._ipv4
    main()
