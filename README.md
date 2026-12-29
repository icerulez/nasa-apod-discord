# NASA APOD → Discord Botu

NASA'nın **Günün Astronomi Fotoğrafı'nı (APOD)** her gün yüksek çözünürlüklü dosya eki olarak Discord kanalına gönderir. Link paylaşmak yerine fotoğrafın doğrudan Discord içinde net şekilde görünmesini sağlar.

## Nasıl çalışır?

- GitHub Actions üzerinde her gün **08:00 UTC**'de *(Norveç **09:00** / Türkiye **11:00**)* otomatik çalışır.
- NASA'nın güncel `science.nasa.gov/wp-json/wp/v2/apod-basic` uç noktasından günün verisini alır (**API anahtarı gerekmez**; eski `api.nasa.gov/planetary/apod` adresi 1 Aralık 2026'da arşivlendiği için kullanılmaz).
- `hdurl` üzerinden tam çözünürlüklü görseli indirip Discord webhook'una dosya eki (`attachment`) olarak yükler.
- Görsel Discord'un **20 MB** dosya sınırını aşarsa (19 MB üstü) otomatik olarak NASA'nın yeniden boyutlandırılmış `dynamicimage` (`w=2048`) sürümüne, o da mümkün olmazsa embed bağlantısına geçer.
- Günün içeriği fotoğraf yerine video ise video bağlantısını ve açıklamasını gönderir.
- Açıklamadaki HTML etiketlerini ve gereksiz alt bağlantıları temizler; başlık, tarih ve fotoğrafçı/telif bilgisini ekler.
- Bilgisayarın açık olması gerekmez.

## Discord webhook oluşturma

1. Discord'da ilgili kanalın ayarlarına gir.
2. **Entegrasyonlar → Webhook'lar → Yeni Webhook**.
3. Kanala bir isim ver (ör. `Wall-E`) ve Webhook URL'sini kopyala.
4. Bu URL'yi kimseyle paylaşma; yalnızca GitHub Secret olarak sakla.

## GitHub kurulumu

1. Bu repoyu fork'la veya kendi **public** (ya da private) repona şu dosyaları yükle:
   - `nasa_apod.py`
   - `.github/workflows/nasa-apod.yml`
2. Repo ayarlarında **Settings → Security and quality → Secrets and variables → Actions → New repository secret**:
   - **Name:** `NASA_DISCORD_WEBHOOK`
   - **Secret:** Discord webhook URL'n
3. **Actions** sekmesine git → **NASA APOD to Discord** → **Run workflow** ile ilk testi elle çalıştır.
4. Fotoğraf birkaç saniye içinde Discord kanalına düşer.

> Not: Public repolarda GitHub Actions dakikaları sınırsızdır. Private repoda ise aylık ücretsiz 2.000 dakika hakkı fazlasıyla yeter (bu bot ayda ~30 dakika kullanır).

## Yerelde test

```powershell
py -3 -m pip install requests
$env:NASA_DISCORD_WEBHOOK="https://discord.com/api/webhooks/..."
py -3 nasa_apod.py
```

## Sınırlar / uyarılar

- Discord webhook URL'sini asla koda yazma; yalnızca GitHub Secret olarak sakla.
- GitHub Actions zamanlanmış görevleri yoğunluk durumuna göre birkaç dakika gecikebilir; bu normaldir.
- NASA'nın açıklamaları İngilizce gelir.
- Eski `NASA_API_KEY` secret'ına artık ihtiyaç yoktur.
