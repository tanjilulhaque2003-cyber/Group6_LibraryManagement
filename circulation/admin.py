from django.contrib import admin

from .models import BorrowRecord, Member


@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ("name", "member_id", "member_type", "email", "joined_on")
    list_filter = ("member_type",)
    search_fields = ("name", "member_id", "email")


@admin.register(BorrowRecord)
class BorrowRecordAdmin(admin.ModelAdmin):
    list_display = ("book", "member", "borrow_date", "due_date", "return_date", "status")
    list_filter = ("borrow_date", "return_date")
    search_fields = ("book__title", "member__name", "member__member_id")
