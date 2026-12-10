from django.db import models
from django.urls import reverse


class Category(models.Model):
    """A subject/genre that books are grouped under (e.g. Programming, Fiction)."""

    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Author(models.Model):
    """A person who wrote one or more books."""

    name = models.CharField(max_length=150)
    country = models.CharField(max_length=80, blank=True)
    bio = models.TextField(blank=True)
    photo = models.ImageField(upload_to="authors/", blank=True, null=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("author_detail", args=[self.pk])


class Book(models.Model):
    """A title held by the library. Main model with full CRUD."""

    title = models.CharField(max_length=200)
    author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name="books")
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, blank=True, related_name="books"
    )
    isbn = models.CharField("ISBN", max_length=13, unique=True)
    published_year = models.PositiveIntegerField()
    total_copies = models.PositiveIntegerField(default=1)
    description = models.TextField(blank=True)
    cover = models.ImageField(upload_to="covers/", blank=True, null=True)
    added_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["title"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("book_detail", args=[self.pk])

    @property
    def borrowed_count(self):
        # Copies currently out (borrow records with no return date)
        return self.borrow_records.filter(return_date__isnull=True).count()

    @property
    def available_copies(self):
        return max(self.total_copies - self.borrowed_count, 0)
