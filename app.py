import pickle
import streamlit as st
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# ===================== CONFIG ======================
OMDB_API_KEY = "cbffa05a"
MAX_COLUMNS = 4

# ===================== PAGE CONFIG ==================
st.set_page_config(
    page_title="Movie Recommender — Premium UI",
    layout="wide"
)

# ===================== LIGHT / DARK MODE CSS =====================
def apply_theme(theme):
    if theme == "Dark":
        st.markdown("""
        <style>
        body, .stApp {
            background: #0E1117 !important;
            color: #FFFFFF;
        }
        .card {
            background: #1A1F27;
            border: 1px solid #2D3748;
            border-radius: 12px;
            padding: 14px;
            transition: 0.25s ease;
            box-shadow: 0 8px 24px rgba(0,0,0,0.45);
        }
        .card:hover {
            transform: translateY(-6px);
            box-shadow: 0 14px 38px rgba(0,0,0,0.6);
        }
        .poster {
            width:100%; height:270px; border-radius:10px;
            object-fit:cover;
        }
        .m-title { color:#FFFFFF !important; font-weight:700; }
        .m-sub { color:#A0AEC0 !important; font-size:13px; }
        .badge {
            background:#3182CE;
            padding:6px 10px;
            border-radius:8px;
            font-weight:700;
            color:#FFFFFF;
            font-size:13px;
        }
        </style>
        """, unsafe_allow_html=True)

    else:  # LIGHT MODE
        st.markdown("""
        <style>
        body, .stApp {
            background: #F4F6F9 !important;
            color: #1A202C;
        }
        .card {
            background:#FFFFFF;
            border:1px solid #E2E8F0;
            border-radius:12px;
            padding:14px;
            transition:0.25s ease;
            box-shadow:0 8px 24px rgba(0,0,0,0.06);
        }
        .card:hover {
            transform: translateY(-6px);
            box-shadow:0 14px 36px rgba(0,0,0,0.12);
        }
        .poster {
            width:100%; height:270px; border-radius:10px;
            object-fit:cover;
        }
        .m-title { color:#1A202C !important; font-weight:700; }
        .m-sub { color:#4A5568 !important; font-size:13px; }
        .badge {
            background:#2B6CB0;
            padding:6px 10px;
            border-radius:8px;
            font-weight:700;
            color:white;
            font-size:13px;
        }
        </style>
        """, unsafe_allow_html=True)

# ===================== REQUESTS SESSION =====================

def requests_session():
    session = requests.Session()
    retry = Retry(total=3, backoff_factor=0.4, status_forcelist=[500,502,503,504])
    session.mount("https://", HTTPAdapter(max_retries=retry))
    return session

# ===================== OMDb FETCH =====================

@st.cache_data(show_spinner=False)
def fetch_omdb_info(title):
    session = requests_session()
    url = f"http://www.omdbapi.com/?t={requests.utils.requote_uri(title)}&apikey={OMDB_API_KEY}"
    try:
        r = session.get(url, timeout=4)
        data = r.json()
        if data.get("Response") == "True":
            return {
                "poster": data.get("Poster") if data.get("Poster") != "N/A" else None,
                "year": data.get("Year"),
                "genre": data.get("Genre"),
                "imdb": data.get("imdbRating")
            }
    except:
        pass

    return {"poster": None, "year": None, "genre": None, "imdb": None}

# ===================== LOAD DATA =====================

@st.cache_data
def load_data():
    movies = pickle.load(open("movie_list.pkl", "rb"))
    similarity = pickle.load(open("similarity.pkl", "rb"))
    return movies, similarity

movies, similarity = load_data()

# ===================== RECOMMENDER =====================

def recommend(movie_title, top_n=6):
    try:
        idx = movies[movies["title"] == movie_title].index[0]
    except:
        return [], []

    sims = list(enumerate(similarity[idx]))
    sims_sorted = sorted(sims, key=lambda x: x[1], reverse=True)

    names, infos = [], []
    for i, _ in sims_sorted[1:top_n+1]:
        t = movies.iloc[i]["title"]
        info = fetch_omdb_info(t)
        names.append(t)
        infos.append(info)

    return names, infos

# ===================== SIDEBAR =====================

with st.sidebar:
    st.markdown("### Appearance")
    theme = st.radio("Theme Mode", ["Dark", "Light"])
    apply_theme(theme)

    st.markdown("### Filters")
    q = st.text_input("Search movie", "")
    num_rec = st.slider("Recommendations", 4, 12, 6)

    st.markdown("---")
    st.markdown("Developer: **Sudhansu**")

# ===================== HEADER =====================

st.markdown("""
<div style='display:flex;align-items:center;gap:16px;padding:10px 0;'>
    <div style='font-size:32px;font-weight:700;'>🎬 Movie Recommender Dashboard</div>
</div>
<div style='color:#A0AEC0;font-size:14px;margin-top:-8px;'>
    Clean professional UI • Light + Dark Mode • No purple colors
</div>
""", unsafe_allow_html=True)

st.write("")

# ===================== MAIN =====================

# Filter movie list
filtered = movies[movies["title"].str.contains(q, case=False, na=False)] if q else movies

with st.expander("Matched movies preview"):
    st.write(f"Found {len(filtered)} results")
    st.dataframe(filtered[["title"]].head(20))

movie_choice = st.selectbox("Choose a movie", filtered["title"].values)

# ===================== BUTTON =====================

if st.button("Get Recommendations"):
    names, infos = recommend(movie_choice, top_n=num_rec)

    if not names:
        st.warning("Nothing found.")
    else:
        i = 0
        while i < len(names):
            chunk = names[i:i+MAX_COLUMNS]
            chunk_info = infos[i:i+MAX_COLUMNS]

            cols = st.columns(len(chunk))
            for j, col in enumerate(cols):
                nm = chunk[j]
                info = chunk_info[j]

                poster = info["poster"] or "https://via.placeholder.com/500x750?text=No+Image"
                year = info["year"] or ""
                genre = info["genre"] or ""
                imdb = info["imdb"] or "—"

                with col:
                    st.markdown(f"""
                        <div class="card">
                            <img class="poster" src="{poster}">
                            <div class="m-title">{nm}</div>
                            <div class="m-sub">{year} • {genre.split(',')[0] if genre else ''}</div>
                            <div class="badge">IMDb {imdb}</div>
                        </div>
                    """, unsafe_allow_html=True)

            i += MAX_COLUMNS

else:
    st.info("Search or choose a movie and click **Get Recommendations**.")

# ===================== FOOTER =====================

st.markdown("---")
st.markdown("<div style='text-align:center;opacity:0.6;'>Built with Streamlit • OMDb API • Premium UI</div>", unsafe_allow_html=True)
