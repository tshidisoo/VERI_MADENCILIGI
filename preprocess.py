"""
Veri ön işleme betiği.
Çalıştırma: python preprocess.py
Çıktı: data/ klasörüne movies_processed.csv ve stats.json
"""
import pandas as pd
import numpy as np
import json
import os
import sys

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
RAW_DIR = os.path.join(os.path.dirname(__file__), "..", "ml-32m")

os.makedirs(DATA_DIR, exist_ok=True)

print("MovieLens ml-32m veri seti yükleniyor...")
print("=" * 50)

# ── 1. movies.csv yükle ──────────────────────────────
print("[1/5] movies.csv yükleniyor...")
movies = pd.read_csv(os.path.join(RAW_DIR, "movies.csv"))
print(f"    Toplam film: {len(movies):,}")

# Yıl çıkar
movies["year"] = movies["title"].str.extract(r"\((\d{4})\)").astype(float)

# ── 2. ratings.csv — tam istatistikler için chunk ile oku ─
print("[2/5] ratings.csv okunuyor (büyük dosya, lütfen bekleyin)...")

total_ratings = 0
total_users = set()
movie_rating_sum = {}
movie_rating_count = {}

chunk_size = 500_000
for chunk in pd.read_csv(
    os.path.join(RAW_DIR, "ratings.csv"),
    chunksize=chunk_size,
    dtype={"userId": "int32", "movieId": "int32", "rating": "float32"},
    usecols=["userId", "movieId", "rating"],
):
    total_ratings += len(chunk)
    total_users.update(chunk["userId"].unique())

    for mid, grp in chunk.groupby("movieId")["rating"]:
        movie_rating_sum[mid] = movie_rating_sum.get(mid, 0.0) + grp.sum()
        movie_rating_count[mid] = movie_rating_count.get(mid, 0) + len(grp)

    sys.stdout.write(f"\r    İşlenen satır: {total_ratings:,}")
    sys.stdout.flush()

print(f"\n    Toplam puanlama: {total_ratings:,}")
print(f"    Toplam kullanıcı: {len(total_users):,}")

# ── 3. Film istatistiklerini birleştir ───────────────────
print("[3/5] Film istatistikleri hesaplanıyor...")

rating_df = pd.DataFrame({
    "movieId": list(movie_rating_count.keys()),
    "rating_count": list(movie_rating_count.values()),
    "rating_sum": [movie_rating_sum[k] for k in movie_rating_count],
})
rating_df["avg_rating"] = rating_df["rating_sum"] / rating_df["rating_count"]

movies = movies.merge(rating_df, on="movieId", how="left")
movies["rating_count"] = movies["rating_count"].fillna(0).astype(int)
movies["avg_rating"] = movies["avg_rating"].fillna(0.0)

# ── 4. Temizleme ve optimizasyon ────────────────────────
print("[4/5] Veri temizleme ve örnek optimizasyonu yapılıyor...")

before = len(movies)

# Türsüz veya puanlanmamış filmleri çıkar
movies = movies[movies["genres"] != "(no genres listed)"]
movies = movies[movies["rating_count"] >= 10]

after = len(movies)
print(f"    Filtreleme: {before:,} → {after:,} film (min 10 puanlama şartı)")

# En çok puanlanan 10,000 filmi al
movies = movies.nlargest(10_000, "rating_count").reset_index(drop=True)
print(f"    Örnek boyutu: {len(movies):,} film (en çok puanlanan)")

# ── 5. İstatistikleri kaydet ─────────────────────────────
print("[5/5] Sonuçlar kaydediliyor...")

top10_most_rated = (
    movies.nlargest(10, "rating_count")[["title", "genres", "avg_rating", "rating_count"]]
    .rename(columns={"rating_count": "ratingCount", "avg_rating": "avgRating"})
    .to_dict("records")
)

top10_highest_avg = (
    movies[movies["rating_count"] >= 500]
    .nlargest(10, "avg_rating")[["title", "genres", "avg_rating", "rating_count"]]
    .rename(columns={"rating_count": "ratingCount", "avg_rating": "avgRating"})
    .to_dict("records")
)

for row in top10_most_rated + top10_highest_avg:
    row["avgRating"] = round(row["avgRating"], 2)

stats = {
    "totalUsers": len(total_users),
    "totalMovies": len(pd.read_csv(os.path.join(RAW_DIR, "movies.csv"))),
    "totalRatings": total_ratings,
    "sampleMovies": len(movies),
    "top10MostRated": top10_most_rated,
    "top10HighestAvg": top10_highest_avg,
    "cleaningSteps": [
        "Türü olmayan filmler çıkarıldı ('(no genres listed)')",
        "10'dan az puanlama alan filmler kaldırıldı",
        "En çok puanlanan 10.000 film örnek olarak seçildi",
        "movies.csv ve ratings.csv, movieId üzerinden birleştirildi",
        "Ortalama puan ve puanlama sayısı her film için hesaplandı",
    ],
}

with open(os.path.join(DATA_DIR, "stats.json"), "w", encoding="utf-8") as f:
    json.dump(stats, f, ensure_ascii=False, indent=2)

movies.to_csv(os.path.join(DATA_DIR, "movies_processed.csv"), index=False)

print("=" * 50)
print("Ön işleme tamamlandı!")
print(f"  data/movies_processed.csv  — {len(movies):,} film")
print(f"  data/stats.json            — istatistikler")
