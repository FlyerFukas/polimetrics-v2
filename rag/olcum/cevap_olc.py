"""Uçtan uca ölçüm: her soruyu gerçekten sorar, sonucu diske yazar, yarıda kalırsa kaldığı yerden sürer.

Çalıştırma: python -m rag.olcum.cevap_olc [--mod yerel|claude|kaynak] [--bolum sinama|ayar]
"""

from __future__ import annotations

import argparse
import json
import pathlib
import statistics
import sys

from ..cevap import CLAUDE_MODEL, YEREL_MODEL, sor
from .arama_olc import SORULAR

KLASOR = pathlib.Path(__file__).parent


def ozet(satirlar: list[dict]) -> dict:
    var = [s for s in satirlar if s["beklenen"]]
    yok = [s for s in satirlar if not s["beklenen"]]
    cevapli = [s for s in satirlar if s["durum"] == "cevap"]
    atif = [k for s in cevapli for k in s["kodlar"]]
    sure = [s["sure_sn"] for s in satirlar]
    dogru = sum(s["durum"] == "cevap" and bool(set(s["kodlar"]) & set(s["beklenen"])) for s in var)
    return {
        "soru": len(satirlar), "cevabi_olan": len(var), "cevabi_olmayan": len(yok),
        "dogru_kurala_dayanan_cevap": f"{dogru}/{len(var)}",
        "cevabi_varken_yok_dedi": f"{sum(s['durum'] == 'yok' for s in var)}/{len(var)}",
        "dogru_reddetme": f"{sum(s['durum'] != 'cevap' for s in yok)}/{len(yok)}",
        "gosterilen_atif": len(atif),
        "gosterilen_uydurma_atif": sum(k not in s["getirilen"] for s in cevapli for k in s["kodlar"]),
        "denetimin_ilk_denemede_yakaladigi": sum(s["deneme"] > 1 for s in satirlar),
        "denetimden_gecemeyen": sum(s["durum"] == "dogrulanamadi" for s in satirlar),
        "medyan_sn": round(statistics.median(sure), 1), "en_uzun_sn": max(sure),
        "soru_basina_usd": round(sum(s["usd"] for s in satirlar) / len(satirlar), 6),
    }


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--mod", default="yerel", choices=["yerel", "claude", "kaynak"])
    p.add_argument("--bolum", default="sinama", choices=["ayar", "sinama", "kapsam"])
    a = p.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    yol = KLASOR / f"sonuc-{a.mod}-{a.bolum}.json"
    kayit = json.loads(yol.read_text(encoding="utf-8"))["satirlar"] if yol.exists() else []
    biten = {s["no"] for s in kayit}
    for x in SORULAR:
        if x["bolum"] != a.bolum or x["no"] in biten:
            continue
        s = sor(x["soru"], a.mod)
        if s["mod"] != a.mod:
            sys.exit(f"{a.mod} çalışmadı: {s.get('not')}")
        kayit.append({**x, "durum": s["durum"], "cevap": [c["metin"] for c in s["cevap"]],
                      "kodlar": list(dict.fromkeys(k for c in s["cevap"] for k in c["kodlar"])),
                      "getirilen": [g["kod"] for g in s["olcum"]["getirilen"]],
                      **{k: s["olcum"][k] for k in ("deneme", "sure_sn", "usd", "denetim_sorunlari")}})
        model = {"yerel": YEREL_MODEL, "claude": CLAUDE_MODEL, "kaynak": None}[a.mod]
        yol.write_text(json.dumps({"model": model, "ozet": ozet(kayit), "satirlar": kayit}, ensure_ascii=False, indent=1) + "\n",
                       encoding="utf-8", newline="\n")
        print(x["no"], s["durum"], s["olcum"]["sure_sn"], flush=True)
    print(json.dumps(ozet(kayit), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
