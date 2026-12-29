import pathlib
import sys
from datetime import date

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))
import crawler_bot as b


def test_pazartesi_biten_haftayi_toplar():
    assert b.hedef_hafta(date(2026, 12, 28)) == ("2026-W52", "2026-12-21", "2026-12-27")
    assert b.hedef_hafta(date(2027, 1, 4)) == ("2026-W53", "2026-12-28", "2027-01-03")


def test_konu_disi_haber_elenir():
    assert not b.ilgili_mi("Kuru yemiş alışverişinin vazgeçilmez üçlüsü", "", True)
    assert b.ilgili_mi("Rekabet Kurulu 27 teşebbüs hakkında soruşturma başlattı", "", True)
    assert b.ilgili_mi("Plenary agenda", "", False)
    assert not b.ilgili_mi("Europe urges restraint", "Macron: US violated international law", True)
    assert b.ilgili_mi("Germany passes supply chain law", "", True)


def test_okunamayan_tarih_bugun_sayilmaz():
    assert b._parse_date(None) == ""
    assert b._parse_date("2026-12-24T08:55:00+01:00") == "2026-12-24"
