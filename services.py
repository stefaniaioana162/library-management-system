import sqlite3
from datetime import date
from sqlite3 import Row
from typing import Union

from database import get_connection


RowList = Union[list[Row], str]


def _execute_write(query: str, params: tuple = ()) -> None:
    """Run an INSERT, UPDATE or DELETE query and commit the change."""
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(query, params)
        connection.commit()


def _fetch_all(query: str, params: tuple = ()) -> list[Row]:
    """Run a SELECT query and return all rows."""
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(query, params)
        return cursor.fetchall()


def _fetch_one(query: str, params: tuple = ()) -> Row | None:
    """Run a SELECT query and return one row."""
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(query, params)
        return cursor.fetchone()


def add_category(name: str) -> str:
    """Add a category to the database."""
    try:
        name = name.strip()
        if len(name) < 2:
            return "Error: Category name must have at least 2 characters."

        _execute_write("INSERT INTO categories (name) VALUES (?)", (name,))
        return "Category added successfully."
    except sqlite3.IntegrityError:
        return "Error: This category already exists."
    except sqlite3.Error as error:
        return f"SQLite error: {error}"


def add_genre(name: str) -> str:
    """Add a genre to the database."""
    try:
        name = name.strip()
        if len(name) < 2:
            return "Error: Genre name must have at least 2 characters."

        _execute_write("INSERT INTO genres (name) VALUES (?)", (name,))
        return "Genre added successfully."
    except sqlite3.IntegrityError:
        return "Error: This genre already exists."
    except sqlite3.Error as error:
        return f"SQLite error: {error}"


def add_user(name: str, email: str) -> str:
    """Add a library user to the database."""
    try:
        name = name.strip()
        email = email.strip().lower()

        if len(name) < 2:
            return "Error: User name must have at least 2 characters."
        if "@" not in email or "." not in email:
            return "Error: Please enter a valid email address."

        _execute_write(
            "INSERT INTO users (name, email) VALUES (?, ?)",
            (name, email)
        )
        return "User added successfully."
    except sqlite3.IntegrityError:
        return "Error: This email already exists."
    except sqlite3.Error as error:
        return f"SQLite error: {error}"


def get_all_categories() -> RowList:
    """Get all categories."""
    try:
        return _fetch_all("SELECT * FROM categories ORDER BY name")
    except sqlite3.Error as error:
        return f"SQLite error: {error}"


def get_all_genres() -> RowList:
    """Get all genres."""
    try:
        return _fetch_all("SELECT * FROM genres ORDER BY name")
    except sqlite3.Error as error:
        return f"SQLite error: {error}"


def get_all_users() -> RowList:
    """Get all library users."""
    try:
        return _fetch_all("SELECT * FROM users ORDER BY name")
    except sqlite3.Error as error:
        return f"SQLite error: {error}"


def add_book(
    title: str,
    author: str,
    category_id: int,
    genre_id: int,
    year: int | None = None,
    image_path: str | None = None,
    description: str | None = None
) -> str:
    """Add a new book."""
    try:
        title = title.strip()
        author = author.strip()
        description = description.strip() if description else None

        if len(title) < 2 or len(author) < 2:
            return "Error: Title and author must have at least 2 characters."
        if year is not None and (year < 0 or year > date.today().year + 1):
            return "Error: Please enter a valid publication year."

        _execute_write(
            """
            INSERT INTO books
            (title, author, category_id, genre_id, year, image_path, description, available)
            VALUES (?, ?, ?, ?, ?, ?, ?, 1)
            """,
            (title, author, category_id, genre_id, year, image_path, description)
        )
        return "Book added successfully."
    except sqlite3.Error as error:
        return f"SQLite error: {error}"


def update_book(
    book_id: int,
    title: str,
    author: str,
    category_id: int,
    genre_id: int,
    year: int | None = None,
    image_path: str | None = None,
    description: str | None = None
) -> str:
    """Update an existing book."""
    try:
        if not book_exists_by_id(book_id):
            return "Error: Book not found."

        title = title.strip()
        author = author.strip()
        description = description.strip() if description else None

        if len(title) < 2 or len(author) < 2:
            return "Error: Title and author must have at least 2 characters."

        _execute_write(
            """
            UPDATE books
            SET title = ?, author = ?, category_id = ?, genre_id = ?,
                year = ?, image_path = ?, description = ?
            WHERE id = ?
            """,
            (title, author, category_id, genre_id, year, image_path, description, book_id)
        )
        return "Book updated successfully."
    except sqlite3.Error as error:
        return f"SQLite error: {error}"


def delete_book(book_id: int) -> str:
    """Delete a book and its related borrowings/ratings."""
    try:
        if not book_exists_by_id(book_id):
            return "Error: Book not found."

        with get_connection() as connection:
            cursor = connection.cursor()
            cursor.execute("DELETE FROM ratings WHERE book_id = ?", (book_id,))
            cursor.execute("DELETE FROM borrowings WHERE book_id = ?", (book_id,))
            cursor.execute("DELETE FROM books WHERE id = ?", (book_id,))
            connection.commit()

        return "Book deleted successfully."
    except sqlite3.Error as error:
        return f"SQLite error: {error}"


def _books_select_base() -> str:
    return """
        SELECT
            books.id,
            books.title,
            books.author,
            books.year,
            books.image_path,
            books.description,
            books.available,
            categories.name AS category,
            genres.name AS genre
        FROM books
        LEFT JOIN categories ON books.category_id = categories.id
        LEFT JOIN genres ON books.genre_id = genres.id
    """


def get_all_books() -> RowList:
    """Get all books with category and genre names."""
    try:
        return _fetch_all(_books_select_base() + " ORDER BY books.id DESC")
    except sqlite3.Error as error:
        return f"SQLite error: {error}"


def search_books(search_type: str | None, search_text: str | None, category_id: int | None = None,
                 genre_id: int | None = None, availability: str | None = None) -> RowList:
    """Search and filter books by title/author, category, genre and availability."""
    try:
        query = _books_select_base()
        conditions = []
        params: list[object] = []

        if search_text:
            if search_type == "author":
                conditions.append("books.author LIKE ?")
            else:
                conditions.append("books.title LIKE ?")
            params.append(f"%{search_text.strip()}%")

        if category_id:
            conditions.append("books.category_id = ?")
            params.append(category_id)

        if genre_id:
            conditions.append("books.genre_id = ?")
            params.append(genre_id)

        if availability == "available":
            conditions.append("books.available = 1")
        elif availability == "borrowed":
            conditions.append("books.available = 0")

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += " ORDER BY books.id DESC"

        return _fetch_all(query, tuple(params))
    except sqlite3.Error as error:
        return f"SQLite error: {error}"


def borrow_book(user_id: int, book_id: int) -> str:
    """Borrow an available book for a user."""
    try:
        book = _fetch_one("SELECT available FROM books WHERE id = ?", (book_id,))
        if book is None:
            return "Error: Book not found."
        if book["available"] == 0:
            return "Error: Book is not available."

        user = _fetch_one("SELECT id FROM users WHERE id = ?", (user_id,))
        if user is None:
            return "Error: User not found."

        today = date.today().isoformat()

        with get_connection() as connection:
            cursor = connection.cursor()
            cursor.execute(
                """
                INSERT INTO borrowings (user_id, book_id, borrow_date, returned)
                VALUES (?, ?, ?, 0)
                """,
                (user_id, book_id, today)
            )
            cursor.execute("UPDATE books SET available = 0 WHERE id = ?", (book_id,))
            connection.commit()

        return "Book borrowed successfully."
    except sqlite3.Error as error:
        return f"SQLite error: {error}"


def return_book(book_id: int) -> str:
    """Return a borrowed book."""
    try:
        borrowing = _fetch_one(
            """
            SELECT id FROM borrowings
            WHERE book_id = ? AND returned = 0
            ORDER BY id DESC
            LIMIT 1
            """,
            (book_id,)
        )

        if borrowing is None:
            return "Error: No active borrowing found for this book."

        today = date.today().isoformat()

        with get_connection() as connection:
            cursor = connection.cursor()
            cursor.execute(
                """
                UPDATE borrowings
                SET return_date = ?, returned = 1
                WHERE id = ?
                """,
                (today, borrowing["id"])
            )
            cursor.execute("UPDATE books SET available = 1 WHERE id = ?", (book_id,))
            connection.commit()

        return "Book returned successfully."
    except sqlite3.Error as error:
        return f"SQLite error: {error}"


def add_rating(user_id: int, book_id: int, rating: int, review: str | None = None) -> str:
    """Add a rating and optional review to a book."""
    try:
        if rating < 1 or rating > 5:
            return "Error: Rating must be between 1 and 5."

        if _fetch_one("SELECT id FROM users WHERE id = ?", (user_id,)) is None:
            return "Error: User not found."
        if _fetch_one("SELECT id FROM books WHERE id = ?", (book_id,)) is None:
            return "Error: Book not found."

        _execute_write(
            """
            INSERT INTO ratings (user_id, book_id, rating, review)
            VALUES (?, ?, ?, ?)
            """,
            (user_id, book_id, rating, review.strip() if review else None)
        )
        return "Rating added successfully."
    except sqlite3.Error as error:
        return f"SQLite error: {error}"


def get_average_rating(book_id: int) -> float | str:
    """Get the average rating for a book."""
    try:
        result = _fetch_one(
            "SELECT AVG(rating) AS average_rating FROM ratings WHERE book_id = ?",
            (book_id,)
        )

        if result is None or result["average_rating"] is None:
            return "No ratings yet."

        return round(result["average_rating"], 2)
    except sqlite3.Error as error:
        return f"SQLite error: {error}"


def get_top_rated_books() -> RowList:
    """Get books ordered by average rating."""
    try:
        return _fetch_all(
            """
            SELECT
                books.id,
                books.title,
                books.author,
                AVG(ratings.rating) AS average_rating
            FROM books
            JOIN ratings ON books.id = ratings.book_id
            GROUP BY books.id
            ORDER BY average_rating DESC, books.title
            LIMIT 5
            """
        )
    except sqlite3.Error as error:
        return f"SQLite error: {error}"


def get_most_borrowed_books() -> RowList:
    """Get books ordered by number of borrowings."""
    try:
        return _fetch_all(
            """
            SELECT
                books.id,
                books.title,
                books.author,
                COUNT(borrowings.id) AS borrow_count
            FROM books
            JOIN borrowings ON books.id = borrowings.book_id
            GROUP BY books.id
            ORDER BY borrow_count DESC, books.title
            LIMIT 5
            """
        )
    except sqlite3.Error as error:
        return f"SQLite error: {error}"


def get_active_borrowings() -> RowList:
    """Get all active borrowings."""
    try:
        return _fetch_all(
            """
            SELECT
                borrowings.id,
                users.name AS user_name,
                books.title AS book_title,
                borrowings.borrow_date
            FROM borrowings
            JOIN users ON borrowings.user_id = users.id
            JOIN books ON borrowings.book_id = books.id
            WHERE borrowings.returned = 0
            ORDER BY borrowings.id DESC
            """
        )
    except sqlite3.Error as error:
        return f"SQLite error: {error}"


def get_borrowing_history(limit: int = 8) -> RowList:
    """Get recent borrowing history."""
    try:
        return _fetch_all(
            """
            SELECT
                borrowings.id,
                users.name AS user_name,
                books.title AS book_title,
                borrowings.borrow_date,
                borrowings.return_date,
                borrowings.returned
            FROM borrowings
            JOIN users ON borrowings.user_id = users.id
            JOIN books ON borrowings.book_id = books.id
            ORDER BY borrowings.id DESC
            LIMIT ?
            """,
            (limit,)
        )
    except sqlite3.Error as error:
        return f"SQLite error: {error}"


def get_books_count_by_category() -> RowList:
    """Get book count grouped by category."""
    try:
        return _fetch_all(
            """
            SELECT categories.name AS category_name, COUNT(books.id) AS book_count
            FROM categories
            LEFT JOIN books ON categories.id = books.category_id
            GROUP BY categories.id
            ORDER BY book_count DESC, categories.name
            """
        )
    except sqlite3.Error as error:
        return f"SQLite error: {error}"


def get_books_count_by_genre() -> RowList:
    """Get book count grouped by genre."""
    try:
        return _fetch_all(
            """
            SELECT genres.name AS genre_name, COUNT(books.id) AS book_count
            FROM genres
            LEFT JOIN books ON genres.id = books.genre_id
            GROUP BY genres.id
            ORDER BY book_count DESC, genres.name
            """
        )
    except sqlite3.Error as error:
        return f"SQLite error: {error}"


def get_total_books() -> int:
    """Return the total number of books."""
    result = _fetch_one("SELECT COUNT(*) AS total FROM books")
    return int(result["total"]) if result else 0


def get_total_users() -> int:
    """Return the total number of users."""
    result = _fetch_one("SELECT COUNT(*) AS total FROM users")
    return int(result["total"]) if result else 0


def get_total_borrowed_books() -> int:
    """Return the total number of currently borrowed books."""
    result = _fetch_one("SELECT COUNT(*) AS total FROM books WHERE available = 0")
    return int(result["total"]) if result else 0


def get_total_ratings() -> int:
    """Return the total number of ratings."""
    result = _fetch_one("SELECT COUNT(*) AS total FROM ratings")
    return int(result["total"]) if result else 0

def get_recent_reviews() -> Union[list[Row], str]:
    """
    Get the most recent written reviews.

    Returns:
        Union[list[Row], str]: A list of recent review rows or an error message.
    """
    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                ratings.id,
                ratings.rating,
                ratings.review,
                users.name AS user_name,
                books.title AS book_title
            FROM ratings
            JOIN users ON ratings.user_id = users.id
            JOIN books ON ratings.book_id = books.id
            WHERE ratings.review IS NOT NULL
              AND TRIM(ratings.review) != ''
            ORDER BY ratings.id DESC
            LIMIT 10
        """)

        reviews = cursor.fetchall()
        connection.close()
        return reviews

    except sqlite3.Error as error:
        return f"SQLite error: {error}"


def book_exists(title: str, author: str) -> bool:
    """Check if a book exists by title and author."""
    book = _fetch_one(
        "SELECT id FROM books WHERE lower(title) = lower(?) AND lower(author) = lower(?)",
        (title, author)
    )
    return book is not None


def book_exists_by_id(book_id: int) -> bool:
    """Check if a book exists by ID."""
    book = _fetch_one("SELECT id FROM books WHERE id = ?", (book_id,))
    return book is not None


def add_sample_data() -> str:
    """
    Add sample categories, genres, users and books.

    This is useful for GitHub reviewers because the app does not start empty.
    Existing data is not duplicated.
    """
    add_category("Fiction")
    add_category("Non-fiction")
    add_category("Children")
    add_category("Education")

    add_genre("Fantasy")
    add_genre("Romance")
    add_genre("Mystery")
    add_genre("Science Fiction")
    add_genre("Adventure")

    add_user("Alice Johnson", "alice@email.com")
    add_user("John Smith", "john@email.com")
    add_user("Emma Brown", "emma@email.com")

    sample_books = [
        ("The Hobbit", "J.R.R. Tolkien", 1, 1, 1937, None, "A fantasy adventure about Bilbo Baggins."),
        ("Pride and Prejudice", "Jane Austen", 1, 2, 1813, None, "A classic romance novel."),
        ("Harry Potter and the Philosopher's Stone", "J.K. Rowling", 1, 1, 1997, None, "A young wizard discovers his magical destiny."),
        ("The Little Prince", "Antoine de Saint-Exupéry", 3, 5, 1943, None, "A poetic story about childhood, friendship and imagination.")
    ]

    for book in sample_books:
        if not book_exists(book[0], book[1]):
            add_book(*book)

    return "Sample data added successfully."
