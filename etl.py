# Movie Data Pipeline (MovieLens + OMDb + MySQL)

import os
import time
import json
import re
from pathlib import Path
import pandas as pd
import requests
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# 1) MySQL DATABASE SETTINGS

USERNAME = "root"
PASSWORD = ""
HOST = "localhost"
DATABASE = "moviesdb"

OMDB_SAMPLE_SIZE = 200
CACHE_FILE = "omdb_cache.json"

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"

# Load OMDb API key from .env file
load_dotenv(BASE / ".env")
API_KEY = os.getenv("OMDB_API_KEY", "").strip()

# MySQL connection
engine = create_engine(
    f"mysql+mysqlconnector://{USERNAME}:{PASSWORD}@{HOST}/{DATABASE}",
    future=True
)

# 2) HELPER FUNCTIONS 
def extract_year_from_title(title):
    match = re.search(r"\((\d{4})\)", str(title))
    return int(match.group(1)) if match else None

def clean_title(title):
    return re.sub(r"\s*\(\d{4}\)\s*$", "", str(title)).strip()

def to_decade(year):
    try:
        return f"{(int(year) // 10) * 10}s"
    except:
        return None

def load_cache(path):
    if path.exists():
        try:
            return json.loads(path.read_text("utf-8"))
        except:
            pass
    return {}

def save_cache(path, data):
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")

def cache_key(title, year):
    return f"{title.lower()}::{year}"

def fetch_omdb(title, year):
    if not API_KEY:
        return {}
    url = "http://www.omdbapi.com/"
    if year:
        params = {"t": title, "y": str(year), "apikey": API_KEY}
        result = requests.get(url, params=params).json()
        if result.get("Response") == "True":
            return result

    params = {"t": title, "apikey": API_KEY}
    result = requests.get(url, params=params).json()
    if result.get("Response") == "True":
        return result
    return {}

# 3) EXTRACT STEP: READ MOVIELENS CSV

def extract():
    movies = pd.read_csv(DATA / "movies.csv")
    ratings = pd.read_csv(DATA / "ratings.csv")
    print(f"→ Loaded {len(movies)} movies | {len(ratings)} ratings")
    return movies, ratings

# 4) TRANSFORM + ENRICH STEP

def transform_and_enrich(movies_raw, ratings_raw):
    print("→ Transforming data…")

    movies = movies_raw.copy()
    ratings = ratings_raw.copy()
    movies["year"] = movies["title"].apply(extract_year_from_title)
    movies["clean_title"] = movies["title"].apply(clean_title)
    movies["decade"] = movies["year"].apply(to_decade)

    ratings["timestamp"] = pd.to_datetime(
        ratings["timestamp"], unit="s"
    ).dt.strftime("%Y-%m-%d %H:%M:%S")

    cache_path = BASE / CACHE_FILE
    cache = load_cache(cache_path)

    subset = movies.head(OMDB_SAMPLE_SIZE)
    print(f"→ Calling OMDb for {len(subset)} movies…")

    enriched = []

    for _, row in subset.iterrows():
        key = cache_key(row["clean_title"], row["year"])

        if key in cache:
            omdb = cache[key]
        else:
            omdb = fetch_omdb(row["clean_title"], row["year"])
            cache[key] = omdb

        imdb_raw = omdb.get("imdbRating")
        imdb_rating = float(imdb_raw) if imdb_raw and imdb_raw != "N/A" else None

        enriched.append({
            "movie_id": int(row["movieId"]),
            "title": row["title"],
            "year": row["year"],
            "genres": row["genres"],
            "decade": row["decade"],
            "director": omdb.get("Director"),
            "plot": omdb.get("Plot"),
            "box_office": omdb.get("BoxOffice"),
            "imdb_rating": imdb_rating
        })

    # Save cache file
    save_cache(cache_path, cache)

    # Create DataFrame
    movies_df = pd.DataFrame(enriched)

    # Split genres into rows
    movie_genres_df = (
        movies_df.assign(genres=movies_df["genres"].str.split("|"))
        .explode("genres")
        .rename(columns={"genres": "genre"})
        [["movie_id", "genre"]]
    )

    # Ratings ready
    ratings_df = ratings.rename(columns={"movieId": "movie_id", "userId": "user_id"})
    return movies_df, ratings_df, movie_genres_df

# 5) LOAD STEP → MYSQL
def load_sql_schema():
    schema = (BASE / "schema.sql").read_text("utf-8")
    with engine.begin() as conn:
        for stmt in schema.split(";"):
            if stmt.strip():
                conn.execute(text(stmt))

def load_to_mysql(movies_df, ratings_df, genres_df):
    movies_df.to_sql("movies", engine, if_exists="replace", index=False)
    ratings_df.to_sql("ratings", engine, if_exists="replace", index=False)
    genres_df.to_sql("movie_genres", engine, if_exists="replace", index=False)

# 6) MAIN FUNCTION

def main():
    start_time = time.time()

    print("====================================")
    print("         MOVIE ETL PIPELINE")
    print("====================================")
    print("=== ETL START ===\n")

    # Step 1: Extract
    movies, ratings = extract()
    print(f"✔ Movies loaded:  {len(movies):,}")
    print(f"✔ Ratings loaded: {len(ratings):,}")
    print("\n------------------------------------\n")

    # Step 2: Transform + Enrich
    movies_df, ratings_df, genres_df = transform_and_enrich(movies, ratings)
    print(f"✔ Enriched movies:      {len(movies_df):,}")
    print(f"✔ Normalized genres:    {len(genres_df):,}")
    print(f"✔ Cleaned ratings rows: {len(ratings_df):,}")

    # Step 3: Test MySQL connection
    print("→ Connecting to MySQL...")
    try:
        with engine.connect() as conn:
            print("✔ MySQL Connection Successful")
    except:
        print("❌ MySQL Connection Failed!")
        return

    print("\n→ Creating SQL schema…")
    load_sql_schema()
    print("✔ Tables created (if not existed)")

    print("\n→ Loading data into MySQL…")
    load_to_mysql(movies_df, ratings_df, genres_df)
    print("✔ Movies table loaded")
    print("✔ Ratings table loaded")
    print("✔ Genres table loaded")

     # Step 4: Total execution time
    total_time = time.time() - start_time
    print(f"\n⏳ Total ETL Time: {total_time:.2f} seconds")

    print("\n✅ ETL Completed Successfully!")
    print("=== ETL END ===")
    print("====================================")

if __name__ == "__main__":
    main()


