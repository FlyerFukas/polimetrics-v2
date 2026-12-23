"""Model cevabını kodla denetler. Bir sorun varsa cevap kullanıcıya gösterilmez."""

from __future__ import annotations

import re
import unicodedata

from langchain_core.documents import Document
from pydantic import BaseModel, Field


METINDE_KOD = re.compile(r"\[([^\[\]\s]+)\]")


class Iddia(BaseModel):
    metin: str = Field(description="Tek bir kurala dayanan kısa, sade Türkçe cümle.")
    kodlar: list[str] = Field(description="Bu cümlenin dayandığı kuralların kodları, verilen listeden aynen.")


class ModelCevabi(BaseModel):
    yeterli: bool = Field(description="Verilen kurallar sorulan konuyu gerçekten düzenliyorsa true, yoksa false.")
    iddialar: list[Iddia] = Field(description="yeterli false ise boş liste, değilse 1 ile 4 arası cümle.")


_BIRLER = {"bir": 1, "iki": 2, "üç": 3, "dört": 4, "beş": 5, "altı": 6, "yedi": 7, "sekiz": 8, "dokuz": 9}
_ONLAR = {"on": 10, "yirmi": 20, "otuz": 30, "kırk": 40, "elli": 50, "altmış": 60, "yetmiş": 70, "seksen": 80, "doksan": 90}


def sayilar(metin: str) -> set[str]:
    """Metindeki sayılar; yazıyla yazılanlar da rakama çevrilir (on sekiz -> 18)."""
    m = unicodedata.normalize("NFC", metin).replace("İ", "i").replace("I", "ı").lower()
    m = re.sub(r"(?<=\d)\.(?=\d{3}\b)", "", m)
    bulunan = {s.lstrip("0") or "0" for s in re.findall(r"\d+", m)}
    toplam = 0
    son = ""
    for k in re.findall(r"[a-zçğıöşü]+", m) + [""]:
        if k in _ONLAR and not toplam:
            toplam, son = _ONLAR[k], "on"
        elif k in _BIRLER and (not toplam or son == "on"):
            toplam, son = toplam + _BIRLER[k], "bir"
        else:
            if toplam:
                bulunan.add(str(toplam))
            toplam, son = _ONLAR.get(k, 0) or _BIRLER.get(k, 0), "on" if k in _ONLAR else "bir"
    return bulunan


def denetle(cevap: ModelCevabi, getirilen: dict[str, Document], soru: str = "") -> list[str]:
    """Sorun listesi döndürür; boş liste cevabın gösterilebileceği anlamına gelir."""
    if not cevap.yeterli:
        return []
    if not cevap.iddialar:
        return ["Cevap yeterli denmiş ama hiç iddia yok."]
    sorunlar: list[str] = []
    for i, iddia in enumerate(cevap.iddialar, 1):
        kodlar = set(iddia.kodlar) | set(METINDE_KOD.findall(iddia.metin))
        if not iddia.metin.strip():
            sorunlar.append(f"{i}. cümle boş.")
        if not iddia.kodlar:
            sorunlar.append(f"{i}. cümlenin kaynağı yok.")
        if yabanci := sorted(kodlar - set(getirilen)):
            sorunlar.append(f"{i}. cümlede getirilmeyen kod var: {', '.join(yabanci)}")
            continue
        kaynak = " ".join(getirilen[k].page_content for k in kodlar)
        # "bir" Türkçede belirsizlik sözcüğüdür, sayı iddiası sayılmaz.
        if fazla := sorted(sayilar(iddia.metin) - sayilar(kaynak) - sayilar(soru) - {"1"}):
            sorunlar.append(f"{i}. cümlede kaynakta olmayan sayı var: {', '.join(fazla)}")
    return sorunlar
