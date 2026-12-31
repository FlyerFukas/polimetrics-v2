"""Karar tablosu testleri. Metinler BTK kararlarındaki kalıbın kısaltılmışı, ağ ve PDF gerekmez."""

import json
import pathlib

from rag.karar.demo import konu_bul
from rag.karar.tablo import duzle, oran_coz, satirlar, soz_orani

AZAMI = '"İşletmecinin bir önceki takvim yılındaki net satışlarının yüzde ikisine (%2) kadar idari para cezası uygulanır." hükmü ile '
CEZA = ("takrir ve ekleri incelenmiştir. 1. Yönetmeliğin 5'inci maddesine aykırı olarak abonelere yanlış fatura kesilmesi nedeniyle {ad} hakkında, "
        'İdari Yaptırımlar Yönetmeliği\'nin "Tüketici haklarına ilişkin ihlaller" başlıklı 12\'nci maddesindeki ' + AZAMI +
        "2022 yılı net satış tutarı olan 14.139.343.692,81.-TL'nin on binde yedisi (%0,07) oranında idari para cezası uygulanması, ")


def test_uygulanan_oran_alinir_azami_oran_alinmaz():
    (r,), sorun = satirlar(CEZA.format(ad="TTNET A.Ş."))
    assert (r["isletmeci"], r["grup"], r["oran"], r["matrah_yili"], r["matrah"]) == ("TTNET", "Türk Telekom", 0.07, 2022, "14.139.343.692,81")
    assert r["ihlal"] == "abonelere yanlış fatura kesilmesi nedeniyle" and r["tuketici"] and not sorun


def test_baska_sirketin_cezasi_uclunun_hanesine_yazilmaz():
    assert satirlar(CEZA.format(ad="Türk Telekom altyapısını kullanan Turknet İletişim Hizmetleri A.Ş."))[0] == []


def test_onceki_maddedeki_ad_sonraki_sirkete_tasinmaz():
    t = CEZA.format(ad="Vodafone Net İletişim Hizmetleri A.Ş.'nin bildirimi incelenmiş olup İş Net Elektronik Bilgi Üretim Dağıtım Ticaret ve İletişim Hizmetleri Anonim Şirketi")
    assert satirlar(t)[0] == []


def test_ayni_kararda_iki_isletmeci_iki_satir():
    t = CEZA.format(ad="Vodafone Net İletişim Hizmetleri A.Ş.") + CEZA.format(ad="Turkcell İletişim Hizmetleri A.Ş.").split("incelenmiştir.")[1]
    assert [r["isletmeci"] for r in satirlar(t)[0]] == ["Vodafone Net", "Turkcell"]


def test_yazi_ile_rakam_tutmazsa_isaretlenir():
    (r,), sorun = satirlar(CEZA.format(ad="TTNET A.Ş.").replace("%0,07", "%0,7"))
    assert r["oran_yazi"] == 0.07 and sorun


def test_tutar_kurusuyla_alinir_yoksa_bos_kalir():
    t = CEZA.format(ad="TTNET A.Ş.")
    assert satirlar(t.replace("olan 14.139.343.692,81.-TL'nin", "(6.596.296.916,10TL)'nın"))[0][0]["matrah"] == "6.596.296.916,10"
    assert satirlar(t.replace("satış tutarı olan 14.139.343.692,81.-TL'nin on binde yedisi (%0,07)", "satışlarının %0,003 (yüzbinde 3)'ü"))[0][0]["matrah"] == ""


def test_oranlar():
    assert oran_coz("‰1") == 0.1 and oran_coz("%0,0035") == 0.0035
    assert soz_orani("milyonda otuz beş") == 0.0035 and soz_orani("yüz binde yetmiş dördü") == 0.074 and soz_orani("on milyonda iki") == 0.00002


def test_sayfa_numarasi_metne_karismaz():
    assert duzle(["ilk\n 1/2\n", "son\n 2/2"]) == "ilk son"


def test_bilinmeyen_ihlale_konu_uydurulmaz():
    assert konu_bul("bambaşka bir ihlal") is None


def test_yayin_verisinde_her_satir_kaynakli():
    d = json.loads((pathlib.Path(__file__).parent.parent / "veri" / "kararlar.json").read_text(encoding="utf-8"))
    assert d["satirlar"]
    for x in d["satirlar"]:
        assert x["no"] and x["pdf"].startswith("https://www.btk.gov.tr/") and x["maddeler"]
        assert all(m["ihlal"] and m["dayanak"] and (m["oran"] is not None) == (x["yaptirim"] == "Para cezası") for m in x["maddeler"])


def test_yayin_verisinde_net_satis_tutarli():
    """Aynı işletmecinin aynı yılki net satışı kararlar arasında değişmez; değişiyorsa ceza yanlış şirkete yazılmıştır."""
    d = json.loads((pathlib.Path(__file__).parent.parent / "veri" / "kararlar.json").read_text(encoding="utf-8"))
    gorulen: dict = {}
    for x in d["satirlar"]:
        for m in x["maddeler"]:
            if m["matrah"]:
                gorulen.setdefault((x["isletmeci"], m["matrah_yili"]), set()).add(m["matrah"].split(",")[0])
    assert {k: v for k, v in gorulen.items() if len(v) > 1} == {}


def test_yalniz_islenmemis_kararlar_yeni_sayilir():
    from rag.karar.yenile import yeniler
    kart = ('<h3 class="x">%s</h3><span>Karar tarihi ve no</span><span class="y">29.12.2026 - 2026/DK-ETD/%d</span>'
            '<a href="https://www.btk.gov.tr/s3/a/%d.pdf">PDF</a>')
    y = yeniler([kart % ("Eski", 1, 1) + kart % ("Yeni", 2, 2), kart % ("Yeni", 2, 2)], {"1.pdf"})
    assert [k["no"] for k in y] == ["2026/DK-ETD/2"]
