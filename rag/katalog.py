"""Kataloğu okur ve her kuralı tek bir LangChain belgesine çevirir."""

from __future__ import annotations

import functools
import hashlib
import json
import pathlib
from typing import Any

from langchain_core.documents import Document

KOK = pathlib.Path(__file__).resolve().parent.parent
KATALOG_YOLU = KOK / "veri" / "profil.json"
ORNEK_YOLU = pathlib.Path(__file__).resolve().parent / "ornek_sorular.json"

ALAN_ADI = {
    "lisans": "Lisans ve izin", "dijital": "Dijital hizmetler ve e-ticaret", "isg": "İş sağlığı ve güvenliği",
    "cevre": "Çevre", "sirket": "Şirketler hukuku", "is": "İş hukuku ve istihdam", "vergi": "Vergi",
    "telekom": "Elektronik haberleşme", "tuketici": "Tüketici ve ürün", "kvkk": "Kişisel verilerin korunması",
    "mali_suc": "Mali suçlar", "rekabet": "Rekabet", "siber_guvenlik": "Siber güvenlik",
    "sermaye": "Sermaye piyasası", "tutun": "Tütün",
}


@functools.lru_cache(maxsize=1)
def katalog() -> dict[str, Any]:
    return json.loads(KATALOG_YOLU.read_text(encoding="utf-8"))


def kosul_metni(kosullar: dict[str, Any], sozluk: dict[str, Any]) -> str:
    """Eşleştirme koşullarını okunur cümleye çevirir. Koşulların hepsi birlikte aranır."""
    parcalar: list[str] = []
    for ad, deger in kosullar.items():
        if ad == "lisans_ic":
            parcalar.append("lisans: " + " veya ".join(sozluk["lisans"].get(d, d) for d in deger))
        elif ad == "faaliyet_ic":
            parcalar.append("faaliyet: " + " veya ".join(sozluk["faaliyet"].get(d, d) for d in deger))
        elif ad == "legal_form":
            parcalar.append("şirket türü: " + " veya ".join(sozluk["sirket_turu"].get(d, d) for d in deger))
        elif ad == "min_calisan":
            parcalar.append(f"en az {deger} çalışan")
        elif ad == "min_ciro":
            parcalar.append(f"en az {sozluk['ciro'].get(deger, deger).lower()}")
        elif ad == "uretim":
            parcalar.append("üretim yapan işletme")
        else:
            parcalar.append(sozluk["bool_gerekce"].get(ad, ad))
    return "; ".join(parcalar) if parcalar else "özel koşul yok, genel kural"


@functools.lru_cache(maxsize=1)
def belgeler() -> tuple[Document, ...]:
    veri = katalog()
    sonuc = []
    for k in veri["sablonlar"]:
        kosul = kosul_metni(k["kosullar"], veri["sozluk"])
        alan = ALAN_ADI.get(k["alan"], k["alan"])
        metin = (
            f"{k['baslik']}. {k['hukum']}\n"
            f"Alan: {alan}. Kurum: {k['kurum']} ({k['kurum_adi']}). Dayanak: {k['dayanak']}.\n"
            f"Kime uygulanır: {kosul}."
        )
        ust = {ad: k[ad] for ad in ("kod", "baslik", "hukum", "alan", "kurum", "kurum_adi", "dayanak", "oncelik", "teslim_turu")}
        sonuc.append(Document(id=k["kod"], page_content=metin, metadata={**ust, "alan_adi": alan, "kosul": kosul}))
    return tuple(sonuc)


@functools.lru_cache(maxsize=1)
def ornek_sorular() -> dict[str, list[str]]:
    """Yerel modelin ürettiği günlük dil soruları. Yalnız aramaya yardım eder, cevapta gösterilmez."""
    if not ORNEK_YOLU.exists():
        return {}
    return json.loads(ORNEK_YOLU.read_text(encoding="utf-8"))["sorular"]


def katalog_ozeti() -> str:
    """İndeks eskidi mi sorusunun cevabı: indekslenen metinlerin özeti."""
    h = hashlib.sha256()
    for b in belgeler():
        h.update((b.id + b.page_content + json.dumps(b.metadata, sort_keys=True)).encode())
    h.update(json.dumps(ornek_sorular(), sort_keys=True).encode())
    return h.hexdigest()[:16]
