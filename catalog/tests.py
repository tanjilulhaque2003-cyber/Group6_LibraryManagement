from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Author, Book, Category


class BookCrudTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("librarian", password="pass12345")
        self.author = Author.objects.create(name="Test Author")
        self.category = Category.objects.create(name="Testing")
        self.book = Book.objects.create(
            title="First Book", author=self.author, category=self.category,
            isbn="9780000000001", published_year=2020, total_copies=2,
        )

    def test_public_pages_load(self):
        for url in [reverse("home"), reverse("book_list"), self.book.get_absolute_url(),
                    reverse("author_list"), self.author.get_absolute_url()]:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_create_requires_login(self):
        response = self.client.get(reverse("book_create"))
        self.assertEqual(response.status_code, 302)

    def test_create_update_delete(self):
        self.client.login(username="librarian", password="pass12345")
        data = {
            "title": "New Book", "author": self.author.pk, "category": self.category.pk,
            "isbn": "9780000000002", "published_year": 2024, "total_copies": 1, "description": "",
        }
        self.client.post(reverse("book_create"), data)
        new = Book.objects.get(title="New Book")

        data["title"] = "Renamed Book"
        self.client.post(reverse("book_update", args=[new.pk]), data)
        new.refresh_from_db()
        self.assertEqual(new.title, "Renamed Book")

        self.client.post(reverse("book_delete", args=[new.pk]))
        self.assertFalse(Book.objects.filter(pk=new.pk).exists())

    def test_search(self):
        response = self.client.get(reverse("book_list"), {"q": "first"})
        self.assertContains(response, "First Book")
