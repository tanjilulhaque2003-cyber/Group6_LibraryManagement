from django.urls import path

from . import views

urlpatterns = [
    path("members/", views.member_list, name="member_list"),
    path("members/add/", views.member_create, name="member_create"),
    path("members/<int:pk>/", views.member_detail, name="member_detail"),
    path("members/<int:pk>/edit/", views.member_update, name="member_update"),
    path("borrows/", views.borrow_list, name="borrow_list"),
    path("borrows/new/", views.borrow_create, name="borrow_create"),
    path("borrows/<int:pk>/return/", views.borrow_return, name="borrow_return"),
]
