# Film Öneri Sistemi — Veri Madenciliği Dönem Projesi

**Öğrenci:** Tshidiso Mduduzi DUBE — 22670708031  
**Veri Seti:** MovieLens ml-32m (32 milyon puanlama)  
**Algoritma:** KNN (K-En Yakın Komşu)  
**Teknolojiler:** Python 3.12 · Flask · React 18 · scikit-learn · pandas

## Kurulum ve Çalıştırma

### Gereksinimler
- Python 3.12 (python312b klasörü repo ile birlikte gelir)
- ml-32m veri seti (`../ml-32m/` konumunda olmalı)

### 1. Veri ön işleme (bir kez çalıştır)
```
python preprocess.py
```
Bu adım `data/movies_processed.csv` ve `data/stats.json` dosyalarını oluşturur.

### 2. Uygulamayı başlat
```
run.bat
```
Tarayıcıda [http://localhost:5000](http://localhost:5000) adresini açın.

## Proje Yapısı

```
VERI_MADENCILIGI/
├── backend/
│   └── app.py          # Flask REST API + KNN modeli
├── frontend/
│   └── index.html      # React (CDN) tek sayfa uygulaması
├── data/
│   ├── movies_processed.csv   # 10.000 film (ön işlenmiş)
│   └── stats.json             # Veri seti istatistikleri
├── preprocess.py       # Veri temizleme ve örneklem scripti
├── run.bat             # Uygulamayı başlatma betiği
└── README.md
```

## API Uç Noktaları

| Yöntem | URL | Açıklama |
|--------|-----|---------|
| GET | `/api/stats` | Veri seti istatistikleri |
| GET | `/api/genres` | Tüm film türleri |
| POST | `/api/recommend` | KNN film önerileri |

### Öneri İsteği Örneği
```json
POST /api/recommend
{
  "genres": ["Action", "Drama"],
  "minRating": 4.0,
  "minYear": 2000,
  "maxYear": 2023,
  "count": 10
}
```

## Web Arayüzü Sayfaları

1. **Ana Sayfa** — Proje bilgileri, sistem açıklaması, teknolojiler
2. **Veri Seti Analizi** — İstatistikler, top-10 listeler, temizleme adımları  
3. **Film Öneri Ekranı** — KNN tabanlı kişiselleştirilmiş öneri formu
