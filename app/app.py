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

movies = pickle.load(open("models/movies.pkl", "rb"))

st.set_page_config(
    page_title="AI Movie Recommendation System",
    page_icon="🎬",
    layout="wide"
)

# ==========================================
# SESSION STATE
# ==========================================

if "favorites" not in st.session_state:

    st.session_state.favorites = []

# ==========================================
# CSS
# ==========================================

st.markdown("""
<style>

.main{
    background:#0E1117;
}

.block-container{
    padding-top:2rem;
}

h1{
    text-align:center;
    color:white;
    font-size:48px;
}

.stButton>button{
    width:100%;
    background:#E50914;
    color:white;
    height:50px;
    border:none;
    border-radius:10px;
    font-size:18px;
    font-weight:bold;
}

.stButton>button:hover{
    background:#ff3030;
}


</style>
""", unsafe_allow_html=True)

# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("❤️ Favorite Movies")

if len(st.session_state.favorites) == 0:

    st.sidebar.info("No favorite movies yet.")

else:

    for i, movie in enumerate(st.session_state.favorites):

        c1, c2 = st.sidebar.columns([5,1])

        with c1:

            st.write(movie)

        with c2:

            if st.button(
                "❌",
                key=f"remove_{i}"
            ):

                st.session_state.favorites.remove(movie)

                st.rerun()

    st.sidebar.divider()

    if st.sidebar.button("🗑️ Clear Favorites"):

        st.session_state.favorites = []

        st.rerun()

# ==========================================
# TMDB
# ==========================================

@st.cache_data
def fetch_movie(tmdb_id):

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

        if response.status_code != 200:

            return None

        movie = response.json()

        poster = None

        if movie.get("poster_path"):

            poster = (
                "https://image.tmdb.org/t/p/w500"
                +
                movie["poster_path"]
            )

        genres = []

        if movie.get("genres"):

            genres = [

                g["name"]

                for g in movie["genres"]

            ]

        return {

            "title": movie.get("title",""),

            "poster": poster,

            "rating": movie.get("vote_average",0),

            "release": movie.get("release_date",""),

            "overview": movie.get("overview",""),

            "genres": genres

        }

    except Exception:

        return None

# ==========================================
# HEADER
# ==========================================

st.title("🎬 AI Movie Recommendation System")

st.caption(
    "Hybrid Recommendation System using Machine Learning + TMDB API"
)

left, middle, right, extra = st.columns([3,2,1,2])

with left:

    search = st.text_input(

        "🔍 Search Movie",

        ""

    )

    movie_list = sorted(

        movies["title"].tolist()

    )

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

        "Movie",

        filtered_movies

    )

with middle:

    genre_list = sorted({

        genre.strip()

        for value in movies["genres"].dropna()

        for genre in str(value).split("|")

    })

    selected_genre = st.selectbox(

        "Genre Filter",

        ["All"] + genre_list

    )

with right:

    total = st.slider(

        "Recommendations",

        5,

        20,

        10

    )

with extra:

    sort_option = st.selectbox(

        "Sort By",

        [

            "Hybrid Score",

            "Rating",

            "Popularity"

        ]

    )
    # ==========================================
# RECOMMENDATIONS
# ==========================================

if st.button("🎬 Recommend"):

    recommendations = recommend(

        selected_movie,

        total,

        selected_genre,

        sort_option

    )

    if len(recommendations) == 0:

        st.error("No movies found.")

    else:

        st.markdown("---")

        for row in range(0, len(recommendations), 5):

            cols = st.columns(5)

            current = recommendations[row:row + 5]

            for col, rec in zip(cols, current):

                movie_row = movies[
                    movies["title"] == rec["title"]
                ]

                if len(movie_row) > 0:

                    tmdb_id = int(
                        movie_row.iloc[0]["tmdbId"]
                    )

                else:

                    tmdb_id = 0

                details = fetch_movie(tmdb_id)

                if details is None:

                    details = {

                        "title": rec["title"],

                        "poster": None,

                        "rating": rec["rating"],

                        "release": "",

                        "overview": "Overview not available.",

                        "genres": []

                    }

                with col:

                    st.markdown(
                        "</div>",
                        unsafe_allow_html=True
                    )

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
                            border-radius:10px;
                            font-size:60px;">
                            🎬
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

                    st.markdown(
                        f"### {details['title']}"
                    )

                    st.write(
                        f"⭐ Rating : {details['rating']:.1f}"
                    )

                    if details["release"]:

                        st.write(
                            f"📅 {details['release']}"
                        )

                    if details["genres"]:

                        st.caption(
                            " | ".join(
                                details["genres"]
                            )
                        )

                    if st.button(

                        "❤️ Add to Favorites",

                        key=f"fav_{details['title']}"

                    ):

                        if details["title"] not in st.session_state.favorites:

                            st.session_state.favorites.append(

                                details["title"]

                            )

                            st.success(

                                f"{details['title']} added to Favorites!"

                            )

                        else:

                            st.info(

                                "Already in Favorites."

                            )

                    with st.expander("Overview"):

                        st.write(
                            details["overview"]
                        )

                    st.markdown(
                        "</div>",
                        unsafe_allow_html=True
                    )

        st.success(

            f"Showing {len(recommendations)} recommendations for '{selected_movie}'"

        )

st.markdown("---")

st.markdown(
"""
<div style="text-align:center;color:gray">

Made with ❤️ using

<b>Python</b> |
<b>Machine Learning</b> |
<b>TMDB API</b> |
<b>Streamlit</b>

</div>
""",
unsafe_allow_html=True
)