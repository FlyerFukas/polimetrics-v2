# Polimetrics v2 — Vercel Dağıtım ve Ücretsiz Haber Botu Kılavuzu

Bu proje `polimetrics.tr` platformunun yenilenmiş kurumsal arayüzünü, deterministik regülasyon haritasını, **Vercel Fluid Compute** uyumlu `/mcp` sunucusunu ve **%100 ücretsiz** otomatik haber/mevzuat tarama botunu içerir.

## 1. 10 Dakikada Vercel'e Yükleme ve Alan Adı Bağlama

### Seçenek A — GitHub Üzerinden (Önerilen: Otomatik Ücretsiz Haber Botu Dahil)
1. Bu klasörü GitHub hesabınızda yeni bir repoya gönderin:
   ```bash
   cd "/c/Users/furka/.gemini/antigravity/scratch/polimetrics-v2"
   git init
   git add .
   git commit -m "feat: polimetrics v2 editorial terminal & vercel mcp"
   git branch -M main
   git remote add origin https://github.com/<KULLANICI_ADINIZ>/polimetrics.git
   git push -u origin main
   ```
2. **Vercel Dashboard** → **Add New Project** → GitHub reponuzu seçip **Deploy**'a basın (Framework Preset: **Other**, ekstra build ayarlarına gerek yoktur; `vercel.json` her şeyi otomatik ayarlar).
3. **Alan Adını Bağlama (`polimetrics.tr`):**
   - Vercel projenizde **Settings → Domains** menüsüne girip `polimetrics.tr` ve `www.polimetrics.tr` ekleyin.
   - Domain panelinizden (`Nic.tr` / kayıt kuruluşunuz) Vercel'in gösterdiği `A` kaydını (`76.76.21.21`) veya `CNAME` kaydını girin. SSL sertifikası birkaç dakikada otomatik aktif olur.
4. *(İsteğe Bağlı Ücretsiz AI Sınıflandırma)*: GitHub reponuzda **Settings → Secrets and variables → Actions** altına ücretsiz Google AI Studio anahtarınızı `GEMINI_API_KEY` adıyla eklerseniz, `.github/workflows/free-radar-bot.yml` günde 3 kez açık RSS kaynaklarını tarayıp Gemini ile etiketler ve otomatik commit atarak Vercel sitenizi sıfır maliyetle günceller.

### Seçenek B — Doğrudan Vercel CLI ile Tek Komutta Dağıtım
```bash
cd "/c/Users/furka/.gemini/antigravity/scratch/polimetrics-v2"
npx vercel deploy --prod
npx vercel domains add polimetrics.tr
```

## 2. Yerelde Önizleme
```powershell
cd "C:\Users\furka\.gemini\antigravity\scratch\polimetrics-v2"
python -m uvicorn dev_server:app --reload --port 8788
```
