"""Claude çağrılarının maliyetini kaydeder ve toplam bütçeyi kodla sınırlar. Soru metni kaydedilmez."""

from __future__ import annotations

import datetime as dt
import json
import os
import pathlib
import threading

KAYIT = pathlib.Path(__file__).resolve().parent / ".kayit" / "maliyet.jsonl"
# Milyon token başına ABD doları (girdi, çıktı), Aralık 2026.
FIYAT = {"claude-opus-5-6": (4.0, 20.0), "claude-sonnet-5-6": (2.0, 10.0), "claude-haiku-5-5": (0.10, 0.50)}
_kilit = threading.Lock()


class ButceAsildi(RuntimeError):
    pass


def tutar(model: str, girdi: int, cikti: int) -> float:
    if model not in FIYAT:
        raise ButceAsildi(f"{model} için fiyat tanımlı değil; bütçe korunamayacağı için çağrı yapılmadı.")
    g, c = FIYAT[model]
    return (girdi * g + cikti * c) / 1_000_000


def toplam(yol: pathlib.Path | None = None) -> float:
    yol = yol or KAYIT
    if not yol.exists():
        return 0.0
    return sum(json.loads(s)["usd"] for s in yol.read_text(encoding="utf-8").splitlines() if s.strip())


def izin_iste(model: str, girdi_karakter: int, en_cok_cikti: int) -> None:
    """Çağrıdan önce en kötü durumu hesaplar; bütçeyi aşacaksa çağrıyı engeller."""
    sinir = float(os.environ.get("RAG_BUTCE_USD", "2.0"))
    en_kotu = tutar(model, girdi_karakter, en_cok_cikti)  # 1 karakter = 1 token: bilerek yüksek tahmin
    if toplam() + en_kotu > sinir:
        raise ButceAsildi(f"Bütçe sınırı ({sinir:.2f} USD) aşılabilir; çağrı yapılmadı.")


def kaydet(model: str, girdi: int, cikti: int, sure_sn: float) -> float:
    usd = tutar(model, girdi, cikti)
    satir = {"zaman": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "model": model,
             "girdi_token": girdi, "cikti_token": cikti, "sure_sn": round(sure_sn, 2), "usd": round(usd, 6)}
    with _kilit:
        KAYIT.parent.mkdir(exist_ok=True)
        with KAYIT.open("a", encoding="utf-8") as f:
            f.write(json.dumps(satir) + "\n")
    return usd
