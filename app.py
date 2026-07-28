import os
from urllib.parse import unquote  # <-- ADD THIS LINE
from flask import Flask, render_template, request
from pymongo import MongoClient

app = Flask(__name__)

# ─── MongoDB Connection ────────────────────────────────────────────────────────
# Use MONGO_URI for Atlas or remote MongoDB, otherwise try local MongoDB.
# Example:
#   set MONGO_URI=mongodb+srv://<user>:<pass>@cluster.mongodb.net/book_recommender
#   set MONGO_DB=book_recommender
mongo_uri = os.environ.get("MONGO_URI") or "mongodb+srv://skyhorngaming_db_user:Raj1234@bookrecom.uprukup.mongodb.net/?appName=bookRecom"
mongo_db_name = os.environ.get("MONGO_DB", "book_recommender")
use_mongo = True
sample_books = [
    {
        "title": "Harry Potter and the Philosopher's Stone", "author": "J.K. Rowling",
        "genres": ["Fantasy", "Adventure"], "rating": 4.8,
        "description": "A young wizard discovers his magical heritage.", 
        "summary": "An orphan discovers he is a wizard and attends Hogwarts School of Witchcraft and Wizardry, where he uncovers the truth about his parents' deaths and faces a dark wizard.",
        "cover_color": "#7B2D8B"
    },
    {
        "title": "The Hobbit", "author": "J.R.R. Tolkien",
        "genres": ["Fantasy", "Adventure"], "rating": 4.7,
        "description": "Bilbo Baggins embarks on an unexpected journey.", 
        "summary": "A reluctant hobbit, Bilbo Baggins, sets out to the Lonely Mountain with a spirited group of dwarves to reclaim their mountain home and the gold within it from the dragon Smaug.",
        "cover_color": "#2E7D32"
    },
    {
        "title": "The Da Vinci Code", "author": "Dan Brown",
        "genres": ["Mystery", "Thriller"], "rating": 4.3,
        "description": "A Harvard professor unravels a religious mystery.", 
        "summary": "Symbologist Robert Langdon is drawn into a thrilling murder investigation at the Louvre that leads him on a high-stakes hunt for the Holy Grail, uncovering centuries-old secrets along the way.",
        "cover_color": "#1565C0"
    },
    {
        "title": "Gone Girl", "author": "Gillian Flynn",
        "genres": ["Mystery", "Thriller"], "rating": 4.0,
        "description": "A husband becomes the prime suspect in his wife's disappearance.", 
        "summary": "On his fifth wedding anniversary, Nick Dunne's wife Amy mysteriously vanishes. As the police and media close in, the portrait of a happy marriage shatters, revealing a dark, psychological puzzle.",
        "cover_color": "#B71C1C"
    },
    {
        "title": "Dune", "author": "Frank Herbert",
        "genres": ["Science Fiction", "Adventure"], "rating": 4.6,
        "description": "A noble family controls the desert planet Arrakis.", 
        "summary": "Young Paul Atreides navigates fierce political betrayal and harsh desert environments on the planet Arrakis to secure his family's control over the universe's most valuable substance: the spice.",
        "cover_color": "#E65100"
    },
    {
        "title": "The Martian", "author": "Andy Weir",
        "genres": ["Science Fiction"], "rating": 4.5,
        "description": "An astronaut must survive alone on Mars.", 
        "summary": "After a dust storm forces his crew to evacuate, astronaut Mark Watney is presumed dead and stranded alone on Mars. He must rely on his scientific ingenuity and botanical skills to survive until a rescue mission can reach him.",
        "cover_color": "#D84315"
    },
    {
        "title": "Pride and Prejudice", "author": "Jane Austen",
        "genres": ["Romance", "Classic"], "rating": 4.6,
        "description": "Elizabeth Bennet navigates love and social class.", 
        "summary": "In 19th-century England, the quick-witted Elizabeth Bennet and the wealthy, proud Mr. Darcy must overcome their own biases and societal expectations to realize their love for one another.",
        "cover_color": "#880E4F"
    },
    {
        "title": "The Notebook", "author": "Nicholas Sparks",
        "genres": ["Romance"], "rating": 4.1,
        "description": "A timeless love story spanning decades.", 
        "summary": "Read from a faded notebook in a nursing home, this is the enduring story of Noah and Allie, whose passionate teenage romance is tested by war, social differences, and the passage of time.",
        "cover_color": "#AD1457"
    },
    {
        "title": "To Kill a Mockingbird", "author": "Harper Lee",
        "genres": ["Classic", "Drama"], "rating": 4.8,
        "description": "A lawyer defends a Black man in the American South.", 
        "summary": "Viewed through the eyes of young Scout Finch, her father Atticus, a principled lawyer, risks everything to defend a Black man unjustly accused of a terrible crime in a racially divided Southern town.",
        "cover_color": "#4A148C"
    },
    {
        "title": "1984", "author": "George Orwell",
        "genres": ["Science Fiction", "Classic"], "rating": 4.7,
        "description": "A dystopian society under constant government surveillance.", 
        "summary": "Winston Smith attempts to rebel against a totalitarian regime led by Big Brother, where independent thought is a crime and the government constantly rewrites history and monitors its citizens.",
        "cover_color": "#263238"
    },
    {
        "title": "The Alchemist", "author": "Paulo Coelho",
        "genres": ["Adventure", "Inspirational"], "rating": 4.3,
        "description": "A shepherd boy travels in search of treasure.", 
        "summary": "An Andalusian shepherd boy named Santiago travels from Spain to the Egyptian desert in search of a hidden treasure, learning profound life lessons about destiny and listening to his heart along the way.",
        "cover_color": "#F57F17"
    },
    {
        "title": "Atomic Habits", "author": "James Clear",
        "genres": ["Self-Help", "Inspirational"], "rating": 4.8,
        "description": "Tiny changes that lead to remarkable results.", 
        "summary": "A practical and deeply researched framework that explains how small, everyday routines compound into massive changes, providing actionable strategies to build good habits and break bad ones.",
        "cover_color": "#00838F"
    },
    {
        "title": "Sherlock Holmes", "author": "Arthur Conan Doyle",
        "genres": ["Mystery", "Classic"], "rating": 4.7,
        "description": "The world's greatest detective solves impossible cases.", 
        "summary": "Follow the brilliant deductive reasoning of Sherlock Holmes and his trusted friend Dr. John Watson as they navigate the foggy streets of London to solve the city's most baffling and dangerous mysteries.",
        "cover_color": "#37474F"
    },
    {
        "title": "The Hunger Games", "author": "Suzanne Collins",
        "genres": ["Science Fiction", "Adventure", "Thriller"], "rating": 4.5,
        "description": "Teens fight to the death in a dystopian society.", 
        "summary": "In the ruins of North America, sixteen-year-old Katniss Everdeen volunteers to take her sister's place in a televised fight to the death, inadvertently sparking a rebellion against the oppressive Capitol.",
        "cover_color": "#BF360C"
    },
    {
        "title": "Sapiens", "author": "Yuval Noah Harari",
        "genres": ["Non-Fiction", "History"], "rating": 4.4,
        "description": "A brief history of humankind.", 
        "summary": "Dr. Yuval Noah Harari spans the whole of human history, from the very first humans to walk the earth to the radical breakthroughs of the Cognitive, Agricultural and Scientific Revolutions, exploring how biology and history have defined us.",
        "cover_color": "#1A237E"
    },
    {
        "title": "Playing It My Way", "author": "Sachin Tendulkar & Boria Majumdar",
        "genres": ["Non-Fiction", "History", "Inspirational"], "rating": 4.6,
        "description": "The autobiography of a cricket legend detailing his 24-year international career.", 
        "summary": "The definitive autobiography of a sporting icon. It traces his journey from a young boy practicing in Mumbai to carrying the hopes of a nation on his shoulders, exploring the immense dedication and technical brilliance behind his legendary career.",
        "cover_color": "#1E88E5"
    },
    {
        "title": "Captain Cool: The M.S. Dhoni Story", "author": "Gulu Ezekiel",
        "genres": ["Non-Fiction", "History", "Inspirational"], "rating": 4.5,
        "description": "An account of a legendary leader's rise from obscurity, perfect for anyone who bleeds yellow.", 
        "summary": "A fascinating look into the life of one of cricket's most successful and enigmatic captains. The book covers his journey from Kharagpur to unmatched global success, highlighting his unparalleled tactical mind and that trademark calmness under immense pressure.",
        "cover_color": "#FBC02D"
    },
    {
        "title": "Messi: The Biography", "author": "Guillem Balague",
        "genres": ["Non-Fiction", "Inspirational"], "rating": 4.7,
        "description": "An intimate and inspiring portrait of the Argentine football maestro's stellar ascent.", 
        "summary": "An intimate and comprehensive portrait detailing the Argentine maestro's stellar ascent. It covers his struggles with a childhood growth hormone deficiency, his move to Barcelona, and his relentless drive to become one of the greatest football players in history.",
        "cover_color": "#0288D1"
    },
    {
        "title": "Rich Dad Poor Dad", "author": "Robert T. Kiyosaki",
        "genres": ["Self-Help", "Non-Fiction"], "rating": 4.7,
        "description": "What the rich teach their kids about money that the poor and middle class do not.", 
        "summary": "This foundational finance book contrasts the financial philosophies of the author's two 'dads' to explode the myth that you need to earn a high income to be rich, teaching readers the crucial difference between working for money and having money work for you.",
        "cover_color": "#6A1B9A"
    },
    {
        "title": "Bound by Honor", "author": "Cora Reilly",
        "genres": ["Romance", "Thriller", "Drama"], "rating": 4.4,
        "description": "A high-contrast, gritty romance set deep within the dangerous and violent underworld of the Chicago Outfit.", 
        "summary": "Set in a high-contrast, gritty criminal underworld, this story follows an arranged marriage designed to bring peace between two warring mafia families. It explores loyalty, survival, and unexpected passion amidst deeply dangerous and violent circumstances.",
        "cover_color": "#8B0000"
    }
]

try:
    client = MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)
    client.server_info()
    db = client[mongo_db_name]
    books_collection = db["books"]
except Exception as exc:
    print(f"⚠️ MongoDB connection failed: {exc}")
    print("Using in-memory sample books instead.")
    books_collection = None
    use_mongo = False

# ─── Seed sample books if DB is empty ─────────────────────────────────────────
def get_all_books():
    if use_mongo and books_collection is not None:
        return list(books_collection.find({}, {"_id": 0}))
    return [book.copy() for book in sample_books]


def seed_books():
    if not use_mongo or books_collection is None:
        return

    if books_collection.count_documents({}) == 0:
        books_collection.insert_many(sample_books)
        print("✅ Sample books inserted into MongoDB.")
#------ NEW FUNCTION TO SEED BOOKS WITH LONG SUMMARIES ------
def seed_books():
    if not use_mongo or books_collection is None:
        return

    # This line is mandatory to clear out the old books!
    books_collection.delete_many({}) 

    if books_collection.count_documents({}) == 0:
        books_collection.insert_many(sample_books)
        print("✅ New books and long summaries inserted into MongoDB.")

# ─── AI Recommendation Engine ─────────────────────────────────────────────────
def calculate_match_score(book, preferred_genres, min_rating):
    """
    Match Score Formula (from project spec):
    Score = (Genre Overlap × 50) + (Rating × 50)
    """
    book_genres = set(book.get("genres", []))
    user_genres = set(preferred_genres)

    # Genre overlap ratio (0.0 to 1.0)
    if len(user_genres) == 0:
        genre_overlap = 0
    else:
        overlap_count = len(book_genres & user_genres)
        genre_overlap = overlap_count / len(user_genres)

    # Rating normalised to 0.0–1.0 scale (max rating = 5.0)
    rating = book.get("rating", 0)
    normalised_rating = rating / 5.0

    # Final score (0–100)
    score = (genre_overlap * 50) + (normalised_rating * 50)
    return round(score, 1)

def get_recommendations(preferred_genres, min_rating):
    all_books = get_all_books()

    # Step 1 – Calculate match score for every book
    for book in all_books:
        book["match_score"] = calculate_match_score(book, preferred_genres, min_rating)

    # Step 2 – Rank by match score descending
    ranked = sorted(all_books, key=lambda x: x["match_score"], reverse=True)

    # Step 3 – Filter out books below 40 % match AND below min rating
    if preferred_genres:
        # If genres were selected, ensure at least one genre matches using set intersection
        top_picks = [
            b for b in ranked 
            if b["match_score"] >= 40 
            and b["rating"] >= min_rating 
            and set(b["genres"]) & set(preferred_genres)
        ]
    else:
        # If no genres were selected, just filter by score and rating
        top_picks = [b for b in ranked if b["match_score"] >= 40 and b["rating"] >= min_rating]

    return top_picks
# ─── Routes ───────────────────────────────────────────────────────────────────
ALL_GENRES = ["Fantasy", "Adventure", "Mystery", "Thriller",
              "Science Fiction", "Romance", "Classic",
              "Drama", "Inspirational", "Self-Help", "Non-Fiction", "History"]

@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", genres=ALL_GENRES)

@app.route("/recommend", methods=["POST"])
def recommend():
    preferred_genres = request.form.getlist("genres")   # multi-select checkboxes
    min_rating       = float(request.form.get("min_rating", 3.0))
    user_name        = request.form.get("user_name", "Reader").strip() or "Reader"

    recommendations  = get_recommendations(preferred_genres, min_rating)

    return render_template(
        "results.html",
        books=recommendations,
        genres=preferred_genres,
        min_rating=min_rating,
        user_name=user_name,
        all_genres=ALL_GENRES,
    )

@app.route("/all-books")
def all_books():
    books = get_all_books()
    return render_template("all_books.html", books=books)
@app.route("/book/<path:book_title>")
def book_detail(book_title):
    books = get_all_books()
    
    # 1. Decode the URL (turns %20 back into normal spaces)
    clean_title = unquote(book_title).strip().lower()
    
    # 2. Find the book by matching the cleaned title
    book = next((b for b in books if b["title"].strip().lower() == clean_title), None)
    
    if not book:
        return "Book not found", 404
        
    return render_template("book_detail.html", book=book)

# ─── Entry Point ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    seed_books()
    app.run(debug=True)
