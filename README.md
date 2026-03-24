# recognize_image_text

Görüntülerden metin çıkaran yüksek doğruluklu, çok dilli OCR API'si. Üç farklı motor desteklenir: EasyOCR, Google Cloud Vision ve Claude Vision.

## Motorlar

| Motor | Endpoint | Dil Desteği | Ücret | Notlar |
|-------|----------|-------------|-------|--------|
| EasyOCR | `POST /ocr/easyocr` | 80+ dil | Ücretsiz | API key gerektirmez |
| Google Cloud Vision | `POST /ocr/google` | 100+ dil | $1.50/1000 istek | Dil otomatik algılanır |
| Claude Vision | `POST /ocr/claude` | Tüm diller | ~$0.01–0.03/istek | Karmaşık layout ve el yazısı için ideal |

---

## Kurulum (Lokal)

### Gereksinimler

- Python 3.9+

### Adımlar

```bash
# Repo'yu klonla
git clone <repo-url>
cd recognize_image_text

# Sanal ortam oluştur ve aktif et
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Bağımlılıkları yükle
pip install -r requirements.txt

# .env dosyasını oluştur
cp .env.example .env
# .env dosyasını düzenleyip API key'lerini gir
```

### .env Dosyası

```env
# Zorunlu — API'yi korumak için kendi gizli anahtarın
API_KEY=gizli-bir-anahtar

# /ocr/claude için zorunlu
ANTHROPIC_API_KEY=sk-ant-...

# /ocr/google için zorunlu
# Railway / production: service account JSON içeriğini tek satır olarak yapıştır
GOOGLE_CREDENTIALS_JSON={"type":"service_account","project_id":"..."}

# Lokal: JSON dosyasının yolu
# GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json
```

### Sunucuyu Başlat

```bash
uvicorn app:app --reload
```

Sunucu `http://localhost:8000` adresinde çalışır.

---

## API Kullanımı

### Authentication

Tüm OCR endpoint'leri `x-api-key` header'ı gerektirir.

### Request Body

```json
{
  "image_base64": "<base64 string veya data URL>",
  "languages": ["tr", "en"]
}
```

> `languages` alanı yalnızca `/ocr/easyocr` için kullanılır. Diğer motorlar dili otomatik algılar.

### Response

```json
{
  "data": {
    "text": "resimdeki metin..."
  }
}
```

---

### `POST /ocr/easyocr`

Open source motor. API key gerektirmez, 80+ dil destekler.

```bash
curl -X POST http://localhost:8000/ocr/easyocr \
  -H "x-api-key: gizli-bir-anahtar" \
  -H "Content-Type: application/json" \
  -d '{
    "image_base64": "iVBORw0KGgo...",
    "languages": ["tr", "en"]
  }'
```

---

### `POST /ocr/google`

Google Cloud Vision API. En yüksek doğruluk, dil otomatik algılanır.

```bash
curl -X POST http://localhost:8000/ocr/google \
  -H "x-api-key: gizli-bir-anahtar" \
  -H "Content-Type: application/json" \
  -d '{"image_base64": "iVBORw0KGgo..."}'
```

**Gereksinim:** `GOOGLE_CREDENTIALS_JSON` veya `GOOGLE_APPLICATION_CREDENTIALS` env variable.

---

### `POST /ocr/claude`

Claude Vision API. Karmaşık layout, tablo, el yazısı ve karma dil içeren görseller için idealdir.

Data URL formatı da kabul edilir:

```bash
curl -X POST http://localhost:8000/ocr/claude \
  -H "x-api-key: gizli-bir-anahtar" \
  -H "Content-Type: application/json" \
  -d '{"image_base64": "data:image/png;base64,iVBORw0KGgo..."}'
```

**Gereksinim:** `ANTHROPIC_API_KEY` env variable.

---

### `GET /health`

Sunucu sağlık kontrolü.

```bash
curl http://localhost:8000/health
# {"status": "ok"}
```

---

## Railway'e Deploy

1. Railway'de yeni proje oluştur, GitHub repo'nu bağla
2. **Variables** bölümünden şu env variable'ları ekle:

```
API_KEY=gizli-bir-anahtar
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_CREDENTIALS_JSON={"type":"service_account",...}
```

> `GOOGLE_CREDENTIALS_JSON` için service account JSON dosyasını açıp içeriğini tek satır olarak yapıştır.

Railway `railway.toml` ve `Dockerfile`'ı otomatik algılar ve deploy eder.

---

## Desteklenen Görsel Formatları

`PNG`, `JPEG`, `WebP`, `GIF`
