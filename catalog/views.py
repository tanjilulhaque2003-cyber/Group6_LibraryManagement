from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from circulation.models import BorrowRecord, Member

from .forms import AuthorForm, BookForm
from .models import Author, Book, Category


def home(request):
    """Home page: quick stats, newest books and categories."""
    context = {
        "book_count": Book.objects.count(),
        "author_count": Author.objects.count(),
        "member_count": Member.objects.count(),
        "active_borrow_count": BorrowRecord.objects.filter(return_date__isnull=True).count(),
        "latest_books": Book.objects.select_related("author").order_by("-added_on")[:4],
        "categories": Category.objects.annotate(num_books=Count("books")),
    }
    return render(request, "catalog/home.html", context)


# ---------- Book: full CRUD ----------

def book_list(request):
    """List page with search (title / author / ISBN) and category filter."""
    books = Book.objects.select_related("author", "category")
    query = request.GET.get("q", "").strip()
    category_id = request.GET.get("category", "")

    if query:
        books = books.filter(
            Q(title__icontains=query) | Q(author__name__icontains=query) | Q(isbn__icontains=query)
        )
    if category_id:
        books = books.filter(category_id=category_id)

    page = Paginator(books, 8).get_page(request.GET.get("page"))
    return render(request, "catalog/book_list.html", {
        "page_obj": page,
        "query": query,
        "category_id": category_id,
        "categories": Category.objects.all(),
    })


def book_detail(request, pk):
    book = get_object_or_404(Book.objects.select_related("author", "category"), pk=pk)
    history = book.borrow_records.select_related("member")[:10]
    return render(request, "catalog/book_detail.html", {"book": book, "history": history})


@login_required
def book_create(request):
    form = BookForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        book = form.save()
        messages.success(request, f'"{book.title}" was added to the catalog.')
        return redirect(book)
    return render(request, "catalog/book_form.html", {"form": form, "title": "Add a new book"})


@login_required
def book_update(request, pk):
    book = get_object_or_404(Book, pk=pk)
    form = BookForm(request.POST or None, request.FILES or None, instance=book)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f'"{book.title}" was updated.')
        return redirect(book)
    return render(request, "catalog/book_form.html", {
        "form": form, "title": f"Edit: {book.title}", "book": book,
    })


@login_required
def book_delete(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if request.method == "POST":
        title = book.title
        book.delete()
        messages.success(request, f'"{title}" was deleted.')
        return redirect("book_list")
    return render(request, "catalog/book_confirm_delete.html", {"book": book})


# ---------- Author ----------

def author_list(request):
    authors = Author.objects.annotate(num_books=Count("books"))
    return render(request, "catalog/author_list.html", {"authors": authors})


def author_detail(request, pk):
    author = get_object_or_404(Author, pk=pk)
    return render(request, "catalog/author_detail.html", {
        "author": author, "books": author.books.select_related("category"),
    })


@login_required
def author_create(request):
    form = AuthorForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        author = form.save()
        messages.success(request, f"Author {author.name} was added.")
        return redirect(author)
    return render(request, "catalog/author_form.html", {"form": form, "title": "Add an author"})
