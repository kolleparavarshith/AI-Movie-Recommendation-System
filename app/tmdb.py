import requests

API_KEY = "7207ea9e0d46d0d3d8bcd2400b112ae0"


def get_movie_details(movie_name):

    url = "https://api.themoviedb.org/3/search/movie"

    params = {
        "api_key": API_KEY,
        "query": movie_name
    }

    response = requests.get(url, params=params)

    data = response.json()

    if len(data["results"]) == 0:
        return None

    movie = data["results"][0]

    poster = ""

    if movie["poster_path"]:

        poster = (
            "https://image.tmdb.org/t/p/w500"
            + movie["poster_path"]
        )

    return {
        "title": movie["title"],
        "poster": poster,
        "rating": movie["vote_average"],
        "overview": movie["overview"],
        "release": movie["release_date"]
    }


if __name__ == "__main__":

    movie = get_movie_details("Toy Story")

    print(movie)