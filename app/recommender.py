import pickle
import pandas as pd

# ==========================================
# LOAD MODELS
# ==========================================

with open("models/movies.pkl", "rb") as f:
    movies = pickle.load(f)

with open("models/similarity.pkl", "rb") as f:
    similarity = pickle.load(f)

# ==========================================
# RECOMMENDER
# ==========================================

def recommend(
    movie_name,
    top_n=10,
    genre="All",
    sort_by="Hybrid Score"
):

    movie_name = movie_name.strip().lower()

    matches = movies[
        movies["title"].str.lower() == movie_name
    ]

    if matches.empty:

        matches = movies[
            movies["title"]
            .str.lower()
            .str.contains(movie_name, na=False)
        ]

    if matches.empty:
        return []

    index = matches.index[0]

    similarity_scores = similarity[index]

    recommendations = []

    for i, score in enumerate(similarity_scores):

        if i == index:
            continue

        movie = movies.iloc[i]

        # -------------------------
        # Genre Filter
        # -------------------------

        if genre != "All":

            genres = str(
                movie.get("genres", "")
            ).split("|")

            if genre not in genres:
                continue

        rating = float(
            movie.get("avg_rating", 0)
        )

        votes = float(
            movie.get("vote_count", 0)
        )

        popularity = min(votes / 500, 1)

        hybrid_score = (
            score * 0.60
            + (rating / 5) * 0.30
            + popularity * 0.10
        )

        recommendations.append({

            "title": movie["title"],

            "tmdbId": int(
                movie.get("tmdbId", 0)
            ),

            "rating": rating,

            "votes": votes,

            "genres": movie.get(
                "genres",
                ""
            ),

            "score": hybrid_score

        })

    # -------------------------
    # SORTING
    # -------------------------

    if sort_by == "Rating":

        recommendations.sort(
            key=lambda x: x["rating"],
            reverse=True
        )

    elif sort_by == "Popularity":

        recommendations.sort(
            key=lambda x: x["votes"],
            reverse=True
        )

    else:

        recommendations.sort(
            key=lambda x: x["score"],
            reverse=True
        )

    return recommendations[:top_n]


# ==========================================
# TEST
# ==========================================

if __name__ == "__main__":

    movie = input("Enter Movie Name: ")

    results = recommend(movie)

    print("\nRecommendations\n")

    if len(results) == 0:

        print("No movies found.")

    else:

        for i, m in enumerate(results, start=1):

            print(
                f"{i}. {m['title']} | ⭐ {m['rating']:.2f} | Score: {m['score']:.3f}"
            )