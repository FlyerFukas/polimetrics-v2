"""FastAPI yolları: GET /sor (deneme ekranı), GET /sor/durum, POST /sor. Yalnız yerelde çalışır."""

from __future__ import annotations

import pathlib
import threading
from typing import Literal

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from . import cevap
from .arama import arayici
from .katalog import ALAN_ADI, katalog

yol = APIRouter()
EKRAN = pathlib.Path(__file__).resolve().parent / "ekran.html"


class Istek(BaseModel):
    soru: str = Field(min_length=1, max_length=cevap.SORU_SINIRI)
    mod: Literal["otomatik", "yerel", "claude", "kaynak"] = "otomatik"
    kurum: str | None = None
    alan: str | None = None
    oncelik: Literal["kritik", "yuksek", "orta", "izleme"] | None = None


@yol.get("/sor", include_in_schema=False)
def ekran() -> FileResponse:
    threading.Thread(target=arayici, daemon=True).start()  # model ilk soruyu bekletmesin
    return FileResponse(EKRAN, media_type="text/html; charset=utf-8")


@yol.get("/sor/durum")
def durum() -> dict:
    s = katalog()["sablonlar"]
    alanlar = {k["alan"] for k in s}
    return {
        "yerel": cevap.yerel_hazir(), "claude": cevap.claude_hazir(),
        "yerel_model": cevap.YEREL_MODEL, "claude_model": cevap.CLAUDE_MODEL,
        "kurallar": len(s),
        "kurumlar": sorted({k["kurum"] for k in s}),
        "alanlar": {a: ad for a, ad in ALAN_ADI.items() if a in alanlar},
    }


@yol.post("/sor")
def sor(istek: Istek) -> dict:
    try:
        return cevap.sor(istek.soru, istek.mod, kurum=istek.kurum, alan=istek.alan, oncelik=istek.oncelik)
    except ValueError as hata:
        raise HTTPException(422, str(hata)) from hata
