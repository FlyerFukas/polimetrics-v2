"""Polimetrics v2: %100 Ücretsiz RSS/Resmî Kaynak Tarayıcı, LLM Etiketleyici ve Statik Yayın Botu.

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
from datetime import date, datetime, timedelta
from email.utils import parsedate_to_datetime
import hashlib
import html
import json
import os
import pathlib
import re
from typing import Any
import xml.etree.ElementTree as ET

import httpx

PROJECT_ROOT = pathlib.Path(__file__).resolve().parent.parent
VERI_DIR = PROJECT_ROOT / "veri"

# Resmî Gazete ve Rekabet Kurumu RSS yayınlamıyor, sayfaları okunuyor (resmi_gazete, rekabet_kurumu).
# KVKK yurt dışındaki sunuculara kapalı (31.12.2026); haberleri basın akışlarından geliyor.
FREE_SOURCES: list[dict[str, str]] = [
    {"ad": "European Commission (Digital Strategy)", "bolge": "AB", "kaynak_turu": "resmi", "url": "https://digital-strategy.ec.europa.eu/en/rss.xml"},
    {"ad": "EDPB", "bolge": "AB", "kaynak_turu": "resmi", "url": "https://www.edpb.europa.eu/feed/news_en"},
    {"ad": "Council of the EU", "bolge": "AB", "kaynak_turu": "resmi", "url": "https://www.consilium.europa.eu/en/rss/pressreleases.ashx", "suz": True},
    {"ad": "Anadolu Ajansı", "bolge": "TR", "kaynak_turu": "basin", "url": "https://www.aa.com.tr/tr/rss/default?cat=ekonomi", "suz": True},
    {"ad": "Anadolu Ajansı", "bolge": "TR", "kaynak_turu": "basin", "url": "https://www.aa.com.tr/tr/rss/default?cat=guncel", "suz": True},
    {"ad": "Euractiv", "bolge": "AB", "kaynak_turu": "basin", "url": "https://www.rapporteur.com/feed/", "suz": True},
]

# Editör eliyle hazırlanan bölümlerin (ana dosya, seçki, Made in EU şeridi) dayandığı hafta.
EDITOR_HAFTA = "2026-W51"

# "suz" işaretli akışlar genel haber de verir. Kayıt alınması için haberde ya bir düzenleme/kurum adı (GUCLU)
# ya da konu ile düzenleyici bir eylem birlikte (KONU + EYLEM) geçmeli. Tek başına "siber" ya da "vergi" yetmez.
def _desen(*parcalar: str) -> re.Pattern[str]:
    return re.compile(r"\b(?:" + "|".join(parcalar) + r")\b", re.I)


GUCLU = _desen(
    r"yönetmeli\w*", r"tebli[ğg]\w*", r"resm[iî] gazete\w*", r"mevzuat\w*", r"kanun tekli\w*", r"kanunu\w*", r"yasas[ıi]\w*",
    r"yürürlü\w*", r"idari para ceza\w*", r"rekabet (?:kurulu|kurumu)\w*", r"reklam kurulu\w*", r"kvkk", r"bddk", r"spk", r"btk", r"epdk",
    r"masak", r"gelir idaresi\w*", r"avrupa komisyonu\w*", r"avrupa parlamentosu\w*", r"made (?:in|with) (?:eu|europe)\w*",
    r"regulations?", r"directives?", r"legislat\w*", r"antitrust", r"gdpr", r"dsa", r"dma", r"ai act", r"cbam", r"data protection",
)
KONU = _desen(
    r"vergi\w*", r"ötv", r"kdv", r"gümrük\w*", r"e-ticaret\w*", r"siber\w*", r"yapay zek[aâ]\w*", r"kişisel veri\w*", r"karbon\w*",
    r"emisyon\w*", r"ambalaj\w*", r"cyber\w*", r"ai", r"artificial intelligence", r"privacy", r"emissions", r"deforestation",
    r"packaging", r"tariffs?", r"platforms?", r"supply chains?",
)
EYLEM = _desen(
    r"yasa", r"yasak\w*", r"kural\w*", r"düzenleme\w*", r"yükümlülü\w*", r"ceza\w*", r"zorunlu\w*", r"artışı\w*", r"durdurul\w*",
    r"(?<!international )laws?", r"rules?", r"bans?", r"banned", r"fine[sd]?", r"court",
)
# Savaş, diplomasi ve personel ilanı: "yasa", "yürürlük" ya da "Resmî Gazete" geçse de regülasyon haberi değildir.
KAPSAM_DISI = _desen(
    r"ateşkes\w*", r"asker[iî]\w*", r"savaş\w*", r"bmgk\w*", r"güvenlik konseyi\w*", r"personel al\w*", r"ceasefire", r"military",
    r"humanitarian", r"restrictive measures", r"high representative",
)
YABANCI = _desen(
    r"abd", r"trump\w*", r"çin", r"rusya\w*", r"ukrayna\w*", r"küba\w*", r"singapur\w*", r"japonya\w*", r"hindistan\w*", r"[iİ]ran",
    r"[iİ]srail\w*", r"kongre\w*", r"us", r"china", r"chinese", r"russian?", r"ukraine",
)
BIZIM = _desen(r"türk\w*", r"ab", r"avrupa\w*", r"eu", r"european?", r"brussels", r"commission", r"resm[iî] gazete\w*")


def ilgili_mi(baslik: str, metin: str, suz: bool) -> bool:
    if not suz:
        return True
    t = f"{baslik} {metin}"
    if KAPSAM_DISI.search(t) or (YABANCI.search(t) and not BIZIM.search(t)):
        return False
    return bool(GUCLU.search(t) or (KONU.search(t) and EYLEM.search(t)))


def hafta_bul(gun: date) -> tuple[str, str, str]:
    """Günün ISO haftası: kod, pazartesi, pazar."""
    yil, no, sira = gun.isocalendar()
    bas = gun - timedelta(days=sira - 1)
    return f"{yil}-W{no:02d}", bas.isoformat(), (bas + timedelta(days=6)).isoformat()


def toplama_araligi(bugun: date) -> tuple[str, str]:
    """Dünün haftasının başından yarına kadar: pazar gecesi çıkan haber pazartesi de alınır.

    Üst sınır yarın, çünkü Actions UTC'de çalışır ve Türkiye üç saat ileridedir.
    """
    return hafta_bul(bugun - timedelta(days=1))[1], (bugun + timedelta(days=1)).isoformat()


def _hafta_ac(kod: str, bas: str, bitis: str) -> dict[str, Any]:
    if (VERI_DIR / "hafta" / f"{kod}.json").exists():
        return _hafta_oku(kod)
    return {
        **_hafta_oku(_son_hafta()),
        "hafta": kod,
        "donem": {"baslangic": bas, "bitis": bitis},
        "kayitlar": [],
        "aciklama": (
            "Polimetrics'in Türkiye ve AB'den topladığı regülasyon sinyalleri. Başlık, kaynak, tarih ve bağlantı "
            "kaynaktan mekanik olarak alınmıştır. 'ozet' alanı '[Editör onayı bekleniyor]' ile başlayan kayıtlar "
            "henüz editör onayından geçmemiştir. 'kaynak_turu: basin' kayıtları resmî teyit içermez."
        ),
    }


AYLAR = "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split()
MONTHS = "January February March April May June July August September October November December".split()


def _aralik(bas: str, bitis: str, aylar: list[str]) -> str:
    a, b = date.fromisoformat(bas), date.fromisoformat(bitis)
    if (a.year, a.month) == (b.year, b.month):
        return f"{a.day}-{b.day} {aylar[b.month - 1]} {b.year}"
    ilk = f"{a.day} {aylar[a.month - 1]}" + (f" {a.year}" if a.year != b.year else "")
    return f"{ilk} - {b.day} {aylar[b.month - 1]} {b.year}"


def _hafta_oku(hafta: str) -> dict[str, Any]:
    return json.loads((VERI_DIR / "hafta" / f"{hafta}.json").read_text(encoding="utf-8"))


def _son_hafta() -> str:
    idx = json.loads((VERI_DIR / "index.json").read_text(encoding="utf-8"))
    return next((d["son_hafta"] for d in idx.get("veri_setleri", []) if "son_hafta" in d), EDITOR_HAFTA)


def make_signal_id(url: str) -> str:
    clean = url.strip()
    if clean.endswith("/") and clean.count("/") > 2:
        clean = clean.rstrip("/")
    return hashlib.sha256(clean.encode("utf-8")).hexdigest()[:16]


def sync_html_from_weekly_json(hafta: str | None = None) -> int:
    """Haftalık JSON'u `index.html` ve `en/index.html` içine gömer, başlıktaki hafta ve tarihleri günceller.

    Editör haftasının kayıtları da gömülür: seçki ve dosya bölümleri onlara bağlı.
    """
    active = hafta or _son_hafta()
    weekly = _hafta_oku(active)
    embed_records: list[dict[str, Any]] = []
    for kod in dict.fromkeys([EDITOR_HAFTA, active]):
        for rec in _hafta_oku(kod).get("kayitlar", []):
            item = {**rec, "hafta": kod}
            if item.get("asama") == "uclu_muzakere":
                item["asama"] = "trilog"
            embed_records.append(item)

    # "</" kaçışı: akıştan gelen bir başlık script etiketini kapatamasın.
    json_blob = json.dumps(embed_records, ensure_ascii=False).replace("</", "<\\/")
    script_pattern = re.compile(r'<script id="data" type="application/json"[^>]*>(.*?)</script>', re.S)
    yil, no = active.split("-W")
    bas, bitis = weekly["donem"]["baslangic"], weekly["donem"]["bitis"]
    bugun = date.today()

    for rel, aylar, degisimler in (
        ("index.html", AYLAR, [
            (r"<p>\d+\. hafta \([^)]*\)", "<p>{no}. hafta ({aralik})"),
            (r"paneli, \d+\. hafta \([^)]*\)", "paneli, {no}. hafta ({aralik})"),
            (r'(Son güncelleme: <strong class="num-tab">)[^<]*', r"\g<1>{bugun}"),
            (r">Veri W\d+<", ">Veri W{no}<"),
        ]),
        ("en/index.html", MONTHS, [
            (r"<p>Week \d+ \([^)]*\)", "<p>Week {no} ({aralik})"),
            (r"dashboard, week \d+ \([^)]*\)", "dashboard, week {no} ({aralik})"),
            (r'(Last updated: <strong class="num-tab">)[^<]*', r"\g<1>{bugun}"),
            (r">Data W\d+<", ">Data W{no}<"),
        ]),
    ):
        html_file = PROJECT_ROOT / rel
        content = html_file.read_text(encoding="utf-8")
        etiket = f'<script id="data" type="application/json" data-hafta="{active}">'
        content = script_pattern.sub(lambda m: f"{etiket}{json_blob}</script>", content, count=1)
        degerler = {
            "no": int(no),
            "aralik": _aralik(bas, bitis, aylar),
            "bugun": f"{bugun.day} {aylar[bugun.month - 1]} {bugun.year}",
        }
        degisimler += [
            (r"\(W\d+\)</title>", "(W{no})</title>"),
            (r'/veri/hafta/\d{{4}}-W\d+\.json" style', f'/veri/hafta/{active}.json" style'),
            (r"polimetrics-radar-\d{{4}}-W\d+", f"polimetrics-radar-{active}"),
        ]
        for desen, yeni in degisimler:
            desen = desen.replace("{{", "{").replace("}}", "}")
            content = re.sub(desen, yeni.format(**degerler), content, count=1)
        html_file.write_text(content, encoding="utf-8")

    # Yöntem sayfaları ve llms.txt de güncel haftanın dosyasını göstersin.
    adres = f"/veri/hafta/{active}.json"
    llms = (
        f"- [Haftalık radar {active}](https://polimetrics.vercel.app{adres}): {_aralik(bas, bitis, AYLAR)} "
        "Türkiye ve AB sinyalleri (kaynak, tarih, bağlantı, özet, aşama)"
    )
    for rel, desen, yeni in (
        ("yontem/index.html", r"<span>\d+\. hafta Türkiye", f"<span>{int(no)}. hafta Türkiye"),
        ("en/method/index.html", r"<span>Week \d+ Türkiye", f"<span>Week {int(no)} Türkiye"),
        ("llms.txt", r"- \[Haftalık radar \d{4}-W\d+\][^\n]*", llms),
    ):
        dosya = PROJECT_ROOT / rel
        content = re.sub(r"/veri/hafta/\d{4}-W\d+\.json", adres, dosya.read_text(encoding="utf-8"))
        dosya.write_text(re.sub(desen, lambda _: yeni, content), encoding="utf-8")

    return len(embed_records)


def _duz(ham: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", ham))).strip()


# Fihristten alınan bölümler ve bölüm içinde alınmayanlar (atama, üniversite, kamulaştırma, yaptırım listesi).
RG_BOLUM = re.compile(r"^(KANUN|YÖNETMELİK|TEBLİĞ|CUMHURBAŞKANI KARAR|KURUL KARAR)")
RG_ATLA = re.compile(r"üniversite|enstitü|atama|seçilme|kamulaştır|güvenlik konseyi|hazine (?:faiz|kâr)|gündelik|yüksekokul|vakıf|imar plan|il[âa]n|döviz kur|özelleştirme", re.I)
# Şirketlerin çoğunu doğrudan ilgilendiren konular öne çıkar.
SIRKET = re.compile(r"vergi|gümrük|ithalat|ihracat|idari para ceza|iş ?yer|tüketici|kişisel veri|e-ticaret|elektronik ticaret|rekabet|soruşturma|sigorta prim", re.I)


def resmi_gazete(sayfa: str, gun: str) -> list[dict[str, str]]:
    """Günlük fihrist sayfasından düzenlemeler."""
    kayitlar, bolum = [], ""
    for tur, ic in re.findall(r'class="(html-subtitle|fihrist-item)[^"]*"[^>]*>(.*?)</div>', sayfa, re.S):
        metin = _duz(ic).lstrip("–- ").strip()
        if tur == "html-subtitle":
            bolum = metin
            continue
        url = re.search(r'href="([^"]+)"', ic)
        if not url or not RG_BOLUM.match(bolum) or RG_ATLA.search(metin.replace("İ", "i")):
            continue
        ad = {"K": "Kanun", "Y": "Yönetmelik", "T": "Tebliğ", "C": "Cumhurbaşkanı kararı"}[bolum[0]] if not bolum.startswith("KURUL") else "Kurul kararı"
        kayitlar.append({"baslik": metin, "url": url[1].replace("http://", "https://"), "tarih": gun,
                         "metin": f"{ad} olarak {gun[8:]}.{gun[5:7]}.{gun[:4]} tarihli Resmî Gazete'de yayımlandı."})
    return kayitlar


def rekabet_kurumu(sayfa: str, _gun: str = "") -> list[dict[str, str]]:
    """Ana sayfadaki güncel duyurular; tarih başlığın sonunda gg.aa.yyyy yazıyor."""
    kayitlar = []
    for yol, ic in re.findall(r'<a [^>]*href="(/tr/Guncel/[^"]+)"[^>]*>(.*?)</a>', sayfa, re.S):
        m = re.match(r"(.+?)\s+(\d{1,2})\.(\d{2})\.(\d{4})$", _duz(ic))
        if m:
            kayitlar.append({"baslik": m[1], "url": "https://www.rekabet.gov.tr" + yol, "tarih": f"{m[4]}-{m[3]}-{int(m[2]):02d}",
                             "metin": "Rekabet Kurumu duyurusu."})
    return kayitlar


def _sayfa_kaynaklari(en_erken: str, bugun: date) -> list[tuple[dict[str, Any], str, str]]:
    """(kaynak, adres, gün): Resmî Gazete için aralıktaki her günün fihristi."""
    rg = {"ad": "Resmî Gazete", "bolge": "TR", "kaynak_turu": "resmi", "oku": resmi_gazete}
    rk = {"ad": "Rekabet Kurumu", "bolge": "TR", "kaynak_turu": "resmi", "oku": rekabet_kurumu}
    ilk, liste = date.fromisoformat(en_erken), []
    while ilk <= bugun:
        liste.append((rg, f"https://www.resmigazete.gov.tr/fihrist?tarih={ilk.isoformat()}", ilk.isoformat()))
        ilk += timedelta(days=1)
    return [*liste, (rk, "https://www.rekabet.gov.tr/", "")]


def _parse_date(raw: str | None) -> str:
    """Tarih okunamazsa boş döner; tarihsiz haber bugünün haberi sayılmaz."""
    if not raw:
        return ""
    if re.match(r"^\d{4}-\d{2}-\d{2}", raw.strip()):
        return raw.strip()[:10]
    try:
        return parsedate_to_datetime(raw.strip()).strftime("%Y-%m-%d")
    except Exception:
        return ""


def _heuristic_classify(item: dict[str, str]) -> dict[str, Any]:
    text = f"{item['baslik']} {item.get('ham_metin', '')}".lower()
    green = ("çevre kanun", "çevre yönetmeli", "atık", "karbon", "emisyon", "ambalaj", "ecodesign", "circular", "eudr", "made in eu", "made in europe", "co2")
    dikey = "B" if any(g in text for g in green) else "A"
    belge_turu = "haber" if item["kaynak_turu"] == "basin" else next(
        (t for ad, t in (("yönetmelik", "yonetmelik"), ("tebliğ", "teblig"), ("kurul karar", "kurul_karari")) if ad in text), "diger")
    # Başlığında düzenleme ya da kurum adı geçen basın haberi öne çıkar.
    ilgililik = 0.7 if item["kaynak_turu"] == "resmi" or GUCLU.search(item["baslik"]) else 0.45
    if item["kaynak"] in ("Resmî Gazete", "Rekabet Kurumu") and SIRKET.search(item["baslik"]):
        ilgililik = 0.8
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


def collect_free_feeds(
    provider: str = "rule_fallback", model: str | None = None, bugun: date | None = None
) -> tuple[int, list[dict[str, str]]]:
    """Açık RSS akışlarından ilgili kayıtları toplar, her birini kendi haftasının dosyasına yazar ve erişim hatalarını raporlar."""
    en_erken, en_gec = toplama_araligi(bugun or date.today())
    haftalar: dict[str, dict[str, Any]] = {}
    existing_ids = {
        r["id"] for p in (VERI_DIR / "hafta").glob("*.json")
        for r in json.loads(p.read_text(encoding="utf-8")).get("kayitlar", [])
    }
    status_log: list[dict[str, str]] = []
    added = 0

    with httpx.Client(timeout=25.0, follow_redirects=True, headers={"User-Agent": "PolimetricsBot/2.0"}) as client:
        sayfalar = _sayfa_kaynaklari(en_erken, bugun or date.today())
        for src, adres, gun in [*((k, k["url"], "") for k in FREE_SOURCES), *sayfalar]:
            stamp = datetime.now().strftime("%d %b %H.%M")
            try:
                resp = client.get(adres)
            except httpx.HTTPError:
                status_log.append({"zaman": stamp, "kaynak": src["ad"], "sorun": "Bağlantı hatası"})
                continue

            if resp.status_code >= 400:
                issue = "CAPTCHA / 403" if resp.status_code == 403 else str(resp.status_code)
                status_log.append({"zaman": stamp, "kaynak": src["ad"], "sorun": issue})
                continue

            if "oku" in src:
                ogeler = src["oku"](resp.text, gun)
            else:
                try:
                    root = ET.fromstring(resp.content)
                except ET.ParseError:
                    status_log.append({"zaman": stamp, "kaynak": src["ad"], "sorun": "Geçersiz XML"})
                    continue
                ogeler = [{
                    "baslik": (o.findtext("title") or "").strip(),
                    "url": (o.findtext("link") or "").strip(),
                    # Konsey akışı tarihi pubDate yerine Atom alanında verir.
                    "tarih": _parse_date(o.findtext("pubDate") or o.findtext("{http://www.w3.org/2005/Atom}updated")),
                    "metin": re.sub(r"<[^>]+>", " ", o.findtext("description") or "").strip(),
                } for o in root.findall(".//item")]

            for oge in ogeler:
                title, link, tarih, metin = oge["baslik"], oge["url"], oge["tarih"], oge["metin"]
                if not title or not link.startswith(("http://", "https://")):
                    continue
                sig_id = make_signal_id(link)
                if sig_id in existing_ids:
                    continue
                if not en_erken <= tarih <= en_gec or not ilgili_mi(title, metin, src.get("suz", False)):
                    continue
                raw_item = {
                    "id": sig_id,
                    "yayin_tarihi": tarih,
                    "bolge": src["bolge"],
                    "kaynak_turu": src["kaynak_turu"],
                    "kaynak": src["ad"],
                    "baslik": title,
                    "url": link,
                    "ham_metin": metin,
                }
                labels = _classify_with_llm(client, provider, model, raw_item)
                kod, bas, bitis = hafta_bul(date.fromisoformat(tarih))
                if kod not in haftalar:
                    haftalar[kod] = _hafta_ac(kod, bas, bitis)
                haftalar[kod]["kayitlar"].append({**{k: v for k, v in raw_item.items() if k != "ham_metin"}, **labels})
                existing_ids.add(sig_id)
                added += 1

    if haftalar:
        for kod, icerik in haftalar.items():
            (VERI_DIR / "hafta" / f"{kod}.json").write_text(json.dumps(icerik, ensure_ascii=False, indent=1), encoding="utf-8")
        _dizini_guncelle(max(_son_hafta(), *haftalar))
        sync_html_from_weekly_json()

    return added, status_log


def _dizini_guncelle(hafta: str) -> None:
    yol = VERI_DIR / "index.json"
    idx = json.loads(yol.read_text(encoding="utf-8"))
    idx["guncelleme"] = date.today().isoformat()
    for d in idx["veri_setleri"]:
        if "son_hafta" in d:
            d["son_hafta"] = hafta
            d["url"] = f"{idx['site']}/veri/hafta/{hafta}.json"
    yol.write_text(json.dumps(idx, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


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
