# Polimetrics

<p align="center">
  <img src=".github/kapak.gif" alt="Bir e-ticaret şirketi profili 143 onaylı kuralla eşleşiyor: 8 kurumdan 67 aday yükümlülük, 24 tanesi kritik" width="100%">
</p>

<p align="center"><b>Şirketine hangi Türkiye ve AB kuralları uyuyor, bu hafta ne değişti?</b></p>

<p align="center">
  <a href="https://polimetrics.vercel.app/en/"><img src="https://img.shields.io/badge/live_site-0E1B2C?style=for-the-badge" alt="Live site"></a>
  <a href="https://polimetrics.vercel.app/en/method/"><img src="https://img.shields.io/badge/MCP-read--only-C8102E?style=for-the-badge" alt="MCP server"></a>
  <a href="https://polimetrics.vercel.app/veri/index.json"><img src="https://img.shields.io/badge/open_data-JSON-D9A441?style=for-the-badge" alt="Open JSON data"></a>
</p>

<p align="center"><a href="#bir-dakikada-dene">Dene</a> · <a href="#kurala-sor-her-cümlesinin-kaynağı-olan-cevap">Kurala sor</a> · <a href="#içinde-ne-var">İçinde ne var</a> · <a href="#yapay-zekândan-kullan">Yapay zekândan kullan</a> · <a href="#kendi-kopyanı-çalıştır">Kendi kopyanı çalıştır</a> · <a href="README.md">English</a></p>

Uyum sorusu genelde aynı başlar: biri bir düzine resmi siteyi açıp okumaya oturur. Polimetrics o ilk turu yapıyor. Şirketini tarif ediyorsun, muhtemelen tabi olduğun yükümlülükleri, her birinin arkasındaki kurumu ve dayanağını listeliyor.

Orta ölçekli bir e-ticaret şirketi için sonuç **8 kurumdan 67 aday yükümlülük, 24'ü kritik**. Bunlar bir analistin onayladığı 143 kuraldan seçiliyor. Şahıs işletmesinde sayı 37'ye iniyor, tütün üreticisinde 89'a çıkıyor.

## Bir dakikada dene

[Regülasyon haritasını](https://polimetrics.vercel.app/harita/) aç, dokuz örnek şirketten birini seç ya da kendi şirketini gir, listeyi CSV olarak indir. Eşleştirme tarayıcında, düz kurallarla yapılıyor: yapay zekâ yok, şirket bilgilerin hiçbir yere gönderilmiyor.

<img src=".github/harita.png" alt="E-ticaret örneği seçili regülasyon haritası" width="100%">

## Kurala sor: her cümlesinin kaynağı olan cevap

**58 kural atfı, sıfır uydurma kaynak. Katalogda cevabı olmayan 18 sorunun 18'ine "yok" dedi. Üstelik bir dizüstünde, API'ye tek kuruş ödemeden.**

Dil modelleri hukuk sorusuna kendinden emin cevap verir, dayandığı maddeyi de bazen uydurur. Burada model ezberden değil, önüne konan kurallardan yazıyor. Önce 143 kuralın içinden ilgili olanlar bulunuyor, model yalnız onları görüyor, yazdığı her kural kodunu ve her sayıyı ayrı bir program kontrol ediyor. Kontrolden geçmeyen cevap ekrana çıkmıyor.

<img src=".github/sor.png" alt="Kurala sor ekranı: veri sızıntısı sorusuna 72 saat cevabı, altında kuralın hükmü ve 6698 sayılı Kanun dayanağı" width="100%">

> **Soru:** Müşteri verilerimiz sızdı, kaç saat içinde kime bildirmeliyim?
> **Cevap:** Kişisel veri ihlali durumunda, Kurula en geç 72 saat içinde bildirim yapılmalıdır. `kvkk-ihlal`
> **Dayanak:** 6698 sayılı Kanun m.12/5

### Perde arkası

```mermaid
flowchart LR
  S["Günlük dille soru"] --> A["Anlam araması<br/>bge-m3 + Chroma"]
  S --> K["Kelime araması<br/>BM25"]
  A --> B["En yakın 8 kural"]
  K --> B
  B -->|"yeterince yakın değil"| Y["Bu katalogda yok"]
  B --> M["Yerel model yazar<br/>gemma4:e4b"]
  M -->|"uygun kural yok"| Y
  M --> D{"Kod denetler:<br/>kaynak ve sayılar<br/>kurallarda var mı?"}
  D -->|"geçti"| C["Kaynaklı cevap"]
  D -->|"kaldı, bir kez daha"| M
```

- **Kurallar halkın dilini öğrendi.** Kanun "mevduat toplama" der, insan "para alıp kenara koyuyorum". Yerel bir model her kurala günlük dilde 5 örnek soru yazdı. 16 ayar sorusunda anlam aramasının isabeti 0,81'den 1,00'a çıktı.
- **Dayanak modelden gelmiyor.** Cevabın altındaki kanun ve madde doğrudan katalogdan yazılıyor.
- **Soru bilgisayarından çıkmıyor.** Varsayılan yolda arama da model de yerelde çalışıyor. Kendi anahtarınla Claude'u seçersen soru metni Anthropic'e gider ve ekran bunu söyler. Bu yol gerçek API ile henüz denenmedi.

### Karne

Soruları aramayı hiç çalıştırmadan önce biz yazdık. 24 soruyla ayar yaptık, sonra ayrı tuttuğumuz 60 soruyu bir kez çalıştırdık.

| 60 sınama sorusu | Sonuç |
|---|---|
| Doğru kurala dayanan cevap | **41/42** |
| Cevabı olmayan soruyu reddetme | **18/18** |
| Gösterilen uydurma kural kodu | **0/58** |
| Doğru kural ilk 5 sonuçta (anlam / BM25 / birleşik) | 0,929 / 0,929 / 0,905 |
| MRR (anlam / BM25 / birleşik) | 0,809 / 0,808 / 0,806 |
| Soru başına süre (ortanca, dizüstü, yalnız işlemci) | 13,7 sn |
| Soru başına API maliyeti | 0 |

**Karnenin zayıf notları da burada.** 42 cevabı kural metniyle tek tek karşılaştırdık: 3'ü doğru kuralı gösterip anlamını bozuyor (biri, şirketin 30 günde cevaplaması gereken başvuruyu Kurum'un işi gibi yazıyor), 1'i yanlış konudan cevap veriyor. Karşılaştırmayı hukukçu değil, geliştirmede kullanılan yapay zeka aracı yaptı. Denetim uydurma kaynağı yakalıyor, bu tür anlam hatasını yakalamıyor; bu yüzden kuralın kendi metni her cevabın altında duruyor. Birleşik arama da tek başına aramayı geçmedi, fark bir soru. Bütün sorular ve cevaplar açık: [`rag/olcum`](rag/olcum).

### Kendin dene

Canlı sitede yok, kendi bilgisayarında çalışıyor. Haritadaki eşleştirmeden ayrı bir parça: orası eskisi gibi düz kurallarla çalışıyor.

1. [Ollama](https://ollama.com) kur ve `ollama pull gemma4:e4b` çalıştır. Model olmadan yalnız ilgili kuralların listesi çıkar.
2. [uv](https://docs.astral.sh/uv/) kur ve `rag\baslat.bat` dosyasını aç (Windows). Paketler kurulur, `/sor` sayfası açılır. İlk açılış birkaç GB indirir, her açılışta ilk cevap bir iki dakika sürebilir.
3. Komut satırından `python -m rag "sorun"`, programdan `POST /sor`.

Kaynak kodu: [`rag/`](rag). Aramayı [`arama.py`](rag/arama.py), akışı [`cevap.py`](rag/cevap.py), denetimi [`dogrula.py`](rag/dogrula.py) yapıyor.

## İçinde ne var

**Haftalık radar.** Dijital piyasalar, rekabet, kişisel veri ve AB yeşil uyum alanında Türkiye ve AB'den gelen sinyaller. 2026'nın 51. haftasında 85 sinyal var: 40'ı resmi kaynaktan, 45'i basından, 64 ayrı gelişme altında toplanmış. Basın kaynaklı kayıtlar işaretli, çünkü resmi teyit sayılmazlar.

<img src=".github/radar.png" alt="14-20 Aralık 2026 haftalık radarı: 85 sinyal, 40 resmi, 45 basın" width="100%">

**Regülasyon haritası.** 143 yükümlülük şablonu. Her birinde hüküm, dayanak, kurum, öncelik ve yükümlülüğü doğuran koşullar var. En çok Ticaret Bakanlığı, Tütün ve Alkol Dairesi, BTK, Gelir İdaresi, Çalışma Bakanlığı ve KVKK'dan geliyorlar.

**Açık veri.** Hepsi düz JSON ve CORS açık, başka bir site ya da tablo doğrudan okuyabilir: [veri dizini](https://polimetrics.vercel.app/veri/index.json), [bu hafta](https://polimetrics.vercel.app/veri/hafta/2026-W51.json), [Türkçe yükümlülükler](https://polimetrics.vercel.app/veri/profil.json), [İngilizcesi](https://polimetrics.vercel.app/veri/profil.en.json).

**Haftalık bot.** Bir GitHub Action her pazartesi yedi açık RSS akışını okuyor (KVKK, Rekabet Kurumu, Avrupa Komisyonu, EDPB, AB Konseyi, Anadolu Ajansı ve Euractiv) ve yeni sinyalleri depoya işliyor. Anahtarsız çalışıyor; ücretsiz bir Gemini anahtarı eklersen kayıtları bir de etiketliyor.

## Yapay zekândan kullan

Site aynı zamanda bir MCP sunucusu: `https://polimetrics.vercel.app/mcp`. Salt okunur, giriş istemiyor. Claude, Cursor ya da başka bir MCP istemcisine ekle ve "bu hafta AB veri kurallarında ne değişti?" diye sor. Beş aracı var: veri dizini, haftalık radar (hafta, Türkiye ya da AB, resmi ya da basın filtresiyle), yükümlülük şablonları, örnek profiller ve eşleştirme kuralı. Sunucu şirket profilini hiç almıyor; eşleştirmeyi istemcin, sitedeki kuralın aynısıyla yapıyor.

Dil modelleri için ayrıca [llms.txt](https://polimetrics.vercel.app/llms.txt) var.

## Kendi kopyanı çalıştır

Statik bir site ve tek bir sunucusuz fonksiyon; Vercel'in ücretsiz planında çalışıyor.

1. Depoyu çatalla ve Vercel'e aktar. Framework: Other. Gerisini `vercel.json` ayarlıyor.
2. İsteğe bağlı: ücretsiz bir Google AI Studio anahtarını `GEMINI_API_KEY` adıyla depo sırrı olarak ekle. Eklemezsen bot kural tabanlı etiketlemeyle devam eder.
3. Yerelde önizleme: `pip install fastapi uvicorn`, ardından `python -m uvicorn dev_server:app --port 8788`. `/mcp` dahil Vercel yönlendirmelerini aynen taklit ediyor.

## Sınırlar

Liste adaydır, hukuki görüş değildir. Bir şey yapmadan önce her maddeyi avukatınla ya da ilgili kurumla doğrula. Katalog Türk hukukunu kapsıyor; AB maddeleri yalnız radarda yer alıyor.

---

Yapan: [Furkan Akduman](https://flyerfukas.github.io/tr/). Kendi işini denetleyen yapay zekâ sistemleri kuruyorum. [Diğer projeler](https://github.com/FlyerFukas) · [LinkedIn](https://www.linkedin.com/in/furkanakduman/)
