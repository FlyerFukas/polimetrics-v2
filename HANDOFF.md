# HANDOFF

## 31 Aralık 2026: gazete düzeni, resmî kaynaklar, sunum (yayında, 3b65a85)

**Yapılan:** Ana sayfa üç sütunlu gazete düzenine geçti (`assets/gazete.css`, `index.html`, `en/index.html`). Radar botu artık Resmî Gazete fihristini ve Rekabet Kurumu duyurularını da okuyor (`scripts/crawler_bot.py`; KVKK yurt dışından açılmıyor, eklenmedi). BTK kararlarına haftada bir bakan iş yazıldı: `rag/karar/yenile.py`, `.github/workflows/btk-karar-botu.yml`, `rag/karar/islenen.txt`; `main`'e girmeden çalışmaz. `rag/cevap.py` içine konu denetimi eklendi: kural başka konudaysa cevap yerine en yakın kurallar gösteriliyor.

**Çıkarıldı (31.12, Furkan "gereksiz"):** ana sayfadaki "Kitle tahmini" anketleri, TR ve EN.

**Eklendi (31.12):** Yöntem sayfasına (TR, EN) "Bu bilgiler nereden geliyor?" ve "Ne zaman yenileniyor?" bölümleri. Radar 4 saatte bire ayarlı ama GitHub çalışmaları atlıyor (son günlerde günde en çok 3), metinler "günde birkaç kez" oldu. "Her özet editör onayından geçer" cümlesi yanlıştı, düzeltildi. Kritik tarihler elle yazılı, son tarih 14 Ocak 2027.

**Doğrulanan:** 38 test; 390 (telefon) ve 1440 (koyu tema) görünümde taşma ve hata yok. Marka tescili sorusu artık yanlış cevap almıyor. Denetimin bedeli: ilk ölçülen 54 kayıtlı cevapta 2 doğru cevap da elendi (`kvkk-basvuru`, `titck`), ölçüm 90 soruda tamamlanmadı.

**Açık:** `/sor` hâlâ yalnız yerelde. Sunum ve kısa videolar `video/` içinde (git dışında): `Polimetrics_sunum.pptx`, `konusma_metni.txt`.

## 31 Aralık 2026: "Resmi Gazete" tasarımı (yayında, a2883f5)

**Yapılan:** `assets/gazete.css` bütün sayfalarda en son yüklenen katman: kağıt, mürekkep, cetvel çizgisi, tek fosforlu kalem. Kutu, hap etiket, dolgu ve menü ikonları kalktı. Mavi yalnız Türkiye, pirinç yalnız AB. Yazılar STIX Two Text ve Libre Franklin, `assets/yazi/` içinde (dışarıdan yazı tipi yüklenmiyor). Sayfalardaki `gazete.css` bağlantısı silinirse eski görünüm döner. `/sor` menüsüne Karar ara eklendi. Konuşma metni: `video/konusma_metni.txt` (git dışında).

**Doğrulanan:** dokuz sayfa 1440'ta, yedisi 390 ve 820'de taşmasız; harita, karar ara ve `/sor` tıklanarak denendi; koyu temaya iki sayfada bakıldı; testler 34/34.

**Yayın:** Furkan onayladı (31.12). `rag/ekran.html` ve `dev_server.py` değişikliği yalnız yerelde. Tanıtım videosu yeni tasarımla çekildi.

## 31 Aralık 2026: canlı gösterim hazırlığı (yayında, 5555885)

**Yapılan:** Radar botunun süzgeci iki aşamalı oldu: düzenleme/kurum adı ya da konu ile eylem birlikte geçmeli; savaş, personel ilanı ve Türkiye/AB dışı haber elenir (`scripts/crawler_bot.py`). 52 ve 53. haftadan 24 ilgisiz otomatik kayıt çıkarıldı. Ana sayfada kritik tarihler, "N yürürlük" etiketi ve zaman çizgisi tarihe bağlı, geçen tarih kendiliğinden düşer. Öne çıkanların ilk dördü o haftanın haberi, kalanı editör seçkisi. Ana dosya metni ve konaklama tahmini (31.01.2027) güncellendi. `/sor` üçüncü örnek sorusu SMS izni oldu (yalnız yerel).

**Doğrulanan:** testler 34/34; canlı sayfa 1 Ocak 2027 tarihiyle açıldı; bot yeni süzgeçle denendi (6 kayıt, 5'i regülasyon). Üç örnek soru 14-20 sn'de doğru cevaplandı.

**Açık:** `TUM` listesindeki tarihler elle ekleniyor, 14 Ocak'tan sonrası boş. Başka bir iş Ollama'yı kullanırken `/sor` ilk soruda 100 sn'yi aştı.

## 31 Aralık 2026: site tanıtım videosu

`video/Polimetrics_tanitim.mp4` (75 sn, 1080p, sessiz, alt yazılı, git dışında): canlı radar, harita, karar ara ve yerel `/sor`. `rag/baslat.bat` içindeki komutla açılış denendi. `/sor` ekranındaki üçüncü örnek soru (doğum izni) "katalogda yok" cevabı veriyor; katalogda doğum izni kuralı yok.

## 30 Aralık 2026: Karar ara sayfası arama sitesi düzenine geçti (yayında, 0cfdcd8)

**Yapılan:** Büyük arama kutusu, örnek aramalar, solda sayılı süzgeçler, işaretli eşleşme, özet kutusu, sıralama, paylaşılabilir adres (`?q=...`), geri tuşu, CSV. Düzen Google, CourtListener ve GDPR Enforcement Tracker'dan alındı, görünüm Polimetrics'in. Sayfanın altında "Bu site bilgiyi nereden alıyor?" bölümü var. Arama sözcükle çalışır (`karar-ara/index.html` içindeki `anla` ve `bul`); operatörü, yılı ve yıl aralığını kendisi ayırır, yapay zekâ yok.

**Doğrulanan:** iki ayrı YZ kontrolcüsü ekli yazım ("Turkcell'in cezaları"), yıl aralığı, "yazılı uyarı" ve süzgeç sayısı hataları buldu, düzeltildi. 23 yazımın sonucu veriden sayılanla tutuyor, 161 süzgeç sayısı tıklanınca çıkanla aynı. Testler 33/33. 1280 ve 390 px, açık ve koyu temada bakıldı.

**Açık:** Karar verisi kendiliğinden yenilenmiyor.

## 30 Aralık 2026: BTK karar arama demosu (yayında, 663d8f0)

**Kapsam değişti (Furkan, 30.12):** Soru-cevap sistemi ve `/karar` sunucusu yapılmadı. Fikir önce bir iş adamına gösterilecek, ona yetecek küçük bir demo sayfası istendi: `/karar-ara/`.

**Yapılan:** BTK kurul kararları listesi (2016-2026) ve PDF'leri indirildi (`rag/.karar/`, git dışında). `veri/kararlar.json` üç büyük operatörün tüketici hakları yaptırımlarını tutuyor. Sayfa düz HTML, sunucu istemiyor: konu dağılımı, operatör, yıl, konu, yaptırım süzgeci, metinde arama, karardaki cümle, PDF bağlantısı, CSV. Türkçe sayfaların menüsüne "Karar ara" eklendi. origin/main bu dala birleştirildi.

**Ana sorunun cevabı (2017-2026):** 29 kararda 108 para cezası. Türk Telekom grubu 44, Turkcell grubu 34, Vodafone grubu 30. En çok: fesih işlemleri 42 (36'sı tek karardan, 2024/İK-SDD/56), taahhüt ve cayma bedeli 14, faturalama 10. Ayrıca 43 yazılı uyarı.

**Doğrulanan:** 845 karardan 844'ü okundu; 2017/DK-YED/223'ün dosyası sitede PDF değil. Rastgele 20 satır, başka bir PDF okuyucuyla çıkarılan metinle karşılaştırıldı: 17 doğru, 3'ünde net satış tutarı hatalıydı. Düzeltildikten sonra ikinci 20'lik örnek: 19 doğru, 1 ceza yanlış şirkete yazılmıştı. O da düzeltildi ve bütün maddelerde işletmeci adı yeniden denetlendi, hata kalmadı. Üçüncü bir rastgele örnek alınmadı. Testler 33/33. Karşılaştırmayı YZ yaptı, hukukçu değil.

**Sınırlar:** "Tüketici hakkı" ölçüsü cezanın dayanağı: İdari Yaptırımlar Yönetmeliği m.12 ya da çağrı merkezi kalite kuralı. Abonenin isteği dışında numara taşıma (2020/İK-SDD/002) gibi başka maddeye dayananlar listede yok. Kararlar cezayı tutar değil oran olarak yazıyor. Kısa açıklamalar `rag/karar/demo.py` içindeki kurallardan gelir; yeni bir ihlal türü çıkarsa "konu yok" diye listelenir ve satır yazılmaz. Dava ve iptaller izlenmiyor.

**Yenilemek için:** `uv run --no-project --python 3.12 --with pymupdf python -m rag.karar.topla` (kaldığı yerden sürer; yeni kararlar için önce `rag/.karar/ham_liste.jsonl` içindeki ilk sayfaların satırları silinmeli), sonra `python -m rag.karar.demo`.

**Yayın:** Furkan onayladı (30.12). https://polimetrics.vercel.app/karar-ara/ Yalnız sayfa, `veri/kararlar.json` ve dört sayfanın menüsü main'e gitti; `rag/karar/`, testler ve dalın öteki commit'leri yerelde.

**Açık:** İş adamından gelecek fikre göre: günlük dille soru, Rekabet Kurumu kararları.

**Radar botu:** 30.12'de her gün 4 saatte bir çalışacak biçimde ayarlandı, haber kendi haftasına yazılıyor (yayında, c976d05). Aşağıdaki "pazartesi botu 0 kayıt ekledi" açığı bununla kapandı.

## 29 Aralık 2026: 53. hafta verisi yayında (f6b6f6d), karar arama fikri yoklandı

Yapılan: 53. hafta 10 kayıtla yayında. Süzgeçte "international law" artık eşleşmiyor. RAG kapalı durumdan `rag/baslat.bat` içindeki komutla açıldı, 13 saniyede hazır oldu; üç soru denendi (KVKK 7 sn, ETBİS 10 sn, haber sorusu "katalogda yok").

Açık: pazartesi botu (28.12) 0 kayıt ekledi. Sebep: Anadolu Ajansı akışı yalnız son 30 haberi, yaklaşık bir günü tutuyor; haftada bir çalışan bot geçen haftayı bulamıyor. Çözüm her gün çalıştırmak, Furkan'a soruldu. RAG haberleri bilmiyor, yalnız 143 kuralı biliyor.

Karar arama fikri (kod yok, yalnız yoklama): rekabet.gov.tr/tr/Kararlar 10.585 karar listeliyor, `?page=N` ile geziliyor, PDF `/Karar?kararId=...`; 2003, 2013 ve 2026'dan bakılan 5 kararda metin katmanı var. btk.gov.tr/kurul-kararlari 1.912 karar, robots.txt sayfaya izin veriyor. CMA (gov.uk/api/search.json?filter_format=cma_case) 2.603 dosya, JSON. AB Komisyonu dava araması bu denemede 503 döndü.

## 26 Aralık 2026: radar botu düzeltildi (yayında, dc9419e + 37a5cd0)

Yapılan: hafta ilerliyor (dünün ISO haftası; pazartesi biten haftayı toplar), sayfa başlığı ve tarihler veriden yazılıyor, genel haber akışlarına konu süzgeci, AB Konseyi için çalışan akış (.../rss/pressreleases.ashx), tarihi okunamayan haber alınmıyor. 52. hafta 15 kayıtla yayında. Yöntem sayfaları ve llms.txt de güncel haftayı gösteriyor (canlıda doğrulandı). Ana dosya, seçki ve Made in EU şeridi elle hazırlandığı için "51. hafta" etiketiyle duruyor.

Doğrulanan: testler 19/19, TR ve EN sayfa tarayıcıda 1280 ve 390 px, Actions elle tetiklendi (başarılı, 0 yeni kayıt).

Açık: KVKK ve Rekabet Kurumu RSS yayınlamıyor (haberleri basından geliyor). Gemini anahtarı yok, özetler kural tabanlı ve "Editör onayı bekleniyor" işaretli. Kritik tarih tablosu ve "5 yürürlük 1 Ocak'ta" yazısı elle yazılı, eskiyecek.

Dosyalar: scripts/crawler_bot.py, tests/test_bot.py, .github/workflows/free-radar-bot.yml.

## 26 Aralık 2026: canlıya /kurala-sor/ sayfası eklendi (yayında, 43ae4dd)

Sunuculu RAG nasıl olurdu: ölçümden 5 örnek cevap, akış, yerel/sunucu kıyası, gerekenler, bilinen hatalar. Menüde ve ana sayfa tanıtımında bağlantı var. İngilizce sayfa yok. Yalnız bu iş origin/main ye gitti; /sor ve RAG düzeltme commitleri rag/kaynakli-cevap dalında yerel duruyor. Sayfadaki 16 GB bellek tahmin, ölçülmedi.

## 26 Aralık 2026: `/sor` sayfası kolaylaştırıldı (yerel commit, push yok)

Soru kutusu ve düğme önde, örnek sorular altında, süzgeçler ve model seçimi 'Aramayı daralt' içinde. Enter gönderir, sayfa cevaba kayar, saniye sayar, kaynaklar kural adıyla görünür, parantezdeki kod metinden silinir. Tarayıcıda 1280 ve 390 px'te denendi. Canlıda `/sor` yok (404), yalnız ana sayfada tanıtım var.

## 26 Aralık 2026: anlam bozan cevaplar düzeltildi (yerel commit, push yok)

Dal: `rag/kaynakli-cevap`. `istem` artık modele `kurum` ve `kime_uygulanir` göndermiyor; kaynak kartında "İlgili kurum" ve "Haritada eşleşme şartı" olarak duruyor. 5. madde: yükümlü ve kapsam yalnız hükümden okunur.

**Doğrulanan:** testler 17/17. sinama-10, 16, 23 yeniden soruldu, üçünde de eski bozulma yok. 30 yeni 'kapsam' sorusu bir kez çalıştırıldı (`rag/olcum/sonuc-yerel-kapsam.json`): doğru kurala dayanan cevap 23/25, doğru reddetme 4/5, uydurma kod 0/30. Gösterilen cevaplar hükümle YZ tarafından karşılaştırıldı (hukukçu değil): anlam bozan görülmedi. İlk etikette 3 soru yanlışlıkla "cevapsız" yazılmıştı, sonradan düzeltildi, cevaplar yeniden üretilmedi.

**Açık:** yanlış konudan cevap sürüyor (sinama-19; kapsam-24 marka tescili, ticaret sicili anlatıyor). Kural aramada geldiği halde reddedilen 2 soru: kapsam-13 (içerik kaldırma), kapsam-15 (garanti belgesi). README'deki ölçüm tablosu eski isteme ait.

## 23 Aralık 2026: kaynaklı cevap (RAG) tamam, yalnız yerelde

Dal: `rag/kaynakli-cevap`. Proje sahibinin isteğiyle GitHub'a gönderildi. RAG yalnız yerelde çalışır; canlı sitede yalnız ana sayfadaki tanıtım bölümü ("Kurala sor", TR ve EN) var.

**Ne yapıldı:** `rag/` klasörü 143 kuralı arayıp kaynaklı cevap veriyor: CLI, `POST /sor` ve `/sor` deneme sayfası. Haritadaki eşleştirme değişmedi. README'lerde tanıtım, akış çizimi, ölçüm tablosu ve sınırlar var. `rag/baslat.bat` ile açılıyor.

- `rag/arama.py`: BAAI/bge-m3 + Chroma + BM25, sıra birleştirme. `RAG_BM25_AGIRLIK` 0,1; 16 ayar sorusuyla seçildi.
- `rag/ornek_sorular.json`: her kurala 5 günlük dil sorusu (gemma4:e4b yazdı, ölçüm sorularını görmedi). Ayar sorularında yalnız anlam aramasını 0,812'den 1,000'e çıkardı.
- `rag/cevap.py`: LangGraph akışı ara, yaz, denetle. `RAG_ESIK` 0,65.
- `rag/dogrula.py`: kod ve sayı denetimi.
- `rag/maliyet.py`: Claude çağrısı için 2 USD sınırı. Harcama 0.

**Doğrulanan (60 sınama sorusu, bir kez çalıştırıldı):** isabet@5 anlam 0,929, BM25 0,929, birleşik 0,905. Doğru kurala dayanan cevap 41/42, doğru reddetme 18/18, gösterilen uydurma kod 0/58, ortanca 13,7 sn. Satır satır sonuç: `rag/olcum/sonuc-yerel-sinama.json`. Sayfa masaüstü ve telefon genişliğinde açılıp bakıldı.

**42 cevabın kural metniyle karşılaştırması (YZ aracı yaptı, hukukçu değil):** anlamı bozan 3 (sinama-10, 16, 23), yanlış konu 1 (sinama-19). Ayar bölümünde ayar-18 de yanlış konudan cevap veriyor.

**Açık kalan:**
1. Anlam bozan cevaplar modele giden `kurum` ve `kime_uygulanir` alanlarından geliyor (`rag/cevap.py`, `istem`). Düzeltilirse sınama soruları artık görülmüş sayılır, yeni sorularla ölçülmeli.
2. Claude yolu gerçek API ile denenmedi.
3. İlk soru yavaş (ölçümde 56 sn, sayfada 94 sn), sonrakiler 12-14 sn.

**Çalıştırma:** `rag\baslat.bat` ya da `.venv\Scripts\python -m uvicorn dev_server:app --port 8788`, sonra `/sor`. Yazılı cevap için Ollama açık ve `gemma4:e4b` kurulu olmalı.
