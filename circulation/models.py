from datetime import timedelta

from django.db import models
from django.urls import reverse
from django.utils import timezone

from catalog.models import Book


class Member(models.Model):
    """A registered library member (student or staff) who can borrow books."""

    MEMBER_TYPES = [
        ("student", "Student"),
        ("teacher", "Teacher"),
        ("staff", "Staff"),
    ]

    name = models.CharField(max_length=150)
    member_id = models.CharField("Member ID", max_length=20, unique=True)
    member_type = models.CharField(max_length=10, choices=MEMBER_TYPES, default="student")
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    joined_on = models.DateField(default=timezone.localdate)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.member_id})"

    def get_absolute_url(self):
        return reverse("member_detail", args=[self.pk])

    @property
    def active_borrows(self):
        return self.borrow_records.filter(return_date__isnull=True)


def default_due_date():
    return timezone.localdate() + timedelta(days=14)


class BorrowRecord(models.Model):
    """One book lent to one member. Links Book and Member with two ForeignKeys."""

    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="borrow_records")
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name="borrow_records")
    borrow_date = models.DateField(default=timezone.localdate)
    due_date = models.DateField(default=default_due_date)
    return_date = models.DateField(blank=True, null=True)
    note = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["-borrow_date", "-id"]

    def __str__(self):
        return f"{self.book} -> {self.member.name}"

    @property
    def is_returned(self):
        return self.return_date is not None

    @property
    def is_overdue(self):
        return not self.is_returned and self.due_date < timezone.localdate()

    @property
    def status(self):
        if self.is_returned:
            return "Returned"
        if self.is_overdue:
            return "Overdue"
        return "Borrowed"
