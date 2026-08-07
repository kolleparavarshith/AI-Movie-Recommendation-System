import pickle
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ==========================================
# LOAD DATASETS
# ==========================================

movies = pd.read_csv("data/movies.csv")

ratings = pd.read_csv("data/ratings.csv")

links = pd.read_csv("data/links.csv")

tags = pd.read_csv("data/tags.csv")

print("Datasets Loaded Successfully")

# ==========================================
# CLEAN MOVIES
# ==========================================

movies = movies.drop_duplicates()

movies["genres"] = (

    movies["genres"]

    .fillna("")

    .str.lower()

    .str.replace("|", " ", regex=False)

)

movies["title"] = (

    movies["title"]

    .fillna("")

    .str.strip()

)

# ==========================================
# CLEAN TAGS
# ==========================================

tags = tags.dropna()

tags["tag"] = (

    tags["tag"]

    .astype(str)

    .str.lower()

)

# ==========================================
# MERGE TAGS
# ==========================================

movie_tags = (

    tags

    .groupby("movieId")["tag"]

    .apply(lambda x: " ".join(x))

    .reset_index()

)

movies = movies.merge(

    movie_tags,

    on="movieId",

    how="left"

)

movies["tag"] = movies["tag"].fillna("")

# ==========================================
# AVERAGE RATING
# ==========================================

rating_stats = (

    ratings

    .groupby("movieId")

    .agg(

        avg_rating=("rating", "mean"),

        vote_count=("rating", "count")

    )

    .reset_index()

)

movies = movies.merge(

    rating_stats,

    on="movieId",

    how="left"

)

movies["avg_rating"] = (

    movies["avg_rating"]

    .fillna(0)

)

movies["vote_count"] = (

    movies["vote_count"]

    .fillna(0)

)

# ==========================================
# TMDB IDS
# ==========================================

links = links[

    ["movieId", "tmdbId"]

]

movies = movies.merge(

    links,

    on="movieId",

    how="left"

)

movies["tmdbId"] = (

    movies["tmdbId"]

    .fillna(0)

    .astype(int)

)

# ==========================================
# FEATURE ENGINEERING
# ==========================================

movies["combined_features"] = (

    movies["genres"]

    + " "

    + movies["tag"]

)

movies["combined_features"] = (

    movies["combined_features"]

    .str.lower()

    .str.strip()

)

print()

print("Movies Shape :", movies.shape)

print("Feature Engineering Complete")
# ==========================================
# TF-IDF VECTORIZATION
# ==========================================

print()

print("Creating TF-IDF Matrix...")

tfidf = TfidfVectorizer(

    stop_words="english",

    max_features=5000

)

tfidf_matrix = tfidf.fit_transform(

    movies["combined_features"]

)

print("TF-IDF Shape :", tfidf_matrix.shape)

# ==========================================
# COSINE SIMILARITY
# ==========================================

print()

print("Calculating Similarity Matrix...")

similarity = cosine_similarity(

    tfidf_matrix,

    tfidf_matrix

)

print("Similarity Shape :", similarity.shape)

# ==========================================
# SAVE MODELS
# ==========================================

print()

print("Saving Models...")

pickle.dump(

    movies,

    open(

        "models/movies.pkl",

        "wb"

    )

)

pickle.dump(

    similarity,

    open(

        "models/similarity.pkl",

        "wb"

    )

)

print()

print("=" * 50)

print("MODELS CREATED SUCCESSFULLY")

print("=" * 50)

print()

print("movies.pkl")

print("similarity.pkl")

print()

print("Total Movies :", len(movies))

print("Done!")

# ==========================================
# SAMPLE OUTPUT
# ==========================================

print()

print("Sample Movies")

print(

    movies[

        [

            "title",

            "genres",

            "avg_rating",

            "vote_count",

            "tmdbId"

        ]

    ].head()

)