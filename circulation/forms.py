from django import forms

from catalog.models import Book

from .models import BorrowRecord, Member

MAX_ACTIVE_BORROWS = 3


class MemberForm(forms.ModelForm):
    class Meta:
        model = Member
        fields = ["name", "member_id", "member_type", "email", "phone", "joined_on"]
        widgets = {"joined_on": forms.DateInput(attrs={"type": "date"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            css = "form-select" if isinstance(field.widget, forms.Select) else "form-control"
            field.widget.attrs.setdefault("class", css)


class BorrowForm(forms.ModelForm):
    class Meta:
        model = BorrowRecord
        fields = ["book", "member", "borrow_date", "due_date", "note"]
        widgets = {
            "borrow_date": forms.DateInput(attrs={"type": "date"}),
            "due_date": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["book"].queryset = Book.objects.select_related("author")
        for field in self.fields.values():
            css = "form-select" if isinstance(field.widget, forms.Select) else "form-control"
            field.widget.attrs.setdefault("class", css)

    def clean(self):
        cleaned = super().clean()
        book = cleaned.get("book")
        member = cleaned.get("member")
        borrow_date = cleaned.get("borrow_date")
        due_date = cleaned.get("due_date")

        if book and book.available_copies < 1:
            self.add_error("book", f'No copies of "{book.title}" are available right now.')
        if member and member.active_borrows.count() >= MAX_ACTIVE_BORROWS:
            self.add_error("member", f"{member.name} already has {MAX_ACTIVE_BORROWS} books out.")
        if borrow_date and due_date and due_date < borrow_date:
            self.add_error("due_date", "Due date cannot be before the borrow date.")
        return cleaned
