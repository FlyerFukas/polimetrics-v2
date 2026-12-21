"""Polimetrics v2 — %100 Ücretsiz RSS/Resmî Kaynak Tarayıcı, LLM Etiketleyici ve Statik Yayın Botu.

Kullanım modları:
1. Mevcut haftalık JSON verisini TR/EN HTML sayfalarına gömmek:
   `python scripts/crawler_bot.py --sync-html`
2. Açık RSS ve resmî kaynakları ücretsiz tarayıp yerel Ollama (Qwen) / ücretsiz Gemini API / kural tabanlı
   yedek ile sınıflandırmak ve haftalık JSON + HTML'i güncellemek:
   `python scripts/crawler_bot.py --collect --provider ollama --model qwen2.5:14b`
   veya GitHub Actions üzerinde ücretsiz Gemini Flash ile:
   `GEMINI_API_KEY=... python scripts/crawler_bot.py --collect --provider gemini`
"""

from __future__ import annotations

import argparse
from datetime import datetime
from email.utils import parsedate_to_datetime
import hashlib
import json
import os
import pathlib
import re
from typing import Any
import xml.etree.ElementTree as ET

import httpx

PROJECT_ROOT = pathlib.Path(__file__).resolve().parent.parent
VERI_DIR = PROJECT_ROOT / "veri"

FREE_SOURCES: list[dict[str, str]] = [
    {"ad": "KVKK", "bolge": "TR", "kaynak_turu": "resmi", "url": "https://www.kvkk.gov.tr/rss"},
    {"ad": "Rekabet Kurumu", "bolge": "TR", "kaynak_turu": "resmi", "url": "https://www.rekabet.gov.tr/tr/Rss"},
    {"ad": "European Commission (Digital Strategy)", "bolge": "AB", "kaynak_turu": "resmi", "url": "https://digital-strategy.ec.europa.eu/en/rss.xml"},
    {"ad": "EDPB", "bolge": "AB", "kaynak_turu": "resmi", "url": "https://www.edpb.europa.eu/feed/news_en"},
    {"ad": "Council of the EU", "bolge": "AB", "kaynak_turu": "resmi", "url": "https://www.consilium.europa.eu/en/press/press-releases/rss/"},
    {"ad": "Anadolu Ajansı", "bolge": "TR", "kaynak_turu": "basin", "url": "https://www.aa.com.tr/tr/rss/default?cat=ekonomi"},
    {"ad": "Euractiv", "bolge": "AB", "kaynak_turu": "basin", "url": "https://www.rapporteur.com/feed/"},
]


def make_signal_id(url: str) -> str:
    clean = url.strip()
    if clean.endswith("/") and clean.count("/") > 2:
        clean = clean.rstrip("/")
    return hashlib.sha256(clean.encode("utf-8")).hexdigest()[:16]


def sync_html_from_weekly_json(hafta: str | None = None) -> int:
    """`veri/hafta/{hafta}.json` kayıtlarını `index.html` ve `en/index.html` içine gömer."""
    idx = json.loads((VERI_DIR / "index.json").read_text(encoding="utf-8"))
    active_week = hafta or next(
        (d["son_hafta"] for d in idx.get("veri_setleri", []) if "son_hafta" in d),
        "2026-W51",
    )
    weekly = json.loads((VERI_DIR / "hafta" / f"{active_week}.json").read_text(encoding="utf-8"))
    embed_records: list[dict[str, Any]] = []
    for rec in weekly.get("kayitlar", []):
        item = dict(rec)
        if item.get("asama") == "uclu_muzakere":
            item["asama"] = "trilog"
        embed_records.append(item)

    json_blob = json.dumps(embed_records, ensure_ascii=False)
    script_pattern = re.compile(
        r'(<script id="data" type="application/json">)(.*?)(</script>)',
        re.S,
    )

    for rel in ("index.html", "en/index.html"):
        html_file = PROJECT_ROOT / rel
        content = html_file.read_text(encoding="utf-8")
        if "__EMBEDDED_RADAR_DATA__" in content:
            updated = content.replace("__EMBEDDED_RADAR_DATA__", json_blob, 1)
        else:
            updated = script_pattern.sub(lambda m: f"{m.group(1)}{json_blob}{m.group(3)}", content, count=1)
        html_file.write_text(updated, encoding="utf-8")

    return len(embed_records)


def _parse_date(raw: str | None) -> str:
    if not raw:
        return datetime.now().strftime("%Y-%m-%d")
    if re.match(r"^\d{4}-\d{2}-\d{2}", raw.strip()):
        return raw.strip()[:10]
    try:
        return parsedate_to_datetime(raw.strip()).strftime("%Y-%m-%d")
    except Exception:
        return datetime.now().strftime("%Y-%m-%d")


def _heuristic_classify(item: dict[str, str]) -> dict[str, Any]:
    text = f"{item['baslik']} {item.get('ham_metin', '')}".lower()
    green = ("çevre", "ambalaj", "ecodesign", "circular", "eudr", "made in eu", "made in europe", "co2")
    dikey = "B" if any(g in text for g in green) else "A"
    belge_turu = "haber" if item["kaynak_turu"] == "basin" else "diger"
    ilgililik = 0.7 if item["kaynak_turu"] == "resmi" else 0.45
    tr_map = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")
    tokens = [t for t in re.findall(r"[a-z0-9]+", item["baslik"].translate(tr_map).lower()) if len(t) > 2][:4]
    cluster = "ab-iaa-made-in-eu" if "made in eu" in text else f"{item['bolge'].lower()}-{'-'.join(tokens or ['gundem'])}"
    return {
        "dikey": dikey,
        "asama": None,
        "belge_turu": belge_turu,
        "ilgililik": ilgililik,
        "olay_kumesi": cluster,
        "ozet": "[Editör onayı bekleniyor] " + (item.get("ham_metin") or item["baslik"])[:220],
    }


def collect_free_feeds(provider: str = "rule_fallback", model: str | None = None) -> tuple[int, list[dict[str, str]]]:
    """Açık RSS akışlarını tarar, mevcut hafta kayıtlarıyla birleştirir ve erişim hatalarını raporlar."""
    idx = json.loads((VERI_DIR / "index.json").read_text(encoding="utf-8"))
    active_week = next((d["son_hafta"] for d in idx.get("veri_setleri", []) if "son_hafta" in d), "2026-W51")
    week_path = VERI_DIR / "hafta" / f"{active_week}.json"
    weekly = json.loads(week_path.read_text(encoding="utf-8"))
    existing_ids = {r["id"] for r in weekly.get("kayitlar", [])}
    status_log: list[dict[str, str]] = []
    added = 0

    with httpx.Client(timeout=12.0, follow_redirects=True, headers={"User-Agent": "PolimetricsBot/2.0"}) as client:
        for src in FREE_SOURCES:
            stamp = datetime.now().strftime("%d %b %H.%M")
            try:
                resp = client.get(src["url"])
            except httpx.HTTPError:
                status_log.append({"zaman": stamp, "kaynak": src["ad"], "sorun": "HTTP zaman aşımı"})
                continue

            if resp.status_code >= 400 or "captcha" in resp.text[:1500].lower():
                issue = "CAPTCHA / 403" if resp.status_code == 403 else str(resp.status_code)
                status_log.append({"zaman": stamp, "kaynak": src["ad"], "sorun": issue})
                continue

            try:
                root = ET.fromstring(resp.text.strip())
            except ET.ParseError:
                status_log.append({"zaman": stamp, "kaynak": src["ad"], "sorun": "Geçersiz XML"})
                continue

            for item_el in root.findall(".//item")[:10]:
                title = (item_el.findtext("title") or "").strip()
                link = (item_el.findtext("link") or "").strip()
                if not title or not link:
                    continue
                sig_id = make_signal_id(link)
                if sig_id in existing_ids:
                    continue
                raw_item = {
                    "id": sig_id,
                    "yayin_tarihi": _parse_date(item_el.findtext("pubDate")),
                    "bolge": src["bolge"],
                    "kaynak_turu": src["kaynak_turu"],
                    "kaynak": src["ad"],
                    "baslik": title,
                    "url": link,
                    "ham_metin": re.sub(r"<[^>]+>", " ", item_el.findtext("description") or "").strip(),
                }
                labels = _classify_with_llm(client, provider, model, raw_item)
                weekly["kayitlar"].append(
                    {
                        "id": sig_id,
                        "yayin_tarihi": raw_item["yayin_tarihi"],
                        "bolge": raw_item["bolge"],
                        "kaynak_turu": raw_item["kaynak_turu"],
                        "kaynak": raw_item["kaynak"],
                        "baslik": raw_item["baslik"],
                        "url": raw_item["url"],
                        **labels,
                    }
                )
                existing_ids.add(sig_id)
                added += 1

    if added > 0:
        week_path.write_text(json.dumps(weekly, ensure_ascii=False, indent=1), encoding="utf-8")
        sync_html_from_weekly_json(active_week)

    return added, status_log


def _classify_with_llm(
    client: httpx.Client,
    provider: str,
    model: str | None,
    raw_item: dict[str, str],
) -> dict[str, Any]:
    prompt = (
        "Aşağıdaki regülasyon/haber kaydını JSON olarak sınıflandır: "
        '{"dikey":"A"|"B","asama":null|"niyet"|"teklif"|"istisare"|"kabul"|"yayim",'
        '"belge_turu":"haber"|"teblig"|"yonetmelik"|"kurul_karari"|"rehber"|"diger",'
        '"ilgililik":0.5,"olay_kumesi":"kisa-anahtar","ozet":"kisa olgusal ozet"}\n'
        f"Kaynak: {raw_item['kaynak']} ({raw_item['bolge']})\nBaşlık: {raw_item['baslik']}\nMetin: {raw_item['ham_metin']}"
    )
    try:
        if provider == "gemini" and os.environ.get("GEMINI_API_KEY"):
            m = model or "gemini-2.5-flash"
            r = client.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
                params={"key": os.environ["GEMINI_API_KEY"]},
                json={
                    "contents": [{"parts": [{"text": prompt}]}],
                    "generationConfig": {"responseMimeType": "application/json", "temperature": 0.1},
                },
            )
            r.raise_for_status()
            parsed = json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
            parsed["ozet"] = "[Editör onayı bekleniyor] " + str(parsed.get("ozet", ""))
            return parsed
        if provider == "ollama":
            m = model or "qwen2.5:14b"
            r = client.post(
                "http://localhost:11434/api/chat",
                json={"model": m, "stream": False, "format": "json", "messages": [{"role": "user", "content": prompt}]},
            )
            r.raise_for_status()
            parsed = json.loads(r.json()["message"]["content"])
            parsed["ozet"] = "[Editör onayı bekleniyor] " + str(parsed.get("ozet", ""))
            return parsed
    except Exception:
        pass
    return _heuristic_classify(raw_item)


def main() -> None:
    parser = argparse.ArgumentParser(description="Polimetrics v2 ücretsiz haber toplama ve statik yayın aracı")
    parser.add_argument("--sync-html", action="store_true", help="Mevcut haftalık JSON verisini TR/EN HTML sayfalarına gömer")
    parser.add_argument("--collect", action="store_true", help="Açık RSS kaynaklarını tarar ve yeni kayıtları ekler")
    parser.add_argument("--provider", choices=["rule_fallback", "gemini", "ollama"], default="rule_fallback")
    parser.add_argument("--model", default=None)
    args = parser.parse_args()

    if args.sync_html:
        count = sync_html_from_weekly_json()
        print(f"SYNC_OK: {count} sinyal index.html ve en/index.html içine gömüldü.")
    if args.collect:
        added, errs = collect_free_feeds(provider=args.provider, model=args.model)
        print(f"COLLECT_OK: {added} yeni kayıt eklendi, {len(errs)} kaynak erişim uyarısı kaydedildi.")


if __name__ == "__main__":
    main()
