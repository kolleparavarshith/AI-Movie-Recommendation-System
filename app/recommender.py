import pickle

# ==========================
# LOAD MODEL
# ==========================

movies = pickle.load(
    open("models/movies.pkl", "rb")
)

similarity = pickle.load(
    open("models/similarity.pkl", "rb")
)

# ==========================
# HYBRID RECOMMENDER
# ==========================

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
            .str.contains(
                movie_name,
                na=False
            )
        ]

    if matches.empty:
        return []

    index = matches.index[0]

    similarity_scores = similarity[index]

    recommendations = []

    for i, score in enumerate(similarity_scores):

        if i == index:
            continue

        if genre != "All":

            genres = str(
                movies.iloc[i]["genres"]
            ).split("|")

            if genre not in genres:
                continue

        rating = float(
            movies.iloc[i]["avg_rating"]
        )

        votes = float(
            movies.iloc[i]["vote_count"]
        )

        popularity = min(
            votes / 500,
            1
        )

        hybrid_score = (

            score * 0.60 +

            (rating / 5) * 0.30 +

            popularity * 0.10

        )

        recommendations.append({

            "title": movies.iloc[i]["title"],

            "tmdbId": int(
                movies.iloc[i]["tmdbId"]
            ),

            "rating": rating,

            "votes": votes,

            "score": hybrid_score

        })

    # ==========================
    # SORTING
    # ==========================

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


# ==========================
# TEST
# ==========================

if __name__ == "__main__":

    movie = input("Movie : ")

    genre = input(
        "Genre (All/Action/Comedy...) : "
    )

    sort_by = input(
        "Sort (Hybrid Score/Rating/Popularity) : "
    )

    result = recommend(

        movie_name=movie,

        top_n=10,

        genre=genre,

        sort_by=sort_by

    )

    print()

    for i, m in enumerate(result, start=1):

        print(

            f"{i}.",

            m["title"],

            f"⭐ {m['rating']:.2f}",

            f"Votes={int(m['votes'])}",

            f"Score={m['score']:.3f}"

        )