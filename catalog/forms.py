from django import forms

from .models import Author, Book


class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = [
            "title", "author", "category", "isbn", "published_year",
            "total_copies", "description", "cover",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            css = "form-select" if isinstance(field.widget, forms.Select) else "form-control"
            field.widget.attrs.setdefault("class", css)

    def clean_isbn(self):
        isbn = self.cleaned_data["isbn"].replace("-", "").strip()
        if not isbn.isdigit() or len(isbn) not in (10, 13):
            raise forms.ValidationError("ISBN must be 10 or 13 digits.")
        return isbn

    def clean_total_copies(self):
        copies = self.cleaned_data["total_copies"]
        if copies < 1:
            raise forms.ValidationError("A book needs at least one copy.")
        if self.instance.pk and copies < self.instance.borrowed_count:
            raise forms.ValidationError(
                f"{self.instance.borrowed_count} copies are currently borrowed; "
                "total copies cannot be lower than that."
            )
        return copies


class AuthorForm(forms.ModelForm):
    class Meta:
        model = Author
        fields = ["name", "country", "bio", "photo"]
        widgets = {"bio": forms.Textarea(attrs={"rows": 4})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
