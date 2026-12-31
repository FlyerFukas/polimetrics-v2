"""Karar metinlerinden yaptırım satırı çıkarır: üç büyük operatör için ceza ya da uyarı başına bir satır.

Kuralla çalışır, dil modeli yoktur. Uygulanan ceza metinde hep şu kalıpta:
  "... aykırı olarak <ihlal> nedeniyle <işletmeci> hakkında ... 2022 yılı net satış tutarı olan X TL'nin
   on binde yedi (%0,07)'si oranında idari para cezası uygulanması"
Alıntılanan yönetmelikteki azami oranlarda "net satış tutarı" geçmez, bu yüzden ceza sanılmazlar.
Oran, matrah ya da işletmeci okunamazsa satır yazılmaz, karar "elle bakılacak" listesine düşer.
"""

from __future__ import annotations

import re

ISLETMECI = [  # sıra önemli: uzun ad önce
    ("Superonline", "Turkcell", r"superonline"),
    ("Turkcell", "Turkcell", r"turkcell"),
    ("Vodafone Net", "Vodafone", r"vodafone\s*net|vodafone alternatif"),
    ("Vodafone", "Vodafone", r"vodafone"),
    ("TT Mobil", "Türk Telekom", r"tt\s*mobil"),
    ("Avea", "Türk Telekom", r"\bavea"),
    ("TTNET", "Türk Telekom", r"\btt\s*net\b"),
    ("Türk Telekom", "Türk Telekom", r"türk telekom|\bttaş"),
]
ADLAR = re.compile("|".join(f"(?P<i{i}>{d})" for i, (_, _, d) in enumerate(ISLETMECI)))
UNVAN = re.compile(r"\b(?:a\.? ?ş\b|ltd|limited|anonim|şti)")
UNVAN_ARASI = re.compile(r"^ünikasyon\b|\b(?:iletişim|hizmetleri|hizm|telekomünikasyon|dijital|sanayi|san|ve|ticaret|tic)\b")

CEZA = re.compile(
    r"(20\d\d) yılı?n?(?: için)? net satış\w*(?: tutar\w*)?(?P<ara>.{0,120}?)"
    r"(?P<soz>(?:on ?milyon|on ?bin|yüz ?bin|yüz|bin|milyon)\s?[dt][ea] ?.{0,25}?)?\(? ?(?P<oran>[%‰] ?\d+(?:[.,]\d+)?|\d+(?:[.,]\d+)? ?[%‰])"
    r".{0,40}?(?:para ceza|idari yaptırım uygulanma)", re.S)
UYARI = re.compile(r"uyarılma(?:sı|larına|sına)")
TUTAR = re.compile(r"\d{1,3}(?:[.,]\d{3}){2,}(?:[.,]\d{2})?(?!\d)")  # milyon ve üstü; oran tutar sanılmasın
# BTK'nın kendi sınıflaması: yaptırım "Tüketici haklarına ilişkin ihlaller" maddesine (m.12) dayanıyor mu?
TUKETICI = re.compile(r"tüketici haklarına ilişkin ihlal|idari yaptırımlar yönetmeliği'?nin 12'?[nı]")
CAGRI = re.compile(r"müşteri hizmetleri için cevap verme|tüketici [şs]ik[aâ]yetleri çözüm|çağrı merkezi hizmet kalitesi|ek-4'ün uygula")
SAYI = {"bir": 1, "iki": 2, "üç": 3, "dört": 4, "dörd": 4, "beş": 5, "altı": 6, "yedi": 7, "sekiz": 8, "dokuz": 9,
        "on": 10, "yirmi": 20, "otuz": 30, "kırk": 40, "elli": 50, "altmış": 60, "yetmiş": 70, "seksen": 80, "doksan": 90}


def kucuk(s: str) -> str:
    return s.replace("İ", "i").replace("I", "ı").lower()


def duzle(sayfalar: list[str]) -> str:
    """Sayfaları tek satır düz metne çevirir; harf sayısı kucuk() sonrası da aynı kalır."""
    t = " \n".join(re.sub(r"\n\s*\d+\s*/\s*\d+\s*$", "\n", s.rstrip()) for s in sayfalar)
    t = t.replace("\u00ad", "").replace("’", "'").replace("‘", "'")
    t = re.sub(r"[“”„]", '"', t)
    return re.sub(r"\s+", " ", t).strip()


def oran_coz(s: str) -> float:
    """Yüzde olarak: '%0,07' -> 0.07, '‰1' -> 0.1."""
    x = float(re.sub(r"[^\d,.]", "", s).replace(",", "."))
    return round(x / 10 if "‰" in s else x, 6)


def soz_orani(soz: str) -> float | None:
    """'on binde yedi' -> 0.07 (yüzde). Yazı ile rakam birbirini tutuyor mu diye bakılır."""
    s = re.sub(r"[^a-zçğıöşü ]", " ", kucuk(soz))
    m = re.search(r"(on ?milyon|on ?bin|yüz ?bin|milyon|bin|yüz)\s?(?:de|da|te|ta)\s?(.*)", s)
    if not m:
        return None
    payda = {"bin": 1e3, "onbin": 1e4, "yüzbin": 1e5, "milyon": 1e6, "onmilyon": 1e7, "yüz": 1e2}[m[1].replace(" ", "")]
    pay = sum(SAYI[k] for k in re.findall("|".join(sorted(SAYI, key=len, reverse=True)), m[2]))
    return round(pay / payda * 100, 6) if pay else None


def son_isletmeci(k: str) -> tuple[str, str, int] | None:
    """Parçada 'hakkında' ya da şirket unvanından önce geçen son ad. Üçlü dışındaki bir şirketse None."""
    yer = max((k.rfind(s) for s in (" hakkında", " hakkinda")), default=-1)
    bak = k[:yer] if yer > 0 else k
    ms = list(ADLAR.finditer(bak))
    if not ms:
        return None
    m = ms[-1]
    unvanlar = list(UNVAN.finditer(bak, m.end()))
    if unvanlar:
        # Addan sonraki unvan o ada ait değilse ya da ardından başka bir şirket geliyorsa ceza başkasınındır.
        if UNVAN_ARASI.sub("", bak[m.end():unvanlar[0].start()]).strip(" .'"):
            return None
        if any(u.start() - unvanlar[0].end() > 12 for u in unvanlar[1:]):
            return None
    i = int(m.lastgroup[1:])
    return ISLETMECI[i][0], ISLETMECI[i][1], m.start()


NEDEN = re.compile(r"neden(?:iyle|i ile|leriyle)\b")
HEDEF = re.compile(r"sağla(?:ya|n[ae])ma\w+|getirmediğin\w*|getirmemesi")


def ihlal_cumlesi(t: str, k: str) -> str:
    """Olayın karardaki anlatımı, metinden aynen: 'aykırı olarak' ile 'nedeniyle' arası."""
    son = k.rfind(" hakkında")
    son = son if son > 0 else len(k)
    yerler = [m.end() for m in re.finditer(r"aykırı (?:olarak|şekilde|biçimde)[,;]? ?", k[:son])]
    if yerler:
        bas = yerler[-1]
        nedenler = list(NEDEN.finditer(k, bas, son))
        # Cümle içinde birden çok "nedeniyle" geçebilir: sonuncusu olayı kapatır. Çok uzaksa araya mevzuat girmiştir.
        bitis = next((n for n in reversed(nedenler) if n.end() - bas < 700), None) or HEDEF.search(k, bas, son)
        return t[bas:bitis.end() if bitis else son].strip(" ,;")
    nedenler = list(NEDEN.finditer(k, 0, son)) or list(HEDEF.finditer(k, 0, son))
    bitis = nedenler[-1].end() if nedenler else son
    ilk = max(0, bitis - 600)
    onler = [m.end() for m in re.finditer(r"kapsamında,? |istinaden;? |duyurulması,? |a\.?ş\.?'nin |(?:hükmü yer almakta|hükmünü amir) olup,? | a\.?ş\.? \d+\. ", k[ilk:bitis])]
    if not onler:  # kelime ortasından başlama
        onler = [m.end() for m in re.finditer(r"[;.] ", k[ilk:bitis])][:1]
    bas = ilk + (onler[-1] if onler else 0)
    return t[bas:bitis].strip(" ,;")


def satirlar(t: str) -> tuple[list[dict], list[str]]:
    """(satırlar, sorunlar). t: duzle() çıktısı."""
    if m := re.search(r"incelenmiştir\.?", t):  # başlıktaki "Uyarılması" karar sayılmasın
        t = t[m.end():]
    k = kucuk(t)
    if len(k) != len(t):
        return [], ["harf sayısı tutmadı"]
    cikan, sorun, onceki = [], [], 0
    isaretler = sorted([(m, "Para cezası") for m in CEZA.finditer(k)] + [(m, "Yazılı uyarı") for m in UYARI.finditer(k)],
                       key=lambda x: x[0].start())
    for m, tur in isaretler:
        if m.start() < onceki:
            continue
        parca, asil = k[onceki:m.start()], t[onceki:m.start()]
        kim = son_isletmeci(parca)
        if kim:
            r = dict(isletmeci=kim[0], grup=kim[1], yaptirim=tur, oran=None, matrah_yili=None, matrah="", oran_yazi=None,
                     ihlal=ihlal_cumlesi(asil, parca), dayanak=t[m.start():m.end()])
            r["tuketici"] = bool(TUKETICI.search(parca) or CAGRI.search(parca))
            if tur == "Para cezası":
                tutar = TUTAR.search(t[m.start():m.end()])
                yazi = soz_orani(m["soz"]) if m["soz"] else None
                r.update(oran=oran_coz(m["oran"]), matrah_yili=int(m[1]), matrah=tutar[0] if tutar else "")
                if yazi is not None and abs(yazi - r["oran"]) > 1e-6:
                    r["oran_yazi"] = yazi
                    sorun.append(f"{kim[0]}: yazı {yazi} rakam {r['oran']}")
            cikan.append(r)
        onceki = m.end()
    return cikan, sorun
