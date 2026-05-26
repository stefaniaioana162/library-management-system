from sqlite3 import Row
from typing import Any

from flask import Flask, Response, flash, redirect, render_template, request, url_for

from config import DEBUG, SECRET_KEY
from database import create_tables
from logger_config import logger
from services import (
    add_book,
    add_category,
    add_genre,
    add_rating,
    add_sample_data,
    add_user,
    borrow_book,
    delete_book,
    get_active_borrowings,
    get_all_books,
    get_all_categories,
    get_all_genres,
    get_all_users,
    get_average_rating,
    get_books_count_by_category,
    get_books_count_by_genre,
    get_borrowing_history,
    get_most_borrowed_books,
    get_top_rated_books,
    get_total_books,
    get_total_borrowed_books,
    get_total_ratings,
    get_total_users,
    return_book,
    search_books,
    update_book,
    get_recent_reviews
)


app: Flask = Flask(__name__)
app.secret_key = SECRET_KEY


def flash_service_message(message: str) -> None:
    """
    Display a service result as a Flask flash message.
    """
    category = "error" if message.startswith("Error") or message.startswith("SQLite") else "success"
    flash(message, category)


def safe_int(value: str | None) -> int | None:
    """
    Convert a form/query value to int. Return None if conversion fails.
    """
    if value in (None, ""):
        return None

    try:
        return int(value)
    except ValueError:
        return None


def create_stars(rating: float | str) -> str:
    """
    Convert a numeric rating into star symbols.
    """
    if isinstance(rating, str):
        return "No ratings yet"

    rounded_rating = round(rating)
    full_stars = "★" * rounded_rating
    empty_stars = "☆" * (5 - rounded_rating)
    return full_stars + empty_stars


def sort_books(
    books: list[Row] | str,
    sort_by: str | None,
    book_ratings: dict[int, dict[str, Any]]
) -> list[Row] | str:
    """
    Sort books by title, author, year, rating or availability.
    """
    if isinstance(books, str):
        return books

    if sort_by == "title":
        return sorted(books, key=lambda book: book["title"].lower())

    if sort_by == "author":
        return sorted(books, key=lambda book: book["author"].lower())

    if sort_by == "year":
        return sorted(
            books,
            key=lambda book: book["year"] if book["year"] is not None else 0,
            reverse=True
        )

    if sort_by == "rating":
        return sorted(
            books,
            key=lambda book: (
                book_ratings[book["id"]]["average"]
                if not isinstance(book_ratings[book["id"]]["average"], str)
                else 0
            ),
            reverse=True
        )

    if sort_by == "availability":
        return sorted(books, key=lambda book: book["available"], reverse=True)

    return books


def build_book_rating_data(books: list[Row] | str) -> dict[int, dict[str, Any]]:
    """
    Build a dictionary with average rating and stars for each displayed book.
    """
    book_ratings: dict[int, dict[str, Any]] = {}

    if isinstance(books, str):
        return book_ratings

    for book in books:
        average_rating = get_average_rating(book["id"])
        book_ratings[book["id"]] = {
            "average": average_rating,
            "stars": create_stars(average_rating),
        }

    return book_ratings


def build_top_rated_data() -> list[dict[str, Any]]:
    """
    Prepare top-rated books for the template.
    """
    top_rated_books = get_top_rated_books()
    top_rated_data: list[dict[str, Any]] = []

    if isinstance(top_rated_books, str):
        return top_rated_data

    for book in top_rated_books:
        average_rating = round(book["average_rating"], 2)
        top_rated_data.append(
            {
                "id": book["id"],
                "title": book["title"],
                "author": book["author"],
                "average": average_rating,
                "stars": create_stars(average_rating),
            }
        )

    return top_rated_data


@app.route("/")
def home() -> str:
    """
    Display the main Library Management dashboard.
    """
    create_tables()
    logger.info("Home page opened.")

    search_type = request.args.get("search_type", "title")
    search_text = request.args.get("search_text", "").strip()
    sort_by = request.args.get("sort_by", "")
    availability = request.args.get("availability", "")
    category_id = safe_int(request.args.get("category_id"))
    genre_id = safe_int(request.args.get("genre_id"))

    if search_text or category_id or genre_id or availability:
        books = search_books(search_type, search_text, category_id, genre_id, availability)
        logger.info("Books searched or filtered.")
    else:
        books = get_all_books()

    book_ratings = build_book_rating_data(books)
    books = sort_books(books, sort_by, book_ratings)

    return render_template(
        "index.html",
        books=books,
        users=get_all_users(),
        categories=get_all_categories(),
        genres=get_all_genres(),
        total_books=get_total_books(),
        total_users=get_total_users(),
        borrowed_books=get_total_borrowed_books(),
        total_ratings=get_total_ratings(),
        search_type=search_type,
        search_text=search_text,
        sort_by=sort_by,
        availability=availability,
        selected_category_id=category_id,
        selected_genre_id=genre_id,
        book_ratings=book_ratings,
        top_rated_books=build_top_rated_data(),
        most_borrowed_books=get_most_borrowed_books(),
        books_by_category=get_books_count_by_category(),
        books_by_genre=get_books_count_by_genre(),
        active_borrowings=get_active_borrowings(),
        borrowing_history=get_borrowing_history(),
        recent_reviews=get_recent_reviews(),
    )


@app.route("/seed-sample-data", methods=["POST"])
def seed_sample_data_route() -> Response:
    """
    Add sample data for demo purposes.
    """
    message = add_sample_data()
    flash_service_message(message)
    logger.info("Sample data action executed.")
    return redirect(url_for("home"))


@app.route("/add-book", methods=["POST"])
def add_book_route() -> Response:
    """
    Add a new book using data submitted from the form.
    """
    title = request.form.get("title", "")
    author = request.form.get("author", "")
    category_id = safe_int(request.form.get("category_id"))
    genre_id = safe_int(request.form.get("genre_id"))
    year = safe_int(request.form.get("year"))
    image_filename = request.form.get("image_path", "").strip()
    description = request.form.get("description", "")

    if not title or not author or category_id is None or genre_id is None:
        flash("Please complete all required book fields.", "error")
        return redirect(url_for("home"))

    image_path = f"images/{image_filename}" if image_filename else None

    message = add_book(title, author, category_id, genre_id, year, image_path, description)
    flash_service_message(message)
    logger.info("Add book form submitted.")
    return redirect(url_for("home"))


@app.route("/update-book", methods=["POST"])
def update_book_route() -> Response:
    """
    Update an existing book.
    """
    book_id = safe_int(request.form.get("book_id"))
    title = request.form.get("title", "")
    author = request.form.get("author", "")
    category_id = safe_int(request.form.get("category_id"))
    genre_id = safe_int(request.form.get("genre_id"))
    year = safe_int(request.form.get("year"))
    image_filename = request.form.get("image_path", "").strip()
    description = request.form.get("description", "")

    if book_id is None or not title or not author or category_id is None or genre_id is None:
        flash("Please complete all required update fields.", "error")
        return redirect(url_for("home"))

    image_path = f"images/{image_filename}" if image_filename else None

    message = update_book(book_id, title, author, category_id, genre_id, year, image_path, description)
    flash_service_message(message)
    logger.info("Update book form submitted.")
    return redirect(url_for("home"))


@app.route("/delete-book", methods=["POST"])
def delete_book_route() -> Response:
    """
    Delete a book by ID.
    """
    book_id = safe_int(request.form.get("book_id"))

    if book_id is None:
        flash("Please enter a valid book ID.", "error")
        return redirect(url_for("home"))

    message = delete_book(book_id)
    flash_service_message(message)
    logger.info("Delete book form submitted.")
    return redirect(url_for("home"))


@app.route("/add-user", methods=["POST"])
def add_user_route() -> Response:
    """
    Add a new library user.
    """
    name = request.form.get("name", "")
    email = request.form.get("email", "")

    if not name or not email:
        flash("Please complete all user fields.", "error")
        return redirect(url_for("home"))

    message = add_user(name, email)
    flash_service_message(message)
    logger.info("Add user form submitted.")
    return redirect(url_for("home"))


@app.route("/add-category", methods=["POST"])
def add_category_route() -> Response:
    """
    Add a new category.
    """
    name = request.form.get("name", "")

    if not name:
        flash("Please enter a category name.", "error")
        return redirect(url_for("home"))

    message = add_category(name)
    flash_service_message(message)
    logger.info("Add category form submitted.")
    return redirect(url_for("home"))


@app.route("/add-genre", methods=["POST"])
def add_genre_route() -> Response:
    """
    Add a new genre.
    """
    name = request.form.get("name", "")

    if not name:
        flash("Please enter a genre name.", "error")
        return redirect(url_for("home"))

    message = add_genre(name)
    flash_service_message(message)
    logger.info("Add genre form submitted.")
    return redirect(url_for("home"))


@app.route("/borrow-book", methods=["POST"])
def borrow_book_route() -> Response:
    """
    Borrow a book for a selected user.
    """
    user_id = safe_int(request.form.get("user_id"))
    book_id = safe_int(request.form.get("book_id"))

    if user_id is None or book_id is None:
        flash("Please select a valid user and book.", "error")
        return redirect(url_for("home"))

    message = borrow_book(user_id, book_id)
    flash_service_message(message)
    logger.info("Borrow book form submitted.")
    return redirect(url_for("home"))


@app.route("/return-book", methods=["POST"])
def return_book_route() -> Response:
    """
    Return a borrowed book.
    """
    book_id = safe_int(request.form.get("book_id"))

    if book_id is None:
        flash("Please select a valid book.", "error")
        return redirect(url_for("home"))

    message = return_book(book_id)
    flash_service_message(message)
    logger.info("Return book form submitted.")
    return redirect(url_for("home"))


@app.route("/add-rating", methods=["POST"])
def add_rating_route() -> Response:
    """
    Add a rating and optional review.
    """
    user_id = safe_int(request.form.get("user_id"))
    book_id = safe_int(request.form.get("book_id"))
    rating = safe_int(request.form.get("rating"))
    review = request.form.get("review", "")

    if user_id is None or book_id is None or rating is None:
        flash("Please select a valid user, book and rating.", "error")
        return redirect(url_for("home"))

    message = add_rating(user_id, book_id, rating, review)
    flash_service_message(message)
    logger.info("Rating form submitted.")
    return redirect(url_for("home"))


if __name__ == "__main__":
    create_tables()
    logger.info("Flask application started.")
    print("\\nOpen the Flask app here:")
    print("http://127.0.0.1:5000/")
    app.run(debug=DEBUG)
