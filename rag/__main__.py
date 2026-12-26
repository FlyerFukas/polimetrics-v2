"""Komut satırı: python -m rag "sorun" [--mod yerel|claude|kaynak] [--kurum KVKK] [--alan kvkk] [--oncelik kritik]"""

from __future__ import annotations

import argparse
import json
import sys

from .cevap import sor


def main() -> int:
    for akis in (sys.stdout, sys.stderr):
        akis.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(prog="rag", description="143 kural içinde arar, kaynağını göstererek cevaplar.")
    p.add_argument("soru")
    p.add_argument("--mod", default="otomatik", choices=["otomatik", "yerel", "claude", "kaynak"])
    p.add_argument("--kurum")
    p.add_argument("--alan")
    p.add_argument("--oncelik", choices=["kritik", "yuksek", "orta", "izleme"])
    p.add_argument("--json", action="store_true", help="ham sonucu yaz")
    a = p.parse_args()
    try:
        s = sor(a.soru, a.mod, kurum=a.kurum, alan=a.alan, oncelik=a.oncelik)
    except ValueError as hata:
        p.error(str(hata))
    if a.json:
        print(json.dumps(s, ensure_ascii=False, indent=2))
        return 0
    if "not" in s:
        print(f"Not: {s['not']}")
    if "mesaj" in s:
        print(s["mesaj"])
    for c in s["cevap"]:
        print(f"- {c['metin']} [{', '.join(c['kodlar'])}]")
    kaynaklar = s["kaynaklar"] or s["yakin_kurallar"]
    if kaynaklar:
        print("\nKaynaklar:" if s["durum"] == "cevap" else "\nEn yakın kurallar:")
        for k in kaynaklar:
            print(f"  [{k['kod']}] {k['baslik']} | {k['kurum']} | {k['dayanak']}\n      {k['hukum']}\n      Haritada eşleşme şartı: {k['kosul']}")
    print(f"\n{s['uyari']}")
    print(f"({s['mod']}, {s['olcum']['sure_sn']} sn, {s['olcum']['usd']:.4f} USD)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
