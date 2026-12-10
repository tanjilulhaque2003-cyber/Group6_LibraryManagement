# Library Management System (Django)

CSE 302 – Object Oriented Programming II and Web Programming Lab · **Group 6**

A database-driven web application for a small university library: keep a catalog of books
(with cover images), authors and categories, register members, issue books and track returns.

## Group members

| Name | Student ID |
|---|---|
| Tanjilul Haque | 24101210 |
| Afsara Kabir Sara | 24101204 |
| Md Hassibul Islam | 24101206 |

## How to run

Requires Python 3.10 or newer.

```bash
# 1. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # macOS / Linux

# 2. Install requirements
pip install -r requirements.txt

# 3. Run the server (db.sqlite3 with sample data is already included)
python manage.py runserver
```

Open http://127.0.0.1:8000/

### Login

| Role | Username | Password |
|---|---|---|
| Superuser (site + admin panel) | `admin` | `admin12345` |

Admin panel: http://127.0.0.1:8000/admin/

Browsing is public. Adding, editing, deleting and issuing books needs a login.

### Reset the sample data (optional)

```bash
python manage.py seed_library --reset
```

### Run the tests

```bash
python manage.py test
```

## Project structure

```
library_project/   project settings and root URLs
catalog/           app 1: Category, Author, Book  (full CRUD on Book)
circulation/       app 2: Member, BorrowRecord    (issue / return books)
templates/         base layout, login page, shared form partial
static/            CSS, placeholder image, Bootstrap (local copy)
media/covers/      uploaded book cover images
db.sqlite3         database with sample data and the superuser
```

## Models and relationships

- **Category** – name, description
- **Author** – name, country, bio, photo
- **Book** – title, ISBN, year, copies, description, cover → `ForeignKey(Author)`, `ForeignKey(Category)`
- **Member** – name, member ID, type, email, phone, joined date
- **BorrowRecord** – borrow/due/return dates, note → `ForeignKey(Book)`, `ForeignKey(Member)`

## Pages

| Page | URL |
|---|---|
| Home | `/` |
| Book list (search + filter) | `/books/` |
| Book detail | `/books/<id>/` |
| Add / edit / delete book | `/books/add/`, `/books/<id>/edit/`, `/books/<id>/delete/` |
| Authors list / detail / add | `/authors/`, `/authors/<id>/`, `/authors/add/` |
| Members list / detail / add / edit | `/members/`, `/members/<id>/`, `/members/add/`, `/members/<id>/edit/` |
| Borrow records / issue a book | `/borrows/`, `/borrows/new/` |
| Login | `/login/` |
