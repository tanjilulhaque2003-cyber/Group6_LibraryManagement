from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from catalog.models import Author, Book

from .models import BorrowRecord, Member


class BorrowTests(TestCase):
    def setUp(self):
        User.objects.create_user("librarian", password="pass12345")
        self.client.login(username="librarian", password="pass12345")
        author = Author.objects.create(name="A")
        self.book = Book.objects.create(title="Only Copy", author=author, isbn="9780000000003",
                                        published_year=2020, total_copies=1)
        self.member = Member.objects.create(name="M", member_id="1", email="m@example.com")
        self.other = Member.objects.create(name="N", member_id="2", email="n@example.com")

    def borrow(self, member):
        today = timezone.localdate()
        return self.client.post(reverse("borrow_create"), {
            "book": self.book.pk, "member": member.pk,
            "borrow_date": today, "due_date": today + timezone.timedelta(days=14),
        })

    def test_issue_and_return(self):
        self.borrow(self.member)
        self.assertEqual(self.book.available_copies, 0)
        record = BorrowRecord.objects.get()
        self.client.post(reverse("borrow_return", args=[record.pk]))
        record.refresh_from_db()
        self.assertTrue(record.is_returned)
        self.assertEqual(self.book.available_copies, 1)

    def test_cannot_borrow_unavailable_book(self):
        self.borrow(self.member)
        response = self.borrow(self.other)
        self.assertContains(response, "No copies")
        self.assertEqual(BorrowRecord.objects.count(), 1)

    def test_member_pages_load(self):
        for url in [reverse("member_list"), self.member.get_absolute_url(), reverse("borrow_list")]:
            self.assertEqual(self.client.get(url).status_code, 200)
