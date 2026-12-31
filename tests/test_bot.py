import pathlib
import sys
from datetime import date

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))
import crawler_bot as b


def test_haber_kendi_haftasina_yazilir():
    assert b.hafta_bul(date(2026, 12, 28)) == ("2026-W53", "2026-12-28", "2027-01-03")
    assert b.hafta_bul(date(2027, 1, 3))[0] == "2026-W53"
    assert b.hafta_bul(date(2027, 1, 4))[0] == "2027-W01"


def test_pazartesi_onceki_haftayi_da_kapsar():
    assert b.toplama_araligi(date(2027, 1, 4)) == ("2026-12-28", "2027-01-05")
    assert b.toplama_araligi(date(2027, 1, 5)) == ("2027-01-04", "2027-01-06")


def test_konu_disi_haber_elenir():
    assert not b.ilgili_mi("Kuru yemiş alışverişinin vazgeçilmez üçlüsü", "", True)
    assert b.ilgili_mi("Rekabet Kurulu 27 teşebbüs hakkında soruşturma başlattı", "", True)
    assert b.ilgili_mi("Plenary agenda", "", False)
    assert not b.ilgili_mi("Europe urges restraint", "Macron: US violated international law", True)
    assert b.ilgili_mi("Germany passes supply chain law", "", True)


def test_tek_sozcuk_yetmez_duzenleme_de_gecmeli():
    for baslik, metin in (
        ("Rusya ile Ukrayna arasında geçici ateşkes başladı", "48 saatlik geçici ateşkes yürürlüğe girdi."),
        ("ABD Başkanı, Küba'ya yönelik saldırıları Kongre'ye bildirdi", "Savaş Yetkileri Yasası kapsamında"),
        ("Singapur'da siber saldırıda kişisel veriler ele geçirildi", ""),
        ("Bakanlık 29 bin personel alacak", "İlan Resmi Gazete'de yayımlandı."),
        ("Alüminyumda satış baskısı", "yapay zeka yatırımlarının zayıflayabileceği endişesi"),
    ):
        assert not b.ilgili_mi(baslik, metin, True), baslik
    for baslik, metin in (
        ("Hasta Hakları Yönetmeliği'nde değişiklik Resmi Gazete'de", ""),
        ("Akaryakıtta otomatik ÖTV artışı durduruldu", ""),
        ("Dutch court bans Meta smart glasses over privacy concerns", ""),
        ("Bulgaria asks Brussels to reopen the DSA over gambling ads", ""),
    ):
        assert b.ilgili_mi(baslik, metin, True), baslik


def test_okunamayan_tarih_bugun_sayilmaz():
    assert b._parse_date(None) == ""
    assert b._parse_date("2026-12-24T08:55:00+01:00") == "2026-12-24"


def test_resmi_gazete_fihristi():
    satir = '<div class="fihrist-item mb-1"><a href="http://www.resmigazete.gov.tr/eskiler/x-%d.htm">–– %s</a></div>'
    sayfa = "".join([
        '<div class="card-title html-subtitle">YÖNETMELİKLER</div>'.replace("card-title ", ""),
        satir % (1, "İşyerlerinde Acil Durumlar Hakkında Yönetmelikte Değişiklik"), satir % (2, "Ankara Üniversitesi Lisans Yönetmeliği"),
        '<div class="html-subtitle">ATAMA KARARLARI</div>', satir % (3, "Bir atama"),
        '<div class="html-subtitle">TEBLİĞLER</div>', satir % (4, "Gümrük Genel Tebliği"), satir % (5, "a - Yargı İlânları"),
    ])
    k = b.resmi_gazete(sayfa, "2026-12-31")
    assert [x["url"][-7:] for x in k] == ["x-1.htm", "x-4.htm"]
    assert k[0]["url"].startswith("https://") and k[1]["metin"] == "Tebliğ olarak 31.12.2026 tarihli Resmî Gazete'de yayımlandı."


def test_rekabet_kurumu_duyurulari():
    sayfa = '<a href="/tr/Guncel/abc"><b>Bir Şirkete Soruşturma Açıldı</b> <span>8.12.2026</span></a><a href="/tr/Guncel/yok">Tarihsiz</a>'
    assert b.rekabet_kurumu(sayfa) == [{"baslik": "Bir Şirkete Soruşturma Açıldı", "url": "https://www.rekabet.gov.tr/tr/Guncel/abc",
                                        "tarih": "2026-12-08", "metin": "Rekabet Kurumu duyurusu."}]
