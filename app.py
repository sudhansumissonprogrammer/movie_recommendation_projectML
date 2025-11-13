import pickle
import streamlit as st
import requests

# ---------------------------------------
# FETCH POSTER FROM OMDb (Always works)
# ---------------------------------------
def fetch_poster(movie_name):
    api_key = "cbffa05a"   # your OMDb API key
    url = f"http://www.omdbapi.com/?t={movie_name}&apikey={api_key}"

    try:
        data = requests.get(url, timeout=4).json()
        poster_url = data.get("Poster")

        if poster_url and poster_url != "N/A":
            return poster_url
        else:
            return "https://via.placeholder.com/500x750?text=No+Image"

    except:
        return "https://via.placeholder.com/500x750?text=Error"


# ---------------------------------------
# RECOMMEND FUNCTION
# ---------------------------------------
def recommend(movie):
    index = movies[movies['title'] == movie].index[0]
    distances = sorted(
        list(enumerate(similarity[index])),
        reverse=True,
        key=lambda x: x[1]
    )

    recommended_movie_names = []
    recommended_movie_posters = []

    for i in distances[1:6]:   # Top 5 movies
        movie_name = movies.iloc[i[0]].title
        recommended_movie_names.append(movie_name)
        recommended_movie_posters.append(fetch_poster(movie_name))

    return recommended_movie_names, recommended_movie_posters


# ---------------------------------------
# STREAMLIT UI
# ---------------------------------------
st.title("🎬 Movie Recommender System")

movies = pickle.load(open("movie_list.pkl", "rb"))
similarity = pickle.load(open("similarity.pkl", "rb"))

movie_list = movies["title"].values
selected_movie = st.selectbox("Type or select a movie:", movie_list)

if st.button("Show Recommendation"):
    names, posters = recommend(selected_movie)

    cols = st.columns(5)
    for i, col in enumerate(cols):
        with col:
            st.text(names[i])
            st.image(posters[i])
