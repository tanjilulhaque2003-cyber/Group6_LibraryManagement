from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import BorrowForm, MemberForm
from .models import BorrowRecord, Member


# ---------- Members ----------

def member_list(request):
    query = request.GET.get("q", "").strip()
    members = Member.objects.annotate(
        active=Count("borrow_records", filter=Q(borrow_records__return_date__isnull=True))
    )
    if query:
        members = members.filter(
            Q(name__icontains=query) | Q(member_id__icontains=query) | Q(email__icontains=query)
        )
    return render(request, "circulation/member_list.html", {"members": members, "query": query})


def member_detail(request, pk):
    member = get_object_or_404(Member, pk=pk)
    records = member.borrow_records.select_related("book", "book__author")
    return render(request, "circulation/member_detail.html", {"member": member, "records": records})


@login_required
def member_create(request):
    form = MemberForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        member = form.save()
        messages.success(request, f"Member {member.name} was registered.")
        return redirect(member)
    return render(request, "circulation/member_form.html", {"form": form, "title": "Register a member"})


@login_required
def member_update(request, pk):
    member = get_object_or_404(Member, pk=pk)
    form = MemberForm(request.POST or None, instance=member)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"Member {member.name} was updated.")
        return redirect(member)
    return render(request, "circulation/member_form.html", {
        "form": form, "title": f"Edit member: {member.name}",
    })


# ---------- Borrow records ----------

def borrow_list(request):
    status = request.GET.get("status", "")
    records = BorrowRecord.objects.select_related("book", "member")
    today = timezone.localdate()
    if status == "active":
        records = records.filter(return_date__isnull=True)
    elif status == "overdue":
        records = records.filter(return_date__isnull=True, due_date__lt=today)
    elif status == "returned":
        records = records.filter(return_date__isnull=False)
    return render(request, "circulation/borrow_list.html", {"records": records, "status": status})


@login_required
def borrow_create(request):
    initial = {}
    if request.GET.get("book"):
        initial["book"] = request.GET["book"]
    if request.GET.get("member"):
        initial["member"] = request.GET["member"]
    form = BorrowForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        record = form.save()
        messages.success(
            request, f'"{record.book.title}" was issued to {record.member.name} '
                     f'(due {record.due_date:%d %b %Y}).'
        )
        return redirect("borrow_list")
    return render(request, "circulation/borrow_form.html", {"form": form})


@login_required
@require_POST
def borrow_return(request, pk):
    record = get_object_or_404(BorrowRecord, pk=pk)
    if record.is_returned:
        messages.info(request, "That book was already returned.")
    else:
        record.return_date = timezone.localdate()
        record.save()
        messages.success(request, f'"{record.book.title}" was returned by {record.member.name}.')
    return redirect(request.POST.get("next") or "borrow_list")
