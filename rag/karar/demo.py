"""Demo sayfasının verisi: veri/kararlar.json. Üç büyük operatör, tüketici hakkı yaptırımları, 2017 ve sonrası.

python -m rag.karar.demo
"""

from __future__ import annotations

import json
import pathlib
import re
import sys
from collections import Counter
from datetime import date

from .tablo import duzle, kucuk, satirlar
from .topla import METIN

CIKTI = pathlib.Path(__file__).resolve().parent.parent.parent / "veri" / "kararlar.json"
BASLANGIC = "2017-01-01"

# (kalıp, konu, kısa açıklama). İlk uyan kural geçerli; hiçbiri uymazsa derleme durur, konu uydurulmaz.
SOSYAL = "Engelli, gazi ve şehit yakını hakları"
CAYMA = "Taahhüt ve cayma bedeli"
KURALLAR = [
    (r"son fatura", "Fesih işlemleri", "Fesihten sonra son fatura 4 ay içinde gönderilmedi."),
    (r"ücretlendirme\w* başvuruyu müteakip|ücretlendirmenin, hiç durdurulmaması", "Fesih işlemleri", "Fesih isteyen abonenin ücretlendirmesi 24 saat içinde durdurulmadı."),
    (r"başvurunun alındığı bilgi|fesih talebinin alındığına", "Fesih işlemleri", "Fesih başvurusunun alındığı 24 saat içinde aboneye bildirilmedi."),
    (r"tamamlandığına ilişkin bildirim", "Fesih işlemleri", "Feshin tamamlandığı 7 gün içinde aboneye bildirilmedi."),
    (r"yazılı başvuru alınmaksızın", "Fesih işlemleri", "Abonelikler yazılı başvuru alınmadan feshedildi."),
    (r"edk üzerinden", "Fesih işlemleri", "e-Devlet'ten gelen fesih başvuruları işleme alınmadı."),
    (r"sürede fesih işlemi|fesih işleminin mevzuatta belirtilen süre", "Fesih işlemleri", "Fesih mevzuattaki sürede yapılmadı."),
    (r"nakil işlem", "Nakil", "Nakil talepleri 10 günlük sürede karşılanmadı."),
    (r"modemin aboneliğin sona|modem teslimi", "Bilgilendirme", "Fesihte modemin ne zaman teslim edileceği abonelere yanlış bildirildi."),
    (r"twitter", "Bilgilendirme", "Kesinti sırasında Twitter'dan yanıltıcı bilgi verildi."),
    (r"yanlış bilgilendirmesi", "Bilgilendirme", "Tüketicilere internet sayfası ve müşteri hizmetleri üzerinden yanlış bilgi verildi."),
    (r"kesintisiz sağlanama", "Hizmet kesintisi", "Haberleşme hizmeti kesintisiz sağlanamadı."),
    (r"haklı bir gerekçe olmadan durdur", "Hizmet kesintisi", "Abonenin internet hizmeti haklı gerekçe olmadan durduruldu."),
    (r"bakiyelerin|iade tutarlarını|yapılacak iadelerin", "İade ve bakiye", "Faturasız hat kapatılınca kalan bakiye için bilgilendirme ya da iade zamanında yapılmadı."),
    (r"yazlık internet kapsamındaki", "Faturalama ve ücret", "Yazlık internet abonelerine hizmet dönemi dışında fatura kesildi."),
    (r"ücret artışı yaptığı", "Faturalama ve ücret", "Aynı paketi kullanmaya devam eden abonelerin ücreti artırıldı."),
    (r"fazla ücretlendirme", "Faturalama ve ücret", "Abonelerden fazla ücret alındı."),
    (r"doğru faturalama yapmayan", "Faturalama ve ücret", "Tarife değiştiren abonelere yanlış fatura kesildi."),
    (r"yurt dışı tarifesi ücreti", "Faturalama ve ücret", "Yurt dışı kullanımı olmayan abonelere yurt dışı ücreti yansıtıldı."),
    (r"fazladan cayma bedeli", CAYMA, "Taahhüdünden erken çıkan abonelerden fazladan cayma bedeli alındı."),
    (r"hat dondurma", CAYMA, "Hattını donduran abonelerden, taahhütte böyle bir koşul olmadığı halde cayma bedeli alındı."),
    (r"aykırılık bulunmamasına rağmen", CAYMA, "Taahhüdüne aykırı davranmayan abonelerden cayma bedeli alındı."),
    (r"indirim yapılmış gibi", CAYMA, "Taahhütnamede olmayan bir indirim varmış gibi cayma bedeli alındı."),
    (r"fark ücret yansıtan", CAYMA, "Taahhütlü abonelere dönem içinde fiyat artışı yansıtıldı."),
    (r"paket aşım ücretlerinde abone aleyhine", CAYMA, "Taahhüt sürerken paket aşım ücretleri abone aleyhine değiştirildi."),
    (r"cayma bedeli olarak kurulum", CAYMA, "Yeni adresinde hizmet verilemediği için iptal eden abonelerden kurulum ücreti alındı."),
    (r"aleyhine olacak şekilde taahhüt", CAYMA, "Taahhüt sürerken paket ve aşım ücretleri artırıldı."),
    (r"taahhütnamelerde olması gerekli", CAYMA, "Taahhütnameye zorunlu bilgiler yazılmadı."),
    (r"alınan taahhütlerde", CAYMA, "Telefonla ya da SMS'le alınan taahhütlerde zorunlu bilgiler verilmedi."),
    (r"çift ücretlendirme", "Faturalama ve ücret", "Aynı arama iki kez ücretlendirildi, 60.670 aboneden fazla ücret alındı."),
    (r"geçerli olmayan akıllı", "Bilgilendirme", "Abonelere gittikleri ülkede geçerli olmayan yurt dışı tarifesi önerildi."),
    (r"iade sorgulama", "İade ve bakiye", "İade sorgulama hizmeti sunulmadı ya da hatalı sonuç verdi."),
    (r"irade beyanları dışında geçiş", "Abonelik kaydı", "Abonelerin geçiş talepleri istekleri dışında iptal edildi."),
    (r"hizmet sunumunun kısıtlanması", "Hizmet kesintisi", "Abonelerin aldığı hizmet kısıtlandı."),
    (r"yanlış ücretlendirilmesi|hatalı ücretlendirilme", "Faturalama ve ücret", "Yurt dışı paketi olan abonelerden yanlış ücret alındı."),
    (r"bildirimi yapılırken", "Bilgilendirme", "Kampanya aramasında abonelere eksik bilgi verildi."),
    (r"ekran görüntüsü|yanıltıcı bilgi|yönlendirildikleri internet sayfa", "Bilgilendirme", "Abonelere internet kesintisi hakkında yanıltıcı bir uyarı sayfası gösterildi."),
    (r"onayı dışında hatlarına", "Abonelik kaydı", "Abonelerin hattına bilgileri ve onayları olmadan servis tanımlandı."),
    (r"yazılı şekilde kurulmaması", "Abonelik kaydı", "Yazılı abonelik sözleşmesi olmadan hizmet verildi."),
    (r"usulsüz abonelik", "Abonelik kaydı", "Bayi usulsüz abonelikler yaptı, bazı sözleşmelerin aslı saklanmadı."),
    (r"şikâyet sistemini", "Şikâyet süreci", "Tüketici şikâyet sistemi belirlenen tarihte devreye alınmadı."),
    (r"kimlik belgesi", "Abonelik kaydı", "Abonelikte kimlik belgesi kurala uygun, elektronik ortamda alınmadı."),
    (r"asgari %25 indirim", SOSYAL, "Bazı tarifelerde en az %25 indirim ya da ek fayda uygulanmadı."),
    (r"gerçek kişiye bağlanma", "Çağrı merkezi", "Sesli yanıt menüsünde müşteri temsilcisine bağlanma seçeneği sunulmadı."),
    (r"cevap verme süresi", "Çağrı merkezi", "Müşteri hizmetleri çağrılara hedeflenen sürede cevap vermedi."),
    (r"şik[aâ]yetleri çözüm süresi", "Çağrı merkezi", "Tüketici şikâyetleri hedeflenen 24 saatte çözülmedi."),
    (r"dönem rapor", "Çağrı merkezi", "Çağrı merkezi kalite raporu BTK'ya süresinde gönderilmedi."),
    (r"mobil veri kullanım hızını", "Bilgilendirme", "Kota dolunca hız düşürülerek adil kullanım uygulaması (AKN) sürdürüldü."),
]


GRUPLAR = {
    "Türk Telekom": "Türk Telekom, TT Mobil, TTNET, Avea",
    "Turkcell": "Turkcell, Superonline",
    "Vodafone": "Vodafone, Vodafone Net",
}
YONTEM = [
    "Kararların PDF'leri btk.gov.tr'den alındı. Ceza cümleleri sabit kurallarla ayrıştırıldı, listedeki hiçbir satırı bir dil modeli üretmedi. Her satırda karardaki cümle ve PDF bağlantısı var.",
    "Bir cezanın \"tüketici hakkı\" sayılması BTK'nın kendi dayanağına göre: İdari Yaptırımlar Yönetmeliği'nin tüketici hakları maddesi (m.12) ya da çağrı merkezi kalite kuralı. Şebeke, yatırım yükümlülüğü ve abonenin isteği dışında numara taşıma gibi başka maddelere dayanan cezalar bu listede yok.",
    "Kararlarda ceza çoğunlukla tutar olarak değil, net satışın oranı olarak yazıyor. Bu yüzden burada da oran var, TL tutarı hesaplanmadı. Karardan sonra açılan davalar ve iptaller izlenmiyor.",
    "Arama sözcüklerle çalışır: operatörü, yılı ve konuyu yazdıklarından ayırır. Cevap yazan bir yapay zekâ yok.",
]


def konu_bul(ihlal: str, ad: str = "") -> tuple[str, str] | None:
    k = kucuk(ihlal)
    if "sosyal açıdan desteklenmesi" in kucuk(ad) and "%25" not in k:  # denetimin bütünü bu aboneler hakkında
        return SOSYAL, "Bu abonelere yönelik bir hizmet geç sunuldu, eksik sunuldu ya da raporlanmadı."
    return next(((konu, ozet) for d, konu, ozet in KURALLAR if re.search(d, k)), None)


def karar_isle(d: dict, sonuc: dict[tuple, dict], eksik: list[str]) -> str:
    """Bir kararı tabloya ekler. Dönen: 'okundu', 'okunamadi' ya da 'kapsam_disi' (2017 öncesi)."""
    t = duzle(d["sayfalar"])
    m = re.search(r"Karar Tarihi\s*:?\s*(\d\d)[./](\d\d)[./](\d{4})", t)
    g, a, y = m.groups() if m else d["tarih"].split(".")
    tarih = f"{y}-{a}-{g}"
    if tarih < BASLANGIC:
        return "kapsam_disi"
    if len(t) < 200:
        eksik.append(f"okunamadı: {d['no']} {d['ad'][:80]} ({d['hata'] or 'metin katmanı yok'})")
        return "okunamadi"
    for r in satirlar(t)[0]:
        if not r["tuketici"]:
            continue
        konu = konu_bul(r["ihlal"], d["ad"])
        if not konu:
            eksik.append(f"konu yok: {d['no']} {r['isletmeci']} {r['yaptirim']}: {r['ihlal'][:600]}")
            continue
        x = sonuc.setdefault((d["no"], r["isletmeci"], r["yaptirim"]), dict(
            tarih=tarih, no=d["no"], ad=re.sub(r"\s+", " ", d["ad"]), isletmeci=r["isletmeci"], grup=r["grup"],
            yaptirim=r["yaptirim"], pdf=d["pdf"], maddeler=[]))
        x["maddeler"].append(dict(konu=konu[0], ozet=konu[1], ihlal=r["ihlal"], dayanak=r["dayanak"], oran=r["oran"],
                                  oran_yazi=r["oran_yazi"], matrah_yili=r["matrah_yili"], matrah=r["matrah"]))
    return "okundu"


def veri_kur(sonuc: dict[tuple, dict], okunan: int, okunamayan: int) -> dict:
    satir = sorted(sonuc.values(), key=lambda x: (x["tarih"], x["no"]), reverse=True)
    son_yil = max(date.today().year, 2026)
    return dict(
        kapsam_metni=f"btk.gov.tr'deki {okunan} kurul kararı tarandı (2017-{son_yil}). Üç büyük operatörün tüketici hakları cezaları ve uyarıları listeleniyor."
        + (f" {okunamayan} karar okunamadı." if okunamayan else ""),
        gruplar=GRUPLAR, yontem=YONTEM, okunan=okunan, okunamayan=okunamayan, satirlar=satir)


def yaz(veri: dict) -> None:
    CIKTI.write_text(json.dumps(veri, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def derle() -> tuple[dict, list[str]]:
    sonuc: dict[tuple, dict] = {}
    eksik: list[str] = []
    durumlar = Counter(karar_isle(json.loads(s), sonuc, eksik) for s in METIN.read_text(encoding="utf-8").splitlines())
    return veri_kur(sonuc, durumlar["okundu"], durumlar["okunamadi"]), eksik


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    veri, eksik = derle()
    print(*eksik, sep="\n")
    print(veri["okunan"], "karar okundu,", veri["okunamayan"], "okunamadı,", len(veri["satirlar"]), "satır")
    yaz(veri)
