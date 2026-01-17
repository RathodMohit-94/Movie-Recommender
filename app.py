from flask import Flask, render_template, request
import gzip
import pickle

app = Flask(__name__)

# --- Load Data ---
# --- Load Data ---
try:
    movies = pickle.load(open('movie_list.pkl', 'rb'))

    # NEW: Load the compressed file
    with gzip.open('similarity.pkl.gz', 'rb') as f:
        similarity = pickle.load(f)

    print("✅ Pickle files loaded successfully")
except FileNotFoundError:
    print("❌ Error: Pickle files not found.")
    movies = None
    similarity = None


def get_recommendations(movie):
    if movies is None:
        return [], [], "System Error: Data files not found."

    try:
        # Case-insensitive search (optional, but helpful)
        # We find the exact match in our list
        movie_index = movies[movies['title'] == movie].index[0]
        distances = sorted(list(enumerate(similarity[movie_index])), reverse=True, key=lambda x: x[1])

        rec_names = []
        rec_ids = []

        for i in distances[1:6]:
            movie_id = movies.iloc[i[0]].movie_id
            rec_names.append(movies.iloc[i[0]].title)
            rec_ids.append(movie_id)

        return rec_names, rec_ids, None  # None means "No Error"

    except IndexError:
        # This happens if the user types a movie name that isn't in our list
        return [], [], f"Sorry, we couldn't find '{movie}' in our database. Please try selecting from the list."


@app.route('/', methods=['GET', 'POST'])
def home():
    movie_list = movies['title'].values if movies is not None else []
    recommendations = []
    ids = []
    error_message = None
    selected_movie = ""

    if request.method == 'POST':
        selected_movie = request.form.get('movie_name')
        if selected_movie:
            recommendations, ids, error_message = get_recommendations(selected_movie)

    results = zip(recommendations, ids) if recommendations else None

    return render_template('index.html',
                           movie_list=movie_list,
                           results=results,
                           selected_movie=selected_movie,
                           error_message=error_message)


if __name__ == '__main__':
    app.run(debug=True)