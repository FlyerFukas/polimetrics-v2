"""BTK kurul kararlarını toplar: liste, PDF, metin. Kesilirse aynı komut kaldığı yerden sürer.

python -m rag.karar.topla            eksik liste sayfaları + eksik PDF'ler + metin
Site yavaş olduğu için istekler tek tek ve aralıklı gider.
"""

from __future__ import annotations

import html
import json
import pathlib
import re
import socket
import sys
import time
import urllib.request

KLASOR = pathlib.Path(__file__).resolve().parent.parent / ".karar"
HAM = KLASOR / "ham_liste.jsonl"
PDF = KLASOR / "pdf"
METIN = KLASOR / "metin.jsonl"
ADRES = "https://www.btk.gov.tr/kurul-kararlari?page={}"
SON_SAYFA = 102      # 102. sayfa 2015'e iner
ILK_YIL = 2016
ARALIK = 1.0         # iki istek arası bekleme (sn)


_adres_coz = socket.getaddrinfo


def _ipv4(host, port, family=0, *a, **k):
    """btk.gov.tr'nin IPv6 adresi yanıt vermiyor; Python her istekte onu bekleyip 20 saniye yitiriyordu."""
    return _adres_coz(host, port, socket.AF_INET, *a, **k)


def getir(adres: str, deneme: int = 4) -> bytes:
    for i in range(deneme):
        try:
            r = urllib.request.Request(adres, headers={"User-Agent": "Mozilla/5.0 (compatible; karar-arsivi/1.0)"})
            with urllib.request.urlopen(r, timeout=90) as y:
                return y.read()
        except Exception as hata:
            if i == deneme - 1:
                raise
            print("  tekrar:", type(hata).__name__, flush=True)
            time.sleep(5 * (i + 1))
    raise AssertionError


def sayfa_oku(p: int, t: str) -> list[dict]:
    kayitlar = []
    for g in t.split("<h3")[1:]:
        m = re.search(r"Karar tarihi ve no</span><span[^>]*>\s*([\d.]+)\s*-\s*([^<]*)<", g)
        if not m:
            continue
        ad = html.unescape(re.sub(r"<[^>]+>", " ", g[g.index(">") + 1:g.index("</h3>")])).strip()
        pdf = re.search(r'href="(https://www\.btk\.gov\.tr/s3/[^"]+)"', g)
        d = re.search(r"İlgili Daire</span><span[^>]*>([^<]*)", g)
        kayitlar.append(dict(sayfa=p, ad=ad, tarih=m[1], no=html.unescape(m[2]).strip(),
                             daire=html.unescape(d[1]).strip() if d else "", pdf=html.unescape(pdf[1]) if pdf else ""))
    return kayitlar


def liste() -> list[dict]:
    """Ham listeden 2016 ve sonrası; aynı PDF bir kez."""
    gorulen: dict[str, dict] = {}
    for s in HAM.read_text(encoding="utf-8").splitlines():
        k = json.loads(s)
        yil = re.search(r"(20\d\d)/", k["no"])  # sitede bazı tarihler yanlış yıl taşıyor, karar no esas
        if int(yil[1] if yil else k["tarih"][-4:]) >= ILK_YIL:
            gorulen.setdefault(k["pdf"] or k["no"], k)
    return list(gorulen.values())


def pdf_yolu(k: dict) -> pathlib.Path:
    return PDF / k["pdf"].rsplit("/", 1)[-1]


def liste_tamamla() -> None:
    HAM.touch()
    sayi: dict[int, int] = {}
    for s in HAM.read_text(encoding="utf-8").splitlines():
        p = json.loads(s)["sayfa"]
        sayi[p] = sayi.get(p, 0) + 1
    for p in range(1, SON_SAYFA + 1):
        if sayi.get(p):
            continue
        yeni = sayfa_oku(p, getir(ADRES.format(p)).decode("utf-8", "replace"))
        with HAM.open("a", encoding="utf-8") as f:
            f.writelines(json.dumps(k, ensure_ascii=False) + "\n" for k in yeni)
        print("sayfa", p, len(yeni), flush=True)
        time.sleep(ARALIK)


def pdf_indir() -> None:
    PDF.mkdir(parents=True, exist_ok=True)
    eksik = [k for k in liste() if k["pdf"] and not pdf_yolu(k).exists()]
    print("inecek PDF:", len(eksik), flush=True)
    bas = time.time()
    for i, k in enumerate(eksik, 1):
        try:
            v = getir(k["pdf"])
            if v[:1024].find(b"%PDF") < 0:
                raise ValueError("PDF değil")
            gecici = pdf_yolu(k).with_suffix(".yarim")
            gecici.write_bytes(v)
            gecici.replace(pdf_yolu(k))
        except Exception as hata:
            print("  inmedi:", k["no"], type(hata).__name__, hata, flush=True)
        if i % 50 == 0:
            print(i, "/", len(eksik), round(time.time() - bas), "sn", flush=True)
        time.sleep(ARALIK)


def metin_cikar() -> None:
    import pymupdf

    with METIN.open("w", encoding="utf-8") as f:
        for k in liste():
            y, sayfalar, hata = pdf_yolu(k), [], ""
            if not k["pdf"] or not y.exists():
                hata = "PDF yok"
            else:
                try:
                    with pymupdf.open(y) as b:
                        sayfalar = [s.get_text(sort=True) for s in b]
                except Exception as h:
                    hata = f"açılmadı: {type(h).__name__}"
            f.write(json.dumps({**k, "sayfalar": sayfalar, "hata": hata}, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    socket.getaddrinfo = _ipv4
    sys.stdout.reconfigure(encoding="utf-8")
    liste_tamamla()
    pdf_indir()
    metin_cikar()
    print("bitti", flush=True)
