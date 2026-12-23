"""Arama ölçümü: isabet@5, MRR ve eşik. Çalıştırma: python -m rag.olcum.arama_olc [--sinama] [model...]

--agirlik: BM25 ağırlığını yalnız 'ayar' sorularında dener (sınama soruları ayar seçmekte kullanılmaz)."""

from __future__ import annotations

import json
import pathlib
import sys
import time

from .. import arama
from ..arama import EMBEDDING_MODELI, Arayici

SORULAR = json.loads((pathlib.Path(__file__).parent / "sorular.json").read_text(encoding="utf-8"))["sorular"]


def olc(a: Arayici, bolum: str, yontem: str) -> dict:
    isabet = ters = 0.0
    kacan = []
    s = [x for x in SORULAR if x["bolum"] == bolum and x["beklenen"]]
    bas = time.perf_counter()
    for x in s:
        kodlar = [b.belge.metadata["kod"] for b in a.ara(x["soru"], k=20, yontem=yontem)]
        sira = min((kodlar.index(k) + 1 for k in x["beklenen"] if k in kodlar), default=None)
        isabet += sira is not None and sira <= 5
        ters += 1 / sira if sira else 0
        if sira is None or sira > 5:
            kacan.append((x["no"], sira))
    n = len(s)
    return {"soru": n, "isabet@5": round(isabet / n, 3), "mrr": round(ters / n, 3),
            "ms": round((time.perf_counter() - bas) / n * 1000), "kacan": kacan}


def benzerlikler(a: Arayici, bolum: str) -> tuple[list[float], list[float]]:
    var, yok = [], []
    for x in SORULAR:
        if x["bolum"] == bolum:
            en = max(b.benzerlik or 0 for b in a.ara(x["soru"], k=8))
            (var if x["beklenen"] else yok).append(round(en, 3))
    return sorted(var), sorted(yok)


if __name__ == "__main__":
    if "--agirlik" in sys.argv:
        a = Arayici()
        for w in (0.1, 0.2, 0.3, 0.5, 0.7, 1.0):
            arama.BM25_AGIRLIK = w
            print("agirlik", w, olc(a, "ayar", "birlesik"), flush=True)
    bolum = "sinama" if "--sinama" in sys.argv else "ayar"
    for m in [x for x in sys.argv[1:] if not x.startswith("--")] or [EMBEDDING_MODELI]:
        a = Arayici(m)
        for y in ("vektor", "bm25", "birlesik"):
            print(m, bolum, y, olc(a, bolum, y))
        v, yk = benzerlikler(a, bolum)
        print(" cevabi olan:", v, "\n cevabi olmayan:", yk)
