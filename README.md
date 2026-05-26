# Library Management System

A Flask web application for managing a small library database.

This project was created as part of my Python learning path and later improved for my GitHub portfolio. The goal was to build a practical web app where books, users, categories, genres, borrowings, returns and ratings can be managed from one interface.

## Main Features

- Add, edit and delete books
- Add library users
- Add categories and genres
- Search books by title or author
- Filter books by category, genre and availability
- Sort books by title, author, year, rating or availability
- Borrow and return books
- View active borrowings
- View recent borrowing history
- Add ratings and optional reviews
- Display average book ratings
- Show top-rated books
- Show most borrowed books
- Show books grouped by category and genre
- Load sample data for testing/demo use

## Technologies Used

- Python
- Flask
- SQLite
- HTML
- CSS
- Jinja templates

I also used type hints, docstrings, logging and basic validation to keep the project more organized and easier to understand.

## Project Structure

```text
library_management_system/
│
├── app.py
├── config.py
├── database.py
├── logger_config.py
├── services.py
├── README.md
├── requirements.txt
├── .gitignore
│
├── sql/
│   └── schema.sql
│
├── templates/
│   └── index.html
│
└── static/
    ├── style.css
    └── images/
        └── default.svg
```

## How the Project Is Organized

### `app.py`

The main Flask file. It defines the routes, receives form data, calls functions from `services.py`, and sends the final data to the template.

### `config.py`

Stores the main project settings and paths, such as the database path, schema path, secret key and debug setting.

### `database.py`

Handles the SQLite connection and creates the database tables using the SQL schema.

### `services.py`

Contains most of the database logic: books, users, categories, genres, borrowings, returns, ratings, reviews and reports.

I separated this logic from `app.py` so the Flask routes stay cleaner.

### `templates/index.html`

The main Jinja template. It displays the dashboard, forms, book catalog, filters, active borrowings, recent borrowing history and reports.

### `static/style.css`

The CSS file used for the web interface.

### `sql/schema.sql`

Creates the database tables:

- `categories`
- `genres`
- `users`
- `books`
- `borrowings`
- `ratings`

## Installation

Clone or download the project, then open the folder in Visual Studio Code or another editor.

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

Install the requirements:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
python app.py
```

Open the app in the browser:

```text
http://127.0.0.1:5000/
```

When the app opens, you can click **Load sample data** to quickly add demo books, users, categories and genres.

## Database

The project uses SQLite.

The database file is created automatically when the application runs. It is not included in the GitHub version because it can be generated locally from `sql/schema.sql`.

## What I Practiced

With this project, I practiced:

- Flask routes
- HTML forms
- Jinja templates
- SQLite database operations
- CRUD functionality
- relational database tables
- foreign keys
- search, filter and sort logic
- basic reports and statistics
- separating code into multiple files
- simple error handling
- writing a clearer project structure

## Possible Future Improvements

Some features I could add later:

- user login/admin login
- due dates and overdue books
- book cover upload
- pagination for larger catalogs
- CSV export/import
- unit tests
- separate detail page for each book
- online deployment

## Author

Created as a Python and Flask portfolio project.
