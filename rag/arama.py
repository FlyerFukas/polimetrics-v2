"""Anlamsal arama (bge-m3 + Chroma) ile kelime aramasını (BM25) birleştirir."""

from __future__ import annotations

import functools
import os
import pathlib
import re
import threading
import unicodedata
from dataclasses import dataclass

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

from .katalog import belgeler, katalog_ozeti, ornek_sorular

EMBEDDING_MODELI = os.environ.get("RAG_EMBEDDING", "BAAI/bge-m3")
INDEKS_YOLU = pathlib.Path(__file__).resolve().parent / ".indeks"
SUZGEC_ALANLARI = ("kurum", "alan", "oncelik")
ADAY = 20       # her aramadan alınan aday sayısı
RRF_SABITI = 60  # sıra birleştirmede yaygın kullanılan sabit
BM25_AGIRLIK = float(os.environ.get("RAG_BM25_AGIRLIK", "0.1"))  # vektör aramasına göre; 16 'ayar' sorusuyla seçildi, küçük bir örnek

_kilit = threading.RLock()

_ASCII = str.maketrans("çğıöşüâîû", "cgiosuaiu")
_DURAK = set(
    "ve veya ya da de mi mu bir bu su o ile icin ama ben biz benim bizim bana bize var yok ne nasil "
    "hangi kadar gibi daha cok en her sey mu miyim miyiz midir olur olarak gerekir gerekiyor lazim "
    "zorunda zorunlu musun misiniz ki ise diye".split()
)


def kelimeler(metin: str) -> list[str]:
    """Türkçe küçük harf, aksansız yazım ve ilk 5 harf (F5) ile kaba kök bulma."""
    m = unicodedata.normalize("NFC", metin).replace("İ", "i").replace("I", "ı").lower()
    m = re.sub(r"['’]\w+", "", m).translate(_ASCII)
    return [k[:5] for k in re.findall(r"\w+", m) if k not in _DURAK]


class YerelEmbedding(Embeddings):
    """sentence-transformers modeli; metin bilgisayardan çıkmaz."""

    def __init__(self, ad: str = EMBEDDING_MODELI):
        from sentence_transformers import SentenceTransformer

        self.model = SentenceTransformer(ad, device="cpu")
        e5 = "e5" in ad
        self.soru_on, self.belge_on = ("query: ", "passage: ") if e5 else ("", "")

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self.model.encode([self.belge_on + t for t in texts], normalize_embeddings=True, batch_size=16).tolist()

    def embed_query(self, text: str) -> list[float]:
        return self.model.encode(self.soru_on + text, normalize_embeddings=True).tolist()


@dataclass(frozen=True)
class Bulgu:
    belge: Document
    puan: float
    benzerlik: float | None  # kosinüs benzerliği; yalnız BM25 bulduysa None


def _birlestir(siralar: list[tuple[list[str], float]]) -> dict[str, float]:
    """Ağırlıklı karşılıklı sıra birleştirme (RRF): puanlar değil sıralar toplanır."""
    puan: dict[str, float] = {}
    for sira, agirlik in siralar:
        for i, kod in enumerate(sira, 1):
            puan[kod] = puan.get(kod, 0.0) + agirlik / (RRF_SABITI + i)
    return puan


class Arayici:
    def __init__(self, model_adi: str = EMBEDDING_MODELI, yol: pathlib.Path = INDEKS_YOLU):
        from langchain_chroma import Chroma
        from rank_bm25 import BM25Okapi

        self.belgeler = belgeler()
        self.kodla = {b.id: b for b in self.belgeler}
        ornek = ornek_sorular()
        self.bm25 = BM25Okapi([kelimeler(" ".join([b.page_content, *ornek.get(b.id, [])])) for b in self.belgeler])
        self.embedding = YerelEmbedding(model_adi)
        # Koleksiyon adı katalog özetini taşır: katalog değişirse indeks kendiliğinden yeniden kurulur.
        ad = "kurallar-" + re.sub(r"[^a-z0-9]+", "-", model_adi.lower())[-30:].strip("-") + "-" + katalog_ozeti()
        self.depo = Chroma(
            collection_name=ad,
            embedding_function=self.embedding,
            persist_directory=str(yol),
            collection_configuration={"hnsw": {"space": "cosine"}},
        )
        # Kural başına bir ana kayıt, bir de örnek soru kayıtları; hepsi aynı kural koduna bağlı.
        kayitlar = {b.id: b for b in self.belgeler}
        for b in self.belgeler:
            for i, soru in enumerate(ornek.get(b.id, []), 1):
                kayitlar[f"{b.id}#{i}"] = Document(page_content=soru, metadata=b.metadata)
        self.kayit_orani = -(-len(kayitlar) // len(self.belgeler))
        if len(self.depo.get(include=[])["ids"]) != len(kayitlar):
            self.depo.add_documents(list(kayitlar.values()), ids=list(kayitlar))

    def _vektor(self, soru: str, suzgec: dict[str, str]) -> list[tuple[str, float]]:
        kosul = [{a: d} for a, d in suzgec.items()]
        where = None if not kosul else kosul[0] if len(kosul) == 1 else {"$and": kosul}
        bulunan = self.depo.similarity_search_with_score(soru, k=ADAY * self.kayit_orani, filter=where)
        en_iyi: dict[str, float] = {}
        for b, uzaklik in bulunan:  # yakından uzağa sıralı: kuralın ilk görünen kaydı en yakın olanıdır
            en_iyi.setdefault(b.metadata["kod"], 1 - uzaklik)
        return list(en_iyi.items())[:ADAY]

    def _bm25(self, soru: str, suzgec: dict[str, str]) -> list[str]:
        puanlar = self.bm25.get_scores(kelimeler(soru))
        uygun = [
            (p, b.id) for p, b in zip(puanlar, self.belgeler)
            if p > 0 and all(b.metadata[a] == d for a, d in suzgec.items())
        ]
        return [kod for _, kod in sorted(uygun, key=lambda x: -x[0])[:ADAY]]

    def ara(self, soru: str, k: int = 5, yontem: str = "birlesik", **suzgec: str | None) -> list[Bulgu]:
        """yontem: birlesik, vektor ya da bm25. suzgec: kurum, alan, oncelik."""
        s = {a: d for a, d in suzgec.items() if d}
        if bilinmeyen := set(s) - set(SUZGEC_ALANLARI):
            raise ValueError(f"Bilinmeyen süzgeç: {sorted(bilinmeyen)}")
        vektor = self._vektor(soru, s) if yontem != "bm25" else []
        kelime = self._bm25(soru, s) if yontem != "vektor" else []
        puan = _birlestir([([kod for kod, _ in vektor], 1.0), (kelime, BM25_AGIRLIK)])
        benzerlik = dict(vektor)
        sirali = sorted(puan, key=lambda kod: -puan[kod])[:k]
        return [Bulgu(self.kodla[kod], puan[kod], benzerlik.get(kod)) for kod in sirali]


@functools.lru_cache(maxsize=1)
def _arayici() -> Arayici:
    return Arayici()


def arayici() -> Arayici:
    """Tek örnek; model bir kez yüklenir."""
    with _kilit:
        return _arayici()
