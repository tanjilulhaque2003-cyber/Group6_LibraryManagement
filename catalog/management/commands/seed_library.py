"""
Fill the database with sample data so the project can be demonstrated.

Usage:
    python manage.py seed_library          # add sample data (skips if books exist)
    python manage.py seed_library --reset  # delete existing data first

Book covers are generated with Pillow and saved under media/covers/.
"""
import io
import textwrap
from datetime import timedelta

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils import timezone

from catalog.models import Author, Book, Category
from circulation.models import BorrowRecord, Member

CATEGORIES = [
    ("Programming", "Software development, languages and practices."),
    ("Computer Science", "Algorithms, databases, theory and systems."),
    ("Bangla Literature", "Novels, poetry and essays by Bengali writers."),
    ("Fiction", "Classic and modern novels in English."),
    ("Science", "Popular science and the natural world."),
]

AUTHORS = [
    ("Robert C. Martin", "USA", "Software engineer and author known for writing about clean code and agile practices."),
    ("Andrew Hunt", "USA", "Programmer and co-author of The Pragmatic Programmer."),
    ("Thomas H. Cormen", "USA", "Computer scientist and co-author of the widely used algorithms textbook CLRS."),
    ("Eric Matthes", "USA", "High-school teacher and author of a best-selling beginner Python book."),
    ("Abraham Silberschatz", "USA", "Computer science professor and co-author of classic database and OS textbooks."),
    ("Humayun Ahmed", "Bangladesh", "Novelist, dramatist and filmmaker, one of the most popular writers in Bangla."),
    ("Rabindranath Tagore", "India", "Poet, writer and composer; the first non-European to win the Nobel Prize in Literature (1913)."),
    ("Kazi Nazrul Islam", "Bangladesh", "The national poet of Bangladesh, known as the 'Rebel Poet'."),
    ("George Orwell", "United Kingdom", "Novelist and essayist known for his works on politics and society."),
    ("Harper Lee", "USA", "Novelist best known for her Pulitzer Prize-winning novel."),
    ("Stephen Hawking", "United Kingdom", "Theoretical physicist and cosmologist."),
]

# title, author, category, year, copies, description
BOOKS = [
    ("Clean Code", "Robert C. Martin", "Programming", 2008, 3,
     "A handbook of agile software craftsmanship: naming, functions, comments, formatting and refactoring."),
    ("The Pragmatic Programmer", "Andrew Hunt", "Programming", 1999, 2,
     "Practical advice on becoming a better, more professional programmer."),
    ("Python Crash Course", "Eric Matthes", "Programming", 2015, 4,
     "A hands-on, project-based introduction to programming in Python."),
    ("Introduction to Algorithms", "Thomas H. Cormen", "Computer Science", 1990, 2,
     "Comprehensive coverage of algorithms and data structures (often called CLRS)."),
    ("Database System Concepts", "Abraham Silberschatz", "Computer Science", 1986, 3,
     "Fundamental concepts of database management: relational model, SQL, design, storage and transactions."),
    ("Operating System Concepts", "Abraham Silberschatz", "Computer Science", 1982, 2,
     "Processes, memory management, file systems and protection in modern operating systems."),
    ("Nondito Noroke", "Humayun Ahmed", "Bangla Literature", 1972, 2,
     "Humayun Ahmed's first novel, about a lower-middle-class family in Dhaka."),
    ("Himu", "Humayun Ahmed", "Bangla Literature", 1993, 3,
     "The first novel featuring Himu, the yellow-panjabi-wearing wanderer."),
    ("Gitanjali", "Rabindranath Tagore", "Bangla Literature", 1910, 2,
     "A collection of devotional poems; its English translation won the 1913 Nobel Prize."),
    ("Agnibeena", "Kazi Nazrul Islam", "Bangla Literature", 1922, 1,
     "Nazrul's first poetry collection, including the famous poem 'Bidrohi'."),
    ("Nineteen Eighty-Four", "George Orwell", "Fiction", 1949, 2,
     "A dystopian novel about surveillance, propaganda and totalitarian control."),
    ("To Kill a Mockingbird", "Harper Lee", "Fiction", 1960, 2,
     "A story of racial injustice and childhood in the American South."),
    ("A Brief History of Time", "Stephen Hawking", "Science", 1988, 2,
     "An accessible introduction to cosmology, black holes and the nature of time."),
]

MEMBERS = [
    ("Nusrat Jahan", "22101101", "student", "nusrat.jahan@example.com", "01711000101"),
    ("Rafiul Hasan", "22101145", "student", "rafiul.hasan@example.com", "01811000202"),
    ("Mehedi Hasan", "23101032", "student", "mehedi.hasan@example.com", "01911000303"),
    ("Sadia Islam", "23101077", "student", "sadia.islam@example.com", "01611000404"),
    ("Dr. Kamrul Ahsan", "T-1021", "teacher", "kamrul.ahsan@example.com", "01511000505"),
    ("Farhana Akter", "S-0310", "staff", "farhana.akter@example.com", "01311000606"),
]

COVER_COLORS = [
    ("#1f4e79", "#e8a33d"), ("#7a1f3d", "#f2d7a6"), ("#1d5c4a", "#f4e9c9"),
    ("#3c2a6b", "#f0c75e"), ("#8a3b12", "#f6e3c5"), ("#22313f", "#7fd1c7"),
    ("#5b2333", "#f7c59f"), ("#0f4c5c", "#fb8b24"),
]


def make_isbn(n):
    """Build a valid ISBN-13 (978 prefix) for sample data."""
    body = f"978{984000000 + n * 7919:09d}"[:12]
    total = sum(int(d) * (1 if i % 2 == 0 else 3) for i, d in enumerate(body))
    return body + str((10 - total % 10) % 10)


def make_cover(title, author, index):
    """Draw a simple original cover image (PNG bytes) with Pillow."""
    from PIL import Image, ImageDraw, ImageFont

    bg, fg = COVER_COLORS[index % len(COVER_COLORS)]
    w, h = 400, 600
    img = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(img)

    def font(size, bold=False):
        names = ["DejaVuSerif-Bold.ttf" if bold else "DejaVuSans.ttf", "arial.ttf", "Arial.ttf"]
        for name in names:
            try:
                return ImageFont.truetype(name, size)
            except OSError:
                continue
        return ImageFont.load_default()

    # Decorative bands
    d.rectangle([0, 70, w, 82], fill=fg)
    d.rectangle([0, h - 120, w, h - 112], fill=fg)
    d.ellipse([w - 150, h - 330, w + 70, h - 110], outline=fg, width=6)

    y = 130
    for line in textwrap.wrap(title, width=14)[:4]:
        d.text((34, y), line, font=font(44, bold=True), fill="white")
        y += 56
    d.text((34, h - 95), author, font=font(24), fill=fg)
    d.text((34, h - 55), "UAP Library", font=font(16), fill="#ffffffaa")

    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


class Command(BaseCommand):
    help = "Load sample categories, authors, books (with covers), members and borrow records."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Delete existing library data first.")

    def handle(self, *args, **options):
        if options["reset"]:
            BorrowRecord.objects.all().delete()
            Member.objects.all().delete()
            Book.objects.all().delete()
            Author.objects.all().delete()
            Category.objects.all().delete()
            self.stdout.write("Existing data deleted.")
        elif Book.objects.exists():
            self.stdout.write(self.style.WARNING("Books already exist. Use --reset to reload sample data."))
            return

        cats = {name: Category.objects.create(name=name, description=desc) for name, desc in CATEGORIES}
        authors = {
            name: Author.objects.create(name=name, country=country, bio=bio)
            for name, country, bio in AUTHORS
        }

        books = {}
        for i, (title, author, cat, year, copies, desc) in enumerate(BOOKS):
            book = Book(
                title=title, author=authors[author], category=cats[cat], isbn=make_isbn(i + 1),
                published_year=year, total_copies=copies, description=desc,
            )
            slug = title.lower().replace(" ", "-").replace("'", "")
            book.cover.save(f"{slug}.png", ContentFile(make_cover(title, author, i)), save=False)
            book.save()
            books[title] = book

        today = timezone.localdate()
        members = {}
        for i, (name, mid, mtype, email, phone) in enumerate(MEMBERS):
            members[name] = Member.objects.create(
                name=name, member_id=mid, member_type=mtype, email=email, phone=phone,
                joined_on=today - timedelta(days=200 - i * 25),
            )

        # (book, member, borrowed days ago, loan length, returned days ago or None)
        loans = [
            ("Clean Code", "Nusrat Jahan", 5, 14, None),
            ("Python Crash Course", "Nusrat Jahan", 3, 14, None),
            ("Introduction to Algorithms", "Rafiul Hasan", 20, 14, None),   # overdue
            ("Himu", "Mehedi Hasan", 2, 14, None),
            ("Agnibeena", "Sadia Islam", 8, 14, None),                      # last copy out
            ("Database System Concepts", "Dr. Kamrul Ahsan", 10, 30, None),
            ("Nineteen Eighty-Four", "Farhana Akter", 30, 14, 18),
            ("Gitanjali", "Sadia Islam", 40, 14, 29),
            ("Clean Code", "Rafiul Hasan", 45, 14, 33),
            ("A Brief History of Time", "Mehedi Hasan", 25, 14, 12),
        ]
        for title, member, ago, length, returned_ago in loans:
            borrowed = today - timedelta(days=ago)
            BorrowRecord.objects.create(
                book=books[title], member=members[member], borrow_date=borrowed,
                due_date=borrowed + timedelta(days=length),
                return_date=(today - timedelta(days=returned_ago)) if returned_ago is not None else None,
            )

        self.stdout.write(self.style.SUCCESS(
            f"Loaded {len(cats)} categories, {len(authors)} authors, {len(books)} books, "
            f"{len(members)} members and {len(loans)} borrow records."
        ))
