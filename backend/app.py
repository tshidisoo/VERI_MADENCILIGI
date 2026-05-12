"""
Film Öneri Sistemi — Flask API
Çalıştırma: python backend/app.py
"""
import os, json
import numpy as np
import pandas as pd
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import MultiLabelBinarizer, MinMaxScaler

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="")
CORS(app)

# ── Global state ─────────────────────────────────────────
movies_df: pd.DataFrame = None
stats_cache: dict = None
knn_model: NearestNeighbors = None
feature_matrix: np.ndarray = None
mlb: MultiLabelBinarizer = None
scaler: MinMaxScaler = None
all_genres: list = None


def load_data():
    global movies_df, stats_cache, knn_model, feature_matrix, mlb, scaler, all_genres

    processed = os.path.join(DATA_DIR, "movies_processed.csv")
    stats_file = os.path.join(DATA_DIR, "stats.json")

    if not os.path.exists(processed):
        raise FileNotFoundError(
            "data/movies_processed.csv bulunamadı. Önce preprocess.py çalıştırın."
        )

    print("Veriler yükleniyor...")
    movies_df = pd.read_csv(processed)
    movies_df["year"] = pd.to_numeric(movies_df["year"], errors="coerce")
    movies_df["genres"] = movies_df["genres"].fillna("(no genres listed)")
    movies_df = movies_df.reset_index(drop=True)

    with open(stats_file, encoding="utf-8") as f:
        stats_cache = json.load(f)

    # Tüm türleri topla
    genre_set = set()
    for g in movies_df["genres"]:
        genre_set.update(g.split("|"))
    genre_set.discard("(no genres listed)")
    all_genres = sorted(genre_set)

    _build_knn()
    print(f"Hazır — {len(movies_df):,} film yüklendi.")


def _build_knn():
    global knn_model, feature_matrix, mlb, scaler

    genres_list = movies_df["genres"].str.split("|").tolist()

    mlb = MultiLabelBinarizer()
    genre_features = mlb.fit_transform(genres_list).astype(np.float32)

    numeric = movies_df[["avg_rating", "year", "rating_count"]].fillna(0).values.astype(np.float32)
    scaler = MinMaxScaler()
    numeric_scaled = scaler.fit_transform(numeric)

    # Ağırlıklar: türler daha önemli
    feature_matrix = np.hstack([genre_features * 2.0, numeric_scaled])

    knn_model = NearestNeighbors(n_neighbors=50, metric="cosine", algorithm="brute")
    knn_model.fit(feature_matrix)


# ── Rotalar ─────────────────────────────────────────────

@app.route("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/<path:path>")
def static_files(path):
    return send_from_directory(FRONTEND_DIR, path)


@app.route("/api/stats")
def get_stats():
    return jsonify(stats_cache)


@app.route("/api/genres")
def get_genres():
    return jsonify(all_genres)


@app.route("/api/recommend", methods=["POST"])
def recommend():
    body = request.get_json(force=True)

    selected_genres = body.get("genres", [])
    min_rating = float(body.get("minRating", 0))
    min_year = int(body.get("minYear", 1900))
    max_year = int(body.get("maxYear", 2030))
    n = max(1, min(int(body.get("count", 10)), 50))

    # ── Filtrele ──────────────────────────────────────────
    mask = pd.Series([True] * len(movies_df))

    if selected_genres:
        mask &= movies_df["genres"].apply(
            lambda g: any(genre in g.split("|") for genre in selected_genres)
        )

    if min_rating > 0:
        mask &= movies_df["avg_rating"] >= min_rating

    mask &= movies_df["year"].between(min_year, max_year, inclusive="both") | movies_df["year"].isna()

    filtered = movies_df[mask]
    filtered_indices = filtered.index.tolist()

    if len(filtered) == 0:
        return jsonify(
            recommendations=[],
            algorithm="KNN (K-En Yakın Komşu)",
            totalFiltered=0,
            message="Seçilen kriterlere uygun film bulunamadı. Lütfen filtreleri genişletin.",
        )

    # ── KNN sorgu vektörü ─────────────────────────────────
    if selected_genres:
        genre_query = mlb.transform([selected_genres]).astype(np.float32) * 2.0
    else:
        genre_query = np.zeros((1, len(mlb.classes_)), dtype=np.float32)

    # Yıl ve puan tercihlerini vektörleştir
    mid_year = (min_year + max_year) / 2
    numeric_query = scaler.transform([[min_rating if min_rating > 0 else 3.5, mid_year, 5000]])
    query = np.hstack([genre_query, numeric_query])

    # ── KNN arama ─────────────────────────────────────────
    n_search = min(n * 4, len(filtered))
    local_features = feature_matrix[filtered_indices]

    local_knn = NearestNeighbors(n_neighbors=n_search, metric="cosine", algorithm="brute")
    local_knn.fit(local_features)
    distances, local_idx = local_knn.kneighbors(query)

    original_indices = [filtered_indices[i] for i in local_idx[0]]
    result = movies_df.iloc[original_indices].head(n)

    recommendations = [
        {
            "movieId": int(r["movieId"]),
            "title": r["title"],
            "genres": r["genres"],
            "avgRating": round(float(r["avg_rating"]), 2),
            "year": int(r["year"]) if not pd.isna(r["year"]) else None,
            "ratingCount": int(r["rating_count"]),
            "reason": _reason(r, selected_genres),
        }
        for _, r in result.iterrows()
    ]

    return jsonify(
        recommendations=recommendations,
        algorithm="KNN (K-En Yakın Komşu)",
        k=n_search,
        totalFiltered=len(filtered),
        message=f"{len(filtered):,} film arasından {len(recommendations)} öneri üretildi",
    )


def _reason(row, genres):
    parts = []
    if genres:
        matched = [g for g in genres if g in row["genres"].split("|")]
        if matched:
            parts.append(f"Tür: {', '.join(matched)}")
    parts.append(f"Ortalama puan: {row['avg_rating']:.1f}")
    return " | ".join(parts)


if __name__ == "__main__":
    load_data()
    app.run(debug=False, port=5000, host="0.0.0.0")
