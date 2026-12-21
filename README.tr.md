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

<p align="center"><a href="#bir-dakikada-dene">Dene</a> · <a href="#içinde-ne-var">İçinde ne var</a> · <a href="#yapay-zekândan-kullan">Yapay zekândan kullan</a> · <a href="#kendi-kopyanı-çalıştır">Kendi kopyanı çalıştır</a> · <a href="README.md">English</a></p>

Uyum sorusu genelde aynı başlar: biri bir düzine resmi siteyi açıp okumaya oturur. Polimetrics o ilk turu yapıyor. Şirketini tarif ediyorsun, muhtemelen tabi olduğun yükümlülükleri, her birinin arkasındaki kurumu ve dayanağını listeliyor.

Orta ölçekli bir e-ticaret şirketi için sonuç **8 kurumdan 67 aday yükümlülük, 24'ü kritik**. Bunlar bir analistin onayladığı 143 kuraldan seçiliyor. Şahıs işletmesinde sayı 37'ye iniyor, tütün üreticisinde 89'a çıkıyor.

## Bir dakikada dene

[Regülasyon haritasını](https://polimetrics.vercel.app/harita/) aç, dokuz örnek şirketten birini seç ya da kendi şirketini gir, listeyi CSV olarak indir. Eşleştirme tarayıcında, düz kurallarla yapılıyor: yapay zekâ yok, şirket bilgilerin hiçbir yere gönderilmiyor.

<img src=".github/harita.png" alt="E-ticaret örneği seçili regülasyon haritası" width="100%">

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
