import streamlit as st
import pickle
import requests
import os
from dotenv import load_dotenv
from recommender import recommend

# ==========================================
# CONFIG
# ==========================================

load_dotenv()

API_KEY = os.getenv("TMDB_API_KEY")

if not API_KEY:
    st.error("❌ TMDB API Key not found!")
    st.info("Create a .env file and add:\n\nTMDB_API_KEY=YOUR_API_KEY")
    st.stop()

# Load movie dataset
with open("models/movies.pkl", "rb") as f:
    movies = pickle.load(f)

st.set_page_config(
    page_title="AI Movie Recommendation System",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# SESSION STATE
# ==========================================

if "favorites" not in st.session_state:
    st.session_state.favorites = []

# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.main{
    background-color:#0E1117;
}

.block-container{
    padding-top:2rem;
}

h1{
    text-align:center;
    color:#FFFFFF;
}

.movie-card{
    background:#1f2937;
    padding:15px;
    border-radius:15px;
    box-shadow:0px 0px 8px rgba(0,0,0,0.3);
    transition:0.3s;
}

.movie-card:hover{
    transform:scale(1.02);
}

div.stButton > button{
    width:100%;
    border-radius:8px;
}

</style>
""", unsafe_allow_html=True)
# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("❤️ Favorite Movies")

favorite_count = len(st.session_state.favorites)

st.sidebar.markdown(f"**Total Favorites:** {favorite_count}")

st.sidebar.divider()

if favorite_count == 0:
    st.sidebar.info("No favorite movies yet.")
else:
    for i, movie in enumerate(st.session_state.favorites):

        col1, col2 = st.sidebar.columns([5, 1])

        with col1:
            st.write(f"🎬 {movie}")

        with col2:
            if st.button("❌", key=f"remove_{i}"):
                st.session_state.favorites.remove(movie)
                st.rerun()

    st.sidebar.divider()

    if st.sidebar.button("🗑️ Clear Favorites", use_container_width=True):
        st.session_state.favorites = []
        st.success("Favorites cleared!")
        st.rerun()
# ==========================================
# TMDB API
# ==========================================

@st.cache_data(show_spinner=False)
def fetch_movie(tmdb_id):
    """
    Fetch movie details from TMDB API.
    """

    if tmdb_id == 0:
        return None

    url = f"https://api.themoviedb.org/3/movie/{tmdb_id}"

    params = {
        "api_key": API_KEY
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=10
        )

        response.raise_for_status()

        movie = response.json()

        poster = None

        if movie.get("poster_path"):
            poster = (
                "https://image.tmdb.org/t/p/w500"
                + movie["poster_path"]
            )

        genres = [
            genre["name"]
            for genre in movie.get("genres", [])
        ]

        return {
            "title": movie.get("title", "Unknown"),
            "poster": poster,
            "rating": movie.get("vote_average", 0.0),
            "release": movie.get("release_date", "N/A"),
            "overview": movie.get(
                "overview",
                "Overview not available."
            ),
            "genres": genres,
            "runtime": movie.get("runtime", 0),
            "language": movie.get(
                "original_language",
                "N/A"
            ).upper(),
            "popularity": movie.get("popularity", 0),
            "votes": movie.get("vote_count", 0)
        }

    except requests.exceptions.RequestException:
        return None

    except Exception:
        return None
# ==========================================
# HEADER
# ==========================================

st.title("🎬 AI Movie Recommendation System")

st.caption(
    "Hybrid Movie Recommendation using Machine Learning + TMDB API"
)

st.markdown("---")

# Create four columns
col1, col2, col3, col4 = st.columns([3, 2, 1, 2])

# ------------------------------------------
# Search Movie
# ------------------------------------------

with col1:

    search = st.text_input(
        "🔍 Search Movie",
        placeholder="Type a movie name..."
    )

    movie_list = sorted(movies["title"].tolist())

    if search.strip():

        filtered_movies = [
            movie
            for movie in movie_list
            if search.lower() in movie.lower()
        ]

        if len(filtered_movies) == 0:
            st.warning("No movie found.")
            st.stop()

    else:
        filtered_movies = movie_list

    selected_movie = st.selectbox(
        "Select Movie",
        filtered_movies
    )

# ------------------------------------------
# Genre Filter
# ------------------------------------------

with col2:

    genre_list = sorted(
        {
            genre.strip()
            for value in movies["genres"].dropna()
            for genre in str(value).split("|")
        }
    )

    selected_genre = st.selectbox(
        "🎭 Genre",
        ["All"] + genre_list
    )

# ------------------------------------------
# Number of Recommendations
# ------------------------------------------

with col3:

    total = st.slider(
        "🎯 Results",
        min_value=5,
        max_value=20,
        value=10,
        step=1
    )

# ------------------------------------------
# Sort Options
# ------------------------------------------

with col4:

    sort_option = st.selectbox(
        "📊 Sort By",
        [
            "Hybrid Score",
            "Rating",
            "Popularity"
        ]
    )

st.markdown("---")

# Recommend Button
recommend_clicked = st.button(
    "🎬 Recommend Movies",
    use_container_width=True
)
# ==========================================
# RECOMMENDATIONS
# ==========================================

if recommend_clicked:

    with st.spinner("🎬 Finding the best recommendations for you..."):

        recommendations = recommend(
            selected_movie,
            total,
            selected_genre,
            sort_option
        )

    if len(recommendations) == 0:

        st.error("No recommendations found.")

    else:

        st.markdown("## 🍿 Recommended Movies")
        st.markdown("---")

        for row in range(0, len(recommendations), 5):

            cols = st.columns(5)

            current_movies = recommendations[row:row + 5]

            for col, rec in zip(cols, current_movies):

                movie_row = movies[movies["title"] == rec["title"]]

                if len(movie_row) > 0:
                    tmdb_id = int(movie_row.iloc[0]["tmdbId"])
                else:
                    tmdb_id = 0

                details = fetch_movie(tmdb_id)

                if details is None:

                    details = {
                        "title": rec["title"],
                        "poster": None,
                        "rating": rec.get("rating", 0),
                        "release": "N/A",
                        "overview": "Overview not available.",
                        "genres": [],
                        "runtime": 0,
                        "language": "N/A",
                        "popularity": 0,
                        "votes": 0
                    }

                with col:

                    st.markdown(
                        '<div class="movie-card">',
                        unsafe_allow_html=True
                    )

                    # Poster
                    if details["poster"]:

                        st.image(
                            details["poster"],
                            use_container_width=True
                        )

                    else:

                        st.markdown(
                            """
                            <div style="
                            height:420px;
                            display:flex;
                            justify-content:center;
                            align-items:center;
                            background:#2b2b2b;
                            border-radius:12px;
                            font-size:70px;">
                            🎬
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

                    # Title
                    st.markdown(f"### {details['title']}")

                    # Rating
                    st.write(f"⭐ **Rating:** {details['rating']:.1f}/10")

                    # Release
                    st.write(f"📅 **Release:** {details['release']}")

                    # Runtime
                    if details["runtime"] > 0:
                        st.write(f"⏱ **Runtime:** {details['runtime']} min")

                    # Language
                    st.write(f"🌍 **Language:** {details['language']}")

                    # Popularity
                    st.write(f"🔥 **Popularity:** {details['popularity']:.1f}")

                    # Votes
                    st.write(f"🗳 **Votes:** {details['votes']}")

                    # Genres
                    if details["genres"]:

                        st.caption(
                            " | ".join(details["genres"])
                        )

                    # Favorite Button
                    if st.button(
                        "❤️ Add to Favorites",
                        key=f"fav_{details['title']}"
                    ):

                        if details["title"] not in st.session_state.favorites:

                            st.session_state.favorites.append(
                                details["title"]
                            )

                            st.success("Added!")

                        else:

                            st.info("Already in favorites.")

                    # Overview
                    with st.expander("📖 Overview"):

                        st.write(details["overview"])

                    st.markdown(
                        "</div>",
                        unsafe_allow_html=True
                    )

        st.success(
            f"Showing {len(recommendations)} recommendations for **{selected_movie}**"
        )
# ==========================================
# FOOTER
# ==========================================

st.markdown("---")

st.markdown(
"""
<div style="text-align:center; padding:20px;">

<h4>🎬 AI Movie Recommendation System</h4>

<p>
Made with ❤️ using
<b>Python</b> •
<b>Machine Learning</b> •
<b>TMDB API</b> •
<b>Streamlit</b>
</p>

<p style="color:gray;">
Developed by Revanth Reddy
</p>

</div>
""",
unsafe_allow_html=True
)# ==========================================
# FOOTER
# ==========================================

st.markdown("---")

st.markdown(
"""
<div style="text-align:center; padding:20px;">

<h4>🎬 AI Movie Recommendation System</h4>

<p>
Made with ❤️ using
<b>Python</b> •
<b>Machine Learning</b> •
<b>TMDB API</b> •
<b>Streamlit</b>
</p>

<p style="color:gray;">
Developed by Revanth Reddy
</p>

</div>
""",
unsafe_allow_html=True
)